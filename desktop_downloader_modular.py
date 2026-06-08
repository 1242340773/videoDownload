#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
视频下载器 - 多任务队列版（模块化重构）
功能：支持多任务并发下载、暂停/继续、主题切换等
版本：v4.8
"""

# ==================== 导入日志管理模块 ====================
from log_manager import log_file, log_dir, logger

# ==================== 导入主应用类 ====================
from app_main import QueueDownloaderApp

# ==================== 导入设置管理模块 ====================
from settings_manager import settings_manager

# ==================== 修补platform.win32_ver ====================
# 问题：Python 3.13的platform.win32_ver()在某些Windows版本上会卡死
# 解决：修补该函数，添加异常处理
try:
    import platform
    original_win32_ver = platform.win32_ver
    def patched_win32_ver(*args, **kwargs):
        try:
            return original_win32_ver(*args, **kwargs)
        except:
            return ('10', '', '', '')
    platform.win32_ver = patched_win32_ver
except:
    pass


# ==================== 主函数 ====================

def main():
    """主函数"""
    logger.info("="*60)
    logger.info("视频下载器启动")
    logger.info(f"日志文件: {log_file}")
    logger.info(f"日志目录: {log_dir}")
    
    import sys
    logger.info(f"Python版本: {sys.version}")
    logger.info("="*60)
    
    print(f"\n{'='*60}")
    print(f"视频下载器 v4.8")
    print(f"日志文件: {log_file}")
    print(f"{'='*60}\n")
    
    app = QueueDownloaderApp()
    app.run()


if __name__ == "__main__":
    main()
