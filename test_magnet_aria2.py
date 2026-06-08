#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试磁力下载功能（基于 aria2）
"""

from magnet_downloader import MagnetDownloader, is_magnet_link, extract_magnet_hash

print("=" * 60)
print("磁力下载功能测试（aria2 版本）")
print("=" * 60)

# 测试 1: 磁力下载器初始化
print("\n[测试 1] 磁力下载器初始化...")
try:
    md = MagnetDownloader()
    print(f"✅ 初始化成功")
    print(f"   aria2 路径: {md.aria2c_path}")
    print(f"   aria2 存在: {md.aria2c_path is not None}")
except Exception as e:
    print(f"❌ 初始化失败: {e}")

# 测试 2: 磁力链接格式检测
print("\n[测试 2] 磁力链接格式检测...")
test_urls = [
    "magnet:?xt=urn:btih:0123456789ABCDEF0123456789ABCDEF01234567",
    "https://example.com/video.mp4",
    "magnet:?xt=urn:btih:ABCDEF0123456789ABCDEF0123456789ABCDEF0123&dn=Test+Video"
]

for url in test_urls:
    is_magnet = is_magnet_link(url)
    hash_value = extract_magnet_hash(url) if is_magnet else None
    print(f"  {'✅' if is_magnet else '❌'} {url[:50]}...")
    if is_magnet:
        print(f"      Hash: {hash_value}")

# 测试 3: aria2 可执行文件检查
print("\n[测试 3] aria2 可执行文件检查...")
import os
if md.aria2c_path:
    exists = os.path.exists(md.aria2c_path)
    size = os.path.getsize(md.aria2c_path) if exists else 0
    print(f"✅ aria2c.exe 存在: {exists}")
    print(f"   文件大小: {size / (1024*1024):.2f} MB")
    print(f"   文件路径: {md.aria2c_path}")
else:
    print("❌ aria2c.exe 未找到")

# 测试 4: 版本检查
print("\n[测试 4] aria2 版本检查...")
if md.aria2c_path:
    try:
        import subprocess
        result = subprocess.run(
            [md.aria2c_path, '--version'],
            capture_output=True,
            text=True,
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ {version_line}")
        else:
            print(f"❌ 无法获取版本信息")
    except Exception as e:
        print(f"❌ 版本检查失败: {e}")

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("\n现在可以:")
print("1. 启动程序: .venv\\Scripts\\python.exe app_main.py")
print("2. 在添加下载页面输入磁力链接")
print("3. 程序会自动解析并下载")
print("\n注意事项:")
print("- 首次使用会自动下载 aria2（约 5.4MB）")
print("- 确保磁力链接格式正确")
print("- 下载速度取决于种子健康度")
