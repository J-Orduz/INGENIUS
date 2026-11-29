import React, { useState, useEffect, useMemo } from 'react';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';
import {
  consultarEstadisticasProyecto,
  exportarEstadisticasProyecto,
  obtenerGruposFiltro,
  obtenerGruposPorProyecto,
  obtenerProyectosFiltro,
} from '../services/api';
import type {
  DatosEstadisticasProyecto,
  FiltrosEstadisticasProyecto,
  GrupoSimple,
  ProyectoSimple,
} from '../services/api';
import DatalistInput from '../components/DatalistInput';
import BotonExportar from '../components/BotonExportar';
import { formatearMiles } from '../utils/formatoInv';
import '../styles/Productividad.css';
import '../styles/EstadisticasProyectos.css';

interface EstadisticasProyectosProps {
  onNavigate: (page: string) => void;
}

const LIMITE_ANIO = 1980;

// Colores de las secciones del anillo de subtipos
const COLORES_SUBTIPO: { [key: string]: string } = {
  'Recursos en Especie': '#0069d2',
  'Recursos en Dinero': '#ff5100',
  '(Sin subtipo)': '#9e9e9e',
};

// Colores de las secciones del anillo de estados
const COLORES_ESTADO: { [key: string]: string } = {
  VIGENTE: '#2e7d32',
  CANCELADO: '#f44336',
  FINALIZADO: '#1565c0',
  SUSPENDIDO: '#ff9800',
  CRITICO: '#b71c1c',
  'PROCESO DE FINALIZACION': '#9c27b0',
  'SIN ESTADO': '#9e9e9e',
};

const colorSubtipo = (nombre: string) => COLORES_SUBTIPO[nombre] || '#8884d8';
const colorEstado = (codigo: string) => COLORES_ESTADO[codigo] || '#8884d8';

const formatNumber = (num: number): string => num.toLocaleString('es-CO');

// Recuadro al colocar el cursor sobre una sección: nombre, porcentaje y cantidad
const TooltipAnillo: React.FC<{ active?: boolean; payload?: any[] }> = ({ active, payload }) => {
  if (active && payload && payload.length) {
    const d = payload[0].payload;
    return (
      <div className="custom-tooltip">
        <div className="tooltip-title">{d.nombre}</div>
        <p className="tooltip-value">Cantidad: {formatNumber(d.cantidad)} proyecto{d.cantidad !== 1 ? 's' : ''}</p>
        <p className="tooltip-percent">Porcentaje: {d.porcentaje}%</p>
      </div>
    );
  }
  return null;
};

