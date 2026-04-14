@echo off
REM ======================================================
REM  Dashboard de Costos - Lanzador portátil definitivo
REM ======================================================

cd /d "%~dp0"
set VENV_DIR=.venv
set PYTHON_BIN=%VENV_DIR%\Scripts\python.exe
set ACTIVATE=%VENV_DIR%\Scripts\activate.bat

echo -------------------------------------
echo  INICIANDO DASHBOARD DE COSTOS
echo -------------------------------------

REM 1) Verificar que Python esté instalado
where python >nul 2>nul
if errorlevel 1 (
    echo ❌ No se encontró Python en esta PC.
    echo Descargalo desde https://www.python.org/downloads/
    pause
    exit /b
)

REM 2) Crear entorno virtual si no existe
if not exist "%VENV_DIR%" (
    echo Creando entorno virtual local...
    python -m venv "%VENV_DIR%"
)

REM 3) Activar entorno virtual
call "%ACTIVATE%"

REM 4) Instalar dependencias
echo Verificando dependencias, espera un momento...
"%PYTHON_BIN%" -m pip install --upgrade pip >nul
"%PYTHON_BIN%" -m pip install -r requirements.txt >nul

REM 5) Ejecutar el dashboard
echo.
echo ✅ Iniciando dashboard, por favor espera unos segundos...
echo Se abrirá automáticamente en tu navegador predeterminado.
echo (No cierres esta ventana mientras esté funcionando.)
echo.

"%PYTHON_BIN%" dashboard_costos.py

echo.
echo 🔚 Dashboard finalizado.
pause

