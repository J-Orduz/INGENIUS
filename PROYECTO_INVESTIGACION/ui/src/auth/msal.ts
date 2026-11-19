// Integración con Microsoft Entra ID vía MSAL (@azure/msal-browser) y
// persistencia de su caché en el almacén seguro del sistema operativo.
//
// MSAL (SPA) guarda su caché —incluido el refresh token de Microsoft, con
// vigencia de hasta 90 días— en el almacenamiento del navegador. Esta capa
// serializa esa caché y la respalda en el backend, que la guarda con la
// librería `keyring` (Credential Manager en Windows), de modo que la
// renovación silenciosa de credenciales siga funcionando cuando la sesión
// propia de 8 horas venza, incluso tras reiniciar la aplicación.

import { PublicClientApplication } from '@azure/msal-browser';
import type { AuthenticationResult, Configuration } from '@azure/msal-browser';
import { apiConfigMicrosoft, apiEliminarCacheMsal, apiGuardarCacheMsal, apiLeerCacheMsal } from './apiAuth';

/** Scopes OIDC: openid/profile/email + offline_access (refresh token). */
export const SCOPES_MSAL = ['openid', 'profile', 'email', 'offline_access'];

/** Todas las claves que MSAL usa en el almacenamiento del navegador. */
const PREFIJO_CLAVES_MSAL = 'msal';

let creando: Promise<PublicClientApplication> | null = null;

/** Token de 90 días que abre la caché respaldada en el backend. */
let tokenMsal: string | null = null;

export function definirTokenMsal(token: string | null): void {
  tokenMsal = token;
}

// Serialización de la caché de MSAL

/**
 * Recolecta recursivamente los nombres de clave referenciados en un valor
 * JSON de MSAL (los índices guardan arrays con las claves de credenciales).
 * Solo se agregan claves que realmente existen en el almacenamiento.
 */
function recolectarReferencias(datos: unknown, todas: string[], destino: Set<string>): void {
  if (typeof datos === 'string') {
    if (todas.includes(datos)) destino.add(datos);
  } else if (Array.isArray(datos)) {
    for (const item of datos) recolectarReferencias(item, todas, destino);
  } else if (datos !== null && typeof datos === 'object') {
    for (const item of Object.values(datos)) recolectarReferencias(item, todas, destino);
  }
}

/**
 * Todas las claves de la caché de MSAL: los índices `msal.*` Y las
 * credenciales que estos referencian (refresh token, id token, cuenta),
 * que el navegador guarda con claves propias —p. ej.
 * "<homeAccountId>-<entorno>-refreshtoken-…"— sin prefijo "msal".
 * Sin incluirlas, el respaldo al backend no llevaría el refresh token
 * y la renovación silenciosa de 90 días fallaría en otra máquina.
 */
function clavesMsal(): string[] {
  const claves = new Set<string>();
  const todas = Object.keys(window.localStorage);
  for (const clave of todas) {
    if (clave.startsWith(PREFIJO_CLAVES_MSAL)) claves.add(clave);
  }
  // Índices "msal.account.keys" y "msal.token.keys.<client_id>": su valor
  // JSON contiene los nombres exactos de las claves de credenciales.
  for (const clave of [...claves]) {
    const valor = window.localStorage.getItem(clave);
    if (!valor) continue;
    try {
      recolectarReferencias(JSON.parse(valor), todas, claves);
    } catch {
      // Valor no JSON (p. ej. la cuenta activa): no hay referencias que leer.
    }
  }
  return [...claves];
}

/** Caché de MSAL serializada (texto plano, la consumirá el backend). */
function serializarCaché(): string {
  const datos: Record<string, string> = {};
  for (const clave of clavesMsal()) {
    const valor = window.localStorage.getItem(clave);
    if (valor !== null) datos[clave] = valor;
  }
  return JSON.stringify(datos);
}

function restaurarCaché(serializada: string): void {
  let datos: Record<string, string>;
  try {
    datos = JSON.parse(serializada);
  } catch {
    return;
  }
  // Claves de credenciales referenciadas por los índices del respaldo
  // (no empiezan con "msal"): refresh token, id token y cuenta.
  const referenciadas = new Set<string>();
  for (const [clave, valor] of Object.entries(datos)) {
    if (!clave.startsWith(PREFIJO_CLAVES_MSAL) || typeof valor !== 'string') continue;
    try {
      recolectarReferencias(JSON.parse(valor), Object.keys(datos), referenciadas);
    } catch {
      // Índice ilegible: se ignoran sus referencias.
    }
  }
  // Se repone desde cero para no dejar claves obsoletas de versiones previas.
  for (const clave of clavesMsal()) window.localStorage.removeItem(clave);
  for (const [clave, valor] of Object.entries(datos)) {
    if (
      typeof valor === 'string' &&
      (clave.startsWith(PREFIJO_CLAVES_MSAL) || referenciadas.has(clave))
    ) {
      window.localStorage.setItem(clave, valor);
    }
  }
}

/** Respala la caché actual de MSAL en el backend (→ keyring del SO). */
export async function sincronizarCachéMsal(): Promise<void> {
  if (!tokenMsal) return;
  try {
    await apiGuardarCacheMsal(tokenMsal, serializarCaché());
  } catch (error) {
    console.warn('No se pudo respaldar la caché de Microsoft:', error);
  }
}

