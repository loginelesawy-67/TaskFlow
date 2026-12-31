@echo off
cd /d "%~dp0"
python taskflow.py
if errorlevel 1 pause
