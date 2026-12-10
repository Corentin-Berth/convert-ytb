@echo off
setlocal
cd /d "%~dp0"
title Construction de Convertisseur YouTube

if not exist ".venv\Scripts\python.exe" goto :create_venv
goto :venv_ready

:create_venv
where py >nul 2>nul
if not errorlevel 1 (
    py -3.10 -m venv .venv >nul 2>nul
    if errorlevel 1 py -3 -m venv .venv
) else (
    where python >nul 2>nul
    if errorlevel 1 goto :no_python
    python -m venv .venv
)
if errorlevel 1 goto :failed

:venv_ready
if not exist ".venv\Scripts\python.exe" goto :no_python
set "BUILD_PYTHON=.venv\Scripts\python.exe"

echo Installation des dependances de l'application...
"%BUILD_PYTHON%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :failed
"%BUILD_PYTHON%" -m pip install --disable-pip-version-check pyinstaller
if errorlevel 1 goto :failed

echo Construction de l'executable avec son icone...
set "BUILD_ROOT=%TEMP%\Convertisseur-YouTube-build-%RANDOM%-%RANDOM%"
set "BUILD_WORK=%BUILD_ROOT%\work"
set "BUILD_DIST=%BUILD_ROOT%\dist"
set "BUILD_SPEC=%BUILD_ROOT%\spec"
set "PROJECT_DIR=%CD%"
"%BUILD_PYTHON%" -m PyInstaller --clean --noconfirm --onefile --windowed --name Convertisseur-YouTube --icon "%PROJECT_DIR%\icon.ico" --collect-all customtkinter --collect-all yt_dlp --workpath "%BUILD_WORK%" --distpath "%BUILD_DIST%" --specpath "%BUILD_SPEC%" --add-data "%PROJECT_DIR%\src;src" --add-data "%PROJECT_DIR%\icon.ico;." --add-binary "%PROJECT_DIR%\bin\ffmpeg.exe;bin" --add-binary "%PROJECT_DIR%\bin\ffprobe.exe;bin" "%PROJECT_DIR%\main.py"
if errorlevel 1 goto :failed

if not exist "dist" mkdir "dist"
copy /Y "%BUILD_DIST%\Convertisseur-YouTube.exe" "%CD%\dist\Convertisseur-YouTube.exe" >nul
if errorlevel 1 goto :failed

echo.
echo Application creee : dist\Convertisseur-YouTube.exe
echo Creation du raccourci sur le Bureau...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Create-DesktopShortcut.ps1"
if errorlevel 1 (
    echo L'executable est pret, mais le raccourci n'a pas pu etre cree.
    echo Vous pouvez lancer dist\Convertisseur-YouTube.exe directement.
)
explorer "%CD%\dist"
pause
exit /b 0

:no_python
echo Python 3.10 ou plus recent est requis pour construire l'executable.
echo Vous pouvez aussi telecharger directement l'application depuis GitHub Releases.
pause
exit /b 1

:failed
echo.
echo La construction a echoue. Lisez le message d'erreur affiche plus haut.
echo Si un ancien executable est ouvert, fermez-le puis relancez ce fichier.
pause
exit /b 1
