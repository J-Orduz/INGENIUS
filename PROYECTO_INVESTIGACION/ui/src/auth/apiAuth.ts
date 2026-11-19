// Llamadas HTTP del módulo de autenticación (sin cabecera Authorization:
// son endpoints públicos o se les pasa el token a mano).

import { API_BASE_URL } from './config';
import type { UsuarioSesion } from './tipos';

/** Respuesta de POST /api/auth/login | /register | /microsoft. */
export interface RespuestaAuth {
  access_token: string;
  token_type: string;
  expires_in: number;
  msal_token?: string;
  msal_expires_in?: number;
  user: UsuarioSesion;
}

async function pedir<T>(ruta: string, init?: RequestInit): Promise<T> {
  const respuesta = await fetch(`${API_BASE_URL}${ruta}`, init);
  const json = await respuesta.json().catch(() => ({}));
  if (!respuesta.ok) {
    const detalle = (json as any)?.detail;
    const mensaje =
      typeof detalle === 'string'
        ? detalle
        : (detalle as any)?.message || `Error HTTP: ${respuesta.status}`;
    throw new Error(mensaje);
  }
  return json as T;
}

const jsonBody = (datos: unknown): RequestInit => ({
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(datos),
});

export function apiLogin(username: string, password: string): Promise<RespuestaAuth> {
  return pedir<RespuestaAuth>('/api/auth/login', jsonBody({ username, password }));
}

export function apiRegister(username: string, password: string): Promise<RespuestaAuth> {
  return pedir<RespuestaAuth>('/api/auth/register', jsonBody({ username, password }));
}

export function apiMicrosoft(id_token: string): Promise<RespuestaAuth> {
  return pedir<RespuestaAuth>('/api/auth/microsoft', jsonBody({ id_token }));
}

export interface ConfigMicrosoft {
  client_id: string | null;
  authority: string;
}

/** clientId + authority para crear la instancia de MSAL (fuente: .env del backend). */
export function apiConfigMicrosoft(): Promise<ConfigMicrosoft> {
  return pedir<ConfigMicrosoft>('/api/auth/microsoft-config');
}

// ---------------------------------------------------------------------
// Caché MSAL en el almacén seguro del sistema operativo (Credential Manager)
// ---------------------------------------------------------------------

const authMs = (token: string): Record<string, string> => ({
  Authorization: `Bearer ${token}`,
});

/** Devuelve la caché serializada del usuario, o null si aún no existe. */
export async function apiLeerCacheMsal(token: string): Promise<string | null> {
  const respuesta = await fetch(`${API_BASE_URL}/api/auth/msal-cache`, {
    headers: authMs(token),
  });
  if (!respuesta.ok) return null;
  const json = (await respuesta.json().catch(() => ({}))) as { cache?: string | null };
  return json.cache ?? null;
}

/** Serializa la caché de MSAL (incluido el refresh token) en el backend. */
export async function apiGuardarCacheMsal(token: string, cache: string): Promise<void> {
  await fetch(`${API_BASE_URL}/api/auth/msal-cache`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json', ...authMs(token) },
    body: JSON.stringify({ cache }),
  });
}

/** Elimina la caché del backend (al cerrar sesión). */
export async function apiEliminarCacheMsal(token: string): Promise<void> {
  await fetch(`${API_BASE_URL}/api/auth/msal-cache`, {
    method: 'DELETE',
    headers: authMs(token),
  });
}
