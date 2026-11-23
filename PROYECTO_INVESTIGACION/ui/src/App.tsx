import { useState, useEffect } from 'react';
import Header from './components/Header';
import Navbar from './components/Navbar';
import Login from './pages/Login';
import { useAuth } from './auth/AuthContext';
import Home from './pages/Home';
import Productividad from './pages/Productividad';
import CuadroMaestroPrincipal from './pages/CuadroMaestro';
import CuadroMaestroProyecto from './pages/CuadroMaestroProyecto';
import CuadroMaestroFechas from './pages/CuadroMaestroFechas';
import Clasificador from './pages/Clasificador';
import Actualiza from './pages/Actualiza';
import GruposInvestigacion from './pages/GruposInvestigacion';
import ModificacionManual from './pages/ModificacionManual';
import ModificacionProductos from './pages/ModificacionProductos';
import ModificacionProyectos from './pages/ModificacionProyectos';
import ModificacionVigencia from './pages/ModificacionVigencia';
import ModificacionSemilleros from './pages/ModificacionSemilleros';
import ModificacionInvestigadores from './pages/ModificacionInvestigadores';
import ModificacionProyectosInvestigacion from './pages/ModificacionProyectosInvestigacion';
import ProyectosInvestigacion from './pages/ProyectosInvestigacion';
import EstadisticasProyectos from './pages/EstadisticasProyectos';
import ProyectoInvestigacionDetalle from './pages/ProyectoInvestigacionDetalle';
import Configuracion from './pages/Configuracion';
import Ayuda from './components/Ayuda';
import { apiObtenerPaleta, aplicarPaleta } from './services/apiConfig';
import './styles/variables.css';

