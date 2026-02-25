@echo off
chcp 65001 >nul
title 安装汽车竞品分析工具 v1.0
cd /d "%~dp0"
cls

echo ================================================
echo   汽车竞品分析工具 v1.0 - 自动安装向导
echo ================================================
echo.
echo 此脚本将自动安装所有依赖包
echo.
echo 注意：确保已安装 Python 3.14 或更高版本
echo.
echo ================================================
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.14或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] 检测到Python版本:
python --version
echo.

:: 升级pip
echo [2/3] 升级pip...
python -m pip install --upgrade pip --quiet
echo pip升级完成
echo.

:: 安装依赖
echo [3/3] 安装项目依赖...
python -m pip install --only-binary :all: -r requirements.txt
if errorlevel 1 (
    echo.
    echo [警告] 部分依赖安装失败，尝试使用标准安装...
    python -m pip install -r requirements.txt
)
echo.
echo ================================================
echo   安装完成！
echo ================================================
echo.
echo 现在可以运行：
echo   - 启动MVP版本.bat    （模拟数据演示）
echo   - 启动真实版本.bat  （实时抓取汽车之家数据）
echo.
echo 查看说明书.txt 了解详细使用方法
echo.
pause
