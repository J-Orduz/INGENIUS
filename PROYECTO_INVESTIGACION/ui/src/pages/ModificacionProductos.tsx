import React, { useState, useRef } from 'react';
import { actualizarProductosPorUrl } from '../services/api';
import '../styles/ModificacionProductos.css';

interface ModificacionProductosProps {
  onNavigate: (page: string) => void;
}

const ModificacionProductos: React.FC<ModificacionProductosProps> = ({ onNavigate }) => {
  const [urls, setUrls] = useState<string[]>(['']);
  const [loading, setLoading] = useState(false);
  const [resultados, setResultados] = useState<any>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const agregarUrl = () => {
    setUrls([...urls, '']);
  };

  const eliminarUrl = (index: number) => {
    const nuevasUrls = urls.filter((_, i) => i !== index);
    setUrls(nuevasUrls);
  };

  const actualizarUrl = (index: number, valor: string) => {
    const nuevasUrls = [...urls];
    nuevasUrls[index] = valor;
    setUrls(nuevasUrls);
  };

  // Función para leer el archivo .txt y extraer las URLs
  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    
    reader.onload = (e) => {
      const content = e.target?.result as string;
      // Dividir por líneas y filtrar líneas vacías
      const lines = content.split(/\r?\n/).filter(line => line.trim() !== '');
      
      // Filtrar solo las líneas que parecen URLs (contienen http o https)
      const urlsFromFile = lines.filter(line => 
        line.trim().startsWith('http://') || line.trim().startsWith('https://')
      );
      
      if (urlsFromFile.length === 0) {
        alert('No se encontraron URLs válidas en el archivo');
        return;
      }
      
      // Reemplazar las URLs actuales con las del archivo
      setUrls(urlsFromFile);
      
      // Limpiar el input file para poder cargar el mismo archivo nuevamente
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    };
    
    reader.onerror = () => {
      alert('Error al leer el archivo');
    };
    
    reader.readAsText(file, 'UTF-8');
  };

  const handleSubmit = async () => {
    const urlsValidas = urls.filter(u => u.trim() !== '');
    if (urlsValidas.length === 0) {
      alert('Ingrese al menos una URL de GrupLAC');
      return;
    }
    
    setLoading(true);
    try {
      const response = await actualizarProductosPorUrl(urlsValidas);
      setResultados(response);
    } catch (error) {
      console.error('Error:', error);
      alert('Error al actualizar productos');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modificacion-productos-container">
      <div className="container">
        <div className="page-header">
          <button onClick={() => onNavigate('actualiza')} className="btn-back">
            ← Volver a Actualización
          </button>
          <h1>Actualización de Productos desde GrupLAC</h1>
        </div>
        
        {/* Sección para subir archivo */}
        <div className="file-upload-container" data-tour="file-upload-container">
          <label className="file-upload-label">
            <img 
                src="./CargarArchivo.png" 
                alt="Cargar Archivo"
                style={{ width: '30px', height: '30px', objectFit: 'contain', marginRight: '6px', verticalAlign: 'middle' }}
              /> 
            Cargar archivo .txt con URLs
            <input
              type="file"
              ref={fileInputRef}
              accept=".txt"
              onChange={handleFileUpload}
              className="file-upload-input"
            />
          </label>
          <p className="file-upload-hint">
            El archivo debe contener una URL por línea (formato: https://scienti.minciencias.gov.co/gruplac/...)
          </p>
        </div>

        <div className="urls-input-container">
          <label>URLs de GrupLAC:</label>
          {urls.map((url, index) => (
            <div key={index} className="url-input-row" data-tour="url-input-row">
              <input
                type="text"
                value={url}
                onChange={(e) => actualizarUrl(index, e.target.value)}
                placeholder="https://scienti.minciencias.gov.co/gruplac/jsp/visualiza/visualizagr.jsp?nro=..."
                className="url-input"
              />
              <button onClick={() => eliminarUrl(index)} className="btn-eliminar-url" data-tour="btn-eliminar-url">
                ✕
              </button>
            </div>
          ))}
          <button onClick={agregarUrl} className="btn-agregar-url" data-tour="btn-agregar-url">
            + Agregar otra URL
          </button>
        </div>
        
        <button onClick={handleSubmit} disabled={loading} className="btn-actualizar" data-tour="btn-actualizar">
          {loading ? 'Actualizando...' : 'Actualizar Productos'}
        </button>

        {loading && (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Actualizando productos desde GrupLAC...</p>
            <p className="loading-nota">Este proceso puede tomar varios minutos</p>
          </div>
        )}
        
        {resultados && resultados.data && (
          <div className="resultados-container">
            <h2>Resultados de la actualización</h2>
            {resultados.data.map((res: any, idx: number) => (
              <div key={idx} className="resultado-card">
                <h3>{res.nombre_grupo || 'Grupo desconocido'}</h3>
                
                {res.error ? (
                  <div className="resultado-error">
                    <p>❌ Error: {res.error}</p>
                  </div>
                ) : res.error_bd ? (
                  <div className="resultado-error">
                    <p>❌ No se pudo guardar el grupo en la BD: {res.error_bd}</p>
                    <p>📌 No se creó ni actualizó ningún grupo; revise el mensaje e intente de nuevo.</p>
                  </div>
                ) : (
                  <>
                    {res.existia ? (
                      <div className="resultado-existente">
                        <p>✅ Grupo existente</p>
                        {res.total_nuevos && res.total_nuevos > 0 ? (
                          <>
                            <p>📊 Se agregaron {res.total_nuevos} nuevos productos</p>
                            {res.nuevos_productos && (
                              <div className="detalle-productos">
                                <p className="detalle-titulo">Desglose:</p>
                                <ul>
                                  {res.nuevos_productos.articulos > 0 && <li>📄 Artículos: {res.nuevos_productos.articulos}</li>}
                                  {res.nuevos_productos.libros > 0 && <li>📚 Libros: {res.nuevos_productos.libros}</li>}
                                  {res.nuevos_productos.capitulos > 0 && <li>📖 Capítulos: {res.nuevos_productos.capitulos}</li>}
                                  {res.nuevos_productos.software > 0 && <li>💻 Software: {res.nuevos_productos.software}</li>}
                                  {res.nuevos_productos.prototipos > 0 && <li>🔧 Prototipos: {res.nuevos_productos.prototipos}</li>}
                                  {res.nuevos_productos.trabajos_dirigidos > 0 && <li>🎓 Trabajos dirigidos: {res.nuevos_productos.trabajos_dirigidos}</li>}
                                  {res.nuevos_productos.eventos_cientificos > 0 && <li>🎤 Eventos: {res.nuevos_productos.eventos_cientificos}</li>}
                                </ul>
                              </div>
                            )}
                          </>
                        ) : (
                          <p>📌 El grupo ya estaba al día, no se agregaron nuevos productos</p>
                        )}
                      </div>
                    ) : (
                      <div className="resultado-nuevo">
                        <p>🎉 Nuevo grupo creado exitosamente</p>
                        {res.total_nuevos && res.total_nuevos > 0 && (
                          <p>📊 Se agregaron {res.total_nuevos} productos iniciales</p>
                        )}
                      </div>
                    )}
                  </>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ModificacionProductos;