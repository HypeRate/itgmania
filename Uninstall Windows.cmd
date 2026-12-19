@echo off
call "%~dp0tools\windows.cmd" uninstall %*
exit /b %errorlevel%
