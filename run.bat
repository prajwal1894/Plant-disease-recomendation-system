@echo off
REM Plant Disease Classifier - Startup Script for Windows

echo.
echo ====================================================================
echo       PLANT DISEASE CLASSIFIER - FASTAPI SERVER
echo ====================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo Python found!
echo.

REM Check if virtual environment exists
if not exist "env" (
    echo Creating virtual environment...
    python -m venv env
    echo Virtual environment created!
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call env\Scripts\activate.bat

REM Install/Update dependencies
echo.
echo Installing required packages...
pip install -q --upgrade pip
pip install -q -r requirements.txt

if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo Dependencies installed successfully!
echo.

REM Check if model.h5 exists
if not exist "model.h5" (
    echo.
    echo WARNING: model.h5 not found!
    echo Please ensure your trained model (model.h5) is in the root directory.
    echo.
)

REM Check if classes.json exists
if not exist "classes.json" (
    echo.
    echo WARNING: classes.json not found!
    echo Please ensure classes.json is in the root directory.
    echo.
)

REM Start the application
echo.
echo ====================================================================
echo Starting FastAPI Server...
echo ====================================================================
echo.
echo The application will be available at:
echo   Web UI: http://127.0.0.1:8000
echo   API Docs: http://127.0.0.1:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo ====================================================================
echo.

python app.py

pause
