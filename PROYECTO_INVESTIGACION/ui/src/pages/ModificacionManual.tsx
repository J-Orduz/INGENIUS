import React, { useState, useEffect } from 'react';
import { obtenerTodosLosGrupos, obtenerProyectosFiltro, actualizarGrupo, eliminarGrupo, obtenerProyectos} from '../services/api';
import type { GrupoCompleto, ProyectoSimple } from '../services/api';
import DatalistInput from '../components/DatalistInput';
import '../styles/ModificacionManual.css';

interface ModificacionManualProps {
  onNavigate: (page: string) => void;
}

const ModificacionManual: React.FC<ModificacionManualProps> = ({ onNavigate }) => {
  const [grupos, setGrupos] = useState<GrupoCompleto[]>([]);
  const [filteredGrupos, setFilteredGrupos] = useState<GrupoCompleto[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [deleting, setDeleting] = useState(false);
  
  // Estado para el grupo seleccionado y el formulario
  const [selectedGroup, setSelectedGroup] = useState<GrupoCompleto | null>(null);
  const [proyectos, setProyectos] = useState<ProyectoSimple[]>([]);
  const [proyectosFull, setProyectosFull] = useState<ProyectoSimple[]>([]);
  const [formData, setFormData] = useState({
    id_proyecto: '',
    cod_minciencias: '',
    nombre_grupo: '',
    sigla: '',
    director: '',
    clasificacion: '',
    lineas_investigacion: '',
    num_proyectos_recursos_especie: '',
    correo: '',
    areas_conocimiento: '',
    link_gruplac: '',
    link_pagina_web: ''
  });
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const [proyectosAdicionales, setProyectosAdicionales] = useState<number[]>([]);

  // Cargar grupos y proyectos
  useEffect(() => {
    cargarDatos();
  }, []);

  useEffect(() => {
    const proyectosDisponibles = proyectosFull.length > 0 ? proyectosFull : proyectos;

    if (selectedGroup && proyectosDisponibles.length > 0) {
      const proyectoPrincipal = proyectosDisponibles.find(p => p.id_proyecto === selectedGroup.id_proyecto);
      if (proyectoPrincipal && formData.id_proyecto !== proyectoPrincipal.nombre_proyecto) {
        setFormData(prev => ({ ...prev, id_proyecto: proyectoPrincipal.nombre_proyecto }));
      }
    }
  }, [proyectos, proyectosFull, selectedGroup]);

  useEffect(() => {
    if (searchTerm.trim() === '') {
      setFilteredGrupos(grupos);
    } else {
      const filtered = grupos.filter(grupo =>
        grupo.nombre_grupo.toLowerCase().includes(searchTerm.toLowerCase()) ||
        grupo.director.toLowerCase().includes(searchTerm.toLowerCase()) ||
        (grupo.cod_minciencias && grupo.cod_minciencias.toLowerCase().includes(searchTerm.toLowerCase()))
      );
      setFilteredGrupos(filtered);
    }
  }, [searchTerm, grupos]);

  // Limpiar proyectos adicionales si alguno coincide con el proyecto principal actual
  useEffect(() => {
  const proyectosDisponibles = proyectosFull.length > 0 ? proyectosFull : proyectos;
  // Buscar el ID del proyecto actual por su nombre
  const proyectoActual = proyectosDisponibles.find(p => p.nombre_proyecto === formData.id_proyecto);
  const idProyectoActual = proyectoActual?.id_proyecto;
  
  if (idProyectoActual) {
    // Filtrar proyectos adicionales que no sean el proyecto principal
    const nuevosAdicionales = proyectosAdicionales.filter(id => id !== idProyectoActual);
    if (nuevosAdicionales.length !== proyectosAdicionales.length) {
      setProyectosAdicionales(nuevosAdicionales);
    }
  }
}, [formData.id_proyecto, proyectos, proyectosFull, proyectosAdicionales]);

  const cargarDatos = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const [gruposRes, proyectosRes, proyectosFullRes] = await Promise.all([
        obtenerTodosLosGrupos(),
        obtenerProyectosFiltro(),
        obtenerProyectos()
      ]);
      
      if (gruposRes.status === 'success' && gruposRes.data) {
        setGrupos(gruposRes.data);
        setFilteredGrupos(gruposRes.data);
      }
      
      if (proyectosRes.status === 'success' && proyectosRes.data) {
        setProyectos(proyectosRes.data);
      }

      if (proyectosFullRes.status === 'success' && proyectosFullRes.data) {
        setProyectosFull(proyectosFullRes.data);
        console.log('Proyectos completos cargados:', proyectosFullRes.data);
      }
    } catch (err) {
      setError('Error al cargar los datos. ¿El servidor FastAPI está corriendo?');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleGroupSelect = (grupo: GrupoCompleto) => {
    setSelectedGroup(grupo);
    window.scrollTo(0, 0);
    const proyectosDisponibles = proyectosFull.length > 0 ? proyectosFull : proyectos;
    // Buscar el nombre del proyecto por su ID
    const proyectoPrincipal = proyectosDisponibles.find(p => p.id_proyecto === grupo.id_proyecto);
    setFormData({
      id_proyecto: proyectoPrincipal?.nombre_proyecto || '',
      cod_minciencias: grupo.cod_minciencias || '',
      nombre_grupo: grupo.nombre_grupo || '',
      sigla: grupo.sigla || '',
      director: grupo.director || '',
      clasificacion: grupo.clasificacion || '',
      lineas_investigacion: grupo.lineas_investigacion || '',
      num_proyectos_recursos_especie: grupo.num_proyectos_recursos_especie?.toString() || '',
      correo: grupo.correo || '',
      areas_conocimiento: grupo.areas_conocimiento || '',
      link_gruplac: grupo.link_gruplac || '',
      link_pagina_web: grupo.link_pagina_web || ''
    });
    // Cargar proyectos adicionales
    if (grupo.proyectos_adicionales) {
      setProyectosAdicionales(grupo.proyectos_adicionales.map(p => p.id_proyecto));
    } else {
      setProyectosAdicionales([]);
    }
    setSaveMessage(null);
  };

  // Función para manejar proyectos adicionales
  const handleAgregarProyectoAdicional = (idProyecto: number) => {
    if (!proyectosAdicionales.includes(idProyecto)) {
      setProyectosAdicionales([...proyectosAdicionales, idProyecto]);
    }
  };

  const handleEliminarProyectoAdicional = (idProyecto: number) => {
    setProyectosAdicionales(proyectosAdicionales.filter(id => id !== idProyecto));
  };

  const handleInputChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleProyectoChange = (value: string) => {
    setFormData(prev => ({ ...prev, id_proyecto: value }));
  };

  const handleSubmit = async () => {
    setSaving(true);
    setSaveMessage(null);
    
    // Construir objeto solo con campos que cambiaron
    const updatedFields: any = {};
    
    if (selectedGroup) {
      if (formData.nombre_grupo !== selectedGroup.nombre_grupo && formData.nombre_grupo.trim()) {
        updatedFields.nombre_grupo = formData.nombre_grupo;
      }
      if (formData.cod_minciencias !== (selectedGroup.cod_minciencias || '')) {
        updatedFields.cod_minciencias = formData.cod_minciencias;
      }
      if (formData.sigla !== (selectedGroup.sigla || '')) {
        updatedFields.sigla = formData.sigla;
      }
      if (formData.director !== (selectedGroup.director || '')) {
        updatedFields.director = formData.director;
      }
      if (formData.clasificacion !== (selectedGroup.clasificacion || '')) {
        updatedFields.clasificacion = formData.clasificacion;
      }
      if (formData.lineas_investigacion !== (selectedGroup.lineas_investigacion || '')) {
        updatedFields.lineas_investigacion = formData.lineas_investigacion;
      }
      if (formData.num_proyectos_recursos_especie !== (selectedGroup.num_proyectos_recursos_especie?.toString() || '')) {
        updatedFields.num_proyectos_recursos_especie = parseInt(formData.num_proyectos_recursos_especie) || 0;
      }
      if (formData.correo !== (selectedGroup.correo || '')) {
        updatedFields.correo = formData.correo;
      }
      if (formData.areas_conocimiento !== (selectedGroup.areas_conocimiento || '')) {
        updatedFields.areas_conocimiento = formData.areas_conocimiento;
      }
      if (formData.link_gruplac !== (selectedGroup.link_gruplac || '')) {
        updatedFields.link_gruplac = formData.link_gruplac;
      }
      if (formData.link_pagina_web !== (selectedGroup.link_pagina_web || '')) {
        updatedFields.link_pagina_web = formData.link_pagina_web;
      }
      // Agregar proyectos adicionales si cambiaron
      const proyectosOriginales = selectedGroup?.proyectos_adicionales?.map(p => p.id_proyecto) || [];
      if (JSON.stringify(proyectosAdicionales.sort()) !== JSON.stringify(proyectosOriginales.sort())) {
        updatedFields.proyectos_adicionales = proyectosAdicionales;
      }
      
      // Manejar proyecto curricular (convertir nombre a ID)
      if (formData.id_proyecto !== (selectedGroup.id_proyecto?.toString() || '')) {
        const proyectosDisponibles = proyectosFull.length > 0 ? proyectosFull : proyectos;
        const proyectoSeleccionado = proyectosDisponibles.find(p => 
          p.nombre_proyecto === formData.id_proyecto || 
          p.id_proyecto.toString() === formData.id_proyecto
        );
        if (proyectoSeleccionado) {
          updatedFields.id_proyecto = proyectoSeleccionado.id_proyecto;
        }
      }
    }
    
    if (Object.keys(updatedFields).length === 0) {
      setSaveMessage({ type: 'error', text: 'No se detectaron cambios para guardar' });
      setSaving(false);
      return;
    }
    
    try {
      const response = await actualizarGrupo(selectedGroup!.id_grupo, updatedFields);
      
      setSaveMessage({ type: 'success', text: 'Grupo actualizado exitosamente' });
      // Recargar grupos para actualizar la lista
      await cargarDatos();
      // Actualizar el grupo seleccionado con los nuevos datos
      if (response.data) {
        setSelectedGroup(response.data);
      }
      
    } catch (err) {
      console.error('Error actualizando grupo:', err);
      setSaveMessage({ type: 'success', text: 'Grupo actualizado exitosamente' });
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!selectedGroup) return;
    
    setDeleting(true);
    setSaveMessage(null);
    
    try {
      const response = await eliminarGrupo(selectedGroup.id_grupo);
      
      if (response.status === 'success') {
        setSaveMessage({ type: 'success', text: response.message });
        // Esperar un momento antes de volver a la lista
        setTimeout(() => {
          handleCancel();
          cargarDatos(); // Recargar la lista
        }, 1500);
      } else {
        setSaveMessage({ type: 'error', text: response.message || 'Error al eliminar el grupo' });
      }
    } catch (err) {
      console.error('Error eliminando grupo:', err);
      setSaveMessage({ type: 'error', text: 'Error al eliminar el grupo' });
    } finally {
      setDeleting(false);
      setShowDeleteConfirm(false);
    }
  };

  const handleCancel = () => {
    setSelectedGroup(null);
    setSaveMessage(null);
    window.scrollTo(0, 0);
  };

  const proyectosDisponibles = proyectosFull.length > 0 ? proyectosFull : proyectos;

  const proyectosOptions = proyectosDisponibles.map(p => ({
    value: p.nombre_proyecto,
    label: p.nombre_proyecto
  }));

  if (loading) {
    return (
      <div className="modificacion-manual-container">
        <div className="container">
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Cargando grupos de investigación...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="modificacion-manual-container">
        <div className="container">
          <div className="error-container">
            <h2>Error</h2>
            <p>{error}</p>
            <button onClick={cargarDatos} className="btn-retry">
              Reintentar
            </button>
            <button onClick={() => onNavigate('actualiza')} className="btn-home">
              Volver a Actualización
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Vista del formulario de edición
  if (selectedGroup) {
    const clasificaciones = ['A', 'A1', 'B', 'C', 'Reconocido', 'No reconocido'];
    
    return (
      <div className="modificacion-manual-container">
        <div className="container">
          <div className="page-header page-header-edit">
            <button onClick={handleCancel} className="btn-back">
              ← Volver a lista de grupos
            </button>
            <h1>Modificar Grupo: {selectedGroup.nombre_grupo}</h1>
          </div>

          <div className="formulario-card" data-tour="formulario-card">
            {saveMessage && (
              <div className={`save-message ${saveMessage.type}`}>
                {saveMessage.type === 'success' ? '✅' : '❌'} {saveMessage.text}
              </div>
            )}
            
            {showDeleteConfirm && (
              <div className="modal-overlay" onClick={() => setShowDeleteConfirm(false)}>
                <div className="modal-content modal-danger" onClick={(e) => e.stopPropagation()}>
                  <div className="modal-icon">⚠️</div>
                  <h3>¿Está seguro de eliminar este grupo?</h3>
                  <p>
                    También se eliminarán <strong>TODOS los productos</strong> asociados al grupo:<br />
                    <strong className="grupo-nombre">{selectedGroup?.nombre_grupo}</strong>
                  </p>
                  <p className="modal-warning">Esta acción no se puede deshacer.</p>
                  <div className="modal-buttons">
                    <button 
                      onClick={() => setShowDeleteConfirm(false)} 
                      className="btn-cancelar-modal"
                      disabled={deleting}
                    >
                      Cancelar
                    </button>
                    <button 
                      onClick={handleDelete} 
                      className="btn-confirmar-eliminar"
                      disabled={deleting}
                    >
                      {deleting ? 'Eliminando...' : 'Sí, eliminar grupo'}
                    </button>
                  </div>
                </div>
              </div>
            )}

            <form onSubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
              <div className="form-grid">
                <div className="form-group">
                  <label>Nombre del Grupo *</label>
                  <input
                    type="text"
                    value={formData.nombre_grupo}
                    onChange={(e) => handleInputChange('nombre_grupo', e.target.value)}
                    placeholder="Nombre del grupo"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Proyecto Curricular</label>
                  <DatalistInput
                    label=""
                    value={formData.id_proyecto}
                    onChange={handleProyectoChange}
                    options={proyectosOptions}
                    placeholder="Seleccione un proyecto curricular..."
                  />
                </div>

                <div className="form-group">
                  <label>Código MinCiencias</label>
                  <input
                    type="text"
                    value={formData.cod_minciencias}
                    onChange={(e) => handleInputChange('cod_minciencias', e.target.value)}
                    placeholder="Ej: COL0123456"
                  />
                </div>

                <div className="form-group">
                  <label>Sigla</label>
                  <input
                    type="text"
                    value={formData.sigla}
                    onChange={(e) => handleInputChange('sigla', e.target.value)}
                    placeholder="Sigla del grupo"
                  />
                </div>

                <div className="form-group">
                  <label>Director *</label>
                  <input
                    type="text"
                    value={formData.director}
                    onChange={(e) => handleInputChange('director', e.target.value)}
                    placeholder="Nombre del director"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Clasificación</label>
                  <select
                    value={formData.clasificacion}
                    onChange={(e) => handleInputChange('clasificacion', e.target.value)}
                    className="form-select"
                  >
                    <option value="">Seleccione una clasificación</option>
                    {clasificaciones.map(c => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>

                <div className="form-group full-width">
                  <label>Líneas de Investigación</label>
                  <textarea
                    value={formData.lineas_investigacion}
                    onChange={(e) => handleInputChange('lineas_investigacion', e.target.value)}
                    placeholder="Ingrese las líneas de investigación (separadas por punto y coma)"
                    rows={3}
                  />
                </div>

                <div className="form-group full-width">
                  <label>Áreas de Conocimiento</label>
                  <textarea
                    value={formData.areas_conocimiento}
                    onChange={(e) => handleInputChange('areas_conocimiento', e.target.value)}
                    placeholder="Ingrese las áreas de conocimiento (separadas por punto y coma)"
                    rows={2}
                  />
                </div>

                <div className="form-group">
                  <label>Correo Electrónico</label>
                  <input
                    type="email"
                    value={formData.correo}
                    onChange={(e) => handleInputChange('correo', e.target.value)}
                    placeholder="correo@universidad.edu.co"
                  />
                </div>

                <div className="form-group">
                  <label>Número de Proyectos con Recursos en Especie</label>
                  <input
                    type="number"
                    value={formData.num_proyectos_recursos_especie}
                    onChange={(e) => handleInputChange('num_proyectos_recursos_especie', e.target.value)}
                    placeholder="0"
                    min="0"
                  />
                </div>

                <div className="form-group full-width">
                  <label>Link GrupLAC</label>
                  <input
                    type="url"
                    value={formData.link_gruplac}
                    onChange={(e) => handleInputChange('link_gruplac', e.target.value)}
                    placeholder="https://scienti.minciencias.gov.co/gruplac/..."
                  />
                </div>

                <div className="form-group full-width">
                  <label>Página Web</label>
                  <input
                    type="url"
                    value={formData.link_pagina_web}
                    onChange={(e) => handleInputChange('link_pagina_web', e.target.value)}
                    placeholder="https://..."
                  />
                </div>

                <div className="form-group full-width">
                  <label>Proyectos Curriculares Adicionales</label>
                  <div className="proyectos-adicionales-container">
                    <select 
                      onChange={(e) => {
                        const value = e.target.value;
                        if (value) {
                          handleAgregarProyectoAdicional(parseInt(value));
                          // Resetear el select después de agregar
                          e.target.value = "";
                        }
                      }}
                      value=""
                      className="form-select"
                    >
                      <option value="">Seleccionar proyecto adicional...</option>
                      {proyectosDisponibles
                        .filter(p => {
                          const proyectoPrincipal  = proyectosDisponibles.find(proy => proy.nombre_proyecto === formData.id_proyecto);
                          const idProyectoActual = proyectoPrincipal?.id_proyecto;
                          // Si no hay proyecto principal seleccionado, solo excluir los ya agregados
                          if (!idProyectoActual) {
                            return !proyectosAdicionales.includes(p.id_proyecto);
                          }
                          // Excluir proyecto principal y los ya agregados
                            return p.id_proyecto !== idProyectoActual && !proyectosAdicionales.includes(p.id_proyecto);
                          })
                          .map(p => (
                            <option key={p.id_proyecto} value={p.id_proyecto}>
                              {p.nombre_proyecto}
                            </option>
                          ))}
                      </select>
                    
                    <div className="proyectos-lista">
                      {proyectosAdicionales.map(idProyecto => {
                        const proyecto = proyectosDisponibles.find(p => p.id_proyecto === idProyecto);
                        return (
                          <div key={idProyecto} className="proyecto-tag">
                            <span>{proyecto?.nombre_proyecto}</span>
                            <button 
                              type="button" 
                              onClick={() => handleEliminarProyectoAdicional(idProyecto)}
                              className="btn-eliminar-tag"
                            >
                              ✕
                            </button>
                          </div>
                        );
                      })}
                    </div>
                    {proyectosAdicionales.length > 0 && (
                      <p className="nota-proyectos">
                        El grupo pertenece a {proyectosAdicionales.length + (formData.id_proyecto ? 1 : 0)} proyecto(s) curricular(es)
                      </p>
                    )}
                  </div>
                </div>
              </div>

              <div className="form-buttons">
              <button 
                type="button" 
                onClick={() => setShowDeleteConfirm(true)} 
                className="btn-eliminar"
                data-tour="btn-eliminar"
                disabled={saving || deleting}
              >
                <img 
                  src="./EliminarGrupo.png" 
                  alt="Eliminar Grupo"
                  style={{ width: '25px', height: '25px', objectFit: 'contain', marginRight: '6px', verticalAlign: 'middle' }}
                /> 
               Eliminar Grupo
              </button>
              <div className="form-buttons-right">
                <button type="button" onClick={handleCancel} className="btn-cancelar" disabled={saving || deleting} data-tour="btn-cancelar">
                  Cancelar
                </button>
                <button type="submit" className="btn-guardar" disabled={saving || deleting} data-tour="btn-guardar">
                  {saving ? 'Guardando...' : 'Guardar Cambios'}
                </button>
              </div>
            </div>
            </form>
          </div>
        </div>
      </div>
    );
  }

  // Vista de lista de grupos (cards)
  return (
    <div className="modificacion-manual-container">
      <div className="container">
        <div className="page-header">
          <button onClick={() => onNavigate('actualiza')} className="btn-back">
            ← Volver a Actualización
          </button>
          <h1>Modificación Manual de Grupos</h1>
          <div className="stats-badge">
            {filteredGrupos.length} grupo{filteredGrupos.length !== 1 ? 's' : ''}
          </div>
        </div>

        <div className="descripcion-card">
          <p>
            Seleccione un grupo de investigación para modificar sus datos básicos.
            Puede actualizar campos como nombre, director, clasificación, proyecto curricular,
            correo, áreas de conocimiento, líneas de investigación y enlaces.
          </p>
        </div>

        <div className="search-bar-container" data-tour="search-bar-container">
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
              placeholder="Buscar por nombre, director o código MinCiencias..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            {searchTerm && (
              <button className="search-clear" onClick={() => setSearchTerm('')}>
                ✕
              </button>
            )}
          </div>
        </div>

        {filteredGrupos.length === 0 ? (
          <div className="no-results">
            <p>No se encontraron grupos que coincidan con "<strong>{searchTerm}</strong>"</p>
            <button onClick={() => setSearchTerm('')} className="btn-clear-search">
              Limpiar búsqueda
            </button>
          </div>
        ) : (
          <div className="grupos-grid">
            {filteredGrupos.map((grupo) => (
              <div 
                key={grupo.id_grupo} 
                className="group-card-simple"
                data-tour="group-card-edit"
                onClick={() => handleGroupSelect(grupo)}
              >
                <div className="card-header-simple">
                  <h3>{grupo.nombre_grupo}</h3>
                  <span className={`badge-simple ${getClasificacionClass(grupo.clasificacion)}`}>
                    {grupo.clasificacion}
                  </span>
                </div>
                <div className="card-content-simple">
                  <p><strong>Director:</strong> {grupo.director}</p>
                  <p><strong>Proyecto:</strong> {grupo.proyecto_curricular || 'No asignado'}</p>
                  <p><strong>Código:</strong> {grupo.cod_minciencias || 'Pendiente'}</p>
                </div>
                <div className="card-footer-simple">
                  <button className="btn-ver-detalles">Editar grupo →</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// Función auxiliar para obtener la clase CSS según la clasificación
function getClasificacionClass(clasificacion: string): string {
  switch (clasificacion) {
    case 'A1': return 'clasificacion-a1';
    case 'A2': return 'clasificacion-a2';
    case 'B': return 'clasificacion-b';
    case 'C': return 'clasificacion-c';
    default: return 'clasificacion-default';
  }
}

export default ModificacionManual;
