@echo off
chcp 65001 >nul
echo ============================================================
echo   实验8：基于复用的软件构造 - 加减法口算练习
echo ============================================================

cd /d "%~dp0"

set PYTHON=C:\Users\NewUser\.workbuddy\binaries\python\envs\default\Scripts\python.exe

echo 正在启动Web服务器...
echo 访问地址: http://127.0.0.1:5008
echo.

start "" http://127.0.0.1:5008

"%PYTHON%" app.py

pause
