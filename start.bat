@echo off
echo ============================================================
echo Qlik to Power BI Accelerator - Starting Streamlit UI
echo ============================================================
echo.

python check_dependencies.py
echo.

if %ERRORLEVEL% EQU 0 (
    echo Starting Streamlit on http://localhost:8501
    echo Press Ctrl+C to stop
    echo.
    streamlit run app.py
) else (
    echo.
    echo ERROR: Dependencies not installed correctly
    echo Run: pip install -r requirements.txt
    pause
)
