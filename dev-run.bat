@echo off
setlocal
cd /d "%~dp0"
title YouTube Downloader Pro - lancement

set "PYTHON="
if defined APP_PYTHON if exist "%APP_PYTHON%" set PYTHON="%APP_PYTHON%"
if not defined PYTHON (
where py >nul 2>nul
if not errorlevel 1 (
    py -3.10 --version >nul 2>nul
    if not errorlevel 1 set "PYTHON=py -3.10"
    if errorlevel 1 (
        py -3 --version >nul 2>nul
        if not errorlevel 1 set "PYTHON=py -3"
    )
)
)
if not defined PYTHON (
    where python >nul 2>nul
    if not errorlevel 1 set "PYTHON=python"
)

if not defined PYTHON (
    echo Python 3.10 ou plus recent est requis pour lancer les sources.
    echo Vous pouvez installer Python depuis https://www.python.org/downloads/windows/
    echo ou telecharger l'executable autonome depuis l'onglet Releases du depot GitHub.
    echo Pendant l'installation de Python, cochez "Add Python to PATH".
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Preparation de l'environnement de l'application...
    %PYTHON% -m venv .venv
    if errorlevel 1 goto :error
)

echo Verification des dependances...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :error

echo Lancement de l'application...
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto :error
exit /b 0

:error
echo.
echo Le lancement a echoue. Verifiez votre connexion Internet et votre installation Python.
pause
exit /b 1
