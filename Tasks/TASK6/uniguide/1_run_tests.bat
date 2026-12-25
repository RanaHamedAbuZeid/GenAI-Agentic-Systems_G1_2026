@echo off
cd /d "%~dp0"
echo Installing libraries (first time only)...
python -m pip install -q -r requirements.txt
echo Running the 7 test questions...
python test_questions.py
pause
