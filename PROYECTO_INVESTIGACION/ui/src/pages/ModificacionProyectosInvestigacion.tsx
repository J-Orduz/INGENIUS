import React, { useState, useEffect } from 'react';
import {
  obtenerProyectosInvestigacion, obtenerProyectoInvestigacionPorId, crearProyectoInvestigacion, actualizarProyectoInvestigacion,
  asociarCoinvestigadores, asociarEstudiantes, asociarSemilleros, asociarGrupos, obtenerInvestigadores, crearInvestigador,
  obtenerEstudiantes, crearEstudiante, obtenerTodosLosGrupos, obtenerSemilleros, obtenerTiposProductosInv, crearTipoProductoInv,
  guardarProductosEsperados, guardarProductosEntregados, obtenerTiposNovedad, crearNovedad, actualizarInformeParcial
} from '../services/api';
import type { ProyectoInvestigacion, Investigador, Estudiante, GrupoCompleto, Semillero, TipoProductoInv, TipoNovedad} from '../services/api';
import AutocompleteInv from '../components/AutocompleteInv';
import type { AutocompleteItem } from '../components/AutocompleteInv';
import FechaInput from '../components/FechaInput';
import {esFechaValidaDMA, dmaToYMD, ymdToDMA, ymdToDMAHora, compararDMA, ahoraDMAHora} from '../utils/fechasInv';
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

const CODIGO_REGEX = /^[A-Z0-9]+-\d{4}-\d+$/;
const CONVOCATORIA_REGEX = /^[A-Z0-9]+-\d{4}$/;

