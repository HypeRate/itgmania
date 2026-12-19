@echo off
call "%~dp0tools\windows.cmd" install %*
exit /b %errorlevel%
