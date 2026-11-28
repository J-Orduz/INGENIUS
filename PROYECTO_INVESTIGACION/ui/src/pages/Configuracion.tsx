// Configuración: dashboard con las tarjetas de personalización visual
// (paleta de colores, imágenes generales, íconos de interfaz) y acceso a
// la modificación de imágenes de Proyectos Curriculares. El SuperAdmin
// además ve la tarjeta de Gestión de Usuarios.

import { useState } from 'react';
import { useAuth } from '../auth/AuthContext';
import { esSuperAdmin } from '../auth/tipos';
import ConfiguracionUsuarios from './ConfiguracionUsuarios';
import ConfiguracionPaleta from './ConfiguracionPaleta';
import ConfiguracionImagenes from './ConfiguracionImagenes';
import '../styles/Configuracion.css';

interface Props {
  onNavigate: (page: string) => void;
}

type Vista =
  | { tipo: 'inicio' }
  | { tipo: 'usuarios' }
  | { tipo: 'paleta' }
  | { tipo: 'imagenes'; categoria: 'general' | 'icono' };

const Configuracion: React.FC<Props> = ({ onNavigate }) => {
  const { sesion } = useAuth();
  const [vista, setVista] = useState<Vista>({ tipo: 'inicio' });

  if (vista.tipo === 'usuarios') {
    return <ConfiguracionUsuarios onVolver={() => setVista({ tipo: 'inicio' })} />;
  }

  if (vista.tipo === 'paleta') {
    return <ConfiguracionPaleta onVolver={() => setVista({ tipo: 'inicio' })} />;
  }

  if (vista.tipo === 'imagenes') {
    return (
      <ConfiguracionImagenes
        categoria={vista.categoria}
        onVolver={() => setVista({ tipo: 'inicio' })}
      />
    );
  }

  const esSuper = esSuperAdmin(sesion?.user.rol);

  const tarjetas = [
    {
      id: 'paleta',
      imagen: './PaletaColores.png',
      titulo: 'Paleta de Colores de la Aplicación',
      descripcion:
        'Revisa los colores actuales de la aplicación, cámbialos con vista previa y ' +
        'guárdalos. Incluye la opción de restablecer a la paleta original.',
      onClick: () => setVista({ tipo: 'paleta' }),
    },
    {
      id: 'imagenes-generales',
      imagen: './ImagenesGenerales.png',
      titulo: 'Imágenes generales',
      descripcion:
        'Fondo y logos de la aplicación: fondo.png, logo_ud.png, logo_UIFI.png, ' +
        'LogoUIFIPagWeb.png, SICIUD.png y SIGUD.png.',
      onClick: () => setVista({ tipo: 'imagenes', categoria: 'general' }),
    },
    {
      id: 'iconos',
      imagen: './IconosGUI.png',
      titulo: 'Íconos de Interfaz de Usuario',
      descripcion:
        'Íconos usados en tarjetas, tablas y gráficos (Artículo, Libro, Excel, Lupa, ' +
        'Modificación, Ver gráfico y los demás de la aplicación).',
      onClick: () => setVista({ tipo: 'imagenes', categoria: 'icono' }),
    },
    {
      id: 'proyectos-curriculares',
      imagen: './ImagenesPC.png',
      titulo: 'Imágenes Proyectos Curriculares',
      descripcion:
        'Administra las imágenes de la página de Modificación de Proyectos Curriculares.',
      onClick: () => onNavigate('modificacion-proyectos'),
    },
  ];

  if (esSuper) {
    tarjetas.push({
      id: 'usuarios',
      imagen: './GestionUsuarios.png',
      titulo: 'Gestión de Usuarios',
      descripcion:
        'Administra los usuarios del sistema: rol, contraseña, foto y eliminación.',
      onClick: () => setVista({ tipo: 'usuarios' }),
    });
  }

  return (
    <div className="cfg-pantalla">
      <div className="cfg-tarjeta cfg-tarjeta-ancho">
        <h1 className="cfg-titulo">Configuración</h1>
        <p className="cfg-descripcion">
          Personaliza la apariencia de la aplicación{esSuper ? ' y gestiona sus usuarios' : ''}.
        </p>

        <div className="cfg-cards">
          {tarjetas.map((tarjeta) => (
            <button
              key={tarjeta.id}
              type="button"
              className="cfg-card"
              onClick={tarjeta.onClick}
            >
              <span className="cfg-card-icono" aria-hidden="true">
                <img src={tarjeta.imagen} alt="" />
              </span>
              <span className="cfg-card-texto">
                <strong className="cfg-card-titulo">{tarjeta.titulo}</strong>
                <span className="cfg-card-desc">{tarjeta.descripcion}</span>
              </span>
              <span className="cfg-card-flecha" aria-hidden="true">
                ›
              </span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Configuracion;
