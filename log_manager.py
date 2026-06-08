#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
日志管理模块
功能：配置和管理日志记录系统
"""

import logging
from datetime import datetime
from pathlib import Path


def setup_logging():
    """
    配置日志记录系统 - 按日期存储，当天日志追加到同一文件
    
    返回:
        tuple: (log_file, log_dir) 日志文件路径和日志目录路径
    """
    # 获取当前日期
    today = datetime.now()
    date_str = today.strftime('%Y%m%d')  # 日期：20260603
    
    # 创建日志目录结构：logs/YYYYMMDD/
    log_dir = Path("logs") / date_str
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # 日志文件名：当天的固定文件名 download.log
    log_file = log_dir / "download.log"
    
    # 配置日志格式
    log_format = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 文件处理器（追加模式，保存所有日志）
    file_handler = logging.FileHandler(log_file, encoding='utf-8', mode='a')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(log_format)
    
    # 控制台处理器（只显示重要信息）
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(log_format)
    
    # 配置根日志器
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    return log_file, log_dir


def get_log_dir():
    """
    获取当前日志目录
    
    返回:
        Path: 当前日期的日志目录路径
    """
    today = datetime.now().strftime('%Y%m%d')
    return Path("logs") / today


def open_log_folder():
    """
    打开当前日期的日志文件夹
    
    返回:
        bool: 是否成功打开
    """
    import subprocess
    import platform
    
    log_dir = get_log_dir()
    
    # 如果目录不存在，创建它
    if not log_dir.exists():
        log_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        # 根据操作系统打开文件夹
        system = platform.system()
        
        if system == 'Windows':
            subprocess.Popen(f'explorer "{log_dir.absolute()}"')
        elif system == 'Darwin':
            subprocess.Popen(['open', str(log_dir.absolute())])
        else:
            subprocess.Popen(['xdg-open', str(log_dir.absolute())])
        
        return True
    except Exception as e:
        print(f"打开日志文件夹失败: {e}")
        return False


# 初始化日志系统
log_file, log_dir = setup_logging()
logger = logging.getLogger(__name__)
