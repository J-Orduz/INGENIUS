import React, { useState } from 'react';
import type { FiltrosProductividad, FiltrosEstadisticasProyecto } from '../services/api';
import { useAuth } from '../auth/AuthContext';

interface BotonExportarProps {
  filtros: FiltrosProductividad | FiltrosEstadisticasProyecto;
  onExport: (ruta: string, nombre: string) => Promise<void>;
}

const BotonExportar: React.FC<BotonExportarProps> = ({ filtros:_filtros, onExport }) => {
  const { puedeActualizar } = useAuth();
  const [showDialog, setShowDialog] = useState(false);
  const [exportPath, setExportPath] = useState('');
  const [exportFileName, setExportFileName] = useState('');
  const [exporting, setExporting] = useState(false);

  // La exportación a Excel es exclusiva de Admin/SuperAdmin (el backend
  // también la protege); para el resto no se muestra el botón.
  if (!puedeActualizar) return null;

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
          }
        }
      };
      input.click();
    }
  };

  const handleExport = async () => {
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
      console.log('Exportando a:', exportPath, exportFileName);
      const result = await onExport(exportPath, exportFileName);
      console.log('Resultado de exportación:', result);
      
      setShowDialog(false);
      alert('Archivo exportado exitosamente');
    } catch (error) {
      console.error('Error exportando - Detalle:', error);
      // Mostrar el mensaje de error real
      alert(`Error al exportar el archivo: ${error instanceof Error ? error.message : 'Error desconocido'}`);
    } finally {
      setExporting(false);
    }
  };

  return (
    <>
      <button onClick={() => setShowDialog(true)} className="btn-exportar-excel" data-tour="exportar-excel-btn">
        <img 
          src="./Excel.png" 
          alt="Excel Icon" 
          style={{ width: '15%', height: '15%', verticalAlign: 'middle', marginRight: '5%' }} 
        />
        Exportar a Excel
      </button>
      
      {showDialog && (
        <div className="modal-overlay" onClick={() => setShowDialog(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h3>Exportar Resultados</h3>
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
                <button type="button" onClick={seleccionarCarpeta}>📁 Examinar</button>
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
              <button onClick={() => setShowDialog(false)} className="btn-cancel" disabled={exporting}>
                Cancelar
              </button>
              <button onClick={handleExport} className="btn-confirm" disabled={exporting}>
                {exporting ? 'Exportando...' : 'Exportar'}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default BotonExportar;