function App() {
  const { estado, puedeActualizar, puedeConfigurar } = useAuth();
  const [currentPage, setCurrentPage] = useState('home');
  const [selectedProyectoId, setSelectedProyectoId] = useState<number | undefined>();
  const [selectedAnioInicio, setSelectedAnioInicio] = useState<number | undefined>();
  const [selectedAnioFin, setSelectedAnioFin] = useState<number | undefined>();
  const [selectedProyectoInvId, setSelectedProyectoInvId] = useState<string>('');

  // Estados para el componente de ayuda
  const [showAyuda, setShowAyuda] = useState(false);
  const [pendingTour, setPendingTour] = useState<string | null>(null);

  // Al cambiar de página, volver arriba (el scroll se conserva entre vistas
  // porque la navegación es por estado y no hay cambio de ruta)
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [currentPage]);

  // Paleta de colores: al montar se aplica la paleta guardada por el Admin
  // (si no hay, el GET devuelve la original de variables.css y no cambia
  // nada). Público: no requiere sesión.
  useEffect(() => {
    apiObtenerPaleta()
      .then((paleta) => aplicarPaleta(paleta.colores))
      .catch(() => undefined); // sin backend: se usa la paleta de variables.css
  }, []);

  const handleNavigate = (page: string, id?: number | string, anioInicio?: number, anioFin?: number) => {
    setCurrentPage(page);
    
    // Actualizar ID del proyecto
    if (id !== undefined) {
      if (typeof id === 'number') {
        setSelectedProyectoId(id);
      } else if (typeof id === 'string') {
        setSelectedProyectoInvId(id);
      }
    }
    
    // Actualizar años (permitir undefined explícitamente)
    setSelectedAnioInicio(anioInicio);
    setSelectedAnioFin(anioFin);

    if (pendingTour) {
      setTimeout(() => {
        // Disparar evento para iniciar el tour en la página correspondiente
        window.dispatchEvent(new CustomEvent('startTour', { detail: { tourId: pendingTour } }));
        setPendingTour(null);
      }, 500);
    }
  };

  const handleCloseHelp = () => {
    setShowAyuda(false);
  };

  const handleOpenHelp = () => {
    setShowAyuda(true);
  };

  const handleStartTour = (tourId: string) => {
    // Verificar si estamos en la página correcta
    const tourPages: { [key: string]: string } = {
      'consultar-productos': 'productividad',
      'observar-cuadros-maestros': 'cuadro-maestro',
      'consultar-revista-issn': 'clasificador',
      'buscar-grupos-investigacion': 'grupos-investigacion',
      'modificar-datos-grupo': 'actualiza',
      'actualizar-productos-grupos': 'actualiza'
    };
    
    const targetPage = tourPages[tourId];
    
    if (currentPage === targetPage) {
      // Ya estamos en la página correcta, iniciar tour inmediatamente
      setTimeout(() => {
        window.dispatchEvent(new CustomEvent('startTour', { detail: { tourId } }));
      }, 300);
    } else {
      // Navegar a la página y guardar el tour pendiente
      setPendingTour(tourId);
      handleNavigate(targetPage);
    }
  };

  const renderPage = () => {
    switch (currentPage) {
      case 'home':
        return <Home onNavigate={handleNavigate} />;
      case 'productividad':
        return <Productividad onNavigate={handleNavigate} />;
      case 'cuadro-maestro':
        return <CuadroMaestroPrincipal onNavigate={handleNavigate} />;
      case 'cuadro-maestro-proyecto':
        return <CuadroMaestroProyecto onNavigate={handleNavigate} idProyecto={selectedProyectoId!} />;
      case 'cuadro-maestro-fechas':
        return (
          <CuadroMaestroFechas 
            onNavigate={handleNavigate} 
            idProyecto={selectedProyectoId!} 
            anioInicio={selectedAnioInicio!}
            anioFin={selectedAnioFin}
          />
        );
      case 'clasificador':
        return <Clasificador onNavigate={handleNavigate} />;
      case 'actualiza':
        // Solo Admin/SuperAdmin actualizan datos (el resto de roles no debe
        // llegar aquí: la navbar oculta la opción).
        return puedeActualizar ? <Actualiza onNavigate={handleNavigate} /> : <Home onNavigate={handleNavigate} />;
      case 'grupos-investigacion':
        return <GruposInvestigacion onNavigate={handleNavigate} />;
      case 'modificacion-manual':
        return <ModificacionManual onNavigate={handleNavigate} />;
      case 'modificacion-productos':
        return <ModificacionProductos onNavigate={handleNavigate} />;
      case 'modificacion-vigencia':
        return <ModificacionVigencia onNavigate={handleNavigate} />;
      case 'modificacion-proyectos':
        return <ModificacionProyectos onNavigate={handleNavigate} />;
      case 'modificacion-semilleros':
        return <ModificacionSemilleros onNavigate={handleNavigate} />;
      case 'modificacion-investigadores':
        return <ModificacionInvestigadores onNavigate={handleNavigate} />;
      case 'modificacion-proyectos-inv':
        return <ModificacionProyectosInvestigacion onNavigate={handleNavigate} />;
      case 'proyectos-investigacion':
        return <ProyectosInvestigacion onNavigate={handleNavigate} />;
      case 'estadisticas-proyectos':
        return <EstadisticasProyectos onNavigate={handleNavigate} />;
      case 'proyecto-investigacion-detalle':
        return <ProyectoInvestigacionDetalle onNavigate={handleNavigate} idProyecto={selectedProyectoInvId} />;
      case 'configuracion':
        // Admin/SuperAdmin personalizan la app (la rueda solo se muestra a
        // ellos y el backend responde 403 al resto); el SuperAdmin además
        // gestiona usuarios desde el dashboard.
        return puedeConfigurar ? (
          <Configuracion onNavigate={handleNavigate} />
        ) : (
          <Home onNavigate={handleNavigate} />
        );
      default:
        return <Home onNavigate={handleNavigate} />;
    }
  };

  // Sin sesión (o aún restaurándola) no se muestra la aplicación.
  if (estado === 'cargando') {
    return (
      <div className="login-pantalla">
        <div className="login-cargando">
          <img src="./logo_UIFI.png" alt="UIFI" />
          <p>Cargando…</p>
        </div>
      </div>
    );
  }

  if (estado === 'sin-sesion') {
    return <Login />;
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', width: '100%' }}>
      <Header />
      <Navbar
        activePage={currentPage}
        onPageChange={handleNavigate}
        onOpenHelp={handleOpenHelp}
        onOpenConfig={() => handleNavigate('configuracion')}
      />
      <main style={{ flex: 1, width: '100%' }}>
        {renderPage()}
      </main>
      <footer style={{ backgroundColor: 'var(--primary-color)', color: 'var(--text-white)', textAlign: 'center', padding: 'var(--spacing-md)', marginTop: 'var(--spacing-xl)', width: '100%' }}>
        <p>© 2026 Juan David Orduz Sastoque. Desarrollado para la Unidad de Investigación - Facultad de Ingeniería.</p>
        <p> Asesoría en diseño e identidad gráfica: Ingeniero Camilo Andrés Galindo.</p>
      </footer>
      {/* Componente de ayuda */}
      <Ayuda 
        isOpen={showAyuda}
        onClose={handleCloseHelp}
        onStartTour={handleStartTour}
      />
    </div>
  );
}

export default App;