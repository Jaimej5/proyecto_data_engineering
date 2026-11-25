@echo off
setlocal

cd /d "%~dp0"

echo =====================================
echo PROYECTO DATA ENGINEERING
echo =====================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo No existe el entorno virtual.
    echo Creando .venv con Python 3.14...

    py -3.14 -m venv .venv

    if errorlevel 1 (
        echo ERROR: No se pudo crear .venv.
        pause
        exit /b 1
    )

    echo.
    echo Instalando dependencias...

    ".venv\Scripts\python.exe" -m pip install -r requirements.txt

    if errorlevel 1 (
        echo ERROR: No se pudieron instalar las dependencias.
        pause
        exit /b 1
    )
)

echo.
echo Ejecutando main.py...
echo.

".venv\Scripts\python.exe" src\main.py

if errorlevel 1 (
    echo.
    echo ERROR: main.py ha terminado con errores.
    pause
    exit /b 1
)

echo.
echo =====================================
echo EJECUCION FINALIZADA CORRECTAMENTE
echo =====================================

pause