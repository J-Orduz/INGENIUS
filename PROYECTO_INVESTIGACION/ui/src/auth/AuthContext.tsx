// Contexto de autenticación: estado de la sesión (cargando / sin sesión /
// autenticado), acciones de login y renovación silenciosa al iniciar.

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import type { ReactNode } from 'react';
import { apiLogin, apiMicrosoft, apiRegister } from './apiAuth';
import type { RespuestaAuth } from './apiAuth';
import { EVENTO_SESION_FINALIZADA } from './config';
import {
  definirTokenMsal,
  loginMicrosoft,
  obtenerFotoMicrosoft,
  restaurarCachéMsalDesdeBackend,
  sincronizarCachéMsal,
} from './msal';
import {
  cerrarSesionCompleta,
  construirSesion,
  guardarSesion,
  limpiarSesion,
  obtenerSesion,
  renovarSesion,
  sesionInvitado,
  sesionVencida,
} from './sesion';
import { esAdmin } from './tipos';
import type { Sesion } from './tipos';

export type EstadoAuth = 'cargando' | 'sin-sesion' | 'autenticado';

interface AuthContextValue {
  estado: EstadoAuth;
  sesion: Sesion | null;
  /** Ve el apartado "Actualizar" y los botones de exportación a Excel. */
  puedeActualizar: boolean;
  /** Ve la rueda de configuración en el menú del avatar (solo SuperAdmin). */
  puedeConfigurar: boolean;
  /** true también para el usuario que entró como invitado. */
  esInvitado: boolean;
  iniciarSesion: (username: string, password: string) => Promise<void>;
  registrarse: (username: string, password: string) => Promise<void>;
  iniciarSesionMicrosoft: () => Promise<void>;
  continuarComoInvitado: () => void;
  cerrarSesion: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [estado, setEstado] = useState<EstadoAuth>('cargando');
  const [sesion, setSesion] = useState<Sesion | null>(null);

  const entrar = useCallback((respuesta: RespuestaAuth) => {
    const nueva = construirSesion(respuesta);
    guardarSesion(nueva);
    setSesion(nueva);
    setEstado('autenticado');
  }, []);

  // Restauración de la sesión guardada al cargar la aplicación.
  useEffect(() => {
    let cancelado = false;

    const restaurar = async () => {
      const guardada = obtenerSesion();
      if (!guardada) {
        if (!cancelado) setEstado('sin-sesion');
        return;
      }

      if (guardada.user.origen === 'OAUTH' && guardada.msal_token) {
        // Recupera la caché de Microsoft desde el almacén seguro del SO si
        // el navegador no la tiene (nueva máquina, datos borrados...).
        definirTokenMsal(guardada.msal_token);
        await restaurarCachéMsalDesdeBackend();
      }

      if (sesionVencida(guardada)) {
        // El JWT de 8 h venció: para Microsoft se renueva en silencio con
        // el refresh token de hasta 90 días guardado en el backend.
        const renovada = await renovarSesion();
        if (cancelado) return;
        if (renovada) {
          setSesion(obtenerSesion());
          setEstado('autenticado');
        } else {
          limpiarSesion();
          setEstado('sin-sesion');
        }
        return;
      }

      if (!cancelado) {
        setSesion(guardada);
        setEstado('autenticado');
      }
    };

    void restaurar();

    const alFinalizarSesion = () => {
      setSesion(null);
      setEstado('sin-sesion');
    };
    window.addEventListener(EVENTO_SESION_FINALIZADA, alFinalizarSesion);
    return () => {
      cancelado = true;
      window.removeEventListener(EVENTO_SESION_FINALIZADA, alFinalizarSesion);
    };
  }, []);

  const iniciarSesion = useCallback(
    async (username: string, password: string) => {
      entrar(await apiLogin(username, password));
    },
    [entrar]
  );

  const registrarse = useCallback(
    async (username: string, password: string) => {
      entrar(await apiRegister(username, password));
    },
    [entrar]
  );

  const iniciarSesionMicrosoft = useCallback(async () => {
    // 1) Popup de Microsoft → id_token.
    const idToken = await loginMicrosoft();
    // 2) El backend valida contra Entra ID y emite el JWT propio (8 h) más
    //    el token de 90 días que abre la caché MSAL.
    const respuesta = await apiMicrosoft(idToken);
    // 3) Foto de perfil de Microsoft (si la app tiene permiso de Graph);
    //    si no, queda el avatar por defecto.
    const foto = await obtenerFotoMicrosoft();
    if (foto) respuesta.user.foto_url = foto;
    entrar(respuesta);
    // 4) La caché de MSAL (con el refresh token) queda respaldada en el
    //    almacén seguro del SO a través del backend.
    await sincronizarCachéMsal();
  }, [entrar]);

  const continuarComoInvitado = useCallback(() => {
    guardarSesion(sesionInvitado());
    setSesion(sesionInvitado());
    setEstado('autenticado');
  }, []);

  const cerrarSesion = useCallback(async () => {
    await cerrarSesionCompleta();
    setSesion(null);
    setEstado('sin-sesion');
  }, []);

  const valor = useMemo<AuthContextValue>(
    () => ({
      estado,
      sesion,
      puedeActualizar: esAdmin(sesion?.user.rol),
      // Admin y SuperAdmin abren Configuración (dashboard visual); la
      // gestión de usuarios del dashboard se restringe al SuperAdmin.
      puedeConfigurar: esAdmin(sesion?.user.rol),
      esInvitado: !sesion || sesion.user.rol === 'INVITADO',
      iniciarSesion,
      registrarse,
      iniciarSesionMicrosoft,
      continuarComoInvitado,
      cerrarSesion,
    }),
    [
      estado,
      sesion,
      iniciarSesion,
      registrarse,
      iniciarSesionMicrosoft,
      continuarComoInvitado,
      cerrarSesion,
    ]
  );

  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const contexto = useContext(AuthContext);
  if (!contexto) {
    throw new Error('useAuth debe usarse dentro de <AuthProvider>');
  }
  return contexto;
}
