"""Persistencia de la caché MSAL en el almacén seguro del sistema operativo.

@azure/msal-browser serializa su caché (incluido el refresh token de
Microsoft, con vigencia de hasta 90 días) como un string. Este adaptador
ese string en el almacén seguro del SO mediante la librería `keyring`:

    Windows .... Credential Manager (WinVaultKeyring)
    macOS ...... Keychain
    Linux ...... Secret Service / gnome-keyring / KWallet

La entrada se guarda por usuario (id_usuario UUID), de forma que la
renovación silenciosa de credenciales sobreviva a reinicios de la
aplicación mientras la sesión siga abierta.

Nota sobre el tamaño: Windows Credential Manager limita cada entrada a
~2560 bytes (UTF-16) —medido empíricamente: 1280 caracteres caben, 1281
no— y la caché MSAL real ronda los 7600 caracteres (id token, access
token, refresh token y cuenta). Por eso la caché se **particiona** en
varias entradas (`<uuid>`, `<uuid>#1`, `<uuid>#2`…) que se concatenan al
leer; la primera lleva la cabecera `UIFI1:<total>` con el número de
partes. Las entradas en formato antiguo (JSON sin cabecera) se leen tal
cual, para no invalidar respaldos previos.
"""

from typing import List, Optional

import keyring
from keyring.errors import KeyringError, PasswordDeleteError

from backend.auth.domain.errors import AlmacenamientoSeguroNoDisponible

# Nombre del servicio tal como aparece en el Credential Manager de Windows.
SERVICIO = "uifi-msal-cache"

# Cabecera de la parte 0: formato, número total de partes y su contenido.
_PREFIJO = "UIFI1"

# Margen por debajo del máximo medido (2560 bytes UTF-16 por entrada).
_LIMITE_BYTES_PARTE = 2400

# Red de seguridad para el borrado en cadena (nunca hay tantas partes).
_MAX_PARTES = 100
_MAX_FALLOS_SEGUIDOS = 5


def _partes(cache: str) -> List[str]:
    """Divide la caché en partes que caben en una entrada del almacén."""
    partes: List[str] = []
    actual = ""
    bytes_actual = 0
    for caracter in cache:
        ancho = len(caracter.encode("utf-16-le"))
        if bytes_actual + ancho > _LIMITE_BYTES_PARTE and actual:
            partes.append(actual)
            actual, bytes_actual = "", 0
        actual += caracter
        bytes_actual += ancho
    if actual or not partes:
        partes.append(actual)
    return partes


def _clave(id_usuario: str, indice: int) -> str:
    """Nombre de la entrada: la parte 0 conserva el id (compatibilidad)."""
    return str(id_usuario) if indice == 0 else f"{id_usuario}#{indice}"


class KeyringMsalCache:
    """CRUD de la caché MSAL serializada sobre el almacén seguro del SO.

    Cualquier fallo del almacén (``KeyringError`` o errores crudos del SO,
    p. ej. ``pywintypes.error`` al excederse el tamaño) se traduce en
    ``AlmacenamientoSeguroNoDisponible``, que el router responde como un
    error JSON manejado (con cabeceras CORS) en lugar de un 500 sin
    procesar.
    """

    def leer(self, id_usuario: str) -> Optional[str]:
        try:
            base = keyring.get_password(SERVICIO, _clave(id_usuario, 0))
            if base is None:
                return None
            if not base.startswith(f"{_PREFIJO}:"):
                # Formato antiguo: una sola entrada con la caché completa.
                return base
            _formato, total, primera = base.split(":", 2)
            partes = [primera]
            for indice in range(1, int(total)):
                parte = keyring.get_password(SERVICIO, _clave(id_usuario, indice))
                if parte is None:
                    raise AlmacenamientoSeguroNoDisponible(
                        "La caché de Microsoft en el almacén seguro está incompleta "
                        f"(falta la parte {indice} de {total})"
                    )
                partes.append(parte)
            return "".join(partes)
        except AlmacenamientoSeguroNoDisponible:
            raise
        except Exception as error:
            raise AlmacenamientoSeguroNoDisponible(
                f"No se pudo leer la caché de Microsoft del almacén seguro: {error}"
            )

    def guardar(self, id_usuario: str, cache: str) -> None:
        try:
            # Se borran primero las partes previas para no dejar sobras
            # cuando el nuevo respaldo tiene menos partes que el anterior.
            self._borrar_partes(id_usuario)
            partes = _partes(cache)
            for indice, parte in enumerate(partes):
                valor = (
                    f"{_PREFIJO}:{len(partes)}:{parte}" if indice == 0 else parte
                )
                keyring.set_password(SERVICIO, _clave(id_usuario, indice), valor)
        except Exception as error:
            raise AlmacenamientoSeguroNoDisponible(
                f"No se pudo guardar la caché de Microsoft en el almacén seguro: {error}"
            )

    def eliminar(self, id_usuario: str) -> None:
        try:
            self._borrar_partes(id_usuario)
        except Exception as error:
            raise AlmacenamientoSeguroNoDisponible(
                f"No se pudo eliminar la caché de Microsoft del almacén seguro: {error}"
            )

    def _borrar_partes(self, id_usuario: str) -> None:
        """Borra la parte 0 y todas las siguientes que existan.

        Las partes se escriben en orden (0, 1, 2…): tras varios fallos
        seguidos de borrado se asume que no quedan más. Borrar dos veces
        no debe fallar (``PasswordDeleteError`` se tolera).
        """
        fallos = 0
        for indice in range(_MAX_PARTES):
            try:
                keyring.delete_password(SERVICIO, _clave(id_usuario, indice))
                fallos = 0
            except PasswordDeleteError:
                fallos += 1
                if fallos >= _MAX_FALLOS_SEGUIDOS:
                    return
