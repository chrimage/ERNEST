#!/bin/bash
set -euo pipefail

# Get the model from environment variable
MODEL=${OLLAMA_MODEL:-gemma3n:e2b}

echo "🚀 ERNEST Ollama starting with model: $MODEL"

# Start Ollama server in background
/bin/ollama serve &
OLLAMA_PID=$!

# Wait for server to be ready
sleep 5

# Auto-download model if not present
echo "📦 Checking for model: $MODEL"
if ! ollama list | grep -q "$MODEL"; then
    echo "⬇️ Downloading $MODEL (this may take several minutes)..."
    ollama pull "$MODEL"
    echo "✅ Download complete!"
else
    echo "✅ Model $MODEL already available!"
fi

echo "🟢 ERNEST Ollama ready!"

# Keep container running
wait $OLLAMA_PID