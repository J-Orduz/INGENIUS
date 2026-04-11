import React from 'react';

interface ModuleCardProps {
  title: string;
  description: string;
  icon: string;
  onClick: () => void;
}

const ModuleCard: React.FC<ModuleCardProps> = ({ title, description, icon, onClick }) => {
  return (
    <div 
      onClick={onClick}
      style={{
        backgroundColor: 'var(--bg-white)',
        borderRadius: 'var(--border-radius-lg)',
        padding: 'var(--spacing-lg)',
        textAlign: 'center',
        cursor: 'pointer',
        transition: 'var(--transition)',
        boxShadow: 'var(--shadow-sm)',
        border: '1px solid var(--bg-gray)'
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.transform = 'translateY(-8px)';
        e.currentTarget.style.boxShadow = 'var(--shadow-lg)';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.transform = 'translateY(0)';
        e.currentTarget.style.boxShadow = 'var(--shadow-sm)';
      }}
    >
      <div style={{
        fontSize: '3rem',
        marginBottom: 'var(--spacing-md)'
      }}>
        {icon}
      </div>
      <h3 style={{
        color: 'var(--primary-color)',
        marginBottom: 'var(--spacing-sm)'
      }}>
        {title}
      </h3>
      <p style={{
        color: 'var(--text-light)',
        lineHeight: '1.6'
      }}>
        {description}
      </p>
      <button style={{
        marginTop: 'var(--spacing-md)',
        padding: 'var(--spacing-xs) var(--spacing-md)',
        backgroundColor: 'var(--secondary-color)',
        color: 'var(--text-white)',
        border: 'none',
        borderRadius: 'var(--border-radius-sm)',
        cursor: 'pointer',
        transition: 'var(--transition)'
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.opacity = '0.8';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.opacity = '1';
      }}>
        Ingresar →
      </button>
    </div>
  );
};

export default ModuleCard;