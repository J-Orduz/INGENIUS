import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { obtenerGraficoPastelPorTipo, obtenerGraficoBarrasPorProyectos, obtenerGruposFiltro, obtenerProyectosFiltro, obtenerTiposProductoFiltro, obtenerClasificacionesFiltro, consultarProductividad,
  obtenerGruposPorProyecto, exportarResultadosProductividad, obtenerTiposRevistaFiltro, obtenerRevistasFiltro} from '../services/api';
import type { DatoTipoProductoPastel, RespuestaGraficoBarras, GrupoSimple, ProyectoSimple, FiltrosProductividad, ProductoResultado, RevistaFiltro} from '../services/api';
import ResumenFiltros from '../components/ResumenFiltros';
import EstadisticasProductos from '../components/EstadisticasProductos';
import TablaResultados from '../components/TablaResultados';
import BotonExportar from '../components/BotonExportar';
import '../styles/Productividad.css';
import DatalistInput from '../components/DatalistInput';

interface ProductividadProps {
  onNavigate: (page: string) => void;
}

// Mapeo de tipos a iconos
const iconosPorTipo: { [key: string]: string } = {
  'Artículos': './Artículo.png',
  'Libros': './Libro.png',
  'Capítulos': './CapLibro.png',
  'Software': './Software.png',
  'Prototipos': './Prototipo.png',
  'Trabajos Dirigidos': './TDirigidos.png',
  'Eventos Científicos': './Eventos.png'
};

// Mapeo de tipos a colores
const coloresPorTipo: { [key: string]: string } = {
  'Artículos': '#003366',
  'Libros': '#ff6600',
  'Capítulos': '#2e7d32',
  'Software': '#1565c0',
  'Prototipos': '#cd7f32',
  'Trabajos Dirigidos': '#9c27b0',
  'Eventos Científicos': '#f44336'
};

// Modos de visualización
type ModoVisualizacion = 'graficos' | 'resultados';

