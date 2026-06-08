#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
下载管理模块
功能：管理下载任务、队列、Cookie、历史记录等
"""

import json
import threading
import uuid
import re
import logging
from pathlib import Path
from datetime import datetime

# 导入日志模块
from log_manager import logger

# 导入设置管理模块
from settings_manager import settings_manager


# ==================== 下载任务类 ====================

class DownloadTask:
    """下载任务对象 - 存储单个下载任务的状态和信息"""
    
    def __init__(self, url, quality, output_dir, mode='video', selected_files=None):
        """
        初始化下载任务
        
        参数:
            url: 视频链接地址或磁力链接
            quality: 画质选择（如"最佳画质"、"1080p"等）
            output_dir: 下载输出目录
            mode: 下载模式 ('video' 或 'magnet')
            selected_files: 磁力链接模式下选中的文件列表
        """
        # 任务基本信息
        self.id = str(uuid.uuid4())[:8]    # 生成8位唯一任务ID
        self.url = url                      # 视频链接或磁力链接
        self.quality = quality              # 画质设置
        self.output_dir = output_dir        # 下载目录
        self.mode = mode                    # 下载模式: 'video' 或 'magnet'
        self.selected_files = selected_files or []  # 磁力链接选中的文件
        
        # 任务状态
        self.status = 'waiting'             # 当前状态：waiting/downloading/paused/completed/error
        self.progress = 0.0                 # 下载进度（0-100）
        
        # 下载信息
        self.title = ''                     # 视频标题
        self.speed = ''                     # 下载速度
        self.eta = ''                       # 预计剩余时间
        self.elapsed = ''                   # 已用时间
        self.file_path = ''                 # 下载文件路径
        self.error_msg = ''                 # 错误信息
        
        # 控制标志
        self.stop_flag = False              # 停止标志（True=停止）
        self.pause_flag = False             # 暂停标志（True=暂停）
        
        # 线程相关
        self.ydl = None                     # yt-dlp实例（视频下载）
        self.magnet_downloader = None       # MagnetDownloader实例（磁力下载）
        self.thread = None                  # 下载线程
        self.start_time = None              # 开始下载时间


# ==================== 队列管理器 ====================

class DownloadQueueManager:
    """下载队列管理器"""
    
    def __init__(self, max_concurrent=3):
        """
        初始化下载队列管理器
        
        参数:
            max_concurrent: 最大并发下载数量
        """
        self.tasks = []
        self.max_concurrent = max_concurrent
        self.completed_tasks = []
        self.lock = threading.Lock()
        
        # 历史记录文件路径
        self.history_file = Path("download_history.json")
        
        # Cookie配置文件路径
        self.cookie_file = Path("cookies.txt")
        
        # 从设置管理器加载默认下载路径
        self.default_download_dir = settings_manager.get_download_path()
        
        # 路径修改回调
        self.path_change_callbacks = []
        
        # 启动时加载历史记录
        self.load_history()
    
    def load_history(self):
        """从JSON文件加载历史记录"""
        try:
            if self.history_file.exists():
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                
                # 确保completed_tasks是列表
                completed_list = history_data.get('completed_tasks', [])
                if not isinstance(completed_list, list):
                    logger.warning("历史记录格式错误，已重置")
                    return
                
                # 恢复已完成的任务
                for task_data in completed_list:
                    # 确保task_data是字典
                    if not isinstance(task_data, dict):
                        continue
                    
                    task = DownloadTask(
                        url=task_data.get('url', ''),
                        quality=task_data.get('quality', '最佳画质'),
                        output_dir=task_data.get('output_dir', './downloads')
                    )
                    task.id = task_data.get('id', task.id)
                    task.title = task_data.get('title', 'Unknown')
                    task.status = task_data.get('status', 'completed')
                    task.progress = task_data.get('progress', 100.0)
                    task.file_path = task_data.get('file_path', '')
                    task.start_time = task_data.get('start_time')
                    task.elapsed = task_data.get('elapsed', '')
                    self.completed_tasks.append(task)
                
                logger.info(f"已加载 {len(self.completed_tasks)} 条历史记录")
        except Exception as e:
            logger.error(f"加载历史记录失败: {e}")
    
    def save_history(self):
        """保存历史记录到JSON文件"""
        try:
            history_data = {
                'completed_tasks': []
            }
            
            # 序列化已完成的任务
            for task in self.completed_tasks:
                task_data = {
                    'id': task.id,
                    'url': task.url,
                    'quality': task.quality,
                    'output_dir': task.output_dir,
                    'title': task.title,
                    'status': task.status,
                    'progress': task.progress,
                    'file_path': task.file_path,
                    'start_time': task.start_time,
                    'elapsed': task.elapsed
                }
                history_data['completed_tasks'].append(task_data)
            
            # 写入文件
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"已保存 {len(self.completed_tasks)} 条历史记录")
        except Exception as e:
            logger.error(f"保存历史记录失败: {e}")
    
    def add_task(self, url, quality, output_dir, mode='video', selected_files=None):
        """
        添加下载任务
        
        参数:
            url: 视频链接或磁力链接
            quality: 画质设置
            output_dir: 输出目录
            mode: 下载模式 ('video' 或 'magnet')
            selected_files: 磁力链接模式下选中的文件列表
        
        返回:
            DownloadTask: 新创建的任务对象
        """
        with self.lock:
            task = DownloadTask(url, quality, output_dir, mode, selected_files)
            self.tasks.append(task)
            return task
    
    def remove_task(self, task_id):
        """
        移除任务
        
        参数:
            task_id: 任务ID
        
        返回:
            bool: 是否成功移除
        """
        with self.lock:
            for task in self.tasks:
                if task.id == task_id:
                    self.tasks.remove(task)
                    return True
            return False
    
    def pause_task(self, task_id):
        """
        暂停任务
        
        参数:
            task_id: 任务ID
        
        返回:
            bool: 是否成功暂停
        """
        with self.lock:
            for task in self.tasks:
                if task.id == task_id and task.status == 'downloading':
                    task.pause_flag = True
                    task.status = 'paused'
                    return True
            return False
    
    def resume_task(self, task_id, start_func):
        """
        恢复任务
        
        参数:
            task_id: 任务ID
            start_func: 启动下载的函数
        
        返回:
            bool: 是否成功恢复
        """
        with self.lock:
            for task in self.tasks:
                if task.id == task_id and task.status == 'paused':
                    task.pause_flag = False
                    task.status = 'downloading'
                    thread = threading.Thread(target=start_func, args=(task,), daemon=True)
                    task.thread = thread
                    thread.start()
                    return True
            return False
    
    def get_running_count(self):
        """
        获取正在运行的任务数量
        
        返回:
            int: 运行中的任务数
        """
        return sum(1 for t in self.tasks if t.status == 'downloading')
    
    def get_waiting_tasks(self):
        """
        获取等待中的任务列表
        
        返回:
            list: 等待中的任务列表
        """
        return [t for t in self.tasks if t.status == 'waiting']
    
    def find_task(self, task_id):
        """
        查找任务
        
        参数:
            task_id: 任务ID
        
        返回:
            DownloadTask or None: 任务对象
        """
        for task in self.tasks + self.completed_tasks:
            if task.id == task_id:
                return task
        return None
    
    def is_logged_in(self, platform='bilibili'):
        """
        检测是否已登录指定平台
        
        参数:
            platform: 平台名称 ('bilibili', 'youtube'等)
        
        返回:
            bool: 是否已登录
        """
        try:
            # 检查Cookie文件是否存在
            if not self.cookie_file.exists():
                return False
            
            # 读取Cookie文件内容
            with open(self.cookie_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            if not content:
                return False
            
            # 根据不同平台检查Cookie格式
            if platform == 'bilibili':
                # B站Cookie检测（多种方式）
                # 方式1：检查SESSDATA（最可靠）
                if 'SESSDATA' in content:
                    return True
                # 方式2：检查DedeUserID + bili_jct组合（也说明已登录）
                if 'DedeUserID' in content and 'bili_jct' in content:
                    # 进一步验证DedeUserID不是0或空
                    uid_match = re.search(r'DedeUserID=(\d+)', content)
                    if uid_match and uid_match.group(1) != '0':
                        return True
                return False
            elif platform == 'youtube':
                # YouTube Cookie必须包含SID或__Secure-3PSID
                return 'SID' in content or '__Secure-3PSID' in content
            else:
                # 其他平台：只要有Cookie内容就认为已登录
                return len(content) > 50
                
        except Exception as e:
            logger.error(f"检查登录状态失败: {e}")
            return False
    
    def get_cookie_string(self):
        """
        获取Cookie字符串
        
        返回:
            str: Cookie字符串，如果不存在则返回空字符串
        """
        try:
            if self.cookie_file.exists():
                with open(self.cookie_file, 'r', encoding='utf-8') as f:
                    return f.read().strip()
            return ''
        except Exception as e:
            logger.error(f"读取Cookie失败: {e}")
            return ''
    
    def get_cookie_dict(self):
        """
        获取Cookie字典格式（用于yt-dlp的cookies参数）
        
        返回:
            dict: Cookie字典，如果不存在则返回None
        """
        try:
            cookie_str = self.get_cookie_string()
            if not cookie_str:
                return None
            
            # 解析Cookie字符串为字典
            cookies = {}
            for item in cookie_str.split(';'):
                item = item.strip()
                if '=' in item:
                    key, value = item.split('=', 1)
                    cookies[key.strip()] = value.strip()
            
            return cookies if cookies else None
        except Exception as e:
            logger.error(f"解析Cookie字典失败: {e}")
            return None
    
    def get_video_platform(self, url):
        """
        根据URL判断视频平台
        
        参数:
            url: 视频链接
        
        返回:
            str: 平台名称 ('bilibili', 'youtube', 'douyin'等)
        """
        url_lower = url.lower()
        if 'bilibili.com' in url_lower or 'b23.tv' in url_lower:
            return 'bilibili'
        elif 'youtube.com' in url_lower or 'youtu.be' in url_lower:
            return 'youtube'
        elif 'douyin.com' in url_lower or 'iesdouyin.com' in url_lower:
            return 'douyin'
        elif 'kuaishou.com' in url_lower:
            return 'kuaishou'
        elif 'weibo.com' in url_lower:
            return 'weibo'
        else:
            return 'unknown'
    
    def set_download_path(self, path):
        """
        设置默认下载路径
        
        参数:
            path: 新的下载路径
        
        返回:
            bool: 是否成功设置
        """
        try:
            # 确保路径存在
            Path(path).mkdir(parents=True, exist_ok=True)
            self.default_download_dir = path
            
            # 保存到设置管理器（持久化）
            settings_manager.set_download_path(path)
            
            # 通知所有回调
            for callback in self.path_change_callbacks:
                try:
                    callback(path)
                except Exception as e:
                    logger.error(f"路径变更回调执行失败: {e}")
            
            logger.info(f"下载路径已更新: {path}")
            return True
        except Exception as e:
            logger.error(f"设置下载路径失败: {e}")
            return False
    
    def get_download_path(self):
        """
        获取默认下载路径
        
        返回:
            str: 默认下载路径
        """
        return self.default_download_dir
    
    def add_path_change_callback(self, callback):
        """
        添加路径变更回调函数
        
        参数:
            callback: 回调函数，接收新路径作为参数
        """
        self.path_change_callbacks.append(callback)