/**
 * Carga en el navegador la caché respaldada en el backend. Solo actúa si el
 * navegador no tiene caché (nueva máquina, datos borrados...), para no
 * pisar una versión más frescha ya presente.
 */
export async function restaurarCachéMsalDesdeBackend(): Promise<void> {
  if (!tokenMsal || clavesMsal().length > 0) return;
  try {
    const serializada = await apiLeerCacheMsal(tokenMsal);
    if (serializada) restaurarCaché(serializada);
  } catch (error) {
    console.warn('No se pudo recuperar la caché de Microsoft:', error);
  }
}

/** Borra la caché de MSAL en el navegador y en el backend (al cerrar sesión). */
export async function limpiarCachéMsal(): Promise<void> {
  const token = tokenMsal;
  tokenMsal = null;
  for (const clave of clavesMsal()) window.localStorage.removeItem(clave);
  if (token) {
    try {
      await apiEliminarCacheMsal(token);
    } catch (error) {
      console.warn('No se pudo eliminar la caché de Microsoft del backend:', error);
    }
  }
}

// Instancia de MSAL

async function crearInstancia(): Promise<PublicClientApplication> {
  const configuracion = await apiConfigMicrosoft();
  if (!configuracion.client_id) {
    throw new Error(
      'Microsoft no está configurado: defina AZURE_CLIENT_ID en el archivo .env del backend.'
    );
  }
  const opciones: Configuration = {
    auth: {
      clientId: configuracion.client_id,
      authority: configuracion.authority,
      redirectUri: window.location.origin,
      navigateToLoginRequestUrl: false,
    },
    cache: {
      // La caché (con el refresh token) vive en localStorage: es la que
      // serializamos hacia el almacén seguro del SO.
      cacheLocation: 'localStorage',
      storeAuthStateInCookie: false,
    },
  };

  const app = new PublicClientApplication(opciones);
  await app.initialize();
  return app;
}

export function obtenerMsal(): Promise<PublicClientApplication> {
  if (!creando) {
    creando = crearInstancia()
      .then((app) => {
        return app;
      })
      .catch((error) => {
        creando = null; // permite reintentar (p. ej. si el backend estaba caído)
        throw error;
      });
  }
  return creando;
}

// Flujos de autenticación

/**
 * Login interactivo en ventana emergente. Devuelve el id_token que el
 * backend valida contra Entra ID. La caché resultante se respalda después,
 * cuando el backend entrega el token de 90 días (sincronizarCachéMsal).
 */
export async function loginMicrosoft(): Promise<string> {
  const app = await obtenerMsal();
  // prompt='select_account' fuerza el selector de cuentas de Microsoft: sin
  // él, la sesión existente de login.microsoftonline.com entra directo con la
  // última cuenta usada y no permite iniciar con otra.
  const resultado: AuthenticationResult = await app.loginPopup({
    scopes: SCOPES_MSAL,
    prompt: 'select_account',
  });
  if (resultado.account) app.setActiveAccount(resultado.account);
  return resultado.idToken;
}

/**
 * Renovación invisible: usa el refresh token de la caché para obtener un
 * id_token nuevo sin mostrar el login. Devuelve null si no es posible
 * (caché vacía, refresh token vencido o red caída).
 */
export async function renovarMicrosoftSilencioso(): Promise<string | null> {
  try {
    const app = await obtenerMsal();
    const cuentas = app.getAllAccounts();
    if (cuentas.length === 0) return null;
    const cuenta = app.getActiveAccount() ?? cuentas[0];
    const resultado: AuthenticationResult = await app.acquireTokenSilent({
      scopes: SCOPES_MSAL,
      account: cuenta,
    });
    if (resultado.account) app.setActiveAccount(resultado.account);
    // El refresh token rotó: se vuelve a respaldar en el backend.
    await sincronizarCachéMsal();
    return resultado.idToken;
  } catch (error) {
    console.warn('No fue posible renovar la sesión de Microsoft en silencio:', error);
    return null;
  }
}

/**
 * Foto de perfil de Microsoft (Microsoft Graph → /me/photo/$value) como
 * data-URL. Best effort: si la app no tiene permiso de User.Read o Graph
 * no responde, devuelve null y el front usa el avatar por defecto.
 */
export async function obtenerFotoMicrosoft(): Promise<string | null> {
  try {
    const app = await obtenerMsal();
    const cuentas = app.getAllAccounts();
    const cuenta = app.getActiveAccount() ?? cuentas[0];
    if (!cuenta) return null;

    const resultado = await app.acquireTokenSilent({
      scopes: ['User.Read'],
      account: cuenta,
    });
    const respuesta = await fetch('https://graph.microsoft.com/v1.0/me/photo/$value', {
      headers: { Authorization: `Bearer ${resultado.accessToken}` },
    });
    if (!respuesta.ok) return null;

    const blob = await respuesta.blob();
    return await new Promise<string | null>((resolve) => {
      const lector = new FileReader();
      lector.onloadend = () =>
        resolve(typeof lector.result === 'string' ? lector.result : null);
      lector.onerror = () => resolve(null);
      lector.readAsDataURL(blob);
    });
  } catch (error) {
    console.warn('No se pudo obtener la foto de perfil de Microsoft:', error);
    return null;
  }
}
