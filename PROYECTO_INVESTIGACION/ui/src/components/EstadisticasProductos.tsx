import React from 'react';
import type { ProductoResultado } from '../services/api';

interface EstadisticasProductosProps {
  resultados: ProductoResultado[];
  filtros: {
    tipo_producto?: string;
    nombre_grupo?: string;
    proyecto?: string;
    clasificacion?: string; 
  };
  estadisticasPorTipo?: {
    articulos: number;
    libros: number;
    capitulos: number;
    software: number;
    prototipos: number;
    trabajos_dirigidos: number;
    eventos_cientificos: number;
  };
  totalGrupos?: number; 
}

// Configuración de los productos para las tarjetas
const PRODUCTOS_CONFIG = [
  { key: 'articulos', label: 'Artículos', icono: './Artículo.png', color: '#003366' },
  { key: 'libros', label: 'Libros', icono: './Libro.png', color: '#ff6600' },
  { key: 'capitulos', label: 'Capítulos', icono: './CapLibro.png', color: '#2e7d32' },
  { key: 'software', label: 'Software', icono: './Software.png', color: '#1565c0' },
  { key: 'prototipos', label: 'Prototipos', icono: './Prototipo.png', color: '#cd7f32' },
  { key: 'trabajos_dirigidos', label: 'Trabajos Dirigidos', icono: './TDirigidos.png', color: '#9c27b0' },
  { key: 'eventos_cientificos', label: 'Eventos Científicos', icono: './Eventos.png', color: '#f44336' }
];

const EstadisticasProductos: React.FC<EstadisticasProductosProps> = ({ 
  resultados, 
  filtros,
  estadisticasPorTipo,
  totalGrupos
}) => {
  // Calcular estadísticas locales (por si no vienen del backend)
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
  
  // Mostrar grupos SOLO cuando el único filtro es proyecto curricular
  const mostrarGrupos = !filtros.nombre_grupo && 
                      filtros.proyecto && 
                      !filtros.tipo_producto && 
                      !filtros.clasificacion &&
                      totalGrupos !== undefined && 
                      totalGrupos > 0;

  // Determinar si se deben mostrar estadísticas por tipo de producto
  const mostrarEstadisticasPorTipo = !filtros.tipo_producto && !filtros.clasificacion;

  // Crear el objeto de estadísticas
  const stats = estadisticasPorTipo || {
    articulos: totalArticulos,
    libros: totalLibros,
    capitulos: totalCapitulos,
    software: totalSoftware,
    prototipos: totalPrototipos,
    trabajos_dirigidos: totalTrabajos,
    eventos_cientificos: totalEventos
  };

  // Función para formatear números
  const formatNumber = (num: number): string => {
    return num.toLocaleString('es-CO');
  };

  // Si se deben mostrar estadísticas por tipo de producto (tarjetas)
  if (mostrarEstadisticasPorTipo) {
    return (
      <div className="estadisticas-productos-tarjetas">
        <div className="estadisticas-header">
          <h3>
            <span 
              style={{ 
                display: 'inline-block',
                width: '35px',
                height: '35px',
                backgroundImage: 'url(./ResumenProductos.png)',
                backgroundSize: 'contain',
                backgroundRepeat: 'no-repeat',
                backgroundPosition: 'center',
                verticalAlign: 'middle',
                marginRight: '3px'
              }}
            />
            Resumen de Productos
          </h3>
          {mostrarGrupos && (
            <div className="estadistica-grupos-badge">
              Grupos: {totalGrupos}
            </div>
          )}
        </div>
        
        <div className="tarjetas-linea">
          {PRODUCTOS_CONFIG.map((producto) => {
            const valor = stats[producto.key as keyof typeof stats];
            return (
              <div key={producto.key} className="tarjeta-producto">
                <img 
                  src={producto.icono} 
                  alt={producto.label}
                  className="tarjeta-icono-img"
                />
                <div className="tarjeta-valor">{formatNumber(valor)}</div>
                <div className="tarjeta-label">{producto.label}</div>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // Comportamiento original para otros filtros (cuando hay clasificaciones o tipo específico)
  return (
    <div className="estadisticas-productos">
      <div className="estadisticas-header">
        <h3>
          <span 
            style={{ 
              display: 'inline-block',
              width: '35px',
              height: '35px',
              backgroundImage: 'url(./ResumenProductos.png)',
              backgroundSize: 'contain',
              backgroundRepeat: 'no-repeat',
              backgroundPosition: 'center',
              verticalAlign: 'middle',
              marginRight: '3px'
            }}
          />
          Resumen de Productos
        </h3>
      </div>
      
      {mostrarGrupos && (
        <div className="estadistica-grupos">
          <span className="estadistica-label">Grupos: </span>
          <span className="estadistica-valor">{totalGrupos}</span>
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
              {PRODUCTOS_CONFIG.map((producto) => {
                const valor = stats[producto.key as keyof typeof stats];
                return (
                  <div key={producto.key} className="estadistica-item">
                    <span className="estadistica-label">
                      <img 
                        src={producto.icono} 
                        alt={producto.label}
                        className="estadistica-icono-img"
                        style={{ width: '5px', height: '5px', marginRight: '1px', verticalAlign: 'middle' }}
                        onError={(e) => {
                          const target = e.target as HTMLImageElement;
                          target.style.display = 'none';
                        }}
                      />
                      {producto.label}:
                    </span>
                    <span className="estadistica-valor">{formatNumber(valor)}</span>
                  </div>
                );
              })}
            </div>
          )}
        </>
      ) : (
        (() => {
          const mapaTipos: { [key: string]: { label: string; icono: string; total: number } } = {
            'LIBROS': { label: 'Libros', icono: '📖', total: stats.libros },
            'CAPITULOS_LIBROS': { label: 'Capítulos de Libros', icono: '📚', total: stats.capitulos },
            'SOFTWARE': { label: 'Software', icono: '💻', total: stats.software },
            'PROTOTIPOS': { label: 'Prototipos', icono: '🔧', total: stats.prototipos },
            'TRABAJOS_DIRIGIDOS': { label: 'Trabajos Dirigidos', icono: '🎓', total: stats.trabajos_dirigidos },
            'EVENTOS_CIENTIFICOS': { label: 'Eventos Científicos', icono: '🔍', total: stats.eventos_cientificos }
          };
          const info = mapaTipos[filtros.tipo_producto as string];
          return info && (
            <div className="estadistica-item destacado">
              <span className="estadistica-label">{info.icono} {info.label}:</span>
              <span className="estadistica-valor">{formatNumber(info.total)}</span>
            </div>
          );
        })()
      )}
    </div>
  );
};

export default EstadisticasProductos;