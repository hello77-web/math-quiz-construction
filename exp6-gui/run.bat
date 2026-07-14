@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   实验6：GUI软件构造 - 加减法口算练习
echo ============================================
echo.

set PYTHON=C:\Users\NewUser\.workbuddy\binaries\python\envs\default\Scripts\python.exe

echo [1/2] 运行测试...
"%PYTHON%" -m pytest tests/ -v 2>nul || "%PYTHON%" -m unittest discover -s tests -v
echo.

echo [2/2] 启动Web应用...
echo 访问地址: http://127.0.0.1:5006
echo 按 Ctrl+C 停止服务
echo.

start http://127.0.0.1:5006
"%PYTHON%" app.py

pause
