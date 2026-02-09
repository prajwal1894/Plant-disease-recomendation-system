#!/bin/bash

# Plant Disease Classifier - Startup Script for Mac/Linux

echo ""
echo "===================================================================="
echo "       PLANT DISEASE CLASSIFIER - FASTAPI SERVER"
echo "===================================================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Check if virtual environment exists
if [ ! -d "env" ]; then
    echo "Creating virtual environment..."
    python3 -m venv env
    echo "Virtual environment created!"
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source env/bin/activate

# Install/Update dependencies
echo ""
echo "Installing required packages..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed successfully!"
echo ""

# Check if model.h5 exists
if [ ! -f "model.h5" ]; then
    echo ""
    echo "WARNING: model.h5 not found!"
    echo "Please ensure your trained model (model.h5) is in the root directory."
    echo ""
fi

# Check if classes.json exists
if [ ! -f "classes.json" ]; then
    echo ""
    echo "WARNING: classes.json not found!"
    echo "Please ensure classes.json is in the root directory."
    echo ""
fi

# Start the application
echo ""
echo "===================================================================="
echo "Starting FastAPI Server..."
echo "===================================================================="
echo ""
echo "The application will be available at:"
echo "  Web UI: http://127.0.0.1:8000"
echo "  API Docs: http://127.0.0.1:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo "===================================================================="
echo ""

python app.py