function quitarTildes(texto: string): string {
  try {
    return texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  } catch {
    return texto;
  }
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

  // Catálogos
  const [investigadores, setInvestigadores] = useState<Investigador[]>([]);
  const [estudiantes, setEstudiantes] = useState<Estudiante[]>([]);
  const [grupos, setGrupos] = useState<GrupoCompleto[]>([]);
  const [semilleros, setSemilleros] = useState<Semillero[]>([]);
  const [tiposProd, setTiposProd] = useState<TipoProductoInv[]>([]);
  const [tiposNovedad, setTiposNovedad] = useState<TipoNovedad[]>([]);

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
    const [inv, est, gru, sem, tip, tnov] = await Promise.all([
      obtenerInvestigadores().catch(() => ({ data: [] as Investigador[] })),
      obtenerEstudiantes().catch(() => ({ data: [] as Estudiante[] })),
      obtenerTodosLosGrupos().catch(() => ({ data: [] as GrupoCompleto[] })),
      obtenerSemilleros().catch(() => ({ data: [] as Semillero[] })),
      obtenerTiposProductosInv().catch(() => ({ data: [] as TipoProductoInv[] })),
      obtenerTiposNovedad().catch(() => ({ data: [] as TipoNovedad[] }))
    ]);
    if (inv.data) setInvestigadores(inv.data);
    if (est.data) setEstudiantes(est.data);
    if (gru.data) setGrupos(gru.data);
    if (sem.data) setSemilleros(sem.data);
    if (tip.data) setTiposProd(tip.data);
    if (tnov.data) setTiposNovedad(tnov.data);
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
        nuevo = { id_investigador: String(res.data.id_investigador), nombre: invNombre.trim(), link_cvlac: invLink.trim() || null };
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
        investigador_principal_id: String(principal.id_investigador)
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

  const validarComunes = (esCierre: boolean): boolean => {
    if (!motivo.trim()) { fallar('El motivo de la novedad es obligatorio'); return false; }
    if (motivo.trim().length > 500) { fallar('El motivo no puede superar 500 caracteres'); return false; }
    if (!esFechaValidaDMA(fechaConsejo)) { fallar('La fecha de aprobación del consejo es obligatoria (dd/mm/aaaa)'); return false; }
    if (!numActaConsejo.trim()) { fallar('El número de acta del consejo es obligatorio'); return false; }
    if (esCierre) {
      if (!esFechaValidaDMA(fechaCierre)) { fallar('La fecha de aprobación del cierre por comité es obligatoria (dd/mm/aaaa)'); return false; }
      if (!numActaCierre.trim()) { fallar('El número de acta de cierre es obligatorio'); return false; }
      if (!esFechaValidaDMA(fechaFinCierre)) { fallar('La fecha de finalización del proyecto es obligatoria (dd/mm/aaaa)'); return false; }
    } else {
      if (!esFechaValidaDMA(fechaComite)) { fallar('La fecha de aprobación del comité es obligatoria (dd/mm/aaaa)'); return false; }
      if (!numActaComite.trim()) { fallar('El número de acta del comité es obligatorio'); return false; }
    }
    return true;
  };

  const baseNovedad = (tipoId: string, descripcion: string, esCierre: boolean) => ({
    proyecto_investigacion_id: selectedId,
    tipo_novedad_id: tipoId,
    motivo: motivo.trim(),
    descripcion,
    fecha_aprob_consejo: dmaToYMD(fechaConsejo),
    num_acta_consejo: numActaConsejo.trim(),
    fecha_aprob_comite: dmaToYMD(esCierre ? fechaCierre : fechaComite),
    num_acta_comite: esCierre ? numActaCierre.trim() : numActaComite.trim()
  });

  const guardarNovedad = async () => {
    if (!proyecto || !tipoNovedadSel) return;
    const key = clasificarTipoNovedad(tipoNovedadSel.nombre_tipo_novedad);
    const esCierre = key === 'cierre';
    if (!validarComunes(esCierre)) return;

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
          false
        ));
      } else if (key === 'cancelacion') {
        await actualizarProyectoInvestigacion(selectedId, { estado: 'CANCELADO' });
        await crearNovedad(baseNovedad(tipoId, 'Se Canceló el proyecto', false));
      } else if (key === 'suspension') {
        await actualizarProyectoInvestigacion(selectedId, {
          fecha_finalizacion: dmaToYMD(nuevaFechaFin),
          estado: 'SUSPENDIDO'
        });
        await crearNovedad(baseNovedad(tipoId, 'Se suspendió el proyecto', false));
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
        await crearNovedad(baseNovedad(tipoId, partes.join(', '), false));
      } else if (key === 'vinculacion_est') {
        const actuales = (proyecto.estudiantes || []).map((e: any) => String(e.id_estudiante));
        const nuevos = vinculadosNuevos.map((e) => String(e.id_estudiante)).filter((id) => !actuales.includes(id));
        await asociarEstudiantes(selectedId, [...actuales, ...nuevos]);
        const fh = ahoraDMAHora();
        const detalle = vinculadosNuevos.map((e) => `Se vinculo el estudiante ${e.nombre_estudiante} el ${fh}`).join(', ');
        await crearNovedad(baseNovedad(tipoId, detalle, false));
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
        await crearNovedad(baseNovedad(tipoId, nombres, false));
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
        await crearNovedad(baseNovedad(tipoId, 'Se cerró el proyecto', true));
      } else if (key === 'informes') {
        for (const idInf of informesMarcados) {
          await actualizarInformeParcial(idInf, { estado: 'PRESENTADO' });
        }
        const detalle = (proyecto.informes_parciales || [])
          .filter((i: any) => informesMarcados.includes(String(i.id_informe)))
          .map((i: any) => `El ${i.nombre_informe} paso a estado PRESENTADO`)
          .join(', ');
        await crearNovedad(baseNovedad(tipoId, detalle, false));
      } else if (key === 'cambio_estado') {
        await actualizarProyectoInvestigacion(selectedId, { estado: nuevoEstado });
        await crearNovedad(baseNovedad(tipoId, `Se cambió el estado del proyecto a ${nuevoEstado}`, false));
      } else {
        await crearNovedad(baseNovedad(tipoId, motivo.trim(), false));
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
          </div>

          <div className="formulario-card">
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
                          <span className="novedad-aprobacion"><strong>Comité:</strong> {[ymdToDMAHora(nov.fecha_aprob_comite), nov.num_acta_comite].filter(Boolean).join('  ')}</span>
                          <span className="novedad-aprobacion"><strong>Consejo:</strong> {[ymdToDMAHora(nov.fecha_aprob_consejo), nov.num_acta_consejo].filter(Boolean).join('  ')}</span>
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
                            label="Productos entregados (tipo + nombre/título)"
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
                                    placeholder="Nombre/título del producto"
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
                      <FechaInput label="Fecha aprobación consejo" value={fechaConsejo} onChange={setFechaConsejo} required />
                      <div className="form-group">
                        <label>Número de acta consejo *</label>
                        <input type="text" value={numActaConsejo} maxLength={50} onChange={(e) => setNumActaConsejo(e.target.value)} placeholder="N.º acta consejo" />
                      </div>
                      {!esCierreNovedad(tipoKey) && (
                        <>
                          <FechaInput label="Fecha aprobación comité" value={fechaComite} onChange={setFechaComite} required />
                          <div className="form-group">
                            <label>Número de acta comité *</label>
                            <input type="text" value={numActaComite} maxLength={50} onChange={(e) => setNumActaComite(e.target.value)} placeholder="N.º acta comité" />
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
