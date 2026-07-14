@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   实验5：软件重构与交付 - 加减法口算练习
echo ============================================
echo.

set PYTHON=C:\Users\NewUser\.workbuddy\binaries\python\envs\default\Scripts\python.exe

echo [1/2] 运行TDD测试...
"%PYTHON%" tests\run_tests.py
echo.

echo [2/2] 启动Web应用...
echo 访问地址: http://127.0.0.1:5005
echo 按 Ctrl+C 停止服务
echo.

start http://127.0.0.1:5005
"%PYTHON%" app.py

pause
