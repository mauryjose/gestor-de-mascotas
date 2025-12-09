@echo off
chcp 65001 > nul
title Backend Setup
color 0A

echo ==============================================
echo        Backend Setup
echo ==============================================
echo.
python --version > nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python no está instalado o no está en PATH.
    echo Instala Python 3.10+ y asegúrate de marcar "Agregar a PATH".
    pause
    exit /b 1
)
if exist venv (
    echo El entorno virtual ya existe.
) else (
    echo Creando entorno virtual...
    python -m venv venv
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
)
echo Activando entorno virtual...
call venv\Scripts\activate.bat
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: No se pudo activar el entorno virtual.
    pause
    exit /b 1
)
if exist requirements.txt (
    echo Instalando dependencias desde requirements.txt...
    pip install --upgrade pip
    pip install -r requirements.txt
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Falló la instalación de dependencias.
        pause
        exit /b 1
    )
) else (
    echo No se encontró requirements.txt. Omitiendo instalación de dependencias.
)

echo.
echo ==============================================
echo Backend listo. Entorno virtual activado.
echo Para iniciar el servidor:
echo 1. Activa el entorno virtual: call venv\Scripts\activate.bat
echo 2. Ejecuta: start-backend.bat
echo 3. Ejecuta: start-frontend.bat
echo ==============================================
pause
