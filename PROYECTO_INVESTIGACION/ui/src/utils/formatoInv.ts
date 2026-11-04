// Formateo de valores (proyectos de investigación)

// 50000000 -> "$ 50.000.000,00"
export function formatearMoneda(valor: number | string | null | undefined): string {
  if (valor === null || valor === undefined || valor === '') return '';
  const n = Number(valor);
  if (Number.isNaN(n)) return String(valor);
  return `$ ${n.toLocaleString('es-CO', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

// Convierte texto con formato es-CO ("50.000.000,50") o crudo ("50000000.5")
// a número plano para enviar al backend/MySQL. Devuelve null si está vacío o no es número.
export function parseMoneda(texto: string | null | undefined): number | null {
  if (texto === null || texto === undefined) return null;
  let t = String(texto).replace(/[\s\u00a0$]/g, '');
  if (t === '') return null;
  let signo = '';
  if (t.startsWith('-')) { signo = '-'; t = t.slice(1); }
  else if (t.startsWith('+')) { t = t.slice(1); }
  if (t === '') return null;
  const soloMiles = (s: string, sep: string) => new RegExp(`^\\d{1,3}(\\${sep}\\d{3})+$`).test(s);
  if (t.includes(',') && t.includes('.')) {
    // El último separador es el decimal; el otro agrupa miles
    if (t.lastIndexOf(',') > t.lastIndexOf('.')) {
      t = t.replace(/\./g, '').replace(',', '.');
    } else {
      t = t.replace(/,/g, '');
    }
  } else if (t.includes(',')) {
    t = soloMiles(t, ',') ? t.replace(/,/g, '') : t.replace(',', '.');
  } else if (t.includes('.')) {
    // "50.000.000" -> miles; "50000000.0" o "1.5" -> decimal
    if (soloMiles(t, '.')) t = t.replace(/\./g, '');
  }
  const n = Number(signo + t);
  return Number.isFinite(n) ? n : null;
}

// Solo visualización: "50000000" -> "50.000.000" (punto=miles, coma=decimal).
// No altera el valor: parseMoneda lo devuelve tal cual al enviar.
export function formatearMiles(valor: number | string | null | undefined): string {
  if (valor === null || valor === undefined) return '';
  const t = String(valor).trim();
  if (t === '') return '';
  const n = parseMoneda(t);
  if (n === null) return t;
  return n.toLocaleString('es-CO', { maximumFractionDigits: 10 });
}
