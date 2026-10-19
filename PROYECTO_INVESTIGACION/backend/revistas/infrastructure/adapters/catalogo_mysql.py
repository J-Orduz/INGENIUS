"""Adaptador MySQL del catálogo de revistas. Implementa `CatalogoRevistas`.

Notas de diseño:

* La escritura es idempotente. PUBLICACION y VIGENCIA ya tienen UNIQUE, así que
  se resuelven con `INSERT ... ON DUPLICATE KEY UPDATE`: reprocesar el mismo
  PDF actualiza la clasificación en lugar de duplicar el periodo.
* Las tablas de revista no tienen UNIQUE sobre `nombre` porque el catálogo real
  contiene nombres repetidos legítimos. Para no crear una revista por cada fila
  se busca primero por ISSN y, si no hay, por la clave normalizada del nombre.
* No se reasigna un ISSN que ya pertenece al otro lado del catálogo: se reporta
  como conflicto para revisión manual.
* ARTICULOS usa utf8mb4_0900_ai_ci y el catálogo utf8mb4_unicode_ci, así que
  toda comparación por nombre declara el COLLATE de forma explícita.
"""

from dataclasses import replace
from datetime import date
from typing import Dict, List, Optional, Tuple
from backend.revistas.domain.entities import (
    TIPO_INTERNACIONAL,
    TIPO_NACIONAL,
    RegistroVigencia,
    ResumenSincronizacion,
    RevistaHomologadaRegistro,
    RevistaNacionalRegistro,
)
from backend.shared.domain.ports import RevistaResuelta
from backend.shared.domain.value_objects import ISSN, NombreRevista
from backend.shared.infrastructure.database.mysql_connection import get_connection

COLLATE_CATALOGO = "utf8mb4_unicode_ci"


