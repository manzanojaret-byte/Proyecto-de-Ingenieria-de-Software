@echo off
chcp 65001 >nul
REM Restaura un respaldo de Solicitudes en Orden (por ejemplo, desde la memoria USB).
REM Arrastre el archivo .db sobre este archivo, o ábralo y escriba la ruta del respaldo.
cd /d "%~dp0"
set "ARCHIVO=%~1"
if "%ARCHIVO%"=="" set /p "ARCHIVO=Arrastre aquí el respaldo (.db) y pulse Enter: "
set "ARCHIVO=%ARCHIVO:"=%"
if not exist "%ARCHIVO%" (echo No se encontró el archivo: %ARCHIVO% & pause & exit /b 1)
echo Se reemplazarán los datos actuales por los del respaldo:
echo   %ARCHIVO%
echo Antes se guarda una copia de la base actual. Cierre el sistema antes de continuar.
set /p "OK=Escriba SI para continuar: "
if /i not "%OK%"=="SI" (echo No se restauró nada. & pause & exit /b 0)
python app.py restaurar "%ARCHIVO%"
pause
