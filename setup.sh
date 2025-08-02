#!/bin/bash

# ERNEST Setup Script
set -e

echo "🤖 Setting up ERNEST - Multi-Agent AI Life OS"
echo "=============================================="

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose is not installed. Please install docker-compose first."
    exit 1
fi

# Check if Ollama is running on host
echo "🔍 Checking for Ollama on host..."
if curl -s http://localhost:11434/api/version > /dev/null 2>&1; then
    echo "✅ Ollama is running on host (port 11434)"
else
    echo "⚠️  Ollama not detected on localhost:11434"
    echo "   Please make sure Ollama is installed and running:"
    echo "   1. Install Ollama: https://ollama.ai/"
    echo "   2. Start Ollama: ollama serve"
    echo "   3. Pull the model: ollama pull llama3.2:3b"
    echo ""
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check if model is available
echo "🔍 Checking for required model..."
if ollama list | grep -q "llama3.2:3b"; then
    echo "✅ Llama 3.2 3B model is available"
else
    echo "📥 Downloading Llama 3.2 3B model..."
    ollama pull llama3.2:3b
fi

# Create data directory
echo "📁 Creating data directory..."
mkdir -p data

# Create environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "⚙️  Creating .env file..."
    cp .env.example .env
fi

# Build and start services
echo "🏗️  Building Docker images..."
docker-compose build

echo "🚀 Starting ERNEST services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are running
echo "🔍 Checking service health..."

# Check backend
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend is running"
else
    echo "❌ Backend failed to start"
    echo "Check logs: docker-compose logs backend"
    exit 1
fi

# Check frontend
if curl -s http://localhost:3000 > /dev/null; then
    echo "✅ Frontend is running"
else
    echo "❌ Frontend failed to start"
    echo "Check logs: docker-compose logs frontend"
    exit 1
fi

echo ""
echo "🎉 ERNEST is ready!"
echo "=================="
echo "📱 Open http://localhost:3000 in your browser"
echo "🔧 API available at http://localhost:8000"
echo ""
echo "📚 Try these example commands:"
echo "   • 'Hello, how are you?'"
echo "   • 'Search for AI news'"
echo "   • 'List files in my Documents'"
echo "   • 'Save to test.txt: Hello ERNEST!'"
echo ""
echo "🛠️  Useful commands:"
echo "   • View logs: docker-compose logs -f"
echo "   • Stop: docker-compose down"
echo "   • Restart: docker-compose restart"
echo ""