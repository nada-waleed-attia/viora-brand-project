@echo off
echo Cleaning up unnecessary files...

echo Removing test files...
del /q test_*.py
del /q debug_app.py
del /q simple_test.py
del /q quick_test.py

echo Removing batch files...
del /q run_*.bat
del /q start.bat

echo Removing Python cache...
rmdir /s /q __pycache__

if exist "backend\__pycache__" rmdir /s /q "backend\__pycache__"
if exist "backend\auth\__pycache__" rmdir /s /q "backend\auth\__pycache__"
if exist "backend\cart\__pycache__" rmdir /s /q "backend\cart\__pycache__"
if exist "backend\checkout\__pycache__" rmdir /s /q "backend\checkout\__pycache__"

echo.
echo Cleanup complete!
echo The following files are safe to keep:
echo - app.py
echo - run.py
echo - backend\
echo - static\
echo - templates\
echo - requirements.txt
echo - config.py
echo.
pause
