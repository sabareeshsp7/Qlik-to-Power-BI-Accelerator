@echo off
echo ============================================================
echo Qlik to Power BI Accelerator - Starting FastAPI Backend
echo ============================================================
echo.

python check_dependencies.py
echo.

if %ERRORLEVEL% EQU 0 (
    echo Starting FastAPI on http://localhost:8000
    echo API Docs available at http://localhost:8000/docs
    echo Press Ctrl+C to stop
    echo.
    uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
) else (
    echo.
    echo ERROR: Dependencies not installed correctly
    echo Run: pip install -r requirements.txt
    pause
)
