import React, { useState, useMemo } from 'react';
import type { ProductoResultado } from '../services/api';

interface TablaResultadosProps {
  resultados: ProductoResultado[];
}

const TablaResultados: React.FC<TablaResultadosProps> = ({ resultados }) => {
  const [paginaActual, setPaginaActual] = useState(1);
  const [elementosPorPagina, setElementosPorPagina] = useState(10);

  // Opciones de paginación disponibles según la cantidad total de resultados
  const opcionesPaginacion = useMemo(() => {
    const opciones = [10];
    if (resultados.length > 20) opciones.push(20);
    if (resultados.length > 50) opciones.push(50);
    return opciones;
  }, [resultados.length]);

  // Calcular índices de paginación
  const indiceInicio = (paginaActual - 1) * elementosPorPagina;
  const indiceFin = indiceInicio + elementosPorPagina;
  const resultadosPaginados = resultados.slice(indiceInicio, indiceFin);
  const totalPaginas = Math.ceil(resultados.length / elementosPorPagina);

  // Manejar cambio de página
  const irPagina = (pagina: number) => {
    setPaginaActual(Math.max(1, Math.min(pagina, totalPaginas)));
  };

  // Manejar cambio de elementos por página
  const cambiarElementosPorPagina = (nuevosElementos: number) => {
    setElementosPorPagina(nuevosElementos);
    setPaginaActual(1); // Resetear a primera página
  };

  // Generar números de página para mostrar
  const obtenerNumeroPaginas = () => {
    const paginas: (number | string)[] = [];
    const maxPaginasMostradas = 5;
    
    if (totalPaginas <= maxPaginasMostradas) {
      for (let i = 1; i <= totalPaginas; i++) {
        paginas.push(i);
      }
    } else {
      if (paginaActual <= 3) {
        for (let i = 1; i <= 5; i++) {
          paginas.push(i);
        }
        paginas.push('...');
        paginas.push(totalPaginas);
      } else if (paginaActual >= totalPaginas - 2) {
        paginas.push(1);
        paginas.push('...');
        for (let i = totalPaginas - 4; i <= totalPaginas; i++) {
          paginas.push(i);
        }
      } else {
        paginas.push(1);
        paginas.push('...');
        for (let i = paginaActual - 1; i <= paginaActual + 1; i++) {
          paginas.push(i);
        }
        paginas.push('...');
        paginas.push(totalPaginas);
      }
    }
    return paginas;
  };

  const formatNumber = (num: number): string => {
    return num.toLocaleString('es-CO');
  };

  if (resultados.length === 0) {
    return <div className="tabla-vacia">No hay resultados para mostrar</div>;
  }

  return (
    <div className="tabla-resultados-container" data-tour="tabla-resultados">
      <div className="tabla-header-controls">
        <div className="tabla-info">
          Mostrando <strong>{formatNumber(indiceInicio + 1)}</strong> a{' '}
          <strong>{formatNumber(Math.min(indiceFin, resultados.length))}</strong> de{' '}
          <strong>{formatNumber(resultados.length)}</strong> resultados
        </div>
        
        <div className="tabla-paginacion-controls">
          <label>
            Mostrar:
            <select
              value={elementosPorPagina}
              onChange={(e) => cambiarElementosPorPagina(Number(e.target.value))}
              className="paginacion-select"
              data-tour="paginacion-select"
            >
              {opcionesPaginacion.map(opcion => (
                <option key={opcion} value={opcion}>
                  {opcion}
                </option>
              ))}
            </select>
          </label>
        </div>
      </div>

      <div className="tabla-scroll-container">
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
            {resultadosPaginados.map((item, index) => (
              <tr key={index}>
                <td className="group-cell">{item.nombre_grupo}</td>
                <td className="type-cell">{item.tipo_producto}</td>
                <td className="nombre-producto">{item.nombre_producto}</td>
                <td className="year-cell">{item.anio || '-'}</td>
                <td className="autores-cell">{item.autores || '-'}</td>
                <td className="clasificacion-cell">{item.clasificacion || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {totalPaginas > 1 && (
        <div className="tabla-footer">
          <button
            onClick={() => irPagina(paginaActual - 1)}
            disabled={paginaActual === 1}
            className="paginacion-btn"
          >
            ← Anterior
          </button>
          
          <div className="paginacion-numeros">
            {obtenerNumeroPaginas().map((pagina, index) => (
              <button
                key={index}
                onClick={() => typeof pagina === 'number' && irPagina(pagina)}
                className={`paginacion-numero ${paginaActual === pagina ? 'active' : ''} ${typeof pagina !== 'number' ? 'disabled' : ''}`}
                disabled={typeof pagina !== 'number'}
              >
                {pagina}
              </button>
            ))}
          </div>
          
          <button
            onClick={() => irPagina(paginaActual + 1)}
            disabled={paginaActual === totalPaginas}
            className="paginacion-btn"
          >
            Siguiente →
          </button>
        </div>
      )}
    </div>
  );
};

export default TablaResultados;