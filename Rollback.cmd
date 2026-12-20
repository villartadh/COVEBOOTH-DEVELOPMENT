@echo off
start "" /wait "%~dp0CoveSetup.exe" --rollback
exit /b %errorlevel%
