@echo off
rem Double-click to collect the PC details for the Snaefell track project. No questions: it runs, writes
rem a new rig_info_<date>.txt on the Desktop and closes.
rem Read-only: runs as a normal user (not administrator), with no profile scripts, and changes nothing.
rem Details at the top of rig_info.ps1.
powershell -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0rig_info.ps1"
