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
        {/* Logo izquierda - Universidad */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--spacing-md)' }}>
          <img 
            src="./logo_ud.png" 
            alt="Logo Universidad" 
            style={{ height: '90px', objectFit: 'contain' }}
            onError={(e) => {
              (e.target as HTMLImageElement).style.display = 'none';
            }}
          />
        </div>

        {/* Logo derecha - Unidad de Investigación (reemplazando el texto) */}
        <div style={{ display: 'flex', alignItems: 'center' }}>
          <img 
            src="./logo_UIFI.png" 
            alt="Unidad de Investigación Facultad de Ingeniería" 
            style={{ height: '80px', objectFit: 'contain' }}
            onError={(e) => {
              // Si la imagen no carga, mostrar el texto como fallback
              (e.target as HTMLImageElement).style.display = 'none';
              const parent = (e.target as HTMLImageElement).parentElement;
              if (parent) {
                const fallbackText = document.createElement('div');
                fallbackText.style.textAlign = 'right';
                fallbackText.innerHTML = `
                  <h1 style="font-size: 1.2rem; color: var(--primary-color); margin: 0;">
                    Unidad de Investigación<br />
                    <span style="font-size: 0.9rem; color: var(--text-light);">
                      Facultad de Ingeniería
                    </span>
                  </h1>
                `;
                parent.appendChild(fallbackText);
              }
            }}
          />
        </div>
      </div>
    </header>
  );
};

export default Header;