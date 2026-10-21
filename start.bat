@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
where py >nul 2>nul
if errorlevel 1 goto python_fallback
py -3 tools\bootstrap.py %*
goto finished
:python_fallback
python tools\bootstrap.py %*
:finished
set "SIMPLECAR_EXIT=%ERRORLEVEL%"
if not "%SIMPLECAR_EXIT%"=="0" if not defined CI pause
exit /b %SIMPLECAR_EXIT%
