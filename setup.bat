@echo off
echo 🎨 TrueCanvas AI Image Detector - Setup Script
echo ==============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 3 is not installed. Please install Python 3.10+ first.
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is not installed. Please install Node.js 18+ first.
    exit /b 1
)

echo ✅ Prerequisites check passed!
echo.

REM Backend setup
echo 📦 Setting up backend...
cd backend

REM Create virtual environment
if not exist "venv" (
    echo   Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo   Activating virtual environment...
call venv\Scripts\activate

REM Install dependencies
echo   Installing Python dependencies...
pip install -r requirements.txt --quiet

echo ✅ Backend setup complete!
echo.

REM Frontend setup
cd ..\frontend
echo 📦 Setting up frontend...

REM Install dependencies
echo   Installing npm dependencies...
call npm install --silent

echo ✅ Frontend setup complete!
echo.

REM Instructions
echo 🚀 Setup Complete! Here's how to run the app:
echo.
echo Terminal 1 (Backend):
echo   cd backend
echo   venv\Scripts\activate
echo   python main.py
echo.
echo Terminal 2 (Frontend):
echo   cd frontend
echo   npm run dev
echo.
echo Then open: http://localhost:3000
echo.
echo ⚠️  Note: First run will download the AI model (~500MB)
echo     This may take a few minutes depending on your internet speed.
echo.
echo Happy detecting! 🎨

pause
