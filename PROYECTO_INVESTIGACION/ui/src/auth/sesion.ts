// Sesión de la aplicación: persistencia en localStorage, control de vigencia
// del JWT propio (8 h) y renovación silenciosa con Microsoft cuando vence.

import { CLAVE_SESION } from './config';
import { apiMicrosoft } from './apiAuth';
import type { RespuestaAuth } from './apiAuth';
import {
  definirTokenMsal,
  limpiarCachéMsal,
  renovarMicrosoftSilencioso,
  restaurarCachéMsalDesdeBackend,
  sincronizarCachéMsal,
} from './msal';
import type { Sesion } from './tipos';

const MARGEN_VIGENCIA_MS = 30_000; // renueva 30 s antes de que venza

/** Extrae los claims de un JWT (payload en base64url) sin verificarlos. */
export function decodificarJwt(token: string): Record<string, unknown> | null {
  try {
    const payload = token.split('.')[1];
    if (!payload) return null;
    const base64 = payload.replace(/-/g, '+').replace(/_/g, '/');
    const relleno = '='.repeat((4 - (base64.length % 4)) % 4);
    return JSON.parse(atob(base64 + relleno));
  } catch {
    return null;
  }
}

function vigenciaDe(token: string, respaldoSegundos: number): number {
  const claims = decodificarJwt(token);
  if (claims && typeof claims.exp === 'number') return claims.exp * 1000;
  return Date.now() + respaldoSegundos * 1000;
}

/** Construye la sesión a partir de la respuesta de /api/auth/*. */
export function construirSesion(respuesta: RespuestaAuth): Sesion {
  const sesion: Sesion = {
    access_token: respuesta.access_token,
    expira_en: vigenciaDe(respuesta.access_token, respuesta.expires_in ?? 28800),
    user: respuesta.user,
  };
  if (respuesta.msal_token) {
    sesion.msal_token = respuesta.msal_token;
    sesion.msal_expira_en = vigenciaDe(
      respuesta.msal_token,
      respuesta.msal_expires_in ?? 0
    );
  }
  return sesion;
}

/** Sesión sin token: el invitado solo consulta lecturas (son públicas). */
export function sesionInvitado(): Sesion {
  return {
    access_token: null,
    expira_en: 0,
    invitado: true,
    user: {
      id: 'invitado',
      username: 'Invitado',
      email: null,
      rol: 'INVITADO',
      origen: 'LOCAL',
      foto_url: null,
    },
  };
}

export function obtenerSesion(): Sesion | null {
  try {
    const crudo = window.localStorage.getItem(CLAVE_SESION);
    if (!crudo) return null;
    const sesion = JSON.parse(crudo) as Sesion;
    if (!sesion || !sesion.user || !sesion.user.rol) return null;
    return sesion;
  } catch {
    return null;
  }
}

/** Guarda la sesión y sincroniza el token de 90 días con la caché de MSAL. */
export function guardarSesion(sesion: Sesion): void {
  window.localStorage.setItem(CLAVE_SESION, JSON.stringify(sesion));
  definirTokenMsal(sesion.msal_token ?? null);
}

export function limpiarSesion(): void {
  window.localStorage.removeItem(CLAVE_SESION);
  definirTokenMsal(null);
}

/** true si el JWT propio de 8 horas ya venció (o está por vencer). */
export function sesionVencida(sesion: Sesion): boolean {
  if (!sesion.access_token || sesion.invitado) return false;
  return Date.now() >= sesion.expira_en - MARGEN_VIGENCIA_MS;
}

/**
 * Renueva la sesión cuando el JWT de 8 horas venció, usando el refresh
 * token de Microsoft guardado en el almacén seguro del SO. Devuelve true
 * si se obtuvo una sesión nueva; false si hay que volver al login.
 */
export async function renovarSesion(): Promise<boolean> {
  const sesion = obtenerSesion();
  if (!sesion || !sesion.access_token || sesion.invitado) return false;
  if (sesion.user.origen !== 'OAUTH' || !sesion.msal_token) return false;
  if (sesion.msal_expira_en && Date.now() >= sesion.msal_expira_en) return false;

  definirTokenMsal(sesion.msal_token);
  await restaurarCachéMsalDesdeBackend();

  const idToken = await renovarMicrosoftSilencioso();
  if (!idToken) return false;

  try {
    const respuesta = await apiMicrosoft(idToken);
    // La BD no guarda la foto de Graph: se conserva la que ya tuviera la
    // sesión anterior para no perder el avatar en cada renovación.
    const anterior = obtenerSesion();
    if (!respuesta.user.foto_url && anterior?.user.foto_url) {
      respuesta.user.foto_url = anterior.user.foto_url;
    }
    guardarSesion(construirSesion(respuesta));
    await sincronizarCachéMsal();
    return true;
  } catch (error) {
    console.warn('No se pudo canjear el token de Microsoft renovado:', error);
    return false;
  }
}

/** Cierra la sesión: borra el JWT, la caché local y la respaldada en keyring. */
export async function cerrarSesionCompleta(): Promise<void> {
  const sesion = obtenerSesion();
  const eraMicrosoft = sesion?.user.origen === 'OAUTH';
  // Primero la caché de MSAL (necesita el token de 90 días todavía en vigor),
  // después el JWT propio.
  if (eraMicrosoft) await limpiarCachéMsal();
  limpiarSesion();
}
