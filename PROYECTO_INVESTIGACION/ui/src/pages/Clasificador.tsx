import React, { useState } from 'react';
import { obtenerInfoRevistaPorISSN, type RevistaInfo } from '../services/api';
import '../styles/Clasificador.css';

interface ClasificadorProps {
  onNavigate: (page: string) => void;
}

const Clasificador: React.FC<ClasificadorProps> = ({ onNavigate }) => {
  const [issn, setIssn] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [revistaInfo, setRevistaInfo] = useState<RevistaInfo | null>(null);

  const handleBuscar = async () => {
    // Validar que el ISSN no esté vacío
    if (!issn.trim()) {
      setError('Por favor ingrese un ISSN');
      return;
    }

    // Limpiar el ISSN para validar formato
    const issnLimpio = issn.replace(/-/g, '').replace(/\s/g, '');
    
    // Validar formato de ISSN (8 caracteres, últimos puede ser X)
    if (!/^\d{7}[\dX]$/i.test(issnLimpio)) {
      setError('Formato de ISSN inválido. Debe tener 8 caracteres (ej: 0123-4567 o 01234567)');
      return;
    }

    setLoading(true);
    setError(null);
    setRevistaInfo(null);

    try {
      const response = await obtenerInfoRevistaPorISSN(issn);
      
      if (response.status === 'success' && response.data) {
        setRevistaInfo(response.data);
      } else {
        setError('No se encontró información para este ISSN');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error al consultar el ISSN');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleBuscar();
    }
  };

  const handleLimpiar = () => {
    setIssn('');
    setRevistaInfo(null);
    setError(null);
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

  const getTipoClass = (tipo: string): string => {
    return tipo === 'Nacional' ? 'tipo-nacional' : 'tipo-internacional';
  };

  return (
    <div className="clasificador-container">
      <div className="container">
        {/* Encabezado */}
        <div className="page-header">
          <button onClick={() => onNavigate('home')} className="btn-back">
            ← Volver al Inicio
          </button>
          <h1>Clasificador de Revistas por ISSN</h1>
        </div>

        {/* Descripción */}
        <div className="descripcion-card">
          <p>
            Ingrese el ISSN de una revista científica para obtener su clasificación según Publindex - Minciencias.
            El ISSN puede ingresarse con o sin guiones (ej: 0123-4567 o 01234567).
          </p>
        </div>

        {/* Buscador */}
        <div className="buscador-card">
          <div className="buscador-container">
            <div className="input-group">
              <label htmlFor="issn">ISSN de la revista:</label>
              <div className="input-wrapper">
                <span className="input-icon"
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
                  id="issn"
                  type="text"
                  className="issn-input"
                  placeholder="Ej: 1900-3102"
                  value={issn}
                  onChange={(e) => setIssn(e.target.value)}
                  onKeyPress={handleKeyPress}
                  autoComplete="off"
                  data-tour="issn-input"
                />
                {issn && (
                  <button className="input-clear" onClick={handleLimpiar}>
                    ✕
                  </button>
                )}
              </div>
              <small>Formato: 8 caracteres (números y/o X mayúscula)</small>
            </div>
            <div className="button-group">
              <button 
                onClick={handleBuscar} 
                className="btn-buscar"
                disabled={loading}
                data-tour="btn-buscar"
              >
                {loading ? 'Buscando...' : 'Consultar ISSN'}
              </button>
              <button onClick={handleLimpiar} className="btn-limpiar">
                Limpiar
              </button>
            </div>
          </div>
        </div>

        {/* Estado de carga */}
        {loading && (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Consultando información del ISSN...</p>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="error-card">
            <div className="error-icon">⚠️</div>
            <div className="error-content">
              <h3>Error</h3>
              <p>{error}</p>
            </div>
          </div>
        )}

        {/* Resultados */}
        {revistaInfo && !loading && (
          <div className="resultados-card" data-tour="resultados-header">
            <div className="resultados-header">
              <h2>Información de la Revista</h2>
              <span className={`tipo-badge ${getTipoClass(revistaInfo.tipo)}`}>
                {revistaInfo.tipo}
              </span>
            </div>

            <div className="info-grid">
              <div className="info-item full-width">
                <span className="info-label">📖 Nombre de la revista:</span>
                <span className="info-value revista-nombre">{revistaInfo.nombre}</span>
              </div>

              <div className="info-item">
                <span className="info-label">🏷️ Clasificación Minciencias:</span>
                <span className={`clasificacion-badge-large ${getClasificacionClass(revistaInfo.clasificacion)}`}>
                  {revistaInfo.clasificacion}
                </span>
              </div>

              <div className="info-item">
                <span className="info-label">🌐 Tipo de revista:</span>
                <span className={`tipo-value ${getTipoClass(revistaInfo.tipo)}`}>
                  {revistaInfo.tipo}
                </span>
              </div>

              {revistaInfo.tipo === 'Nacional' && revistaInfo.anio_vigencia && (
                <div className="info-item">
                  <span className="info-label">📅 Año de vigencia:</span>
                  <span className="info-value">{revistaInfo.anio_vigencia}</span>
                </div>
              )}

              {revistaInfo.tipo === 'Internacional' && revistaInfo.fecha_vigencia && (
                <div className="info-item full-width">
                  <span className="info-label">📅 Período de vigencia:</span>
                  <span className="info-value">{revistaInfo.fecha_vigencia}</span>
                </div>
              )}

              <div className="info-item">
                <span className="info-label">🔢 ISSN consultado:</span>
                <span className="info-value issn-value">{issn}</span>
              </div>
            </div>

            <div className="resultados-footer">
              <p className="nota">
                * La clasificación corresponde a la categorización vigente según los parámetros de Minciencias.
              </p>
            </div>
          </div>
        )}

        {/* Ejemplos de uso */}
        <div className="ejemplos-card">
          <h3>
            <span 
              style={{ 
                display: 'inline-block',
                width: '50px',
                height: '50px',
                backgroundImage: 'url(./EjemploISSN.png)',
                backgroundSize: 'contain',
                backgroundRepeat: 'no-repeat',
                backgroundPosition: 'center',
                verticalAlign: 'middle',
                marginRight: '3px'
              }}
            /> 
            Ejemplos de ISSN válidos
          </h3>
          <div className="ejemplos-grid">
            <div className="ejemplo-item" onClick={() => setIssn('2169-3536')}>
              <code>2169-3536</code>
              <span className="ejemplo-demo">→ Haga clic para probar</span>
            </div>
            <div className="ejemplo-item" onClick={() => setIssn('1900-3102')}>
              <code>1900-3102</code>
              <span className="ejemplo-demo">→ Haga clic para probar</span>
            </div>
            <div className="ejemplo-item" onClick={() => setIssn('2323-0134')}>
              <code>2323-0134</code>
              <span className="ejemplo-demo">→ Haga clic para probar</span>
            </div>
          </div>
          <small className="ejemplos-nota">
            * Los ejemplos son solo demostrativos. Los resultados dependen de los datos disponibles en la base de datos.
          </small>
        </div>
      </div>
    </div>
  );
};

export default Clasificador;