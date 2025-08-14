@echo off
echo  Setting up Legal Intel Dashboard Backend with Poetry...
echo.

echo  Checking if Poetry is installed...
poetry --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  Poetry is not installed. Please install Poetry first:
    echo    https://python-poetry.org/docs/#installation
    pause
    exit /b 1
)

echo Poetry is installed
echo.

echo Creating virtual environment and installing dependencies...
poetry install

echo.
echo Setting up environment...
if not exist .env (
    echo  Creating .env file from template...
    copy env.example .env
    echo  .env file created. Please edit it with your configuration.
) else (
    echo  .env file already exists.
)

echo.
echo  Creating necessary directories...
if not exist uploads mkdir uploads
if not exist logs mkdir logs

echo.
echo  Setup complete! To start the backend:
echo    poetry run python run.py
echo.
echo  For development, you can also use:
echo    poetry run pytest          # Run tests
echo    poetry run black .         # Format code
echo    poetry run isort .         # Sort imports
echo    poetry run flake8          # Lint code
echo    poetry run mypy .          # Type checking
echo.
pause
