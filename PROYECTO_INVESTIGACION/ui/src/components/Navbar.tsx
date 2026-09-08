import React from 'react';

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
      width: '100%'
    }}>
      <div style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        gap: 'clamp(1rem, 3vw, 2.5rem)',
        maxWidth: '1400px',
        margin: '0 auto',
        width: '100%',
        flexWrap: 'wrap'
      }}>
        {navItems.map(item => (
          <button
            key={item.id}
            onClick={() => onPageChange(item.id)}
            data-tour={item.id === 'productividad' ? 'productividad-link' : undefined}
            style={{
              padding: '0.8rem clamp(0.8rem, 2vw, 1.2rem)',
              backgroundColor: 'transparent',
              color: 'var(--text-white)',
              border: 'none',
              cursor: 'pointer',
              fontSize: 'clamp(1rem, 2vw, 1.25rem)',
              fontWeight: activePage === item.id ? 'bold' : '500',
              borderBottom: activePage === item.id ? `3px solid var(--secondary-color)` : '3px solid transparent',
              transition: 'var(--transition)',
              whiteSpace: 'nowrap'
            }}
          >
            {item.label}
          </button>
        ))}
        
        <button
          onClick={onOpenHelp}
          data-tour="help-button"
          style={{
            padding: '0.8rem clamp(0.8rem, 2vw, 1.2rem)',
            backgroundColor: 'transparent',
            color: 'var(--text-white)',
            border: 'none',
            cursor: 'pointer',
            fontSize: 'clamp(1rem, 2vw, 1.25rem)',
            fontWeight: '500',
            borderBottom: '3px solid transparent',
            transition: 'var(--transition)',
            whiteSpace: 'nowrap',
            display: 'flex',
            alignItems: 'center',
            gap: '0.3rem'
          }}
          title="Ayuda"
        >
          Ayuda
        </button>
      </div>
    </nav>
  );
};

export default Navbar;