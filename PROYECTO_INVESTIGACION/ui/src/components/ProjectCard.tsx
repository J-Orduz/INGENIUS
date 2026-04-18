import React from 'react';
import '../styles/ProjectCard.css';

interface ProjectCardProps {
  id_proyecto: number;
  nombre_proyecto: string;
  total_grupos: number;
  onClick: (id_proyecto: number) => void;
}

const ProjectCard: React.FC<ProjectCardProps> = ({ id_proyecto, nombre_proyecto, total_grupos, onClick }) => {
  return (
    <div 
      className="project-card"
      onClick={() => onClick(id_proyecto)}
    >
      <div className="project-card-header">
        <span className="project-icon">📚</span>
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