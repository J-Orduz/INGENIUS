// Llamadas HTTP de configuración visual (paleta de colores e imágenes de la
// app). GET son públicos (el front los llama al montar); las mutaciones usan
// fetchAuth y el backend las restringe a ADMIN/SUPERADMIN.

import { API_BASE_URL } from '../auth/config';
import { fetchAuth } from '../auth/http';

// Paleta

/** Un color dentro de un grupo de la UI. */
export interface ColorPaleta {
  variable: string;
  etiqueta: string;
  original: string;
  actual: string;
}

export interface GrupoPaleta {
  grupo: string;
  colores: ColorPaleta[];
}

/** Respuesta de GET /api/config/paleta. */
export interface PaletaApp {
  grupos: GrupoPaleta[];
  /** Valores efectivos (personalizados o originales). */
  colores: Record<string, string>;
  /** Paleta original de variables.css (para comparar/restablecer). */
  original: Record<string, string>;
  /** true si el Admin guardó una paleta personalizada. */
  personalizada: boolean;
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

/** Paleta efectiva (pública). */
export function apiObtenerPaleta(): Promise<PaletaApp> {
  return pedir<PaletaApp>('/api/config/paleta');
}

/** Guarda la paleta personalizada (ADMIN). */
export function apiGuardarPaleta(colores: Record<string, string>): Promise<PaletaApp> {
  return pedir<PaletaApp>('/api/config/paleta', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ colores }),
  });
}

/** Vuelve a la paleta original (ADMIN). */
export function apiRestablecerPaleta(): Promise<PaletaApp> {
  return pedir<PaletaApp>('/api/config/paleta/restablecer', { method: 'POST' });
}

/**
 * Aplica una paleta al documento (mismas variables que variables.css :root).
 * El front la usa al montar (paleta guardada) y en vista previa al editar.
 */
export function aplicarPaleta(colores: Record<string, string>): void {
  const raiz = document.documentElement;
  Object.entries(colores).forEach(([variable, valor]) => {
    raiz.style.setProperty(variable, valor);
  });
}

// Imágenes

/** Fila de GET /api/config/imagenes (metadatos del backend). */
export interface ImagenApp {
  nombre: string;
  categoria: 'general' | 'icono';
  descripcion: string;
  existe: boolean;
  ancho: number | null;
  alto: number | null;
  /** Tamaño recomendado (propio si existe, si no el de la referencia). */
  sugerido_ancho: number;
  sugerido_alto: number;
  /** URL relativa (/fondo.png) para el <img>. */
  url: string;
}

/** Catálogo público de imágenes (con filtro opcional por categoría). */
export function apiListarImagenes(categoria?: 'general' | 'icono'): Promise<ImagenApp[]> {
  const qs = categoria ? `?categoria=${categoria}` : '';
  return pedir<ImagenApp[]>(`/api/config/imagenes${qs}`);
}

/** Reemplaza la imagen conservando el mismo nombre (ADMIN). */
export async function apiSubirImagen(nombre: string, archivo: File): Promise<ImagenApp> {
  const datos = new FormData();
  datos.append('archivo', archivo);
  return pedir<ImagenApp>(`/api/config/imagenes/${encodeURIComponent(nombre)}`, {
    method: 'PUT',
    body: datos,
  });
}

/**
 * URL para <img> con "cache-busting": tras reemplazar un archivo con el
 * mismo nombre el navegador serviría la copia en caché, así que se agrega
 * un parámetro de versión.
 */
export function urlImagen(imagen: ImagenApp, version?: number): string {
  return version ? `${imagen.url}?v=${version}` : imagen.url;
}
