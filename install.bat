@echo off
setlocal enabledelayedexpansion
title Take a Breath - Installer

echo ==========================================
echo    Take a Breath - Setup Environment
echo ==========================================
echo.

:: 1. Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed.
    echo Redirecting to the Microsoft Store to download Python 3.12...
    start https://apps.microsoft.com/detail/9pnrbtzxmb4z?hl=en-US^&gl=AU
    echo.
    echo Please install Python from the store, then re-run this installer.
    pause
    exit /b
)

echo [OK] Python detected.
echo.

:: 2. Set up Desktop Directory
set "DEST_DIR=%USERPROFILE%\Desktop\Take a breath"
if not exist "%DEST_DIR%" (
    mkdir "%DEST_DIR%"
)

:: 3. Download from GitHub (Pulls the latest main branch as a ZIP)
set "ZIP_URL=https://github.com/andomatthew1234/takeabreath/archive/refs/heads/main.zip"
set "ZIP_FILE=%TEMP%\takeabreath.zip"

echo Downloading latest release from GitHub...
curl -L -o "%ZIP_FILE%" "%ZIP_URL%" >nul 2>&1

:: 4. Extract Files
echo Extracting files to Desktop...
powershell -command "Expand-Archive -Force -Path '%ZIP_FILE%' -DestinationPath '%TEMP%\tab_extract'"

:: Move the files out of the extracted subfolder into the Desktop folder
xcopy /s /e /y "%TEMP%\tab_extract\takeabreath-main\*" "%DEST_DIR%\" >nul

:: Cleanup temp files
rmdir /s /q "%TEMP%\tab_extract"
del /q "%ZIP_FILE%"

:: 5. Install Prerequisites
echo.
echo Installing Python dependencies...
cd /d "%DEST_DIR%"
pip install customtkinter psutil >nul 2>&1

:: 6. Launch Onboarding
echo.
echo Launching Onboarding Wizard...
start python get_details.py

exit