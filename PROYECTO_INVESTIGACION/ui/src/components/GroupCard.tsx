import React from 'react';
import type { Grupo } from '../services/api';
import '../styles/GroupCard.css';

interface GroupCardProps {
  grupo: Grupo;
  onClick?: (id_grupo: number) => void;
}

const GroupCard: React.FC<GroupCardProps> = ({ grupo, onClick }) => {
  const getClasificacionClass = (clasificacion: string): string => {
    switch (clasificacion) {
      case 'A1': return 'card-clasificacion-a1';
      case 'A2': return 'card-clasificacion-a2';
      case 'B': return 'card-clasificacion-b';
      case 'C': return 'card-clasificacion-c';
      default: return 'card-clasificacion-default';
    }
  };

  return (
    <div 
      className="group-card"
      onClick={() => onClick && onClick(grupo.id_grupo)}
    >
      <div className="card-header">
        <h3 className="card-title">{grupo.nombre_grupo}</h3>
        <span className={`card-badge ${getClasificacionClass(grupo.clasificacion)}`}>
          {grupo.clasificacion}
        </span>
      </div>
      
      <div className="card-content">
        <div className="card-field">
          <span className="field-label">📋 Código MinCiencias:</span>
          <span className="field-value">{grupo.cod_minciencias || 'Pendiente'}</span>
        </div>
        
        <div className="card-field">
          <span className="field-label">👨‍🏫 Director:</span>
          <span className="field-value">{grupo.director}</span>
        </div>
        
        <div className="card-field">
          <span className="field-label">📚 Proyecto Curricular:</span>
          <span className="field-value">{grupo.proyecto}</span>
        </div>
        
        {grupo.sigla && (
          <div className="card-field">
            <span className="field-label">🔖 Sigla:</span>
            <span className="field-value">{grupo.sigla}</span>
          </div>
        )}
      </div>
      
      <div className="card-footer">
        <button className="card-button">
          Ver detalles →
        </button>
      </div>
    </div>
  );
};

export default GroupCard;