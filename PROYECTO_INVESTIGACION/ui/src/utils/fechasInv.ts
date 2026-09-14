// Utilidades de fechas para Proyectos de Investigación.
// Front: dd/mm/aaaa (y dd/mm/aaaa hh:mm:ss para novedades).
// API/BD: aaaa-mm-dd (con guiones: el backend parsea '%Y-%m-%d' al
// sincronizar informes parciales).

export function soloDigitos(texto: string): string {
  return (texto || '').replace(/\D/g, '');
}

// Formatea dígitos mientras se escribe -> dd/mm/aaaa
export function formatearDMAInput(texto: string): string {
  const d = soloDigitos(texto).slice(0, 8);
  if (d.length <= 2) return d;
  if (d.length <= 4) return `${d.slice(0, 2)}/${d.slice(2)}`;
  return `${d.slice(0, 2)}/${d.slice(2, 4)}/${d.slice(4)}`;
}

export function esFechaValidaDMA(fecha: string): boolean {
  const m = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec((fecha || '').trim());
  if (!m) return false;
  const dd = parseInt(m[1], 10);
  const mm = parseInt(m[2], 10);
  const aaaa = parseInt(m[3], 10);
  if (mm < 1 || mm > 12 || dd < 1 || dd > 31 || aaaa < 1900 || aaaa > 2100) return false;
  const dt = new Date(aaaa, mm - 1, dd);
  return dt.getFullYear() === aaaa && dt.getMonth() === mm - 1 && dt.getDate() === dd;
}

// dd/mm/aaaa -> aaaa-mm-dd (formato de envío a la API)
export function dmaToYMD(fecha: string): string {
  const [dd, mm, aaaa] = fecha.trim().split('/');
  return `${aaaa}-${mm}-${dd}`;
}

// 'aaaa-mm-dd' o 'aaaa/mm/dd' (+ opcional ' hh:mm:ss') -> dd/mm/aaaa
export function ymdToDMA(fecha: string | null | undefined): string {
  if (!fecha) return '';
  try {
    const parte = fecha.trim().split(' ')[0].replace(/\//g, '-');
    const p = parte.split('-');
    if (p.length === 3 && p[0].length === 4) return `${p[2]}/${p[1]}/${p[0]}`;
    return fecha;
  } catch {
    return fecha || '';
  }
}

// 'aaaa-mm-dd' (+ opcional hora) -> dd/mm/aaaa hh:mm:ss
export function ymdToDMAHora(fecha: string | null | undefined): string {
  if (!fecha) return '';
  try {
    const partes = fecha.trim().split(' ');
    const f = ymdToDMA(partes[0]);
    return partes.length > 1 ? `${f} ${partes[1]}` : f;
  } catch {
    return fecha || '';
  }
}

// dd/mm/aaaa -> aaaa-mm-dd (para el input nativo de calendario)
export function dmaToInputDate(fecha: string): string {
  const m = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec((fecha || '').trim());
  if (!m) return '';
  return `${m[3]}-${m[2]}-${m[1]}`;
}

// aaaa-mm-dd (input nativo) -> dd/mm/aaaa
export function inputDateToDMA(fecha: string): string {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec((fecha || '').trim());
  if (!m) return '';
  return `${m[3]}/${m[2]}/${m[1]}`;
}

// Compara dos fechas dd/mm/aaaa. Retorna -1, 0, 1.
export function compararDMA(a: string, b: string): number {
  const pa = a.trim().split('/').map(Number);
  const pb = b.trim().split('/').map(Number);
  const da = new Date(pa[2], pa[1] - 1, pa[0]).getTime();
  const db = new Date(pb[2], pb[1] - 1, pb[0]).getTime();
  if (da < db) return -1;
  if (da > db) return 1;
  return 0;
}

// Fecha y hora actual en formato dd/mm/aaaa hh:mm:ss (para descripciones de novedad)
export function ahoraDMAHora(): string {
  const n = new Date();
  const p = (x: number) => String(x).padStart(2, '0');
  return `${p(n.getDate())}/${p(n.getMonth() + 1)}/${n.getFullYear()} ${p(n.getHours())}:${p(n.getMinutes())}:${p(n.getSeconds())}`;
}
