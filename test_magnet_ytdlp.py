#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试磁力链接解析功能（基于 yt-dlp）
"""

from magnet_downloader import MagnetDownloader

# 测试磁力链接（Ubuntu 20.04 ISO）
test_magnet = "magnet:?xt=urn:btih:0123456789ABCDEF0123456789ABCDEF01234567&dn=Test+Video"

print("=" * 60)
print("测试磁力链接解析（yt-dlp）")
print("=" * 60)

# 创建下载器
md = MagnetDownloader()

print("\n✅ 磁力下载器创建成功")
print(f"下载器类型: {type(md).__name__}")

# 测试磁力链接格式检查
from magnet_downloader import is_magnet_link, extract_magnet_hash

print(f"\n测试磁力链接检测:")
print(f"  是磁力链接: {is_magnet_link(test_magnet)}")
print(f"  Hash值: {extract_magnet_hash(test_magnet)}")

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("\n现在可以:")
print("1. 启动程序: .venv\\Scripts\\python.exe app_main.py")
print("2. 在添加下载页面输入磁力链接")
print("3. 程序会自动解析并下载")
