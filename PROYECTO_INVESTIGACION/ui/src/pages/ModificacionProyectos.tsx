import React, { useState, useEffect, useRef } from 'react';
import { obtenerTodosLosProyectos, crearProyecto, actualizarProyecto, eliminarProyecto, subirImagenProyecto, eliminarImagenProyecto } from '../services/api';
import type { ProyectoCurricular } from '../services/api';
import '../styles/ModificacionProyectos.css';

interface ModificacionProyectosProps {
  onNavigate: (page: string) => void;
}

const ModificacionProyectos: React.FC<ModificacionProyectosProps> = ({ onNavigate }) => {
  const [proyectos, setProyectos] = useState<ProyectoCurricular[]>([]);
  const [filteredProyectos, setFilteredProyectos] = useState<ProyectoCurricular[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const [selectedProyecto, setSelectedProyecto] = useState<ProyectoCurricular | null>(null);
  const [isCreating, setIsCreating] = useState(false);
  const [nombreProyecto, setNombreProyecto] = useState('');
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const [showValidationModal, setShowValidationModal] = useState(false);
  const [validationMessage, setValidationMessage] = useState('');
  const [uploadingImage, setUploadingImage] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    cargarDatos();
  }, []);

  useEffect(() => {
    if (searchTerm.trim() === '') {
      setFilteredProyectos(proyectos);
    } else {
      const filtered = proyectos.filter(p =>
        p.nombre_proyecto.toLowerCase().includes(searchTerm.toLowerCase())
      );
      setFilteredProyectos(filtered);
    }
  }, [searchTerm, proyectos]);

  const cargarDatos = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await obtenerTodosLosProyectos();
      if (res.status === 'success' && res.data) {
        setProyectos(res.data);
        setFilteredProyectos(res.data);
      }
    } catch (err) {
      setError('Error al cargar los proyectos. ¿El servidor FastAPI está corriendo?');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectProyecto = (proyecto: ProyectoCurricular) => {
    setSelectedProyecto(proyecto);
    window.scrollTo(0, 0);
    setIsCreating(false);
    setNombreProyecto(proyecto.nombre_proyecto);
    setSaveMessage(null);
    setShowDeleteConfirm(false);
  };

  const handleUploadImage = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !selectedProyecto) return;

    const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/webp'];
    if (!allowedTypes.includes(file.type)) {
      setSaveMessage({ type: 'error', text: 'Tipo de archivo no permitido. Use PNG, JPG, GIF o WEBP.' });
      return;
    }

    setUploadingImage(true);
    setSaveMessage(null);
    try {
      await subirImagenProyecto(selectedProyecto.id_proyecto, file);
      setSelectedProyecto({ ...selectedProyecto, imagen: `${selectedProyecto.id_proyecto}${file.name.substring(file.name.lastIndexOf('.'))}` });
      setSaveMessage({ type: 'success', text: 'Imagen subida correctamente' });
      await cargarDatos();
    } catch (err: any) {
      setSaveMessage({ type: 'error', text: err?.message || 'Error al subir la imagen' });
    } finally {
      setUploadingImage(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleDeleteImage = async () => {
    if (!selectedProyecto) return;
    setUploadingImage(true);
    setSaveMessage(null);
    try {
      await eliminarImagenProyecto(selectedProyecto.id_proyecto);
      setSelectedProyecto({ ...selectedProyecto, imagen: null });
      setSaveMessage({ type: 'success', text: 'Imagen eliminada correctamente' });
      await cargarDatos();
    } catch (err: any) {
      setSaveMessage({ type: 'error', text: err?.message || 'Error al eliminar la imagen' });
    } finally {
      setUploadingImage(false);
    }
  };

  const handleCreate = () => {
    setSelectedProyecto(null);
    window.scrollTo(0, 0);
    setIsCreating(true);
    setNombreProyecto('');
    setSaveMessage(null);
    setShowDeleteConfirm(false);
  };

  const handleCancel = () => {
    setSelectedProyecto(null);
    setIsCreating(false);
    setNombreProyecto('');
    setSaveMessage(null);
    setShowDeleteConfirm(false);
    window.scrollTo(0, 0);
  };

  const handleSubmit = async () => {
    if (!nombreProyecto.trim()) {
      setValidationMessage('El nombre del proyecto curricular es obligatorio');
      setShowValidationModal(true);
      return;
    }

    setSaving(true);
    setSaveMessage(null);

    try {
      if (isCreating) {
        await crearProyecto(nombreProyecto.trim());
        setSaveMessage({ type: 'success', text: 'Proyecto curricular creado exitosamente' });
        setIsCreating(false);
        setNombreProyecto('');
      } else if (selectedProyecto) {
        await actualizarProyecto(selectedProyecto.id_proyecto, nombreProyecto.trim());
        setSaveMessage({ type: 'success', text: 'Proyecto curricular actualizado exitosamente' });
        setSelectedProyecto(null);
        setNombreProyecto('');
      }
      await cargarDatos();
    } catch (err: any) {
      const msg = err?.message || 'Error al guardar el proyecto curricular';
      setSaveMessage({ type: 'error', text: msg });
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!selectedProyecto) return;
    setDeleting(true);
    setSaveMessage(null);

    try {
      const res = await eliminarProyecto(selectedProyecto.id_proyecto);
      setSaveMessage({ type: 'success', text: res.message || 'Proyecto eliminado exitosamente' });
      setTimeout(() => {
        handleCancel();
        cargarDatos();
      }, 1500);
    } catch (err: any) {
      let msg = 'Error al eliminar el proyecto curricular';
      const detail = err?.detail;
      if (detail?.message) {
        msg = detail.message;
        if (detail.asociaciones) {
          const { grupos_principales, grupos_adicionales } = detail.asociaciones;
          const total = (grupos_principales || 0) + (grupos_adicionales || 0);
          if (total > 0) {
            msg += `. Tiene ${total} grupo${total !== 1 ? 's' : ''} de investigación asociado${total !== 1 ? 's' : ''}. Desasocie o elimine los grupos primero.`;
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
      <div className="modificacion-proyectos-container">
        <div className="container">
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando proyectos curriculares...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="modificacion-proyectos-container">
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

  // Vista de formulario (crear o editar)
  if (isCreating || selectedProyecto) {
    return (
      <div className="modificacion-proyectos-container">
        <div className="container">
          <div className="page-header">
            <button onClick={handleCancel} className="btn-back">← Volver a lista de proyectos</button>
            <h1>{isCreating ? 'Crear Proyecto Curricular' : `Modificar: ${selectedProyecto?.nombre_proyecto}`}</h1>
          </div>

          <div className="formulario-card">
            {saveMessage && (
              <div className={`save-message ${saveMessage.type}`}>
                {saveMessage.type === 'success' ? '✅' : '❌'} {saveMessage.text}
              </div>
            )}

            {showDeleteConfirm && selectedProyecto && (
              <div className="modal-overlay" onClick={() => setShowDeleteConfirm(false)}>
                <div className="modal-content modal-danger" onClick={(e) => e.stopPropagation()}>
                  <div className="modal-icon">⚠️</div>
                  <h3>¿Está seguro de eliminar este proyecto curricular?</h3>
                  <p>
                    Proyecto: <strong className="grupo-nombre">{selectedProyecto.nombre_proyecto}</strong>
                  </p>
                  <p className="modal-warning">Esta acción no se puede deshacer. No se eliminará si tiene grupos asociados.</p>
                  <div className="modal-buttons">
                    <button onClick={() => setShowDeleteConfirm(false)} className="btn-cancelar-modal" disabled={deleting}>Cancelar</button>
                    <button onClick={handleDelete} className="btn-confirmar-eliminar" disabled={deleting}>
                      {deleting ? 'Eliminando...' : 'Sí, eliminar proyecto'}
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
                  <label>Nombre del Proyecto Curricular *</label>
                  <input
                    type="text"
                    value={nombreProyecto}
                    onChange={(e) => setNombreProyecto(e.target.value)}
                    placeholder="Ej: Ingeniería de Sistemas"
                    autoFocus
                    data-tour="nombre-proyecto-input"
                  />
                </div>
              </div>

              {!isCreating && selectedProyecto && (
                <div className="form-group full-width" style={{ marginTop: '16px' }}>
                  <label>Imagen del Proyecto</label>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginTop: '8px' }}>
                    <input
                      type="file"
                      ref={fileInputRef}
                      accept="image/png,image/jpeg,image/jpg,image/gif,image/webp"
                      onChange={handleUploadImage}
                      style={{ display: 'none' }}
                    />
                    <button
                      type="button"
                      onClick={() => fileInputRef.current?.click()}
                      disabled={uploadingImage}
                      style={{
                        padding: '8px 16px',
                        backgroundColor: '#2563eb',
                        color: 'white',
                        border: 'none',
                        borderRadius: '6px',
                        cursor: uploadingImage ? 'not-allowed' : 'pointer',
                        fontSize: '14px'
                      }}
                    >
                      {uploadingImage ? 'Subiendo...' : selectedProyecto.imagen ? 'Cambiar Imagen' : 'Subir Imagen'}
                    </button>
                    {selectedProyecto.imagen && (
                      <button
                        type="button"
                        onClick={handleDeleteImage}
                        disabled={uploadingImage}
                        style={{
                          padding: '8px 16px',
                          backgroundColor: '#dc2626',
                          color: 'white',
                          border: 'none',
                          borderRadius: '6px',
                          cursor: uploadingImage ? 'not-allowed' : 'pointer',
                          fontSize: '14px'
                        }}
                      >
                        Eliminar Imagen
                      </button>
                    )}
                  </div>
                  {selectedProyecto.imagen && (
                    <div style={{ marginTop: '12px' }}>
                      <img
                        src={`http://localhost:8001/api/proyectos/${selectedProyecto.id_proyecto}/imagen`}
                        alt={selectedProyecto.nombre_proyecto}
                        style={{ maxWidth: '200px', maxHeight: '150px', borderRadius: '8px', objectFit: 'cover' }}
                      />
                    </div>
                  )}
                </div>
              )}

              <div className="form-buttons">
                {!isCreating && (
                  <button type="button" onClick={() => setShowDeleteConfirm(true)} className="btn-eliminar" disabled={saving || deleting}>
                    <img src="./EliminarGrupo.png" alt="" style={{ width: '18px', height: '18px', marginRight: '6px', verticalAlign: 'middle' }} />
                    Eliminar Proyecto
                  </button>
                )}
                <div className="form-buttons-right">
                  <button type="button" onClick={handleCancel} className="btn-cancelar" disabled={saving || deleting}>Cancelar</button>
                  <button type="submit" className="btn-guardar" disabled={saving || deleting}>
                    {saving ? 'Guardando...' : isCreating ? 'Crear Proyecto' : 'Guardar Cambios'}
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      </div>
    );
  }

  // Vista de lista de proyectos
  return (
    <div className="modificacion-proyectos-container">
      <div className="container">
        <div className="page-header">
          <button onClick={() => onNavigate('actualiza')} className="btn-back">← Volver a Actualización</button>
          <h1>Modificación de Proyectos Curriculares</h1>
          <div className="stats-badge">{filteredProyectos.length} proyecto{filteredProyectos.length !== 1 ? 's' : ''}</div>
        </div>

        <div className="descripcion-card">
          <p>
            Seleccione un proyecto curricular para modificar su nombre o eliminarlo.
            También puede crear un nuevo proyecto curricular usando el botón de "Crear Nuevo Proyecto".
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
              placeholder="Buscar por nombre del proyecto..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            {searchTerm && (
              <button className="search-clear" onClick={() => setSearchTerm('')}>✕</button>
            )}
          </div>
          <div className="create-button-container">
            <button onClick={handleCreate} className="btn-create" data-tour="btn-crear-nuevo-proyecto">
              + Crear Nuevo Proyecto
            </button>
          </div>
        </div>

        {filteredProyectos.length === 0 ? (
          <div className="no-results">
            <p>No se encontraron proyectos que coincidan con "<strong>{searchTerm}</strong>"</p>
            <button onClick={() => setSearchTerm('')} className="btn-clear-search">Limpiar búsqueda</button>
          </div>
        ) : (
          <div className="proyectos-grid" data-tour="proyectos-grid">
            {filteredProyectos.map((proyecto) => (
              <div key={proyecto.id_proyecto} className="project-card-simple" onClick={() => handleSelectProyecto(proyecto)}>
                <div className="card-header-simple">
                  <h3>{proyecto.nombre_proyecto}</h3>
                </div>
                <div className="card-content-simple">
                  <p><strong>Nombre:</strong> {proyecto.nombre_proyecto}</p>
                </div>
                <div className="card-footer-simple">
                  <button className="btn-ver-detalles">Modificar Proyecto Curricular →</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ModificacionProyectos;
