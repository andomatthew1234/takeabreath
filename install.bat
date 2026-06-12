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
    start https://apps.microsoft.com/detail/9pnrbtzxmb4z?hl=en-US^&gl=AU
    pause
    exit /b
)

:: 2. Set up Desktop Directory
set "DEST_DIR=%USERPROFILE%\Desktop\Take a breath"
if not exist "%DEST_DIR%" mkdir "%DEST_DIR%"

:: 3. Download using robust PowerShell script
set "ZIP_FILE=%TEMP%\takeabreath.zip"
if exist "%ZIP_FILE%" del /q "%ZIP_FILE%"

echo Downloading latest release from GitHub...
powershell -NoProfile -Command "$ErrorActionPreference = 'Stop'; [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $urls = @('https://github.com/andomatthew1234/takeabreath/archive/refs/heads/main.zip', 'https://github.com/andomatthew1234/takeabreath/archive/refs/heads/master.zip'); $success = $false; foreach ($url in $urls) { try { Invoke-WebRequest -Uri $url -OutFile '%ZIP_FILE%'; $success = $true; Write-Host '[OK] Download successful.' -ForegroundColor Green; break; } catch { } } if (-not $success) { Write-Host ''; Write-Host '[CRITICAL ERROR] GitHub rejected the download.' -ForegroundColor Red; Write-Host 'This happens for one of 3 reasons:' -ForegroundColor Yellow; Write-Host '1. The repository is still set to PRIVATE.' -ForegroundColor Yellow; Write-Host '2. The repository is completely empty (no files pushed).' -ForegroundColor Yellow; Write-Host '3. The URL has a typo.' -ForegroundColor Yellow; Write-Host ''; exit 1; }"

if %errorlevel% neq 0 (
    pause
    exit /b
)

:: Verify file size is greater than 0
for /f "usebackq" %%A in ('"%ZIP_FILE%"') do set size=%%~zA
if "%size%"=="0" (
    echo [ERROR] The downloaded zip file is empty.
    del /q "%ZIP_FILE%"
    pause
    exit /b
)

:: 4. Extract Files
echo Extracting files to Desktop...
powershell -NoProfile -Command "Expand-Archive -Force -Path '%ZIP_FILE%' -DestinationPath '%TEMP%\tab_extract'"

if exist "%TEMP%\tab_extract\takeabreath-main\*" (
    xcopy /s /e /y "%TEMP%\tab_extract\takeabreath-main\*" "%DEST_DIR%\" >nul
) else if exist "%TEMP%\tab_extract\takeabreath-master\*" (
    xcopy /s /e /y "%TEMP%\tab_extract\takeabreath-master\*" "%DEST_DIR%\" >nul
) else (
    echo [ERROR] Code folder not found inside the zip.
    pause
    exit /b
)

rmdir /s /q "%TEMP%\tab_extract"
del /q "%ZIP_FILE%"

:: 5. Install Prerequisites
echo Installing Python dependencies...
cd /d "%DEST_DIR%"
pip install customtkinter psutil >nul 2>&1

:: 6. Launch Onboarding
echo Launching Onboarding Wizard...
start python get_details.py
exit