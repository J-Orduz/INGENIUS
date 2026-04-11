import React from 'react';

interface CuadroMaestroProps {
  onNavigate: (page: string) => void;
}

const CuadroMaestro: React.FC<CuadroMaestroProps> = ({ onNavigate }) => {
  return (
    <div className="container" style={{ padding: 'var(--spacing-xl) 0' }}>
      <button 
        onClick={() => onNavigate('home')}
        className="btn btn-primary"
        style={{ marginBottom: 'var(--spacing-md)' }}
      >
        ← Volver al Inicio
      </button>
      <h1>Módulo de Cuadro Maestro</h1>
      <p>En construcción...</p>
    </div>
  );
};

export default CuadroMaestro;