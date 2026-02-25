@echo off
chcp 65001 >nul
title 汽车竞品分析工具 v1.0 - MVP版本（模拟数据）
cd /d "%~dp0"
cls

echo ================================================
echo   汽车竞品分析工具 v1.0 - MVP版本
echo   模拟数据 | 快速演示
echo ================================================
echo.
echo 正在启动服务...
echo.
echo 启动后在浏览器中访问：
echo   http://127.0.0.1:8501
echo.
echo 或尝试：
echo   http://localhost:8501
echo.
echo 按 Ctrl+C 可停止服务
echo.
echo ================================================
echo.

python -m streamlit run app.py --server.port=8501 --server.headless=true --browser.gatherUsageStats=false

pause
