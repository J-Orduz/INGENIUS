import React from 'react';
import CampanaAlertas from './CampanaAlertas';

interface NavbarProps {
  activePage: string;
  onPageChange: (page: string, id?: number | string) => void;
  onOpenHelp?: () => void; 
}

const Navbar: React.FC<NavbarProps> = ({ activePage, onPageChange, onOpenHelp }) => {
  const navItems = [
    { id: 'home', label: 'Inicio' },
    { id: 'productividad', label: 'Productividad' },
    { id: 'cuadro-maestro', label: 'Cuadro Maestro' },
    { id: 'clasificador', label: 'Clasificador' },
    { id: 'grupos-investigacion', label: 'Grupos Investigación' },
    { id: 'proyectos-investigacion', label: 'Proyectos Investigación' },
    { id: 'actualiza', label: 'Actualizar' }
  ];

  return (
    <nav style={{
      backgroundColor: 'var(--primary-color)',
      padding: '0 var(--spacing-lg)',
      boxShadow: 'var(--shadow-sm)',
      width: '100%',
      overflowX: 'auto'
    }}>
      <div style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        gap: 'clamp(0.3rem, 1vw, 0.9rem)',
        maxWidth: '1400px',
        margin: '0 auto',
        width: 'max-content',
        minWidth: '100%',
        flexWrap: 'nowrap'
      }}>
        {navItems.map(item => (
          <button
            key={item.id}
            onClick={() => onPageChange(item.id)}
            data-tour={item.id === 'productividad' ? 'productividad-link' : undefined}
            style={{
              padding: '0.7rem clamp(0.35rem, 0.7vw, 0.7rem)',
              backgroundColor: 'transparent',
              color: 'var(--text-white)',
              border: 'none',
              cursor: 'pointer',
              fontSize: 'clamp(1.1rem, 1.3vw, 1.5rem)',
              fontWeight: activePage === item.id ? 'bold' : '500',
              borderBottom: activePage === item.id ? `3px solid var(--secondary-color)` : '3px solid transparent',
              transition: 'var(--transition)',
              whiteSpace: 'nowrap',
              flexShrink: 0
            }}
          >
            {item.label}
          </button>
        ))}
        
        <button
          onClick={onOpenHelp}
          data-tour="help-button"
          style={{
            padding: '0.7rem clamp(0.35rem, 0.7vw, 0.7rem)',
            backgroundColor: 'transparent',
            color: 'var(--text-white)',
            border: 'none',
            cursor: 'pointer',
            fontSize: 'clamp(1.1rem, 1.3vw, 1.5rem)',
            fontWeight: '500',
            borderBottom: '3px solid transparent',
            transition: 'var(--transition)',
            whiteSpace: 'nowrap',
            flexShrink: 0,
            display: 'flex',
            alignItems: 'center',
            gap: '0.3rem'
          }}
          title="Ayuda"
        >
          Ayuda
        </button>

        <CampanaAlertas onPageChange={onPageChange} />
      </div>
    </nav>
  );
};

export default Navbar;