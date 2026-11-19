// Envoltorio de fetch que inyecta el JWT propio en todas las peticiones de
// la aplicación y gestiona el vencimiento de la sesión: si el backend
// responde 401 intenta renovar en silencio (solo usuarios Microsoft) y, si
// no es posible, cierra la sesión para volver al login.

import { EVENTO_SESION_FINALIZADA } from './config';
import { limpiarSesion, obtenerSesion, renovarSesion } from './sesion';

function cabecerasConToken(base?: HeadersInit): Headers {
  const headers = new Headers(base);
  const sesion = obtenerSesion();
  if (sesion?.access_token) {
    headers.set('Authorization', `Bearer ${sesion.access_token}`);
  }
  return headers;
}

function avisarSesionFinalizada(): void {
  window.dispatchEvent(new Event(EVENTO_SESION_FINALIZADA));
}

export async function fetchAuth(url: string, init: RequestInit = {}): Promise<Response> {
  const sesion = obtenerSesion();
  let respuesta = await fetch(url, { ...init, headers: cabecerasConToken(init.headers) });

  // 401 con sesión propia: el JWT de 8 h pudo haber vencido.
  if (respuesta.status === 401 && sesion?.access_token) {
    const renovada = await renovarSesion();
    if (renovada) {
      respuesta = await fetch(url, { ...init, headers: cabecerasConToken(init.headers) });
    } else {
      // Se descarta solo el JWT vencido; la caché de Microsoft (refresh
      // token de hasta 90 días) se conserva para el próximo inicio.
      limpiarSesion();
      avisarSesionFinalizada();
    }
  }

  return respuesta;
}
