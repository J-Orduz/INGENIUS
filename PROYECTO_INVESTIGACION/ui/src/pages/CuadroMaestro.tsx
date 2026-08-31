import React, { useState, useEffect } from 'react';
import { obtenerProyectosConGrupos, type ProyectoConGruposCount } from '../services/api';
import ProjectCard from '../components/ProjectCard';
import '../styles/CuadroMaestroPrincipal.css';

interface CuadroMaestroPrincipalProps {
  onNavigate: (page: string, idProyecto?: number) => void;
}

const CuadroMaestroPrincipal: React.FC<CuadroMaestroPrincipalProps> = ({ onNavigate }) => {
  const [proyectos, setProyectos] = useState<ProyectoConGruposCount[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    cargarProyectos();
  }, []);

  const cargarProyectos = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await obtenerProyectosConGrupos();
      
      if (response.status === 'success' && response.data) {
        setProyectos(response.data);
      } else {
        setError('No se encontraron proyectos');
      }
    } catch (err) {
      setError('Error al cargar los proyectos. ¿El servidor FastAPI está corriendo?');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Filtrar proyectos por término de búsqueda
  const filteredProyectos = proyectos.filter(proyecto =>
    proyecto.nombre_proyecto.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleProjectClick = (id_proyecto: number) => {
    onNavigate('cuadro-maestro-proyecto', id_proyecto);
  };

  if (loading) {
    return (
      <div className="cuadro-principal-container">
        <div className="container">
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando proyectos curriculares...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="cuadro-principal-container">
        <div className="container">
          <div className="error-container">
            <h2>Error</h2>
            <p>{error}</p>
            <button onClick={cargarProyectos} className="btn-retry">
              Reintentar
            </button>
            <button onClick={() => onNavigate('home')} className="btn-home">
              Volver al Inicio
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="cuadro-principal-container">
      <div className="container">
        {/* Encabezado */}
        <div className="page-header">
          <button onClick={() => onNavigate('home')} className="btn-back">
            ← Volver al Inicio
          </button>
          <h1>Cuadro Maestro por Proyecto Curricular</h1>
          <div className="stats-badge">
            {filteredProyectos.length} proyecto{filteredProyectos.length !== 1 ? 's' : ''}
          </div>
        </div>

        {/* Barra de búsqueda */}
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
              placeholder="Buscar por nombre del proyecto..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            {searchTerm && (
              <button 
                className="search-clear"
                onClick={() => setSearchTerm('')}
              >
                ✕
              </button>
            )}
          </div>
        </div>

        {/* Grid de proyectos */}
        {filteredProyectos.length === 0 ? (
          <div className="no-results">
            <p>No se encontraron proyectos que coincidan con "<strong>{searchTerm}</strong>"</p>
            <button onClick={() => setSearchTerm('')} className="btn-clear-search">
              Limpiar búsqueda
            </button>
          </div>
        ) : (
          <div className="proyectos-grid">
            {filteredProyectos.map((proyecto) => (
              <div 
                key={proyecto.id_proyecto}
                data-tour="project-card"
              >
                <ProjectCard
                  id_proyecto={proyecto.id_proyecto}
                  nombre_proyecto={proyecto.nombre_proyecto}
                  total_grupos={proyecto.total_grupos}
                  onClick={handleProjectClick}
                  imagen={proyecto.imagen}
                />
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default CuadroMaestroPrincipal;