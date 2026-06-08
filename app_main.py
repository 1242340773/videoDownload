#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
主应用模块
功能：视频下载工具的GUI主应用类
"""

import os
import sys
import time
import threading
import traceback
from datetime import datetime
from pathlib import Path
import uuid

# 导入GUI库
import customtkinter as ctk
from tkinter import filedialog, messagebox

# 导入日志管理模块
from log_manager import log_file, log_dir, logger

# 导入下载管理模块
from download_manager import DownloadTask, DownloadQueueManager

# 导入设置管理模块
from settings_manager import settings_manager

# 导入页面模块
from pages import AddDownloadPage, TaskListPage, SettingsPage

# 导入下载引擎
try:
    import yt_dlp
except ImportError:
    print("⚠️ 请先安装依赖: pip install yt-dlp")
    sys.exit(1)


# ==================== 主应用类 ====================

class QueueDownloaderApp:
    """多任务队列版下载工具"""
    
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("视频下载器")
        self.root.geometry("1000x700")
        self.root.minsize(900, 600)
        
        # 从设置管理器加载并发数量
        max_concurrent = settings_manager.get_max_concurrent()
        
        # 下载队列管理器（会从settings_manager加载路径）
        self.queue_manager = DownloadQueueManager(max_concurrent=max_concurrent)
        
        # 页面容器
        self.pages = {}
        
        # 创建界面
        self.setup_ui()
        
        # 历史记录文件
        self.history_file = Path("download_history.json")
    
    def setup_ui(self, theme="Dark"):
        """创建界面
        
        Args:
            theme: 主题名称 ("Dark" 或 "Light")
        """
        # 先设置CustomTkinter主题
        ctk.set_appearance_mode(theme)
        ctk.set_default_color_theme("blue")
        
        # 定义两套配色方案
        self.color_schemes = {
            "Dark": {
                'bg_dark': '#1a1a2e',
                'bg_card': '#16213e',
                'bg_input': '#0f3460',
                'primary': '#7c3aed',
                'primary_hover': '#6d28d9',
                'text_primary': '#f1f5f9',
                'text_secondary': '#94a3b8',
                'border': '#334155',
                'success': '#10b981',
                'warning': '#f59e0b',
                'error': '#ef4444'
            },
            "Light": {
                'bg_dark': '#f8fafc',
                'bg_card': '#ffffff',
                'bg_input': '#f1f5f9',
                'primary': '#7c3aed',
                'primary_hover': '#6d28d9',
                'text_primary': '#0f172a',
                'text_secondary': '#64748b',
                'border': '#e2e8f0',
                'success': '#059669',
                'warning': '#d97706',
                'error': '#dc2626'
            }
        }
        
        # 使用传入的主题配色
        self.colors = self.color_schemes[theme]
        self.current_theme = theme  # 记录当前主题
        
        # 设置窗口背景色
        self.root.configure(fg_color=self.colors['bg_dark'])
        
        # 主框架
        main_frame = ctk.CTkFrame(self.root, fg_color=self.colors['bg_dark'])
        main_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # 标题栏
        header_frame = ctk.CTkFrame(main_frame, fg_color=self.colors['bg_dark'])
        header_frame.pack(fill="x", pady=(10, 8), padx=15)
        
        icon_label = ctk.CTkLabel(header_frame, text="🎬", font=ctk.CTkFont(size=28))
        icon_label.pack(side="left", padx=(0, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="视频下载器",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.colors['text_primary']
        )
        title_label.pack(side="left")
        
        # 队列信息标签
        self.queue_label = ctk.CTkLabel(
            header_frame,
            text="队列: 0/3 运行",
            font=ctk.CTkFont(size=12),
            text_color=self.colors['text_secondary']
        )
        self.queue_label.pack(side="right")
        
        # 初始化队列标签显示
        self.update_queue_label()
        
        # 主内容区域（左侧菜单 + 右侧内容）
        content_frame = ctk.CTkFrame(main_frame, fg_color=self.colors['bg_dark'])
        content_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        content_frame.grid_columnconfigure(0, weight=0)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # 左侧菜单
        self.sidebar = ctk.CTkFrame(content_frame, fg_color=self.colors['bg_card'], width=180, corner_radius=12)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.sidebar.grid_propagate(False)
        
        menu_title = ctk.CTkLabel(
            self.sidebar,
            text="导航菜单",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.colors['text_primary']
        )
        menu_title.pack(pady=(20, 15))
        
        # 菜单按钮
        self.menu_buttons = {}
        self.current_page = None
        
        menu_items = [
            ("⬇️", "添加下载", "add"),
            ("📋", "下载列表", "list"),
            ("⚙️", "系统设置", "settings")
        ]
        
        for icon, text, page_id in menu_items:
            btn = self.create_menu_button(icon, text, page_id)
            btn.pack(fill="x", padx=10, pady=5)
            self.menu_buttons[page_id] = btn
        
        # 右侧内容区域
        self.content_area = ctk.CTkFrame(content_frame, fg_color="transparent")
        self.content_area.grid(row=0, column=1, sticky="nsew")
        
        # 构建页面
        self.build_add_download_page()
        self.build_task_list_page()
        self.build_settings_page()
        
        # 默认显示添加下载页面
        self.select_page("add")
    
    def create_menu_button(self, icon, text, page_id):
        """创建菜单按钮"""
        btn = ctk.CTkButton(
            self.sidebar,
            text=f"{icon} {text}",
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=8,
            fg_color="transparent",
            text_color=self.colors['text_primary'],
            hover_color=self.colors['bg_input'],
            command=lambda: self.select_page(page_id)
        )
        btn.page_id = page_id
        return btn
    
    def select_page(self, page_id):
        """切换页面"""
        for page in self.pages.values():
            page.pack_forget()
        
        if page_id in self.pages:
            self.pages[page_id].pack(fill="both", expand=True, padx=5, pady=5)
            
            # 如果切换到下载页面，刷新路径显示
            if page_id == 'add' and hasattr(self, 'add_page'):
                self.add_page.refresh_path()
        
        for btn in self.menu_buttons.values():
            if btn.page_id == page_id:
                btn.configure(
                    fg_color=self.colors['primary'],
                    hover_color=self.colors['primary_hover'],
                    text_color="white"
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    hover_color=self.colors['bg_input'],
                    text_color=self.colors['text_primary']
                )
        
        self.current_page = page_id
    
    def build_add_download_page(self):
        """构建添加下载页面"""
        self.add_page = AddDownloadPage(
            parent=self.content_area,
            colors=self.colors,
            add_callback=self.add_to_queue,
            queue_manager=self.queue_manager  # 传入queue_manager
        )
        self.pages["add"] = self.add_page.get_widget()
    
    def build_task_list_page(self):
        """构建下载列表页面"""
        self.task_list_page = TaskListPage(
            parent=self.content_area,
            colors=self.colors,
            queue_manager=self.queue_manager
        )
        self.pages["list"] = self.task_list_page.get_widget()
    
    def build_settings_page(self):
        """构建系统设置页面"""
        self.settings_page = SettingsPage(
            parent=self.content_area,
            colors=self.colors,
            queue_manager=self.queue_manager,
            current_theme=self.current_theme  # 传递当前主题
        )
        self.settings_page.set_apply_callback(self.on_settings_applied)
        self.settings_page.set_check_tasks_callback(self.check_and_start_tasks)
        self.settings_page.set_theme_changed_callback(self.on_theme_changed)
        self.settings_page.set_queue_label_update_callback(self.update_queue_label)  # 设置队列标签更新回调
        self.pages["settings"] = self.settings_page.get_widget()
        
        # 将系统设置页面引用传递给添加下载页面（用于路径同步）
        if hasattr(self, 'add_page'):
            self.add_page.set_settings_page_ref(self.settings_page)
    
    def on_theme_changed(self, new_theme):
        """主题切换后的回调"""
        self.current_theme = new_theme
        
        # 保存主题到设置
        settings_manager.set_theme(new_theme)
        
        # 延迟刷新UI，等待主题应用
        self.root.after(200, self._refresh_ui_for_theme)
    
    def _refresh_ui_for_theme(self):
        """刷新UI以应用新主题"""
        # 保存当前页面
        current_page = self.current_page
        
        # 销毁主框架及所有内容
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 重建整个UI（使用当前主题）
        self.pages.clear()
        self.setup_ui(theme=self.current_theme)  # ← 传入当前主题
        
        # 恢复当前页面
        if current_page in self.pages:
            self.select_page(current_page)
        
        # 强制更新
        self.root.update()
    
    def on_settings_applied(self, old_max, new_max):
        """设置应用后的回调"""
        # 更新队列标签显示
        self.update_queue_label()
        
        messagebox.showinfo(
            "成功",
            f"设置已应用\n\n"
            f"并发下载数量: {old_max} → {new_max}\n\n"
            f"设置已保存到配置文件"
        )
    
    def add_to_queue(self, url, quality, output_dir, mode='video', selected_files=None):
        """添加到下载队列"""
        if not url:
            messagebox.showwarning("警告", "请输入视频链接或磁力链接")
            return
        
        # 如果output_dir为空，使用queue_manager的默认路径
        if not output_dir:
            output_dir = self.queue_manager.get_download_path()
        
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # 添加任务到队列
        task = self.queue_manager.add_task(url, quality, output_dir, mode, selected_files)
        
        # 更新队列标签
        self.update_queue_label()
        
        # 刷新下载列表
        if hasattr(self, 'task_list_page'):
            self.task_list_page.refresh_list()
        
        # 显示成功消息
        mode_text = "磁力下载" if mode == 'magnet' else "视频下载"
        messagebox.showinfo("成功", f"已添加到下载队列\n\n任务ID: {task.id}\n模式: {mode_text}")
        
        # 清空URL输入框
        if hasattr(self, 'add_page'):
            self.add_page.clear_url()
            # 如果是磁力模式，清空文件列表
            if mode == 'magnet':
                self.add_page.magnet_file_checkboxes.clear()
                for checkbox in self.add_page.magnet_file_checkboxes:
                    checkbox[0].set(False)
        
        # 检查并启动任务
        self.check_and_start_tasks()
    
    def check_and_start_tasks(self):
        """检查并启动等待的任务"""
        running_count = self.queue_manager.get_running_count()
        waiting_tasks = self.queue_manager.get_waiting_tasks()
        
        # 启动等待的任务（不超过最大并发数）
        for task in waiting_tasks:
            if running_count >= self.queue_manager.max_concurrent:
                break
            
            self.start_download(task)
            running_count += 1
        
        # 刷新下载列表
        if hasattr(self, 'task_list_page'):
            self.task_list_page.refresh_list()
        
        # 更新队列标签
        self.update_queue_label()
    
    def start_download(self, task):
        """开始下载任务"""
        if task.status == 'downloading':
            return
        
        # 在新线程中启动下载
        thread = threading.Thread(target=self.download_task, args=(task,), daemon=True)
        task.thread = thread
        task.start_time = time.time()
        thread.start()
    
    def download_task(self, task, use_cookie=True):
        """
        下载任务
        
        参数:
            task: 下载任务对象
            use_cookie: 是否使用Cookie（用于降级重试）
        """
        try:
            # 根据模式选择下载方式
            if task.mode == 'magnet':
                self._download_magnet(task)
            else:
                self._download_video(task, use_cookie)
        
        except Exception as e:
            self._handle_download_error(task, e, use_cookie)
    
    def _download_video(self, task, use_cookie=True):
        """视频下载（原有逻辑）"""
        try:
            logger.info(f"="*60)
            logger.info(f"开始下载任务: {task.id}")
            logger.info(f"视频链接: {task.url}")
            logger.info(f"画质设置: {task.quality}")
            logger.info(f"输出目录: {task.output_dir}")
            logger.info(f"使用Cookie: {'是' if use_cookie else '否'}")
            
            platform = self.queue_manager.get_video_platform(task.url)
            is_logged_in = self.queue_manager.is_logged_in(platform) if use_cookie else False
            
            logger.info(f"视频平台: {platform}")
            logger.info(f"登录状态: {'已登录' if is_logged_in else '未登录'}")
            
            if is_logged_in:
                cookie_dict = self.queue_manager.get_cookie_dict()
                if cookie_dict:
                    logger.info(f"Cookie参数数量: {len(cookie_dict)}")
                    if 'SESSDATA' in cookie_dict:
                        logger.info("Cookie类型: SESSDATA (完整凭证)")
                    elif 'DedeUserID' in cookie_dict:
                        logger.info(f"Cookie类型: DedeUserID (UID: {cookie_dict.get('DedeUserID')})")
            
            # 配置yt-dlp
            ydl_opts = {
                'outtmpl': str(Path(task.output_dir) / '%(title)s.%(ext)s'),
                'format': 'bestvideo+bestaudio/best',
                'merge_output_format': 'mp4',
                'noplaylist': True,
                'no_warnings': False,
                'ignoreerrors': False,
                'retries': 3,
                'fragment_retries': 3,
                'concurrent_fragment_downloads': 5,
                'http_chunk_size': 104857600,
                'buffersize': 32768,
                'file_access_retries': 3,
                'progress_hooks': [self.progress_hook],
                # 只使用cookies参数（字典格式），不使用cookiefile（需要Netscape格式）
                'cookies': self.queue_manager.get_cookie_dict() if is_logged_in else None,
                # 添加必要的请求头，避免412错误
                'http_headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                    'Referer': 'https://www.bilibili.com/',
                },
            }
            
            task.ydl = yt_dlp.YoutubeDL(ydl_opts)
            task.status = 'downloading'
            
            # 提取视频信息（获取标题）
            try:
                logger.info(f"正在提取视频信息...")
                # 使用 extract_info 获取视频信息，但不下载
                info_dict = task.ydl.extract_info(task.url, download=False)
                if info_dict and 'title' in info_dict:
                    task.title = info_dict['title']
                    logger.info(f"视频标题: {task.title}")
                else:
                    logger.warning(f"未能提取视频标题")
                    # 使用URL作为备用标题
                    task.title = f"视频_{task.id}"
            except Exception as e:
                logger.warning(f"提取视频信息失败: {e}")
                # 使用URL的一部分作为备用标题
                task.title = f"视频_{task.id}"
            
            # 更新UI - 只刷新整个页面一次（状态从waiting变为downloading）
            self.root.after(0, self.task_list_page.refresh_list)
            
            # 执行下载
            with task.ydl:
                task.ydl.download([task.url])
            
            # 下载完成
            if not task.stop_flag:
                task.status = 'completed'
                task.progress = 100.0
                
                # 获取下载文件路径
                try:
                    # 方式1：从yt-dlp的info_dict中获取
                    # yt-dlp在下载完成后会把文件信息存储在最后的info_dict中
                    if hasattr(task.ydl, 'params') and 'outtmpl' in task.ydl.params:
                        outtmpl = task.ydl.params['outtmpl']
                        logger.info(f"输出模板: {outtmpl}")
                    
                    # 方式2：扫描输出目录，获取最新下载的文件
                    import glob
                    
                    # 先尝试精确匹配（如果有标题）
                    if task.title and task.title.strip():
                        output_pattern = str(Path(task.output_dir) / f"{task.title}.*")
                        files = glob.glob(output_pattern)
                        if files:
                            task.file_path = max(files, key=lambda f: os.path.getmtime(f))
                            logger.info(f"通过标题匹配找到文件: {task.file_path}")
                    
                    # 如果没找到，扫描所有最近修改的视频文件
                    if not task.file_path or not os.path.exists(task.file_path):
                        # 匹配常见视频格式
                        video_patterns = ['*.mp4', '*.mkv', '*.flv', '*.webm', '*.m4a', '*.mp3']
                        all_files = []
                        for pattern in video_patterns:
                            all_files.extend(glob.glob(str(Path(task.output_dir) / pattern)))
                        
                        if all_files:
                            # 获取最近10秒内修改的文件
                            import time
                            current_time = time.time()
                            recent_files = [
                                f for f in all_files 
                                if (current_time - os.path.getmtime(f)) < 30  # 30秒内
                            ]
                            
                            if recent_files:
                                # 选择最新修改的文件
                                task.file_path = max(recent_files, key=lambda f: os.path.getmtime(f))
                                logger.info(f"通过时间匹配找到文件: {task.file_path}")
                            else:
                                # 如果没有30秒内的文件，选择最新的文件
                                task.file_path = max(all_files, key=lambda f: os.path.getmtime(f))
                                logger.info(f"使用最新文件: {task.file_path}")
                        else:
                            logger.warning(f"在目录 {task.output_dir} 中未找到视频文件")
                    
                    # 验证文件是否存在
                    if task.file_path and not os.path.exists(task.file_path):
                        logger.warning(f"文件不存在: {task.file_path}")
                        task.file_path = ''
                        
                except Exception as e:
                    logger.warning(f"获取文件路径失败: {e}")
                    import traceback
                    logger.warning(traceback.format_exc())
                    task.file_path = ''
                
                logger.info(f"下载完成: {task.id}")
                logger.info(f"文件路径: {task.file_path}")
                
                # 移动到已完成任务
                with self.queue_manager.lock:
                    if task in self.queue_manager.tasks:
                        self.queue_manager.tasks.remove(task)
                        self.queue_manager.completed_tasks.append(task)
                
                # 保存历史记录
                self.queue_manager.save_history()
                
                # 更新UI - 下载完成时刷新整个页面（状态变化）
                self.root.after(0, self.task_list_page.refresh_list)
                self.root.after(0, self.update_queue_label)
                
                # 检查并启动下一个任务
                self.root.after(0, self.check_and_start_tasks)
        
        except Exception as e:
            if not task.stop_flag:
                error_msg = str(e)
                error_type = type(e).__name__
                
                # 检测是否为Cookie失效导致的错误
                is_cookie_error = False
                cookie_error_keywords = [
                    '412',  # HTTP 412 Precondition Failed
                    '403',  # HTTP 403 Forbidden
                    'login',  # 需要登录
                    'cookie',  # Cookie相关错误
                    'authentication',  # 认证失败
                    'premium',  # 会员专享
                ]
                
                error_msg_lower = error_msg.lower()
                for keyword in cookie_error_keywords:
                    if keyword in error_msg_lower:
                        is_cookie_error = True
                        break
                
                # 如果是使用Cookie下载失败，尝试降级为未登录模式重试
                if use_cookie and is_cookie_error:
                    logger.warning(f"="*60)
                    logger.warning(f"Cookie可能已失效，尝试降级为未登录模式重试...")
                    logger.warning(f"错误关键词匹配: {error_msg[:100]}")
                    
                    # 重置任务状态
                    task.status = 'waiting'
                    task.progress = 0.0
                    task.error_msg = None
                    
                    # 延迟2秒后重试
                    import time
                    time.sleep(2)
                    
                    # 递归调用，不使用Cookie
                    self.download_task(task, use_cookie=False)
                    return  # 直接返回，不执行后面的错误处理
                
                # 非Cookie错误或降级后仍然失败
                task.status = 'error'
                
                # 日志记录
                logger.error(f"="*60)
                logger.error(f"下载失败!")
                logger.error(f"任务ID: {task.id}")
                logger.error(f"错误类型: {error_type}")
                logger.error(f"错误信息: {error_msg}")
                logger.error(f"视频链接: {task.url}")
                logger.error(f"使用Cookie: {'是' if use_cookie else '否'}")
                
                # 记录完整堆栈追踪
                logger.error(f"完整错误堆栈:")
                logger.error(traceback.format_exc())
                print(f"\n完整错误堆栈已保存到日志文件: {log_file}")
                
                task.error_msg = error_msg
                
                # 更新UI - 下载错误时刷新整个页面（状态变化）
                self.root.after(0, self.task_list_page.refresh_list)
                self.root.after(0, self.update_queue_label)
    
    def _handle_download_error(self, task, error, use_cookie=True):
        """处理下载错误"""
        if task.stop_flag:
            return
        
        error_msg = str(error)
        error_type = type(error).__name__
        
        # 对于视频下载，检测是否为Cookie失效导致的错误
        if task.mode == 'video':
            is_cookie_error = False
            cookie_error_keywords = [
                '412',  # HTTP 412 Precondition Failed
                '403',  # HTTP 403 Forbidden
                'login',  # 需要登录
                'cookie',  # Cookie相关错误
                'authentication',  # 认证失败
                'premium',  # 会员专享
            ]
            
            error_msg_lower = error_msg.lower()
            for keyword in cookie_error_keywords:
                if keyword in error_msg_lower:
                    is_cookie_error = True
                    break
            
            # 如果是使用Cookie下载失败，尝试降级为未登录模式重试
            if use_cookie and is_cookie_error:
                logger.warning(f"="*60)
                logger.warning(f"Cookie可能已失效，尝试降级为未登录模式重试...")
                logger.warning(f"错误关键词匹配: {error_msg[:100]}")
                
                # 重置任务状态
                task.status = 'waiting'
                task.progress = 0.0
                task.error_msg = None
                
                # 延迟2秒后重试
                import time
                time.sleep(2)
                
                # 递归调用，不使用Cookie
                self._download_video(task, use_cookie=False)
                return  # 直接返回，不执行后面的错误处理
        
        # 非Cookie错误或降级后仍然失败，或磁力下载错误
        task.status = 'error'
        
        # 日志记录
        logger.error(f"="*60)
        logger.error(f"下载失败!")
        logger.error(f"任务ID: {task.id}")
        logger.error(f"下载模式: {'磁力下载' if task.mode == 'magnet' else '视频下载'}")
        logger.error(f"错误类型: {error_type}")
        logger.error(f"错误信息: {error_msg}")
        logger.error(f"链接: {task.url}")
        
        # 记录完整堆栈追踪
        logger.error(f"完整错误堆栈:")
        logger.error(traceback.format_exc())
        print(f"\n完整错误堆栈已保存到日志文件: {log_file}")
        
        task.error_msg = error_msg
        
        # 更新UI - 下载错误时刷新整个页面（状态变化）
        self.root.after(0, self.task_list_page.refresh_list)
        self.root.after(0, self.update_queue_label)
    
    def _download_magnet(self, task):
        """磁力链接下载（使用 yt-dlp）"""
        from magnet_downloader import MagnetDownloader
        import time
        
        try:
            logger.info(f"="*60)
            logger.info(f"开始磁力下载任务: {task.id}")
            logger.info(f"磁力链接: {task.url[:50]}...")
            logger.info(f"选中文件数: {len(task.selected_files)}")
            logger.info(f"输出目录: {task.output_dir}")
            
            # 创建磁力下载器
            magnet_downloader = MagnetDownloader()
            task.magnet_downloader = magnet_downloader
            task.status = 'downloading'
            
            # 更新UI
            self.root.after(0, self.task_list_page.refresh_list)
            
            # 执行下载（带进度回调）
            magnet_downloader.download_with_progress(
                magnet_url=task.url,
                task=task
            )
            
            # 下载完成
            if not task.stop_flag:
                task.status = 'completed'
                task.progress = 100.0
                
                logger.info(f"磁力下载完成: {task.id}")
                logger.info(f"下载文件: {task.file_path}")
                
                # 计算已用时间
                if task.start_time:
                    elapsed = time.time() - task.start_time
                    minutes = int(elapsed // 60)
                    seconds = int(elapsed % 60)
                    task.elapsed = f"{minutes}:{seconds:02d}"
                
                # 移动到已完成任务
                with self.queue_manager.lock:
                    if task in self.queue_manager.tasks:
                        self.queue_manager.tasks.remove(task)
                        self.queue_manager.completed_tasks.append(task)
                
                # 保存历史记录
                self.queue_manager.save_history()
                
                # 更新UI
                self.root.after(0, self.task_list_page.refresh_list)
                self.root.after(0, self.update_queue_label)
                
                # 检查并启动下一个任务
                self.root.after(0, self.check_and_start_tasks)
        
        except Exception as e:
            if not task.stop_flag:
                task.status = 'error'
                task.error_msg = str(e)
                logger.error(f"磁力下载失败: {e}")
                
                # 更新UI
                self.root.after(0, self.task_list_page.update_task_card, task)
    
    def _magnet_progress_hook(self, task, progress_info):
        """磁力下载进度回调"""
        task.progress = progress_info.get('progress', 0)
        task.speed = progress_info.get('speed', '')
        task.eta = progress_info.get('eta', '')
        
        # 更新UI
        self.root.after(0, self.task_list_page.update_task_card, task)
    
    def progress_hook(self, d):
        """视频下载进度回调"""
        if d['status'] == 'downloading':
            # 获取任务对象（通过遍历所有任务匹配）
            for task in self.queue_manager.tasks:
                # 更宽松的匹配条件：只要task.ydl存在且status是downloading
                if task.ydl and task.status == 'downloading':
                    # 解析进度百分比
                    percent_str = d.get('_percent_str', '0%').strip()
                    try:
                        task.progress = float(percent_str.replace('%', ''))
                    except:
                        pass
                    
                    task.speed = d.get('_speed_str', '')
                    task.eta = d.get('_eta_str', '')
                    
                    # 计算已用时间
                    if task.start_time:
                        elapsed = time.time() - task.start_time
                        minutes = int(elapsed // 60)
                        seconds = int(elapsed % 60)
                        task.elapsed = f"{minutes}:{seconds:02d}"
                    
                    # 只更新当前任务的卡片，不刷新整个页面（避免闪烁）
                    self.root.after(0, self.task_list_page.update_task_card, task)
                    break  # 只更新第一个匹配的任务
        
        elif d['status'] == 'finished':
            # 下载完成（合并阶段）
            for task in self.queue_manager.tasks:
                if task.ydl and task.status == 'downloading':
                    task.progress = 100.0
                    # 不改变status，让download_task方法处理状态变更
                    break
    
    def delete_task(self, task_id):
        """删除任务"""
        # 从队列中删除
        if self.queue_manager.remove_task(task_id):
            self.update_queue_label()
            self.task_list_page.refresh_list()
            return True
        return False
    
    def update_queue_label(self):
        """更新队列标签显示"""
        if hasattr(self, 'queue_label'):
            running = self.queue_manager.get_running_count()
            total = len(self.queue_manager.tasks)
            max_concurrent = self.queue_manager.max_concurrent
            self.queue_label.configure(text=f"队列: {running}/{max_concurrent} 运行 | 等待: {total - running}")
    
    def run(self):
        """运行应用"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            logger.info("程序被用户中断")
        except Exception as e:
            logger.error(f"程序异常退出: {e}")
            logger.error(traceback.format_exc())
        finally:
            logger.info("程序已退出")
