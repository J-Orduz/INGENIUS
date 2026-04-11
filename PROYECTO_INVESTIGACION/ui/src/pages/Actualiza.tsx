import React from 'react';

interface ActualizaProps {
  onNavigate: (page: string) => void;
}

const Actualiza: React.FC<ActualizaProps> = ({ onNavigate }) => {
  return (
    <div className="container" style={{ padding: 'var(--spacing-xl) 0' }}>
      <button 
        onClick={() => onNavigate('home')}
        className="btn btn-primary"
        style={{ marginBottom: 'var(--spacing-md)' }}
      >
        ← Volver al Inicio
      </button>
      <h1>Actualizar Datos</h1>
      <p>En construcción...</p>
    </div>
  );
};

export default Actualiza;