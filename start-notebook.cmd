@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
if not exist "server.py" goto incomplete
if not exist "index.html" goto incomplete
if not exist "launch-notebook.py" goto incomplete
if not exist "openai_transport.py" goto incomplete
if not exist "gemini_transport.py" goto incomplete
if not exist "creative_agent.py" goto incomplete
if not exist "journal_core.py" goto incomplete
if not exist "context_policy.py" goto incomplete
if not exist "journal-workspace.js" goto incomplete
where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3 and add it to PATH, then try again.
    pause
    popd
    exit /b 1
)
python -u "launch-notebook.py" %*
set "NOTEBOOK_EXIT=%ERRORLEVEL%"
if not "%NOTEBOOK_EXIT%"=="0" pause
popd
exit /b %NOTEBOOK_EXIT%

:incomplete
echo Notebook files are missing from this folder.
echo Right-click kiro-notebook-starter.zip, choose Extract All, then
echo double-click start-notebook.cmd inside the extracted folder.
pause
popd
exit /b 2
