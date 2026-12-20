@echo off
title blitzless - importar builds
cd /d "%~dp0"
where python >nul 2>nul || (echo Necesitas Python 3: https://www.python.org/downloads/ & pause & exit /b 1)
python -m pip install -q -r requirements.txt
python scripts\importar_objetos.py
pause
