@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
py -3 -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
if not errorlevel 1 (
    set "HYPERATE_PYTHON=py -3"
) else (
    python -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
    if errorlevel 1 (
        echo Python 3.9+ is required. Install it from https://www.python.org/downloads/windows/
        echo Enable the Python launcher or add Python to PATH, then run this starter again.
        pause
        exit /b 1
    )
    set "HYPERATE_PYTHON=python"
)
set "HYPERATE_ACTION=%~1"
if "%HYPERATE_ACTION%"=="stream" goto stream
if not "%HYPERATE_ACTION%"=="install" if not "%HYPERATE_ACTION%"=="uninstall" exit /b 1
%HYPERATE_PYTHON% tools\install.py %HYPERATE_ACTION% --interactive %2 %3 %4 %5 %6 %7 %8 %9
goto done
:stream
%HYPERATE_PYTHON% tools\stream_server.py --interactive %2 %3 %4 %5 %6 %7 %8 %9
:done
set "HYPERATE_RESULT=%errorlevel%"
pause
exit /b %HYPERATE_RESULT%
