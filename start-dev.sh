#!/bin/bash

# FlowMind AI - Start Development Servers

echo "🚀 Starting FlowMind AI..."
echo "==========================\n"

# Function to cleanup on exit
cleanup() {
    echo "\n\n⏹️  Shutting down..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit
}

trap cleanup SIGINT

# Start Backend
echo "▶️  Starting backend (port 8000)..."
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload --port 8000 > ../backend.log 2>&1 &
BACKEND_PID=$!
cd ..

sleep 2

# Start Frontend
echo "▶️  Starting frontend (port 5173)..."
cd frontend
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

echo "\n✅ Servers started!"
echo "   Backend:  http://localhost:8000 (API docs: http://localhost:8000/docs)"
echo "   Frontend: http://localhost:5173"
echo "\n📊 Logs:"
echo "   Backend:  tail -f backend.log"
echo "   Frontend: tail -f frontend.log"
echo "\nPress Ctrl+C to stop\n"

# Wait for processes
wait
