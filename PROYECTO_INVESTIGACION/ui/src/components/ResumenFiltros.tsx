import React from 'react';
import type { FiltrosProductividad } from '../services/api';

interface ResumenFiltrosProps {
  filtros: FiltrosProductividad;
  totalResultados: number;
}

const ResumenFiltros: React.FC<ResumenFiltrosProps> = ({ filtros, totalResultados }) => {
  const getTextoPeriodo = () => {
    if (filtros.anio) {
      return `Año ${filtros.anio}`;
    }
    if (filtros.anio_inicio && filtros.anio_fin) {
      return `Del ${filtros.anio_inicio} al ${filtros.anio_fin}`;
    }
    if (filtros.anio_inicio) {
      return `Desde ${filtros.anio_inicio}`;
    }
    if (filtros.anio_fin) {
      return `Hasta ${filtros.anio_fin}`;
    }
    return 'Histórico';
  };

  const getTextoEntidad = () => {
    if (filtros.nombre_grupo) {
      return `${filtros.nombre_grupo}`;
    }
    if (filtros.proyecto) {
      return `${filtros.proyecto}`;
    }
    return 'Facultad de Ingeniería';
  };

  const getTextoTipoProducto = () => {
    if (filtros.tipo_producto) {
      const mapaTipos: { [key: string]: string } = {
        'ARTICULOS': 'Artículos',
        'LIBROS': 'Libros',
        'CAPITULOS_LIBROS': 'Capítulos de Libros',
        'SOFTWARE': 'Software',
        'PROTOTIPOS': 'Prototipos',
        'TRABAJOS_DIRIGIDOS': 'Trabajos Dirigidos',
        'EVENTOS_CIENTIFICOS': 'Eventos Científicos'
      };
      return mapaTipos[filtros.tipo_producto] || filtros.tipo_producto;
    }
    return 'Todos los Productos';
  };

  return (
    <div className="resumen-filtros">
      <div className="resumen-item principal">
        <img 
            src="./ResumenFiltro.png" 
            alt="Resumen Filtro"
            className="resumen-icono-img"
            style={{ width: '6%', height: '6%', objectFit: 'contain' }}
          />
        <div className="resumen-texto">
          <div className="resumen-titulo">{getTextoEntidad()}</div>
          <div className="resumen-subtitulo">{getTextoPeriodo()}</div>
          <div className="resumen-subtitulo">{getTextoTipoProducto()}</div>
        </div>
      </div>
      
      {filtros.nombre_producto && (
        <div className="resumen-item">
          <img 
            src="./PalabrasClave.png" 
            alt="Palabras clave"
            className="resumen-icono-img"
            style={{ width: '3%', height: '3%', objectFit: 'contain' }}
          />
          <div className="resumen-texto">
            <div className="resumen-subtitulo">Palabras clave:</div>
            <div className="resumen-valor">"{filtros.nombre_producto}"</div>
          </div>
        </div>
      )}
      
      {filtros.clasificacion && (
        <div className="resumen-item">
          <img 
            src="./Clasificacion.png" 
            alt="Clasificacion"
            className="resumen-icono-img"
            style={{ width: '3%', height: '3%', objectFit: 'contain' }}
          />
          <div className="resumen-texto">
            <div className="resumen-subtitulo">Clasificación:</div>
            <div className="resumen-valor">{filtros.clasificacion}</div>
          </div>
        </div>
      )}
      
      {filtros.issn && (
        <div className="resumen-item">
          <img 
            src="./ISSN.png" 
            alt="ISSN"
            className="resumen-icono-img"
            style={{ width: '3%', height: '3%', objectFit: 'contain' }}
          />
          <div className="resumen-texto">
            <div className="resumen-subtitulo">ISSN:</div>
            <div className="resumen-valor">{filtros.issn}</div>
          </div>
        </div>
      )}
      
      {filtros.tipo_revista && (
        <div className="resumen-item">
          <img 
            src="./Clasificacion.png" 
            alt="Tipo de revista"
            className="resumen-icono-img"
            style={{ width: '3%', height: '3%', objectFit: 'contain' }}
          />
          <div className="resumen-texto">
            <div className="resumen-subtitulo">Tipo de revista:</div>
            <div className="resumen-valor">{filtros.tipo_revista === 'NACIONAL' ? 'Nacional' : 'Homologada'}</div>
          </div>
        </div>
      )}
      
      {filtros.nombre_revista && (
        <div className="resumen-item">
          <img 
            src="./ISSN.png" 
            alt="Nombre de revista"
            className="resumen-icono-img"
            style={{ width: '3%', height: '3%', objectFit: 'contain' }}
          />
          <div className="resumen-texto">
            <div className="resumen-subtitulo">Revista:</div>
            <div className="resumen-valor">{filtros.nombre_revista}</div>
          </div>
        </div>
      )}
      
      <div className="resumen-total">
        Total de resultados: <strong>{totalResultados}</strong>
      </div>
    </div>
  );
};

export default ResumenFiltros;