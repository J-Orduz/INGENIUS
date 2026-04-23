import React from 'react';
import type { ProductoResultado } from '../services/api';

interface EstadisticasProductosProps {
  resultados: ProductoResultado[];
  filtros: {
    tipo_producto?: string;
    nombre_grupo?: string;
    proyecto?: string;
  };
}

const EstadisticasProductos: React.FC<EstadisticasProductosProps> = ({ resultados, filtros }) => {
  // Calcular estadísticas
  const totalArticulos = resultados.filter(r => r.tipo_producto === 'Artículo').length;
  const totalLibros = resultados.filter(r => r.tipo_producto === 'Libro').length;
  const totalCapitulos = resultados.filter(r => r.tipo_producto === 'Capítulo de libro').length;
  const totalSoftware = resultados.filter(r => r.tipo_producto === 'Software').length;
  const totalPrototipos = resultados.filter(r => r.tipo_producto === 'Prototipo').length;
  const totalTrabajos = resultados.filter(r => r.tipo_producto === 'Trabajo dirigido').length;
  const totalEventos = resultados.filter(r => r.tipo_producto === 'Evento científico').length;
  
  // Estadísticas de clasificación para artículos
  const articulos = resultados.filter(r => r.tipo_producto === 'Artículo');
  const clasificaciones = {
    'A1': articulos.filter(a => a.clasificacion === 'A1').length,
    'A2': articulos.filter(a => a.clasificacion === 'A2').length,
    'B': articulos.filter(a => a.clasificacion === 'B').length,
    'C': articulos.filter(a => a.clasificacion === 'C').length,
    'RINI': articulos.filter(a => a.clasificacion === 'RINI').length,
    'RNNI': articulos.filter(a => a.clasificacion === 'RNNI').length,
  };
  
  const hayClasificaciones = Object.values(clasificaciones).some(v => v > 0);
  
  // Mostrar grupos solo si no se filtró por grupo específico
  const mostrarGrupos = !filtros.nombre_grupo && !filtros.proyecto;
  const gruposUnicos = mostrarGrupos ? new Set(resultados.map(r => r.nombre_grupo)).size : 0;

  return (
    <div className="estadisticas-productos">
      <div className="estadisticas-header">
        <h3>📈 Resumen de Productos</h3>
      </div>
      
      {mostrarGrupos && (
        <div className="estadistica-grupos">
          <span className="estadistica-label">Grupos:</span>
          <span className="estadistica-valor">{gruposUnicos}</span>
        </div>
      )}
      
      {!filtros.tipo_producto || filtros.tipo_producto === 'ARTICULOS' ? (
        <>
          {hayClasificaciones ? (
            <div className="estadisticas-grid">
              {Object.entries(clasificaciones).map(([clasif, total]) => (
                total > 0 && (
                  <div key={clasif} className="estadistica-item">
                    <span className="estadistica-label">{clasif}:</span>
                    <span className="estadistica-valor">{total}</span>
                  </div>
                )
              ))}
            </div>
          ) : (
            <div className="estadisticas-grid">
              <div className="estadistica-item">
                <span className="estadistica-label">📄 Artículos:</span>
                <span className="estadistica-valor">{totalArticulos}</span>
              </div>
              <div className="estadistica-item">
                <span className="estadistica-label">📖 Libros:</span>
                <span className="estadistica-valor">{totalLibros}</span>
              </div>
              <div className="estadistica-item">
                <span className="estadistica-label">📚 Capítulos:</span>
                <span className="estadistica-valor">{totalCapitulos}</span>
              </div>
              <div className="estadistica-item">
                <span className="estadistica-label">💻 Software:</span>
                <span className="estadistica-valor">{totalSoftware}</span>
              </div>
              <div className="estadistica-item">
                <span className="estadistica-label">🔧 Prototipos:</span>
                <span className="estadistica-valor">{totalPrototipos}</span>
              </div>
              <div className="estadistica-item">
                <span className="estadistica-label">🎓 Trabajos Dirigidos:</span>
                <span className="estadistica-valor">{totalTrabajos}</span>
              </div>
              <div className="estadistica-item">
                <span className="estadistica-label">🎪 Eventos Científicos:</span>
                <span className="estadistica-valor">{totalEventos}</span>
              </div>
            </div>
          )}
        </>
      ) : (
        // Cuando se selecciona un tipo de producto específico (que no sea artículos)
        (() => {
          const mapaTipos: { [key: string]: { label: string; total: number } } = {
            'LIBROS': { label: '📖 Libros', total: totalLibros },
            'CAPITULOS_LIBROS': { label: '📚 Capítulos de Libros', total: totalCapitulos },
            'SOFTWARE': { label: '💻 Software', total: totalSoftware },
            'PROTOTIPOS': { label: '🔧 Prototipos', total: totalPrototipos },
            'TRABAJOS_DIRIGIDOS': { label: '🎓 Trabajos Dirigidos', total: totalTrabajos },
            'EVENTOS_CIENTIFICOS': { label: '🎪 Eventos Científicos', total: totalEventos }
          };
          const info = mapaTipos[filtros.tipo_producto as string];
          return info && (
            <div className="estadistica-item destacado">
              <span className="estadistica-label">{info.label}:</span>
              <span className="estadistica-valor">{info.total}</span>
            </div>
          );
        })()
      )}
    </div>
  );
};

export default EstadisticasProductos;