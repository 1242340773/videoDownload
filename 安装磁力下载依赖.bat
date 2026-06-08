@echo off
chcp 65001 >nul
echo ========================================
echo 磁力下载功能 - 依赖安装
echo ========================================
echo.

echo 正在安装libtorrent...
echo.

pip install libtorrent

if %errorlevel% neq 0 (
    echo.
    echo ========================================
    echo 安装失败!
    echo ========================================
    echo.
    echo 可能的原因:
    echo 1. 缺少 Visual C++ Redistributable
    echo 2. Python版本太新(建议使用3.11或3.12)
    echo 3. 网络连接问题
    echo.
    echo 解决方案:
    echo 1. 下载安装 VC++ 运行库:
    echo    https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist
    echo.
    echo 2. 查看详细解决方案:
    echo    查看文件: libtorrent安装问题解决.md
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo 安装完成!
echo ========================================
echo.
echo 正在验证安装...
python -c "import libtorrent as lt; print('libtorrent版本:', lt.version)"

if %errorlevel% neq 0 (
    echo.
    echo ========================================
    echo 警告: libtorrent安装成功但导入失败!
    echo ========================================
    echo.
    echo 这通常是因为缺少 Visual C++ Redistributable
    echo.
    echo 请:
    echo 1. 下载并安装 VC++ 运行库
    echo 2. 重启电脑
    echo 3. 查看详细解决方案: libtorrent安装问题解决.md
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo 安装成功! 可以正常使用磁力下载功能
echo ========================================
echo.
echo 运行程序: py app_main.py
echo.
pause
