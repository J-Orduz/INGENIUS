import React, { useState, useEffect } from 'react';
import { obtenerSemilleros, crearSemillero, actualizarSemillero, eliminarSemillero, obtenerGrupos } from '../services/api';
import type { Semillero, Grupo } from '../services/api';
import DatalistInput from '../components/DatalistInput';
import '../styles/ModificacionSemilleros.css';

interface ModificacionSemillerosProps {
  onNavigate: (page: string) => void;
}

const ModificacionSemilleros: React.FC<ModificacionSemillerosProps> = ({ onNavigate }) => {
  const [semilleros, setSemilleros] = useState<Semillero[]>([]);
  const [filteredSemilleros, setFilteredSemilleros] = useState<Semillero[]>([]);
  const [grupos, setGrupos] = useState<Grupo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const [selectedSemillero, setSelectedSemillero] = useState<Semillero | null>(null);
  const [isCreating, setIsCreating] = useState(false);
  const [nombreSemillero, setNombreSemillero] = useState('');
  const [nombreGrupo, setNombreGrupo] = useState('');
  const [selectedGrupoId, setSelectedGrupoId] = useState<number | null>(null);
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const [showValidationModal, setShowValidationModal] = useState(false);
  const [validationMessage, setValidationMessage] = useState('');

  useEffect(() => {
    cargarDatos();
  }, []);

  useEffect(() => {
    if (searchTerm.trim() === '') {
      setFilteredSemilleros(semilleros);
    } else {
      const filtered = semilleros.filter(s =>
        s.nombre_semillero.toLowerCase().includes(searchTerm.toLowerCase()) ||
        (s.nombre_grupo && s.nombre_grupo.toLowerCase().includes(searchTerm.toLowerCase()))
      );
      setFilteredSemilleros(filtered);
    }
  }, [searchTerm, semilleros]);

  useEffect(() => {
    if (nombreGrupo === '') {
      setSelectedGrupoId(null);
    } else {
      const found = grupos.find(g => g.nombre_grupo === nombreGrupo);
      setSelectedGrupoId(found ? found.id_grupo : null);
    }
  }, [nombreGrupo, grupos]);

  const cargarDatos = async () => {
    setLoading(true);
    setError(null);
    try {
      const [semRes, grpRes] = await Promise.all([
        obtenerSemilleros(),
        obtenerGrupos()
      ]);
      if (semRes.status === 'success' && semRes.data) {
        setSemilleros(semRes.data);
        setFilteredSemilleros(semRes.data);
      }
      if (grpRes.status === 'success' && grpRes.data) {
        setGrupos(grpRes.data);
      }
    } catch (err) {
      setError('Error al cargar los semilleros. ¿El servidor FastAPI está corriendo?');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectSemillero = (semillero: Semillero) => {
    setSelectedSemillero(semillero);
    window.scrollTo(0, 0);
    setIsCreating(false);
    setNombreSemillero(semillero.nombre_semillero);
    setNombreGrupo(semillero.nombre_grupo || '');
    setSelectedGrupoId(semillero.grupo_id);
    setSaveMessage(null);
    setShowDeleteConfirm(false);
  };

  const handleCreate = () => {
    setSelectedSemillero(null);
    window.scrollTo(0, 0);
    setIsCreating(true);
    setNombreSemillero('');
    setNombreGrupo('');
    setSelectedGrupoId(null);
    setSaveMessage(null);
    setShowDeleteConfirm(false);
  };

  const handleCancel = () => {
    setSelectedSemillero(null);
    window.scrollTo(0, 0);
    setIsCreating(false);
    setNombreSemillero('');
    setNombreGrupo('');
    setSelectedGrupoId(null);
    setSaveMessage(null);
    setShowDeleteConfirm(false);
  };

  const handleSubmit = async () => {
    if (!nombreSemillero.trim()) {
      setValidationMessage('El nombre del semillero es obligatorio');
      setShowValidationModal(true);
      return;
    }

    setSaving(true);
    setSaveMessage(null);

    try {
      if (isCreating) {
        await crearSemillero(nombreSemillero.trim(), selectedGrupoId);
        setSaveMessage({ type: 'success', text: 'Semillero creado exitosamente' });
        setIsCreating(false);
        setNombreSemillero('');
        setNombreGrupo('');
        setSelectedGrupoId(null);
      } else if (selectedSemillero) {
        await actualizarSemillero(selectedSemillero.id_semillero, nombreSemillero.trim(), selectedGrupoId);
        setSaveMessage({ type: 'success', text: 'Semillero actualizado exitosamente' });
        setSelectedSemillero(null);
        setNombreSemillero('');
        setNombreGrupo('');
        setSelectedGrupoId(null);
      }
      await cargarDatos();
    } catch (err: any) {
      const msg = err?.message || 'Error al guardar el semillero';
      setSaveMessage({ type: 'error', text: msg });
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!selectedSemillero) return;
    setDeleting(true);
    setSaveMessage(null);

    try {
      const res = await eliminarSemillero(selectedSemillero.id_semillero);
      setSaveMessage({ type: 'success', text: res.message || 'Semillero eliminado exitosamente' });
      setTimeout(() => {
        handleCancel();
        cargarDatos();
      }, 1500);
    } catch (err: any) {
      let msg = 'Error al eliminar el semillero';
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

  const gruposOptions = grupos.map(g => ({
    value: g.nombre_grupo,
    label: g.nombre_grupo
  }));

  if (loading) {
    return (
      <div className="modificacion-semilleros-container">
        <div className="container">
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando semilleros...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="modificacion-semilleros-container">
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

  if (isCreating || selectedSemillero) {
    return (
      <div className="modificacion-semilleros-container">
        <div className="container">
          <div className="page-header">
            <button onClick={handleCancel} className="btn-back">← Volver a lista de semilleros</button>
            <h1>{isCreating ? 'Crear Semillero' : `Modificar: ${selectedSemillero?.nombre_semillero}`}</h1>
          </div>

          <div className="formulario-card">
            {saveMessage && (
              <div className={`save-message ${saveMessage.type}`}>
                {saveMessage.type === 'success' ? '✅' : '❌'} {saveMessage.text}
              </div>
            )}

            {showDeleteConfirm && selectedSemillero && (
              <div className="modal-overlay" onClick={() => setShowDeleteConfirm(false)}>
                <div className="modal-content modal-danger" onClick={(e) => e.stopPropagation()}>
                  <div className="modal-icon">⚠️</div>
                  <h3>¿Está seguro de eliminar este semillero?</h3>
                  <p>
                    Semillero: <strong className="grupo-nombre">{selectedSemillero.nombre_semillero}</strong>
                  </p>
                  <p className="modal-warning">Esta acción no se puede deshacer.</p>
                  <div className="modal-buttons">
                    <button onClick={() => setShowDeleteConfirm(false)} className="btn-cancelar-modal" disabled={deleting}>Cancelar</button>
                    <button onClick={handleDelete} className="btn-confirmar-eliminar" disabled={deleting}>
                      {deleting ? 'Eliminando...' : 'Sí, eliminar semillero'}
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
                  <label>Nombre del Semillero *</label>
                  <input
                    type="text"
                    value={nombreSemillero}
                    onChange={(e) => setNombreSemillero(e.target.value)}
                    placeholder="Ej: Semillero de Investigación en Software"
                    autoFocus
                    data-tour="nombre-semillero-input"
                  />
                </div>
                <div className="form-group full-width" data-tour="proyecto-semillero-select">
                  <DatalistInput
                    label="Grupo de Investigación"
                    value={nombreGrupo}
                    onChange={setNombreGrupo}
                    options={gruposOptions}
                    placeholder="Escriba para buscar un grupo..."
                  />
                </div>
              </div>

              <div className="form-buttons">
                {!isCreating && (
                  <button type="button" onClick={() => setShowDeleteConfirm(true)} className="btn-eliminar" disabled={saving || deleting}>
                    <img src="./EliminarGrupo.png" alt="" style={{ width: '18px', height: '18px', marginRight: '6px', verticalAlign: 'middle' }} />
                    Eliminar Semillero
                  </button>
                )}
                <div className="form-buttons-right">
                  <button type="button" onClick={handleCancel} className="btn-cancelar" disabled={saving || deleting}>Cancelar</button>
                  <button type="submit" className="btn-guardar" disabled={saving || deleting} data-tour="btn-crear-semillero">
                    {saving ? 'Guardando...' : isCreating ? 'Crear Semillero' : 'Guardar Cambios'}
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
    <div className="modificacion-semilleros-container">
      <div className="container">
        <div className="page-header">
          <button onClick={() => onNavigate('actualiza')} className="btn-back">← Volver a Actualización</button>
          <h1>Modificación de Semilleros</h1>
          <div className="stats-badge">{filteredSemilleros.length} semillero{filteredSemilleros.length !== 1 ? 's' : ''}</div>
        </div>

        <div className="descripcion-card">
          <p>
            Seleccione un semillero para modificar su nombre o grupo de investigación, o elimínelo.
            También puede crear un nuevo semillero usando el botón de "Crear Nuevo Semillero".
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
              placeholder="Buscar por nombre del semillero o grupo..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            {searchTerm && (
              <button className="search-clear" onClick={() => setSearchTerm('')}>✕</button>
            )}
          </div>
          <div className="create-button-container">
            <button onClick={handleCreate} className="btn-create" data-tour="btn-crear-nuevo-semillero">
              + Crear Nuevo Semillero
            </button>
          </div>
        </div>

        {filteredSemilleros.length === 0 ? (
          <div className="no-results">
            <p>No se encontraron semilleros que coincidan con "<strong>{searchTerm}</strong>"</p>
            <button onClick={() => setSearchTerm('')} className="btn-clear-search">Limpiar búsqueda</button>
          </div>
        ) : (
          <div className="semilleros-grid">
            {filteredSemilleros.map((semillero) => (
              <div key={semillero.id_semillero} className="semillero-card" onClick={() => handleSelectSemillero(semillero)}>
                <div className="card-header-simple">
                  <h3>{semillero.nombre_semillero}</h3>
                </div>
                <div className="card-content-simple">
                  <p><strong>Nombre:</strong> {semillero.nombre_semillero}</p>
                  {semillero.nombre_grupo && (
                    <p><strong>Grupo:</strong> {semillero.nombre_grupo}</p>
                  )}
                  {!semillero.nombre_grupo && (
                    <p className="sin-grupo"><strong>Grupo:</strong> Sin grupo asignado</p>
                  )}
                </div>
                <div className="card-footer-simple">
                  <button className="btn-ver-detalles">Modificar Semillero →</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ModificacionSemilleros;
