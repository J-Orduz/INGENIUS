import React, { useState } from 'react';
import Header from './components/Header';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import Productividad from './pages/Productividad';
import CuadroMaestro from './pages/CuadroMaestro';
import CuadroPorGrupo from './pages/CuadroPorGrupo';
import Clasificador from './pages/Clasificador';
import Actualiza from './pages/Actualiza';
import './styles/variables.css';

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [selectedGrupoId, setSelectedGrupoId] = useState<number | undefined>();

  const handleNavigate = (page: string, idGrupo?: number) => {
    setCurrentPage(page);
    if (idGrupo) {
      setSelectedGrupoId(idGrupo);
    }
  };

  const renderPage = () => {
    switch (currentPage) {
      case 'home':
        return <Home onNavigate={handleNavigate} />;
      case 'productividad':
        return <Productividad onNavigate={handleNavigate} />;
      case 'cuadro-maestro':
        return <CuadroMaestro onNavigate={handleNavigate} />;
      case 'cuadro-por-grupo':
        return <CuadroPorGrupo onNavigate={handleNavigate} />;
      case 'clasificador':
        return <Clasificador onNavigate={handleNavigate} />;
      case 'actualiza':
        return <Actualiza onNavigate={handleNavigate} />;
      default:
        return <Home onNavigate={handleNavigate} />;
    }
  };

  return (
    <div style={{ 
      display: 'flex', 
      flexDirection: 'column', 
      minHeight: '100vh',
      width: '100%'
    }}>
      <Header />
      <Navbar activePage={currentPage} onPageChange={handleNavigate} />
      <main style={{ 
        flex: 1,
        width: '100%'
      }}>
        {renderPage()}
      </main>
      <footer style={{
        backgroundColor: 'var(--primary-color)',
        color: 'var(--text-white)',
        textAlign: 'center',
        padding: 'var(--spacing-md)',
        marginTop: 'var(--spacing-xl)',
        width: '100%'
      }}>
        <p>© 2026 Juan David Orduz Sastoque. Desarrollado para la Unidad de Investigación - Facultad de Ingeniería.</p>
      </footer>
    </div>
  );
}

export default App;