## Demo

Project demo video: https://drive.google.com/file/d/1V38Gv2S8YSVXFNHfHzB9I_P2B7iYEmsp/view?usp=sharing

# AI Storyteller for Kids

An intelligent storytelling system that generates age-appropriate children's stories (ages 5-10) with AI-generated illustrations. Built with LangChain, LangGraph, FastAPI, and React.


## Overview

The system uses a multi-agent architecture to classify story ideas, generate structured narratives, evaluate quality, and create accompanying illustrations. Stories are generated in four categories: Adventure, Funny, Fantasy, and Moral.

## Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm
- OpenAI API key
- Google Gemini API key

## Installation

### Backend Setup

```bash
cd Agentic_Story_telling
./setup_backend.sh
```

This script creates a virtual environment, installs Python dependencies from `requirements_api.txt`, and sets up the backend environment.

### Frontend Setup

```bash
cd frontend
./setup_frontend.sh
```

This script installs Node.js dependencies and creates the frontend environment.

### Environment Configuration

Create a `.env` file in the `Agentic_Story_telling` directory:

```
OPENAI_API_KEY=your_openai_api_key
GOOGLE_API_KEY=your_google_gemini_api_key
```

## Running the Application

### Start Backend Server

```bash
cd Agentic_Story_telling
./start_backend.sh
```

The FastAPI server runs on `http://localhost:8000`. API documentation is available at `http://localhost:8000/docs`.

### Start Frontend Application

```bash
cd Agentic_Story_telling/frontend
./start_frontend.sh
```

The React application runs on `http://localhost:3000` and automatically opens in your browser.

## Usage

1. Enter a story idea in the input field, or click "Help Me Generate Ideas" to get category-specific suggestions
2. Select a story category (Adventure, Funny, Fantasy, or Moral)
3. Click "Create My Story!" to generate the story
4. View the generated story in the e-book interface with cover and chapter illustrations

## Project Structure

```
Agentic_Story_telling/
├── main.py                    # FastAPI backend server
├── workflow.py               # LangGraph workflow orchestration
├── requirements_api.txt      # Python dependencies
├── .env                      # Environment variables (API keys)
├── agents/                   # AI agent implementations
│   ├── category_classifier.py
│   ├── story_generator.py
│   ├── story_judge.py
│   ├── idea_generator.py
│   └── image_generator.py
├── utils/                    # Shared utilities
│   ├── prompts.py            # Prompt templates
│   └── pydantic_models.py    # Data models
├── frontend/                 # React frontend application
│   ├── src/
│   │   ├── App.tsx          # Main application component
│   │   ├── api.ts           # API client
│   │   └── components/      # React components
│   └── package.json
└── generated_images/         # Generated story images
```

## Architecture

### Backend Components

- **Category Classifier**: Determines story category from user input
- **Story Generator**: Creates structured stories with 4 chapters
- **Story Judge**: Evaluates story quality and safety
- **Idea Generator**: Provides category-specific story suggestions
- **Image Generator**: Creates cover and chapter illustrations using Google Gemini

### Workflow Process

1. User submits story idea
2. Category classification determines story type
3. Story generation creates structured narrative
4. Quality evaluation ensures child-safety and appropriateness
5. Iterative improvement if evaluation fails
6. Image generation for cover and each chapter
7. Response returned to frontend

### Technology Stack

- **Backend**: FastAPI, LangChain, LangGraph, OpenAI GPT-3.5-turbo
- **Frontend**: React, TypeScript
- **Image Generation**: Google Gemini (gemini-2.5-flash-image)
- **Data Validation**: Pydantic


