// Configuración compartida del módulo de autenticación.
// API_BASE_URL vive aquí (y no en services/api) para que los módulos de
// auth no dependan de la capa de servicios y no se creen ciclos.

export const API_BASE_URL = 'http://localhost:8001';

// Clave de la sesión en localStorage (JWT propio + datos del usuario).
export const CLAVE_SESION = 'uifi_sesion';

// Evento que se dispara cuando la sesión deja de ser válida (JWT vencido
// y no fue posible renovarlo en silencio): App vuelve a mostrar el login.
export const EVENTO_SESION_FINALIZADA = 'uifi-sesion-finalizada';
