import React from 'react';
import '../styles/ProjectCard.css';

interface ProjectCardProps {
  id_proyecto: number;
  nombre_proyecto: string;
  total_grupos: number;
  onClick: (id_proyecto: number) => void;
  icono?: string;
  imagen?: string | null;
}

const API_BASE_URL = 'http://localhost:8001';

const getProjectIcon = (nombre_proyecto: string): string => {
  const iconMap: { [key: string]: string } = {
    'Ingeniería Catastral y Geodesia': './Catastral.png',
    'Ingeniería de Sistemas': './Sistemas.png',
    'Ingeniería Eléctrica': './Electrica.png',
    'Ingeniería Electrónica': './Electronica.png',
    'Ingeniería Industrial': './Industrial.png'
  };
  
  return iconMap[nombre_proyecto] || './default-project.png';
};

const ProjectCard: React.FC<ProjectCardProps> = ({ id_proyecto, nombre_proyecto, total_grupos, onClick, icono, imagen }) => {
  const iconPath = imagen ? `${API_BASE_URL}/api/proyectos/${id_proyecto}/imagen` : (icono || getProjectIcon(nombre_proyecto));
  return (
    <div 
      className="project-card"
      onClick={() => onClick(id_proyecto)}
    >
      <div className="project-card-header">
        <img 
          src={iconPath} 
          alt={nombre_proyecto}
          className="project-icon-img"
        />
        <h3 className="project-title">{nombre_proyecto}</h3>
      </div>
      <div className="project-card-content">
        <div className="project-stats">
          <div className="stat">
            <span className="stat-number">{total_grupos}</span>
            <span className="stat-label">Grupo{total_grupos !== 1 ? 's' : ''}</span>
          </div>
        </div>
      </div>
      <div className="project-card-footer">
        <button className="project-button">
          Ver Cuadro Maestro →
        </button>
      </div>
    </div>
  );
};

export default ProjectCard;