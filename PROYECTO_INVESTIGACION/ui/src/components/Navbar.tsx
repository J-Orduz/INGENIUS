import React from 'react';

interface NavbarProps {
  activePage: string;
  onPageChange: (page: string) => void;
}

const Navbar: React.FC<NavbarProps> = ({ activePage, onPageChange }) => {
  const navItems = [
    { id: 'home', label: 'Inicio' },
    { id: 'productividad', label: 'Productividad' },
    { id: 'cuadro-maestro', label: 'Cuadro Maestro' },
    { id: 'clasificador', label: 'Clasificador' },
    { id: 'actualiza', label: 'Actualiza' }
  ];

  return (
    <nav style={{
      backgroundColor: 'var(--primary-color)',
      padding: '0 var(--spacing-md)',
      boxShadow: 'var(--shadow-sm)'
    }}>
      <div className="container" style={{
        display: 'flex',
        justifyContent: 'center',
        gap: 'var(--spacing-lg)'
      }}>
        {navItems.map(item => (
          <button
            key={item.id}
            onClick={() => onPageChange(item.id)}
            style={{
              padding: 'var(--spacing-sm) var(--spacing-md)',
              backgroundColor: 'transparent',
              color: 'var(--text-white)',
              border: 'none',
              cursor: 'pointer',
              fontSize: '1.2rem',
              fontWeight: activePage === item.id ? 'bold' : 'normal',
              borderBottom: activePage === item.id ? `3px solid var(--secondary-color)` : '3px solid transparent',
              transition: 'var(--transition)'
            }}
            onMouseEnter={(e) => {
              if (activePage !== item.id) {
                e.currentTarget.style.borderBottomColor = 'var(--secondary-color)';
                e.currentTarget.style.opacity = '0.8';
              }
            }}
            onMouseLeave={(e) => {
              if (activePage !== item.id) {
                e.currentTarget.style.borderBottomColor = 'transparent';
                e.currentTarget.style.opacity = '1';
              }
            }}
          >
            {item.label}
          </button>
        ))}
      </div>
    </nav>
  );
};

export default Navbar;