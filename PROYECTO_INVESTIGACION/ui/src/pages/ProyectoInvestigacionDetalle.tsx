import React, { useState, useEffect } from 'react';
import { obtenerProyectoInvestigacionPorId } from '../services/api';
import type { ProyectoInvestigacion } from '../services/api';
import '../styles/ProyectosInvestigacion.css';

interface ProyectoInvestigacionDetalleProps {
  onNavigate: (page: string) => void;
  idProyecto: string;
}

const formatearFecha = (fecha: string | null | undefined): string => {
  if (!fecha) return '';
  try {
    const parteFecha = fecha.split(' ')[0];
    const partes = parteFecha.split('-');
    if (partes.length === 3) {
      return `${partes[2]}/${partes[1]}/${partes[0]}`;
    }
    return fecha;
  } catch {
    return fecha;
  }
};

const formatearFechaHora = (fecha: string | null | undefined): string => {
  if (!fecha) return '';
  try {
    const partes = fecha.split(' ');
    if (partes.length === 2) {
      const fechaPartes = partes[0].split('-');
      const hora = partes[1];
      if (fechaPartes.length === 3) {
        return `${fechaPartes[2]}/${fechaPartes[1]}/${fechaPartes[0]} ${hora}`;
      }
    }
    return fecha;
  } catch {
    return fecha;
  }
};