class MySQLCatalogoRevistas:
    """Implementación MySQL del puerto `CatalogoRevistas`."""

    # Conexión
    def _conectar(self):
        connection = get_connection()
        if not connection:
            return None, None
        return connection, connection.cursor(dictionary=True)

    @staticmethod
    def _cerrar(connection, cursor, commit: bool = False) -> None:
        try:
            if commit and connection:
                connection.commit()
        except Exception:
            if connection:
                try:
                    connection.rollback()
                except Exception:
                    pass
        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                if connection:
                    connection.close()

    @staticmethod
    def _anio_a_fecha(anio: Optional[int]) -> Optional[date]:
        if not anio:
            return None
        try:
            return date(int(anio), 1, 1)
        except (TypeError, ValueError):
            return None

    # Lectura
    def resolver(
        self,
        anio: Optional[int],
        issn: Optional[str] = None,
        nombre_revista: Optional[str] = None,
    ) -> Optional[RevistaResuelta]:
        vo = ISSN.intentar(issn) if issn else None
        if vo is not None:
            resuelta = self._resolver_por_issn(vo.normalizado(), anio)
            if resuelta is not None and resuelta.encontrado:
                return resuelta
            # ISSN conocido pero sin vigencia para ese año: no se descarta,
            # puede servir de nombre canónico. Si no hay nada, se cae a nombre.
            if resuelta is not None and nombre_revista is None:
                return resuelta
        if nombre_revista:
            candidatas = self.buscar_por_nombre(nombre_revista)
            if candidatas:
                return self._elegir_por_anio(candidatas, anio)
        return None

    def _resolver_por_issn(self, issn_normalizado: str, anio: Optional[int]):
        connection, cursor = self._conectar()
        if not connection:
            return None
        try:
            cursor.execute(
                "SELECT i.revista_nacional_id, i.revista_homologada_id "
                "FROM ISSN i WHERE i.issn_normalizado = %s",
                (issn_normalizado,),
            )
            fila = cursor.fetchone()
            if not fila:
                return None
            if fila["revista_nacional_id"]:
                return self._clasificar_nacional(cursor, fila["revista_nacional_id"], anio)
            if fila["revista_homologada_id"]:
                return self._clasificar_homologada(
                    cursor, fila["revista_homologada_id"], anio
                )
            return None
        except Exception:
            return None
        finally:
            self._cerrar(connection, cursor)

    def _clasificar_nacional(self, cursor, revista_id: int, anio: Optional[int]):
        cursor.execute(
            f"SELECT nombre FROM REVISTA_NACIONAL WHERE revista_nacional_id = %s",
            (revista_id,),
        )
        revista = cursor.fetchone()
        if not revista:
            return None
        cursor.execute(
            "SELECT anio, clasificacion FROM PUBLICACION "
            "WHERE revista_nacional_id = %s AND anio <= %s "
            "ORDER BY anio DESC LIMIT 1",
            (revista_id, anio if anio else 9999),
        )
        publicacion = cursor.fetchone()
        if not publicacion:
            origen = "ISSN (sin publicación para el año)"
        elif publicacion["anio"] == anio:
            origen = "ISSN (año exacto)"
        else:
            origen = "ISSN (año anterior)"
        return RevistaResuelta(
            issn=None,
            nombre=revista["nombre"],
            tipo_revista=TIPO_NACIONAL,
            clasificacion=publicacion["clasificacion"] if publicacion else None,
            origen=origen,
            anio=publicacion["anio"] if publicacion else None,
        )

    def _clasificar_homologada(self, cursor, revista_id: int, anio: Optional[int]):
        cursor.execute(
            "SELECT nombre FROM REVISTA_HOMOLOGADA WHERE revista_homologada_id = %s",
            (revista_id,),
        )
        revista = cursor.fetchone()
        if not revista:
            return None
        fecha = self._anio_a_fecha(anio)
        if fecha is None:
            cursor.execute(
                "SELECT fecha_inicial, fecha_final, clasificacion FROM VIGENCIA "
                "WHERE revista_homologada_id = %s ORDER BY fecha_inicial DESC LIMIT 1",
                (revista_id,),
            )
            vigencia = cursor.fetchone()
            origen = "ISSN (última vigencia)"
        else:
            cursor.execute(
                "SELECT fecha_inicial, fecha_final, clasificacion FROM VIGENCIA "
                "WHERE revista_homologada_id = %s "
                "AND fecha_inicial <= %s AND fecha_final >= %s "
                "ORDER BY fecha_inicial DESC LIMIT 1",
                (revista_id, fecha, fecha),
            )
            vigencia = cursor.fetchone()
            origen = "ISSN"
            if not vigencia:
                cursor.execute(
                    "SELECT fecha_inicial, fecha_final, clasificacion FROM VIGENCIA "
                    "WHERE revista_homologada_id = %s AND fecha_inicial <= %s "
                    "ORDER BY fecha_inicial DESC LIMIT 1",
                    (revista_id, fecha),
                )
                vigencia = cursor.fetchone()
                origen = "ISSN (vigencia anterior)" if vigencia else "ISSN (sin vigencia para el año)"
        return RevistaResuelta(
            issn=None,
            nombre=revista["nombre"],
            tipo_revista=TIPO_INTERNACIONAL,
            clasificacion=vigencia["clasificacion"] if vigencia else None,
            origen=origen,
            fecha_inicial=vigencia["fecha_inicial"] if vigencia else None,
            fecha_final=vigencia["fecha_final"] if vigencia else None,
            anio=anio,
        )

    def buscar_por_nombre(self, nombre_revista: Optional[str]) -> List[RevistaResuelta]:
        if not nombre_revista:
            return []
        # Se prueban dos claves: la del texto tal cual (por si ya viene limpio) y la del texto normalizado, que descarta el prefijo de
        # país y las comas que entrega GrupLAC.
        claves = []
        for candidato in (nombre_revista, NombreRevista.desde_texto_crudo(nombre_revista).value):
            clave = NombreRevista(candidato).clave()
            if clave and clave not in claves:
                claves.append(clave)
        if not claves:
            return []

        connection, cursor = self._conectar()
        if not connection:
            return []
        try:
            encontrados: List[RevistaResuelta] = []
            for clave in claves:
                # Coincidencia exacta sin espacios y, si no hay, LIKE acotado
                for condicion, patron in (
                    (f"REPLACE(LOWER(nombre), ' ', '') = %s", clave.replace(" ", "")),
                    ("nombre LIKE %s", f"%{clave}%"),
                ):
                    cursor.execute(
                        f"SELECT revista_nacional_id, nombre FROM REVISTA_NACIONAL "
                        f"WHERE {condicion} COLLATE {COLLATE_CATALOGO} LIMIT 20",
                        (patron,),
                    )
                    for fila in cursor.fetchall():
                        self._anexar_si_nueva(
                            encontrados, fila, TIPO_NACIONAL, "revista_nacional_id"
                        )
                    cursor.execute(
                        f"SELECT revista_homologada_id, nombre FROM REVISTA_HOMOLOGADA "
                        f"WHERE {condicion} COLLATE {COLLATE_CATALOGO} LIMIT 20",
                        (patron,),
                    )
                    for fila in cursor.fetchall():
                        self._anexar_si_nueva(
                            encontrados, fila, TIPO_INTERNACIONAL, "revista_homologada_id"
                        )
                    if encontrados:
                        break
                if encontrados:
                    break
            return encontrados
        except Exception as error:
            print(f" Error buscando revistas por nombre: {error}")
            return []
        finally:
            self._cerrar(connection, cursor)

    def _anexar_si_nueva(
        self, lista: List[RevistaResuelta], fila: dict, tipo: int, columna_id: str
    ) -> None:
        identificador = fila[columna_id]
        if identificador is None:
            return
        marca = f"{columna_id}={identificador}"
        if any(item.issn == marca for item in lista):
            return
        lista.append(
            RevistaResuelta(
                issn=marca,
                nombre=fila["nombre"],
                tipo_revista=tipo,
                clasificacion=None,
                origen="Nombre",
            )
        )

    def _elegir_por_anio(
        self, candidatas: List[RevistaResuelta], anio: Optional[int]
    ) -> Optional[RevistaResuelta]:
        """Con varias coincidencias por nombre se prefierelaclassificaciones con
        vigencia; a igualdad, la primera (el archivo nacional tiene prioridad)."""
        connection, cursor = self._conectar()
        if not connection:
            return candidatas[0]
        try:
            for candidata in candidatas:
                if candidata.tipo_revista == TIPO_NACIONAL:
                    detalle = self._clasificar_nacional(cursor, candidata.revista_id(), anio)
                else:
                    detalle = self._clasificar_homologada(cursor, candidata.revista_id(), anio)
                if detalle and detalle.clasificacion:
                    return replace(
                        detalle, origen=f"{candidata.origen} -> {detalle.origen}"
                    )
            return candidatas[0]
        except Exception as error:
            print(f" Error al resolver por nombre: {error}")
            return candidatas[0]
        finally:
            self._cerrar(connection, cursor)

    # Escritura
    def sincronizar_nacionales(self, registros, reemplazar: bool = True) -> dict:
        resumen = ResumenSincronizacion(tipo="nacionales")
        connection, cursor = self._conectar()
        if not connection:
            return resumen.to_dict()
        try:
            for registro in registros:
                self._sincronizar_nacional(cursor, registro, resumen)
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            self._cerrar(connection, cursor)
        return resumen.to_dict()

    def _sincronizar_nacional(self, cursor, registro: RevistaNacionalRegistro, resumen) -> None:
        revista_id = self._obtener_o_crear_revista(
            cursor,
            tabla="REVISTA_NACIONAL",
            columna_id="revista_nacional_id",
            nombre=registro.nombre,
            issns=registro.issns,
            resumen=resumen,
        )
        if revista_id is None:
            resumen.omitidos += 1
            return
        for anio, clasificacion in registro.publicaciones:
            cursor.execute(
                "INSERT INTO PUBLICACION (revista_nacional_id, anio, clasificacion) "
                "VALUES (%s, %s, %s) "
                "ON DUPLICATE KEY UPDATE clasificacion = VALUES(clasificacion)",
                (revista_id, anio, clasificacion),
            )
            resumen.publicacion_insertadas += 1 if cursor.rowcount == 1 else 0

    def sincronizar_homologadas(self, registros, reemplazar: bool = True) -> dict:
        resumen = ResumenSincronizacion(tipo="homologadas")
        connection, cursor = self._conectar()
        if not connection:
            return resumen.to_dict()
        try:
            for registro in registros:
                self._sincronizar_homologada(cursor, registro, resumen)
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            self._cerrar(connection, cursor)
        return resumen.to_dict()

    def _sincronizar_homologada(self, cursor, registro: RevistaHomologadaRegistro, resumen) -> None:
        revista_id = self._obtener_o_crear_revista(
            cursor,
            tabla="REVISTA_HOMOLOGADA",
            columna_id="revista_homologada_id",
            nombre=registro.nombre,
            issns=registro.issns,
            resumen=resumen,
        )
        if revista_id is None:
            resumen.omitidos += 1
            return
        for vigencia in registro.vigencias:
            if not isinstance(vigencia, RegistroVigencia) or not vigencia.valido():
                resumen.omitidos += 1
                continue
            cursor.execute(
                "INSERT INTO VIGENCIA "
                "(revista_homologada_id, fecha_inicial, fecha_final, clasificacion) "
                "VALUES (%s, %s, %s, %s) "
                "ON DUPLICATE KEY UPDATE fecha_final = VALUES(fecha_final), "
                "clasificacion = VALUES(clasificacion)",
                (revista_id, vigencia.fecha_inicial, vigencia.fecha_final, vigencia.clasificacion),
            )
            if cursor.rowcount == 1:
                resumen.vigencia_insertadas += 1
            else:
                resumen.vigencia_actualizadas += 1

    def _obtener_o_crear_revista(
        self,
        cursor,
        tabla: str,
        columna_id: str,
        nombre: str,
        issns,
        resumen: ResumenSincronizacion,
    ) -> Optional[int]:
        """Localiza la revista por ISSN y, si no tiene, por clave de nombre.

        Devuelve None si todos sus ISSN pertenecen al otro lado del catálogo
        (conflicto): es preferible omitir el registro y reportarlo que
        reasignar silenciosamente un ISSN.
        """
        issns_validos = [(i, t) for i, t in issns if i]
        candidatos: Dict[int, int] = {}
        conflicto: Optional[dict] = None

        for issn, _ in issns_validos:
            cursor.execute(
                f"SELECT revista_nacional_id, revista_homologada_id FROM ISSN "
                f"WHERE issn_normalizado = %s",
                (issn,),
            )
            vinculo = cursor.fetchone()
            if not vinculo:
                continue
            propio = vinculo[columna_id]
            ajeno = (
                vinculo["revista_homologada_id"]
                if columna_id == "revista_nacional_id"
                else vinculo["revista_nacional_id"]
            )
            if ajeno is not None:
                conflicto = {
                    "issn": issn,
                    "revista": nombre,
                    "motivo": "el ISSN ya pertenece a una revista del otro catálogo",
                }
                continue
            if propio is not None:
                candidatos[int(propio)] = candidatos.get(int(propio), 0) + 1

        if candidatos:
            revista_id = max(candidatos, key=lambda k: candidatos[k])
            cursor.execute(
                f"UPDATE {tabla} SET nombre = %s WHERE {columna_id} = %s",
                (nombre[:300], revista_id),
            )
            resumen.revistas_actualizadas += 1
        elif issns_validos and conflicto and not candidatos:
            # Solo hay conflictos: no se crea una revista sin ISSN resoluble.
            resumen.conflictos_issn.append(conflicto)
            resumen.omitidos += 1
            return None
        else:
            cursor.execute(
                f"INSERT INTO {tabla} (nombre) VALUES (%s)", (nombre[:300],)
            )
            revista_id = cursor.lastrowid
            resumen.revistas_insertadas += 1

        for issn, tipo in issns_validos:
            cursor.execute(
                "INSERT INTO ISSN "
                "(revista_nacional_id, revista_homologada_id, issn_normalizado, tipo_issn) "
                "VALUES (%s, %s, %s, %s) "
                "ON DUPLICATE KEY UPDATE "
                f"{columna_id} = IFNULL({columna_id}, VALUES({columna_id})), "
                "tipo_issn = COALESCE(VALUES(tipo_issn), tipo_issn)",
                (
                    revista_id if columna_id == "revista_nacional_id" else None,
                    revista_id if columna_id == "revista_homologada_id" else None,
                    issn,
                    tipo,
                ),
            )
            if cursor.rowcount == 1:
                resumen.issn_insertados += 1
            else:
                resumen.issn_actualizados += 1

        return revista_id

    # Reclasificación de artículos
    def reclasificar_articulos(self, solo_sin_match: bool = False) -> dict:
        """Recalcula tipo_revista y clasificacion de ARTICULOS con el catálogo.

        Con `solo_sin_match=True` solo toca los artículos que están sin
        clasificar o marcados como RINI/RNNI."""
        
        connection, cursor = self._conectar()
        if not connection:
            return {"error": "No se pudo conectar a la base de datos"}
        resumen = {
            "revisados": 0,
            "actualizados": 0,
            "sin_match": 0,
            "por_nombre": 0,
        }
        try:
            condicion = (
                "WHERE clasificacion IS NULL OR clasificacion IN ('RINI', 'RNNI')"
                if solo_sin_match
                else ""
            )
            cursor.execute(
                "SELECT id_articulo, nombre_revista, issn, anio, tipo_revista, "
                f"clasificacion FROM ARTICULOS {condicion}"
            )
            articulos = cursor.fetchall() or []
            for articulo in articulos:
                resumen["revisados"] += 1
                resuelta = self.resolver(
                    articulo["anio"],
                    issn=articulo["issn"],
                    nombre_revista=articulo["nombre_revista"],
                )
                if not resuelta or not resuelta.clasificacion:
                    resumen["sin_match"] += 1
                    continue
                if resuelta.origen.startswith("Nombre"):
                    resumen["por_nombre"] += 1
                cursor.execute(
                    "UPDATE ARTICULOS SET tipo_revista = %s, clasificacion = %s, "
                    "nombre_revista = %s WHERE id_articulo = %s",
                    (
                        resuelta.tipo_revista,
                        resuelta.clasificacion,
                        resuelta.nombre[:300] if resuelta.nombre else articulo["nombre_revista"],
                        articulo["id_articulo"],
                    ),
                )
                resumen["actualizados"] += 1
            connection.commit()
        except Exception as error:
            connection.rollback()
            return {"error": str(error)}
        finally:
            self._cerrar(connection, cursor)
        return resumen