#!/bin/bash

# RecruitAI Setup Script for Linux/Mac

echo "========================================"
echo "  RecruitAI Setup"
echo "========================================"
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
python -m pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env if not exists
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "  .env file created!"
    echo ""
    echo "IMPORTANT: Edit .env file and add your API key:"
    echo "  - For OpenAI: Set OPENAI_API_KEY"
    echo "  - For Groq: Set GROQ_API_KEY"
fi

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p temp_uploads

echo ""
echo "========================================"
echo "  Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. Edit .env file and add your API key"
echo "  2. Run: python run.py"
echo "  3. Open: http://localhost:8000/docs"
echo ""
echo "For testing:"
echo "  pytest"
echo ""
