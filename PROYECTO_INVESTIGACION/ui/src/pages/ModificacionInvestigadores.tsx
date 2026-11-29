import React, { useState, useEffect } from 'react';
import { obtenerInvestigadores, crearInvestigador, actualizarInvestigador, eliminarInvestigador } from '../services/api';
import type { Investigador } from '../services/api';
import '../styles/ModificacionInvestigadores.css';

interface ModificacionInvestigadoresProps {
  onNavigate: (page: string) => void;
}

const ModificacionInvestigadores: React.FC<ModificacionInvestigadoresProps> = ({ onNavigate }) => {
  const [investigadores, setInvestigadores] = useState<Investigador[]>([]);
  const [filteredInvestigadores, setFilteredInvestigadores] = useState<Investigador[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const [selectedInvestigador, setSelectedInvestigador] = useState<Investigador | null>(null);
  const [isCreating, setIsCreating] = useState(false);
  const [nombre, setNombre] = useState('');
  const [linkCvlac, setLinkCvlac] = useState('');
  const [linkGoogleScholar, setLinkGoogleScholar] = useState('');
  const [linkOrcid, setLinkOrcid] = useState('');
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const [showValidationModal, setShowValidationModal] = useState(false);
  const [validationMessage, setValidationMessage] = useState('');

  useEffect(() => {
    cargarDatos();
  }, []);

  useEffect(() => {
    if (searchTerm.trim() === '') {
      setFilteredInvestigadores(investigadores);
    } else {
      const filtered = investigadores.filter(i =>
        i.nombre.toLowerCase().includes(searchTerm.toLowerCase()) ||
        (i.link_cvlac && i.link_cvlac.toLowerCase().includes(searchTerm.toLowerCase()))
      );
      setFilteredInvestigadores(filtered);
    }
  }, [searchTerm, investigadores]);

  const cargarDatos = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await obtenerInvestigadores();
      if (res.status === 'success' && res.data) {
        setInvestigadores(res.data);
        setFilteredInvestigadores(res.data);
      }
    } catch (err) {
      setError('Error al cargar los investigadores. ¿El servidor FastAPI está corriendo?');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectInvestigador = (investigador: Investigador) => {
    setSelectedInvestigador(investigador);
    window.scrollTo(0, 0);
    setIsCreating(false);
    setNombre(investigador.nombre);
    setLinkCvlac(investigador.link_cvlac || '');
    setLinkGoogleScholar(investigador.link_google_scholar || '');
    setLinkOrcid(investigador.link_orcid || '');
    setSaveMessage(null);
    setShowDeleteConfirm(false);
  };

  const handleCreate = () => {
    setSelectedInvestigador(null);
    window.scrollTo(0, 0);
    setIsCreating(true);
    setNombre('');
    setLinkCvlac('');
    setLinkGoogleScholar('');
    setLinkOrcid('');
    setSaveMessage(null);
    setShowDeleteConfirm(false);
  };

  const handleCancel = () => {
    setSelectedInvestigador(null);
    window.scrollTo(0, 0);
    setIsCreating(false);
    setNombre('');
    setLinkCvlac('');
    setLinkGoogleScholar('');
    setLinkOrcid('');
    setSaveMessage(null);
    setShowDeleteConfirm(false);
  };

  const handleSubmit = async () => {
    if (!nombre.trim()) {
      setValidationMessage('El nombre del investigador es obligatorio');
      setShowValidationModal(true);
      return;
    }

    setSaving(true);
    setSaveMessage(null);

    try {
      const linkValue = linkCvlac.trim() || null;
      const scholarValue = linkGoogleScholar.trim() || null;
      const orcidValue = linkOrcid.trim() || null;
      if (isCreating) {
        await crearInvestigador(nombre.trim(), linkValue, scholarValue, orcidValue);
        setSaveMessage({ type: 'success', text: 'Investigador creado exitosamente' });
        setIsCreating(false);
        setNombre('');
        setLinkCvlac('');
        setLinkGoogleScholar('');
        setLinkOrcid('');
      } else if (selectedInvestigador) {
        await actualizarInvestigador(selectedInvestigador.id_investigador, nombre.trim(), linkValue, scholarValue, orcidValue);
        setSaveMessage({ type: 'success', text: 'Investigador actualizado exitosamente' });
        setSelectedInvestigador(null);
        setNombre('');
        setLinkCvlac('');
        setLinkGoogleScholar('');
        setLinkOrcid('');
      }
      await cargarDatos();
    } catch (err: any) {
      const msg = err?.message || 'Error al guardar el investigador';
      setSaveMessage({ type: 'error', text: msg });
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!selectedInvestigador) return;
    setDeleting(true);
    setSaveMessage(null);

    try {
      const res = await eliminarInvestigador(selectedInvestigador.id_investigador);
      setSaveMessage({ type: 'success', text: res.message || 'Investigador eliminado exitosamente' });
      setTimeout(() => {
        handleCancel();
        cargarDatos();
      }, 1500);
    } catch (err: any) {
      let msg = 'Error al eliminar el investigador';
      const detail = err?.detail;
      if (detail?.message) {
        msg = detail.message;
        if (detail.asociaciones) {
          const total = detail.asociaciones.proyectos_investigacion || 0;
          if (total > 0) {
            msg += `. Tiene ${total} proyecto${total !== 1 ? 's' : ''} de investigación asociado${total !== 1 ? 's' : ''}. Desasocie o elimine los proyectos primero.`;
          }
        }
      } else if (err?.message && typeof err.message === 'string') {
        msg = err.message;
      }
      setSaveMessage({ type: 'error', text: msg });
      console.error(err);
    } finally {
      setDeleting(false);
      setShowDeleteConfirm(false);
    }
  };

  if (loading) {
    return (
      <div className="modificacion-investigadores-container">
        <div className="container">
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando investigadores...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="modificacion-investigadores-container">
        <div className="container">
          <div className="error-container">
            <h2>Error</h2>
            <p>{error}</p>
            <button onClick={cargarDatos} className="btn-retry">Reintentar</button>
            <button onClick={() => onNavigate('actualiza')} className="btn-home">Volver a Actualización</button>
          </div>
        </div>
      </div>
    );
  }

  if (isCreating || selectedInvestigador) {
    return (
      <div className="modificacion-investigadores-container">
        <div className="container">
          <div className="page-header">
            <button onClick={handleCancel} className="btn-back">← Volver a lista de investigadores</button>
            <h1>{isCreating ? 'Crear Investigador' : `Modificar: ${selectedInvestigador?.nombre}`}</h1>
          </div>

          <div className="formulario-card">
            {saveMessage && (
              <div className={`save-message ${saveMessage.type}`}>
                {saveMessage.type === 'success' ? '✅' : '❌'} {saveMessage.text}
              </div>
            )}

            {showDeleteConfirm && selectedInvestigador && (
              <div className="modal-overlay" onClick={() => setShowDeleteConfirm(false)}>
                <div className="modal-content modal-danger" onClick={(e) => e.stopPropagation()}>
                  <div className="modal-icon">⚠️</div>
                  <h3>¿Está seguro de eliminar este investigador?</h3>
                  <p>
                    Investigador: <strong className="grupo-nombre">{selectedInvestigador.nombre}</strong>
                  </p>
                  <p className="modal-warning">Esta acción no se puede deshacer.</p>
                  <div className="modal-buttons">
                    <button onClick={() => setShowDeleteConfirm(false)} className="btn-cancelar-modal" disabled={deleting}>Cancelar</button>
                    <button onClick={handleDelete} className="btn-confirmar-eliminar" disabled={deleting}>
                      {deleting ? 'Eliminando...' : 'Sí, eliminar investigador'}
                    </button>
                  </div>
                </div>
              </div>
            )}

            {showValidationModal && (
              <div className="modal-overlay" onClick={() => setShowValidationModal(false)}>
                <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                  <div className="modal-icon">⚠️</div>
                  <h3>Campo obligatorio</h3>
                  <p>{validationMessage}</p>
                  <div className="modal-buttons">
                    <button onClick={() => setShowValidationModal(false)} className="btn-cancelar-modal">Entendido</button>
                  </div>
                </div>
              </div>
            )}

            <form onSubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
              <div className="form-grid">
                <div className="form-group full-width">
                  <label>Nombre del Investigador *</label>
                  <input
                    type="text"
                    value={nombre}
                    onChange={(e) => setNombre(e.target.value)}
                    placeholder="Ej: Juan Pérez"
                    autoFocus
                    data-tour="nombre-investigador-input"
                  />
                </div>
                <div className="form-group full-width">
                  <label>Link del CvLAC</label>
                  <input
                    type="url"
                    value={linkCvlac}
                    onChange={(e) => setLinkCvlac(e.target.value)}
                    placeholder="Ej: https://scienti.minciencias.gov.co/cvlac/..."
                    data-tour="cvlac-input"
                  />
                </div>
                <div className="form-group full-width">
                  <label>Link de Google Scholar</label>
                  <input
                    type="url"
                    value={linkGoogleScholar}
                    onChange={(e) => setLinkGoogleScholar(e.target.value)}
                    placeholder="Ej: https://scholar.google.com/citations?user=..."
                    data-tour="scholar-input"
                  />
                </div>
                <div className="form-group full-width">
                  <label>Link de ORCID</label>
                  <input
                    type="url"
                    value={linkOrcid}
                    onChange={(e) => setLinkOrcid(e.target.value)}
                    placeholder="Ej: https://orcid.org/0000-0000-0000-0000"
                    data-tour="orcid-input"
                  />
                </div>
              </div>

              <div className="form-buttons">
                {!isCreating && (
                  <button type="button" onClick={() => setShowDeleteConfirm(true)} className="btn-eliminar" disabled={saving || deleting}>
                    <img src="./EliminarGrupo.png" alt="" style={{ width: '18px', height: '18px', marginRight: '6px', verticalAlign: 'middle' }} />
                    Eliminar Investigador
                  </button>
                )}
                <div className="form-buttons-right">
                  <button type="button" onClick={handleCancel} className="btn-cancelar" disabled={saving || deleting}>Cancelar</button>
                  <button type="submit" className="btn-guardar" disabled={saving || deleting} data-tour="btn-guardar-cambios">
                    {saving ? 'Guardando...' : isCreating ? 'Crear Investigador' : 'Guardar Cambios'}
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="modificacion-investigadores-container">
      <div className="container">
        <div className="page-header">
          <button onClick={() => onNavigate('actualiza')} className="btn-back">← Volver a Actualización</button>
          <h1>Modificación de Investigadores</h1>
          <div className="stats-badge">{filteredInvestigadores.length} investigador{filteredInvestigadores.length !== 1 ? 'es' : ''}</div>
        </div>

        <div className="descripcion-card">
          <p>
            Seleccione un investigador para modificar su nombre o link del CvLAC, o elimínelo.
            También puede crear un nuevo investigador usando el botón de "Crear Nuevo Investigador".
          </p>
        </div>

        <div className="search-bar-container">
          <div className="search-input-wrapper">
            <span className="search-icon"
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
              type="text"
              className="search-input"
              placeholder="Buscar por nombre del investigador..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            {searchTerm && (
              <button className="search-clear" onClick={() => setSearchTerm('')}>✕</button>
            )}
          </div>
          <div className="create-button-container">
            <button onClick={handleCreate} className="btn-create" data-tour="btn-crear-nuevo-investigador">
              + Crear Nuevo Investigador
            </button>
          </div>
        </div>

        {filteredInvestigadores.length === 0 ? (
          <div className="no-results">
            <p>No se encontraron investigadores que coincidan con "<strong>{searchTerm}</strong>"</p>
            <button onClick={() => setSearchTerm('')} className="btn-clear-search">Limpiar búsqueda</button>
          </div>
        ) : (
          <div className="investigadores-grid">
            {filteredInvestigadores.map((investigador) => (
              <div key={investigador.id_investigador} className="investigador-card" onClick={() => handleSelectInvestigador(investigador)}>
                <div className="card-header-simple">
                  <h3>{investigador.nombre}</h3>
                </div>
                <div className="card-content-simple">
                  <p><strong>Nombre:</strong> {investigador.nombre}</p>
                  {investigador.link_cvlac ? (
                    <p><strong>CvLAC:</strong> <a href={investigador.link_cvlac} target="_blank" rel="noopener noreferrer" onClick={(e) => e.stopPropagation()}>{investigador.link_cvlac}</a></p>
                  ) : (
                    <p className="sin-link"><strong>CvLAC:</strong> Sin link asignado</p>
                  )}
                  {investigador.link_google_scholar ? (
                    <p><strong>Google Scholar:</strong> <a href={investigador.link_google_scholar} target="_blank" rel="noopener noreferrer" onClick={(e) => e.stopPropagation()}>{investigador.link_google_scholar}</a></p>
                  ) : (
                    <p className="sin-link"><strong>Google Scholar:</strong> Sin link asignado</p>
                  )}
                  {investigador.link_orcid ? (
                    <p><strong>ORCID:</strong> <a href={investigador.link_orcid} target="_blank" rel="noopener noreferrer" onClick={(e) => e.stopPropagation()}>{investigador.link_orcid}</a></p>
                  ) : (
                    <p className="sin-link"><strong>ORCID:</strong> Sin link asignado</p>
                  )}
                </div>
                <div className="card-footer-simple">
                  <button className="btn-ver-detalles">Modificar Investigador →</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ModificacionInvestigadores;
