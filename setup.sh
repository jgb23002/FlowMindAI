#!/bin/bash

# FlowMind AI - Setup Script

echo "🚀 FlowMind AI - Setup Script"
echo "================================\n"

# Check Python
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Python $PYTHON_VERSION found"

# Check Node
echo "\nChecking Node.js installation..."
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed"
    exit 1
fi
NODE_VERSION=$(node --version)
echo "✅ Node.js $NODE_VERSION found"

# Setup Backend
echo "\n📦 Setting up backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please update backend/.env with your API keys"
fi

cd ..

# Setup Frontend
echo "\n📦 Setting up frontend..."
cd frontend

echo "Installing dependencies..."
npm install

cd ..

echo "\n✅ Setup complete!"
echo "\n📚 Next steps:"
echo "1. Update backend/.env with your API keys (ANTHROPIC_API_KEY or OPENAI_API_KEY)"
echo "2. Run './start-dev.sh' to start both servers"
echo "3. Open http://localhost:5173 in your browser"

echo "\n🎯 Manual startup (if needed):"
echo "   Backend:  cd backend && source venv/bin/activate && python -m uvicorn app.main:app --reload"
echo "   Frontend: cd frontend && npm run dev"
