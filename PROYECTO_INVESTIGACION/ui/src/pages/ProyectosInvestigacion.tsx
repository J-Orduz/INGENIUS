import React, { useState, useEffect } from 'react';
import { obtenerProyectosInvestigacion } from '../services/api';
import type { ProyectoInvestigacion } from '../services/api';
import { formatearMoneda } from '../utils/formatoInv';
import '../styles/ProyectosInvestigacion.css';

interface ProyectosInvestigacionProps {
  onNavigate: (page: string, id?: string) => void;
}

const ProyectosInvestigacion: React.FC<ProyectosInvestigacionProps> = ({ onNavigate }) => {
  const [proyectos, setProyectos] = useState<ProyectoInvestigacion[]>([]);
  const [filteredProyectos, setFilteredProyectos] = useState<ProyectoInvestigacion[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    cargarProyectos();
  }, []);

  useEffect(() => {
    if (searchTerm.trim() === '') {
      setFilteredProyectos(proyectos);
    } else {
      const searchLower = searchTerm.toLowerCase();
      const filtered = proyectos.filter(proyecto =>
        proyecto.nombre_proyecto.toLowerCase().includes(searchLower) ||
        proyecto.estado.toLowerCase().includes(searchLower) ||
        proyecto.codigo.toLowerCase().includes(searchLower) ||
        (proyecto.convocatoria && proyecto.convocatoria.toLowerCase().includes(searchLower)) ||
        (proyecto.nombre_investigador && proyecto.nombre_investigador.toLowerCase().includes(searchLower))
      );
      setFilteredProyectos(filtered);
    }
  }, [searchTerm, proyectos]);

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
            <p>Cargando proyectos de investigación...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="proyectos-investigacion-container">
        <div className="container">
          <div className="error-container">
            <h2>Error</h2>
            <p>{error}</p>
            <button onClick={cargarProyectos} className="btn-retry">Reintentar</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="proyectos-investigacion-container">
      <div className="container">
        <div className="page-header">
          <h1>Proyectos de Investigación</h1>
          <div className="stats-badge">{filteredProyectos.length} proyecto{filteredProyectos.length !== 1 ? 's' : ''}</div>
        </div>

        <div className="descripcion-card">
          <p>
            Consulte los proyectos de investigación registrados. Utilice la barra de búsqueda
            para filtrar por nombre, estado, código, convocatoria o nombre del investigador principal.
          </p>
        </div>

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
        </div>

        {filteredProyectos.length === 0 ? (
          <div className="no-results">
            <p>No se encontraron proyectos que coincidan con "<strong>{searchTerm}</strong>"</p>
            <button onClick={() => setSearchTerm('')} className="btn-clear-search">Limpiar búsqueda</button>
          </div>
        ) : (
          <div className="proyectos-grid">
            {filteredProyectos.map((proyecto) => (
              <div key={proyecto.id_proyecto_investigacion} className="proyecto-card">
                <div className="card-header-simple">
                  <h3>{proyecto.nombre_proyecto}</h3>
                  <span className={`estado-badge ${getEstadoClass(proyecto.estado)}`}>
                    {proyecto.estado}
                  </span>
                </div>
                <div className="card-content-simple">
                  <p><strong>Código:</strong> {proyecto.codigo}</p>
                  <p><strong>Estado:</strong> {proyecto.estado}</p>
                  {proyecto.valor_total !== null && proyecto.valor_total !== undefined && proyecto.valor_total !== '' && (
                    <p><strong>Valor total:</strong> {formatearMoneda(proyecto.valor_total)}</p>
                  )}
                  {proyecto.nombre_tipo_proyecto && (
                    <p><strong>Tipo de proyecto:</strong> {proyecto.nombre_tipo_proyecto}</p>
                  )}
                  {proyecto.convocatoria && (
                    <p><strong>Convocatoria:</strong> {proyecto.convocatoria}</p>
                  )}
                  {proyecto.nombre_investigador ? (
                    <p><strong>Investigador Principal:</strong> {proyecto.nombre_investigador}</p>
                  ) : (
                    <p className="sin-investigador"><strong>Investigador Principal:</strong> Sin asignar</p>
                  )}
                </div>
                <div className="card-footer-simple">
                  <button
                    className="btn-ver-detalles"
                    data-tour="ver-detalles-btn"
                    onClick={() => onNavigate('proyecto-investigacion-detalle', proyecto.id_proyecto_investigacion)}
                  >
                    Ver Detalles →
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ProyectosInvestigacion;
