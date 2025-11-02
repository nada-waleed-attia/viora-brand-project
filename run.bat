@echo off
:: Create and activate virtual environment
python -m venv venv
call venv\Scripts\activate

:: Install requirements
pip install -r requirements.txt

:: Run the application
python app.py

:: Keep the window open after execution
pause
