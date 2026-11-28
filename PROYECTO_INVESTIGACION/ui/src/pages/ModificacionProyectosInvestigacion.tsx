import React, { useState, useEffect } from 'react';
import {
  obtenerProyectosInvestigacion, obtenerProyectoInvestigacionPorId, crearProyectoInvestigacion, actualizarProyectoInvestigacion,
  asociarCoinvestigadores, asociarEstudiantes, asociarSemilleros, asociarGrupos, obtenerInvestigadores, crearInvestigador,
  obtenerEstudiantes, crearEstudiante, obtenerTodosLosGrupos, obtenerSemilleros, crearSemillero, obtenerTiposProductosInv, crearTipoProductoInv,
  guardarProductosEsperados, guardarProductosEntregados, obtenerTiposNovedad, crearNovedad, actualizarInformeParcial,
  extraerProyectoDesdePdf, obtenerCatalogoOds, obtenerCatalogoLineasInvestigacion, obtenerTodosLosProyectos,
  asociarOds, asociarLineasInvestigacion, asociarFinanciadores, asociarProyectosCurriculares, asociarImpactos,
  obtenerCatalogoFinanciadores, crearFinanciador, obtenerCatalogoTiposImpacto
} from '../services/api';
import type { ProyectoInvestigacion, Investigador, Estudiante, GrupoCompleto, Semillero, TipoProductoInv, TipoNovedad,
  OdsItem, LineaInvestigacionItem, ProyectoCurricular, FinanciadorCatalogo, TipoImpactoCatalogo } from '../services/api';
import AutocompleteInv from '../components/AutocompleteInv';
import type { AutocompleteItem } from '../components/AutocompleteInv';
import FechaInput from '../components/FechaInput';
import {esFechaValidaDMA, dmaToYMD, ymdToDMA, ymdToDMAHora, compararDMA, ahoraDMAHora} from '../utils/fechasInv';
import { formatearMoneda, formatearMiles, parseMoneda } from '../utils/formatoInv';
import '../styles/ModificacionProyectos.css';
import '../styles/ProyectosInvestigacion.css';
import '../styles/ModificacionProyectosInvestigacion.css';

interface ModificacionProyectosInvestigacionProps {
  onNavigate: (page: string) => void;
}

type Vista = 'lista' | 'crear' | 'modificar';
type TipoNovedadKey =
  | 'prorroga' | 'cancelacion' | 'suspension' | 'cambio_productos'
  | 'vinculacion_est' | 'desvinculacion_est' | 'cierre' | 'informes'
  | 'cambio_estado' | 'generica';

interface ProductoSel {
  tipoId: string;
  nombre: string;
  cantidad: number;
}

interface EntregadoSel {
  tipoId: string;
  nombreTipo: string;
  nombreProducto: string;
}

// Fila editable de la tabla de financiadores (sección 3 de la ficha)
interface FinancFila {
  nombre: string;
  dinero: string;
  especie: string;
  montoTotal: string;
}

// Fila editable de la tabla de impactos (sección 13 de la ficha):
// tipo de impacto (del catálogo TIPOS_IMPACTO o texto libre que el back crea
// al guardar), tipo de plazo (viene del check del PDF) y justificación
interface ImpactoFila {
  nombre: string;
  plazo: string;
  justificacion: string;
}

// Valores del CHECK de IMPACTOS_PROYECTO_INVESTIGACION.tipo_plazo
const PLAZOS_IMPACTO = ['Corto Plazo', 'Mediano Plazo', 'Largo Plazo'];

// Opciones fijas de TIPOS_PROYECTOS_INVESTIGACION y SUBTIPOS_PROYECTOS_INVESTIGACION
const OPCIONES_TIPO_PROYECTO = ['Proyectos Internos', 'Proyectos Externos'];
const OPCIONES_SUBTIPO_PROYECTO = ['Recursos en Especie', 'Recursos en Dinero'];

// Normaliza un nombre para comparar: sin tildes, minúsculas y sin espacios, más sin
// el prefijo numérico del PDF ("2 - Hambre Cero" -> "hambrecero"). Sin espacios
// y en la BD están separadas ("Infraestructuras resilientes").
function normAsociado(s: string): string {
  return quitarTildes((s || '').replace(/^\s*\d+\s*[-–—.:)]+\s*/, '').trim().toLowerCase()).replace(/\s+/g, '');
}

// Resuelve el texto del PDF contra las (dos) opciones del catálogo
function resolverOpcionCatalogo(valor: string, opciones: string[]): string {
  const v = normAsociado(valor);
  if (!v) return '';
  for (const op of opciones) {
    const n = normAsociado(op);
    if (v === n) return op;
    if (n.includes('interno') && v.includes('interno')) return op;
    if (n.includes('externo') && v.includes('externo')) return op;
    if (n.includes('especie') && v.includes('especie')) return op;
    if (n.includes('dinero') && v.includes('dinero')) return op;
  }
  return '';
}

const CODIGO_REGEX = /^[A-Z0-9]+-\d{4}-\d+$/;
const CONVOCATORIA_REGEX = /^[A-Z0-9]+-\d{4}$/;

function quitarTildes(texto: string): string {
  try {
    return texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  } catch {
    return texto;
  }
}

// Normalización de nombres de tipos de producto: minúsculas, sin tildes, espacios simples
function normProducto(s: string): string {
  return quitarTildes((s || '').trim().toLowerCase()).replace(/\s+/g, ' ');
}

// Quita sufijos entre paréntesis: "Trabajo de Maestría Aprobada(TM_B)" -> "trabajo de maestria aprobada"
function quitarParentesis(s: string): string {
  // "InformesTécnicos(INF)" llega pegado sin espacio: separar por cambio de mayúscula
  const conEspacios = (s || '').replace(/([a-záéíóúñü])([A-ZÁÉÍÓÚÑÜ])/g, '$1 $2');
  return normProducto(conEspacios).replace(/\s*\([^)]*\)\s*/g, ' ').replace(/\s+/g, ' ').trim();
}

// Alias de nombres que salen en los PDFs (Minciencias) -> nombre canónico del catálogo
const PRODUCTO_ALIASES: Record<string, string> = {
  'trabajo de maestria': 'direccion de trabajo de maestria o especializacion',
  'trabajo de maestria aprobada': 'direccion de trabajo de maestria o especializacion',
  'trabajo de grado de maestria': 'direccion de trabajo de maestria o especializacion',
  'trabajo de grado': 'direccion de trabajo de grado de pregrado',
  'trabajo de grado de pregrado': 'direccion de trabajo de grado de pregrado',
  'tesis de maestria': 'direccion de trabajo de maestria o especializacion',
  'tesis de doctorado': 'direccion de tesis de doctorado',
  'tesis doctoral': 'direccion de tesis de doctorado',
  'softwares': 'software',
  'software': 'software',
  'articulos de investigacion': 'articulo de investigacion',
  'libros de investigacion': 'libro de investigacion',
  'notas cientificas': 'notas cientificas',
  'eventos cientificos': 'evento cientifico',
  'documentos de trabajo': 'documento de trabajo',
  'informes tecnicos parciales': 'informe tecnico parcial',
  'informes tecnicos': 'informe tecnico parcial',
  'informes tecnicos finales': 'informe tecnico final',
  'informes finales de investigacion': 'informe final de investigacion',
  'informesfinalesdeinvestigacion': 'informe final de investigacion',
  'informes finales de investigacion (ifi)': 'informe final de investigacion',
  'informes finales de investigacion(ifi)': 'informe final de investigacion',
  'informesfinalesdeinvestigacion(ifi)': 'informe final de investigacion',
  'productos tecnologicos': 'producto tecnologico patentado',
  'prototipos industriales': 'prototipo industrial',
  'plantas piloto': 'planta piloto',
  'disenos industriales': 'diseno industrial',
  'capitulos de libro de investigacion': 'capitulo de libro de investigacion'
};

function _stemi(t: string): string {
  return t.length > 4 && t.endsWith('s') ? t.slice(0, -1) : t;
}

const _STOPWORDS = new Set([
  'de', 'la', 'el', 'en', 'con', 'por', 'y', 'o', 'a', 'al', 'del', 'los', 'las',
  'un', 'una', 'unos', 'unas', 'e', 'u', 'su', 'sus', 'para', 'se', 'que', 'no'
]);

function _tokensProducto(s: string): Set<string> {
  const set = new Set<string>();
  for (const t of (s || '').split(/\s+/)) {
    const c = _stemi(t.replace(/[^a-z0-9]/g, ''));
    if (c.length > 2 && !_STOPWORDS.has(c)) set.add(c);
  }
  return set;
}

// Busca el tipo de producto del catálogo que corresponde al nombre extraído del PDF
// (con sufijos "(TM_B)", "(SF)", "(ART_C)"...) sin crear tipos nuevos con basura entre paréntesis.
function encontrarTipoProducto(nombre: string, lista: TipoProductoInv[]): TipoProductoInv | undefined {
  const limpio = quitarParentesis(nombre);
  const exacto = lista.find((t) => normProducto(t.nombre_tipo_producto) === limpio);
  if (exacto) return exacto;
  const alias = PRODUCTO_ALIASES[limpio];
  if (alias) {
    const t = lista.find((x) => normProducto(x.nombre_tipo_producto) === alias);
    if (t) return t;
  }
  // coincidencia por tokens (singulares/plurales): "Softwares" -> "Software"
  const tok = _tokensProducto(limpio);
  let mejor: TipoProductoInv | undefined;
  let mejorScore = 0;
  for (const x of lista) {
    const xt = _tokensProducto(normProducto(x.nombre_tipo_producto));
    let inter = 0;
    tok.forEach((t) => { if (xt.has(t)) inter++; });
    const score = inter / Math.max(tok.size, xt.size);
    if (score >= 0.5 && score > mejorScore) { mejorScore = score; mejor = x; }
  }
  return mejor;
}

// Núcleo del nombre de un grupo: quita prefijos (siglas "SES - ", "Grupo de",
// "Grupo de Investigación", etc.) para poder comparar nombres equivalentes.
function nucleoGrupo(s: string): string {
  let t = normProducto(s);
  t = t.replace(/^[a-zà-öø-ÿ]{1,6}\s*[-–—]\s*/, ' ');
  t = t.replace(
    /^(grupo de investigacion|grupo de investigaciones|grupo interdisciplinario|grupo interfacultades|grupo de ciencias|grupo de|grupo|semillero de investigacion|semillero de|semillero|centro de investigacion|centro de|centro|instituto|unidad de)\s+/g,
    ' '
  );
  return t.replace(/\s+/g, ' ').trim();
}

function encontrarGrupo(nombre: string, lista: GrupoCompleto[]): GrupoCompleto | undefined {
  const limpio = normProducto(nombre);
  const core = nucleoGrupo(nombre);
  const exacto = lista.find((g) => normProducto(g.nombre_grupo) === limpio);
  if (exacto) return exacto;
  const porNucleo = lista.find((g) => nucleoGrupo(g.nombre_grupo) === core);
  if (porNucleo) return porNucleo;
  // coincidencia por tokens: "SES - Sistemas Empresariales y Sociales"
  // -> "Grupo de Sistemas Empresariales y Sociales"
  const tok = _tokensProducto(core);
  let mejor: GrupoCompleto | undefined;
  let mejorScore = 0;
  for (const g of lista) {
    const gt = _tokensProducto(nucleoGrupo(g.nombre_grupo));
    let inter = 0;
    tok.forEach((t) => { if (gt.has(t)) inter++; });
    const score = inter / Math.max(tok.size, gt.size);
    if (score >= 0.5 && score > mejorScore) { mejorScore = score; mejor = g; }
  }
  return mejor;
}

function clasificarTipoNovedad(nombre: string): TipoNovedadKey {
  const n = quitarTildes((nombre || '').toUpperCase());
  if (n.includes('DESVINCULA')) return 'desvinculacion_est';
  if (n.includes('VINCULA')) return 'vinculacion_est';
  if (n.includes('PRORROGA')) return 'prorroga';
  if (n.includes('CANCELA')) return 'cancelacion';
  if (n.includes('SUSPEN')) return 'suspension';
  if (n.includes('PRODUCTO')) return 'cambio_productos';
  if (n.includes('CIERRE') || n.includes('CIERRO')) return 'cierre';
  if (n.includes('INFORME')) return 'informes';
  if (n.includes('ESTADO')) return 'cambio_estado';
  return 'generica';
}

// Qué grupos de fechas/actas exige y muestra cada tipo de novedad:
// - Informes Parciales: ninguno (van en blanco, la BD los permite nulos).
// - Cambio de estado: solo Vigente exige el par del consejo; el resto, ninguno.
// - Cierre: solo el par del comité (usa sus propios campos fechaCierre/numActaCierre).
// - Demás tipos: consejo y comité.
function requiereGrupoConsejo(key: TipoNovedadKey, estadoSel: string): boolean {
  if (key === 'informes') return false;
  if (key === 'cierre') return false;
  if (key === 'cambio_estado') return estadoSel === 'VIGENTE';
  return true;
}

function requiereGrupoComite(key: TipoNovedadKey): boolean {
  if (key === 'informes') return false;
  if (key === 'cierre') return false;
  if (key === 'cambio_estado') return false;
  return true;
}

function getEstadoClass(estado: string): string {
  switch (estado) {
    case 'VIGENTE': return 'estado-vigente';
    case 'CANCELADO': return 'estado-cancelado';
    case 'FINALIZADO': return 'estado-finalizado';
    case 'SUSPENDIDO': return 'estado-suspendido';
    case 'CRITICO': return 'estado-critico';
    case 'PROCESO DE FINALIZACION': return 'estado-proceso';
    default: return '';
  }
}