const ProyectoInvestigacionDetalle: React.FC<ProyectoInvestigacionDetalleProps> = ({ onNavigate, idProyecto }) => {
  const [proyecto, setProyecto] = useState<ProyectoInvestigacion | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filtroTipoNovedad, setFiltroTipoNovedad] = useState('');
  const [filtroFechaDesde, setFiltroFechaDesde] = useState('');
  const [filtroFechaHasta, setFiltroFechaHasta] = useState('');

  useEffect(() => {
    cargarProyecto();
  }, [idProyecto]);

  const cargarProyecto = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await obtenerProyectoInvestigacionPorId(idProyecto);
      if (res.status === 'success' && res.data) {
        setProyecto(res.data);
      }
    } catch (err) {
      setError('Error al cargar el proyecto de investigación');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const getEstadoClass = (estado: string) => {
    switch (estado) {
      case 'VIGENTE': return 'estado-vigente';
      case 'CANCELADO': return 'estado-cancelado';
      case 'FINALIZADO': return 'estado-finalizado';
      case 'SUSPENDIDO': return 'estado-suspendido';
      case 'CRITICO': return 'estado-critico';
      case 'PROCESO DE FINALIZACION': return 'estado-proceso';
      default: return '';
    }
  };

  if (loading) {
    return (
      <div className="proyectos-investigacion-container">
        <div className="container">
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando proyecto...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error || !proyecto) {
    return (
      <div className="proyectos-investigacion-container">
        <div className="container">
          <div className="error-container">
            <h2>Error</h2>
            <p>{error || 'No se encontró el proyecto'}</p>
            <button onClick={() => onNavigate('proyectos-investigacion')} className="btn-home">Volver a Proyectos</button>
          </div>
        </div>
      </div>
    );
  }

  const esFinalizado = proyecto.estado === 'FINALIZADO';

  const novedadesFiltradas = (proyecto.novedades || []).filter((nov: any) => {
    if (filtroTipoNovedad && nov.nombre_tipo_novedad !== filtroTipoNovedad) return false;
    const fechaNovedad = (nov.fecha_novedad || '').split(' ')[0];
    if (filtroFechaDesde && fechaNovedad < filtroFechaDesde) return false;
    if (filtroFechaHasta && fechaNovedad > filtroFechaHasta) return false;
    return true;
  });

  return (
    <div className="proyectos-investigacion-container">
      <div className="container">
        <div className="page-header-centered">
          <button onClick={() => onNavigate('proyectos-investigacion')} className="btn-back">← Volver a Proyectos</button>
          <h1>Detalle del Proyecto</h1>
        </div>

        <div className="detalle-card">
          <div className="detalle-header">
            <h2 style={{ color: '#ffffff' }}>{proyecto.nombre_proyecto}</h2>
            <span className={`estado-badge ${getEstadoClass(proyecto.estado)}`}>
              {proyecto.estado}
            </span>
          </div>

          {/* 1. Información General */}
          <div className="detalle-seccion">
            <h3>Información General</h3>
            <div className="detalle-grid">
              <div className="detalle-item">
                <label>Código:</label>
                <span>{proyecto.codigo}</span>
              </div>
              <div className="detalle-item">
                <label>Estado:</label>
                <span>{proyecto.estado}</span>
              </div>
              <div className="detalle-item">
                <label>Fecha de Inicio:</label>
                <span>{formatearFecha(proyecto.fecha_inicio)}</span>
              </div>
              <div className="detalle-item">
                <label>Fecha de Finalización:</label>
                <span>{formatearFecha(proyecto.fecha_finalizacion)}</span>
              </div>
              {proyecto.convocatoria && (
                <div className="detalle-item">
                  <label>Convocatoria:</label>
                  <span>{proyecto.convocatoria}</span>
                </div>
              )}
              {proyecto.nombre_investigador && (
                <div className="detalle-item full-width">
                  <label>Investigador Principal:</label>
                  <span>{proyecto.nombre_investigador}</span>
                </div>
              )}
            </div>
          </div>

          {/* 2. Cierre del Comité */}
          <div className="detalle-seccion">
            <h3>Cierre del Comité</h3>
            <div className="detalle-grid">
              <div className="detalle-item">
                <label>Fecha Aprobación Cierre:</label>
                <span>{proyecto.fecha_aprob_cierre_comite ? formatearFecha(proyecto.fecha_aprob_cierre_comite) : 'Pendiente'}</span>
              </div>
              <div className="detalle-item">
                <label>Número Acta Cierre:</label>
                <span>{proyecto.num_acta_cierre || 'Pendiente'}</span>
              </div>
            </div>
          </div>

          {/* 3. Coinvestigadores */}
          <div className="detalle-seccion">
            <h3>Coinvestigadores ({proyecto.coinvestigadores?.length || 0})</h3>
            {proyecto.coinvestigadores && proyecto.coinvestigadores.length > 0 ? (
              <div className="lista-asociados">
                {proyecto.coinvestigadores.map((inv: any) => (
                  <div key={inv.id_investigador} className="asociado-item">
                    <span className="asociado-nombre">{inv.nombre}</span>
                    {inv.link_cvlac && (
                      <a href={inv.link_cvlac} target="_blank" rel="noopener noreferrer" className="asociado-link">
                        CVLAC
                      </a>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p className="sin-datos">No hay coinvestigadores asociados</p>
            )}
          </div>

          {/* 4. Estudiantes */}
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
            ) : (
              <p className="sin-datos">No hay estudiantes asociados</p>
            )}
          </div>

          {/* 5. Grupos de Investigación */}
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
            ) : (
              <p className="sin-datos">No hay grupos asociados</p>
            )}
          </div>

          {/* 6. Semilleros */}
          <div className="detalle-seccion">
            <h3>Semilleros ({proyecto.semilleros?.length || 0})</h3>
            {proyecto.semilleros && proyecto.semilleros.length > 0 ? (
              <div className="lista-asociados">
                {proyecto.semilleros.map((sem: any) => (
                  <div key={sem.id_semillero} className="asociado-item">
                    <span className="asociado-nombre">{sem.nombre_semillero}</span>
                    {sem.nombre_grupo && (
                      <span className="asociado-subinfo">({sem.nombre_grupo})</span>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p className="sin-datos">No hay semilleros asociados</p>
            )}
          </div>

          {/* 7. Productos Esperados */}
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
            ) : (
              <p className="sin-datos">No hay productos esperados registrados</p>
            )}
          </div>

          {/* 8. Productos Entregados (solo si FINALIZADO) */}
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
              ) : (
                <p className="sin-datos">No hay productos entregados registrados</p>
              )}
            </div>
          )}

          {/* 9. Informes Parciales */}
          <div className="detalle-seccion">
            <h3>Informes Parciales ({proyecto.informes_parciales?.length || 0})</h3>
            {proyecto.informes_parciales && proyecto.informes_parciales.length > 0 ? (
              <div className="lista-asociados">
                {proyecto.informes_parciales.map((inf: any) => (
                  <div key={inf.id_informe} className="asociado-item informe-item">
                    <div className="informe-izquierda">
                      <span className="asociado-nombre">{inf.nombre_informe}</span>
                      {inf.fecha_solicitud && (
                        <span className="asociado-subinfo">Solicitado: {formatearFecha(inf.fecha_solicitud)}</span>
                      )}
                    </div>
                    <span className={`informe-estado ${inf.estado === 'PRESENTADO' ? 'estado-presentado' : 'estado-no-presentado'}`}>
                      {inf.estado}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="sin-datos">No hay informes parciales registrados</p>
            )}
          </div>

          {/* 10. Novedades */}
          <div className="detalle-seccion">
            <h3>Novedades ({proyecto.novedades?.length || 0})</h3>
            {proyecto.novedades && proyecto.novedades.length > 0 ? (
              <>
                  <div className="filtros-novedades">
                  <div className="filtro-group">
                    <label>Tipo de Novedad:</label>
                    <select
                      value={filtroTipoNovedad}
                      onChange={(e) => setFiltroTipoNovedad(e.target.value)}
                    >
                      <option value="">Todos</option>
                      {[...new Set(proyecto.novedades.map((n: any) => n.nombre_tipo_novedad))].map((tipo) => (
                        <option key={tipo} value={tipo}>{tipo}</option>
                      ))}
                    </select>
                  </div>
                  <div className="filtro-group">
                    <label>Desde:</label>
                    <input
                      type="date"
                      value={filtroFechaDesde}
                      onChange={(e) => setFiltroFechaDesde(e.target.value)}
                    />
                  </div>
                  <div className="filtro-group">
                    <label>Hasta:</label>
                    <input
                      type="date"
                      value={filtroFechaHasta}
                      onChange={(e) => setFiltroFechaHasta(e.target.value)}
                    />
                  </div>
                  {(filtroTipoNovedad || filtroFechaDesde || filtroFechaHasta) && (
                    <button
                      type="button"
                      className="btn-clear-search"
                      onClick={() => { setFiltroTipoNovedad(''); setFiltroFechaDesde(''); setFiltroFechaHasta(''); }}
                    >
                      Limpiar filtros
                    </button>
                  )}
                </div>
                <div className="novedades-lista">
                  {novedadesFiltradas.length === 0 ? (
                    <p className="sin-datos">No hay novedades que coincidan con el filtro</p>
                  ) : novedadesFiltradas.map((nov: any) => (
                  <div key={nov.id_novedad} className="novedad-item">
                    <div className="novedad-header">
                      <span className="novedad-tipo">{nov.nombre_tipo_novedad}</span>
                      <span className="novedad-fecha">{formatearFechaHora(nov.fecha_novedad)}</span>
                    </div>
                    {nov.motivo && <p className="novedad-motivo"><strong>Motivo:</strong> {nov.motivo}</p>}
                    {nov.descripcion && <p className="novedad-descripcion">{nov.descripcion}</p>}
                    {(nov.fecha_aprob_comite || nov.num_acta_comite || nov.fecha_aprob_consejo || nov.num_acta_consejo) && (
                      <div className="novedad-aprobaciones">
                        {(nov.fecha_aprob_comite || nov.num_acta_comite) && (
                          <span className="novedad-aprobacion"><strong>Comité:</strong> {[formatearFechaHora(nov.fecha_aprob_comite), nov.num_acta_comite].filter(Boolean).join('  ')}</span>
                        )}
                        {(nov.fecha_aprob_consejo || nov.num_acta_consejo) && (
                          <span className="novedad-aprobacion"><strong>Consejo:</strong> {[formatearFechaHora(nov.fecha_aprob_consejo), nov.num_acta_consejo].filter(Boolean).join('  ')}</span>
                        )}
                      </div>
                    )}
                  </div>
                  ))}
                </div>
              </>
            ) : (
              <p className="sin-datos">No hay novedades registradas</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProyectoInvestigacionDetalle;
