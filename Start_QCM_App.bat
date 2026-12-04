@echo off
cd /d "%~dp0"
echo Setting up QCM Analyzer...

set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1

py -m pip install pandas numpy plotly streamlit >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    py -m streamlit run qcm_app.py
    goto :end
)

python -m pip install pandas numpy plotly streamlit >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    python -m streamlit run qcm_app.py
    goto :end
)

echo Python launcher not found. Opening Python installer download...
start https://www.python.org/downloads/

:end
pause