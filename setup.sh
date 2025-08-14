#!/bin/bash

echo " Setting up Legal Intel Dashboard Backend with Poetry..."
echo

echo " Checking if Poetry is installed..."
if ! command -v poetry &> /dev/null; then
    echo " Poetry is not installed. Please install Poetry first:"
    echo "   https://python-poetry.org/docs/#installation"
    echo
    echo "Quick install command:"
    echo "   curl -sSL https://install.python-poetry.org | python3 -"
    exit 1
fi

echo "Poetry is installed"
echo

echo "Creating virtual environment and installing dependencies..."
poetry install

echo

echo
echo " Creating necessary directories..."
mkdir -p uploads logs

echo
echo " Setup complete! To start the backend:"
echo "   poetry run python run.py"
echo
echo " For development, you can also use:"
echo "   poetry run pytest          # Run tests"
echo "   poetry run black .         # Format code"
echo "   poetry run isort .         # Sort imports"
echo "   poetry run flake8          # Lint code"
echo "   poetry run mypy .          # Type checking"
echo
