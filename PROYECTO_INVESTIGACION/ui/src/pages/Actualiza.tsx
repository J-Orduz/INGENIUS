import React from 'react';
import UpdateCard from '../components/UpdateCard';
import '../styles/Actualiza.css';

interface ActualizaProps {
  onNavigate: (page: string) => void;
}

const Actualiza: React.FC<ActualizaProps> = ({ onNavigate }) => {
  const updateModules = [
    {
      id: 'modificacion-manual',
      title: 'Modificación Manual',
      description: 'Actualice manualmente los datos básicos de un grupo de investigación: nombre, director, clasificación, proyecto curricular, correo, áreas de conocimiento, líneas de investigación y enlaces.',
      icon: './Modificacion.png',
      buttonText: 'Modificar Grupo',
      disabled: false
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
      icon: './Modificacion.png',
      buttonText: 'Modificar Proyecto Curricular',
      disabled: false
    },
    {
      id: 'modificacion-semilleros',
      title: 'Modificación de Semilleros',
      description: 'Cree, modifique o elimine semilleros de investigación. Asocie cada semillero a un grupo de investigación.',
      icon: './Modificacion.png',
      buttonText: 'Modificar Semillero',
      disabled: false
    },
    {
      id: 'modificacion-vigencia',
      title: 'Modificación de Vigencia de Revistas',
      description: 'Actualice la clasificación y vigencia de revistas nacionales e internacionales desde los datos oficiales de Publindex MinCiencias.',
      icon: './ModificacionR.png',
      buttonText: 'Próximamente',
      disabled: true
    }
  ];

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

        {/* Grid de tarjetas */}
        <div className="update-grid">
          {updateModules.map(module => (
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
          ))}
        </div>
      </div>
    </div>
  );
};

export default Actualiza;