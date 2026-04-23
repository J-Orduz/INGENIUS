import React from 'react';
import type { ProductoResultado } from '../services/api';

interface TablaResultadosProps {
  resultados: ProductoResultado[];
}

const TablaResultados: React.FC<TablaResultadosProps> = ({ resultados }) => {
  if (resultados.length === 0) {
    return <div className="tabla-vacia">No hay resultados para mostrar</div>;
  }

  return (
    <div className="tabla-resultados-container">
      <table className="tabla-resultados">
        <thead>
          <tr>
            <th>Grupo Investigación</th>
            <th>Tipo Producto</th>
            <th>Nombre Producto</th>
            <th>Año</th>
            <th>Autores</th>
            <th>Clasificación</th>
          </tr>
        </thead>
        <tbody>
          {resultados.map((item, index) => (
            <tr key={index}>
              <td>{item.nombre_grupo}</td>
              <td>{item.tipo_producto}</td>
              <td className="nombre-producto">{item.nombre_producto}</td>
              <td>{item.anio || '-'}</td>
              <td className="autores-cell">{item.autores || '-'}</td>
              <td>{item.clasificacion || '-'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default TablaResultados;