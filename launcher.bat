@echo off
setlocal

cd /d "%~dp0"

echo =====================================
echo PIPELINE DE ACTIVOS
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
echo [1/2] Ejecutando tests...
echo.

".venv\Scripts\python.exe" -m pytest -q

if errorlevel 1 (
    echo.
    echo ERROR: Hay tests fallando. El pipeline NO se ejecuta.
    pause
    exit /b 1
)

echo.
echo [2/2] Ejecutando pipeline...
echo.

".venv\Scripts\python.exe" src\pipeline.py
set CODIGO=%errorlevel%

echo.
if %CODIGO%==0 (
    echo =====================================
    echo EJECUCION FINALIZADA CORRECTAMENTE
    echo =====================================
) else if %CODIGO%==1 (
    echo ERROR CONTROLADO: revisa logs\pipeline.log
) else (
    echo ERROR INESPERADO: revisa el traceback en logs\pipeline.log
)

pause
exit /b %CODIGO%