const ModificacionProyectosInvestigacion: React.FC<ModificacionProyectosInvestigacionProps> = ({ onNavigate }) => {
  const [vista, setVista] = useState<Vista>('lista');

  // Lista
  const [proyectos, setProyectos] = useState<ProyectoInvestigacion[]>([]);
  const [filteredProyectos, setFilteredProyectos] = useState<ProyectoInvestigacion[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [listaMsg, setListaMsg] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  // Modificar / detalle
  const [selectedId, setSelectedId] = useState<string>('');
  const [proyecto, setProyecto] = useState<ProyectoInvestigacion | null>(null);
  const [loadingDetalle, setLoadingDetalle] = useState(false);

  // Crear Formulario
  const [nombre, setNombre] = useState('');
  const [codigo, setCodigo] = useState('');
  const [fechaInicio, setFechaInicio] = useState('');
  const [fechaFin, setFechaFin] = useState('');
  const [convocatoria, setConvocatoria] = useState('');
  const [principal, setPrincipal] = useState<Investigador | null>(null);
  const [coinvest, setCoinvest] = useState<Investigador[]>([]);
  const [estudiantesSel, setEstudiantesSel] = useState<Estudiante[]>([]);
  const [gruposSel, setGruposSel] = useState<GrupoCompleto[]>([]);
  const [semillerosSel, setSemillerosSel] = useState<Semillero[]>([]);
  const [productosSel, setProductosSel] = useState<ProductoSel[]>([]);
  const [valorTotal, setValorTotal] = useState('');
  const [resumen, setResumen] = useState('');
  const [problemaInv, setProblemaInv] = useState('');
  const [preguntaProb, setPreguntaProb] = useState('');
  const [objetivoGen, setObjetivoGen] = useState('');
  const [tipoProyecto, setTipoProyecto] = useState('');
  const [subtipoProyecto, setSubtipoProyecto] = useState('');
  const [odsSel, setOdsSel] = useState<OdsItem[]>([]);
  const [lineasSel, setLineasSel] = useState<LineaInvestigacionItem[]>([]);
  const [financiadoresFilas, setFinanciadoresFilas] = useState<FinancFila[]>([]);
  const [impactosFilas, setImpactosFilas] = useState<ImpactoFila[]>([]);
  const [proysCurricSel, setProysCurricSel] = useState<ProyectoCurricular[]>([]);

  // Catálogos
  const [investigadores, setInvestigadores] = useState<Investigador[]>([]);
  const [estudiantes, setEstudiantes] = useState<Estudiante[]>([]);
  const [grupos, setGrupos] = useState<GrupoCompleto[]>([]);
  const [semilleros, setSemilleros] = useState<Semillero[]>([]);
  const [tiposProd, setTiposProd] = useState<TipoProductoInv[]>([]);
  const [tiposNovedad, setTiposNovedad] = useState<TipoNovedad[]>([]);
  const [catOds, setCatOds] = useState<OdsItem[]>([]);
  const [catLineas, setCatLineas] = useState<LineaInvestigacionItem[]>([]);
  // Catálogo maestro de financiadores: permite seleccionar el existente en vez de duplicarlo
  const [catFinanc, setCatFinanc] = useState<FinanciadorCatalogo[]>([]);
  // Catálogo maestro de tipos de impacto (TIPOS_IMPACTO)
  const [catImpactos, setCatImpactos] = useState<TipoImpactoCatalogo[]>([]);
  const [proysCurric, setProysCurric] = useState<ProyectoCurricular[]>([]);

  // Modal crear investigador (desde desplegable, sin perder el formulario)
  const [invModalOpen, setInvModalOpen] = useState(false);
  const [invDestino, setInvDestino] = useState<'principal' | 'coinvest'>('principal');
  const [invNombre, setInvNombre] = useState('');
  const [invLink, setInvLink] = useState('');
  const [invSaving, setInvSaving] = useState(false);

  // Mensajes / guardado
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const [showValidationModal, setShowValidationModal] = useState(false);
  const [validationMessage, setValidationMessage] = useState('');

  // Novedad
  const [mostrandoNovedad, setMostrandoNovedad] = useState(false);
  const [tipoNovedadSel, setTipoNovedadSel] = useState<TipoNovedad | null>(null);
  const [fechaConsejo, setFechaConsejo] = useState('');
  const [numActaConsejo, setNumActaConsejo] = useState('');
  const [fechaComite, setFechaComite] = useState('');
  const [numActaComite, setNumActaComite] = useState('');
  const [motivo, setMotivo] = useState('');
  const [nuevaFechaFin, setNuevaFechaFin] = useState('');
  const [mesesSusp, setMesesSusp] = useState('');
  const [diasSusp, setDiasSusp] = useState('');
  const [productosEdit, setProductosEdit] = useState<ProductoSel[]>([]);
  const [vinculadosNuevos, setVinculadosNuevos] = useState<Estudiante[]>([]);
  const [desvincularIds, setDesvincularIds] = useState<string[]>([]);
  const [fechaCierre, setFechaCierre] = useState('');
  const [numActaCierre, setNumActaCierre] = useState('');
  const [fechaFinCierre, setFechaFinCierre] = useState('');
  const [entregados, setEntregados] = useState<EntregadoSel[]>([]);
  const [informesMarcados, setInformesMarcados] = useState<string[]>([]);
  const [nuevoEstado, setNuevoEstado] = useState('');
  const [filtroNovTipo, setFiltroNovTipo] = useState('');
  const [filtroNovDesde, setFiltroNovDesde] = useState('');
  const [filtroNovHasta, setFiltroNovHasta] = useState('');
  const [precargandoPdf, setPrecargandoPdf] = useState(false);

  // CARGA

  const cargarProyectos = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await obtenerProyectosInvestigacion();
      if (res.status === 'success' && res.data) {
        setProyectos(res.data);
        setFilteredProyectos(res.data);
      }
    } catch (err) {
      setError('Error al cargar los proyectos de investigación. ¿El servidor FastAPI está corriendo?');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargarProyectos();
  }, []);

  useEffect(() => {
    if (searchTerm.trim() === '') {
      setFilteredProyectos(proyectos);
    } else {
      const s = searchTerm.toLowerCase();
      setFilteredProyectos(proyectos.filter((p) =>
        p.nombre_proyecto.toLowerCase().includes(s) ||
        p.estado.toLowerCase().includes(s) ||
        p.codigo.toLowerCase().includes(s) ||
        (p.convocatoria && p.convocatoria.toLowerCase().includes(s)) ||
        (p.nombre_investigador && p.nombre_investigador.toLowerCase().includes(s))
      ));
    }
  }, [searchTerm, proyectos]);

  const cargarCatalogos = async () => {
    const [inv, est, gru, sem, tip, tnov, ods, lin, pcur, fin, imp] = await Promise.all([
      obtenerInvestigadores().catch(() => ({ data: [] as Investigador[] })),
      obtenerEstudiantes().catch(() => ({ data: [] as Estudiante[] })),
      obtenerTodosLosGrupos().catch(() => ({ data: [] as GrupoCompleto[] })),
      obtenerSemilleros().catch(() => ({ data: [] as Semillero[] })),
      obtenerTiposProductosInv().catch(() => ({ data: [] as TipoProductoInv[] })),
      obtenerTiposNovedad().catch(() => ({ data: [] as TipoNovedad[] })),
      obtenerCatalogoOds().catch(() => ({ data: [] as OdsItem[] })),
      obtenerCatalogoLineasInvestigacion().catch(() => ({ data: [] as LineaInvestigacionItem[] })),
      obtenerTodosLosProyectos().catch(() => ({ data: [] as ProyectoCurricular[] })),
      obtenerCatalogoFinanciadores().catch(() => ({ data: [] as FinanciadorCatalogo[] })),
      obtenerCatalogoTiposImpacto().catch(() => ({ data: [] as TipoImpactoCatalogo[] }))
    ]);
    if (inv.data) setInvestigadores(inv.data);
    if (est.data) setEstudiantes(est.data);
    if (gru.data) setGrupos(gru.data);
    if (sem.data) setSemilleros(sem.data);
    if (tip.data) setTiposProd(tip.data);
    if (tnov.data) setTiposNovedad(tnov.data);
    if (ods.data) setCatOds(ods.data);
    if (lin.data) setCatLineas(lin.data);
    if (pcur.data) setProysCurric(pcur.data);
    if (fin.data) setCatFinanc(fin.data);
    if (imp.data) setCatImpactos(imp.data);
  };

  const cargarDetalle = async (id: string) => {
    setLoadingDetalle(true);
    try {
      const res = await obtenerProyectoInvestigacionPorId(id);
      if (res.status === 'success' && res.data) setProyecto(res.data);
    } catch (err) {
      console.error(err);
      setSaveMessage({ type: 'error', text: 'Error al cargar el proyecto' });
    } finally {
      setLoadingDetalle(false);
    }
  };

  // NAVEGACIÓN ENTRE VISTAS

  const irACrear = () => {
    setNombre('');
    setCodigo('');
    setFechaInicio('');
    setFechaFin('');
    setConvocatoria('');
    setPrincipal(null);
    setCoinvest([]);
    setEstudiantesSel([]);
    setGruposSel([]);
    setSemillerosSel([]);
    setProductosSel([]);
    setValorTotal('');
    setResumen('');
    setProblemaInv('');
    setPreguntaProb('');
    setObjetivoGen('');
    setTipoProyecto('');
    setSubtipoProyecto('');
    setOdsSel([]);
    setLineasSel([]);
    setFinanciadoresFilas([]);
    setImpactosFilas([]);
    setProysCurricSel([]);
    setSaveMessage(null);
    setVista('crear');
    window.scrollTo(0, 0);
    cargarCatalogos();
  };

  const irAModificar = (id: string) => {
    setSelectedId(id);
    setProyecto(null);
    setSaveMessage(null);
    setMostrandoNovedad(false);
    setTipoNovedadSel(null);
    setVista('modificar');
    window.scrollTo(0, 0);
    cargarDetalle(id);
    cargarCatalogos();
  };

  const volverALista = () => {
    setVista('lista');
    setProyecto(null);
    window.scrollTo(0, 0);
    cargarProyectos();
  };

  const fallar = (texto: string) => {
    setValidationMessage(texto);
    setShowValidationModal(true);
  };

  // Calcula la nueva fecha de finalización sumando meses y días a suspender
  // a la fecha de finalización actual (calendario real).
  const calcularFinSuspension = (meses: number, dias: number): string => {
    const base = ((proyecto?.fecha_finalizacion || '') as string).split(' ')[0].replace(/\//g, '-');
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(base);
    if (!m) return '';
    const dt = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
    dt.setMonth(dt.getMonth() + meses);
    dt.setDate(dt.getDate() + dias);
    const p = (x: number) => String(x).padStart(2, '0');
    return `${p(dt.getDate())}/${p(dt.getMonth() + 1)}/${dt.getFullYear()}`;
  };

  const actualizarSuspension = (mesesTxt: string, diasTxt: string) => {
    const m = Math.min(12, Math.max(0, parseInt(mesesTxt || '0', 10) || 0));
    const d = Math.min(31, Math.max(0, parseInt(diasTxt || '0', 10) || 0));
    setMesesSusp(mesesTxt === '' ? '' : String(m));
    setDiasSusp(diasTxt === '' ? '' : String(d));
    setNuevaFechaFin(calcularFinSuspension(m, d));
  };

  // Lleva a la sección de Crear Novedad (abajo). Solo para este apartado;
  // el resto de la aplicación mantiene su comportamiento actual.
  const irASeccionNovedad = () => {
    setTimeout(() => {
      document.getElementById('seccion-crear-novedad')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 150);
  };

  // CREAR HELPERS

  const seleccionarPrincipal = (item: AutocompleteItem) => {
    const inv = investigadores.find((i) => String(i.id_investigador) === String(item.id));
    if (!inv) return;
    setPrincipal(inv);
    setCoinvest((prev) => prev.filter((c) => String(c.id_investigador) !== String(inv.id_investigador)));
  };

  const agregarCoinvest = (item: AutocompleteItem) => {
    const inv = investigadores.find((i) => String(i.id_investigador) === String(item.id));
    if (!inv) return;
    setCoinvest((prev) =>
      prev.some((c) => String(c.id_investigador) === String(inv.id_investigador)) ? prev : [...prev, inv]
    );
  };

  const guardarEstudianteInline = async (texto: string, destino: 'crear' | 'novedad') => {
    const existente = estudiantes.find((e) => e.nombre_estudiante.toLowerCase() === texto.toLowerCase());
    if (existente) {
      if (destino === 'crear') {
        setEstudiantesSel((prev) =>
          prev.some((s) => String(s.id_estudiante) === String(existente.id_estudiante)) ? prev : [...prev, existente]
        );
      } else {
        setVinculadosNuevos((prev) =>
          prev.some((s) => String(s.id_estudiante) === String(existente.id_estudiante)) ? prev : [...prev, existente]
        );
      }
      return;
    }
    const res = await crearEstudiante(texto);
    const nuevo: Estudiante = res.data?.id_estudiante
      ? { id_estudiante: String(res.data.id_estudiante), nombre_estudiante: res.data.nombre_estudiante || texto }
      : { id_estudiante: texto, nombre_estudiante: texto };
    const rec = await obtenerEstudiantes().catch(() => null);
    if (rec && rec.data) {
      setEstudiantes(rec.data);
      const creado = rec.data.find((e) => e.nombre_estudiante.toLowerCase() === texto.toLowerCase());
      if (creado) {
        if (destino === 'crear') {
          setEstudiantesSel((prev) =>
            prev.some((s) => String(s.id_estudiante) === String(creado.id_estudiante)) ? prev : [...prev, creado]
          );
        } else {
          setVinculadosNuevos((prev) =>
            prev.some((s) => String(s.id_estudiante) === String(creado.id_estudiante)) ? prev : [...prev, creado]
          );
        }
        return;
      }
    }
    if (destino === 'crear') setEstudiantesSel((prev) => [...prev, nuevo]);
    else setVinculadosNuevos((prev) => [...prev, nuevo]);
  };

  const guardarTipoInline = async (texto: string, enNovedad: boolean) => {
    const existente = tiposProd.find((t) => t.nombre_tipo_producto.toLowerCase() === texto.toLowerCase());
    if (existente) {
      const fila: ProductoSel = { tipoId: String(existente.id_tipo_producto), nombre: existente.nombre_tipo_producto, cantidad: 0 };
      if (enNovedad) {
        setProductosEdit((prev) => (prev.some((p) => p.tipoId === fila.tipoId) ? prev : [...prev, fila]));
      } else {
        setProductosSel((prev) => (prev.some((p) => p.tipoId === fila.tipoId) ? prev : [...prev, fila]));
      }
      return;
    }
    const res = await crearTipoProductoInv(texto);
    const rec = await obtenerTiposProductosInv().catch(() => null);
    if (rec && rec.data) {
      setTiposProd(rec.data);
      const creado = rec.data.find((t) => t.nombre_tipo_producto.toLowerCase() === texto.toLowerCase());
      if (creado) {
        const fila: ProductoSel = { tipoId: String(creado.id_tipo_producto), nombre: creado.nombre_tipo_producto, cantidad: 0 };
        if (enNovedad) {
          setProductosEdit((prev) => (prev.some((p) => p.tipoId === fila.tipoId) ? prev : [...prev, fila]));
        } else {
          setProductosSel((prev) => (prev.some((p) => p.tipoId === fila.tipoId) ? prev : [...prev, fila]));
        }
        return;
      }
    }
    const fila: ProductoSel = { tipoId: String(res.data?.id_tipo_producto || texto), nombre: texto, cantidad: 0 };
    if (enNovedad) setProductosEdit((prev) => [...prev, fila]);
    else setProductosSel((prev) => [...prev, fila]);
  };

  const abrirInvModal = (destino: 'principal' | 'coinvest', prefill: string) => {
    setInvDestino(destino);
    setInvNombre(prefill);
    setInvLink('');
    setInvModalOpen(true);
  };

  const guardarInvestigadorModal = async () => {
    if (!invNombre.trim()) {
      fallar('El nombre del investigador es obligatorio');
      return;
    }
    setInvSaving(true);
    try {
      const res = await crearInvestigador(invNombre.trim(), invLink.trim() === '' ? null : invLink.trim());
      const rec = await obtenerInvestigadores().catch(() => null);
      let nuevo: Investigador | null = null;
      if (rec && rec.data) {
        setInvestigadores(rec.data);
        nuevo = rec.data.find((i) => i.nombre.toLowerCase() === invNombre.trim().toLowerCase()) || null;
      }
      if (!nuevo && res.data?.id_investigador) {
        nuevo = { id_investigador: String(res.data.id_investigador), nombre: invNombre.trim(), link_cvlac: invLink.trim() || null, link_google_scholar: null, link_orcid: null };
      }
      if (nuevo) {
        if (invDestino === 'principal') {
          setPrincipal(nuevo);
          setCoinvest((prev) => prev.filter((c) => String(c.id_investigador) !== String(nuevo!.id_investigador)));
        } else {
          if (principal && String(principal.id_investigador) === String(nuevo.id_investigador)) {
            fallar('El investigador principal no puede ser coinvestigador del mismo proyecto');
            return;
          }
          setCoinvest((prev) =>
            prev.some((c) => String(c.id_investigador) === String(nuevo!.id_investigador)) ? prev : [...prev, nuevo!]
          );
        }
      }
      setInvModalOpen(false);
    } catch (err: any) {
      fallar(err?.message || 'Error al crear el investigador');
    } finally {
      setInvSaving(false);
    }
  };

  // CREAR ENVIO

  // Filas de financiadores -> payload de la API (nombres y montos).
  // Los montos se muestran con formato es-CO en pantalla; parseMoneda los
  // devuelve como número plano para MySQL.
  const financiadoresPayload = (): Array<{ nombre_financiador: string; dinero: number | null; especie: number | null; monto_total: number | null }> =>
    financiadoresFilas
      .filter((f) => f.nombre.trim() !== '' || f.dinero.trim() !== '' || f.especie.trim() !== '' || f.montoTotal.trim() !== '')
      .map((f) => ({
        nombre_financiador: f.nombre.trim(),
        dinero: f.dinero.trim() === '' ? null : parseMoneda(f.dinero),
        especie: f.especie.trim() === '' ? null : parseMoneda(f.especie),
        monto_total: f.montoTotal.trim() === '' ? null : parseMoneda(f.montoTotal)
      }));

  const validarFinanciadoresFilas = (): boolean => {
    for (let i = 0; i < financiadoresFilas.length; i++) {
      const f = financiadoresFilas[i];
      const vacia = !f.nombre.trim() && !f.dinero.trim() && !f.especie.trim() && !f.montoTotal.trim();
      if (vacia) continue;
      if (!f.nombre.trim()) { fallar(`El financiador de la fila ${i + 1} no tiene nombre`); return false; }
      const campos: Array<[string, string]> = [['Dinero', f.dinero], ['Especie', f.especie], ['Monto total', f.montoTotal]];
      for (const [campo, texto] of campos) {
        const n = texto.trim() === '' ? 0 : parseMoneda(texto);
        if (texto.trim() !== '' && (n === null || n < 0)) {
          fallar(`El campo «${campo}» del financiador de la fila ${i + 1} debe ser un número mayor o igual a 0`);
          return false;
        }
      }
    }
    return true;
  };

  // Filas de impactos -> payload de la API (tipo, plazo del check y justificación).
  // El plazo vacío se envía como null (el back lo guarda como NULL en el CHECK).
  const impactosPayload = (): Array<{ tipo_impacto: string; tipo_plazo: string | null; justificacion: string | null }> =>
    impactosFilas
      .filter((f) => f.nombre.trim() !== '' || f.justificacion.trim() !== '')
      .map((f) => ({
        tipo_impacto: f.nombre.trim(),
        tipo_plazo: f.plazo.trim() === '' ? null : f.plazo.trim(),
        justificacion: f.justificacion.trim() === '' ? null : f.justificacion.trim()
      }));

  const validarImpactosFilas = (): boolean => {
    for (let i = 0; i < impactosFilas.length; i++) {
      const f = impactosFilas[i];
      const vacia = !f.nombre.trim() && !f.justificacion.trim();
      if (vacia) continue;
      if (!f.nombre.trim()) { fallar(`El impacto de la fila ${i + 1} no tiene tipo de impacto`); return false; }
      if (f.plazo.trim() !== '' && !PLAZOS_IMPACTO.includes(f.plazo.trim())) {
        fallar(`El tipo de plazo del impacto de la fila ${i + 1} no es válido (use: ${PLAZOS_IMPACTO.join(', ')})`);
        return false;
      }
    }
    return true;
  };

  // Vinculaciones nuevas (ODS, líneas, financiadores, proyectos curriculares e impactos).
  // En creación solo se envían las que tienen datos (el PUT del back borra y
  // reinserta, y estos campos solo se definen hasta antes de guardar el proyecto).
  const guardarAsociacionesNuevas = async (id: string) => {
    const nombresOds = odsSel.map((o) => o.nombre_ods);
    const nombresLineas = lineasSel.map((l) => l.nombre_linea_investigacion);
    const fins = financiadoresPayload();
    const idsCurric = proysCurricSel.map((p) => Number(p.id_proyecto));
    const imps = impactosPayload();
    if (nombresOds.length > 0) await asociarOds(id, nombresOds);
    if (nombresLineas.length > 0) await asociarLineasInvestigacion(id, nombresLineas);
    if (fins.length > 0) await asociarFinanciadores(id, fins);
    if (idsCurric.length > 0) await asociarProyectosCurriculares(id, idsCurric);
    if (imps.length > 0) await asociarImpactos(id, imps);
  };

  const validarCrear = (): boolean => {
    if (!nombre.trim()) { fallar('El nombre del proyecto es obligatorio'); return false; }
    if (nombre.trim().length > 700) { fallar('El nombre del proyecto no puede superar 700 caracteres'); return false; }
    if (!codigo.trim()) { fallar('El código del proyecto es obligatorio'); return false; }
    if (codigo.trim().length > 20) { fallar('El código no puede superar 20 caracteres'); return false; }
    if (!CODIGO_REGEX.test(codigo.trim())) { fallar('El código debe tener la forma PPNFF-2020-2080'); return false; }
    if (!esFechaValidaDMA(fechaInicio)) { fallar('La fecha de inicio es obligatoria (dd/mm/aaaa)'); return false; }
    if (!esFechaValidaDMA(fechaFin)) { fallar('La fecha de finalización es obligatoria (dd/mm/aaaa)'); return false; }
    if (compararDMA(fechaFin, fechaInicio) <= 0) { fallar('La fecha de finalización debe ser mayor a la fecha de inicio'); return false; }
    if (!convocatoria.trim()) { fallar('La convocatoria es obligatoria'); return false; }
    if (convocatoria.trim().length > 10) { fallar('La convocatoria no puede superar 10 caracteres'); return false; }
    if (!CONVOCATORIA_REGEX.test(convocatoria.trim())) { fallar('La convocatoria debe tener la forma PR1-2020'); return false; }
    if (!principal) { fallar('Debe seleccionar el investigador principal'); return false; }
    if (valorTotal.trim() !== '') {
      const vt = parseMoneda(valorTotal);
      if (vt === null || vt < 0) {
        fallar('El valor total del proyecto debe ser un número mayor o igual a 0'); return false;
      }
    }
    if (!validarFinanciadoresFilas()) return false;
    if (!validarImpactosFilas()) return false;
    for (const p of productosSel) {
      if (!Number.isInteger(p.cantidad) || p.cantidad < 0) { fallar(`Cantidad inválida para el producto «${p.nombre}»`); return false; }
    }
    return true;
  };

  const handleCrearSubmit = async () => {
    if (!validarCrear() || !principal) return;
    setSaving(true);
    setSaveMessage(null);
    try {
      const res = await crearProyectoInvestigacion({
        nombre_proyecto: nombre.trim(),
        codigo: codigo.trim(),
        fecha_inicio: dmaToYMD(fechaInicio),
        fecha_finalizacion: dmaToYMD(fechaFin),
        estado: 'VIGENTE',
        convocatoria: convocatoria.trim(),
        investigador_principal_id: String(principal.id_investigador),
        valor_total: valorTotal.trim() === '' ? null : parseMoneda(valorTotal),
        resumen: resumen.trim() === '' ? null : resumen,
        problema_investigacion: problemaInv.trim() === '' ? null : problemaInv,
        pregunta_problema: preguntaProb.trim() === '' ? null : preguntaProb,
        objetivo_general: objetivoGen.trim() === '' ? null : objetivoGen,
        tipo_proyecto: tipoProyecto || null,
        subtipo_proyecto: subtipoProyecto || null
      });
      let idNuevo = String(res.data?.id_proyecto_investigacion || '');
      if (!idNuevo) {
        // Respaldo: el código es único en BD, se busca el proyecto recién creado
        const lista = await obtenerProyectosInvestigacion();
        const creado = (lista.data || []).find(
          (p) => p.codigo.toLowerCase() === codigo.trim().toLowerCase()
        );
        idNuevo = creado ? String(creado.id_proyecto_investigacion) : '';
      }
      if (!idNuevo) throw new Error('La API no devolvió el ID del proyecto creado');
      if (coinvest.length > 0) {
        await asociarCoinvestigadores(idNuevo, coinvest.map((c) => String(c.id_investigador)));
      }
      if (estudiantesSel.length > 0) {
        await asociarEstudiantes(idNuevo, estudiantesSel.map((e) => String(e.id_estudiante)));
      }
      if (semillerosSel.length > 0) {
        await asociarSemilleros(idNuevo, semillerosSel.map((s) => String(s.id_semillero)));
      }
      if (gruposSel.length > 0) {
        await asociarGrupos(idNuevo, gruposSel.map((g) => g.id_grupo));
      }
      if (productosSel.length > 0) {
        await guardarProductosEsperados(idNuevo, productosSel.map((p) => ({ tipo_producto_id: p.tipoId, cantidad: p.cantidad })));
      }
      // ODS, líneas, financiadores y proyectos curriculares
      await guardarAsociacionesNuevas(idNuevo);
      setSaveMessage({ type: 'success', text: 'Proyecto de investigación creado correctamente' });
      setListaMsg({ type: 'success', text: 'Proyecto de investigación creado correctamente' });
      setTimeout(() => volverALista(), 1200);
    } catch (err: any) {
      setSaveMessage({ type: 'error', text: err?.message || 'Error al crear el proyecto' });
    } finally {
      setSaving(false);
    }
  };

  // NOVEDAD

  const iniciarNovedad = (tipo: TipoNovedad) => {
    setTipoNovedadSel(tipo);
    setFechaConsejo('');
    setNumActaConsejo('');
    setFechaComite('');
    setNumActaComite('');
    setMotivo('');
    setNuevaFechaFin('');
    setMesesSusp('');
    setDiasSusp('');
    setProductosEdit(
      (proyecto?.productos_esperados || []).map((p: any) => ({
        tipoId: String(p.tipo_producto_id),
        nombre: p.nombre_tipo_producto,
        cantidad: Number(p.cantidad) || 0
      }))
    );
    setVinculadosNuevos([]);
    setDesvincularIds([]);
    setFechaCierre('');
    setNumActaCierre('');
    setFechaFinCierre(ymdToDMA(proyecto?.fecha_finalizacion || ''));
    setEntregados([]);
    setInformesMarcados([]);
    setNuevoEstado('');
    setSaveMessage(null);
    irASeccionNovedad();
  };

  // Regenera los informes parciales según las fechas del proyecto usando el
  // PATCH existente (el back los sincroniza). No pierde lo digitado en la novedad.
  const regenerarInformes = async () => {
    if (!proyecto) return;
    if (!proyecto.fecha_inicio || !proyecto.fecha_finalizacion) {
      fallar('El proyecto no tiene fechas registradas para generar informes');
      return;
    }
    setSaving(true);
    try {
      await actualizarProyectoInvestigacion(selectedId, {
        fecha_inicio: proyecto.fecha_inicio,
        fecha_finalizacion: proyecto.fecha_finalizacion
      });
      await cargarDetalle(selectedId);
      setSaveMessage({ type: 'success', text: 'Informes parciales generados según las fechas del proyecto' });
    } catch (err: any) {
      fallar(err?.message || 'Error al generar los informes parciales');
    } finally {
      setSaving(false);
    }
  };

  const validarComunes = (esCierre: boolean, key: TipoNovedadKey, estadoSel: string): boolean => {
    if (!motivo.trim()) { fallar('El motivo de la novedad es obligatorio'); return false; }
    if (motivo.trim().length > 500) { fallar('El motivo no puede superar 500 caracteres'); return false; }
    if (requiereGrupoConsejo(key, estadoSel)) {
      if (!esFechaValidaDMA(fechaConsejo)) { fallar('La fecha de aprobación Consejo de Facultad de Ingeniería es obligatoria (dd/mm/aaaa)'); return false; }
      if (!numActaConsejo.trim()) { fallar('El número de acta Consejo de Facultad de Ingeniería es obligatorio'); return false; }
    }
    if (esCierre) {
      if (!esFechaValidaDMA(fechaCierre)) { fallar('La fecha de aprobación del cierre por comité es obligatoria (dd/mm/aaaa)'); return false; }
      if (!numActaCierre.trim()) { fallar('El número de acta de cierre es obligatorio'); return false; }
      if (!esFechaValidaDMA(fechaFinCierre)) { fallar('La fecha de finalización del proyecto es obligatoria (dd/mm/aaaa)'); return false; }
    } else if (requiereGrupoComite(key)) {
      if (!esFechaValidaDMA(fechaComite)) { fallar('La fecha de aprobación Comité de Investigación de la Facultad de Ingeniería es obligatoria (dd/mm/aaaa)'); return false; }
      if (!numActaComite.trim()) { fallar('El número de acta Comité de Investigación de la Facultad de Ingeniería es obligatorio'); return false; }
    }
    return true;
  };

  const baseNovedad = (tipoId: string, descripcion: string, esCierre: boolean, key: TipoNovedadKey, estadoSel: string) => {
    const reqConsejo = requiereGrupoConsejo(key, estadoSel);
    const reqComite = requiereGrupoComite(key);
    return {
      proyecto_investigacion_id: selectedId,
      tipo_novedad_id: tipoId,
      motivo: motivo.trim(),
      descripcion,
      fecha_aprob_consejo: reqConsejo ? dmaToYMD(fechaConsejo) : null,
      num_acta_consejo: reqConsejo ? numActaConsejo.trim() : null,
      fecha_aprob_comite: esCierre ? dmaToYMD(fechaCierre) : (reqComite ? dmaToYMD(fechaComite) : null),
      num_acta_comite: esCierre ? numActaCierre.trim() : (reqComite ? numActaComite.trim() : null)
    };
  };

  const guardarNovedad = async () => {
    if (!proyecto || !tipoNovedadSel) return;
    const key = clasificarTipoNovedad(tipoNovedadSel.nombre_tipo_novedad);
    const esCierre = key === 'cierre';
    if (!validarComunes(esCierre, key, nuevoEstado)) return;

    // Validaciones por tipo
    if (key === 'prorroga' || key === 'suspension') {
      if (!esFechaValidaDMA(nuevaFechaFin)) { fallar('La nueva fecha de finalización es obligatoria (dd/mm/aaaa)'); return; }
    }
      if (key === 'suspension') {
        const m = parseInt(mesesSusp || '0', 10) || 0;
        const d = parseInt(diasSusp || '0', 10) || 0;
        if (m === 0 && d === 0) { fallar('Indique los meses (0-12) o días (0-31) a suspender'); return; }
      }
    if (key === 'cambio_productos') {
      if (productosEdit.length === 0) { fallar('Debe haber al menos un tipo de producto esperado'); return; }
      for (const p of productosEdit) {
        if (!Number.isInteger(p.cantidad) || p.cantidad < 1) { fallar(`La cantidad de «${p.nombre}» debe ser igual o mayor a 1`); return; }
      }
      const antesMap = new Map(((proyecto?.productos_esperados || []) as any[]).map((p: any) => [String(p.tipo_producto_id), Number(p.cantidad) || 0]));
      const sinCambios = productosEdit.length === antesMap.size &&
        productosEdit.every((p) => antesMap.has(p.tipoId) && antesMap.get(p.tipoId) === p.cantidad);
      if (sinCambios) { fallar('Aún no ha realizado cambios en los productos esperados, actualícelos e intente guardar la novedad nuevamente.'); return; }
    }
    if (key === 'vinculacion_est' && vinculadosNuevos.length === 0) { fallar('Debe vincular al menos un estudiante'); return; }
    if (key === 'desvinculacion_est' && desvincularIds.length === 0) { fallar('Debe seleccionar al menos un estudiante para desvincular'); return; }
    if (key === 'cambio_estado' && (nuevoEstado !== 'CRITICO' && nuevoEstado !== 'PROCESO DE FINALIZACION' && nuevoEstado !== 'VIGENTE')) {
      fallar('Debe seleccionar el nuevo estado (Vigente, Critico o Proceso de Finalizacion)');
      return;
    }
    if (key === 'informes' && informesMarcados.length === 0) { fallar('Debe marcar al menos un informe como PRESENTADO'); return; }
    if (esCierre) {
      const pendientes = (proyecto.informes_parciales || []).filter((i: any) => i.estado !== 'PRESENTADO');
      if (pendientes.length > 0) {
        fallar(`No se puede finalizar: ${pendientes.length} informe(s) aún están en NO SE HA PRESENTADO`);
        return;
      }
    }

    setSaving(true);
    setSaveMessage(null);
    try {
      const tipoId = String(tipoNovedadSel.id_tipo_novedad);
      const fechaViejaDMA = ymdToDMA(proyecto.fecha_finalizacion);

      if (key === 'prorroga') {
        await actualizarProyectoInvestigacion(selectedId, { fecha_finalizacion: dmaToYMD(nuevaFechaFin) });
        await crearNovedad(baseNovedad(
          tipoId,
          `Se cambió la fecha de finalización de ${fechaViejaDMA} a ${nuevaFechaFin}`,
          false, key, nuevoEstado
        ));
      } else if (key === 'cancelacion') {
        await actualizarProyectoInvestigacion(selectedId, { estado: 'CANCELADO' });
        await crearNovedad(baseNovedad(tipoId, 'Se Canceló el proyecto', false, key, nuevoEstado));
      } else if (key === 'suspension') {
        await actualizarProyectoInvestigacion(selectedId, {
          fecha_finalizacion: dmaToYMD(nuevaFechaFin),
          estado: 'SUSPENDIDO'
        });
        await crearNovedad(baseNovedad(
          tipoId, `Se suspendió el proyecto. Suspendido desde ${fechaViejaDMA} hasta ${nuevaFechaFin}`, false, key, nuevoEstado
        ));
      } else if (key === 'cambio_productos') {
        await guardarProductosEsperados(selectedId, productosEdit.map((p) => ({ tipo_producto_id: p.tipoId, cantidad: p.cantidad })));
        const antes = (proyecto.productos_esperados || []).map((p: any) => ({
          tipoId: String(p.tipo_producto_id),
          nombre: p.nombre_tipo_producto as string,
          cantidad: Number(p.cantidad) || 0
        }));
        const antesMap = new Map(antes.map((a) => [a.tipoId, a]));
        const despuesMap = new Map(productosEdit.map((d) => [d.tipoId, d]));
        const partes: string[] = [];
        for (const d of productosEdit) {
          const a = antesMap.get(d.tipoId);
          if (!a) continue;
          if (a.cantidad === d.cantidad) {
            partes.push(`Se mantuvo el producto ${d.nombre} (${d.cantidad})`);
          } else {
            partes.push(`Se cambió la cantidad del producto ${d.nombre} pasando de ${a.cantidad} a ${d.cantidad}`);
          }
        }
        const quitados = antes.filter((a) => !despuesMap.has(a.tipoId));
        const agregados = productosEdit.filter((d) => !antesMap.has(d.tipoId));
        const pares = Math.min(quitados.length, agregados.length);
        for (let i = 0; i < pares; i++) {
          partes.push(`Se cambio el producto ${quitados[i].nombre} por ${agregados[i].nombre} (${agregados[i].cantidad})`);
        }
        for (let i = pares; i < agregados.length; i++) {
          partes.push(`Se agregó el producto ${agregados[i].nombre} (${agregados[i].cantidad})`);
        }
        for (let i = pares; i < quitados.length; i++) {
          partes.push(`Se eliminó el producto ${quitados[i].nombre}`);
        }
        await crearNovedad(baseNovedad(tipoId, partes.join(', '), false, key, nuevoEstado));
      } else if (key === 'vinculacion_est') {
        const actuales = (proyecto.estudiantes || []).map((e: any) => String(e.id_estudiante));
        const nuevos = vinculadosNuevos.map((e) => String(e.id_estudiante)).filter((id) => !actuales.includes(id));
        await asociarEstudiantes(selectedId, [...actuales, ...nuevos]);
        const fh = ahoraDMAHora();
        const detalle = vinculadosNuevos.map((e) => `Se vinculo el estudiante ${e.nombre_estudiante} el ${fh}`).join(', ');
        await crearNovedad(baseNovedad(tipoId, detalle, false, key, nuevoEstado));
      } else if (key === 'desvinculacion_est') {
        const restantes = (proyecto.estudiantes || [])
          .map((e: any) => String(e.id_estudiante))
          .filter((id: string) => !desvincularIds.includes(id));
        await asociarEstudiantes(selectedId, restantes);
        const fh = ahoraDMAHora();
        const nombres = (proyecto.estudiantes || [])
          .filter((e: any) => desvincularIds.includes(String(e.id_estudiante)))
          .map((e: any) => `Se desvinculo el estudiante ${e.nombre_estudiante} el ${fh}`)
          .join(', ');
        await crearNovedad(baseNovedad(tipoId, nombres, false, key, nuevoEstado));
      } else if (esCierre) {
        await actualizarProyectoInvestigacion(selectedId, {
          fecha_finalizacion: dmaToYMD(fechaFinCierre),
          fecha_aprob_cierre_comite: dmaToYMD(fechaCierre),
          num_acta_cierre: numActaCierre.trim(),
          estado: 'FINALIZADO'
        });
        if (entregados.length > 0) {
          await guardarProductosEntregados(selectedId, entregados.map((e) => ({
            tipo_producto_id: e.tipoId,
            nombre_producto: e.nombreProducto.trim()
          })));
        }
        await crearNovedad(baseNovedad(tipoId, 'Se cerró el proyecto', true, key, nuevoEstado));
      } else if (key === 'informes') {
        for (const idInf of informesMarcados) {
          await actualizarInformeParcial(idInf, { estado: 'PRESENTADO' });
        }
        const detalle = (proyecto.informes_parciales || [])
          .filter((i: any) => informesMarcados.includes(String(i.id_informe)))
          .map((i: any) => `El ${i.nombre_informe} paso a estado PRESENTADO`)
          .join(', ');
        await crearNovedad(baseNovedad(tipoId, detalle, false, key, nuevoEstado));
      } else if (key === 'cambio_estado') {
        await actualizarProyectoInvestigacion(selectedId, { estado: nuevoEstado });
        await crearNovedad(baseNovedad(tipoId, `Se cambió el estado del proyecto de ${proyecto.estado} a ${nuevoEstado}`, false, key, nuevoEstado));
      } else {
        await crearNovedad(baseNovedad(tipoId, motivo.trim(), false, key, nuevoEstado));
      }

      setSaveMessage({ type: 'success', text: 'Novedad guardada correctamente' });
      setMostrandoNovedad(false);
      setTipoNovedadSel(null);
      await cargarDetalle(selectedId);
      window.scrollTo(0, 0);
    } catch (err: any) {
      setSaveMessage({ type: 'error', text: err?.message || 'Error al guardar la novedad' });
    } finally {
      setSaving(false);
    }
  };

  // RENDER: LISTA

  if (loading && vista === 'lista') {
    return (
      <div className="modificacion-proyinv-container">
        <div className="container">
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando proyectos de investigación...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error && vista === 'lista') {
    return (
      <div className="modificacion-proyinv-container">
        <div className="container">
          <div className="error-container">
            <h2>Error</h2>
            <p>{error}</p>
            <button onClick={cargarProyectos} className="btn-retry">Reintentar</button>
            <button onClick={() => onNavigate('actualiza')} className="btn-home">Volver a Actualización</button>
          </div>
        </div>
      </div>
    );
  }

  if (vista === 'lista') {
    return (
      <div className="modificacion-proyinv-container">
        <div className="container">
          <div className="page-header">
            <button onClick={() => onNavigate('actualiza')} className="btn-back">← Volver a Actualización</button>
            <h1>Modificación Proyectos de Investigación</h1>
            <div className="stats-badge">{filteredProyectos.length} proyecto{filteredProyectos.length !== 1 ? 's' : ''}</div>
          </div>

          <div className="descripcion-card">
            <p>
              Seleccione un proyecto de investigación para ver su información y registrar novedades.
              También puede crear un nuevo proyecto usando el botón de "Crear Proyecto de Investigación".
            </p>
          </div>

          {listaMsg && (
            <div className={`save-message ${listaMsg.type}`}>
              {listaMsg.type === 'success' ? '✅' : '❌'} {listaMsg.text}
            </div>
          )}

          <div className="search-bar-container">
            <div className="search-input-wrapper">
              <span className="search-icon"
                style={{
                  display: 'inline-block',
                  width: '38px',
                  height: '38px',
                  backgroundImage: 'url(./Lupa.png)',
                  backgroundSize: 'contain',
                  backgroundRepeat: 'no-repeat',
                  backgroundPosition: 'center',
                  verticalAlign: 'middle',
                  marginRight: '3px'
                }}
              />
              <input
                type="text"
                className="search-input"
                placeholder="Buscar por nombre, estado, código, convocatoria o investigador..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
              {searchTerm && (
                <button className="search-clear" onClick={() => setSearchTerm('')}>✕</button>
              )}
            </div>
            <div className="create-button-container">
              <button onClick={irACrear} className="btn-create">
                + Crear Proyecto de Investigación
              </button>
            </div>
          </div>

          {filteredProyectos.length === 0 ? (
            <div className="no-results">
              <p>No se encontraron proyectos que coincidan con "<strong>{searchTerm}</strong>"</p>
              <button onClick={() => setSearchTerm('')} className="btn-clear-search">Limpiar búsqueda</button>
            </div>
          ) : (
            <div className="proyectos-grid">
              {filteredProyectos.map((p) => (
                <div key={p.id_proyecto_investigacion} className="proyecto-card">
                  <div className="card-header-simple">
                    <h3>{p.nombre_proyecto}</h3>
                    <span className={`estado-badge ${getEstadoClass(p.estado)}`}>
                      {p.estado}
                    </span>
                  </div>
                  <div className="card-content-simple">
                    <p><strong>Código:</strong> {p.codigo}</p>
                    <p><strong>Estado:</strong> {p.estado}</p>
                    {p.valor_total !== null && p.valor_total !== undefined && p.valor_total !== '' && (
                      <p><strong>Valor total:</strong> {formatearMoneda(p.valor_total)}</p>
                    )}
                    {p.nombre_tipo_proyecto && (
                      <p><strong>Tipo de proyecto:</strong> {p.nombre_tipo_proyecto}</p>
                    )}
                    {p.convocatoria && (
                      <p><strong>Convocatoria:</strong> {p.convocatoria}</p>
                    )}
                    {p.nombre_investigador ? (
                      <p><strong>Investigador Principal:</strong> {p.nombre_investigador}</p>
                    ) : (
                      <p className="sin-investigador"><strong>Investigador Principal:</strong> Sin asignar</p>
                    )}
                  </div>
                  <div className="card-footer-simple">
                    <button className="btn-ver-detalles" onClick={() => irAModificar(String(p.id_proyecto_investigacion))}>
                      Modificar Proyecto de Investigación →
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    );
  }

  // RENDER CREAR

  if (vista === 'crear') {
    const coinvestExcluidos = [
      ...(principal ? [principal.id_investigador] : []),
      ...coinvest.map((c) => c.id_investigador)
    ];
    // Aviso inmediato (sin esperar a Guardar): fin debe ser mayor a inicio
    const errorFinEnVivo =
      esFechaValidaDMA(fechaInicio) && esFechaValidaDMA(fechaFin) && compararDMA(fechaFin, fechaInicio) <= 0
        ? 'La fecha de finalización debe ser mayor a la fecha de inicio'
        : '';
    return (
      <div className="modificacion-proyinv-container">
        <div className="container">
          <div className="page-header">
            <button onClick={volverALista} className="btn-back">← Volver a lista de proyectos</button>
            <h1>Crear Proyecto de Investigación</h1>
            <label className="btn-precargar">
              <input
                type="file"
                accept=".pdf,application/pdf"
                style={{ display: 'none' }}
                disabled={precargandoPdf}
                onChange={async (e) => {
                  const file = e.target.files?.[0];
                  if (!file) return;
                  setPrecargandoPdf(true);
                  setSaveMessage(null);
                  try {
                    // Para resolver nombres a IDs se necesitan los catálogos
                    if (investigadores.length === 0 || grupos.length === 0 || tiposProd.length === 0 ||
                        catOds.length === 0 || catLineas.length === 0 || proysCurric.length === 0 ||
                        catFinanc.length === 0 || catImpactos.length === 0) {
                      await cargarCatalogos();
                    }
                    // Releer catálogos por si se cargaron ahora (evita cierre sobre valores viejos)
                    let invLista = investigadores.length > 0 ? investigadores : (await obtenerInvestigadores().catch(() => ({ data: [] as Investigador[] }))).data || [];
                    const gruLista = grupos.length > 0 ? grupos : (await obtenerTodosLosGrupos().catch(() => ({ data: [] as GrupoCompleto[] }))).data || [];
                    const tipLista = tiposProd.length > 0 ? tiposProd : ((await obtenerTiposProductosInv().catch(() => ({ data: [] as TipoProductoInv[] })))).data || [];
                    let estLista = estudiantes.length > 0 ? estudiantes : (await obtenerEstudiantes().catch(() => ({ data: [] as Estudiante[] }))).data || [];
                    let semLista = semilleros.length > 0 ? semilleros : (await obtenerSemilleros().catch(() => ({ data: [] as Semillero[] }))).data || [];
                    let odsLista = catOds.length > 0 ? catOds : (await obtenerCatalogoOds().catch(() => ({ data: [] as OdsItem[] }))).data || [];
                    let linLista = catLineas.length > 0 ? catLineas : (await obtenerCatalogoLineasInvestigacion().catch(() => ({ data: [] as LineaInvestigacionItem[] }))).data || [];
                    let finLista = catFinanc.length > 0 ? catFinanc : (await obtenerCatalogoFinanciadores().catch(() => ({ data: [] as FinanciadorCatalogo[] }))).data || [];
                    let impLista = catImpactos.length > 0 ? catImpactos : (await obtenerCatalogoTiposImpacto().catch(() => ({ data: [] as TipoImpactoCatalogo[] }))).data || [];
                    // Si se cargaron recién, sincronizar estado para próximos usos
                    if (investigadores.length === 0 && invLista.length > 0) setInvestigadores(invLista);
                    if (grupos.length === 0 && gruLista.length > 0) setGrupos(gruLista);
                    if (tiposProd.length === 0 && tipLista.length > 0) setTiposProd(tipLista);
                    if (estudiantes.length === 0 && estLista.length > 0) setEstudiantes(estLista);
                    if (semilleros.length === 0 && semLista.length > 0) setSemilleros(semLista);
                    if (catOds.length === 0 && odsLista.length > 0) setCatOds(odsLista);
                    if (catLineas.length === 0 && linLista.length > 0) setCatLineas(linLista);
                    if (catFinanc.length === 0 && finLista.length > 0) setCatFinanc(finLista);
                    if (catImpactos.length === 0 && impLista.length > 0) setCatImpactos(impLista);

                    const resp = await extraerProyectoDesdePdf(file);
                    const d = resp.data;
                    if (d.nombre_proyecto) setNombre(d.nombre_proyecto);
                    if (d.codigo) setCodigo(d.codigo);
                    if (d.fecha_inicio) setFechaInicio(d.fecha_inicio);
                    if (d.fecha_finalizacion) setFechaFin(d.fecha_finalizacion);
                    if (d.convocatoria) setConvocatoria(d.convocatoria.toUpperCase());
                    // Nuevos campos de la ficha (secciones 1, 3 y 9)
                    if (d.valor_total !== null && d.valor_total !== undefined) setValorTotal(formatearMiles(String(d.valor_total)));
                    if (d.resumen) setResumen(d.resumen);
                    if (d.problema_investigacion) setProblemaInv(d.problema_investigacion);
                    if (d.pregunta_problema) setPreguntaProb(d.pregunta_problema);
                    if (d.objetivo_general) setObjetivoGen(d.objetivo_general);
                    if (d.tipo_proyecto) setTipoProyecto(resolverOpcionCatalogo(d.tipo_proyecto, OPCIONES_TIPO_PROYECTO));
                    if (d.subtipo_proyecto) setSubtipoProyecto(resolverOpcionCatalogo(d.subtipo_proyecto, OPCIONES_SUBTIPO_PROYECTO));
                    if (d.financiadores && d.financiadores.length > 0) {
                      // Normalización: si el nombre del PDF ya existe en la BD (aunque
                      // venga con otras mayúsculas o sin espacios), se usa el de la BD
                      setFinanciadoresFilas(d.financiadores.map((f) => {
                        const existente = finLista.find((c) => normAsociado(c.nombre_financiador) === normAsociado(f.nombre));
                        return {
                          nombre: existente ? existente.nombre_financiador : f.nombre,
                          dinero: f.dinero !== null && f.dinero !== undefined ? formatearMiles(String(f.dinero)) : '',
                          especie: f.especie !== null && f.especie !== undefined ? formatearMiles(String(f.especie)) : '',
                          montoTotal: f.monto_total !== null && f.monto_total !== undefined ? formatearMiles(String(f.monto_total)) : ''
                        };
                      }));
                    }
                    if (d.impactos && d.impactos.length > 0) {
                      // Comparación normalizada contra el catálogo TIPOS_IMPACTO (igual
                      // que hace el back): si ya existe (otras mayúsculas/sin tildes),
                      // se usa el nombre de la BD; si no, queda como texto libre y al
                      // guardar el back crea el tipo nuevo. El plazo viene del check.
                      setImpactosFilas(d.impactos.map((im) => {
                        const existente = impLista.find((c) => normAsociado(c.nombre_tipo_impacto) === normAsociado(im.tipo_impacto));
                        const plazo = PLAZOS_IMPACTO.find((p) => normAsociado(p) === normAsociado(im.tipo_plazo)) || '';
                        return {
                          nombre: existente ? existente.nombre_tipo_impacto : im.tipo_impacto,
                          plazo,
                          justificacion: im.justificacion || ''
                        };
                      }));
                    }

                    // Investigador principal por nombre (coincidencia insensible a mayúsculas/tildes base)
                    // Normalizar nombre/grupo: minúsculas, sin tildes, sin espacios repetidos.
                    // La BD puede guardar "INTEROPERABILIDAD TECNOLOGICA Y SEMANTICA" y el PDF traer "Interoperabilidad Tecnologica y Semantíca".
                    const norm = (s: string) => (s || '').trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\s+/g, ' ');
                    if (d.investigador_principal_nombre) {
                      let cand: Investigador | undefined = invLista.find((inv) => norm(inv.nombre) === norm(d.investigador_principal_nombre!));
                      if (!cand) {
                        try {
                          await crearInvestigador(d.investigador_principal_nombre, null);
                          const rec = await obtenerInvestigadores().catch(() => null);
                          if (rec && rec.data) {
                            setInvestigadores(rec.data);
                            invLista = rec.data;
                          }
                          cand = invLista.find((inv) => norm(inv.nombre) === norm(d.investigador_principal_nombre!));
                        } catch (err: any) {
                          console.error('Error creando investigador principal desde PDF:', err);
                        }
                      }
                      if (cand) {
                        setPrincipal(cand);
                        setCoinvest((prev) => prev.filter((c) => String(c.id_investigador) !== String(cand.id_investigador)));
                      }
                    }
                    // Coinvestigadores por nombre
                    let coinvestNoEncontrados: string[] = [];
                    if (d.coinvestigadores_nombres && d.coinvestigadores_nombres.length > 0) {
                      const nuevos: Investigador[] = [];
                      for (const nom of d.coinvestigadores_nombres) {
                        let cand = invLista.find((inv) => norm(inv.nombre) === norm(nom));
                        if (!cand) {
                          try {
                            await crearInvestigador(nom, null);
                            const rec = await obtenerInvestigadores().catch(() => null);
                            if (rec && rec.data) {
                              setInvestigadores(rec.data);
                              invLista = rec.data;
                            }
                            cand = invLista.find((inv) => norm(inv.nombre) === norm(nom));
                          } catch (err: any) {
                            console.error('Error creando coinvestigador desde PDF:', err);
                          }
                        }
                        if (cand && (!principal || norm(cand.nombre) !== norm(d.investigador_principal_nombre || '')) && !coinvest.some((c) => norm(c.nombre) === norm(nom)) && !nuevos.some((c) => norm(c.nombre) === norm(nom))) {
                          nuevos.push(cand);
                        }
                      }
                      if (nuevos.length > 0) setCoinvest((prev) => [...prev, ...nuevos]);
                      coinvestNoEncontrados = d.coinvestigadores_nombres.filter((nom) => !invLista.some((inv) => norm(inv.nombre) === norm(nom)));
                    }
                    // Estudiantes: los roles "Estudiante de pregrado/estudiante de..." se crean en BD si no existen
                    let estNoEncontrados: string[] = [];
                    if (d.estudiantes_nombres && d.estudiantes_nombres.length > 0) {
                      const nuevosE: Estudiante[] = [];
                      for (const nom of d.estudiantes_nombres) {
                        let cand = estLista.find((e) => norm(e.nombre_estudiante) === norm(nom));
                        if (!cand) {
                          try {
                            await crearEstudiante(nom);
                            const rec = await obtenerEstudiantes().catch(() => null);
                            if (rec && rec.data) {
                              setEstudiantes(rec.data);
                              estLista = rec.data;
                            }
                            cand = estLista.find((e) => norm(e.nombre_estudiante) === norm(nom));
                          } catch (err: any) {
                            console.error('Error creando estudiante desde PDF:', err);
                          }
                        }
                        if (cand && !estudiantesSel.some((s) => String(s.id_estudiante) === String(cand.id_estudiante)) && !nuevosE.some((s) => String(s.id_estudiante) === String(cand.id_estudiante))) {
                          nuevosE.push(cand);
                        }
                      }
                      if (nuevosE.length > 0) setEstudiantesSel((prev) => [...prev, ...nuevosE]);
                      estNoEncontrados = d.estudiantes_nombres.filter((nom) => !estLista.some((e) => norm(e.nombre_estudiante) === norm(nom)));
                    }
                    // Grupos por nombre
                    let gruposNoEncontrados: string[] = [];
                    if (d.grupos_nombres && d.grupos_nombres.length > 0) {
                      const nuevosG: GrupoCompleto[] = [];
                      for (const nom of d.grupos_nombres) {
                        const cand = encontrarGrupo(nom, gruLista);
                        if (cand && !gruposSel.some((x) => String(x.id_grupo) === String(cand.id_grupo)) && !nuevosG.some((x) => String(x.id_grupo) === String(cand.id_grupo))) {
                          nuevosG.push(cand);
                        }
                      }
                      if (nuevosG.length > 0) setGruposSel((prev) => [...prev, ...nuevosG]);
                      gruposNoEncontrados = d.grupos_nombres.filter((nom) => !encontrarGrupo(nom, gruLista));
                    }
                    // Semilleros: se crean en BD si no existen
                    let semNoEncontrados: string[] = [];
                    if (d.semilleros_nombres && d.semilleros_nombres.length > 0) {
                      const nuevosS: Semillero[] = [];
                      for (const nom of d.semilleros_nombres) {
                        let cand = semLista.find((s) => norm(s.nombre_semillero) === norm(nom));
                        if (!cand) {
                          try {
                            await crearSemillero(nom, null);
                            const rec = await obtenerSemilleros().catch(() => null);
                            if (rec && rec.data) {
                              setSemilleros(rec.data);
                              semLista = rec.data;
                            }
                            cand = semLista.find((s) => norm(s.nombre_semillero) === norm(nom));
                          } catch (err: any) {
                            console.error('Error creando semillero desde PDF:', err);
                          }
                        }
                        if (cand && !semillerosSel.some((s) => String(s.id_semillero) === String(cand.id_semillero)) && !nuevosS.some((s) => String(s.id_semillero) === String(cand.id_semillero))) {
                          nuevosS.push(cand);
                        }
                      }
                      if (nuevosS.length > 0) setSemillerosSel((prev) => [...prev, ...nuevosS]);
                      semNoEncontrados = d.semilleros_nombres.filter((nom) => !semLista.some((s) => norm(s.nombre_semillero) === norm(nom)));
                    }
                    // ODS y líneas de investigación: se comparan normalizando (sin tildes,
                    // mayúsculas ni el prefijo numérico "2 - ") contra los catálogos de la BD
                    let odsNoEncontrados: string[] = [];
                    if (d.ods_nombres && d.ods_nombres.length > 0) {
                      const elegidos: OdsItem[] = [];
                      for (const nom of d.ods_nombres) {
                        const cand = odsLista.find((o) => normAsociado(o.nombre_ods) === normAsociado(nom));
                        if (cand && !elegidos.some((x) => String(x.id_ods) === String(cand.id_ods)) &&
                            !odsSel.some((x) => String(x.id_ods) === String(cand.id_ods))) {
                          elegidos.push(cand);
                        }
                      }
                      if (elegidos.length > 0) setOdsSel((prev) => [...prev, ...elegidos]);
                      odsNoEncontrados = d.ods_nombres.filter(
                        (nom) => !odsLista.some((o) => normAsociado(o.nombre_ods) === normAsociado(nom))
                      );
                    }
                    let lineasNoEncontradas: string[] = [];
                    if (d.lineas_investigacion_nombres && d.lineas_investigacion_nombres.length > 0) {
                      const elegidas: LineaInvestigacionItem[] = [];
                      for (const nom of d.lineas_investigacion_nombres) {
                        const cand = linLista.find((l) => normAsociado(l.nombre_linea_investigacion) === normAsociado(nom));
                        if (cand && !elegidas.some((x) => String(x.id_linea_investigacion) === String(cand.id_linea_investigacion)) &&
                            !lineasSel.some((x) => String(x.id_linea_investigacion) === String(cand.id_linea_investigacion))) {
                          elegidas.push(cand);
                        }
                      }
                      if (elegidas.length > 0) setLineasSel((prev) => [...prev, ...elegidas]);
                      lineasNoEncontradas = d.lineas_investigacion_nombres.filter(
                        (nom) => !linLista.some((l) => normAsociado(l.nombre_linea_investigacion) === normAsociado(nom))
                      );
                    }
                    const tipoNoResuelto = !!(d.tipo_proyecto && !resolverOpcionCatalogo(d.tipo_proyecto, OPCIONES_TIPO_PROYECTO));
                    const subtipoNoResuelto = !!(d.subtipo_proyecto && !resolverOpcionCatalogo(d.subtipo_proyecto, OPCIONES_SUBTIPO_PROYECTO));
                    // Productos esperados por categoría + cantidad (según catálogo de tipos de producto).
                    // Solo se asignan tipos que YA existen en la BD; si no hay coincidencia,
                    // NO se crea un tipo nuevo: se reporta en el mensaje de faltantes.
                    let productosNoEncontrados: string[] = [];
                    if (d.productos_esperados && d.productos_esperados.length > 0) {
                      try {
                        const acum = new Map<string, number>();
                        const nombrePorId = new Map<string, string>();
                        for (const prod of d.productos_esperados) {
                          const nom = (prod.categoria || '').trim();
                          if (!nom) continue;
                          const cant = Number.isInteger(prod.cantidad) && prod.cantidad > 0 ? prod.cantidad : 1;
                          const cat = encontrarTipoProducto(nom, tipLista);
                          if (!cat) {
                            productosNoEncontrados.push(nom);
                            continue;
                          }
                          const tipoId = String(cat.id_tipo_producto);
                          nombrePorId.set(tipoId, cat.nombre_tipo_producto);
                          acum.set(tipoId, (acum.get(tipoId) || 0) + cant);
                        }
                        if (acum.size > 0) {
                          setProductosSel((prev) => {
                            const m = new Map(prev.map((p) => [p.tipoId, p]));
                            for (const [id, cantidad] of acum) {
                              const base = m.get(id);
                              m.set(id, base
                                ? { ...base, cantidad: base.cantidad + cantidad }
                                : { tipoId: id, nombre: nombrePorId.get(id) || id, cantidad });
                            }
                            return Array.from(m.values());
                          });
                        }
                      } catch (err: any) {
                        console.error('Error precargando productos esperados:', err);
                      }
                    }
                    const principalNoEncontrado = !!(d.investigador_principal_nombre && !invLista.some((inv) => norm(inv.nombre) === norm(d.investigador_principal_nombre!)));
                    // Mensaje único de errores como lista punteada
                    const faltantes: string[] = [];
                    if (coinvestNoEncontrados.length > 0) faltantes.push(`● Coinvestigadores no encontrados en BD: ${coinvestNoEncontrados.join(', ')}.`);
                    if (gruposNoEncontrados.length > 0) faltantes.push(`● Grupos no encontrados en BD: ${gruposNoEncontrados.join(', ')}.`);
                    if (estNoEncontrados.length > 0) faltantes.push(`● Estudiantes no encontrados en BD: ${estNoEncontrados.join(', ')}.`);
                    if (semNoEncontrados.length > 0) faltantes.push(`● Semilleros no encontrados en BD: ${semNoEncontrados.join(', ')}.`);
                    if (productosNoEncontrados.length > 0) faltantes.push(`● Tipos de producto no encontrados en BD: ${productosNoEncontrados.join(', ')}.`);
                    if (odsNoEncontrados.length > 0) faltantes.push(`● ODS no encontrados en BD: ${odsNoEncontrados.join(', ')}.`);
                    if (lineasNoEncontradas.length > 0) faltantes.push(`● Líneas de investigación no encontradas en BD: ${lineasNoEncontradas.join(', ')}.`);
                    if (tipoNoResuelto) faltantes.push(`● Tipo de proyecto no reconocido en el catálogo: ${d.tipo_proyecto}.`);
                    if (subtipoNoResuelto) faltantes.push(`● Subtipo de proyecto no reconocido en el catálogo: ${d.subtipo_proyecto}.`);
                    if (principalNoEncontrado) faltantes.push(`● Investigador principal no encontrado en BD: ${d.investigador_principal_nombre}.`);
                    if (faltantes.length > 0) {
                      setSaveMessage({ type: 'error', text: `No se encontraron los siguientes datos en la BD, por favor verifique su existencia y registrelos manualmente en caso de que no existan: \n${faltantes.join('\n')}` });
                    }
                    if (!d.investigador_principal_nombre && (!d.coinvestigadores_nombres || d.coinvestigadores_nombres.length === 0) && (!d.grupos_nombres || d.grupos_nombres.length === 0) && !d.nombre_proyecto && !d.codigo) {
                      setSaveMessage({ type: 'error', text: 'No se encontraron datos reconocibles en el PDF' });
                    } else if (coinvestNoEncontrados.length === 0 && gruposNoEncontrados.length === 0 && estNoEncontrados.length === 0 && semNoEncontrados.length === 0 && productosNoEncontrados.length === 0 && odsNoEncontrados.length === 0 && lineasNoEncontradas.length === 0 && !tipoNoResuelto && !subtipoNoResuelto && !principalNoEncontrado) {
                      setSaveMessage({ type: 'success', text: 'Datos pre-cargados desde el PDF. Revise y complete el resto antes de guardar.' });
                    }
                  } catch (err: any) {
                    setSaveMessage({ type: 'error', text: err?.message || 'Error al procesar el PDF' });
                  } finally {
                    setPrecargandoPdf(false);
                    e.target.value = '';
                  }
                }}
              />
              {precargandoPdf ? 'Cargando PDF...' : 'Pre cargar Proyecto de Investigación'}
            </label>
          </div>

          <div className="formulario-card">
            {precargandoPdf && (
              <div className="modal-overlay precarga-overlay">
                <div className="precarga-card">
                  <div className="precarga-anim">
                    <div className="precarga-doc" />
                    <div className="precarga-lupa" />
                  </div>
                  <p className="precarga-texto">Pre cargando Proyecto de Investigación<span className="precarga-puntos">...</span></p>
                </div>
              </div>
            )}

            {saveMessage && (
              <div className={`save-message ${saveMessage.type}`}>
                {saveMessage.type === 'success' ? '✅' : '❌'} {saveMessage.text}
              </div>
            )}

            {showValidationModal && (
              <div className="modal-overlay" onClick={() => setShowValidationModal(false)}>
                <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                  <div className="modal-icon">⚠️</div>
                  <h3>Campo obligatorio</h3>
                  <p>{validationMessage}</p>
                  <div className="modal-buttons">
                    <button onClick={() => setShowValidationModal(false)} className="btn-cancelar-modal">Entendido</button>
                  </div>
                </div>
              </div>
            )}

            {invModalOpen && (
              <div className="modal-overlay" onClick={() => setInvModalOpen(false)}>
                <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                  <div className="modal-icon">👨‍🔬</div>
                  <h3>Crear Investigador</h3>
                  <p>Se asignará automáticamente al {invDestino === 'principal' ? 'investigador principal' : 'coinvestigadores'} sin perder lo digitado.</p>
                  <div className="form-grid">
                    <div className="form-group full-width">
                      <label>Nombre *</label>
                      <input type="text" value={invNombre} onChange={(e) => setInvNombre(e.target.value)} placeholder="Nombre del investigador" />
                    </div>
                    <div className="form-group full-width">
                      <label>Link GrupLAC (opcional)</label>
                      <input type="text" value={invLink} onChange={(e) => setInvLink(e.target.value)} placeholder="https://..." />
                    </div>
                  </div>
                  <div className="modal-buttons">
                    <button onClick={() => setInvModalOpen(false)} className="btn-cancelar-modal" disabled={invSaving}>Cancelar</button>
                    <button onClick={guardarInvestigadorModal} className="btn-guardar" disabled={invSaving}>
                      {invSaving ? 'Guardando...' : 'Crear y asignar'}
                    </button>
                  </div>
                </div>
              </div>
            )}

            <form onSubmit={(e) => { e.preventDefault(); handleCrearSubmit(); }}>
              <div className="form-grid">
                <div className="form-group full-width">
                  <label>Nombre del proyecto *</label>
                  <input type="text" value={nombre} maxLength={700} onChange={(e) => setNombre(e.target.value)} placeholder="Nombre del proyecto de investigación" autoFocus />
                </div>
                <div className="form-group">
                  <label>Código *</label>
                  <input type="text" value={codigo} maxLength={20} onChange={(e) => setCodigo(e.target.value.toUpperCase())} placeholder="PPNFF-2020-2080" />
                </div>
                <div className="form-group">
                  <label>Convocatoria *</label>
                  <input type="text" value={convocatoria} maxLength={10} onChange={(e) => setConvocatoria(e.target.value.toUpperCase())} placeholder="PR1-2020" />
                </div>
                <FechaInput label="Fecha de inicio" value={fechaInicio} onChange={setFechaInicio} required />
                <FechaInput label="Fecha de finalización" value={fechaFin} onChange={setFechaFin} required errorExterno={errorFinEnVivo} />
              </div>

              <div className="form-grid" style={{ marginTop: '8px' }}>
                <div className="form-group full-width">
                  <AutocompleteInv
                    label="Investigador Principal *"
                    placeholder="Escriba el nombre del investigador..."
                    items={investigadores.map((i) => ({ id: i.id_investigador, nombre: i.nombre }))}
                    onSelect={seleccionarPrincipal}
                    goCreate={{
                      botonTexto: '+ Crear investigador',
                      onGo: (texto) => abrirInvModal('principal', texto)
                    }}
                    sinCoincidenciasTexto="Sin coincidencias"
                  />
                  {principal && (
                    <div className="seleccionados">
                      <span className="chip chip-principal">{principal.nombre}
                        <button type="button" onClick={() => setPrincipal(null)}>✕</button>
                      </span>
                    </div>
                  )}
                </div>

                <div className="form-group full-width">
                  <AutocompleteInv
                    label="Coinvestigadores"
                    placeholder="Escriba para agregar coinvestigadores..."
                    items={investigadores.map((i) => ({ id: i.id_investigador, nombre: i.nombre }))}
                    excludeIds={coinvestExcluidos}
                    onSelect={agregarCoinvest}
                    yaSeleccionados={coinvest.map((c) => c.nombre)}
                    goCreate={{
                      botonTexto: '+ Crear investigador',
                      onGo: (texto) => abrirInvModal('coinvest', texto)
                    }}
                    sinCoincidenciasTexto="Sin coincidencias"
                  />
                  {coinvest.length > 0 && (
                    <div className="seleccionados">
                      {coinvest.map((c) => (
                        <span key={String(c.id_investigador)} className="chip">{c.nombre}
                          <button type="button" onClick={() => setCoinvest((prev) => prev.filter((x) => String(x.id_investigador) !== String(c.id_investigador)))}>✕</button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="form-group full-width">
                  <AutocompleteInv
                    label="Estudiantes"
                    placeholder="Escriba para agregar estudiantes..."
                    items={estudiantes.map((e) => ({ id: e.id_estudiante, nombre: e.nombre_estudiante }))}
                    excludeIds={estudiantesSel.map((e) => e.id_estudiante)}
                    yaSeleccionados={estudiantesSel.map((e) => e.nombre_estudiante)}
                    onSelect={(item) => {
                      const est = estudiantes.find((e) => String(e.id_estudiante) === String(item.id));
                      if (est) setEstudiantesSel((prev) => [...prev, est]);
                    }}
                    inlineCreate={{ botonTexto: 'Guardar estudiante', onGuardar: (t) => guardarEstudianteInline(t, 'crear') }}
                    sinCoincidenciasTexto="Sin coincidencias"
                  />
                  {estudiantesSel.length > 0 && (
                    <div className="seleccionados">
                      {estudiantesSel.map((s) => (
                        <span key={String(s.id_estudiante)} className="chip">{s.nombre_estudiante}
                          <button type="button" onClick={() => setEstudiantesSel((prev) => prev.filter((x) => String(x.id_estudiante) !== String(s.id_estudiante)))}>✕</button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="form-group full-width">
                  <AutocompleteInv
                    label="Grupos de investigación"
                    placeholder="Escriba para agregar grupos..."
                    items={grupos.map((g) => ({ id: g.id_grupo, nombre: g.nombre_grupo, extra: g.sigla || '' }))}
                    excludeIds={gruposSel.map((g) => g.id_grupo)}
                    yaSeleccionados={gruposSel.map((g) => g.nombre_grupo)}
                    onSelect={(item) => {
                      const g = grupos.find((x) => x.id_grupo === Number(item.id));
                      if (g) setGruposSel((prev) => [...prev, g]);
                    }}
                    sinCoincidenciasTexto="Sin coincidencias (créelo primero en Modificación Manual)"
                  />
                  {gruposSel.length > 0 && (
                    <div className="seleccionados">
                      {gruposSel.map((g) => (
                        <span key={g.id_grupo} className="chip">{g.nombre_grupo}
                          <button type="button" onClick={() => setGruposSel((prev) => prev.filter((x) => x.id_grupo !== g.id_grupo))}>✕</button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="form-group full-width">
                  <AutocompleteInv
                    label="Semilleros"
                    placeholder="Escriba para agregar semilleros..."
                    items={semilleros.map((s) => ({ id: s.id_semillero, nombre: s.nombre_semillero, extra: s.nombre_grupo || '' }))}
                    excludeIds={semillerosSel.map((s) => s.id_semillero)}
                    yaSeleccionados={semillerosSel.map((s) => s.nombre_semillero)}
                    onSelect={(item) => {
                      const s = semilleros.find((x) => String(x.id_semillero) === String(item.id));
                      if (s) setSemillerosSel((prev) => [...prev, s]);
                    }}
                    sinCoincidenciasTexto="Sin coincidencias (créelo primero en Modificación de Semilleros)"
                  />
                  {semillerosSel.length > 0 && (
                    <div className="seleccionados">
                      {semillerosSel.map((s) => (
                        <span key={String(s.id_semillero)} className="chip">{s.nombre_semillero}
                          <button type="button" onClick={() => setSemillerosSel((prev) => prev.filter((x) => String(x.id_semillero) !== String(s.id_semillero)))}>✕</button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="form-group full-width">
                  <AutocompleteInv
                    label="Productos Esperados (tipo + cantidad)"
                    placeholder="Escriba el tipo de producto..."
                    items={tiposProd.map((t) => ({ id: t.id_tipo_producto, nombre: t.nombre_tipo_producto }))}
                    excludeIds={productosSel.map((p) => p.tipoId)}
                    yaSeleccionados={productosSel.map((p) => p.nombre)}
                    onSelect={(item) => {
                      const t = tiposProd.find((x) => String(x.id_tipo_producto) === String(item.id));
                      if (t) setProductosSel((prev) => [...prev, { tipoId: String(t.id_tipo_producto), nombre: t.nombre_tipo_producto, cantidad: 0 }]);
                    }}
                    inlineCreate={{ botonTexto: 'Guardar tipo de producto', onGuardar: (t) => guardarTipoInline(t, false) }}
                    sinCoincidenciasTexto="Sin coincidencias"
                  />
                  {productosSel.length > 0 && (
                    <div className="productos-edit-lista">
                      {productosSel.map((p) => (
                        <div key={p.tipoId} className="producto-edit-row">
                          <span className="producto-edit-nombre">{p.nombre}</span>
                          <input
                            type="number"
                            min={1}
                            step={1}
                            value={p.cantidad}
                            onChange={(e) => {
                              const v = Math.max(0, parseInt(e.target.value || '0', 10) || 0);
                              setProductosSel((prev) => prev.map((x) => (x.tipoId === p.tipoId ? { ...x, cantidad: v } : x)));
                            }}
                            placeholder="Cantidad"
                          />
                          <button type="button" className="btn-quitar" onClick={() => setProductosSel((prev) => prev.filter((x) => x.tipoId !== p.tipoId))}>✕</button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {/* Campos valor, tipo/subtipo, descripciones y vinculaciones */}
              <div className="form-grid" style={{ marginTop: '8px' }}>
                <div className="form-group">
                  <label>Valor total del proyecto</label>
                  <input
                    type="text"
                    inputMode="decimal"
                    value={valorTotal}
                    onChange={(e) => setValorTotal(e.target.value)}
                    onBlur={(e) => setValorTotal(formatearMiles(e.target.value))}
                    placeholder="50.000.000"
                  />
                </div>
                <div className="form-group">
                  <label>Tipo de proyecto</label>
                  <select value={tipoProyecto} onChange={(e) => setTipoProyecto(e.target.value)}>
                    <option value="">— Sin especificar —</option>
                    {OPCIONES_TIPO_PROYECTO.map((t) => (
                      <option key={t} value={t}>{t}</option>
                    ))}
                  </select>
                </div>
                <div className="form-group">
                  <label>Subtipo de proyecto</label>
                  <select value={subtipoProyecto} onChange={(e) => setSubtipoProyecto(e.target.value)}>
                    <option value="">— Sin especificar —</option>
                    {OPCIONES_SUBTIPO_PROYECTO.map((t) => (
                      <option key={t} value={t}>{t}</option>
                    ))}
                  </select>
                </div>

                <div className="form-group full-width">
                  <AutocompleteInv
                    label="Objetivos de Desarrollo Sostenible (ODS)"
                    placeholder="Escriba para agregar ODS..."
                    items={catOds.map((o) => ({ id: o.id_ods, nombre: o.nombre_ods }))}
                    excludeIds={odsSel.map((o) => o.id_ods)}
                    yaSeleccionados={odsSel.map((o) => o.nombre_ods)}
                    onSelect={(item) => {
                      const o = catOds.find((x) => String(x.id_ods) === String(item.id));
                      if (o) setOdsSel((prev) => (prev.some((p) => String(p.id_ods) === String(o.id_ods)) ? prev : [...prev, o]));
                    }}
                    sinCoincidenciasTexto="Sin coincidencias en el catálogo ODS"
                  />
                  {odsSel.length > 0 && (
                    <div className="seleccionados">
                      {odsSel.map((o) => (
                        <span key={String(o.id_ods)} className="chip">{o.nombre_ods}
                          <button type="button" onClick={() => setOdsSel((prev) => prev.filter((x) => String(x.id_ods) !== String(o.id_ods)))}>✕</button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="form-group full-width">
                  <AutocompleteInv
                    label="Líneas de investigación"
                    placeholder="Escriba para agregar líneas..."
                    items={catLineas.map((l) => ({ id: l.id_linea_investigacion, nombre: l.nombre_linea_investigacion }))}
                    excludeIds={lineasSel.map((l) => l.id_linea_investigacion)}
                    yaSeleccionados={lineasSel.map((l) => l.nombre_linea_investigacion)}
                    onSelect={(item) => {
                      const l = catLineas.find((x) => String(x.id_linea_investigacion) === String(item.id));
                      if (l) setLineasSel((prev) => (prev.some((p) => String(p.id_linea_investigacion) === String(l.id_linea_investigacion)) ? prev : [...prev, l]));
                    }}
                    sinCoincidenciasTexto="Sin coincidencias en el catálogo de líneas"
                  />
                  {lineasSel.length > 0 && (
                    <div className="seleccionados">
                      {lineasSel.map((l) => (
                        <span key={String(l.id_linea_investigacion)} className="chip">{l.nombre_linea_investigacion}
                          <button type="button" onClick={() => setLineasSel((prev) => prev.filter((x) => String(x.id_linea_investigacion) !== String(l.id_linea_investigacion)))}>✕</button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="form-group full-width">
                  <AutocompleteInv
                    label="Proyectos curriculares vinculados"
                    placeholder="Escriba para agregar proyectos curriculares..."
                    items={proysCurric.map((p) => ({ id: p.id_proyecto, nombre: p.nombre_proyecto }))}
                    excludeIds={proysCurricSel.map((p) => p.id_proyecto)}
                    yaSeleccionados={proysCurricSel.map((p) => p.nombre_proyecto)}
                    onSelect={(item) => {
                      const p = proysCurric.find((x) => Number(x.id_proyecto) === Number(item.id));
                      if (p) setProysCurricSel((prev) => (prev.some((y) => Number(y.id_proyecto) === Number(p.id_proyecto)) ? prev : [...prev, p]));
                    }}
                    sinCoincidenciasTexto="Sin coincidencias (regístrelo primero en Proyectos Curriculares)"
                  />
                  {proysCurricSel.length > 0 && (
                    <div className="seleccionados">
                      {proysCurricSel.map((p) => (
                        <span key={String(p.id_proyecto)} className="chip">{p.nombre_proyecto}
                          <button type="button" onClick={() => setProysCurricSel((prev) => prev.filter((x) => Number(x.id_proyecto) !== Number(p.id_proyecto)))}>✕</button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="form-group full-width">
                  <label>Financiadores (Dinero / Especie / Monto total)</label>
                  <AutocompleteInv
                    label="Agregar financiador"
                    placeholder="Escriba el nombre del financiador..."
                    items={catFinanc
                      .filter((c) => !financiadoresFilas.some((f) => normAsociado(f.nombre) === normAsociado(c.nombre_financiador)))
                      .map((c) => ({ id: c.id_financiador, nombre: c.nombre_financiador }))}
                    yaSeleccionados={financiadoresFilas.map((f) => f.nombre)}
                    onSelect={(item) => {
                      // Coincide con un financiador existente: se selecciona el de la BD (sin duplicarlo)
                      const c = catFinanc.find((x) => String(x.id_financiador) === String(item.id));
                      if (c) setFinanciadoresFilas((prev) => [...prev, { nombre: c.nombre_financiador, dinero: '', especie: '', montoTotal: '' }]);
                    }}
                    inlineCreate={{
                      botonTexto: 'Crear financiador',
                      guardandoTexto: 'Guardando...',
                      onGuardar: async (texto) => {
                        try {
                          const res = await crearFinanciador(texto);
                          const fila = res.data;
                          if (fila) {
                            setCatFinanc((prev) => (prev.some((p) => String(p.id_financiador) === String(fila.id_financiador)) ? prev : [...prev, fila]));
                            setFinanciadoresFilas((prev) => [...prev, { nombre: fila.nombre_financiador, dinero: '', especie: '', montoTotal: '' }]);
                          }
                        } catch (err: any) {
                          setSaveMessage({ type: 'error', text: err?.message || 'Error al crear el financiador' });
                        }
                      }
                    }}
                    sinCoincidenciasTexto="No existe en la base de datos; créelo con el botón de abajo"
                  />
                  <div className="financiadores-tabla">
                    <div className="financiador-cabecera">
                      <span>Financiador</span>
                      <span>Dinero</span>
                      <span>Especie</span>
                      <span>Monto total</span>
                      <span aria-hidden="true"></span>
                    </div>
                    {financiadoresFilas.map((f, idx) => (
                      <div className="financiador-fila" key={idx}>
                        <input
                          type="text"
                          value={f.nombre}
                          onChange={(e) => setFinanciadoresFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, nombre: e.target.value } : x)))}
                          placeholder="Nombre del financiador"
                        />
                        <input
                          type="text"
                          inputMode="decimal"
                          value={f.dinero}
                          onChange={(e) => setFinanciadoresFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, dinero: e.target.value } : x)))}
                          onBlur={(e) => setFinanciadoresFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, dinero: formatearMiles(e.target.value) } : x)))}
                          placeholder="0"
                        />
                        <input
                          type="text"
                          inputMode="decimal"
                          value={f.especie}
                          onChange={(e) => setFinanciadoresFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, especie: e.target.value } : x)))}
                          onBlur={(e) => setFinanciadoresFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, especie: formatearMiles(e.target.value) } : x)))}
                          placeholder="0"
                        />
                        <input
                          type="text"
                          inputMode="decimal"
                          value={f.montoTotal}
                          onChange={(e) => setFinanciadoresFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, montoTotal: e.target.value } : x)))}
                          onBlur={(e) => setFinanciadoresFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, montoTotal: formatearMiles(e.target.value) } : x)))}
                          placeholder="0"
                        />
                        <button
                          type="button"
                          className="btn-quitar"
                          onClick={() => setFinanciadoresFilas((prev) => prev.filter((_, i) => i !== idx))}
                        >✕</button>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="form-group full-width">
                  <label>Impactos del proyecto (Tipo / Plazo / Justificación)</label>
                  <AutocompleteInv
                    label="Agregar tipo de impacto"
                    placeholder="Escriba para agregar un impacto..."
                    items={catImpactos
                      .filter((c) => !impactosFilas.some((f) => normAsociado(f.nombre) === normAsociado(c.nombre_tipo_impacto)))
                      .map((c) => ({ id: c.id_tipo_impacto, nombre: c.nombre_tipo_impacto }))}
                    yaSeleccionados={impactosFilas.map((f) => f.nombre)}
                    onSelect={(item) => {
                      // Coincide con un tipo existente del catálogo: se usa el de la BD
                      const c = catImpactos.find((x) => String(x.id_tipo_impacto) === String(item.id));
                      if (c) setImpactosFilas((prev) => [...prev, { nombre: c.nombre_tipo_impacto, plazo: '', justificacion: '' }]);
                    }}
                    sinCoincidenciasTexto="Si no existe en el catálogo, escriba el tipo completo en la fila: al guardar se creará como nuevo tipo de impacto"
                  />
                  <div className="impactos-tabla">
                    <div className="impacto-cabecera">
                      <span>Tipo de impacto</span>
                      <span>Tipo de plazo</span>
                      <span>Justificación</span>
                      <span aria-hidden="true"></span>
                    </div>
                    {impactosFilas.map((im, idx) => (
                      <div className="impacto-fila" key={idx}>
                        <input
                          type="text"
                          value={im.nombre}
                          onChange={(e) => setImpactosFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, nombre: e.target.value } : x)))}
                          placeholder="Tipo de impacto"
                        />
                        <select
                          value={im.plazo}
                          onChange={(e) => setImpactosFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, plazo: e.target.value } : x)))}
                        >
                          <option value="">— Sin plazo —</option>
                          {PLAZOS_IMPACTO.map((p) => (
                            <option key={p} value={p}>{p}</option>
                          ))}
                        </select>
                        <textarea
                          rows={3}
                          value={im.justificacion}
                          onChange={(e) => setImpactosFilas((prev) => prev.map((x, i) => (i === idx ? { ...x, justificacion: e.target.value } : x)))}
                          placeholder="Justificación del impacto"
                        />
                        <button
                          type="button"
                          className="btn-quitar"
                          onClick={() => setImpactosFilas((prev) => prev.filter((_, i) => i !== idx))}
                        >✕</button>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="form-group full-width">
                  <label>Resumen ejecutivo</label>
                  <textarea
                    rows={4}
                    value={resumen}
                    onChange={(e) => setResumen(e.target.value)}
                    placeholder="Resumen ejecutivo del proyecto (sección 9 de la ficha)"
                  />
                </div>
                <div className="form-group full-width">
                  <label>Problema de investigación</label>
                  <textarea
                    rows={4}
                    value={problemaInv}
                    onChange={(e) => setProblemaInv(e.target.value)}
                    placeholder="Problema de investigación"
                  />
                </div>
                <div className="form-group full-width">
                  <label>Pregunta del problema</label>
                  <textarea
                    rows={3}
                    value={preguntaProb}
                    onChange={(e) => setPreguntaProb(e.target.value)}
                    placeholder="Pregunta del problema"
                  />
                </div>
                <div className="form-group full-width">
                  <label>Objetivo general</label>
                  <textarea
                    rows={3}
                    value={objetivoGen}
                    onChange={(e) => setObjetivoGen(e.target.value)}
                    placeholder="Objetivo general del proyecto"
                  />
                </div>

              </div>

              <div className="form-buttons">
                <div className="form-buttons-right">
                  <button type="button" onClick={volverALista} className="btn-cancelar" disabled={saving}>Cancelar</button>
                  <button type="submit" className="btn-guardar" disabled={saving}>
                    {saving ? 'Guardando...' : 'Crear Proyecto'}
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      </div>
    );
  }

  // RENDER MODIFICAR

  const esFinalizado = proyecto?.estado === 'FINALIZADO';
  const tipoKey = tipoNovedadSel ? clasificarTipoNovedad(tipoNovedadSel.nombre_tipo_novedad) : 'generica';

  return (
    <div className="modificacion-proyinv-container">
      <div className="container">
        <div className="page-header">
          <button onClick={volverALista} className="btn-back">← Volver a lista de proyectos</button>
          <h1>Modificar Proyecto de Investigación</h1>
          {proyecto && !esFinalizado && proyecto.estado !== 'CANCELADO' && !mostrandoNovedad && (
            <button onClick={() => { setMostrandoNovedad(true); irASeccionNovedad(); }} className="btn-novedad">
              + Crear Novedad
            </button>
          )}
        </div>

        {saveMessage && (
          <div className={`save-message ${saveMessage.type}`}>
            {saveMessage.type === 'success' ? '✅' : '❌'} {saveMessage.text}
          </div>
        )}

        {showValidationModal && (
          <div className="modal-overlay" onClick={() => setShowValidationModal(false)}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
              <div className="modal-icon">⚠️</div>
              <h3>Campo obligatorio</h3>
              <p>{validationMessage}</p>
              <div className="modal-buttons">
                <button onClick={() => setShowValidationModal(false)} className="btn-cancelar-modal">Entendido</button>
              </div>
            </div>
          </div>
        )}

        {loadingDetalle && (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando proyecto...</p>
          </div>
        )}

        {!loadingDetalle && proyecto && (
          <div className="detalle-card">
            <div className="detalle-header">
              <h2 style={{ color: '#ffffff' }}>{proyecto.nombre_proyecto}</h2>
              <span className={`estado-badge ${getEstadoClass(proyecto.estado)}`}>
                {proyecto.estado}
              </span>
            </div>

            <div className="detalle-seccion">
              <h3>Información General</h3>
              <div className="detalle-grid">
                <div className="detalle-item"><label>Código:</label><span>{proyecto.codigo}</span></div>
                <div className="detalle-item"><label>Estado:</label><span>{proyecto.estado}</span></div>
                <div className="detalle-item"><label>Fecha de Inicio:</label><span>{ymdToDMA(proyecto.fecha_inicio)}</span></div>
                <div className="detalle-item"><label>Fecha de Finalización:</label><span>{ymdToDMA(proyecto.fecha_finalizacion)}</span></div>
                {proyecto.convocatoria && (
                  <div className="detalle-item"><label>Convocatoria:</label><span>{proyecto.convocatoria}</span></div>
                )}
                {proyecto.valor_total !== null && proyecto.valor_total !== undefined && proyecto.valor_total !== '' && (
                  <div className="detalle-item"><label>Valor total:</label><span>{formatearMoneda(proyecto.valor_total)}</span></div>
                )}
                {proyecto.nombre_tipo_proyecto && (
                  <div className="detalle-item"><label>Tipo de proyecto:</label><span>{proyecto.nombre_tipo_proyecto}</span></div>
                )}
                {proyecto.nombre_subtipo_proyecto && (
                  <div className="detalle-item"><label>Subtipo de proyecto:</label><span>{proyecto.nombre_subtipo_proyecto}</span></div>
                )}
                {proyecto.nombre_investigador && (
                  <div className="detalle-item full-width"><label>Investigador Principal:</label><span>{proyecto.nombre_investigador}</span></div>
                )}
              </div>
            </div>

            <div className="detalle-seccion">
              <h3>Cierre del Comité</h3>
              <div className="detalle-grid">
                <div className="detalle-item"><label>Fecha Aprobación Cierre:</label><span>{proyecto.fecha_aprob_cierre_comite ? ymdToDMA(proyecto.fecha_aprob_cierre_comite) : 'Pendiente'}</span></div>
                <div className="detalle-item"><label>Número Acta Cierre:</label><span>{proyecto.num_acta_cierre || 'Pendiente'}</span></div>
              </div>
            </div>

              <>
                                <div className="detalle-seccion">
                  <h3>Objetivos de Desarrollo Sostenible (ODS) ({proyecto.ods?.length || 0})</h3>
                  {proyecto.ods && proyecto.ods.length > 0 ? (
                    <div className="lista-asociados">
                      {proyecto.ods.map((o) => (
                        <div key={o.id_ods} className="asociado-item">
                          <span className="asociado-nombre">{o.nombre_ods}</span>
                        </div>
                      ))}
                    </div>
                  ) : (<p className="sin-datos">No hay ODS vinculados</p>)}
                </div>

                <div className="detalle-seccion">
                  <h3>Líneas de Investigación ({proyecto.lineas_investigacion?.length || 0})</h3>
                  {proyecto.lineas_investigacion && proyecto.lineas_investigacion.length > 0 ? (
                    <div className="lista-asociados">
                      {proyecto.lineas_investigacion.map((l) => (
                        <div key={l.id_linea_investigacion} className="asociado-item">
                          <span className="asociado-nombre">{l.nombre_linea_investigacion}</span>
                        </div>
                      ))}
                    </div>
                  ) : (<p className="sin-datos">No hay líneas de investigación vinculadas</p>)}
                </div>

                <div className="detalle-seccion">
                  <h3>Proyectos Curriculares ({proyecto.proyectos_curriculares?.length || 0})</h3>
                  {proyecto.proyectos_curriculares && proyecto.proyectos_curriculares.length > 0 ? (
                    <div className="lista-asociados">
                      {proyecto.proyectos_curriculares.map((pc) => (
                        <div key={String(pc.id_proyecto)} className="asociado-item">
                          <span className="asociado-nombre">{pc.nombre_proyecto}</span>
                        </div>
                      ))}
                    </div>
                  ) : (<p className="sin-datos">No hay proyectos curriculares vinculados</p>)}
                </div>

                <div className="detalle-seccion">
                  <h3>Financiadores ({proyecto.financiadores?.length || 0})</h3>
                  {proyecto.financiadores && proyecto.financiadores.length > 0 ? (
                    <div className="financiadores-tabla">
                      <div className="financiador-cabecera">
                        <span>Financiador</span>
                        <span>Dinero</span>
                        <span>Especie</span>
                        <span>Monto total</span>
                        <span aria-hidden="true"></span>
                      </div>
                      {proyecto.financiadores.map((f, i) => (
                        <div className="financiador-fila solo-lectura" key={f.id_financiador || i}>
                          <span>{f.nombre_financiador}</span>
                          <span>{formatearMoneda(f.dinero)}</span>
                          <span>{formatearMoneda(f.especie)}</span>
                          <span>{formatearMoneda(f.monto_total)}</span>
                          <span aria-hidden="true"></span>
                        </div>
                      ))}
                    </div>
                  ) : (<p className="sin-datos">No hay financiadores registrados</p>)}
                </div>

                <div className="detalle-seccion">
                  <h3>Impactos del Proyecto ({proyecto.impactos?.length || 0})</h3>
                  {proyecto.impactos && proyecto.impactos.length > 0 ? (
                    <div className="impactos-tabla">
                      <div className="impacto-cabecera">
                        <span>Tipo de impacto</span>
                        <span>Tipo de plazo</span>
                        <span>Justificación</span>
                        <span aria-hidden="true"></span>
                      </div>
                      {proyecto.impactos.map((im, i) => (
                        <div className="impacto-fila solo-lectura" key={im.id_tipo_impacto || i}>
                          <span>{im.nombre_tipo_impacto}</span>
                          <span>{im.tipo_plazo || '—'}</span>
                          <span>{im.justificacion || '—'}</span>
                          <span aria-hidden="true"></span>
                        </div>
                      ))}
                    </div>
                  ) : (<p className="sin-datos">No hay impactos registrados</p>)}
                </div>

{(proyecto.resumen || proyecto.problema_investigacion || proyecto.pregunta_problema || proyecto.objetivo_general) && (
                  <div className="detalle-seccion">
                    <h3>Descripciones del Proyecto</h3>
                    <div className="detalle-descripciones">
                      {proyecto.resumen && (
                        <div className="desc-bloque">
                          <label>Resumen ejecutivo</label>
                          <p>{proyecto.resumen}</p>
                        </div>
                      )}
                      {proyecto.problema_investigacion && (
                        <div className="desc-bloque">
                          <label>Problema de investigación</label>
                          <p>{proyecto.problema_investigacion}</p>
                        </div>
                      )}
                      {proyecto.pregunta_problema && (
                        <div className="desc-bloque">
                          <label>Pregunta del problema</label>
                          <p>{proyecto.pregunta_problema}</p>
                        </div>
                      )}
                      {proyecto.objetivo_general && (
                        <div className="desc-bloque">
                          <label>Objetivo general</label>
                          <p>{proyecto.objetivo_general}</p>
                        </div>
                      )}
                    </div>
                  </div>
                )}

              </>

            <div className="detalle-seccion">
              <h3>Coinvestigadores ({proyecto.coinvestigadores?.length || 0})</h3>
              {proyecto.coinvestigadores && proyecto.coinvestigadores.length > 0 ? (
                <div className="lista-asociados">
                  {proyecto.coinvestigadores.map((inv: any) => (
                    <div key={inv.id_investigador} className="asociado-item">
                      <span className="asociado-nombre">{inv.nombre}</span>
                      {inv.link_cvlac && (
                        <a href={inv.link_cvlac} target="_blank" rel="noopener noreferrer" className="asociado-link">CVLAC</a>
                      )}
                    </div>
                  ))}
                </div>
              ) : (<p className="sin-datos">No hay coinvestigadores asociados</p>)}
            </div>

            <div className="detalle-seccion">
              <h3>Estudiantes ({proyecto.estudiantes?.length || 0})</h3>
              {proyecto.estudiantes && proyecto.estudiantes.length > 0 ? (
                <div className="lista-asociados">
                  {proyecto.estudiantes.map((est: any) => (
                    <div key={est.id_estudiante} className="asociado-item">
                      <span className="asociado-nombre">{est.nombre_estudiante}</span>
                    </div>
                  ))}
                </div>
              ) : (<p className="sin-datos">No hay estudiantes asociados</p>)}
            </div>

            <div className="detalle-seccion">
              <h3>Grupos de Investigación ({proyecto.grupos?.length || 0})</h3>
              {proyecto.grupos && proyecto.grupos.length > 0 ? (
                <div className="lista-asociados">
                  {proyecto.grupos.map((grp: any) => (
                    <div key={grp.id_grupo} className="asociado-item">
                      <span className="asociado-nombre">{grp.nombre_grupo}</span>
                      {grp.sigla && <span className="asociado-subinfo">({grp.sigla})</span>}
                    </div>
                  ))}
                </div>
              ) : (<p className="sin-datos">No hay grupos asociados</p>)}
            </div>

            <div className="detalle-seccion">
              <h3>Semilleros ({proyecto.semilleros?.length || 0})</h3>
              {proyecto.semilleros && proyecto.semilleros.length > 0 ? (
                <div className="lista-asociados">
                  {proyecto.semilleros.map((sem: any) => (
                    <div key={sem.id_semillero} className="asociado-item">
                      <span className="asociado-nombre">{sem.nombre_semillero}</span>
                      {sem.nombre_grupo && <span className="asociado-subinfo">({sem.nombre_grupo})</span>}
                    </div>
                  ))}
                </div>
              ) : (<p className="sin-datos">No hay semilleros asociados</p>)}
            </div>

            <div className="detalle-seccion">
              <h3>Productos Esperados ({proyecto.productos_esperados?.length || 0})</h3>
              {proyecto.productos_esperados && proyecto.productos_esperados.length > 0 ? (
                <div className="lista-asociados">
                  {proyecto.productos_esperados.map((prod: any, idx: number) => (
                    <div key={idx} className="asociado-item">
                      <span className="asociado-nombre">{prod.nombre_tipo_producto}</span>
                      <span className="asociado-subinfo">Cantidad: {prod.cantidad}</span>
                    </div>
                  ))}
                </div>
              ) : (<p className="sin-datos">No hay productos esperados registrados</p>)}
            </div>

            {esFinalizado && (
              <div className="detalle-seccion">
                <h3>Productos Entregados ({proyecto.productos_entregados?.length || 0})</h3>
                {proyecto.productos_entregados && proyecto.productos_entregados.length > 0 ? (
                  <div className="lista-asociados">
                    {proyecto.productos_entregados.map((prod: any, idx: number) => (
                      <div key={idx} className="asociado-item">
                        <span className="asociado-nombre">{prod.nombre_tipo_producto}</span>
                        <span className="asociado-subinfo">{prod.nombre_producto}</span>
                      </div>
                    ))}
                  </div>
                ) : (<p className="sin-datos">No hay productos entregados registrados</p>)}
              </div>
            )}

            <div className="detalle-seccion">
              <h3>Informes Parciales ({proyecto.informes_parciales?.length || 0})</h3>
              {proyecto.informes_parciales && proyecto.informes_parciales.length > 0 ? (
                <div className="lista-asociados">
                  {proyecto.informes_parciales.map((inf: any) => (
                    <div key={inf.id_informe} className="asociado-item informe-item">
                      <div className="informe-izquierda">
                        <span className="asociado-nombre">{inf.nombre_informe}</span>
                        {inf.fecha_solicitud && (
                          <span className="asociado-subinfo">Solicitado: {ymdToDMA(inf.fecha_solicitud)}</span>
                        )}
                      </div>
                      <span className={`informe-estado ${inf.estado === 'PRESENTADO' ? 'estado-presentado' : 'estado-no-presentado'}`}>
                        {inf.estado}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (<p className="sin-datos">No hay informes parciales registrados</p>)}
            </div>

            <div className="detalle-seccion">
              <h3>Novedades ({proyecto.novedades?.length || 0})</h3>
              {proyecto.novedades && proyecto.novedades.length > 0 ? (
                <>
                  <div className="filtros-novedades">
                    <div className="filtro-group">
                      <label>Tipo de Novedad:</label>
                      <select value={filtroNovTipo} onChange={(e) => setFiltroNovTipo(e.target.value)}>
                        <option value="">Todos</option>
                        {[...new Set(proyecto.novedades.map((n: any) => n.nombre_tipo_novedad))].map((tipo) => (
                          <option key={tipo} value={tipo}>{tipo}</option>
                        ))}
                      </select>
                    </div>
                    <div className="filtro-group">
                      <label>Desde:</label>
                      <input type="date" value={filtroNovDesde} onChange={(e) => setFiltroNovDesde(e.target.value)} />
                    </div>
                    <div className="filtro-group">
                      <label>Hasta:</label>
                      <input type="date" value={filtroNovHasta} onChange={(e) => setFiltroNovHasta(e.target.value)} />
                    </div>
                    {(filtroNovTipo || filtroNovDesde || filtroNovHasta) && (
                      <button type="button" className="btn-clear-search" onClick={() => { setFiltroNovTipo(''); setFiltroNovDesde(''); setFiltroNovHasta(''); }}>
                        Limpiar filtros
                      </button>
                    )}
                  </div>
                  {(() => {
                    const novedadesFiltradasMod = (proyecto.novedades as any[]).filter((nov: any) => {
                      if (filtroNovTipo && nov.nombre_tipo_novedad !== filtroNovTipo) return false;
                      const fecha = (nov.fecha_novedad || '').split(' ')[0];
                      if (filtroNovDesde && fecha < filtroNovDesde) return false;
                      if (filtroNovHasta && fecha > filtroNovHasta) return false;
                      return true;
                    });
                    if (novedadesFiltradasMod.length === 0) return <p className="sin-datos">No hay novedades que coincidan con el filtro</p>;
                    return (
                      <div className="novedades-lista">
                        {novedadesFiltradasMod.map((nov: any) => (
                          <div key={nov.id_novedad} className="novedad-item">
                      <div className="novedad-header">
                        <span className="novedad-tipo">{nov.nombre_tipo_novedad}</span>
                        <span className="novedad-fecha">{ymdToDMAHora(nov.fecha_novedad)}</span>
                      </div>
                      {nov.motivo && <p className="novedad-motivo"><strong>Motivo:</strong> {nov.motivo}</p>}
                      {nov.descripcion && <p className="novedad-descripcion">{nov.descripcion}</p>}
                      {(nov.fecha_aprob_comite || nov.num_acta_comite || nov.fecha_aprob_consejo || nov.num_acta_consejo) && (
                        <div className="novedad-aprobaciones">
                          {(nov.fecha_aprob_comite || nov.num_acta_comite) && (
                            <span className="novedad-aprobacion"><strong>Comité:</strong> {[ymdToDMAHora(nov.fecha_aprob_comite), nov.num_acta_comite].filter(Boolean).join('  ')}</span>
                          )}
                          {(nov.fecha_aprob_consejo || nov.num_acta_consejo) && (
                            <span className="novedad-aprobacion"><strong>Consejo:</strong> {[ymdToDMAHora(nov.fecha_aprob_consejo), nov.num_acta_consejo].filter(Boolean).join('  ')}</span>
                          )}
                        </div>
                      )}
                    </div>
                  ))}
                      </div>
                    );
                  })()}
                </>
              ) : (<p className="sin-datos">No hay novedades registradas</p>)}
            </div>

            {mostrandoNovedad && (
              <div className="detalle-seccion novedad-seccion" id="seccion-crear-novedad">
                <h3>Crear Novedad</h3>

                {!tipoNovedadSel ? (
                  <div className="tipos-novedad-grid">
                    {tiposNovedad.map((t) => (
                      <button key={t.id_tipo_novedad} type="button" className="tipo-novedad-btn" onClick={() => iniciarNovedad(t)}>
                        {t.nombre_tipo_novedad}
                      </button>
                    ))}
                    {tiposNovedad.length === 0 && <p className="sin-datos">No hay tipos de novedad registrados</p>}
                  </div>
                ) : (
                  <div className="formulario-card novedad-form">
                    <div className="novedad-tipo-actual">
                      <strong>Tipo:</strong> {tipoNovedadSel.nombre_tipo_novedad}
                      <button type="button" className="btn-cambiar-tipo" onClick={() => setTipoNovedadSel(null)}>Cambiar</button>
                    </div>

                    {(tipoKey === 'prorroga' || tipoKey === 'suspension') && (
                      <div className="form-grid">
                        <div className="form-group full-width">
                          <p className="novedad-ayuda">Fecha de finalización actual: <strong>{ymdToDMA(proyecto.fecha_finalizacion)}</strong></p>
                        </div>
                        {tipoKey === 'prorroga' ? (
                          <FechaInput label="Nueva fecha de finalización" value={nuevaFechaFin} onChange={setNuevaFechaFin} required />
                        ) : (
                          <>
                            <div className="form-group full-width">
                              <div className="susp-tiempo-row">
                                <div className="susp-campo">
                                  <label>Meses a suspender (0-12)</label>
                                  <input
                                    type="number"
                                    min={0}
                                    max={12}
                                    step={1}
                                    value={mesesSusp}
                                    onChange={(e) => actualizarSuspension(e.target.value, diasSusp)}
                                    placeholder="0"
                                  />
                                </div>
                                <div className="susp-campo">
                                  <label>Días a suspender (0-31)</label>
                                  <input
                                    type="number"
                                    min={0}
                                    max={31}
                                    step={1}
                                    value={diasSusp}
                                    onChange={(e) => actualizarSuspension(mesesSusp, e.target.value)}
                                    placeholder="0"
                                  />
                                </div>
                              </div>
                            </div>
                            <FechaInput label="Nueva fecha de finalización" value={nuevaFechaFin} onChange={() => {}} required disabled />
                          </>
                        )}
                      </div>
                    )}

                    {tipoKey === 'cambio_productos' && (
                      <div className="form-group full-width">
                        <AutocompleteInv
                          label="Tipos de producto (tipo + cantidad)"
                          placeholder="Escriba el tipo de producto..."
                          items={tiposProd.map((t) => ({ id: t.id_tipo_producto, nombre: t.nombre_tipo_producto }))}
                          excludeIds={productosEdit.map((p) => p.tipoId)}
                          yaSeleccionados={productosEdit.map((p) => p.nombre)}
                          onSelect={(item) => {
                            const t = tiposProd.find((x) => String(x.id_tipo_producto) === String(item.id));
                            if (t) setProductosEdit((prev) => [...prev, { tipoId: String(t.id_tipo_producto), nombre: t.nombre_tipo_producto, cantidad: 0 }]);
                          }}
                          inlineCreate={{ botonTexto: 'Guardar tipo de producto', onGuardar: (t) => guardarTipoInline(t, true) }}
                          sinCoincidenciasTexto="Sin coincidencias"
                        />
                        <div className="productos-edit-lista">
                          {productosEdit.map((p) => (
                            <div key={p.tipoId} className="producto-edit-row">
                              <span className="producto-edit-nombre">{p.nombre}</span>
                              <input
                                type="number"
                                min={1}
                                step={1}
                                value={p.cantidad}
                                onChange={(e) => {
                                  const v = Math.max(0, parseInt(e.target.value || '0', 10) || 0);
                                  setProductosEdit((prev) => prev.map((x) => (x.tipoId === p.tipoId ? { ...x, cantidad: v } : x)));
                                }}
                                placeholder="Cantidad"
                              />
                              <button type="button" className="btn-quitar" onClick={() => setProductosEdit((prev) => prev.filter((x) => x.tipoId !== p.tipoId))}>✕</button>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {tipoKey === 'vinculacion_est' && (
                      <div className="form-group full-width">
                        <AutocompleteInv
                          label="Estudiantes a vincular"
                          placeholder="Escriba para agregar estudiantes..."
                          items={estudiantes.map((e) => ({ id: e.id_estudiante, nombre: e.nombre_estudiante }))}
                          excludeIds={[
                            ...(proyecto.estudiantes || []).map((e: any) => String(e.id_estudiante)),
                            ...vinculadosNuevos.map((e) => String(e.id_estudiante))
                          ]}
                          yaSeleccionados={[
                            ...(proyecto.estudiantes || []).map((e: any) => e.nombre_estudiante as string),
                            ...vinculadosNuevos.map((e) => e.nombre_estudiante)
                          ]}
                          onSelect={(item) => {
                            const est = estudiantes.find((e) => String(e.id_estudiante) === String(item.id));
                            if (est) setVinculadosNuevos((prev) => [...prev, est]);
                          }}
                          inlineCreate={{ botonTexto: 'Guardar estudiante', onGuardar: (t) => guardarEstudianteInline(t, 'novedad') }}
                          sinCoincidenciasTexto="Sin coincidencias"
                        />
                        {vinculadosNuevos.length > 0 && (
                          <div className="seleccionados">
                            {vinculadosNuevos.map((s) => (
                              <span key={String(s.id_estudiante)} className="chip">{s.nombre_estudiante}
                                <button type="button" onClick={() => setVinculadosNuevos((prev) => prev.filter((x) => String(x.id_estudiante) !== String(s.id_estudiante)))}>✕</button>
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    )}

                    {tipoKey === 'desvinculacion_est' && (
                      <>
                        <p className="novedad-ayuda">Marque los estudiantes a desvincular (casilla “Desvincular”).</p>
                        {(proyecto.estudiantes || []).length > 0 ? (
                          <div className="lista-asociados">
                            {(proyecto.estudiantes || []).map((est: any) => (
                              <div key={est.id_estudiante} className="asociado-item">
                                <span className="asociado-nombre">{est.nombre_estudiante}</span>
                                <label className="desvincular-check">
                                  <input
                                    type="checkbox"
                                    checked={desvincularIds.includes(String(est.id_estudiante))}
                                    onChange={(e) => {
                                      const id = String(est.id_estudiante);
                                      setDesvincularIds((prev) => (e.target.checked ? [...prev, id] : prev.filter((x) => x !== id)));
                                    }}
                                  />
                                  Desvincular
                                </label>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <p className="sin-datos">No hay estudiantes asociados</p>
                        )}
                      </>
                    )}

                    {tipoKey === 'cierre' && (
                      <div className="form-grid">
                        <FechaInput label="Fecha de finalización del proyecto" value={fechaFinCierre} onChange={setFechaFinCierre} required />
                        <div className="form-group full-width">
                          <AutocompleteInv
                            label="Productos entregados (tipo + nombre/título referenciado en Normas APA)"
                            placeholder="Escriba el tipo de producto..."
                            items={tiposProd.map((t) => ({ id: t.id_tipo_producto, nombre: t.nombre_tipo_producto }))}
                            onSelect={(item) => {
                              const t = tiposProd.find((x) => String(x.id_tipo_producto) === String(item.id));
                              if (t) setEntregados((prev) => [...prev, { tipoId: String(t.id_tipo_producto), nombreTipo: t.nombre_tipo_producto, nombreProducto: '' }]);
                            }}
                            inlineCreate={{ botonTexto: 'Guardar tipo de producto', onGuardar: async (texto) => {
                              const existente = tiposProd.find((t) => t.nombre_tipo_producto.toLowerCase() === texto.toLowerCase());
                              if (existente) {
                                setEntregados((prev) => [...prev, { tipoId: String(existente.id_tipo_producto), nombreTipo: existente.nombre_tipo_producto, nombreProducto: '' }]);
                                return;
                              }
                              const res = await crearTipoProductoInv(texto);
                              const rec = await obtenerTiposProductosInv().catch(() => null);
                              if (rec && rec.data) {
                                setTiposProd(rec.data);
                                const creado = rec.data.find((t) => t.nombre_tipo_producto.toLowerCase() === texto.toLowerCase());
                                if (creado) {
                                  setEntregados((prev) => [...prev, { tipoId: String(creado.id_tipo_producto), nombreTipo: creado.nombre_tipo_producto, nombreProducto: '' }]);
                                  return;
                                }
                              }
                              setEntregados((prev) => [...prev, { tipoId: String(res.data?.id_tipo_producto || texto), nombreTipo: texto, nombreProducto: '' }]);
                            } }}
                            sinCoincidenciasTexto="Sin coincidencias"
                          />
                          {entregados.length > 0 && (
                            <div className="productos-edit-lista">
                              {entregados.map((e, idx) => (
                                <div key={`${e.tipoId}-${idx}`} className="producto-edit-row entregado-row">
                                  <span className="producto-edit-nombre">{e.nombreTipo}</span>
                                  <input
                                    type="text"
                                    value={e.nombreProducto}
                                    onChange={(ev) => {
                                      const v = ev.target.value;
                                      setEntregados((prev) => prev.map((x, i) => (i === idx ? { ...x, nombreProducto: v } : x)));
                                    }}
                                    placeholder="Nombre o título referenciado en Normas APA"
                                  />
                                  <button type="button" className="btn-quitar" onClick={() => setEntregados((prev) => prev.filter((_, i) => i !== idx))}>✕</button>
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                        <FechaInput label="Fecha aprobación del cierre por comité" value={fechaCierre} onChange={setFechaCierre} required />
                        <div className="form-group">
                          <label>Número de acta de cierre *</label>
                          <input type="text" value={numActaCierre} maxLength={50} onChange={(e) => setNumActaCierre(e.target.value)} placeholder="N.º acta de cierre" />
                        </div>
                      </div>
                    )}

                    {tipoKey === 'informes' && (() => {
                      const listaInf: any[] = proyecto.informes_parciales || [];
                      const pendientes = listaInf.filter((i: any) => i.estado !== 'PRESENTADO');
                      return (
                        <>
                          {pendientes.length > 0 ? (
                            <p className="novedad-ayuda">Marque con el chulito verde (✔) los informes que pasan a PRESENTADO.</p>
                          ) : listaInf.length === 0 ? (
                            <div className="novedad-ayuda">
                              <p style={{ margin: '0 0 8px 0' }}>Este proyecto aún no tiene informes parciales generados (se crean 1 por cada 6 meses entre inicio y fin).</p>
                              <button type="button" className="btn-guardar" onClick={regenerarInformes} disabled={saving}>
                                {saving ? 'Generando...' : 'Generar informes según las fechas'}
                              </button>
                            </div>
                          ) : (
                            <p className="novedad-ayuda">Todos los informes parciales ya están en PRESENTADO, no hay nada por actualizar.</p>
                          )}
                          {pendientes.length > 0 && (
                            <div className="lista-asociados">
                              {listaInf.map((inf: any) => (
                                <div key={inf.id_informe} className="asociado-item informe-item">
                                  <div className="informe-izquierda">
                                    <span className="asociado-nombre">{inf.nombre_informe}</span>
                                    {inf.fecha_solicitud && (
                                      <span className="asociado-subinfo">Solicitado: {ymdToDMA(inf.fecha_solicitud)}</span>
                                    )}
                                  </div>
                                  {inf.estado !== 'PRESENTADO' ? (
                                    <button
                                      type="button"
                                      className={`btn-check-informe ${informesMarcados.includes(String(inf.id_informe)) ? 'marcado' : ''}`}
                                      onClick={() => {
                                        const id = String(inf.id_informe);
                                        setInformesMarcados((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
                                      }}
                                      title="Marcar como PRESENTADO"
                                    >
                                      {informesMarcados.includes(String(inf.id_informe)) ? '✔' : '○'}
                                    </button>
                                  ) : (
                                    <span className="informe-estado estado-presentado">
                                      {inf.estado}
                                    </span>
                                  )}
                                </div>
                              ))}
                            </div>
                          )}
                        </>
                      );
                    })()}

                    {tipoKey === 'cambio_estado' && (
                      <div className="form-grid">
                        <div className="form-group">
                          <label>Nuevo estado *</label>
                          <select value={nuevoEstado} onChange={(e) => setNuevoEstado(e.target.value)}>
                            <option value="">Seleccione...</option>
                            <option value="VIGENTE">Vigente</option>
                            <option value="CRITICO">Critico</option>
                            <option value="PROCESO DE FINALIZACION">Proceso de Finalizacion</option>
                          </select>
                        </div>
                      </div>
                    )}

                    {tipoKey === 'cancelacion' && (
                      <p className="novedad-ayuda">Al guardar, el estado del proyecto pasará a CANCELADO. No hay campos editables.</p>
                    )}

                    <div className="form-grid" style={{ marginTop: '8px' }}>
                      {requiereGrupoConsejo(tipoKey, nuevoEstado) && (
                        <>
                          <FechaInput label="Fecha aprobación Consejo de Facultad de Ingeniería" value={fechaConsejo} onChange={setFechaConsejo} required />
                          <div className="form-group">
                            <label>Número de acta Consejo de Facultad de Ingeniería *</label>
                            <input type="text" value={numActaConsejo} maxLength={50} onChange={(e) => setNumActaConsejo(e.target.value)} placeholder="N.º acta Consejo de Facultad de Ingeniería" />
                          </div>
                        </>
                      )}
                      {!esCierreNovedad(tipoKey) && requiereGrupoComite(tipoKey) && (
                        <>
                          <FechaInput label="Fecha aprobación Comité de Investigación de la Facultad de Ingeniería" value={fechaComite} onChange={setFechaComite} required />
                          <div className="form-group">
                            <label>Número de acta Comité de Investigación de la Facultad de Ingeniería *</label>
                            <input type="text" value={numActaComite} maxLength={50} onChange={(e) => setNumActaComite(e.target.value)} placeholder="N.º acta Comité de Investigación de la Facultad de Ingeniería" />
                          </div>
                        </>
                      )}
                      <div className="form-group full-width">
                        <label>Motivo * (máx. 500)</label>
                        <textarea value={motivo} maxLength={500} rows={3} onChange={(e) => setMotivo(e.target.value)} placeholder="Motivo de la novedad" />
                      </div>
                    </div>

                    <div className="form-buttons">
                      <div className="form-buttons-right">
                        <button type="button" onClick={() => { setMostrandoNovedad(false); setTipoNovedadSel(null); }} className="btn-cancelar" disabled={saving}>Cancelar</button>
                        <button type="button" onClick={guardarNovedad} className="btn-guardar" disabled={saving}>
                          {saving ? 'Guardando...' : 'Guardar Novedad'}
                        </button>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

function esCierreNovedad(key: TipoNovedadKey): boolean {
  return key === 'cierre';
}

export default ModificacionProyectosInvestigacion;
