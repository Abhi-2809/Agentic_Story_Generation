#!/bin/bash

echo "🚀 Starting AI Storyteller Frontend..."
echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "❌ Dependencies not installed!"
    echo "Please run setup_frontend.sh first"
    exit 1
fi

# Check if .env file exists, if not create from example
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "📝 Creating .env file from .env.example..."
        cp .env.example .env
    else
        echo "⚠️  Warning: .env file not found!"
        echo "Creating default .env file..."
        echo "REACT_APP_API_URL=http://localhost:8000" > .env
    fi
fi

# Start React development server
echo "✅ Starting React development server on http://localhost:3000"
echo ""
npm start