const Productividad: React.FC<ProductividadProps> = ({ onNavigate }) => {
  // Estado del panel desplegable
  const [filtrosAbiertos, setFiltrosAbiertos] = useState(false);
  const [modoActual, setModoActual] = useState<ModoVisualizacion>('graficos');
  
  // Estados para filtros
  const [anio, setAnio] = useState<string>('');
  const [anioInicio, setAnioInicio] = useState<string>('');
  const [anioFin, setAnioFin] = useState<string>('');
  const [proyecto, setProyecto] = useState<string>('');
  const [nombreGrupo, setNombreGrupo] = useState<string>('');
  const [tipoProducto, setTipoProducto] = useState<string>('');
  const [nombreProducto, setNombreProducto] = useState<string>('');
  const [clasificacion, setClasificacion] = useState<string>('');
  const [issn, setIssn] = useState<string>('');
  const [tipoRevista, setTipoRevista] = useState<string>('');
  const [nombreRevista, setNombreRevista] = useState<string>('');
  const [resultadosEstadisticas, setResultadosEstadisticas] = useState<any>(null);
  const [totalGrupos, setTotalGrupos] = useState(0);
  const [gruposFiltrados, setGruposFiltrados] = useState<GrupoSimple[]>([]);
  
  // Estados para datos de los selects
  const [grupos, setGrupos] = useState<GrupoSimple[]>([]);
  const [proyectos, setProyectos] = useState<ProyectoSimple[]>([]);
  const [tiposProducto, setTiposProducto] = useState<{ valor: string; label: string }[]>([]);
  const [clasificaciones, setClasificaciones] = useState<string[]>([]);
  const [tiposRevista, setTiposRevista] = useState<string[]>([]);
  const [revistasDisponibles, setRevistasDisponibles] = useState<RevistaFiltro[]>([]);
  
  const [loading, setLoading] = useState(false);
  const [loadingFiltros, setLoadingFiltros] = useState(true);
  void loadingFiltros;
  // Estados para gráficos
  const [datosPastel, setDatosPastel] = useState<DatoTipoProductoPastel[]>([]);
  const [totalGeneral, setTotalGeneral] = useState(0);
  const [datosBarras, setDatosBarras] = useState<RespuestaGraficoBarras | null>(null);
  const [totalesPorTipo, setTotalesPorTipo] = useState<{ tipo: string; total: number; icono: string; color: string }[]>([]);
  
  // Estados para resultados de consulta
  const [resultadosConsulta, setResultadosConsulta] = useState<ProductoResultado[]>([]);
  const [filtrosAplicados, setFiltrosAplicados] = useState<FiltrosProductividad>({});
  const [totalResultados, setTotalResultados] = useState(0);

  const proyectosOptions = proyectos.map(p => ({
    value: p.nombre_proyecto,
    label: p.nombre_proyecto
  }));

  const gruposOptions = gruposFiltrados.map(g => ({
    value: g.nombre_grupo,
    label: g.nombre_grupo
  }));

  const tiposProductoOptions = tiposProducto.map(t => ({
    value: t.valor,
    label: t.label
  }));

  const revistasOptions = revistasDisponibles.map(r => ({
    value: r.valor,
    label: r.label
  }));

  const etiquetasTipoRevista: { [key: string]: string } = {
    'NACIONAL': 'Nacional',
    'HOMOLOGADA': 'Homologada'
  };
  // Validación de fechas
  const validarFechas = (): boolean => {
    // Si hay año específico
    if (anio && anio.trim() !== '') {
      if (anioInicio && anioInicio.trim() !== '') {
        alert('No puede seleccionar "Año específico" junto con "Año de inicio" o "Año de fin".');
        return false;
      }
      if (anioFin && anioFin.trim() !== '') {
        alert('No puede seleccionar "Año específico" junto con "Año de inicio" o "Año de fin".');
        return false;
      }
      const anioNum = parseInt(anio);
      if (isNaN(anioNum) || anioNum < 1900 || anioNum > new Date().getFullYear() + 10) {
        alert('Por favor ingrese un año válido (entre 1900 y ' + (new Date().getFullYear() + 10) + ')');
        return false;
      }
    }
    
    // Si hay año de inicio o año de fin
    if ((anioInicio && anioInicio.trim() !== '') || (anioFin && anioFin.trim() !== '')) {
      // Verificar que si hay año de inicio, no haya año específico
      if (anio && anio.trim() !== '') {
        alert('No puede seleccionar "Año específico" junto con "Año de inicio" o "Año de fin".');
        return false;
      }
      
      // Validar año de inicio
      if (anioInicio && anioInicio.trim() !== '') {
        const inicioNum = parseInt(anioInicio);
        if (isNaN(inicioNum) || inicioNum < 1900 || inicioNum > new Date().getFullYear() + 10) {
          alert('Por favor ingrese un año de inicio válido (entre 1900 y ' + (new Date().getFullYear() + 10) + ')');
          return false;
        }
      }
      
      // Validar año de fin
      if (anioFin && anioFin.trim() !== '') {
        const finNum = parseInt(anioFin);
        if (isNaN(finNum) || finNum < 1900 || finNum > new Date().getFullYear() + 10) {
          alert('Por favor ingrese un año de fin válido (entre 1900 y ' + (new Date().getFullYear() + 10) + ')');
          return false;
        }
      }
      
      // Validar que año de fin sea mayor o igual a año de inicio
      if (anioInicio && anioInicio.trim() !== '' && anioFin && anioFin.trim() !== '') {
        const inicioNum = parseInt(anioInicio);
        const finNum = parseInt(anioFin);
        if (finNum < inicioNum) {
          alert('El año de fin debe ser mayor o igual al año de inicio');
          return false;
        }
      }
    }
    
    return true;
  };

  // Construir objeto de filtros
  const construirFiltros = (): FiltrosProductividad => {
    const filtros: FiltrosProductividad = {};
    
    if (proyecto) filtros.proyecto = proyecto;
    if (nombreGrupo) filtros.nombre_grupo = nombreGrupo;
    if (tipoProducto) filtros.tipo_producto = tipoProducto;
    if (nombreProducto) filtros.nombre_producto = nombreProducto;
    if (clasificacion) filtros.clasificacion = clasificacion;
    if (issn) filtros.issn = issn;
    if (tipoRevista) filtros.tipo_revista = tipoRevista;
    if (nombreRevista && nombreRevista.trim() !== '') filtros.nombre_revista = nombreRevista.trim();
    
    // Fechas: prioridad al año específico
    if (anio && anio.trim() !== '') {
      filtros.anio = parseInt(anio);
    } else {
      if (anioInicio && anioInicio.trim() !== '') {
        filtros.anio_inicio = parseInt(anioInicio);
      }
      if (anioFin && anioFin.trim() !== '') {
        filtros.anio_fin = parseInt(anioFin);
      }
    }
    
    return filtros;
  };

  // Cargar datos de filtros
  useEffect(() => {
    const cargarFiltros = async () => {
      setLoadingFiltros(true);
      try {
        const [gruposRes, proyectosRes, tiposRes, clasificacionesRes, tiposRevistaRes] = await Promise.all([
          obtenerGruposFiltro(),
          obtenerProyectosFiltro(),
          obtenerTiposProductoFiltro(),
          obtenerClasificacionesFiltro(),
          obtenerTiposRevistaFiltro()
        ]);
        
        if (gruposRes.status === 'success' && gruposRes.data) {
          setGrupos(gruposRes.data);
        }
        if (proyectosRes.status === 'success' && proyectosRes.data) {
          setProyectos(proyectosRes.data);
        }
        if (tiposRes.status === 'success' && tiposRes.data) {
          setTiposProducto(tiposRes.data);
        }
        if (clasificacionesRes.status === 'success' && clasificacionesRes.data) {
          setClasificaciones(clasificacionesRes.data);
        }
        if (tiposRevistaRes.status === 'success' && tiposRevistaRes.data) {
          setTiposRevista(tiposRevistaRes.data);
        }
      } catch (error) {
        console.error('Error cargando filtros:', error);
      } finally {
        setLoadingFiltros(false);
      }
    };
    
    cargarFiltros();
  }, []);

  // Cargar datos iniciales de gráficos
  useEffect(() => {
    cargarGraficos();
  }, []);

  // Limpiar el grupo seleccionado cuando cambia el proyecto
  useEffect(() => {
    if (proyecto) {
      setNombreGrupo('');  // Limpiar el campo de grupo
    }
  }, [proyecto]);

  // Cuando se selecciona una clasificación, un tipo de revista o un nombre de revista,
  // automáticamente seleccionar ARTICULOS en tipo de producto
  useEffect(() => {
    if (clasificacion || tipoRevista || (nombreRevista && nombreRevista.trim() !== '')) {
      // Buscar el valor correspondiente para 'ARTICULOS' en las opciones de tipos de producto
      const articulosOption = tiposProducto.find(t => t.label === 'Artículos');
      if (articulosOption) {
        setTipoProducto(articulosOption.valor);
      } else {
        setTipoProducto('ARTICULOS');
      }
    }
  }, [clasificacion, tipoRevista, nombreRevista, tiposProducto]);

  // Cuando el tipo de producto no es ARTICULOS o está vacío, limpiar clasificación y filtros de revista
  useEffect(() => {
    if (!tipoProducto || tipoProducto === '' || tipoProducto !== 'ARTICULOS') {
      setClasificacion('');
      setTipoRevista('');
      setNombreRevista('');
    }
  }, [tipoProducto]);

  // Recargar la lista de revistas disponibles cuando cambia el tipo de revista seleccionado
  useEffect(() => {
    const cargarRevistas = async () => {
      try {
        const response = await obtenerRevistasFiltro(tipoRevista || undefined, undefined, 200);
        if (response.status === 'success' && response.data) {
          setRevistasDisponibles(response.data);
        } else {
          setRevistasDisponibles([]);
        }
      } catch (error) {
        console.error('Error cargando revistas para filtro:', error);
        setRevistasDisponibles([]);
      }
    };
    
    cargarRevistas();
  }, [tipoRevista]);


  const cargarGraficos = async () => {
    setLoading(true);
    try {
      const inicio = anioInicio ? parseInt(anioInicio) : undefined;
      const fin = anioFin ? parseInt(anioFin) : undefined;
      
      const [pastelResponse, barrasResponse] = await Promise.all([
        obtenerGraficoPastelPorTipo(inicio, fin),
        obtenerGraficoBarrasPorProyectos(inicio, fin)
      ]);
      
      if (pastelResponse.status === 'success' && pastelResponse.data) {
        setDatosPastel(pastelResponse.data.tipos_producto);
        setTotalGeneral(pastelResponse.data.total_general);
      }
      
      if (barrasResponse.status === 'success' && barrasResponse.data) {
        setDatosBarras(barrasResponse.data);
        
        const tipos = barrasResponse.data.tipos_producto;
        const datos = barrasResponse.data.datos;
        
        const totalesCalculados = tipos.map(tipo => {
          let total = 0;
          datos.forEach(item => {
            total += item[tipo as keyof typeof item] as number;
          });
          return {
            tipo,
            total,
            icono: iconosPorTipo[tipo] || '📊',
            color: coloresPorTipo[tipo] || '#8884d8'
          };
        });
        
        setTotalesPorTipo(totalesCalculados);
      }
    } catch (error) {
      console.error('Error cargando gráficos:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleConsultar = async () => {
    // Cerrar el panel de filtros
    setFiltrosAbiertos(false);

    // Validar fechas
    if (!validarFechas()) { 
      return;
    }
    
    const filtros = construirFiltros();
    setFiltrosAplicados(filtros);
    
    setLoading(true);
    try {
      const response = await consultarProductividad(filtros);
      
      if (response.status === 'success' && response.data) {
        const productosParaTabla = response.data.productos_individuales || response.data.datos || [];
        setResultadosConsulta(productosParaTabla);
        // Calcular total de productos individuales
      const totalProductos = response.data.productos_individuales 
        ? response.data.productos_individuales.length 
        : response.data.total || 0;
        setTotalResultados(totalProductos);
        setTotalGrupos(response.data.total_grupos || 0); 
        setResultadosEstadisticas(response.data.estadisticas_por_tipo || null);
        setModoActual('resultados');
      } else {
        alert('No se encontraron resultados con los filtros seleccionados');
      }
    } catch (error) {
      console.error('Error consultando productividad:', error);
      alert('Error al consultar los datos');
    } finally {
      setLoading(false);
    }
  };

  const handleVolverAGraficos = () => {
    setModoActual('graficos');
    setResultadosConsulta([]);
    setFiltrosAplicados({});
  };

  const handleLimpiarFiltros = () => {
    setAnio('');
    setAnioInicio('');
    setAnioFin('');
    setProyecto('');
    setNombreGrupo('');
    setTipoProducto('');
    setNombreProducto('');
    setClasificacion('');
    setIssn('');
    setTipoRevista('');
    setNombreRevista('');
    
    if (modoActual === 'resultados') {
      handleVolverAGraficos();
    }
    cargarGraficos();
  };

  const cargarGruposPorProyecto = async (nombreProyecto: string) => {
    if (!nombreProyecto) {
      // Si no hay proyecto seleccionado, mostrar todos los grupos
      setGruposFiltrados(grupos);
      return;
    }
    
    try {
      const response = await obtenerGruposPorProyecto(nombreProyecto);
      if (response.status === 'success' && response.data) {
        setGruposFiltrados(response.data);
      } else {
        setGruposFiltrados(grupos);
      }
    } catch (error) {
      console.error('Error cargando grupos por proyecto:', error);
      setGruposFiltrados(grupos);
    }
  };

  // Efecto para actualizar los grupos filtrados cuando cambia el proyecto
  useEffect(() => {
    if (proyecto) {
      cargarGruposPorProyecto(proyecto);
    } else {
      setGruposFiltrados(grupos);
    }
  }, [proyecto, grupos]);

  // También actualizar cuando se cargan los grupos inicialmente
  useEffect(() => {
    if (grupos.length > 0) {
      if (proyecto) {
        cargarGruposPorProyecto(proyecto);
      } else {
        setGruposFiltrados(grupos);
      }
    }
  }, [grupos]);

  const handleExportar = async (ruta: string, nombre: string) => {
    const filtros = construirFiltros();
    try {
      const response = await exportarResultadosProductividad(filtros, ruta, nombre);
      // Si la respuesta tiene éxito, retornar sin error
      if (response && response.status === 'success') {
        return;
      }
      // Si la respuesta tiene ruta_archivo, también es éxito
      if (response && response.ruta_archivo) {
        return;
      }
      // Si no hay indicación de éxito pero tampoco hay error en la respuesta, asumir éxito
      if (response && !response.error) {
        return;
      }
      throw new Error(response?.detail || response?.message || 'Error desconocido');
    } catch (error) {
      console.error('Error exportando:', error);
      throw error;
    }
  };

  const toggleFiltros = () => {
    setFiltrosAbiertos(!filtrosAbiertos);
  };

  const formatNumber = (num: number): string => {
    return num.toLocaleString('es-CO');
  };

  // Custom tooltip para el gráfico de pastel
  const CustomPieTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      const porcentaje = totalGeneral > 0 ? ((data.total / totalGeneral) * 100).toFixed(1) : 0;
      return (
        <div className="custom-tooltip">
          <div className="tooltip-title">
            <img 
              src={data.icono} 
              alt={data.tipo} 
              className="tooltip-icon"
            />
            <span>{data.tipo}</span>
          </div>
          <p className="tooltip-value">📊 Cantidad: {formatNumber(data.total)}</p>
          <p className="tooltip-percent">📈 Porcentaje: {porcentaje}%</p>
        </div>
      );
    }
    return null;
  };

  // Custom label para el gráfico de pastel
  const renderPieLabel = ({ percent }: any) => {
    return `${(percent * 100).toFixed(1)}%`;
  };

  // Custom tooltip para el gráfico de barras
  const CustomBarTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="custom-tooltip-barras">
          <p className="tooltip-title">{label}</p>
          {payload.map((entry: any, index: number) => (
            <p key={index} className="tooltip-value" style={{ color: entry.color }}>
              {entry.name}: {formatNumber(entry.value)}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  // Abreviar nombres de proyectos
  const abreviarProyecto = (nombre: string): string => {
    const abreviaturas: { [key: string]: string } = {
      'Ingeniería Catastral y Geodesia': 'Ing. Catastral',
      'Ingeniería de Sistemas': 'Ing. Sistemas',
      'Ingeniería Eléctrica': 'Ing. Eléctrica',
      'Ingeniería Electrónica': 'Ing. Electrónica',
      'Ingeniería Industrial': 'Ing. Industrial',
      'Ingeniería Mecánica': 'Ing. Mecánica',
      'Ingeniería Química': 'Ing. Química',
      'Ingeniería Ambiental': 'Ing. Ambiental',
      'Ingeniería Civil': 'Ing. Civil',
      'Doctorado en Ingeniería': 'Doctorado Ing.',
    };
    return abreviaturas[nombre] || nombre;
  };

  // Preparar datos para el gráfico de barras
  const datosBarrasAbreviados = datosBarras?.datos.map(item => ({
    ...item,
    proyecto: abreviarProyecto(item.proyecto),
    nombreCompleto: item.proyecto
  })) || [];

  const barColors = coloresPorTipo;

  return (
    <div className="productividad-container">
      <div className="container">
        {/* Encabezado */}
        <div className="page-header">
          <button onClick={() => onNavigate('home')} className="btn-back">
            ← Volver al Inicio
          </button>
          <h1>Análisis de Productividad</h1>
          {modoActual === 'resultados' && (
            <button onClick={handleVolverAGraficos} className="btn-volver-graficos">
              <img 
                src="./VerGrafico.png" 
                alt="Ver Graficos"
                style={{ width: '25px', height: '25px', objectFit: 'contain', marginRight: '6px', verticalAlign: 'middle' }}
              /> 
              Ver Gráficos
            </button>
          )}
        </div>

        {/* Panel de filtros desplegable */}
        <div className="filtros-card" data-tour="filtros-header">
          <div className="filtros-header" onClick={toggleFiltros}>
            <h3>
              <span 
                style={{ 
                  display: 'inline-block',
                  width: '38px',
                  height: '38px',
                  backgroundImage: 'url(./FiltroBusqueda.png)',
                  backgroundSize: 'contain',
                  backgroundRepeat: 'no-repeat',
                  backgroundPosition: 'center',
                  verticalAlign: 'middle',
                  marginRight: '3px'
                }}
              />
              Filtros de búsqueda
           </h3>
            <span className={`filtros-flecha ${filtrosAbiertos ? 'abierta' : ''}`}>▼</span>
          </div>
          
          {filtrosAbiertos && (
            <div className="filtros-contenido" data-tour="filtros-contenido">
              <div className="filtros-grid">
                <div className="filtro-grupo">
                  <label>Año específico</label>
                  <input
                    type="number"
                    className="filtro-input"
                    placeholder="Ej: 2024"
                    value={anio}
                    onChange={(e) => {
                      setAnio(e.target.value);
                      if (e.target.value) {
                        setAnioInicio('');
                        setAnioFin('');
                      }
                    }}
                    min="1980"
                    max={new Date().getFullYear() + 10}
                  />
                </div>
                
                <div className="filtro-grupo">
                  <label>Año de inicio</label>
                  <input
                    type="number"
                    className="filtro-input"
                    placeholder="Ej: 2020"
                    value={anioInicio}
                    onChange={(e) => {
                      setAnioInicio(e.target.value);
                      if (e.target.value) setAnio('');
                    }}
                    min="1980"
                    max={new Date().getFullYear() + 10}
                  />
                </div>
                
                <div className="filtro-grupo">
                  <label>Año de fin</label>
                  <input
                    type="number"
                    className="filtro-input"
                    placeholder="Ej: 2024"
                    value={anioFin}
                    onChange={(e) => {
                      setAnioFin(e.target.value);
                      if (e.target.value) setAnio('');
                    }}
                    min="1980"
                    max={new Date().getFullYear() + 10}
                  />
                </div>
                
                <div className="filtro-grupo">
                  <div data-tour="proyecto-input" style={{ width: '100%' }}>
                    <DatalistInput
                      label="Proyecto curricular"
                      value={proyecto}
                      onChange={setProyecto}
                      options={proyectosOptions}
                      placeholder="Escriba para buscar un proyecto..."
                    />
                  </div>
                </div>

                <div className="filtro-grupo">
                  <DatalistInput
                    label="Grupo de investigación"
                    value={nombreGrupo}
                    onChange={setNombreGrupo}
                    options={gruposOptions}
                    placeholder="Escriba para buscar un grupo..."
                  />
                </div>

                <div className="filtro-grupo">
                  <DatalistInput
                    label="Tipo de producto"
                    value={tipoProducto}
                    onChange={setTipoProducto}
                    options={tiposProductoOptions}
                    placeholder="Escriba para buscar un tipo de producto..."
                  />
                </div>
                
                <div className="filtro-grupo">
                  <label>Nombre del producto (palabra clave)</label>
                  <input
                    type="text"
                    className="filtro-input"
                    placeholder="Ej: inteligencia artificial"
                    value={nombreProducto}
                    onChange={(e) => setNombreProducto(e.target.value)}
                  />
                </div>
                
                <div className="filtro-grupo">
                  <label>Clasificación de los artículos</label>
                  <select 
                    className="filtro-select"
                    value={clasificacion}
                    onChange={(e) => setClasificacion(e.target.value)}
                  >
                    <option value="">Todas las clasificaciones</option>
                    {clasificaciones.map(c => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </div>
                
                <div className="filtro-grupo">
                  <label>Tipo de revista</label>
                  <select 
                    className="filtro-select"
                    value={tipoRevista}
                    onChange={(e) => {
                      setTipoRevista(e.target.value);
                      // Al cambiar el tipo, limpiar el nombre de revista seleccionado
                      setNombreRevista('');
                    }}
                  >
                    <option value="">Todas las revistas</option>
                    {tiposRevista.map(t => (
                      <option key={t} value={t}>
                        {etiquetasTipoRevista[t] || t}
                      </option>
                    ))}
                  </select>
                </div>
                
                <div className="filtro-grupo">
                  <div style={{ width: '100%' }}>
                    <DatalistInput
                      label="Nombre de la revista"
                      value={nombreRevista}
                      onChange={setNombreRevista}
                      options={revistasOptions}
                      placeholder="Escriba para buscar una revista..."
                    />
                  </div>
                </div>
                
                <div className="filtro-grupo">
                  <label>ISSN (artículos con ese ISSN)</label>
                  <input
                    type="text"
                    className="filtro-input"
                    placeholder="Ej: 0123-4567"
                    value={issn}
                    onChange={(e) => setIssn(e.target.value)}
                  />
                </div>
              </div>
              
              <div className="filtros-botones">
                <button onClick={handleConsultar} className="btn-consultar" data-tour="consultar-btn">
                  <img 
                    src="./Consultar.png" 
                    alt="Consultar"
                    style={{ width: '25px', height: '25px', objectFit: 'contain', marginRight: '6px', verticalAlign: 'middle' }}
                  />
                  Consultar
                </button>
                <button onClick={handleLimpiarFiltros} className="btn-limpiar">
                  <img 
                    src="./LimpiarFiltro.png" 
                    alt="Limpiar filtros"
                    style={{ width: '23px', height: '23px', objectFit: 'contain', marginRight: '6px', verticalAlign: 'middle' }}
                  />
                  Limpiar filtros
                </button>
              </div>
              <small className="filtro-nota">
                * En caso de no seleccionar el año fin, se considerará el año actual como fin del rango. Si no selecciona ningún filtro de año, se mostrarán datos de todos los años disponibles.
              </small>
            </div>
          )}
        </div>

        {/* Estado de carga */}
        {loading && (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando datos...</p>
          </div>
        )}

        {/* Modo Gráficos */}
        {!loading && modoActual === 'graficos' && (datosPastel.length > 0 || datosBarras) && (
          <>
            <div className="graficos-layout">
              {/* Columna izquierda - Gráfico de pastel */}
              <div className="grafico-col grafico-pastel-col">
                <div className="grafico-card">
                  <h2>Distribución por Tipo de Producto</h2>
                  <p className="grafico-subtitulo">
                    Total de productos: <strong>{formatNumber(totalGeneral)}</strong>
                  </p>
                  <ResponsiveContainer width="100%" height={400}>
                    <PieChart>
                      <Pie
                        data={datosPastel}
                        cx="50%"
                        cy="50%"
                        labelLine={true}
                        label={renderPieLabel}
                        outerRadius={130}
                        fill="#8884d8"
                        dataKey="total"
                        cursor="pointer"
                      >
                        {datosPastel.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip content={<CustomPieTooltip />} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Columna derecha - Gráfico de barras */}
              <div className="grafico-col grafico-barras-col">
                <div className="grafico-card">
                  <h2>Distribución de productos por tipo en cada proyecto curricular</h2>
                  {datosBarras && datosBarras.datos.length > 0 ? (
                    <ResponsiveContainer width="100%" height={450}>
                      <BarChart
                        data={datosBarrasAbreviados}
                        margin={{ top: 10, right: 30, left: 33, bottom: 30 }}
                        barSize={35}
                      >
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis 
                          dataKey="proyecto" 
                          angle={-45} 
                          textAnchor="end" 
                          height={70} 
                          interval={0}
                          tick={{ fontSize: 11 }}
                          label={{ 
                            value: 'Proyectos Curriculares', 
                            position: 'bottom', 
                            offset: 15,
                            style: { fill: '#003366', fontWeight: 'bold', fontSize: 15 }
                          }}
                        />
                        <YAxis 
                          tickFormatter={(value) => formatNumber(value)}
                          label={{ 
                            value: 'Cantidad de Productos', 
                            angle: -90, 
                            position: 'center',
                            dx: -40,
                            style: { fill: '#003366', fontWeight: 'bold', fontSize: 15 }
                          }}
                        />
                        <Tooltip content={<CustomBarTooltip />} />
                        {datosBarras.tipos_producto.map((tipo) => (
                          <Bar
                            key={tipo}
                            dataKey={tipo}
                            name={tipo}
                            fill={barColors[tipo] || '#8884d8'}
                          />
                        ))}
                      </BarChart>
                    </ResponsiveContainer>
                  ) : (
                    <p className="no-data">No hay datos disponibles</p>
                  )}
                </div>
              </div>
            </div>

            {/* Contenedor único de convenciones debajo de ambos gráficos */}
            <div className="convenciones-container">
              <h3>
                <span 
                style={{ 
                    display: 'inline-block',
                    width: '20px',
                    height: '20px',
                    backgroundImage: 'url(./Convenciones.png)',
                    backgroundSize: 'contain',
                    backgroundRepeat: 'no-repeat',
                    backgroundPosition: 'center',
                    verticalAlign: 'middle',
                    marginRight: '3px'
                  }}
                /> 
                Convenciones
              </h3>
              <div className="convenciones-grid">
                {totalesPorTipo.map((item, idx) => (
                  <div key={idx} className="convencion-item">
                    <span className="convencion-color" style={{ backgroundColor: item.color }}></span>
                    <img 
                      src={item.icono} 
                      alt={item.tipo} 
                      className="convencion-icono-img"
                    />
                    <span className="convencion-nombre">{item.tipo}</span>
                    <span className="convencion-valor">{formatNumber(item.total)}</span>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}

        {/* Modo Resultados */}
        {!loading && modoActual === 'resultados' && resultadosConsulta.length > 0 && (
          <div className="resultados-layout">
            {/* 1. Resumen de filtros - ancho completo arriba */}
            <ResumenFiltros filtros={filtrosAplicados} totalResultados={totalResultados} />
            
            {/* 2. Estadísticas de productos - tarjetas en una sola línea */}
            <EstadisticasProductos 
              resultados={resultadosConsulta} 
              filtros={{
                tipo_producto: filtrosAplicados.tipo_producto,
                nombre_grupo: filtrosAplicados.nombre_grupo,
                proyecto: filtrosAplicados.proyecto
              }}
              estadisticasPorTipo={resultadosEstadisticas}
              totalGrupos={totalGrupos}
            />
            
            {/* 3. Tabla de resultados - abajo */}
            <BotonExportar filtros={filtrosAplicados} onExport={handleExportar} />
            <TablaResultados resultados={resultadosConsulta} />
          </div>
        )}

        {/* Mensaje sin datos */}
        {!loading && modoActual === 'resultados' && resultadosConsulta.length === 0 && (
          <div className="empty-card">
            <p>No se encontraron datos para los filtros seleccionados</p>
            <button onClick={handleVolverAGraficos} className="btn-volver-graficos">
              Volver a gráficos
            </button>
          </div>
        )}
        
        {!loading && modoActual === 'graficos' && datosPastel.length === 0 && !datosBarras && (
          <div className="empty-card">
            <p>No se encontraron datos para los filtros seleccionados</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Productividad;