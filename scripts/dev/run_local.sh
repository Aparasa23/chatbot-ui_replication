#!/bin/bash

# Script to run Text2SQL platform locally

echo "🚀 Starting Text2SQL Platform..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    exit 1
fi

echo ""
echo "📦 Installing Python dependencies..."

# Install orchestrator dependencies
echo "   Installing orchestrator dependencies..."
cd services/orchestrator
pip3 install -r requirements.txt --quiet
cd ../..

# Install executor dependencies
echo "   Installing executor dependencies..."
cd services/executor
pip3 install -r requirements.txt --quiet
cd ../..

echo ""
echo "✅ Dependencies installed!"
echo ""
echo "📋 To start the services, run these commands in separate terminals:"
echo ""
echo "Terminal 1 - Orchestrator Service:"
echo "   cd services/orchestrator"
echo "   python3 src/main.py"
echo ""
echo "Terminal 2 - Executor Service:"
echo "   cd services/executor"
echo "   python3 src/main.py"
echo ""
echo "Terminal 3 - Frontend:"
echo "   npm run dev"
echo ""
echo "🌐 Access the application at: http://localhost:5173"
echo ""
