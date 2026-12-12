@echo off
rem The factory CLI on PATH (the launcher adds this folder). Standard library Python only.
set "PYTHONPATH=%~dp0..\tools"
python -m factory %*
