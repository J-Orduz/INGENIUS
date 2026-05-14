import React from 'react';
import '../styles/UpdateCard.css';

interface UpdateCardProps {
  title: string;
  description: string;
  icon: string;
  buttonText: string;
  onClick: () => void;
  disabled?: boolean;
  'data-tour'?: string;
}

const UpdateCard: React.FC<UpdateCardProps> = ({
  title,
  description,
  icon,
  buttonText,
  onClick,
  disabled = false,
  'data-tour': dataTour
}) => {
  return (
    <div className={`update-card ${disabled ? 'disabled' : ''}`} data-tour={dataTour}>
      <div className="update-card-icon">
        <img 
            src={icon} 
            alt={title} 
            className="card-icon-img"
          />
      </div>
      <div className="update-card-content">
        <h3 className="update-card-title">{title}</h3>
        <p className="update-card-description">{description}</p>
      </div>
      <div className="update-card-footer">
        <button 
          onClick={onClick} 
          className="update-card-button"
          disabled={disabled}
        >
          {buttonText} →
        </button>
      </div>
    </div>
  );
};

export default UpdateCard;