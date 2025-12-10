import React, { useState } from 'react';
import { Story } from '../types';
import './EBookViewer.css';

interface EBookViewerProps {
  story: Story;
  onClose: () => void;
}

const EBookViewer: React.FC<EBookViewerProps> = ({ story, onClose }) => {
  const [currentPage, setCurrentPage] = useState(0);
  
  // Total pages: 1 cover + 4 chapters + 1 end = 6 pages
  const totalPages = 6;
  
  const nextPage = () => {
    if (currentPage < totalPages - 1) {
      setCurrentPage(currentPage + 1);
    }
  };
  
  const prevPage = () => {
    if (currentPage > 0) {
      setCurrentPage(currentPage - 1);
    }
  };
  
  const goToPage = (page: number) => {
    setCurrentPage(page);
  };
  
  const renderPage = () => {
    // Page 0: Cover
    if (currentPage === 0) {
      return (
        <div className="page-content cover-page">
          <h1 className="cover-title">{story.title}</h1>
          {story.cover_image && (
            <div className="cover-image-wrapper">
              <img src={story.cover_image} alt="Story Cover" />
            </div>
          )}
        </div>
      );
    }
    
    // Pages 1-4: Chapters
    if (currentPage >= 1 && currentPage <= 4) {
      const chapterIndex = currentPage - 1;
      const chapter = story.chapters[chapterIndex];
      
      if (!chapter) {
        return <div className="page-content">Chapter not available</div>;
      }
      
      return (
        <div className="page-content chapter-page">
          <h2 className="chapter-title">{chapter.title}</h2>
          <p className="chapter-content">{chapter.content}</p>
          {chapter.image && (
            <div className="chapter-image-wrapper">
              <img src={chapter.image} alt={`Chapter ${chapter.number}`} />
            </div>
          )}
        </div>
      );
    }
    
    // Page 5: The End
    if (currentPage === 5) {
      return (
        <div className="page-content end-page">
          <h1 className="end-title">The End</h1>
        </div>
      );
    }
  };
  
  const pageNames = ['Cover', 'Chapter 1', 'Chapter 2', 'Chapter 3', 'Chapter 4', 'The End'];
  
  return (
    <div className="ebook-viewer">
      <div className="viewer-header">
        <button className="close-btn" onClick={onClose}>
          ✕ Close
        </button>
      </div>
      
      <div className="navigation-bar">
        <button 
          className="nav-btn" 
          onClick={prevPage} 
          disabled={currentPage === 0}
        >
          ◀ Previous
        </button>
        
        <div className="page-indicator">
          Page {currentPage + 1} of {totalPages}
        </div>
        
        <button 
          className="nav-btn" 
          onClick={nextPage} 
          disabled={currentPage === totalPages - 1}
        >
          Next ▶
        </button>
        
        <select 
          className="page-selector"
          value={currentPage}
          onChange={(e) => goToPage(Number(e.target.value))}
        >
          {pageNames.map((name, index) => (
            <option key={index} value={index}>
              {name}
            </option>
          ))}
        </select>
      </div>
      
      <div className="story-box">
        {renderPage()}
      </div>
    </div>
  );
};

export default EBookViewer;

