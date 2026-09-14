import React, { useState, useEffect } from 'react';
import { obtenerTodosLosGrupos, obtenerProductosPorGrupoDetallado } from '../services/api';
import type { GrupoCompleto, ProductosGrupoDetallado } from '../services/api';
import '../styles/GruposInvestigacion.css';

interface GruposInvestigacionProps {
  onNavigate: (page: string, idGrupo?: number) => void;
}

// Mapeo de productos a rutas de imágenes
const iconosProductos: { [key: string]: string } = {
  'articulos_nacionales': './Artículo.png',
  'articulos_internacionales': './Artículo.png',
  'eventos_cientificos': './Eventos.png',
  'capitulos_libros': './CapLibro.png',
  'libros': './Libro.png',
  'prototipos': './Prototipo.png',
  'software': './Software.png',
  'trabajos_dirigidos': './TDirigidos.png',
  'total_productos': './Tproductos.png'
};

const GruposInvestigacion: React.FC<GruposInvestigacionProps> = ({ onNavigate }) => {
  const [grupos, setGrupos] = useState<GrupoCompleto[]>([]);
  const [filteredGrupos, setFilteredGrupos] = useState<GrupoCompleto[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  
  // Estados para el grupo seleccionado
  const [selectedGroup, setSelectedGroup] = useState<GrupoCompleto | null>(null);
  const [productos, setProductos] = useState<ProductosGrupoDetallado | null>(null);
  const [loadingProductos, setLoadingProductos] = useState(false);

  // Componente para cada item de producto
  const ProductoItem: React.FC<{ 
    icono: string; 
    cantidad: number; 
    label: string;
    isTotal?: boolean;
  }> = ({ icono, cantidad, label, isTotal = false }) => {
    return (
      <div className={`producto-item ${isTotal ? 'total-item' : ''}`}>
        <div className="producto-icon">
          <img 
            src={icono} 
            alt={label}
            className="producto-icon-img"
          />
        </div>
        <div className="producto-info">
          <span className="producto-cantidad">{formatNumber(cantidad)}</span>
          <span className="producto-label">{label}</span>
        </div>
      </div>
    );
  };

  useEffect(() => {
    cargarGrupos();
  }, []);

  useEffect(() => {
  if (searchTerm.trim() === '') {
    setFilteredGrupos(grupos);
  } else {
    const searchLower = searchTerm.toLowerCase();
    const filtered = grupos.filter(grupo => {
      // Buscar en nombre del grupo
      if (grupo.nombre_grupo.toLowerCase().includes(searchLower)) return true;
      
      // Buscar en director
      if (grupo.director.toLowerCase().includes(searchLower)) return true;
      
      // Buscar en proyecto principal
      if (grupo.proyecto_curricular && grupo.proyecto_curricular.toLowerCase().includes(searchLower)) return true;
      
      // Buscar en proyectos adicionales
      if (grupo.proyectos_adicionales && grupo.proyectos_adicionales.length > 0) {
        for (const proy of grupo.proyectos_adicionales) {
          if (proy.nombre_proyecto.toLowerCase().includes(searchLower)) {
            return true;
          }
        }
      }
      
      return false;
    });
    setFilteredGrupos(filtered);
  }
}, [searchTerm, grupos]);

  const cargarGrupos = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await obtenerTodosLosGrupos();
      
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

  const handleCardClick = async (grupo: GrupoCompleto) => {
    setSelectedGroup(grupo);
    window.scrollTo(0, 0);
    setLoadingProductos(true);
    
    try {
      const response = await obtenerProductosPorGrupoDetallado(grupo.id_grupo);
      
      if (response.status === 'success' && response.data) {
        setProductos(response.data);
      } else {
        setProductos(null);
      }
    } catch (err) {
      console.error('Error obteniendo productos del grupo:', err);
      setProductos(null);
    } finally {
      setLoadingProductos(false);
    }
  };

  const handleBackToList = () => {
    setSelectedGroup(null);
    setProductos(null);
    window.scrollTo(0, 0);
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

  // Función para dividir áreas de conocimiento en items
  const splitAreasConocimiento = (areas: string): string[] => {
    if (!areas) return [];
    return areas.split(';').map(item => item.trim()).filter(item => item);
  };

  // Función para dividir líneas de investigación en items
  const splitLineasInvestigacion = (lineas: string): string[] => {
    if (!lineas) return [];
    return lineas.split(';').map(item => item.trim()).filter(item => item && item !== 'SIN LINEAS REGISTRADAS');
  };

  if (loading) {
    return (
      <div className="grupos-investigacion-container">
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
      <div className="grupos-investigacion-container">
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

  // Vista de detalle del grupo seleccionado
  if (selectedGroup) {
    const areasList = splitAreasConocimiento(selectedGroup.areas_conocimiento);
    const lineasList = splitLineasInvestigacion(selectedGroup.lineas_investigacion);

    return (
      <div className="grupos-investigacion-container">
        <div className="container">
          <div className="page-header">
            <button onClick={handleBackToList} className="btn-back">
              ← Volver a lista de grupos
            </button>
            <div className="title-container">
              <h1>{selectedGroup.nombre_grupo}</h1>
              <div className="clasificacion-container">
                <span className="clasificacion-label">Clasificación:</span>
                <span className={`clasificacion-badge-large ${getClasificacionClass(selectedGroup.clasificacion)}`}>
                  {selectedGroup.clasificacion}
                </span>
              </div>
            </div>
          </div>

          <div className="two-column-layout">
            {/* Columna izquierda - Productos */}
            <div className="left-column" data-tour="left-column">
              <h3>Productos de Investigación</h3>
              {loadingProductos ? (
                <div className="loading-small">
                  <div className="spinner-small"></div>
                  <p>Cargando productos...</p>
                </div>
              ) : productos ? (
                <div className="productos-list">
                  <ProductoItem 
                    icono={iconosProductos['articulos_nacionales']}
                    cantidad={productos.articulos_nacionales}
                    label="Artículos Nacionales"
                  />
                  <ProductoItem 
                    icono={iconosProductos['articulos_internacionales']}
                    cantidad={productos.articulos_internacionales}
                    label="Artículos Internacionales"
                  />
                  <ProductoItem 
                    icono={iconosProductos['eventos_cientificos']}
                    cantidad={productos.eventos_cientificos}
                    label="Eventos Científicos"
                  />
                  <ProductoItem 
                    icono={iconosProductos['capitulos_libros']}
                    cantidad={productos.capitulos_libros}
                    label="Capítulos de Libros"
                  />
                  <ProductoItem 
                    icono={iconosProductos['libros']}
                    cantidad={productos.libros}
                    label="Libros"
                  />
                  <ProductoItem 
                    icono={iconosProductos['prototipos']}
                    cantidad={productos.prototipos}
                    label="Prototipos"
                  />
                  <ProductoItem 
                    icono={iconosProductos['software']}
                    cantidad={productos.software}
                    label="Software"
                  />
                  <ProductoItem 
                    icono={iconosProductos['trabajos_dirigidos']}
                    cantidad={productos.trabajos_dirigidos}
                    label="Trabajos Dirigidos"
                  />
                  <ProductoItem 
                    icono={iconosProductos['total_productos']}
                    cantidad={productos.total_productos}
                    label="Total Productos"
                    isTotal={true}
                  />
                </div>
              ) : (
                <p className="no-data">No hay datos de productos disponibles</p>
              )}
            </div>

            {/* Columna derecha - Información del grupo */}
            <div className="right-column" data-tour="right-column">
              <div className="info-section">
                <div className="info-row">
                  <span className="info-label">Código MinCiencias:</span>
                  <span className="info-value">{selectedGroup.cod_minciencias || 'Pendiente'}</span>
                </div>
                <div className="info-row">
                  <span className="info-label">Director:</span>
                  <span className="info-value">{selectedGroup.director}</span>
                </div>
                <div className="info-row">
                <span className="info-label">Proyecto(s) Curricular(es):</span>
                <div className="info-value">
                  <div className="proyecto-principal-detalle">
                    <strong></strong> {selectedGroup.proyecto_curricular || 'No asignado'}
                  </div>
                  {selectedGroup.proyectos_adicionales && selectedGroup.proyectos_adicionales.length > 0 && (
                    <div className="proyectos-adicionales-detalle">
                      <ul>
                        {selectedGroup.proyectos_adicionales.map((proy, idx) => (
                          <li key={idx}>{proy.nombre_proyecto}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
                <div className="info-row">
                  <span className="info-label">Correo:</span>
                  <span className="info-value">
                    {selectedGroup.correo ? (
                      <a href={`mailto:${selectedGroup.correo}`} className="email-link">
                        {selectedGroup.correo}
                      </a>
                    ) : 'No disponible'}
                  </span>
                </div>
                <div className="info-row">
                  <span className="info-label">Áreas de Conocimiento:</span>
                  <div className="info-value-list">
                    {areasList.length > 0 ? (
                      <ul>
                        {areasList.map((area, idx) => (
                          <li key={idx}>{area}</li>
                        ))}
                      </ul>
                    ) : (
                      'No registradas'
                    )}
                  </div>
                </div>
                <div className="info-row">
                  <span className="info-label">Líneas de Investigación:</span>
                  <div className="info-value-list">
                    {lineasList.length > 0 ? (
                      <ul>
                        {lineasList.map((linea, idx) => (
                          <li key={idx}>{linea}</li>
                        ))}
                      </ul>
                    ) : (
                      'No registradas'
                    )}
                  </div>
                </div>
                <div className="info-row buttons-row">
                  {selectedGroup.link_gruplac && (
                    <a 
                      href={selectedGroup.link_gruplac} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="btn-link btn-gruplac"
                    >
                    <img 
                      src="./Link.png" 
                      alt="Link"
                      style={{ width: '30px', height: '30px', objectFit: 'contain', marginRight: '6px', verticalAlign: 'middle' }}
                    />  
                    Ver GrupLAC
                    </a>
                  )}
                  {selectedGroup.link_pagina_web && (
                    <a 
                      href={selectedGroup.link_pagina_web} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="btn-link btn-web"
                    >
                    <img 
                      src="./Link.png" 
                      alt="Link"
                      style={{ width: '30px', height: '30px', objectFit: 'contain', marginRight: '6px', verticalAlign: 'middle' }}
                    />  
                    Ver Página Web
                    </a>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Vista de lista de grupos (cards)
  return (
    <div className="grupos-investigacion-container">
      <div className="container">
        <div className="page-header">
          <button onClick={() => onNavigate('home')} className="btn-back">
            ← Volver al Inicio
          </button>
          <h1>Grupos de Investigación</h1>
          <div className="stats-badge">
            {filteredGrupos.length} grupo{filteredGrupos.length !== 1 ? 's' : ''}
          </div>
        </div>

        <div className="search-bar-container" data-tour="search-input-wrapper">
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
              placeholder="Buscar por nombre, director o proyecto curricular..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            {searchTerm && (
              <button className="search-clear" onClick={() => setSearchTerm('')}>
                ✕
              </button>
            )}
          </div>
        </div>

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
              <div 
                key={grupo.id_grupo} 
                className="group-card-simple"
                data-tour="group-card"
                onClick={() => handleCardClick(grupo)}
              >
                <div className="card-header-simple">
                  <h3>{grupo.nombre_grupo}</h3>
                  <div className="clasificacion-simple-container">
                    <span className="clasificacion-simple-label">Clasif:</span>
                    <span className={`badge-simple ${getClasificacionClass(grupo.clasificacion)}`}>
                      {grupo.clasificacion}
                    </span>
                  </div>
                </div>
                <div className="card-content-simple">
                  <p><strong>Director:</strong> {grupo.director}</p>
                  <p>
                    <strong>Proyecto(s):</strong> 
                    <div className="proyectos-container">
                      <span className="proyecto-principal">{grupo.proyecto_curricular || 'No asignado'}</span>
                      {grupo.proyectos_adicionales && grupo.proyectos_adicionales.length > 0 && (
                        <div className="proyectos-adicionales">
                          {grupo.proyectos_adicionales.map((proy, idx) => (
                            <span key={idx} className="proyecto-adicional-badge">
                              + {proy.nombre_proyecto}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </p>
                </div>
                <div className="card-footer-simple">
                  <button className="btn-ver-detalles">Ver detalles →</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default GruposInvestigacion;