#!/bin/bash

echo "🚀 Starting AI Storyteller Backend..."
echo ""

# Check if virtual environment exists
if [ ! -d "agent-hipp" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run setup_backend.sh first"
    exit 1
fi

# Activate virtual environment
source agent-hipp/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Please create a .env file with your API keys"
    echo "Example:"
    echo "OPENAI_API_KEY=your_key_here"
    echo "GOOGLE_API_KEY=your_key_here"
    echo ""
fi

# Start FastAPI server
echo "✅ Starting FastAPI server on http://localhost:8000"
echo ""
python main.py

