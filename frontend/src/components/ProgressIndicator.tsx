import React from 'react';
import './ProgressIndicator.css';

interface ProgressIndicatorProps {
  message: string;
}

const ProgressIndicator: React.FC<ProgressIndicatorProps> = ({ message }) => {
  return (
    <div className="progress-indicator">
      <div className="progress-spinner"></div>
      <p className="progress-message">{message}</p>
    </div>
  );
};

export default ProgressIndicator;

