@echo off
title blitzless - actualizar builds
cd /d "%~dp0"
where python >nul 2>nul || (echo Necesitas Python 3: https://www.python.org/downloads/ & pause & exit /b 1)
python -m pip install -q -r requirements.txt
echo Saca tu clave gratis en https://developer.riotgames.com (dura 24 h).
set /p RIOT_REGION=Region [euw1]: 
if "%RIOT_REGION%"=="" set RIOT_REGION=euw1
python scripts\recolectar.py 2500 && python scripts\importar_objetos.py
pause
