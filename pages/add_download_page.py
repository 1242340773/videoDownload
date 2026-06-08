#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
添加下载页面模块
"""

import customtkinter as ctk
from tkinter import filedialog


class AddDownloadPage:
    """添加下载页面"""
    
    def __init__(self, parent, colors, add_callback, queue_manager=None):
        """
        初始化添加下载页面
        
        Args:
            parent: 父容器
            colors: 配色方案字典
            add_callback: 添加任务的回调函数
            queue_manager: 队列管理器实例（用于获取默认路径）
        """
        self.parent = parent
        self.colors = colors
        self.add_callback = add_callback
        self.queue_manager = queue_manager
        
        # 获取根窗口
        self.root = self.parent.winfo_toplevel()
        
        # 系统设置页面引用（用于同步路径）
        self.settings_page_ref = None
        
        # 创建页面
        self.page = ctk.CTkFrame(self.parent, fg_color="transparent")
        self._build_ui()
    
    def _build_ui(self):
        """构建界面"""
        # 添加下载区域
        add_card = ctk.CTkFrame(self.page, fg_color=self.colors['bg_card'], corner_radius=12)
        add_card.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 下载模式选择（视频链接/磁力链接）
        mode_frame = ctk.CTkFrame(add_card, fg_color="transparent")
        mode_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        mode_label = ctk.CTkLabel(
            mode_frame,
            text="📥 下载模式",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.colors['text_primary']
        )
        mode_label.pack(anchor="w", pady=(0, 6))
        
        self.mode_var = ctk.StringVar(value="video")
        mode_switch_frame = ctk.CTkFrame(mode_frame, fg_color="transparent")
        mode_switch_frame.pack(fill="x")
        
        self.video_mode_btn = ctk.CTkButton(
            mode_switch_frame,
            text="🔗 视频链接",
            width=120,
            height=32,
            font=ctk.CTkFont(size=11, weight="bold"),
            command=lambda: self._switch_mode("video"),
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_hover'],
            corner_radius=8
        )
        self.video_mode_btn.pack(side="left", padx=(0, 10))
        
        self.magnet_mode_btn = ctk.CTkButton(
            mode_switch_frame,
            text="🧲 磁力链接",
            width=120,
            height=32,
            font=ctk.CTkFont(size=11, weight="bold"),
            command=lambda: self._switch_mode("magnet"),
            fg_color=self.colors['bg_input'],
            hover_color=self.colors['border'],
            corner_radius=8,
            text_color=self.colors['text_secondary']
        )
        self.magnet_mode_btn.pack(side="left")
        
        # URL输入
        url_frame = ctk.CTkFrame(add_card, fg_color="transparent")
        url_frame.pack(fill="x", padx=20, pady=(10, 10))
        
        self.url_label = ctk.CTkLabel(
            url_frame,
            text="🔗 视频链接",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.colors['text_primary']
        )
        self.url_label.pack(anchor="w", pady=(0, 6))
        
        self.url_entry = ctk.CTkEntry(
            url_frame,
            placeholder_text="粘贴视频链接，支持B站、抖音、YouTube等...",
            font=ctk.CTkFont(size=12),
            height=36,
            corner_radius=8,
            fg_color=self.colors['bg_input'],
            border_color=self.colors['border'],
            text_color=self.colors['text_primary']
        )
        self.url_entry.pack(fill="x")
        
        # 绑定URL输入事件（用于磁力链接自动解析）
        self.url_entry.bind('<FocusOut>', self._on_url_focus_out)
        self.url_entry.bind('<Return>', self._on_url_enter)
        
        # 磁力链接文件选择区域（默认隐藏）
        self.magnet_file_frame = ctk.CTkFrame(add_card, fg_color="transparent")
        
        magnet_file_label = ctk.CTkLabel(
            self.magnet_file_frame,
            text="📁 选择下载文件",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.colors['text_primary']
        )
        magnet_file_label.pack(anchor="w", pady=(0, 6))
        
        self.magnet_file_listbox_frame = ctk.CTkFrame(
            self.magnet_file_frame,
            fg_color=self.colors['bg_input'],
            corner_radius=8
        )
        self.magnet_file_listbox_frame.pack(fill="x", pady=(0, 6))
        
        self.magnet_file_listbox = ctk.CTkScrollableFrame(
            self.magnet_file_listbox_frame,
            height=150,
            fg_color="transparent"
        )
        self.magnet_file_listbox.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.magnet_file_checkboxes = []  # 存储文件复选框
        self.magnet_file_info = []  # 存储文件信息
        
        # 解析进度提示
        self.magnet_parse_label = ctk.CTkLabel(
            self.magnet_file_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=self.colors['text_secondary']
        )
        self.magnet_parse_label.pack(anchor="w", pady=(6, 0))
        
        # 画质和路径
        self.quality_path_frame = ctk.CTkFrame(add_card, fg_color="transparent")
        self.quality_path_frame.pack(fill="x", padx=20, pady=10)
        self.quality_path_frame.grid_columnconfigure(0, weight=1)
        self.quality_path_frame.grid_columnconfigure(1, weight=1)
        
        # 画质选择
        quality_label = ctk.CTkLabel(
            self.quality_path_frame,
            text="🎨 画质",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.colors['text_primary']
        )
        quality_label.grid(row=0, column=0, sticky="w", pady=(0, 6))
        
        self.quality_var = ctk.StringVar(value="🌟 最佳画质")
        quality_menu = ctk.CTkOptionMenu(
            self.quality_path_frame,
            variable=self.quality_var,
            values=["🌟 最佳画质", "💎 1080p", "✨ 720p", "👍 480p", "📱 360p"],
            font=ctk.CTkFont(size=11),
            height=32,
            corner_radius=8,
            fg_color=self.colors['bg_input'],
            button_color=self.colors['bg_input']
        )
        quality_menu.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        
        # 下载路径
        path_label = ctk.CTkLabel(
            self.quality_path_frame,
            text="📁 路径",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.colors['text_primary']
        )
        path_label.grid(row=0, column=1, sticky="w", pady=(0, 6))
        
        path_frame = ctk.CTkFrame(self.quality_path_frame, fg_color="transparent")
        path_frame.grid(row=1, column=1, sticky="ew")
        path_frame.grid_columnconfigure(0, weight=1)
        
        # 使用queue_manager的默认路径，如果没有则使用本地默认路径
        if self.queue_manager:
            initial_path = self.queue_manager.get_download_path()
        else:
            from pathlib import Path
            initial_path = str(Path.home() / "Downloads" / "videos")
        
        self.path_var = ctk.StringVar(value=initial_path)
        path_entry = ctk.CTkEntry(
            path_frame,
            textvariable=self.path_var,
            font=ctk.CTkFont(size=11),
            height=32,
            corner_radius=8,
            fg_color=self.colors['bg_input'],
            border_color=self.colors['border'],
            text_color=self.colors['text_primary']
        )
        path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        
        browse_btn = ctk.CTkButton(
            path_frame,
            text="📂",
            width=40,
            height=32,
            font=ctk.CTkFont(size=12),
            command=self.browse_directory,
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_hover'],
            corner_radius=8
        )
        browse_btn.grid(row=0, column=1)
        
        # 添加按钮
        btn_container = ctk.CTkFrame(add_card, fg_color="transparent")
        btn_container.pack(fill="x", padx=20, pady=(10, 15))
        
        add_btn = ctk.CTkButton(
            btn_container,
            text="➕  添加到下载列表",
            height=42,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._on_add,
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_hover'],
            corner_radius=10
        )
        add_btn.pack(fill="x")
    
    def _on_add(self):
        """添加按钮点击事件"""
        # 获取当前显示的路径
        current_path = self.path_var.get()
        
        # 如果有queue_manager，检查是否与系统设置一致
        if self.queue_manager:
            system_path = self.queue_manager.get_download_path()
            # 如果当前路径与系统设置不一致，使用系统设置的路径
            if current_path != system_path:
                print(f"路径不一致，使用系统设置路径: {system_path}")
                self.path_var.set(system_path)
                current_path = system_path
        
        # 根据模式获取URL和文件信息
        mode = self.mode_var.get()
        url = self.url_entry.get().strip()
        
        if mode == "magnet":
            # 磁力链接模式：获取选中的文件
            selected_files = self._get_selected_files()
            if not selected_files:
                from tkinter import messagebox
                messagebox.showwarning("警告", "请至少选择一个文件")
                return
            
            if self.add_callback:
                self.add_callback(
                    url=url,
                    quality=self.quality_var.get(),
                    output_dir=current_path,
                    mode="magnet",
                    selected_files=selected_files
                )
        else:
            # 视频链接模式
            if self.add_callback:
                self.add_callback(
                    url=url,
                    quality=self.quality_var.get(),
                    output_dir=current_path,
                    mode="video"
                )
    
    def browse_directory(self):
        """浏览目录"""
        directory = filedialog.askdirectory()
        if directory:
            # 更新路径显示
            self.path_var.set(directory)
            
            # 如果路径与系统设置不一致，反写到系统设置
            if self.queue_manager:
                current_system_path = self.queue_manager.get_download_path()
                if directory != current_system_path:
                    # 反写到系统设置
                    self.queue_manager.set_download_path(directory)
                    print(f"路径已同步到系统设置: {directory}")
                    
                    # 如果有系统设置页面引用，通知它更新
                    if self.settings_page_ref:
                        self.settings_page_ref._sync_path_to_settings(directory)
    
    def set_settings_page_ref(self, settings_page):
        """设置系统设置页面引用"""
        self.settings_page_ref = settings_page
    
    def refresh_path(self):
        """刷新路径显示 - 从queue_manager获取最新路径"""
        if self.queue_manager:
            latest_path = self.queue_manager.get_download_path()
            self.path_var.set(latest_path)
            print(f"路径已刷新: {latest_path}")
    
    def get_widget(self):
        """获取页面组件"""
        return self.page
    
    def clear_url(self):
        """URL输入框"""
        self.url_entry.delete(0, "end")
    
    def _switch_mode(self, mode):
        """切换下载模式"""
        self.mode_var.set(mode)
        
        if mode == "video":
            # 视频链接模式
            self.video_mode_btn.configure(
                fg_color=self.colors['primary'],
                hover_color=self.colors['primary_hover'],
                text_color="white"
            )
            self.magnet_mode_btn.configure(
                fg_color=self.colors['bg_input'],
                hover_color=self.colors['border'],
                text_color=self.colors['text_secondary']
            )
            
            self.url_label.configure(text="🔗 视频链接")
            self.url_entry.configure(
                placeholder_text="粘贴视频链接，支持B站、抖音、YouTube等..."
            )
            
            # 隐藏磁力文件选择区域
            self.magnet_file_frame.pack_forget()
            
            # 显示画质选择
            self.quality_path_frame.pack(fill="x", padx=20, pady=10)
            
        else:
            # 磁力链接模式
            self.magnet_mode_btn.configure(
                fg_color=self.colors['primary'],
                hover_color=self.colors['primary_hover'],
                text_color="white"
            )
            self.video_mode_btn.configure(
                fg_color=self.colors['bg_input'],
                hover_color=self.colors['border'],
                text_color=self.colors['text_secondary']
            )
            
            self.url_label.configure(text="🧲 磁力链接")
            self.url_entry.configure(
                placeholder_text="粘贴磁力链接 (magnet:?xt=urn:btih...)"
            )
            
            # 显示磁力文件选择区域
            self.magnet_file_frame.pack(fill="x", padx=20, pady=10)
            
            # 隐藏画质选择（磁力链接不需要）
            self.quality_path_frame.pack_forget()
    
    def parse_magnet_link(self, magnet_url):
        """解析磁力链接并获取文件列表"""
        import threading
        from tkinter import messagebox
        
        if not magnet_url.startswith('magnet:?'):
            messagebox.showerror("错误", "无效的磁力链接格式")
            return
        
        # 显示加载提示
        self.url_entry.configure(state="disabled")
        self.magnet_parse_label.configure(text="⏳ 正在解析磁力链接...")
        
        # 在新线程中解析
        def _parse():
            try:
                from magnet_downloader import MagnetDownloader
                downloader = MagnetDownloader()
                
                # 解析磁力链接（带进度回调）
                def progress_callback(progress, message):
                    self.root.after(0, lambda: self.magnet_parse_label.configure(
                        text=f"⏳ {message} ({progress}%)"
                    ))
                
                file_list = downloader.get_torrent_files(magnet_url, callback=progress_callback)
                
                # 在主线程中更新UI
                self.root.after(0, lambda: self._update_file_list(file_list))
                self.root.after(0, lambda: self.magnet_parse_label.configure(text="✅ 解析完成"))
                
            except Exception as e:
                # 将错误消息保存到局部变量,避免闭包问题
                error_msg = str(e)
                self.root.after(0, lambda: self.magnet_parse_label.configure(text="❌ 解析失败"))
                self.root.after(0, lambda: messagebox.showerror("错误", f"解析磁力链接失败:\n{error_msg}"))
            finally:
                self.root.after(0, lambda: self.url_entry.configure(state="normal"))
        
        thread = threading.Thread(target=_parse, daemon=True)
        thread.start()
    
    def _update_file_list(self, file_list):
        """更新文件列表显示"""
        # 清空现有列表
        for checkbox in self.magnet_file_checkboxes:
            checkbox.destroy()
        
        self.magnet_file_checkboxes.clear()
        self.magnet_file_info.clear()
        
        if not file_list:
            return
        
        # 添加文件复选框
        for i, file_info in enumerate(file_list):
            file_path = file_info['path']
            file_size = file_info['size']
            file_index = file_info['index']
            
            # 格式化文件大小
            size_str = self._format_file_size(file_size)
            
            var = ctk.BooleanVar(value=True)  # 默认全选
            checkbox = ctk.CTkCheckBox(
                self.magnet_file_listbox,
                text=f"{file_path} ({size_str})",
                variable=var,
                font=ctk.CTkFont(size=11),
                checkbox_height=18,
                checkbox_width=18
            )
            checkbox.pack(fill="x", padx=5, pady=2)
            
            self.magnet_file_checkboxes.append((var, file_index, file_path, file_size))
            self.magnet_file_info.append(file_info)
    
    def _get_selected_files(self):
        """获取选中的文件列表"""
        selected = []
        for var, file_index, file_path, file_size in self.magnet_file_checkboxes:
            if var.get():
                selected.append({
                    'index': file_index,
                    'path': file_path,
                    'size': file_size
                })
        return selected
    
    def _format_file_size(self, size_bytes):
        """格式化文件大小"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
    
    def _on_url_focus_out(self, event):
        """URL输入框失去焦点时"""
        self._auto_parse_magnet()
    
    def _on_url_enter(self, event):
        """URL输入框按下回车时"""
        self._auto_parse_magnet()
    
    def _auto_parse_magnet(self):
        """自动解析磁力链接"""
        url = self.url_entry.get().strip()
        
        # 只在磁力链接模式下且输入了磁力链接时解析
        if self.mode_var.get() == "magnet" and url.startswith('magnet:?'):
            # 检查是否已经解析过（避免重复解析）
            if len(self.magnet_file_checkboxes) == 0:
                self.parse_magnet_link(url)
