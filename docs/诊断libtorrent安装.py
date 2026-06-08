#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
libtorrent 安装诊断脚本
用于检查libtorrent是否正确安装和配置
"""

import sys
import platform

def check_python_version():
    """检查Python版本"""
    print(f"Python版本: {sys.version}")
    print(f"Python路径: {sys.executable}")
    
    version = sys.version_info
    if version.major == 3 and version.minor >= 13:
        print("⚠️  警告: Python 3.13可能太新,libtorrent支持可能不稳定")
        print("   建议使用 Python 3.11 或 3.12")
    elif version.major == 3 and version.minor >= 11:
        print("✅ Python版本兼容")
    else:
        print("⚠️  警告: Python版本较低,可能需要升级")
    print()

def check_system_info():
    """检查系统信息"""
    print(f"操作系统: {platform.system()} {platform.release()}")
    print(f"系统架构: {platform.machine()}")
    print()

def check_libtorrent():
    """检查libtorrent安装"""
    print("正在检查libtorrent...")
    try:
        import libtorrent as lt
        print(f"✅ libtorrent安装成功!")
        print(f"   版本: {lt.version}")
        print(f"   模块路径: {lt.__file__}")
        print()
        
        # 测试基本功能
        print("正在测试基本功能...")
        try:
            session = lt.session()
            print("✅ libtorrent会话创建成功")
            session = None  # 释放资源
            return True
        except Exception as e:
            print(f"❌ libtorrent功能测试失败: {e}")
            print()
            print("可能的原因:")
            print("  1. 缺少 Visual C++ Redistributable")
            print("  2. DLL文件损坏或不兼容")
            print("  3. Python版本不兼容")
            return False
            
    except ImportError as e:
        print(f"❌ libtorrent未安装或导入失败")
        print(f"   错误信息: {e}")
        print()
        print("解决方案:")
        print("  1. 安装libtorrent:")
        print("     pip install libtorrent")
        print()
        print("  2. 如果显示 'DLL load failed':")
        print("     - 安装 Visual C++ Redistributable")
        print("     - 下载: https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist")
        print("     - 安装后重启电脑")
        print()
        print("  3. 如果仍然失败:")
        print("     - 考虑使用 Python 3.11 或 3.12")
        print("     - 查看详细文档: libtorrent安装问题解决.md")
        return False

def check_dependencies():
    """检查其他依赖"""
    print("正在检查其他依赖...")
    dependencies = {
        'yt_dlp': 'yt-dlp',
        'customtkinter': 'customtkinter',
        'requests': 'requests',
    }
    
    all_ok = True
    for module_name, package_name in dependencies.items():
        try:
            __import__(module_name)
            print(f"  ✅ {package_name}")
        except ImportError:
            print(f"  ❌ {package_name} 未安装")
            all_ok = False
    
    print()
    if all_ok:
        print("✅ 所有依赖已安装")
    else:
        print("⚠️  部分依赖缺失,运行: pip install -r requirements.txt")
    print()

def main():
    """主函数"""
    print("="*60)
    print("libtorrent 安装诊断工具")
    print("="*60)
    print()
    
    check_python_version()
    check_system_info()
    lt_ok = check_libtorrent()
    check_dependencies()
    
    print("="*60)
    if lt_ok:
        print("✅ 诊断完成: libtorrent可以正常使用")
        print()
        print("你现在可以:")
        print("  1. 运行程序: py app_main.py")
        print("  2. 使用磁力下载功能")
    else:
        print("❌ 诊断完成: libtorrent无法使用")
        print()
        print("请查看文档解决:")
        print("  - libtorrent安装问题解决.md")
        print("  - 磁力下载功能说明.md")
    print("="*60)

if __name__ == "__main__":
    main()
