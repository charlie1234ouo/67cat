@echo off
cd /d "%~dp0"
echo Preparing...
where uv >nul 2>nul
if errorlevel 1 winget install --id=astral-sh.uv -e
set "PATH=%USERPROFILE%\.local\bin;%PATH%"
if not exist .venv uv venv --python 3.12
uv pip install -r requirements.txt
echo Rendering, please wait...
uv run render.py cat2027
echo Done.
start "" "out\formflux_cat2027.mp4"
pause
