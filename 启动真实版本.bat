@echo off
chcp 65001 >nul
title 汽车竞品分析工具 v1.0 - 真实抓取版本
cd /d "%~dp0"
cls

echo ================================================
echo   汽车竞品分析工具 v1.0 - 真实抓取版本
echo   实时抓取汽车之家数据
echo ================================================
echo.
echo 正在启动服务...
echo.
echo 启动后在浏览器中访问：
echo   http://127.0.0.1:8502
echo.
echo 或尝试：
echo   http://localhost:8502
echo.
echo 注意：
echo   - 首次启动需下载ChromeDriver，可能需要10-20秒
echo   - 点击"开始分析"需要10-20秒（启动Selenium）
echo   - 确保网络连接正常
echo.
echo 按 Ctrl+C 可停止服务
echo.
echo ================================================
echo.

python -m streamlit run app_real.py --server.port=8502 --server.headless=true --browser.gatherUsageStats=false

pause
