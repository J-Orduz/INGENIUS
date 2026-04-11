import React, { useState, useEffect } from 'react';
import { obtenerGrupos, obtenerCuadroMaestroPorGrupo } from '../services/api';
import type { Grupo, GrupoCuadroMaestro } from '../services/api';
import GroupCard from '../components/GroupCard';
import '../styles/CuadroPorGrupo.css';

interface CuadroPorGrupo{
  onNavigate: (page: string, idGrupo?: number) => void;
}

const CuadroPorGrupo: React.FC<CuadroPorGrupo> = ({ onNavigate }) => {
  const [grupos, setGrupos] = useState<Grupo[]>([]);
  const [filteredGrupos, setFilteredGrupos] = useState<Grupo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  
  // Estados para el grupo seleccionado y su cuadro maestro
  const [selectedGroup, setSelectedGroup] = useState<Grupo | null>(null);
  const [cuadroMaestro, setCuadroMaestro] = useState<GrupoCuadroMaestro | null>(null);
  const [loadingCuadro, setLoadingCuadro] = useState(false);

  useEffect(() => {
    cargarGrupos();
  }, []);

  useEffect(() => {
    // Filtrar grupos según el término de búsqueda
    if (searchTerm.trim() === '') {
      setFilteredGrupos(grupos);
    } else {
      const filtered = grupos.filter(grupo =>
        grupo.nombre_grupo.toLowerCase().includes(searchTerm.toLowerCase()) ||
        grupo.director.toLowerCase().includes(searchTerm.toLowerCase()) ||
        (grupo.cod_minciencias && grupo.cod_minciencias.toLowerCase().includes(searchTerm.toLowerCase())) ||
        grupo.proyecto.toLowerCase().includes(searchTerm.toLowerCase())
      );
      setFilteredGrupos(filtered);
    }
  }, [searchTerm, grupos]);

  const cargarGrupos = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await obtenerGrupos();
      
      if (response.status === 'success' && response.data) {
        setGrupos(response.data);
        setFilteredGrupos(response.data);
      } else {
        setError('No se encontraron grupos');
      }
    } catch (err) {
      setError('Error al cargar los grupos. ¿El servidor FastAPI está corriendo?');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCardClick = async (idGrupo: number) => {
    const grupo = grupos.find(g => g.id_grupo === idGrupo);
    if (grupo) {
      setSelectedGroup(grupo);
      setLoadingCuadro(true);
      
      try {
        const response = await obtenerCuadroMaestroPorGrupo(idGrupo);
        
        if (response.status === 'success' && response.data) {
          setCuadroMaestro(response.data);
        } else {
          alert('No se encontraron datos de productividad para este grupo');
        }
      } catch (err) {
        console.error('Error obteniendo cuadro maestro del grupo:', err);
        alert('Error al cargar los datos del grupo');
      } finally {
        setLoadingCuadro(false);
      }
    }
  };

  const handleBackToGroups = () => {
    setSelectedGroup(null);
    setCuadroMaestro(null);
  };

  const formatNumber = (num: number): string => {
    return num.toLocaleString('es-CO');
  };

  const getClasificacionClass = (clasificacion: string): string => {
    switch (clasificacion) {
      case 'A1': return 'clasificacion-a1';
      case 'A2': return 'clasificacion-a2';
      case 'B': return 'clasificacion-b';
      case 'C': return 'clasificacion-c';
      default: return 'clasificacion-default';
    }
  };

  if (loading) {
    return (
      <div className="grupos-container">
        <div className="container">
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando grupos de investigación...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="grupos-container">
        <div className="container">
          <div className="error-container">
            <h2>Error</h2>
            <p>{error}</p>
            <button onClick={cargarGrupos} className="btn-retry">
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

  // Vista del cuadro maestro del grupo seleccionado
  if (selectedGroup && cuadroMaestro) {
    return (
      <div className="grupos-container">
        <div className="container">
          {/* Encabezado */}
          <div className="page-header">
            <button onClick={handleBackToGroups} className="btn-back">
              ← Volver a lista de grupos
            </button>
            <h1>Cuadro Maestro del Grupo</h1>
            <div className="stats-badge">
              {selectedGroup.clasificacion}
            </div>
          </div>

          {/* Información del grupo */}
          <div className="group-info-card">
            <h2>{selectedGroup.nombre_grupo}</h2>
            <div className="group-info-grid">
              <div className="info-item">
                <span className="info-label">📋 Código MinCiencias:</span>
                <span className="info-value">{selectedGroup.cod_minciencias || 'Pendiente'}</span>
              </div>
              <div className="info-item">
                <span className="info-label">👨‍🏫 Director:</span>
                <span className="info-value">{selectedGroup.director}</span>
              </div>
              <div className="info-item">
                <span className="info-label">📚 Proyecto Curricular:</span>
                <span className="info-value">{selectedGroup.proyecto}</span>
              </div>
              <div className="info-item">
                <span className="info-label">🏷️ Clasificación:</span>
                <span className={`clasificacion-badge ${getClasificacionClass(selectedGroup.clasificacion)}`}>
                  {selectedGroup.clasificacion}
                </span>
              </div>
            </div>
          </div>

          {/* Cuadro Maestro del Grupo */}
          {loadingCuadro ? (
            <div className="loading-container">
              <div className="spinner"></div>
              <p>Cargando datos de productividad...</p>
            </div>
          ) : (
            <div className="cuadro-grupo-container">
              <h3>Productos de Investigación</h3>
              
              <div className="stats-grid">
                <div className="stat-card">
                  <div className="stat-icon">📄</div>
                  <div className="stat-content">
                    <div className="stat-value">{formatNumber(cuadroMaestro.articulos_nacionales)}</div>
                    <div className="stat-label">Artículos Nacionales</div>
                  </div>
                </div>
                
                <div className="stat-card">
                  <div className="stat-icon">🌍</div>
                  <div className="stat-content">
                    <div className="stat-value">{formatNumber(cuadroMaestro.articulos_internacionales)}</div>
                    <div className="stat-label">Artículos Internacionales</div>
                  </div>
                </div>
                
                <div className="stat-card">
                  <div className="stat-icon">📚</div>
                  <div className="stat-content">
                    <div className="stat-value">{formatNumber(cuadroMaestro.libros_capitulos)}</div>
                    <div className="stat-label">Libros y Capítulos</div>
                  </div>
                </div>
                
                <div className="stat-card">
                  <div className="stat-icon">💻</div>
                  <div className="stat-content">
                    <div className="stat-value">{formatNumber(cuadroMaestro.software)}</div>
                    <div className="stat-label">Software y Patentes</div>
                  </div>
                </div>
                
                <div className="stat-card total-card">
                  <div className="stat-icon">⭐</div>
                  <div className="stat-content">
                    <div className="stat-value">{formatNumber(cuadroMaestro.total_productos)}</div>
                    <div className="stat-label">Total Productos</div>
                  </div>
                </div>
              </div>

              {/* Tabla detallada */}
              <div className="table-container">
                <table className="cuadro-grupo-table">
                  <thead>
                    <tr>
                      <th>Indicador</th>
                      <th>Cantidad</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>Número de proyectos con recursos internos</td>
                      <td className="number-cell">{formatNumber(cuadroMaestro.num_proyectos_recursos_internos)}</td>
                    </tr>
                    <tr>
                      <td>Número de artículos en revistas indexadas nacionales</td>
                      <td className="number-cell">{formatNumber(cuadroMaestro.articulos_nacionales)}</td>
                    </tr>
                    <tr>
                      <td>Número de artículos en revistas indexadas internacionales</td>
                      <td className="number-cell">{formatNumber(cuadroMaestro.articulos_internacionales)}</td>
                    </tr>
                    <tr>
                      <td>Número de libros o capítulos de libros de investigación</td>
                      <td className="number-cell">{formatNumber(cuadroMaestro.libros_capitulos)}</td>
                    </tr>
                    <tr>
                      <td>Número de patentes, diseños industriales o registros de software</td>
                      <td className="number-cell">{formatNumber(cuadroMaestro.software)}</td>
                    </tr>
                    <tr className="total-row">
                      <td><strong>Número de productos de investigación totales</strong></td>
                      <td className="number-cell"><strong>{formatNumber(cuadroMaestro.total_productos)}</strong></td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </div>
    );
  }

  // Vista de lista de grupos (cards)
  return (
    <div className="grupos-container">
      <div className="container">
        {/* Encabezado */}
        <div className="page-header">
          <button onClick={() => onNavigate('cuadro-maestro')} className="btn-back">
            ← Volver a Cuadro Maestro
          </button>
          <h1>Grupos de Investigación</h1>
          <div className="stats-badge">
            {filteredGrupos.length} grupo{filteredGrupos.length !== 1 ? 's' : ''}
          </div>
        </div>

        {/* Barra de búsqueda */}
        <div className="search-bar-container">
          <div className="search-input-wrapper">
            <span className="search-icon">🔍</span>
            <input
              type="text"
              className="search-input"
              placeholder="Buscar por nombre, director, código MinCiencias o proyecto..."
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

        {/* Grid de cards */}
        {filteredGrupos.length === 0 ? (
          <div className="no-results">
            <p>No se encontraron grupos que coincidan con "<strong>{searchTerm}</strong>"</p>
            <button onClick={() => setSearchTerm('')} className="btn-clear-search">
              Limpiar búsqueda
            </button>
          </div>
        ) : (
          <div className="grupos-grid">
            {filteredGrupos.map((grupo) => (
              <GroupCard 
                key={grupo.id_grupo} 
                grupo={grupo} 
                onClick={handleCardClick}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default CuadroPorGrupo;