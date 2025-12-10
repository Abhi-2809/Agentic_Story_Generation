import React, { useState, useEffect } from 'react';
import StoryInput from './components/StoryInput';
import EBookViewer from './components/EBookViewer';
import ProgressIndicator from './components/ProgressIndicator';
import { Story } from './types';
import { generateStory } from './api';
import backgroundImage from './assets/image_background.png';
import './App.css';

const App: React.FC = () => {
  const [story, setStory] = useState<Story | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [progressMessage, setProgressMessage] = useState<string>('');

  useEffect(() => {
    if (isLoading) {
      // Simulate progress messages
      const messages = [
        'Creating Chapter 1...',
        'Creating Chapter 2...',
        'Creating Chapter 3...',
        'Creating Chapter 4...',
        'Generating cover image...',
        'Generating image for Chapter 1...',
        'Generating image for Chapter 2...',
        'Generating image for Chapter 3...',
        'Generating image for Chapter 4...',
        'Almost done...'
      ];
      
      let currentIndex = 0;
      const interval = setInterval(() => {
        if (currentIndex < messages.length) {
          setProgressMessage(messages[currentIndex]);
          currentIndex++;
        }
      }, 3000); // Change message every 3 seconds
      
      return () => clearInterval(interval);
    }
  }, [isLoading]);

  const handleGenerateStory = async (prompt: string) => {
    setIsLoading(true);
    setError('');
    setProgressMessage('Starting story generation...');
    
    try {
      const generatedStory = await generateStory(prompt);
      setStory(generatedStory);
    } catch (err: any) {
      console.error('Error generating story:', err);
      setError(err.response?.data?.detail || 'Failed to generate story. Please try again.');
    } finally {
      setIsLoading(false);
      setProgressMessage('');
    }
  };

  const handleClose = () => {
    setStory(null);
    setError('');
  };

  if (error) {
    return (
      <div className="app" style={{ backgroundImage: `url(${backgroundImage})` }}>
        <div className="error-container">
          <div className="error-card">
            <h2>❌ Oops!</h2>
            <p>{error}</p>
            <button className="retry-btn" onClick={handleClose}>
              Try Again
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (story) {
    return (
      <div className="app" style={{ backgroundImage: `url(${backgroundImage})` }}>
        <EBookViewer story={story} onClose={handleClose} />
      </div>
    );
  }

  return (
    <div className="app" style={{ backgroundImage: `url(${backgroundImage})` }}>
      {isLoading && progressMessage ? (
        <div className="loading-container">
          <ProgressIndicator message={progressMessage} />
        </div>
      ) : (
        <StoryInput onGenerateStory={handleGenerateStory} isLoading={isLoading} />
      )}
    </div>
  );
};

export default App;

