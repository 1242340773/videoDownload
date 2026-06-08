"""
诊断 libtorrent DLL 依赖问题
"""
import os
import sys

print("=" * 60)
print("libtorrent DLL 依赖诊断")
print("=" * 60)

# 检查 libtorrent .pyd 文件
pyd_path = r"D:\videoDownload\.venv\Lib\site-packages\libtorrent\__init__.cp312-win_amd64.pyd"
print(f"\n检查文件: {pyd_path}")
print(f"文件存在: {os.path.exists(pyd_path)}")

if os.path.exists(pyd_path):
    size = os.path.getsize(pyd_path)
    print(f"文件大小: {size / (1024*1024):.2f} MB")

# 检查 VC++ DLL 是否存在
print("\n检查 VC++ 运行库 DLL:")
dll_names = [
    'msvcp140.dll',
    'vcruntime140.dll',
    'vcruntime140_1.dll',
    'msvcp140_1.dll',
    'msvcp140_2.dll',
]

import ctypes

system_paths = [
    r"C:\Windows\System32",
    r"D:\videoDownload\.venv\Scripts",
    r"D:\videoDownload\.venv\Lib\site-packages\libtorrent",
]

for dll in dll_names:
    found = False
    for path in system_paths:
        full_path = os.path.join(path, dll)
        if os.path.exists(full_path):
            print(f"  ✅ {dll} 找到于: {path}")
            found = True
            break
    
    if not found:
        # 尝试使用 ctypes 加载
        try:
            ctypes.WinDLL(dll)
            print(f"  ✅ {dll} 可通过系统加载")
        except:
            print(f"  ❌ {dll} 未找到")

# 尝试加载 libtorrent 并捕获详细错误
print("\n" + "=" * 60)
print("尝试导入 libtorrent:")
print("=" * 60)

try:
    # 添加虚拟环境的 Scripts 到 PATH
    venv_scripts = r"D:\videoDownload\.venv\Scripts"
    os.environ['PATH'] = venv_scripts + os.pathsep + os.environ['PATH']
    
    # 添加 DLL 目录
    if hasattr(os, 'add_dll_directory'):
        os.add_dll_directory(venv_scripts)
        os.add_dll_directory(r"D:\videoDownload\.venv\Lib\site-packages\libtorrent")
    
    import libtorrent as lt
    print(f"✅ libtorrent 导入成功!")
    print(f"   版本: {lt.version}")
    
except Exception as e:
    print(f"❌ 导入失败: {e}")
    print(f"\n错误类型: {type(e).__name__}")
    
    # 检查是否是依赖问题
    if "DLL load failed" in str(e):
        print("\n建议解决方案:")
        print("1. 安装完整的 Visual C++ Redistributable (x64)")
        print("   下载: https://aka.ms/vs/17/release/vc_redist.x64.exe")
        print("\n2. 尝试安装 MinGW 运行时:")
        print("   pip install msvc-runtime")
        print("\n3. 使用 conda 安装 libtorrent:")
        print("   conda install -c conda-forge libtorrent")
        print("\n4. 检查是否有冲突的 DLL 文件")

print("\n" + "=" * 60)
