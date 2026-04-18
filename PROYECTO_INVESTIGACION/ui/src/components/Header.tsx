import React from 'react';
import '../styles/variables.css';

const Header: React.FC = () => {
  return (
    <header style={{
      backgroundColor: 'var(--bg-white)',
      boxShadow: 'var(--shadow-sm)',
      padding: 'var(--spacing-md) 0',
      borderBottom: `3px solid var(--secondary-color)`
    }}>
      <div className="container" style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: 'var(--spacing-md)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--spacing-md)' }}>
          <img 
            src="/src/assets/logo_ud.png" 
            alt="Logo Universidad" 
            style={{ height: '90px', objectFit: 'contain' }}
          />
          <img 
            src="/src/assets/logo_unidad.png" 
            alt="Logo Unidad de Investigación" 
            style={{ height: '90px', objectFit: 'contain' }}
            onError={(e) => {
              (e.target as HTMLImageElement).style.display = 'none';
            }}
          />
        </div>
        <div>
          <h1 style={{ 
            fontSize: '1.2rem', 
            color: 'var(--primary-color)',
            margin: 0,
            textAlign: 'right'
          }}>
            Unidad de Investigación<br />
            <span style={{ fontSize: '0.9rem', color: 'var(--text-light)' }}>
              Facultad de Ingeniería
            </span>
          </h1>
        </div>
      </div>
    </header>
  );
};

export default Header;