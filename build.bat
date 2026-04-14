@echo off
REM build.bat - Genera dashboard_costos.exe usando PyInstaller (EXCEL EXTERNO)
python -m venv venv
call venv\Scripts\activate
python -m pip install --upgrade pip
pip install pandas dash plotly openpyxl pyinstaller
REM Generar exe (NO embebe el excel; pone Nomina_Procesada.xlsx junto al exe en dist\)
pyinstaller --onefile --name dashboard_costos dashboard_costos.py
echo.
echo === Construcción finalizada ===
echo El ejecutable estará en: dist\dashboard_costos.exe
pause