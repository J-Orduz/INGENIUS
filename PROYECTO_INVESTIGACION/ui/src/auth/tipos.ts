// Tipos y helpers de roles del módulo de autenticación.
// Los valores de rol/origen coinciden con los del backend (mayúsculas).

export type Rol = 'INVITADO' | 'ADMIN' | 'SUPERADMIN';
export type Origen = 'LOCAL' | 'OAUTH';

export interface UsuarioSesion {
  id: string;
  username: string;
  email: string | null;
  rol: Rol;
  origen: Origen;
  foto_url: string | null;
}

export interface Sesion {
  /** JWT propio de 8 horas. null solo para el invitado sin registro. */
  access_token: string | null;
  /** Instante (epoch ms) en que vence el JWT propio. 0 = no aplica. */
  expira_en: number;
  /** JWT de 90 días que abre la caché MSAL en el backend (solo OAUTH). */
  msal_token?: string;
  msal_expira_en?: number;
  user: UsuarioSesion;
  /** true cuando el usuario eligió "Continuar como invitado". */
  invitado?: boolean;
}

/** Admin y SuperAdmin ven "Actualizar" y los botones de exportación. */
export const esAdmin = (rol?: string | null): boolean =>
  rol === 'ADMIN' || rol === 'SUPERADMIN';

/** Solo SuperAdmin gestiona usuarios. */
export const esSuperAdmin = (rol?: string | null): boolean => rol === 'SUPERADMIN';

/** Avatar por defecto para usuarios locales (sin foto de Microsoft). */
export const AVATAR_POR_DEFECTO = './AvatarDefecto.svg';
