import React, { useState, useEffect } from 'react';
import { obtenerCuadroMaestroPorProyecto, exportarCuadroMaestroProyectoExcel } from '../services/api';
import type { ProyectoConGrupos } from '../services/api';
import { useAuth } from '../auth/AuthContext';
import '../styles/CuadroMaestro.css';

interface CuadroMaestroProyectoProps {
  onNavigate: (page: string, idProyecto?: number, anioInicio?: number, anioFin?: number) => void;
  idProyecto: number;
}
const CuadroMaestroProyecto: React.FC<CuadroMaestroProyectoProps> = ({ onNavigate, idProyecto }) => {
  const { puedeActualizar } = useAuth();
  const [data, setData] = useState<ProyectoConGrupos | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [exporting, setExporting] = useState(false);
  const [showExportDialog, setShowExportDialog] = useState(false);
  const [exportPath, setExportPath] = useState('');
  const [exportFileName, setExportFileName] = useState('');
  
  // Estados para el filtro de fechas
  const [anioInicio, setAnioInicio] = useState<string>('');
  const [anioFin, setAnioFin] = useState<string>('');

  useEffect(() => {
    cargarCuadroMaestroProyecto();
    const defaultFileName = `Cuadro_Maestro_${new Date().toISOString().split('T')[0]}`;
    setExportFileName(defaultFileName);
    setExportPath('');
  }, [idProyecto]);

  const cargarCuadroMaestroProyecto = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await obtenerCuadroMaestroPorProyecto(idProyecto);
      
      if (response.status === 'success' && response.data) {
        setData(response.data);
      } else {
        setError('No se encontraron datos para este proyecto');
      }
    } catch (err) {
      setError('Error al cargar los datos. ¿El servidor FastAPI está corriendo?');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleConsultarFechas = () => {
    const inicio = parseInt(anioInicio);
    
    // Validar que el año de inicio es obligatorio
    if (!anioInicio || isNaN(inicio)) {
      alert('Por favor ingrese un año de inicio válido');
      return;
    }
    
    // Validar que el año de inicio sea razonable (entre 1950 y el año actual + 10)
    const anioActual = new Date().getFullYear();
    if (inicio < 1950 || inicio > anioActual + 10) {
      alert(`Por favor ingrese un año de inicio válido (entre 1950 y ${anioActual + 10})`);
      return;
    }
    
    
    let fin: number | undefined = undefined;
    if (anioFin && !isNaN(parseInt(anioFin))) {
      fin = parseInt(anioFin);
      // Validar que el año de fin sea mayor o igual al de inicio
      if(fin > anioActual + 10){
        alert(`Por favor ingrese un año de fin válido y menor a ${anioActual + 10}`);
        return;
      }
      if (fin < inicio) {
        alert('El año de fin debe ser mayor o igual al año de inicio');
        return;
      }
    }
    
    // Navegar a la página de resultados con fechas
    onNavigate('cuadro-maestro-fechas', idProyecto, inicio, fin);
  };

  const seleccionarCarpeta = async () => {
    if (window.electron && window.electron.selectFolder) {
      try {
        const result = await window.electron.selectFolder();
        if (!result.canceled && result.filePaths && result.filePaths.length > 0) {
          setExportPath(result.filePaths[0]);
        }
      } catch (error) {
        console.error('Error al seleccionar carpeta:', error);
        alert('Error al abrir el selector de carpetas');
      }
    } else {
      const input = document.createElement('input');
      input.type = 'file';
      input.setAttribute('webkitdirectory', '');
      input.setAttribute('directory', '');
      input.onchange = (e: any) => {
        const files = e.target.files;
        if (files && files.length > 0) {
          const filePath = files[0].path;
          if (filePath) {
            const folderPath = filePath.substring(0, filePath.lastIndexOf('\\') !== -1 
              ? filePath.lastIndexOf('\\') 
              : filePath.lastIndexOf('/'));
            setExportPath(folderPath);
          } else {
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
      const response = await exportarCuadroMaestroProyectoExcel(idProyecto, exportPath, exportFileName);
      
      if (response.status === 'success') {
        alert(`Archivo exportado exitosamente`);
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

  const formatNumber = (num: number): string => {
    return num.toLocaleString('es-CO');
  };

  const getClasificacionClass = (clasificacion: string): string => {
    switch (clasificacion) {
      case 'A1': return 'clasificacion-a1';
      case 'A': return 'clasificacion-a2';
      case 'B': return 'clasificacion-b';
      case 'C': return 'clasificacion-c';
      default: return 'clasificacion-default';
    }
  };

  if (loading) {
    return (
      <div className="cuadro-maestro-container">
        <div className="container">
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando cuadro maestro del proyecto...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="cuadro-maestro-container">
        <div className="container">
          <div className="error-container">
            <h2>Error</h2>
            <p>{error || 'No se encontraron datos'}</p>
            <button onClick={cargarCuadroMaestroProyecto} className="btn-retry">
              Reintentar
            </button>
            <button onClick={() => onNavigate('cuadro-maestro')} className="btn-home">
              Volver a Proyectos
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="cuadro-maestro-container">
      <div className="container">
        <div className="page-header">
          <button onClick={() => onNavigate('cuadro-maestro')} className="btn-back">
            ← Volver a Proyectos
          </button>
          <h1>{data.nombre_proyecto}</h1>
          {puedeActualizar && (
            <button onClick={() => setShowExportDialog(true)} className="btn-export" data-tour="exportar-excel-btn">
              <img 
                src="./Excel.png" 
                alt="Excel Icon" 
                style={{ width: '15%', height: '15%', verticalAlign: 'middle', marginRight: '5%' }} 
              />
              Exportar a Excel
            </button>
          )}
        </div>

        {/* Filtro de fechas */}
        <div className="filtro-fechas-card" data-tour="filtro-fechas-card">
          <h3>Filtrar por rango de años</h3>
          <div className="filtro-fechas-container">
            <div className="filtro-grupo">
              <label>Año de inicio *</label>
              <input
                type="number"
                className="filtro-input"
                placeholder="Ej: 2020"
                value={anioInicio}
                onChange={(e) => setAnioInicio(e.target.value)}
                min="1950"
                max={new Date().getFullYear() + 10}
                data-tour="anio-inicio-input"
              />
            </div>
            <div className="filtro-grupo">
              <label>Año de fin</label>
              <input
                type="number"
                className="filtro-input"
                placeholder="Ej: 2024"
                value={anioFin}
                onChange={(e) => setAnioFin(e.target.value)}
                min="1950"
                max={new Date().getFullYear() + 10}
              />
            </div>
            <div className="filtro-boton">
              <button onClick={handleConsultarFechas} className="btn-consultar" data-tour="consultar-fechas-btn">
                <img 
                  src="./Consultar.png" 
                  alt="Consultar"
                  style={{ width: '25px', height: '25px', objectFit: 'contain', marginRight: '6px', verticalAlign: 'middle' }}
                />  
                Consultar por rango
              </button>
            </div>
          </div>
          <small className="filtro-nota">* El año de inicio es obligatorio. Si no ingresa año de fin, se tomará el año actual.</small>
        </div>

        <div className="summary-card">
          <div className="summary-item">
            <span className="summary-label">Total Grupos:</span>
            <span className="summary-value">{data.total_grupos}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Total Productos:</span>
            <span className="summary-value">{formatNumber(data.totales?.total_productos ?? 0)}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Fecha de Consulta:</span>
            <span className="summary-value">{new Date().toLocaleDateString('es-CO')}</span>
          </div>
        </div>

        {showExportDialog && (
          <div className="modal-overlay" onClick={() => setShowExportDialog(false)}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
              <h3>Exportar Cuadro Maestro</h3>
              <div className="form-group">
                <label>Carpeta de destino:</label>
                <div className="folder-selector">
                  <input type="text" value={exportPath} onChange={(e) => setExportPath(e.target.value)} placeholder="Seleccione una carpeta" readOnly />
                  <button type="button" onClick={seleccionarCarpeta}>📁 Examinar</button>
                </div>
              </div>
              <div className="form-group">
                <label>Nombre del archivo:</label>
                <input type="text" value={exportFileName} onChange={(e) => setExportFileName(e.target.value)} placeholder="Nombre del archivo (sin extensión)" />
                <small>.xlsx</small>
              </div>
              <div className="modal-buttons">
                <button onClick={() => setShowExportDialog(false)} className="btn-cancel" disabled={exporting}>Cancelar</button>
                <button onClick={handleExportarExcel} className="btn-confirm" disabled={exporting}>
                  {exporting ? 'Exportando...' : 'Exportar'}
                </button>
              </div>
            </div>
          </div>
        )}

        <div className="table-container" data-tour="table-container">
          <table className="cuadro-maestro-table">
            <thead>
              <tr>
                <th>NOMBRE DEL GRUPO DE INVESTIGACIÓN</th>
                <th>CÓDIGO DEL GRUPO (MINCIENCIAS)</th>
                <th>CLASIFICACIÓN EN MINCIENCIAS</th>
                <th>NÚMERO DE PROYECTOS CON RECURSOS EN ESPECIE</th>
                <th>NÚMERO DE ARTICULOS EN REVISTAS INDEXADAS NACIONALES</th>
                <th>NÚMERO DE ARTICULOS EN REVISTAS INDEXADAS INTERNACIONALES</th>
                <th>NÚMERO DE LIBROS O CAPITULOS DE LIBROS DE INVESTIGACION</th>
                <th>NÚMERO DE PATENTES, DISEÑOS INDUSTRIALES O REGISTROS DE SOFTWARE</th>
                <th>NÚMERO DE PRODUCTOS DE INVESTIGACIÓN TOTALES</th>
              </tr>
            </thead>
            <tbody>
              {data.grupos.map((grupo, index) => (
                <tr key={index}>
                  <td className="group-name">{grupo.nombre_grupo}</td>
                  <td>{grupo.cod_minciencias}</td>
                  <td><span className={`clasificacion-badge ${getClasificacionClass(grupo.clasificacion)}`}>{grupo.clasificacion}</span></td>
                  <td className="number-cell">{formatNumber(grupo.num_proyectos_recursos_especie)}</td>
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
                <td colSpan={3}><strong>TOTALES DEL PROYECTO</strong></td>
                <td className="number-cell"><strong>0</strong></td>
                <td className="number-cell"><strong>{formatNumber(data.totales?.articulos_nacionales ?? 0)}</strong></td>
                <td className="number-cell"><strong>{formatNumber(data.totales?.articulos_internacionales ?? 0)}</strong></td>
                <td className="number-cell"><strong>{formatNumber(data.totales?.libros_capitulos ?? 0)}</strong></td>
                <td className="number-cell"><strong>{formatNumber(data.totales?.software ?? 0)}</strong></td>
                <td className="number-cell total-cell"><strong>{formatNumber(data.totales?.total_productos ?? 0)}</strong></td>
              </tr>
            </tfoot>
          </table>
        </div>
      </div>
    </div>
  );
};

export default CuadroMaestroProyecto;