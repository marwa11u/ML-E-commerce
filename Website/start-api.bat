@echo off
echo 🔧 Starting Python API Server
echo ==============================

echo.
echo 📦 Installing Python dependencies...
pip install -r requirements.txt

echo.
echo 🚀 Starting Flask API server...
echo API will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

python api_server.py