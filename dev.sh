#!/bin/bash

# ERNEST Development Helper
echo "🤖 ERNEST Development Helper"
echo "============================"

case "$1" in
    "start")
        echo "🚀 Starting ERNEST in development mode..."
        docker-compose up --build
        ;;
    "stop")
        echo "🛑 Stopping ERNEST..."
        docker-compose down
        ;;
    "restart")
        echo "🔄 Restarting ERNEST..."
        docker-compose restart
        ;;
    "logs")
        if [ -n "$2" ]; then
            echo "📋 Showing logs for $2..."
            docker-compose logs -f "$2"
        else
            echo "📋 Showing all logs..."
            docker-compose logs -f
        fi
        ;;
    "test")
        echo "🧪 Running import tests..."
        python test_imports.py
        ;;
    "clean")
        echo "🧹 Cleaning up..."
        docker-compose down
        docker system prune -f
        ;;
    "shell")
        if [ "$2" = "backend" ]; then
            echo "🐚 Opening backend shell..."
            docker exec -it ernest-backend bash
        elif [ "$2" = "frontend" ]; then
            echo "🐚 Opening frontend shell..."
            docker exec -it ernest-frontend sh
        else
            echo "Usage: $0 shell [backend|frontend]"
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|logs|test|clean|shell}"
        echo ""
        echo "Commands:"
        echo "  start     - Start ERNEST services"
        echo "  stop      - Stop all services"
        echo "  restart   - Restart all services"
        echo "  logs      - Show logs (optionally specify service)"
        echo "  test      - Run import tests"
        echo "  clean     - Clean up Docker resources"
        echo "  shell     - Open shell in container"
        ;;
esac