import React, { useState } from 'react';
import Header from './components/Header';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import Productividad from './pages/Productividad';
import CuadroMaestroPrincipal from './pages/CuadroMaestro';
import CuadroMaestroProyecto from './pages/CuadroMaestroProyecto';
import Clasificador from './pages/Clasificador';
import Actualiza from './pages/Actualiza';
import GruposInvestigacion from './pages/GruposInvestigacion';
import './styles/variables.css';

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [selectedProyectoId, setSelectedProyectoId] = useState<number | undefined>();

  const handleNavigate = (page: string, id?: number) => {
    setCurrentPage(page);
    if (id) {
      setSelectedProyectoId(id);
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
      case 'clasificador':
        return <Clasificador onNavigate={handleNavigate} />;
      case 'actualiza':
        return <Actualiza onNavigate={handleNavigate} />;
      case 'grupos-investigacion':
        return <GruposInvestigacion onNavigate={handleNavigate} />;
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