import React from 'react';
import ModuleCard from '../components/ModuleCard';
import '../styles/Home.css';

interface HomeProps {
  onNavigate: (page: string) => void;
}

const Home: React.FC<HomeProps> = ({ onNavigate }) => {
  const modules = [
    {
      id: 'clasificador',
      title: 'CLASIFICADOR',
      description: 'Clasificación avanzada de revistas científicas por ISSN. Consulta la categorización de publicaciones nacionales e internacionales según Minciencias.',
      icon: '📚'
    },
    {
      id: 'cuadro-maestro',
      title: 'CUADRO MAESTRO',
      description: 'Gestión centralizada de proyectos y datos maestros. Visualiza indicadores clave de producción científica por grupo de investigación.',
      icon: '📊'
    },
    {
      id: 'productividad',
      title: 'PRODUCTIVIDAD',
      description: 'Análisis y reportes de indicadores de productividad académica. Filtra y exporta resultados por año, grupo y tipo de producto.',
      icon: '📈'
    }
  ];

  return (
    <div className="home-container">
      <div className="container">
        {/* Banner de bienvenida */}
        <div className="welcome-banner">
          <h1>
            Módulos de Investigación de la Unidad
          </h1>
          <p className="welcome-subtitle">
            Bienvenido al Módulo de Investigación de la Unidad de Investigación de la Facultad de Ingeniería
          </p>
          <p className="welcome-text">
            Seleccione un módulo para comenzar.
          </p>
        </div>

        {/* Grid de módulos */}
        <div className="modules-grid">
          {modules.map(module => (
            <ModuleCard
              key={module.id}
              title={module.title}
              description={module.description}
              icon={module.icon}
              onClick={() => onNavigate(module.id)}
            />
          ))}
        </div>
      </div>
    </div>
  );
};

export default Home;