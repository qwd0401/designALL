#!/bin/bash

# Text Generation Agent - Local Startup Script
# This script starts both frontend and backend for local development

set -e

echo "🚀 Starting Text Generation Agent..."
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to cleanup processes on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    if [ -n "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ -n "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    echo "✅ Services stopped"
    exit 0
}

# Set trap to cleanup on script termination
trap cleanup SIGINT SIGTERM

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "${RED}❌ Node.js is not installed${NC}"
    exit 1
fi

echo "${GREEN}✓ Python and Node.js found${NC}"
echo ""

# Start Backend
echo "${YELLOW}📦 Starting Backend (FastAPI)...${NC}"
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -q -r requirements.txt

# Start backend in background
PYTHONPATH=/Users/apple/Desktop/9901 python3 -m uvicorn backend.main:app --reload --port 8001 &
BACKEND_PID=$!

cd ..
echo "${GREEN}✓ Backend started on http://localhost:8001${NC}"
echo ""

# Wait for backend to be ready
echo "Waiting for backend to be ready..."
sleep 3

# Start Frontend
echo "${YELLOW}🎨 Starting Frontend (Vue 3)...${NC}"
cd frontend

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
fi

# Start frontend in background
npm run dev -- --port 5173 &
FRONTEND_PID=$!

cd ..
echo "${GREEN}✓ Frontend started on http://localhost:5173${NC}"
echo ""

# Display summary
echo "${GREEN}════════════════════════════════════════${NC}"
echo "${GREEN}  🚀 All services are running!${NC}"
echo "${GREEN}════════════════════════════════════════${NC}"
echo ""
echo "📍 Frontend: http://localhost:5173"
echo "📍 Backend:  http://localhost:8001"
echo "📍 API Docs: http://localhost:8001/docs"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for interrupt
wait
