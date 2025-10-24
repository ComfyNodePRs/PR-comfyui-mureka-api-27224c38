#!/usr/bin/env bash
set -euo pipefail

# Ensure we're running from the project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# Change to project root
cd "${PROJECT_ROOT}"

echo "Cleaning Python artifacts from: ${PROJECT_ROOT}"

# Remove __pycache__ directories
echo "Removing __pycache__ directories..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

# Remove .pytest_cache directories
echo "Removing .pytest_cache directories..."
find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true

# Remove compiled Python files
echo "Removing compiled Python files..."
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true

# Remove egg-info directories
echo "Removing egg-info directories..."
find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true

# Remove build artifacts
echo "Removing build artifacts..."
rm -rf build/ dist/ *.egg 2>/dev/null || true

# Remove coverage reports
echo "Removing coverage reports..."
rm -rf .coverage htmlcov/ .tox/ .mypy_cache/ 2>/dev/null || true

echo "Cleanup complete!"

