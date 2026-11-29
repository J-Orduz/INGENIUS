import React, { useState, useMemo } from 'react';
import UpdateCard from '../components/UpdateCard';
import '../styles/Actualiza.css';

interface ActualizaProps {
  onNavigate: (page: string) => void;
}

const Actualiza: React.FC<ActualizaProps> = ({ onNavigate }) => {
  const [searchTerm, setSearchTerm] = useState('');

  const updateModules = [
    {
      id: 'modificacion-manual',
      title: 'Modificación Manual',
      description: 'Actualice manualmente los datos básicos de un grupo de investigación: nombre, director, clasificación, proyecto curricular, correo, áreas de conocimiento, líneas de investigación y enlaces.',
      icon: './Modificacion.png',
      buttonText: 'Modificar Grupo',
      disabled: false,
      'data-tour': 'update-card-manual'
    },
    {
      id: 'modificacion-productos',
      title: 'Modificación de Productos',
      description: 'Actualice automáticamente los productos de un grupo mediante web scraping desde su página de GrupLAC. Esta acción puede tomar varios minutos.',
      icon: './ModificacionP.png',
      buttonText: 'Actualizar Productos con el GrupLAC',
      disabled: false,
      'data-tour': 'update-card-productos'
    },
    {
      id: 'modificacion-proyectos',
      title: 'Modificación de Proyectos Curriculares',
      description: 'Cree, modifique o elimine proyectos curriculares. Mantenga actualizada la lista de programas asociados a los grupos de investigación.',
      icon: './ModificacionPR.png',
      buttonText: 'Modificar Proyecto Curricular',
      disabled: false,
      'data-tour': 'update-card-proyectos'
    },
    {
      id: 'modificacion-semilleros',
      title: 'Modificación de Semilleros',
      description: 'Cree, modifique o elimine semilleros de investigación. Asocie cada semillero a un grupo de investigación.',
      icon: './ModificacionS.png',
      buttonText: 'Modificar Semillero',
      disabled: false,
      'data-tour': 'update-card-semilleros'
    },
    {
      id: 'modificacion-investigadores',
      title: 'Modificación de Investigadores',
      description: 'Cree, modifique o elimine investigadores. Gestione el nombre y el link del GrupLAC de cada investigador.',
      icon: './ModificacionI.png',
      buttonText: 'Modificar Investigadores',
      disabled: false,
      'data-tour': 'update-card-investigadores'
    },
    {
      id: 'modificacion-proyectos-inv',
      title: 'Modificación Proyectos de Investigación',
      description: 'Cree proyectos de investigación y registre novedades (prórrogas, suspensiones, cambio de productos, vinculaciones, cierre y más).',
      icon: './ModificacionPI.png',
      buttonText: 'Modificar Proyecto de Investigación',
      disabled: false,
      'data-tour': 'update-card-proyectos-inv'
    },
    {
      id: 'modificacion-vigencia',
      title: 'Modificación de Vigencia de Revistas',
      description: 'Actualice la clasificación y vigencia de revistas nacionales e internacionales desde los datos oficiales de Publindex MinCiencias.',
      icon: './ModificacionR.png',
      buttonText: 'Modificar Revista',
      disabled: false,
      'data-tour': 'update-card-vigencia'
    }
  ];

  const filteredModules = useMemo(() => {
    if (!searchTerm.trim()) return updateModules;
    const term = searchTerm.toLowerCase();
    return updateModules.filter(m =>
      m.title.toLowerCase().includes(term) ||
      m.description.toLowerCase().includes(term)
    );
  }, [searchTerm]);

  return (
    <div className="actualiza-container">
      <div className="container">
        {/* Encabezado */}
        <div className="page-header">
          <button onClick={() => onNavigate('home')} className="btn-back">
            ← Volver al Inicio
          </button>
          <h1>Actualización de Datos</h1>
        </div>

        {/* Descripción */}
        <div className="descripcion-card">
          <p>
            Seleccione el tipo de actualización que desea realizar. Cada módulo le permitirá
            mantener actualizada la información de los grupos de investigación, sus productos
            y las clasificaciones de revistas científicas.
          </p>
        </div>

        {/* Barra de búsqueda centrada */}
        <div className="actualiza-search-wrapper">
          <div className="actualiza-search-bar">
            <span className="search-icon-small"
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
              placeholder="Buscar módulo..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            {searchTerm && (
              <button className="search-clear-btn" onClick={() => setSearchTerm('')}>✕</button>
            )}
          </div>
        </div>

        {/* Grid de tarjetas */}
        <div className="update-grid">
          {filteredModules.length === 0 ? (
            <div className="no-results" style={{ gridColumn: '1 / -1' }}>
              <p>No se encontraron módulos que coincidan con "<strong>{searchTerm}</strong>"</p>
              <button onClick={() => setSearchTerm('')} className="btn-clear-search">Limpiar búsqueda</button>
            </div>
          ) : (
            filteredModules.map(module => (
              <UpdateCard
                key={module.id}
                title={module.title}
                description={module.description}
                icon={module.icon}
                buttonText={module.buttonText}
                onClick={() => onNavigate(module.id)}
                disabled={module.disabled}
                data-tour={module['data-tour'] || (module.id === 'modificacion-manual' ? 'update-card-manual' : undefined)}
              />
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default Actualiza;