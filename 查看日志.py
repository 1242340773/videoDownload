#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
日志查看器 - 查看最新的下载日志
"""

import os
from pathlib import Path
from datetime import datetime

def view_latest_log():
    """查看最新的日志文件"""
    log_dir = Path("logs")
    
    if not log_dir.exists():
        print("❌ 日志目录不存在")
        return
    
    # 获取所有日志文件
    log_files = sorted(log_dir.glob("download_*.log"))
    
    if not log_files:
        print("❌ 没有找到日志文件")
        return
    
    # 获取最新的日志文件
    latest_log = log_files[-1]
    
    print("="*60)
    print(f"📝 最新日志文件: {latest_log.name}")
    print(f"📅 创建时间: {datetime.fromtimestamp(latest_log.stat().st_mtime)}")
    print("="*60)
    print()
    
    # 读取并显示日志内容
    try:
        with open(latest_log, 'r', encoding='utf-8') as f:
            content = f.read()
            print(content)
    except Exception as e:
        print(f"❌ 读取日志失败: {e}")
    
    print()
    print("="*60)
    print(f"💡 提示: 可以使用文本编辑器打开查看详细日志")
    print(f"📁 文件位置: {latest_log.absolute()}")
    print("="*60)

def view_all_logs():
    """查看所有日志文件列表"""
    log_dir = Path("logs")
    
    if not log_dir.exists():
        print("❌ 日志目录不存在")
        return
    
    log_files = sorted(log_dir.glob("download_*.log"), reverse=True)
    
    if not log_files:
        print("❌ 没有找到日志文件")
        return
    
    print("="*60)
    print("📚 所有日志文件")
    print("="*60)
    print()
    
    for i, log_file in enumerate(log_files, 1):
        file_size = log_file.stat().st_size
        file_time = datetime.fromtimestamp(log_file.stat().st_mtime)
        size_kb = file_size / 1024
        
        print(f"{i}. {log_file.name}")
        print(f"   📅 {file_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   📦 {size_kb:.1f} KB")
        print()

if __name__ == "__main__":
    import sys
    
    print("\n🔍 日志查看器\n")
    
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        view_all_logs()
    else:
        view_latest_log()
