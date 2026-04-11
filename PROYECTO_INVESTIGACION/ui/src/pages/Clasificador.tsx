import React from 'react';

interface ClasificadorProps {
  onNavigate: (page: string) => void;
}

const Clasificador: React.FC<ClasificadorProps> = ({ onNavigate }) => {
  return (
    <div className="container" style={{ padding: 'var(--spacing-xl) 0' }}>
      <button 
        onClick={() => onNavigate('home')}
        className="btn btn-primary"
        style={{ marginBottom: 'var(--spacing-md)' }}
      >
        ← Volver al Inicio
      </button>
      <h1>Módulo de Clasificador ISSN</h1>
      <p>En construcción...</p>
    </div>
  );
};

export default Clasificador;