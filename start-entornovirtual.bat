@echo off
chcp 65001 > nul
title Eco-Market Backend - Activar Entorno Virtual
color 0A
echo ============================================
echo     Eco-Market - Backend (Entorno Virtual)
echo ============================================
echo.
cd /d "%~dp0backend"
if not exist venv (
    echo ERROR: No se encontró el entorno virtual.
    echo Ejecuta primero install-windows.bat para crear el entorno.
    pause
    exit /b 1
)
call venv\Scripts\activate.bat
echo 🔹 Entorno virtual activado
echo 🔹 Ahora puedes instalar dependencias o ejecutar comandos manualmente.
echo.
cmd
