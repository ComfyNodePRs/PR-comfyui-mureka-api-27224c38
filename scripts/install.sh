#!/usr/bin/env bash
set -euo pipefail

# Ensure we're running from the project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# Change to project root
cd "${PROJECT_ROOT}"

echo "Running installation from: ${PROJECT_ROOT}"

# Create virtual environment for comfyui-mureka-api
echo "Creating virtual environment for comfyui-mureka-api..."

# Check if pyenv is available
if command -v pyenv &> /dev/null; then
    echo "Using pyenv to set Python version..."
    pyenv local 3.11.10
fi

# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -e .

# Install development dependencies
echo "Installing development dependencies..."
pip install -e .[dev]

echo "Virtual environment setup complete!"
echo "To activate: source venv/bin/activate"
echo "To run tests: python -m pytest test/ -v"

