"""
使用 ctypes 详细诊断 libtorrent 导入问题
"""
import sys
import os
import ctypes
from ctypes import wintypes

print("Python 版本:", sys.version)
print("Python 路径:", sys.executable)
print()

# 设置 DLL 搜索路径
venv_scripts = r"D:\videoDownload\.venv\Scripts"
libtorrent_path = r"D:\videoDownload\.venv\Lib\site-packages\libtorrent"

# 添加到 PATH
old_path = os.environ.get('PATH', '')
os.environ['PATH'] = venv_scripts + os.pathsep + libtorrent_path + os.pathsep + old_path

# 添加 DLL 目录
if hasattr(os, 'add_dll_directory'):
    try:
        os.add_dll_directory(venv_scripts)
        os.add_dll_directory(libtorrent_path)
        print("✅ 已添加 DLL 目录")
    except Exception as e:
        print(f"❌ 添加 DLL 目录失败: {e}")

# 尝试直接加载 .pyd 文件
pyd_file = os.path.join(libtorrent_path, "__init__.cp312-win_amd64.pyd")
print(f"\n尝试加载: {pyd_file}")
print(f"文件存在: {os.path.exists(pyd_file)}")

if os.path.exists(pyd_file):
    try:
        # 使用 LOAD_WITH_ALTERED_SEARCH_PATH 标志
        handle = ctypes.WinDLL(pyd_file)
        print("✅ .pyd 文件加载成功!")
    except Exception as e:
        print(f"❌ .pyd 文件加载失败: {e}")
        
        # 检查错误代码
        error_code = ctypes.GetLastError()
        print(f"   Windows 错误代码: {error_code}")
        
        if error_code == 126:
            print("   错误 126: 找不到指定的模块")
            print("   这通常意味着 .pyd 文件依赖的某个 DLL 缺失")
        elif error_code == 127:
            print("   错误 127: 找不到指定的程序")
        elif error_code == 193:
            print("   错误 193: %1 不是有效的 Win32 应用程序")

print("\n尝试使用完整路径导入 libtorrent:")
try:
    # 修改 sys.path
    if libtorrent_path not in sys.path:
        sys.path.insert(0, libtorrent_path)
    
    import libtorrent as lt
    print(f"✅ 成功! libtorrent 版本: {lt.version}")
except Exception as e:
    print(f"❌ 失败: {e}")
    print(f"\n建议:")
    print("1. 下载 Dependencies 工具 (https://github.com/lucasg/dependencies)")
    print("2. 使用它打开: " + pyd_file)
    print("3. 查看哪个 DLL 标记为缺失")
    print("\n或者:")
    print("运行以下命令查看详细错误:")
    print("  .venv\\Scripts\\python.exe -v -c \"import libtorrent\"")
