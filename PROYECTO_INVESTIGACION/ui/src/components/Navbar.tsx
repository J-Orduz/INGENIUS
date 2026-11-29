import React, { useState, useRef, useEffect } from 'react';
import CampanaAlertas from './CampanaAlertas';
import { useAuth } from '../auth/AuthContext';
import { AVATAR_POR_DEFECTO } from '../auth/tipos';
import { urlFotoUsuario } from '../services/apiUsuarios';
import '../styles/Navbar.css';

interface NavbarProps {
  activePage: string;
  onPageChange: (page: string, id?: number | string) => void;
  onOpenHelp?: () => void;
  /** Destino de la rueda de configuración (solo SuperAdmin). */
  onOpenConfig?: () => void;
}

const ETIQUETAS_ROL: Record<string, string> = {
  INVITADO: 'Invitado',
  ADMIN: 'Administrador',
  SUPERADMIN: 'Super Administrador',
};

const Navbar: React.FC<NavbarProps> = ({ activePage, onPageChange, onOpenHelp, onOpenConfig }) => {
  const { sesion, puedeActualizar, puedeConfigurar, cerrarSesion } = useAuth();

  const navItems = [
    { id: 'home', label: 'Inicio' },
    { id: 'productividad', label: 'Productividad' },
    { id: 'cuadro-maestro', label: 'Cuadro Maestro' },
    { id: 'clasificador', label: 'Clasificador' },
    { id: 'grupos-investigacion', label: 'Grupos Investigación' },
    { id: 'proyectos-investigacion', label: 'Proyectos Investigación' },
    // "Actualizar" es exclusivo de Admin y SuperAdmin.
    ...(puedeActualizar ? [{ id: 'actualiza', label: 'Actualizar' }] : []),
  ];

  // Desplegable de "Proyectos Investigación": 
  // se abre al pasar el cursor o al hacer click (queda fijado) y se cierra al salir, al elegir una opción o al hacer click en cualquier otra parte.
  const [menuHover, setMenuHover] = useState(false);
  const [menuFijado, setMenuFijado] = useState(false);
  const [menuPos, setMenuPos] = useState<{ top: number; left: number } | null>(null);
  const wrapperRef = useRef<HTMLDivElement>(null);
  const botonProyectosRef = useRef<HTMLButtonElement>(null);

  const menuAbierto = menuHover || menuFijado;
  const proyectosActivo = activePage === 'proyectos-investigacion' || activePage === 'estadisticas-proyectos';

  // Posicionar el menú justo debajo del botón
  useEffect(() => {
    if (menuAbierto && botonProyectosRef.current) {
      const r = botonProyectosRef.current.getBoundingClientRect();
      setMenuPos({ top: r.bottom, left: r.left + r.width / 2 });
    }
  }, [menuAbierto]);

  // Click fuera del contenedor: suelta el menú fijado.
  useEffect(() => {
    const cerrarPorClickFuera = (e: MouseEvent) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target as Node)) {
        setMenuFijado(false);
        setMenuHover(false);
      }
    };
    document.addEventListener('mousedown', cerrarPorClickFuera);
    return () => document.removeEventListener('mousedown', cerrarPorClickFuera);
  }, []);

  // Al hacer scroll el botón se mueve y el menú fixed quedaría desalineado.
  useEffect(() => {
    if (!menuAbierto) return;
    const cerrarPorScroll = () => {
      setMenuFijado(false);
      setMenuHover(false);
    };
    window.addEventListener('scroll', cerrarPorScroll, true);
    return () => window.removeEventListener('scroll', cerrarPorScroll, true);
  }, [menuAbierto]);

  const alternarFijado = () => {
    if (menuFijado) {
      setMenuFijado(false);
      setMenuHover(false);
    } else {
      setMenuFijado(true);
    }
  };

  // Menú del avatar (derecha): usuario, configuración (Admin/SuperAdmin) y
  // cerrar sesión. Se posiciona fijo bajo el círculo y se cierra al hacer
  // click fuera o al elegir una opción.
  const [menuUsuario, setMenuUsuario] = useState(false);
  const [usuarioPos, setUsuarioPos] = useState<{ top: number; left: number } | null>(null);
  const avatarRef = useRef<HTMLButtonElement>(null);
  const contenedorRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (menuUsuario && avatarRef.current) {
      const r = avatarRef.current.getBoundingClientRect();
      setUsuarioPos({ top: r.bottom + 8, left: r.left + r.width / 2 });
    }
  }, [menuUsuario]);

  useEffect(() => {
    if (!menuUsuario) return;
    const cerrar = (e: MouseEvent) => {
      // El menú vive dentro del mismo contenedor que el avatar: si el
      // mousedown cae ahí dentro, no se cierra (así el click del item
      // llega antes de desmontar el menú).
      if (contenedorRef.current && !contenedorRef.current.contains(e.target as Node)) {
        setMenuUsuario(false);
      }
    };
    const cerrarConEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setMenuUsuario(false);
    };
    const cerrarPorScroll = () => setMenuUsuario(false);
    document.addEventListener('mousedown', cerrar);
    document.addEventListener('keydown', cerrarConEscape);
    window.addEventListener('scroll', cerrarPorScroll, true);
    return () => {
      document.removeEventListener('mousedown', cerrar);
      document.removeEventListener('keydown', cerrarConEscape);
      window.removeEventListener('scroll', cerrarPorScroll, true);
    };
  }, [menuUsuario]);

  const irAConfiguracion = () => {
    setMenuUsuario(false);
    if (onOpenConfig) {
      onOpenConfig();
    } else {
      // Destino pendiente de definir por el usuario.
      alert('Configuración: próximamente.');
    }
  };

  const salir = async () => {
    setMenuUsuario(false);
    await cerrarSesion();
  };

  const elegirOpcion = (page: string) => {
    setMenuFijado(false);
    setMenuHover(false);
    onPageChange(page);
  };

  const estiloBoton = (activo: boolean): React.CSSProperties => ({
    padding: '0.7rem clamp(0.35rem, 0.7vw, 0.7rem)',
    backgroundColor: 'transparent',
    color: 'var(--text-white)',
    border: 'none',
    cursor: 'pointer',
    fontSize: 'clamp(1.1rem, 1.3vw, 1.5rem)',
    fontWeight: activo ? 'bold' : '500',
    borderBottom: activo ? '3px solid var(--secondary-color)' : '3px solid transparent',
    transition: 'var(--transition)',
    whiteSpace: 'nowrap',
    flexShrink: 0
  });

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
          item.id === 'proyectos-investigacion' ? (
            <div
              key={item.id}
              ref={wrapperRef}
              className="nav-item-desplegable"
              onMouseEnter={() => setMenuHover(true)}
              onMouseLeave={() => setMenuHover(false)}
            >
              <button
                ref={botonProyectosRef}
                onClick={alternarFijado}
                aria-haspopup="menu"
                aria-expanded={menuAbierto}
                data-tour="proyectos-investigacion-navbar"
                style={estiloBoton(proyectosActivo)}
              >
                {item.label}
                <span className={`nav-flecha ${menuAbierto ? 'girada' : ''}`}>▾</span>
              </button>

              {menuAbierto && menuPos && (
                <div
                  className="nav-menu"
                  role="menu"
                  style={{ top: menuPos.top, left: menuPos.left }}
                >
                  <button
                    role="menuitem"
                    className={`nav-menu-opcion ${activePage === 'proyectos-investigacion' ? 'activa' : ''}`}
                    data-tour="detalle-proyectos-menuitem"
                    onClick={() => elegirOpcion('proyectos-investigacion')}
                  >
                    Detalle Proyectos
                  </button>
                  <button
                    role="menuitem"
                    className={`nav-menu-opcion ${activePage === 'estadisticas-proyectos' ? 'activa' : ''}`}
                    data-tour="estadisticas-menuitem"
                    onClick={() => elegirOpcion('estadisticas-proyectos')}
                  >
                    Estadísticas
                  </button>
                </div>
              )}
            </div>
          ) : (
            <button
              key={item.id}
              onClick={() => onPageChange(item.id)}
              data-tour={item.id === 'productividad' ? 'productividad-link' : item.id === 'actualiza' ? 'actualizar-link' : undefined}
              style={estiloBoton(activePage === item.id)}
            >
              {item.label}
            </button>
          )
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

        {/* Avatar + menú de usuario (derecha) */}
        <div className="nav-usuario" ref={contenedorRef}>
          <button
            ref={avatarRef}
            className="nav-avatar"
            onClick={() => setMenuUsuario((abierto) => !abierto)}
            aria-haspopup="menu"
            aria-expanded={menuUsuario}
            data-tour="user-icon"
            title={sesion?.user.username}
          >
            <img
              // foto_url es relativa al backend (/api/usuarios/{id}/foto):
              // sin el prefijo el navegador la pediría a Vite (404) y el
              // onError dejaría el avatar por defecto. data:/http pasan tal cual.
              src={urlFotoUsuario(sesion?.user.foto_url)}
              alt={sesion?.user.username || 'Usuario'}
              onError={(e) => {
                (e.currentTarget as HTMLImageElement).src = AVATAR_POR_DEFECTO;
              }}
            />
          </button>

          {menuUsuario && usuarioPos && (
            <div
              className="menu-usuario"
              role="menu"
              style={{ top: usuarioPos.top, left: usuarioPos.left }}
            >
              <div className="menu-usuario-cabecera">
                <strong>{sesion?.user.username}</strong>
                <span>{ETIQUETAS_ROL[sesion?.user.rol ?? 'INVITADO']}</span>
              </div>

              {puedeConfigurar && (
                <button role="menuitem" className="menu-usuario-opcion" data-tour="configuracion-link" onClick={irAConfiguracion}>
                  ⚙ Configuración
                </button>
              )}

              <button role="menuitem" className="menu-usuario-opcion peligro" onClick={salir}>
                Cerrar sesión
              </button>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
