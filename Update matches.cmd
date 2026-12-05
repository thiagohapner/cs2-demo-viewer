@echo off
rem Double-click to process new demos in the demos folder and refresh the viewer.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo First run: setting up Python, this takes a minute...
  uv venv .venv --python 3.12 || goto :fail
  uv pip install --python .venv\Scripts\python.exe -r requirements.txt || goto :fail
)
".venv\Scripts\python.exe" pipeline\update.py %* || goto :fail
echo.
echo Done. Open viewer\index.html (or refresh it if it is already open).
pause
exit /b 0
:fail
echo.
echo Something went wrong, see the messages above.
pause
exit /b 1
