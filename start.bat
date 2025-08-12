@echo off
chcp 65001
echo 启动天然气表监控系统...
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.7+
    pause
    exit /b 1
)

REM 检查依赖是否安装
echo 检查依赖包...
pip install -r requirements.txt

REM 启动程序
echo 启动监控程序...
python main.py

pause 