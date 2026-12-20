@echo off
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto deps
py -3 -m venv .venv || python -m venv .venv || goto fim
:deps
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fim
.venv\Scripts\python.exe -m jobs.ingestion_job
:fim
pause
