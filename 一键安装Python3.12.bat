@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ============================================================
echo Python 3.12 一键安装和虚拟环境重建脚本
echo ============================================================
echo.

:: 检查管理员权限
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ⚠️  警告: 建议以管理员身份运行此脚本
    echo    (右键点击脚本 -> 以管理员身份运行)
    echo.
    pause
)

:: 步骤1: 检查Python 3.12是否已安装
echo [步骤 1/6] 检查 Python 3.12 安装状态...
py -3.12 --version >nul 2>&1
if %errorLevel% equ 0 (
    echo ✅ Python 3.12 已安装
    py -3.12 --version
    goto :CREATE_VENV
) else (
    echo ❌ Python 3.12 未安装
    echo.
)

:: 步骤2: 检查安装程序是否存在
echo [步骤 2/6] 检查 Python 3.12 安装程序...
if exist "%TEMP%\python-3.12.9-amd64.exe" (
    echo ✅ 找到安装程序: %TEMP%\python-3.12.9-amd64.exe
) else (
    echo ❌ 未找到安装程序
    echo.
    echo 正在下载 Python 3.12.9...
    echo.
    
    :: 使用PowerShell下载
    powershell -Command "& {Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.9/python-3.12.9-amd64.exe' -OutFile '$env:TEMP\python-3.12.9-amd64.exe'}"
    
    if exist "%TEMP%\python-3.12.9-amd64.exe" (
        echo ✅ 下载完成
    ) else (
        echo ❌ 下载失败
        echo.
        echo 请手动下载:
        echo https://www.python.org/ftp/python/3.12.9/python-3.12.9-amd64.exe
        echo.
        pause
        exit /b 1
    )
)

echo.
echo ============================================================
echo 即将启动 Python 3.12 安装程序
echo ============================================================
echo.
echo ⚠️  安装时请务必勾选:
echo    ✅ Add python.exe to PATH
echo    ✅ Install launcher for all users
echo.
echo 安装完成后会自动继续...
echo.
pause

:: 步骤3: 启动安装程序
echo [步骤 3/6] 启动 Python 3.12 安装程序...
start /wait "" "%TEMP%\python-3.12.9-amd64.exe" /quiet InstallAllUsers=1 PrependPath=1 Include_launcher=1

echo.
echo 等待安装完成...
timeout /t 5 /nobreak >nul

:: 步骤4: 验证安装
echo [步骤 4/6] 验证 Python 3.12 安装...
py -3.12 --version >nul 2>&1
if %errorLevel% neq 0 (
    echo ❌ Python 3.12 安装失败或无法识别
    echo.
    echo 请尝试:
    echo 1. 重新运行安装程序
    echo 2. 手动勾选 "Add to PATH" 选项
    echo 3. 重启电脑后重试
    echo.
    pause
    exit /b 1
)

echo ✅ Python 3.12 安装成功
py -3.12 --version
echo.

:: 步骤5: 创建虚拟环境
:CREATE_VENV
echo [步骤 5/6] 重建虚拟环境...
echo.

:: 删除旧虚拟环境
echo 正在关闭可能占用虚拟环境的进程...
taskkill /F /IM python.exe >nul 2>&1
taskkill /F /IM pythonw.exe >nul 2>&1
timeout /t 2 /nobreak >nul

if exist ".venv" (
    echo 删除旧的虚拟环境...
    echo 尝试删除 .venv 目录...
    
    :: 尝试多次删除,确保成功
    rmdir /s /q .venv 2>nul
    if exist ".venv" (
        timeout /t 2 /nobreak >nul
        rmdir /s /q .venv 2>nul
    )
    
    if exist ".venv" (
        echo ❌ 无法删除 .venv 目录
        echo.
        echo 请手动删除:
        echo 1. 关闭所有Python程序
        echo 2. 关闭所有命令行窗口
        echo 3. 手动删除 D:\videoDownload\.venv 文件夹
        echo 4. 重新运行此脚本
        echo.
        pause
        exit /b 1
    ) else (
        echo ✅ 已删除旧虚拟环境
        echo.
    )
) else (
    echo ℹ️  未发现旧虚拟环境
    echo.
)

:: 创建新虚拟环境
echo 使用 Python 3.12 创建新的虚拟环境...
py -3.12 -m venv .venv

if %errorLevel% neq 0 (
    echo ❌ 虚拟环境创建失败
    pause
    exit /b 1
)

echo ✅ 虚拟环境创建成功
echo.

:: 步骤6: 安装依赖
echo [步骤 6/6] 安装项目依赖...
echo.

.venv\Scripts\python.exe -m pip install --upgrade pip

echo.
echo 正在安装依赖包...
.venv\Scripts\pip.exe install -r requirements.txt

if %errorLevel% neq 0 (
    echo ❌ 依赖安装失败
    pause
    exit /b 1
)

echo.
echo ============================================================
echo 安装完成! 正在验证 libtorrent...
echo ============================================================
echo.

:: 测试libtorrent
.venv\Scripts\python.exe -c "import libtorrent as lt; print('✅ libtorrent 版本:', lt.version)"

if %errorLevel% neq 0 (
    echo.
    echo ⚠️  libtorrent 安装成功但无法导入
    echo.
    echo 可能需要:
    echo 1. 安装 Visual C++ Redistributable
    echo 2. 下载地址: https://aka.ms/vs/17/release/vc_redist.x64.exe
    echo 3. 安装后重启电脑
    echo.
    echo 但视频下载功能仍然可用!
    echo.
)

echo.
echo ============================================================
echo 🎉 全部完成!
echo ============================================================
echo.
echo 你现在可以:
echo 1. 运行程序: py desktop_downloader_modular.py
echo 2. 或双击: 启动模块化版.bat
echo.
echo 如果 libtorrent 仍然无法使用:
echo - 查看: Python3.12安装指南.md
echo - 运行: .venv\Scripts\python.exe docs/诊断libtorrent安装.py
echo.
pause
