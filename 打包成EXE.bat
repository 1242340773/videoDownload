@echo off
chcp 65001 >nul
echo ========================================
echo  打包视频下载器为EXE
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] 检查PyInstaller...
.venv\Scripts\pip.exe show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在安装PyInstaller...
    .venv\Scripts\pip.exe install pyinstaller
) else (
    echo ✅ PyInstaller已安装
)

echo.
echo [2/3] 开始打包...
echo 这可能需要几分钟时间，请耐心等待...
echo.

.venv\Scripts\pyinstaller.exe ^
    --name "视频下载器" ^
    --windowed ^
    --noconfirm ^
    --onefile ^
    --icon=icon_64x64.ico ^
    --add-data "pages;pages" ^
    --add-data "app_settings.json;." ^
    --hidden-import customtkinter ^
    --hidden-import yt_dlp ^
    --hidden-import yt_dlp.extractor ^
    --hidden-import yt_dlp.extractor.bilibili ^
    --hidden-import yt_dlp.extractor.youtube ^
    --hidden-import json ^
    --hidden-import threading ^
    --hidden-import pathlib ^
    --hidden-import uuid ^
    --hidden-import logging ^
    --hidden-import glob ^
    --hidden-import subprocess ^
    --hidden-import tkinter ^
    --hidden-import tkinter.filedialog ^
    --hidden-import tkinter.messagebox ^
    desktop_downloader_modular.py

echo.
echo [3/3] 打包完成！
echo.
echo ✅ EXE文件位置: dist\视频下载器.exe
echo.
echo 提示：
echo - 打包后的EXE文件可以独立运行，无需Python环境
echo - --windowed参数已启用，运行时会隐藏终端窗口
echo - 首次运行会在同目录生成 app_settings.json 和 download_history.json
echo - 可以将EXE文件复制到任何位置使用
echo.
echo 注意事项：
echo - cookies.txt 文件需要手动放在EXE同目录（如需登录下载）
echo - logs 文件夹会自动创建
echo.
pause
