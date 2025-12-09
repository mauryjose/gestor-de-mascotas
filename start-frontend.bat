@echo off
chcp 65001 > nul

:: Título de la ventana
title Frontend
color 0A
echo =====================================================
echo            Iniciando servidor FRONTEND
echo =====================================================
echo.
cd /d frontend
echo Servidor ejecutándose en:
echo 👉 http://127.0.0.1:8001:8001
echo.
start "" http://127.0.0.1:8001/index.html
echo Iniciando servidor HTTP...
python -m http.server 8001
pause