const EstadisticasProyectos: React.FC<EstadisticasProyectosProps> = ({ onNavigate }) => {
  // Panel de filtros (recogido por defecto)
  const [filtrosAbiertos, setFiltrosAbiertos] = useState(false);

  // Filtros
  const [anioEspecifico, setAnioEspecifico] = useState('');
  const [anioInicio, setAnioInicio] = useState('');
  const [anioFin, setAnioFin] = useState('');
  const [proyectoNombre, setProyectoNombre] = useState('');
  const [grupoNombre, setGrupoNombre] = useState('');

  // Catálogos de los desplegables
  const [proyectos, setProyectos] = useState<ProyectoSimple[]>([]);
  const [gruposTodos, setGruposTodos] = useState<GrupoSimple[]>([]);
  const [gruposOptions, setGruposOptions] = useState<GrupoSimple[]>([]);

  // Resultados
  const [datos, setDatos] = useState<DatosEstadisticasProyecto | null>(null);
  const [filtrosAplicados, setFiltrosAplicados] = useState<FiltrosEstadisticasProyecto>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Paginación de la lista de proyectos (tamaños pertinentes: 10 / 20 / 50)
  const [paginaProyectos, setPaginaProyectos] = useState(1);
  const [elementosPorPagina, setElementosPorPagina] = useState(10);

  // Paginación de la tabla de financiadores (mismos tamaños pertinentes)
  const [paginaFinanciadores, setPaginaFinanciadores] = useState(1);
  const [elementosFinanciadores, setElementosFinanciadores] = useState(10);

  // Opciones pertinentes del selector "Mostrar": 10 siempre; 20 solo si hay
  // más de 20 elementos y 50 solo si hay más de 50
  const opcionesPaginacion = (total: number): number[] => {
    const opciones = [10];
    if (total > 20) opciones.push(20);
    if (total > 50) opciones.push(50);
    return opciones;
  };

  const proyectosOptions = useMemo(
    () => proyectos.map(p => ({ value: p.nombre_proyecto, label: p.nombre_proyecto })),
    [proyectos]
  );

  const gruposOptionsDatalist = useMemo(
    () => gruposOptions.map(g => ({ value: g.nombre_grupo, label: g.nombre_grupo })),
    [gruposOptions]
  );

  // Consultas
  const consultarCon = async (filtros: FiltrosEstadisticasProyecto) => {
    setLoading(true);
    setError(null);
    try {
      const res = await consultarEstadisticasProyecto(filtros);
      if (res.status === 'success' && res.data) {
        setDatos(res.data);
        setFiltrosAplicados(filtros);
        setPaginaProyectos(1);
        setPaginaFinanciadores(1);
        // Si el total nuevo ya no admite el tamaño de página elegido, vuelve a 10
        if (!opcionesPaginacion(res.data.proyectos.length).includes(elementosPorPagina)) {
          setElementosPorPagina(10);
        }
        if (!opcionesPaginacion(res.data.financiadores.length).includes(elementosFinanciadores)) {
          setElementosFinanciadores(10);
        }
      } else {
        setError('No se pudieron cargar las estadísticas de los proyectos');
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Error al consultar las estadísticas');
    } finally {
      setLoading(false);
    }
  };

  // Cargar catálogos y mostrar todos los PI al abrir la página
  useEffect(() => {
    const cargarCatalogos = async () => {
      try {
        const [proyectosRes, gruposRes] = await Promise.all([
          obtenerProyectosFiltro(),
          obtenerGruposFiltro(),
        ]);
        if (proyectosRes.status === 'success' && proyectosRes.data) {
          setProyectos(proyectosRes.data);
        }
        if (gruposRes.status === 'success' && gruposRes.data) {
          setGruposTodos(gruposRes.data);
          setGruposOptions(gruposRes.data);
        }
      } catch (e) {
        console.error('Error cargando catálogos de filtros:', e);
      }
    };

    cargarCatalogos();
    consultarCon({});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Al elegir un proyecto curricular: limpiar el grupo y mostrar solo sus grupos
  useEffect(() => {
    setGrupoNombre('');
    const cargarGrupos = async () => {
      if (!proyectoNombre.trim()) {
        setGruposOptions(gruposTodos);
        return;
      }
      try {
        const res = await obtenerGruposPorProyecto(proyectoNombre);
        if (res.status === 'success' && res.data) {
          setGruposOptions(res.data);
        } else {
          setGruposOptions([]);
        }
      } catch (e) {
        console.error('Error cargando grupos del proyecto curricular:', e);
        setGruposOptions(gruposTodos);
      }
    };

    cargarGrupos();
  }, [proyectoNombre, gruposTodos]);

  // Validación
  const validarFiltros = (): boolean => {
    const anioMax = new Date().getFullYear() + 10;

    if (anioEspecifico && anioEspecifico.trim() !== '') {
      const n = parseInt(anioEspecifico);
      if (isNaN(n) || n < LIMITE_ANIO || n > anioMax) {
        alert(`Por favor ingrese un año válido (entre ${LIMITE_ANIO} y ${anioMax})`);
        return false;
      }
    }

    if (anioInicio && anioInicio.trim() !== '') {
      const n = parseInt(anioInicio);
      if (isNaN(n) || n < LIMITE_ANIO || n > anioMax) {
        alert(`Por favor ingrese un año de inicio válido (entre ${LIMITE_ANIO} y ${anioMax})`);
        return false;
      }
    }

    if (anioFin && anioFin.trim() !== '') {
      const n = parseInt(anioFin);
      if (isNaN(n) || n < LIMITE_ANIO || n > anioMax) {
        alert(`Por favor ingrese un año de fin válido (entre ${LIMITE_ANIO} y ${anioMax})`);
        return false;
      }
    }

    if (anioInicio && anioFin && anioInicio.trim() !== '' && anioFin.trim() !== '') {
      if (parseInt(anioFin) <= parseInt(anioInicio)) {
        alert('El año de fin debe ser mayor que el año de inicio');
        return false;
      }
    }

    return true;
  };

  const construirFiltros = (): FiltrosEstadisticasProyecto => {
    const filtros: FiltrosEstadisticasProyecto = {};

    if (anioEspecifico && anioEspecifico.trim() !== '') {
      filtros.anio_especifico = parseInt(anioEspecifico);
    } else {
      if (anioInicio && anioInicio.trim() !== '') {
        filtros.anio_inicio = parseInt(anioInicio);
      }
      if (anioFin && anioFin.trim() !== '') {
        filtros.anio_fin = parseInt(anioFin);
      }
    }

    const proyectoSel = proyectos.find(p => p.nombre_proyecto === proyectoNombre.trim());
    if (proyectoSel) {
      filtros.proyecto_curricular_id = proyectoSel.id_proyecto;
    }

    const grupoSel = gruposOptions.find(g => g.nombre_grupo === grupoNombre.trim());
    if (grupoSel) {
      filtros.grupo_id = grupoSel.id_grupo;
    }

    return filtros;
  };

  const handleConsultar = () => {
    if (!validarFiltros()) return;
    setFiltrosAbiertos(false);
    consultarCon(construirFiltros());
  };

  const handleLimpiarFiltros = () => {
    setAnioEspecifico('');
    setAnioInicio('');
    setAnioFin('');
    setProyectoNombre('');
    setGrupoNombre('');
    setFiltrosAbiertos(false);
    consultarCon({});
  };

  const handleExportar = async (ruta: string, nombre: string) => {
    try {
      const response = await exportarEstadisticasProyecto(filtrosAplicados, ruta, nombre);
      if (response && (response.status === 'success' || response.ruta_archivo)) {
        return;
      }
      throw new Error(response?.detail || response?.message || 'Error desconocido');
    } catch (e) {
      console.error('Error exportando estadísticas:', e);
      throw e;
    }
  };

  // Paginación de proyectos
  const totalPaginas = Math.max(
    1,
    Math.ceil((datos?.proyectos.length || 0) / elementosPorPagina)
  );

  const indiceInicio = (paginaProyectos - 1) * elementosPorPagina;
  const proyectosPaginados = (datos?.proyectos || []).slice(
    indiceInicio,
    indiceInicio + elementosPorPagina
  );

  const irPagina = (pagina: number) => {
    setPaginaProyectos(Math.max(1, Math.min(pagina, totalPaginas)));
  };

  const cambiarElementosPorPagina = (n: number) => {
    setElementosPorPagina(n);
    setPaginaProyectos(1);
  };

  // Paginación de financiadores
  const totalPaginasFinanciadores = Math.max(
    1,
    Math.ceil((datos?.financiadores.length || 0) / elementosFinanciadores)
  );

  const indiceInicioFinanciadores =
    (paginaFinanciadores - 1) * elementosFinanciadores;
  const financiadoresPaginados = (datos?.financiadores || []).slice(
    indiceInicioFinanciadores,
    indiceInicioFinanciadores + elementosFinanciadores
  );

  const irPaginaFinanciadores = (pagina: number) => {
    setPaginaFinanciadores(
      Math.max(1, Math.min(pagina, totalPaginasFinanciadores))
    );
  };

  const cambiarElementosFinanciadores = (n: number) => {
    setElementosFinanciadores(n);
    setPaginaFinanciadores(1);
  };

  // Números de página visibles (1 ... 4 5 6 ... N) reutilizado por ambas tablas
  const numerosDePaginas = (
    pagina: number,
    totalPaginasCalculadas: number
  ): (number | string)[] => {
    const paginas: (number | string)[] = [];
    const max = 5;
    if (totalPaginasCalculadas <= max) {
      for (let i = 1; i <= totalPaginasCalculadas; i++) paginas.push(i);
    } else if (pagina <= 3) {
      for (let i = 1; i <= 5; i++) paginas.push(i);
      paginas.push('...');
      paginas.push(totalPaginasCalculadas);
    } else if (pagina >= totalPaginasCalculadas - 2) {
      paginas.push(1);
      paginas.push('...');
      for (let i = totalPaginasCalculadas - 4; i <= totalPaginasCalculadas; i++) paginas.push(i);
    } else {
      paginas.push(1);
      paginas.push('...');
      for (let i = pagina - 1; i <= pagina + 1; i++) paginas.push(i);
      paginas.push('...');
      paginas.push(totalPaginasCalculadas);
    }
    return paginas;
  };

  const resumen = datos?.subtipos.resumen;

  return (
    <div className="estadisticas-container">
      <div className="container">
        {/* Encabezado */}
        <div className="page-header">
          <button onClick={() => onNavigate('proyectos-investigacion')} className="btn-back">
            ← Volver a Proyectos
          </button>
          <h1>Estadísticas de Proyectos de Investigación</h1>
          <BotonExportar filtros={filtrosAplicados} onExport={handleExportar} />
        </div>

        {/* Panel de filtros desplegable */}
        <div className="filtros-card" data-tour="filtros-header">
          <div className="filtros-header" onClick={() => setFiltrosAbiertos(!filtrosAbiertos)}>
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
                  marginRight: '3px',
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
                    value={anioEspecifico}
                    onChange={(e) => {
                      setAnioEspecifico(e.target.value);
                      // Escribir el año específico limpia el rango
                      if (e.target.value) {
                        setAnioInicio('');
                        setAnioFin('');
                      }
                    }}
                    min={LIMITE_ANIO}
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
                      // Escribir en el rango limpia el año específico
                      if (e.target.value) setAnioEspecifico('');
                    }}
                    min={LIMITE_ANIO}
                    max={new Date().getFullYear() + 10}
                  />
                </div>

                <div className="filtro-grupo">
                  <label>Año de fin</label>
                  <input
                    type="number"
                    className="filtro-input"
                    placeholder="Ej: 2025"
                    value={anioFin}
                    onChange={(e) => {
                      setAnioFin(e.target.value);
                      if (e.target.value) setAnioEspecifico('');
                    }}
                    min={LIMITE_ANIO}
                    max={new Date().getFullYear() + 10}
                  />
                </div>

                <div className="filtro-grupo">
                  <DatalistInput
                    label="Proyecto curricular"
                    value={proyectoNombre}
                    onChange={setProyectoNombre}
                    options={proyectosOptions}
                    placeholder="Escriba para buscar un proyecto..."
                  />
                </div>

                <div className="filtro-grupo">
                  <DatalistInput
                    label="Grupo de investigación"
                    value={grupoNombre}
                    onChange={setGrupoNombre}
                    options={gruposOptionsDatalist}
                    placeholder={
                      proyectoNombre
                        ? 'Grupos del proyecto seleccionado...'
                        : 'Escriba para buscar un grupo...'
                    }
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
                * El año específico no se puede combinar con el rango de años (año de inicio / año de fin).
                Si no selecciona ningún filtro, se muestran todos los proyectos de investigación.
              </small>
            </div>
          )}
        </div>

        {/* Estado de carga */}
        {loading && (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando estadísticas...</p>
          </div>
        )}

        {/* Error */}
        {!loading && error && (
          <div className="empty-card">
            <p>{error}</p>
            <button onClick={() => consultarCon(filtrosAplicados)} className="btn-volver-graficos">
              Reintentar
            </button>
          </div>
        )}

        {/* Resultados */}
        {!loading && !error && datos && (
          <div className="estadisticas-resultados" data-tour="resultados-estadisticas">
            {/* 1 y 2. Anillos de subtipos (izquierda) y estados (derecha) */}
            <div className="graficos-layout">
              <div className="grafico-col grafico-anillo-col">
                <div className="grafico-card">
                  <h2>Distribución por Subtipo de Proyecto</h2>
                  <p className="grafico-subtitulo">
                    Total de proyectos de investigación: <strong>{formatNumber(datos.total_proyectos)}</strong>
                  </p>

                  {datos.total_proyectos > 0 ? (
                    <ResponsiveContainer width="100%" height={280}>
                      <PieChart>
                        <Pie
                          data={datos.subtipos.donut}
                          cx="50%"
                          cy="50%"
                          innerRadius={70}
                          outerRadius={110}
                          paddingAngle={2}
                          dataKey="cantidad"
                          nameKey="nombre"
                        >
                          {datos.subtipos.donut.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={colorSubtipo(entry.nombre)} />
                          ))}
                        </Pie>
                        <Tooltip content={<TooltipAnillo />} />
                      </PieChart>
                    </ResponsiveContainer>
                  ) : (
                    <p className="no-data">No hay proyectos que mostrar</p>
                  )}

                  {/* Viñetas con porcentaje */}
                  <div className="leyenda-pastel">
                    {datos.subtipos.donut.map((item, idx) => (
                      <div className="leyenda-item" key={idx}>
                        <span className="leyenda-color" style={{ backgroundColor: colorSubtipo(item.nombre) }}></span>
                        <span className="leyenda-texto">{item.nombre}</span>
                        <span className="leyenda-valor">({item.porcentaje}%)</span>
                      </div>
                    ))}
                  </div>

                  {/* Resumen de totales debajo del anillo */}
                  {resumen && (
                    <div className="resumen-subtipos">
                      <div className="resumen-linea principal">
                        Total PI: <strong>{formatNumber(resumen.total_pi)}</strong>
                      </div>
                      <div className="resumen-linea">
                        Proyectos Internos: <strong>{formatNumber(resumen.proyectos_internos)}</strong>
                      </div>
                      <div className="resumen-linea detalle">
                        - Recursos en Especie: <strong>{formatNumber(resumen.interno_especie)}</strong>
                      </div>
                      <div className="resumen-linea detalle">
                        - Recursos en Dinero: <strong>{formatNumber(resumen.interno_dinero)}</strong>
                      </div>
                      <div className="resumen-linea">
                        Proyectos Externos: <strong>{formatNumber(resumen.proyectos_externos)}</strong>
                      </div>
                      <div className="resumen-linea detalle">
                        - Recursos en Especie: <strong>{formatNumber(resumen.externo_especie)}</strong>
                      </div>
                      <div className="resumen-linea detalle">
                        - Recursos en Dinero: <strong>{formatNumber(resumen.externo_dinero)}</strong>
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* Anillo de estados (derecha) */}
              <div className="grafico-col grafico-anillo-col">
                <div className="grafico-card">
                  <h2>Distribución por Estado de los PI</h2>
                  <p className="grafico-subtitulo">
                    Total de proyectos de investigación: <strong>{formatNumber(datos.total_proyectos)}</strong>
                  </p>

                  {datos.total_proyectos > 0 ? (
                    <ResponsiveContainer width="100%" height={280}>
                      <PieChart>
                        <Pie
                          data={datos.estados}
                          cx="50%"
                          cy="50%"
                          innerRadius={70}
                          outerRadius={110}
                          paddingAngle={2}
                          dataKey="cantidad"
                          nameKey="nombre"
                        >
                          {datos.estados.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={colorEstado(entry.estado)} />
                          ))}
                        </Pie>
                        <Tooltip content={<TooltipAnillo />} />
                      </PieChart>
                    </ResponsiveContainer>
                  ) : (
                    <p className="no-data">No hay proyectos que mostrar</p>
                  )}

                  {/* Viñetas con porcentaje */}
                  <div className="leyenda-pastel">
                    {datos.estados.map((item, idx) => (
                      <div className="leyenda-item" key={idx}>
                        <span className="leyenda-color" style={{ backgroundColor: colorEstado(item.estado) }}></span>
                        <span className="leyenda-texto">{item.nombre}</span>
                        <span className="leyenda-valor">({item.porcentaje}%)</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {/* 3. Tabla de financiadores */}
            <div className="tabla-resultados-container">
              <h3 className="estadisticas-titulo-seccion">Financiadores</h3>
              {datos.financiadores.length > 0 ? (
                <>
                  <div className="tabla-scroll-container">
                    <table className="tabla-resultados tabla-estadisticas">
                      <thead>
                        <tr>
                          <th>Financiador</th>
                          <th>Cantidad Proyectos</th>
                          <th>Monto Especie</th>
                          <th>Monto Dinero</th>
                        </tr>
                      </thead>
                      <tbody>
                        {financiadoresPaginados.map((f, idx) => (
                          <tr key={idx}>
                            <td className="group-cell">{f.nombre_financiador}</td>
                            <td className="year-cell">{formatNumber(f.cantidad_proyectos)}</td>
                            <td className="monto-cell">{formatearMiles(f.monto_especie)}</td>
                            <td className="monto-cell">{formatearMiles(f.monto_dinero)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  {/* Mensaje y controles debajo de la tabla */}
                  <div className="tabla-header-controls estadisticas-controles-inferiores">
                    <div className="tabla-info">
                      Mostrando <strong>{formatNumber(indiceInicioFinanciadores + 1)}</strong> a{' '}
                      <strong>{formatNumber(Math.min(indiceInicioFinanciadores + elementosFinanciadores, datos.financiadores.length))}</strong>{' '}
                      de <strong>{formatNumber(datos.financiadores.length)}</strong> financiadores
                    </div>
                    <div className="tabla-paginacion-controls">
                      <label>
                        Mostrar:
                        <select
                          value={elementosFinanciadores}
                          onChange={(e) => cambiarElementosFinanciadores(Number(e.target.value))}
                          className="paginacion-select"
                        >
                          {opcionesPaginacion(datos.financiadores.length).map(op => (
                            <option key={op} value={op}>{op}</option>
                          ))}
                        </select>
                      </label>
                    </div>
                  </div>

                  {totalPaginasFinanciadores > 1 && (
                    <div className="tabla-footer">
                      <button
                        onClick={() => irPaginaFinanciadores(paginaFinanciadores - 1)}
                        disabled={paginaFinanciadores === 1}
                        className="paginacion-btn"
                      >
                        ← Anterior
                      </button>
                      <div className="paginacion-numeros">
                        {numerosDePaginas(paginaFinanciadores, totalPaginasFinanciadores).map((pagina, index) => (
                          <button
                            key={index}
                            onClick={() => typeof pagina === 'number' && irPaginaFinanciadores(pagina)}
                            className={`paginacion-numero ${paginaFinanciadores === pagina ? 'active' : ''} ${typeof pagina !== 'number' ? 'disabled' : ''}`}
                            disabled={typeof pagina !== 'number'}
                          >
                            {pagina}
                          </button>
                        ))}
                      </div>
                      <button
                        onClick={() => irPaginaFinanciadores(paginaFinanciadores + 1)}
                        disabled={paginaFinanciadores === totalPaginasFinanciadores}
                        className="paginacion-btn"
                      >
                        Siguiente →
                      </button>
                    </div>
                  )}
                </>
              ) : (
                <div className="tabla-vacia">
                  No hay financiadores registrados para los proyectos consultados
                </div>
              )}
            </div>

            {/* 4. Lista de proyectos de investigación (paginada) */}
            <div className="tabla-resultados-container">
              <h3 className="estadisticas-titulo-seccion">Proyectos de Investigación</h3>

              {datos.proyectos.length > 0 ? (
                <>
                  <div className="tabla-header-controls">
                    <div className="tabla-info">
                      Mostrando <strong>{formatNumber(indiceInicio + 1)}</strong> a{' '}
                      <strong>{formatNumber(Math.min(indiceInicio + elementosPorPagina, datos.proyectos.length))}</strong>{' '}
                      de <strong>{formatNumber(datos.proyectos.length)}</strong> proyectos
                    </div>
                    <div className="tabla-paginacion-controls">
                      <label>
                        Mostrar:
                        <select
                          value={elementosPorPagina}
                          onChange={(e) => cambiarElementosPorPagina(Number(e.target.value))}
                          className="paginacion-select"
                        >
                          {opcionesPaginacion(datos.proyectos.length).map(op => (
                            <option key={op} value={op}>{op}</option>
                          ))}
                        </select>
                      </label>
                    </div>
                  </div>

                  <div className="tabla-scroll-container">
                    <table className="tabla-resultados tabla-estadisticas">
                      <thead>
                        <tr>
                          <th>Proyecto de Investigación</th>
                        </tr>
                      </thead>
                      <tbody>
                        {proyectosPaginados.map((p, idx) => (
                          <tr key={p.id_proyecto_investigacion || idx}>
                            <td className="nombre-producto">{p.nombre_proyecto}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  {totalPaginas > 1 && (
                    <div className="tabla-footer">
                      <button
                        onClick={() => irPagina(paginaProyectos - 1)}
                        disabled={paginaProyectos === 1}
                        className="paginacion-btn"
                      >
                        ← Anterior
                      </button>
                      <div className="paginacion-numeros">
                        {numerosDePaginas(paginaProyectos, totalPaginas).map((pagina, index) => (
                          <button
                            key={index}
                            onClick={() => typeof pagina === 'number' && irPagina(pagina)}
                            className={`paginacion-numero ${paginaProyectos === pagina ? 'active' : ''} ${typeof pagina !== 'number' ? 'disabled' : ''}`}
                            disabled={typeof pagina !== 'number'}
                          >
                            {pagina}
                          </button>
                        ))}
                      </div>
                      <button
                        onClick={() => irPagina(paginaProyectos + 1)}
                        disabled={paginaProyectos === totalPaginas}
                        className="paginacion-btn"
                      >
                        Siguiente →
                      </button>
                    </div>
                  )}
                </>
              ) : (
                <div className="tabla-vacia">No se encontraron proyectos con los filtros seleccionados</div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default EstadisticasProyectos;
