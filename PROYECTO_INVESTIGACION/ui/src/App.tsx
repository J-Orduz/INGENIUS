import { useState } from 'react';
import Header from './components/Header';
import Navbar from './components/Navbar';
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
import './styles/variables.css';

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [selectedProyectoId, setSelectedProyectoId] = useState<number | undefined>();
  const [selectedAnioInicio, setSelectedAnioInicio] = useState<number | undefined>();
  const [selectedAnioFin, setSelectedAnioFin] = useState<number | undefined>();

 const handleNavigate = (page: string, id?: number, anioInicio?: number, anioFin?: number) => {
    setCurrentPage(page);
    
    // Actualizar ID del proyecto
    if (id !== undefined) {
      setSelectedProyectoId(id);
    }
    
    // Actualizar años (permitir undefined explícitamente)
    setSelectedAnioInicio(anioInicio);
    setSelectedAnioFin(anioFin);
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
        return <Actualiza onNavigate={handleNavigate} />;
      case 'grupos-investigacion':
        return <GruposInvestigacion onNavigate={handleNavigate} />;
      case 'modificacion-manual':
        return <ModificacionManual onNavigate={handleNavigate} />;
      case 'modificacion-productos':
        return <ModificacionProductos onNavigate={handleNavigate} />;
      default:
        return <Home onNavigate={handleNavigate} />;
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', width: '100%' }}>
      <Header />
      <Navbar activePage={currentPage} onPageChange={handleNavigate} />
      <main style={{ flex: 1, width: '100%' }}>
        {renderPage()}
      </main>
      <footer style={{ backgroundColor: 'var(--primary-color)', color: 'var(--text-white)', textAlign: 'center', padding: 'var(--spacing-md)', marginTop: 'var(--spacing-xl)', width: '100%' }}>
        <p>© 2026 Juan David Orduz Sastoque. Desarrollado para la Unidad de Investigación - Facultad de Ingeniería.</p>
        <p> Asesoría: Ingeniero Camilo Andrés Galindo</p>
      </footer>
    </div>
  );
}

export default App;