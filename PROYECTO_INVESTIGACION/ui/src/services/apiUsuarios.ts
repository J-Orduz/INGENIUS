// Llamadas HTTP de gestión de usuarios (página de Configuración del SuperAdmin).
// Todas usan fetchAuth para inyectar el JWT propio; si el backend responde
// 401 el envoltorio intenta renovar la sesión antes de fallar.

import { API_BASE_URL } from '../auth/config';
import { fetchAuth } from '../auth/http';
import type { Origen, Rol } from '../auth/tipos';

/** Fila de GET /api/usuarios (usuario_a_diccionario del backend). */
export interface UsuarioAdmin {
  id: string;
  username: string;
  email: string | null;
  rol: Rol;
  origen: Origen;
  foto_url: string | null;
}

async function pedir<T>(ruta: string, init?: RequestInit): Promise<T> {
  const respuesta = await fetchAuth(`${API_BASE_URL}${ruta}`, init);
  const json = await respuesta.json().catch(() => ({}));
  if (!respuesta.ok) {
    const detalle = (json as { detail?: unknown })?.detail;
    const mensaje =
      typeof detalle === 'string'
        ? detalle
        : (detalle as { message?: string })?.message || `Error HTTP: ${respuesta.status}`;
    throw new Error(mensaje);
  }
  return json as T;
}

/** Lista todos los usuarios (el front excluye el de la sesión actual). */
export async function apiListarUsuarios(): Promise<UsuarioAdmin[]> {
  const json = await pedir<{ status: string; data: UsuarioAdmin[] }>('/api/usuarios');
  return json.data ?? [];
}

/** Cambia el rol de un usuario (PATCH /api/usuarios/{id}). */
export function apiActualizarRol(id: string, rol: Rol): Promise<{ data: UsuarioAdmin }> {
  return pedir<{ data: UsuarioAdmin }>(`/api/usuarios/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ rol }),
  });
}

/**
 * Cambia la contraseña de un usuario. `confirmacion` es la contraseña del
 * SuperAdmin en sesión: si es incorrecta el backend responde 400 y NO se
 * cambia nada (no se envía vacío cuando el SuperAdmin es LOCAL).
 */
export function apiCambiarPassword(
  id: string,
  nuevaPassword: string,
  confirmacion?: string
): Promise<{ data: UsuarioAdmin }> {
  return pedir<{ data: UsuarioAdmin }>(`/api/usuarios/${id}/password`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ nueva_password: nuevaPassword, confirmacion }),
  });
}

/** Sube la foto de perfil (archivo a disco + URL relativa en la BD). */
export async function apiSubirFoto(id: string, archivo: File): Promise<UsuarioAdmin> {
  const datos = new FormData();
  datos.append('archivo', archivo);
  const json = await pedir<{ data: UsuarioAdmin }>(`/api/usuarios/${id}/foto`, {
    method: 'POST',
    body: datos,
  });
  return json.data;
}

/** Elimina un usuario. El backend rechaza eliminarse a sí mismo. */
export function apiEliminarUsuario(id: string): Promise<{ data: { user: UsuarioAdmin } }> {
  return pedir<{ data: { user: UsuarioAdmin } }>(`/api/usuarios/${id}`, {
    method: 'DELETE',
  });
}

/**
 * URL utilizable en un <img> a partir de usuarios.foto_url:
 * - data: / http(s): → tal cual (foto de Microsoft);
 * - relativa (/api/...) → prefijo del backend;
 * - null → avatar por defecto.
 */
export function urlFotoUsuario(foto: string | null | undefined): string {
  if (!foto) return './AvatarDefecto.svg';
  if (foto.startsWith('data:') || foto.startsWith('http')) return foto;
  return `${API_BASE_URL}${foto.startsWith('/') ? '' : '/'}${foto}`;
}
