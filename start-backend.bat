@echo off
:: =====================================================================
::  Servidor Backend (Auto-path)
:: =====================================================================

chcp 65001 > nul
title Backend Server
color 0A

:: Obtener la ruta donde está este .bat
set "BASE_DIR=%~dp0"
:: Quitar el último \
set "BASE_DIR=%BASE_DIR:~0,-1%"

:: Variables basadas en la ruta real del proyecto
set "VENV_DIR=%BASE_DIR%\backend\venv"
set "REQUIREMENTS=%BASE_DIR%\backend\requirements.txt"
set "MAIN_FILE=%BASE_DIR%\backend\app\main.py"

echo ================================================================
echo                 BACKEND SERVER
echo ================================================================
echo.
echo 📁 Directorio actual: %BASE_DIR%
echo.

:: ========================== VERIFICACIONES ===========================

python --version > nul 2>&1
if errorlevel 1 (
    color 0C
    echo [ERROR] Python no está instalado o no está en el PATH.
    pause
    exit /b 1
)
for /f "tokens=2 delims= " %%a in ('python --version') do set PYVER=%%a
echo ✅ Python detectado: v%PYVER%
echo.

echo Verificando conexión a Internet...
ping -n 1 google.com > nul 2>&1
if errorlevel 1 (
    color 0C
    echo [ADVERTENCIA] No se detecta conexión a Internet.
    pause
) else (
    echo 🌐 Si hay conexión
)
echo.

:: ====================== ENTORNO VIRTUAL ===============================

if exist "%VENV_DIR%" (
    echo 🧠 Entorno encontrado.
) else (
    echo ⚙️  Creando entorno virtual en: "%VENV_DIR%" ...
    python -m venv "%VENV_DIR%"
    if errorlevel 1 (
        color 0C
        echo ❌ ERROR: No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
    echo ✅ Entorno virtual creado correctamente.
)
echo.

:: Activar entorno virtual
call "%VENV_DIR%\Scripts\activate"
if errorlevel 1 (
    color 0C
    echo ❌ ERROR: No se pudo activar el entorno virtual.
    pause
    exit /b 1
)
echo 🟢 Entorno virtual activado.
echo.

:: ==================== VALIDACIÓN DE ARCHIVO MAIN =====================

if not exist "%MAIN_FILE%" (
    color 0C
    echo ❌ ERROR: No se encontró "%MAIN_FILE%"
    echo Ruta actual detectada:
    echo     %MAIN_FILE%
    pause
    exit /b 1
)
echo ✅ Archivo principal encontrado: "%MAIN_FILE%"
echo.

:: ======================= EJECUCIÓN DEL SERVIDOR ======================

cls
color 0A
echo ================================================================
echo 🚀 INICIANDO SERVIDOR BACKEND FASTAPI
echo ================================================================
echo URL local: http://127.0.0.1:8000
echo (Presiona CTRL + C para detener)
echo ================================================================
echo.

cd "%BASE_DIR%\backend"
uvicorn app.main:app --reload --reload-exclude venv

pause
