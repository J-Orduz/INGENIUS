import React, { useState } from 'react';
import Header from './components/Header';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import Productividad from './pages/Productividad';
import CuadroMaestro from './pages/CuadroMaestro';
import Clasificador from './pages/Clasificador';
import Actualiza from './pages/Actualiza';
import './styles/variables.css';

function App() {
  const [currentPage, setCurrentPage] = useState('home');

  const renderPage = () => {
    switch (currentPage) {
      case 'home':
        return <Home onNavigate={setCurrentPage} />;
      case 'productividad':
        return <Productividad onNavigate={setCurrentPage} />;
      case 'cuadro-maestro':
        return <CuadroMaestro onNavigate={setCurrentPage} />;
      case 'clasificador':
        return <Clasificador onNavigate={setCurrentPage} />;
      case 'actualiza':
        return <Actualiza onNavigate={setCurrentPage} />;
      default:
        return <Home onNavigate={setCurrentPage} />;
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <Header />
      <Navbar activePage={currentPage} onPageChange={setCurrentPage} />
      <main style={{ flex: 1 }}>
        {renderPage()}
      </main>
      <footer style={{
        backgroundColor: 'var(--primary-color)',
        color: 'var(--text-white)',
        textAlign: 'center',
        padding: 'var(--spacing-md)',
        marginTop: 'var(--spacing-xl)'
      }}>
        <p>© 2026 Juan David Orduz Sastoque. Desarrollado para la Unidad de Investigación - Facultad de Ingeniería.</p>
      </footer>
    </div>
  );
}

export default App;