@echo off
chcp 65001 >nul
title 视频下载器- 模块化版
echo ========================================
echo    视频下载器 - 模块化版
echo ========================================
echo.

cd /d "%~dp0"

if not exist ".venv" (
    echo ❌ 未找到虚拟环境，请先运行 install.bat 安装依赖
    pause
    exit /b 1
)

echo ✓ 正在启动...
echo.

.venv\Scripts\python.exe desktop_downloader_modular.py

if errorlevel 1 (
    echo.
    echo ❌ 程序运行出错
    pause
)
