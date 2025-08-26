@echo off
echo Starting Inventory Spec Management System...
echo.
echo Make sure you have:
echo 1. Python 3.8+ installed
echo 2. MySQL server running
echo 3. Dependencies installed (pip install -r requirements.txt)
echo 4. Database created (mysql -u root -p < database/schema.sql)
echo 5. .env file configured
echo.
echo Starting Streamlit application...
echo.
streamlit run main.py
pause
