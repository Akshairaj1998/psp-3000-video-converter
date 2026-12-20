@echo off
echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Launching Pocket Video Converter...
python main.py
