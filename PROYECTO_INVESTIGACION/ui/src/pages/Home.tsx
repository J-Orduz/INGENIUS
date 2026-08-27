import React from 'react';
import LinkCard from '../components/LinkCard';
import '../styles/Home.css';

interface HomeProps {
  onNavigate: (page: string) => void;
}

const Home: React.FC<HomeProps> = () => {
  const links = [
    {
      id: 'unidad',
      title: 'Unidad de Investigación',
      description: 'Sitio web oficial de la Unidad de Investigación de la Facultad de Ingeniería. Conoce nuestros proyectos, investigadores y líneas de trabajo.',
      url: 'https://pi.udistrital.edu.co/Unidad-Ingenieria/',
      icon: './LogoUIFIPagWeb.png', 
      buttonText: 'Visitar sitio web →'
    },
    {
      id: 'sigud',
      title: 'SIGUD',
      description: 'Sistema de Información para la Gestión Universitaria Distrital. Accede a documentos, trámites y servicios administrativos.',
      url: 'https://udistrital.darumasoftware.com/app.php/staff/document/viewPublic?index=938',
      icon: './SIGUD.png',
      buttonText: 'Ingresar a SIGUD →'
    },
    {
      id: 'siciud',
      title: 'SICIUD',
      description: 'Sistema de Investigación Científica de la Universidad Distrital. Consulta convocatorias, grupos de investigación y producción científica.',
      url: 'https://siciud.udistrital.edu.co/',
      icon: './SICIUD.png',
      buttonText: 'Ingresar a SICIUD →'
    }
  ];

  return (
    <div className="home-container">
      <div className="container">
        {/* Banner de bienvenida */}
        <div className="welcome-banner">
          <h1>
            Unidad de Investigación
          </h1>
          <p className="welcome-subtitle">
            Bienvenido a la plataforma de gestión de la Unidad de Investigación de la Facultad de Ingeniería
          </p>
          <p className="welcome-text">
            Acceda a los sistemas y recursos disponibles
          </p>
        </div>

        {/* Grid de enlaces */}
        <div className="modules-grid">
          {links.map(link => (
            <LinkCard
              key={link.id}
              title={link.title}
              description={link.description}
              url={link.url}
              icon={link.icon}
              buttonText={link.buttonText}
            />
          ))}
        </div>
      </div>
    </div>
  );
};

export default Home;