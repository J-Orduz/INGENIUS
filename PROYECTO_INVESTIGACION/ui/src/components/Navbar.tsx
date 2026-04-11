import React, { useState } from 'react';

interface NavbarProps {
  activePage: string;
  onPageChange: (page: string, idGrupo?: number) => void;
}

const Navbar: React.FC<NavbarProps> = ({ activePage, onPageChange }) => {
  const [showCuadroMenu, setShowCuadroMenu] = useState(false);

  const navItems = [
    { id: 'home', label: 'Inicio' },
    { id: 'productividad', label: 'Productividad' },
    { 
      id: 'cuadro-maestro', 
      label: 'Cuadro Maestro',
      hasSubmenu: true,
      submenu: [
        { id: 'cuadro-maestro', label: '📊 General' },
        { id: 'cuadro-por-grupo', label: '👥 Por Grupo' }
      ]
    },
    { id: 'clasificador', label: 'Clasificador' },
    { id: 'actualiza', label: 'Actualizar' }
  ];

  const handleMouseEnter = () => {
    setShowCuadroMenu(true);
  };

  const handleMouseLeave = () => {
    setShowCuadroMenu(false);
  };

  const handleSubmenuClick = (pageId: string) => {
    onPageChange(pageId);
    setShowCuadroMenu(false);
  };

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
          <div
            key={item.id}
            style={{ position: 'relative' }}
            onMouseEnter={item.hasSubmenu ? handleMouseEnter : undefined}
            onMouseLeave={item.hasSubmenu ? handleMouseLeave : undefined}
          >
            <button
              onClick={() => !item.hasSubmenu && onPageChange(item.id)}
              style={{
                padding: '0.8rem clamp(0.8rem, 2vw, 1.2rem)',
                backgroundColor: 'transparent',
                color: 'var(--text-white)',
                border: 'none',
                cursor: 'pointer',
                fontSize: 'clamp(1rem, 2vw, 1.25rem)',
                fontWeight: activePage === item.id || (item.hasSubmenu && activePage.startsWith('cuadro')) ? 'bold' : '500',
                borderBottom: (activePage === item.id || (item.hasSubmenu && activePage.startsWith('cuadro'))) ? `3px solid var(--secondary-color)` : '3px solid transparent',
                transition: 'var(--transition)',
                whiteSpace: 'nowrap',
                display: 'flex',
                alignItems: 'center',
                gap: '4px'
              }}
              onMouseEnter={(e) => {
                if (activePage !== item.id) {
                  e.currentTarget.style.borderBottomColor = 'var(--secondary-color)';
                  e.currentTarget.style.opacity = '0.8';
                }
              }}
              onMouseLeave={(e) => {
                if (activePage !== item.id && !showCuadroMenu) {
                  e.currentTarget.style.borderBottomColor = 'transparent';
                  e.currentTarget.style.opacity = '1';
                }
              }}
            >
              {item.label}
              {item.hasSubmenu && (
                <span style={{ fontSize: '0.8rem' }}>▼</span>
              )}
            </button>

            {/* Submenú */}
            {item.hasSubmenu && showCuadroMenu && (
              <div
                style={{
                  position: 'absolute',
                  top: '100%',
                  left: '0',
                  backgroundColor: 'var(--bg-white)',
                  borderRadius: 'var(--border-radius-sm)',
                  boxShadow: 'var(--shadow-lg)',
                  minWidth: '200px',
                  zIndex: 1000,
                  overflow: 'hidden',
                  marginTop: '4px'
                }}
                onMouseEnter={handleMouseEnter}
                onMouseLeave={handleMouseLeave}
              >
                {item.submenu?.map(subitem => (
                  <button
                    key={subitem.id}
                    onClick={() => handleSubmenuClick(subitem.id)}
                    style={{
                      width: '100%',
                      padding: 'var(--spacing-sm) var(--spacing-md)',
                      backgroundColor: 'transparent',
                      border: 'none',
                      textAlign: 'left',
                      cursor: 'pointer',
                      fontSize: '0.95rem',
                      color: 'var(--text-dark)',
                      transition: 'var(--transition)',
                      borderLeft: activePage === subitem.id ? `3px solid var(--secondary-color)` : '3px solid transparent'
                    }}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.backgroundColor = 'var(--accent-color)';
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.backgroundColor = 'transparent';
                    }}
                  >
                    {subitem.label}
                  </button>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </nav>
  );
};

export default Navbar;