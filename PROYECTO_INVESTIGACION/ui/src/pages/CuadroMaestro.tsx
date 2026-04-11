import React, { useState, useEffect } from 'react';
import { obtenerCuadroMaestro, exportarCuadroMaestroExcel } from '../services/api';
import type { GrupoCuadroMaestro } from '../services/api';
import '../styles/CuadroMaestro.css';

interface CuadroMaestroProps {
  onNavigate: (page: string) => void;
}

const CuadroMaestro: React.FC<CuadroMaestroProps> = ({ onNavigate }) => {
  const [data, setData] = useState<GrupoCuadroMaestro[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [exporting, setExporting] = useState(false);
  const [showExportDialog, setShowExportDialog] = useState(false);
  const [exportPath, setExportPath] = useState('');
  const [exportFileName, setExportFileName] = useState('');

  // Cargar datos al montar el componente
  useEffect(() => {
    cargarCuadroMaestro();
    // Establecer nombre de archivo por defecto
    const defaultFileName = `Cuadro_Maestro_${new Date().toISOString().split('T')[0]}`;
    setExportFileName(defaultFileName);
    setExportPath('');
  }, []);

  const cargarCuadroMaestro = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await obtenerCuadroMaestro();
      
      if (response.status === 'success' && response.data) {
        setData(response.data);
      } else {
        setError('No se encontraron datos');
      }
    } catch (err) {
      setError('Error al cargar los datos. ¿El servidor FastAPI está corriendo?');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Función para seleccionar carpeta usando el diálogo nativo del sistema
  const seleccionarCarpeta = async () => {
    // Verificar si estamos en Electron
    if (window.electron && window.electron.selectFolder) {
      try {
        const result = await window.electron.selectFolder();
        console.log('Resultado del diálogo:', result);
        
        if (!result.canceled && result.filePaths && result.filePaths.length > 0) {
          const selectedPath = result.filePaths[0];
          console.log('Carpeta seleccionada:', selectedPath);
          setExportPath(selectedPath);
        } else {
          console.log('Selección cancelada');
        }
      } catch (error) {
        console.error('Error al seleccionar carpeta:', error);
        alert('Error al abrir el selector de carpetas');
      }
    } else {
      // Fallback para navegador web
      console.warn('Electron API no disponible, usando fallback');
      const input = document.createElement('input');
      input.type = 'file';
      input.setAttribute('webkitdirectory', '');
      input.setAttribute('directory', '');
      
      input.onchange = (e: any) => {
        const files = e.target.files;
        if (files && files.length > 0) {
          // Intentar obtener la ruta completa
          const filePath = files[0].path;
          if (filePath) {
            const folderPath = filePath.substring(0, filePath.lastIndexOf('\\') !== -1 
              ? filePath.lastIndexOf('\\') 
              : filePath.lastIndexOf('/'));
            setExportPath(folderPath);
          } else {
            // Fallback: mostrar mensaje para que el usuario ingrese manualmente
            alert('No se pudo obtener la ruta. Por favor ingrese la ruta manualmente.');
          }
        }
      };
      input.click();
    }
  };

  const handleExportarExcel = async () => {
    if (!exportPath) {
      alert('Por favor seleccione una carpeta de destino');
      return;
    }
    
    if (!exportFileName.trim()) {
      alert('Por favor ingrese un nombre para el archivo');
      return;
    }

    setExporting(true);
    try {
      const response = await exportarCuadroMaestroExcel({
        ruta: exportPath,
        nombre_excel: exportFileName
      });
      
      if (response.status === 'success') {
        alert(`✅ Archivo exportado exitosamente`);
        setShowExportDialog(false);
      } else {
        alert(`Error: ${response.message || 'No se pudo exportar el archivo'}`);
      }
    } catch (err) {
      console.error('Error exportando:', err);
      alert('Error al exportar el archivo. Verifique que la ruta sea válida y tenga permisos de escritura.');
    } finally {
      setExporting(false);
    }
  };

  // Formatear números con separadores de miles
  const formatNumber = (num: number): string => {
    return num.toLocaleString('es-CO');
  };

  if (loading) {
    return (
      <div className="container">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Cargando Cuadro Maestro...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container">
        <div className="error-container">
          <h2>Error</h2>
          <p>{error}</p>
          <button onClick={cargarCuadroMaestro} className="btn-retry">
            Reintentar
          </button>
          <button onClick={() => onNavigate('home')} className="btn-home">
            Volver al Inicio
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="cuadro-maestro-container">
      <div className="container">
        {/* Encabezado */}
        <div className="page-header">
          <button onClick={() => onNavigate('home')} className="btn-back">
            ← Volver al Inicio
          </button>
          <h1>Cuadro Maestro de Grupos de Investigación</h1>
          <button 
            onClick={() => setShowExportDialog(true)} 
            className="btn-export"
          >
            📊 Exportar a Excel
          </button>
        </div>

        {/* Resumen */}
        <div className="summary-card">
          <div className="summary-item">
            <span className="summary-label">Total Grupos:</span>
            <span className="summary-value">{data.length}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Total Productos:</span>
            <span className="summary-value">
              {formatNumber(data.reduce((sum, grupo) => sum + grupo.total_productos, 0))}
            </span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Fecha de Consulta:</span>
            <span className="summary-value">{new Date().toLocaleDateString('es-CO')}</span>
          </div>
        </div>

        {/* Diálogo de exportación */}
        {showExportDialog && (
          <div className="modal-overlay" onClick={() => setShowExportDialog(false)}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
              <h3>Exportar Cuadro Maestro</h3>
              
              <div className="form-group">
                <label>Carpeta de destino:</label>
                <div className="folder-selector">
                  <input 
                    type="text" 
                    value={exportPath} 
                    onChange={(e) => setExportPath(e.target.value)}
                    placeholder="Seleccione una carpeta"
                    readOnly
                  />
                  <button type="button" onClick={seleccionarCarpeta}>
                    📁 Examinar
                  </button>
                </div>
              </div>

              <div className="form-group">
                <label>Nombre del archivo:</label>
                <input 
                  type="text" 
                  value={exportFileName} 
                  onChange={(e) => setExportFileName(e.target.value)}
                  placeholder="Nombre del archivo (sin extensión)"
                />
                <small>.xlsx</small>
              </div>

              <div className="modal-buttons">
                <button 
                  onClick={() => setShowExportDialog(false)} 
                  className="btn-cancel"
                  disabled={exporting}
                >
                  Cancelar
                </button>
                <button 
                  onClick={handleExportarExcel} 
                  className="btn-confirm"
                  disabled={exporting}
                >
                  {exporting ? 'Exportando...' : 'Exportar'}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Tabla */}
        <div className="table-container">
          <table className="cuadro-maestro-table">
            <thead>
              <tr>
                <th>NOMBRE DEL GRUPO DE INVESTIGACIÓN</th>
                <th>CÓDIGO DEL GRUPO (MINCIENCIAS)</th>
                <th>CLASIFICACIÓN EN MINCIENCIAS</th>
                <th>NÚMERO DE PROYECTOS CON RECURSOS INTERNOS</th>
                <th>NÚMERO DE ARTICULOS EN REVISTAS INDEXADAS NACIONALES</th>
                <th>NÚMERO DE ARTICULOS EN REVISTAS INDEXADAS INTERNACIONALES</th>
                <th>NÚMERO DE LIBROS O CAPITULOS DE LIBROS DE INVESTIGACION</th>
                <th>NÚMERO DE PATENTES, DISEÑOS INDUSTRIALES O REGISTROS DE SOFTWARE</th>
                <th>NÚMERO DE PRODUCTOS DE INVESTIGACIÓN TOTALES</th>
              </tr>
            </thead>
            <tbody>
              {data.map((grupo, index) => (
                <tr key={index}>
                  <td className="group-name">{grupo.nombre_grupo}</td>
                  <td>{grupo.cod_minciencias}</td>
                  <td>
                    <span className={`clasificacion-badge ${getClasificacionClass(grupo.clasificacion)}`}>
                      {grupo.clasificacion}
                    </span>
                  </td>
                  <td className="number-cell">{formatNumber(grupo.num_proyectos_recursos_internos)}</td>
                  <td className="number-cell">{formatNumber(grupo.articulos_nacionales)}</td>
                  <td className="number-cell">{formatNumber(grupo.articulos_internacionales)}</td>
                  <td className="number-cell">{formatNumber(grupo.libros_capitulos)}</td>
                  <td className="number-cell">{formatNumber(grupo.software)}</td>
                  <td className="number-cell total-cell">{formatNumber(grupo.total_productos)}</td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr className="total-row">
                <td colSpan={3}><strong>TOTALES</strong></td>
                <td className="number-cell">
                  <strong>{formatNumber(data.reduce((sum, g) => sum + g.num_proyectos_recursos_internos, 0))}</strong>
                </td>
                <td className="number-cell">
                  <strong>{formatNumber(data.reduce((sum, g) => sum + g.articulos_nacionales, 0))}</strong>
                </td>
                <td className="number-cell">
                  <strong>{formatNumber(data.reduce((sum, g) => sum + g.articulos_internacionales, 0))}</strong>
                </td>
                <td className="number-cell">
                  <strong>{formatNumber(data.reduce((sum, g) => sum + g.libros_capitulos, 0))}</strong>
                </td>
                <td className="number-cell">
                  <strong>{formatNumber(data.reduce((sum, g) => sum + g.software, 0))}</strong>
                </td>
                <td className="number-cell total-cell">
                  <strong>{formatNumber(data.reduce((sum, g) => sum + g.total_productos, 0))}</strong>
                </td>
              </tr>
            </tfoot>
          </table>
        </div>
      </div>
    </div>
  );
};

// Función auxiliar para obtener la clase CSS según la clasificación
function getClasificacionClass(clasificacion: string): string {
  switch (clasificacion) {
    case 'A1':
      return 'clasificacion-a1';
    case 'A2':
      return 'clasificacion-a2';
    case 'B':
      return 'clasificacion-b';
    case 'C':
      return 'clasificacion-c';
    default:
      return 'clasificacion-default';
  }
}

export default CuadroMaestro;