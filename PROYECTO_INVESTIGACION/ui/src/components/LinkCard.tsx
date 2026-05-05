import React from 'react';
import '../styles/LinkCard.css';

interface LinkCardProps {
  title: string;
  description: string;
  url: string;
  icon: string;
  buttonText?: string;
}

const LinkCard: React.FC<LinkCardProps> = ({ title, description, url, icon, buttonText = 'Visitar sitio →' }) => {
  const handleClick = () => {
    window.open(url, '_blank', 'noopener,noreferrer');
  };

  return (
    <div className="link-card">
      <div className="link-card-header">
        <div className="link-icon">
          <img 
            src={icon} 
            alt={title}   
            style={{ width: '50%', height: '50%', objectFit: 'contain' }} 
          />
        </div>
        <h3 className="link-title">{title}</h3>
      </div>
      <div className="link-card-content">
        <p className="link-description">{description}</p>
      </div>
      <div className="link-card-footer">
        <button onClick={handleClick} className="link-button">
          {buttonText}
        </button>
      </div>
    </div>
  );
};

export default LinkCard;