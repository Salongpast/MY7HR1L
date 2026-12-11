@echo off
setlocal

py -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 (
    echo Failed to install dependencies.
    exit /b 1
)

echo Dependencies installed successfully.
