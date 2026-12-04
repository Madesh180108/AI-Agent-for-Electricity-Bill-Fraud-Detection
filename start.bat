@echo off
echo ================================================================
echo   FraudGuard AI - Electricity Bill Fraud Detection System
echo   Powered by IBM WatsonX AI
echo ================================================================
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo [1] Starting Flask Backend on http://localhost:5000 ...
start "Flask Backend" cmd /k "python app.py"
timeout /t 3 /nobreak >nul

echo [2] Starting Streamlit UI on http://localhost:8501 ...
start "Streamlit UI" cmd /k "streamlit run streamlit_app.py"
timeout /t 3 /nobreak >nul

echo.
echo ================================================================
echo   Flask  : http://localhost:5000
echo   Streamlit : http://localhost:8501
echo ================================================================
echo Opening browser...
start "" "http://localhost:5000"
pause
