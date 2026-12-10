@echo off
rem Double-click to collect the PC details for the Snaefell track project (reads only; installs nothing).
rem Runs rig_info.ps1 from this folder and saves rig_info_<date>.txt on the Desktop.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0rig_info.ps1"
echo.
pause
