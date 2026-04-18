import React from 'react';

interface ProductividadProps {
  onNavigate: (page: string) => void;
}

const Productividad: React.FC<ProductividadProps> = ({ onNavigate }) => {
  return (
    <div className="container" style={{ padding: 'var(--spacing-xl) 0' }}>
      <button 
        onClick={() => onNavigate('home')}
        className="btn btn-primary"
        style={{ marginBottom: 'var(--spacing-md)' }}
      >
        ← Volver al Inicio
      </button>
      <h1>Módulo de Productividad</h1>
      <p>En construcción...</p>
    </div>
  );
};

export default Productividad;