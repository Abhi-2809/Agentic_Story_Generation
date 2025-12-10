import React, { useState, useEffect } from 'react';
import { Category } from '../types';
import { getCategories, generateIdeas } from '../api';
import './StoryInput.css';

interface StoryInputProps {
  onGenerateStory: (prompt: string) => void;
  isLoading: boolean;
}

const StoryInput: React.FC<StoryInputProps> = ({ onGenerateStory, isLoading }) => {
  const [prompt, setPrompt] = useState('');
  const [showCategories, setShowCategories] = useState(false);
  const [categories, setCategories] = useState<Category[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [ideas, setIdeas] = useState<string[]>([]);
  const [loadingIdeas, setLoadingIdeas] = useState(false);

  useEffect(() => {
    loadCategories();
  }, []);

  const loadCategories = async () => {
    try {
      const cats = await getCategories();
      setCategories(cats);
    } catch (error) {
      console.error('Failed to load categories:', error);
    }
  };

  const handleGenerateIdeas = () => {
    setShowCategories(true);
  };

  const handleCategorySelect = async (categoryKey: string) => {
    setSelectedCategory(categoryKey);
    setLoadingIdeas(true);
    try {
      const generatedIdeas = await generateIdeas(categoryKey);
      setIdeas(generatedIdeas);
    } catch (error) {
      console.error('Failed to generate ideas:', error);
    } finally {
      setLoadingIdeas(false);
    }
  };

  const handleIdeaSelect = (idea: string) => {
    setPrompt(idea);
    setShowCategories(false);
    setIdeas([]);
    setSelectedCategory('');
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (prompt.trim()) {
      onGenerateStory(prompt);
    }
  };

  if (showCategories && !ideas.length) {
    return (
      <div className="story-input-container">
        <div className="input-card">
          <h2 className="input-heading">🎨 Choose Your Story Type!</h2>
          <p className="input-subheading">Click on a category to get story ideas:</p>
          
          <div className="categories-grid">
            {categories.map((category) => (
              <button
                key={category.key}
                className="category-btn"
                onClick={() => handleCategorySelect(category.key)}
                disabled={loadingIdeas}
              >
                <span className="category-icon">{category.icon}</span>
                <span className="category-name">{category.name}</span>
                <span className="category-desc">{category.description}</span>
              </button>
            ))}
          </div>
          
          <button 
            className="back-btn"
            onClick={() => setShowCategories(false)}
          >
            ⬅️ Back to Story Input
          </button>
        </div>
      </div>
    );
  }

  if (ideas.length > 0) {
    return (
      <div className="story-input-container">
        <div className="input-card">
          <h2 className="input-heading">✨ Choose Your Story Idea!</h2>
          <p className="input-subheading">Select one of these {selectedCategory} story ideas:</p>
          
          <div className="ideas-list">
            {ideas.map((idea, index) => (
              <button
                key={index}
                className="idea-btn"
                onClick={() => handleIdeaSelect(idea)}
              >
                💡 Idea {index + 1}: {idea}
              </button>
            ))}
          </div>
          
          <button 
            className="back-btn"
            onClick={() => {
              setIdeas([]);
              setSelectedCategory('');
            }}
          >
            ⬅️ Back to Categories
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="story-input-container">
      <div className="input-card">
        <h1 className="main-title">📚 AI Storyteller for Kids</h1>
        <p className="subtitle">Creating magical bedtime stories for ages 5-10 ✨</p>
        
        <div className="input-section">
          <h3 className="section-heading">🌟 Tell me your story idea!</h3>
          
          <form onSubmit={handleSubmit}>
            <textarea
              className="story-textarea"
              placeholder="Example: A brave little mouse who goes on an adventure to find cheese..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              rows={4}
              disabled={isLoading}
            />
            
            <button 
              type="submit"
              className="generate-btn primary-btn"
              disabled={!prompt.trim() || isLoading}
            >
              {isLoading ? '🎨 Creating Your Story...' : '🎭 Create My Story!'}
            </button>
            
            <button 
              type="button"
              className="generate-btn secondary-btn"
              onClick={handleGenerateIdeas}
              disabled={isLoading}
            >
              💡 Help Me Generate Ideas!
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default StoryInput;

