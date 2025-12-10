#!/bin/bash

echo "🔧 Setting up AI Storyteller Backend..."
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "agent-hipp" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv agent-hipp
fi

# Activate virtual environment
source agent-hipp/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements with increased timeout and retries
echo "📥 Installing dependencies (this may take a few minutes)..."
pip install --default-timeout=100 --retries 5 -r requirements_api.txt

echo ""
echo "✅ Backend setup complete!"
echo ""
echo "Next steps:"
echo "1. Create a .env file with your API keys:"
echo "   OPENAI_API_KEY=your_key_here"
echo "   GOOGLE_API_KEY=your_key_here"
echo ""
echo "2. Run ./start_backend.sh to start the server"
echo ""

