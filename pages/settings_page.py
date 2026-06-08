#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
系统设置页面模块
"""

import customtkinter as ctk
from tkinter import messagebox

# 导入设置管理器
from settings_manager import settings_manager


class SettingsPage:
    """系统设置页面"""
    
    def __init__(self, parent, colors, queue_manager, current_theme="Dark"):
        """
        初始化系统设置页面
        
        Args:
            parent: 父容器
            colors: 配色方案字典
            queue_manager: 队列管理器实例
            current_theme: 当前主题
        """
        self.parent = parent
        self.colors = colors
        self.queue_manager = queue_manager
        self.current_theme = current_theme  # 保存当前主题
        
        # 回调函数
        self.apply_callback = None
        self.check_tasks_callback = None
        self.theme_changed_callback = None  # 主题切换回调
        self.queue_label_update_callback = None  # 队列标签更新回调
        
        # 创建页面
        self.page = ctk.CTkFrame(self.parent, fg_color="transparent")
        self._build_ui()
    
    def _build_ui(self):
        """构建界面"""
        # 使用CTkScrollableFrame实现滚动
        scroll_frame = ctk.CTkScrollableFrame(
            self.page,
            fg_color="transparent",
            label_text="",
            corner_radius=0
        )
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # 设置卡片
        settings_card = ctk.CTkFrame(scroll_frame, fg_color=self.colors['bg_card'], corner_radius=12)
        settings_card.pack(fill="x", expand=False, padx=20, pady=20)
        
        # 标题
        title_label = ctk.CTkLabel(
            settings_card,
            text="⚙️ 系统设置",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.colors['text_primary']
        )
        title_label.pack(pady=(20, 15))
        
        # 分隔线
        separator = ctk.CTkFrame(settings_card, height=2, fg_color=self.colors['border'])
        separator.pack(fill="x", padx=20, pady=(0, 20))
        
        # 主题设置
        theme_frame = ctk.CTkFrame(settings_card, fg_color="transparent")
        theme_frame.pack(fill="x", padx=30, pady=15)
        
        theme_label = ctk.CTkLabel(
            theme_frame,
            text="主题模式",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.colors['text_primary']
        )
        theme_label.pack(anchor="w", pady=(0, 10))
        
        theme_desc = ctk.CTkLabel(
            theme_frame,
            text="选择应用程序的外观主题",
            font=ctk.CTkFont(size=11),
            text_color=self.colors['text_secondary'],
            justify="left"
        )
        theme_desc.pack(anchor="w", pady=(0, 10))
        
        # 主题选择按钮
        theme_buttons_frame = ctk.CTkFrame(theme_frame, fg_color="transparent")
        theme_buttons_frame.pack(fill="x")
        
        self.theme_var = ctk.StringVar(value=self.current_theme)
        
        theme_dark_btn = ctk.CTkRadioButton(
            theme_buttons_frame,
            text="🌙 深色模式",
            variable=self.theme_var,
            value="Dark",
            font=ctk.CTkFont(size=12),
            command=self._on_theme_changed
        )
        theme_dark_btn.pack(side="left", padx=(0, 20))
        
        theme_light_btn = ctk.CTkRadioButton(
            theme_buttons_frame,
            text="☀️ 浅色模式",
            variable=self.theme_var,
            value="Light",
            font=ctk.CTkFont(size=12),
            command=self._on_theme_changed
        )
        theme_light_btn.pack(side="left", padx=(0, 20))
        
        theme_system_btn = ctk.CTkRadioButton(
            theme_buttons_frame,
            text="💻 跟随系统",
            variable=self.theme_var,
            value="System",
            font=ctk.CTkFont(size=12),
            command=self._on_theme_changed
        )
        theme_system_btn.pack(side="left")
        
        # 下载队列设置
        queue_frame = ctk.CTkFrame(settings_card, fg_color="transparent")
        queue_frame.pack(fill="x", padx=30, pady=15)
        
        queue_label = ctk.CTkLabel(
            queue_frame,
            text="并发下载数量",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.colors['text_primary']
        )
        queue_label.pack(anchor="w", pady=(0, 10))
        
        queue_desc = ctk.CTkLabel(
            queue_frame,
            text="设置同时下载的任务数量（1-5个），数量越多下载越快，但会占用更多网络带宽",
            font=ctk.CTkFont(size=11),
            text_color=self.colors['text_secondary'],
            justify="left"
        )
        queue_desc.pack(anchor="w", pady=(0, 10))
        
        # 队列数量选择
        queue_input_frame = ctk.CTkFrame(queue_frame, fg_color="transparent")
        queue_input_frame.pack(fill="x")
        
        # 使用StringVar代替IntVar，更稳定
        self.max_concurrent_var = ctk.StringVar(value=str(self.queue_manager.max_concurrent))
        
        queue_slider = ctk.CTkSlider(
            queue_input_frame,
            from_=1,
            to=5,
            number_of_steps=4,
            height=20,
            button_length=20,
            button_corner_radius=10,
            fg_color=self.colors['bg_input'],
            progress_color=self.colors['primary'],
            button_color=self.colors['primary'],
            button_hover_color=self.colors['primary_hover'],
            command=self._on_slider_changed
        )
        queue_slider.pack(side="left", fill="x", expand=True, padx=(0, 15))
        
        queue_value_label = ctk.CTkLabel(
            queue_input_frame,
            textvariable=self.max_concurrent_var,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.colors['primary'],
            width=40
        )
        queue_value_label.pack(side="left")
        
        # 下载路径设置
        path_frame = ctk.CTkFrame(settings_card, fg_color="transparent")
        path_frame.pack(fill="x", padx=30, pady=15)
        
        path_label = ctk.CTkLabel(
            path_frame,
            text="默认下载路径",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.colors['text_primary']
        )
        path_label.pack(anchor="w", pady=(0, 10))
        
        path_desc = ctk.CTkLabel(
            path_frame,
            text="设置下载视频的默认保存位置",
            font=ctk.CTkFont(size=11),
            text_color=self.colors['text_secondary'],
            justify="left"
        )
        path_desc.pack(anchor="w", pady=(0, 10))
        
        # 路径输入区域
        path_input_frame = ctk.CTkFrame(path_frame, fg_color="transparent")
        path_input_frame.pack(fill="x")
        
        # 路径显示/输入框
        self.path_var = ctk.StringVar(value=self.queue_manager.get_download_path())
        self.pending_path = None  # 待应用的路径
        path_entry = ctk.CTkEntry(
            path_input_frame,
            textvariable=self.path_var,
            font=ctk.CTkFont(size=11),
            height=32,
            corner_radius=8,
            fg_color=self.colors['bg_input'],
            border_color=self.colors['border'],
            text_color=self.colors['text_primary']
        )
        path_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        # 浏览按钮
        browse_btn = ctk.CTkButton(
            path_input_frame,
            text="浏览",
            width=60,
            height=32,
            font=ctk.CTkFont(size=11),
            command=self._browse_download_path,
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_hover'],
            corner_radius=8
        )
        browse_btn.pack(side="left")
        
        # Cookie配置区域
        cookie_frame = ctk.CTkFrame(settings_card, fg_color="transparent")
        cookie_frame.pack(fill="x", padx=30, pady=15)
        
        cookie_label = ctk.CTkLabel(
            cookie_frame,
            text="Cookie配置（下载最高画质）",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.colors['text_primary']
        )
        cookie_label.pack(anchor="w", pady=(0, 10))
        
        cookie_desc = ctk.CTkLabel(
            cookie_frame,
            text="配置登录后Cookie可下载会员专享画质（B站4K、YouTube高清等）。Cookie通过HTTP Header传递，无需Netscape格式",
            font=ctk.CTkFont(size=11),
            text_color=self.colors['text_secondary'],
            justify="left",
            wraplength=500
        )
        cookie_desc.pack(anchor="w", pady=(0, 10))
        
        # Cookie输入区域
        cookie_input_frame = ctk.CTkFrame(cookie_frame, fg_color="transparent")
        cookie_input_frame.pack(fill="x", pady=(0, 10))
        
        # Cookie文本框
        self.cookie_text = ctk.CTkTextbox(
            cookie_input_frame,
            height=60,
            font=ctk.CTkFont(size=10, family="Consolas"),
            text_color=self.colors['text_primary'],
            fg_color=self.colors['bg_input'],
            border_color=self.colors['border'],
            corner_radius=8
        )
        self.cookie_text.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        # 加载现有Cookie
        self._load_cookie()
        
        # 右侧按钮容器
        cookie_buttons = ctk.CTkFrame(cookie_input_frame, fg_color="transparent")
        cookie_buttons.pack(side="right", fill="y")
        
        # 保存Cookie按钮
        save_cookie_btn = ctk.CTkButton(
            cookie_buttons,
            text="保存",
            width=80,
            height=28,
            font=ctk.CTkFont(size=10, weight="bold"),
            command=self._save_cookie,
            fg_color=self.colors['success'],
            hover_color="#059669",
            corner_radius=6
        )
        save_cookie_btn.pack(pady=(0, 4))
        
        # 清空Cookie按钮
        clear_cookie_btn = ctk.CTkButton(
            cookie_buttons,
            text="清空",
            width=80,
            height=28,
            font=ctk.CTkFont(size=10),
            command=self._clear_cookie,
            fg_color=self.colors['error'],
            hover_color="#dc2626",
            corner_radius=6
        )
        clear_cookie_btn.pack(pady=(0, 4))
        
        # 帮助按钮
        help_cookie_btn = ctk.CTkButton(
            cookie_buttons,
            text="帮助",
            width=80,
            height=28,
            font=ctk.CTkFont(size=10),
            command=self._show_cookie_help,
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_hover'],
            corner_radius=6
        )
        help_cookie_btn.pack()
        
        # 登录状态显示
        self.login_status_label = ctk.CTkLabel(
            cookie_frame,
            text=self._get_login_status_text(),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.colors['success'] if self.queue_manager.is_logged_in('bilibili') else self.colors['text_secondary']
        )
        self.login_status_label.pack(anchor="w", pady=(10, 0))
        
        # 应用按钮
        apply_frame = ctk.CTkFrame(settings_card, fg_color="transparent")
        apply_frame.pack(fill="x", padx=30, pady=(15, 10))
        
        apply_btn = ctk.CTkButton(
            apply_frame,
            text="应用设置",
            height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._apply_settings,
            fg_color=self.colors['success'],
            hover_color="#059669",
            corner_radius=10
        )
        apply_btn.pack(fill="x")
        
        # 打开日志文件夹按钮
        log_btn = ctk.CTkButton(
            apply_frame,
            text="打开日志文件夹",
            height=35,
            font=ctk.CTkFont(size=11),
            command=self._open_log_folder,
            fg_color=self.colors['bg_input'],
            hover_color=self.colors['border'],
            corner_radius=8,
            text_color=self.colors['text_primary']
        )
        log_btn.pack(fill="x", pady=(8, 0))
        
        # 当前状态信息
        info_frame = ctk.CTkFrame(settings_card, fg_color=self.colors['bg_input'], corner_radius=8)
        info_frame.pack(fill="x", padx=30, pady=(15, 20))
        
        info_title = ctk.CTkLabel(
            info_frame,
            text="当前状态",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.colors['text_primary']
        )
        info_title.pack(anchor="w", padx=15, pady=(10, 5))
        
        self.settings_info_label = ctk.CTkLabel(
            info_frame,
            text=self._get_status_text(),
            font=ctk.CTkFont(size=11),
            text_color=self.colors['text_secondary'],
            justify="left"
        )
        self.settings_info_label.pack(anchor="w", padx=15, pady=(0, 10))
    
    def _on_slider_changed(self, value):
        """滑块值变化时更新显示"""
        # 将浮点数转换为整数并更新显示
        self.max_concurrent_var.set(str(int(value)))
    
    def _get_status_text(self):
        """获取状态文本"""
        return (f"并发数量: {self.queue_manager.max_concurrent}\n"
                f"总任务数: {len(self.queue_manager.tasks)}\n"
                f"已完成: {len(self.queue_manager.completed_tasks)}\n"
                f"下载路径: {self.queue_manager.get_download_path()}")
    
    def _update_status_info(self):
        """更新状态信息显示"""
        if hasattr(self, 'settings_info_label'):
            self.settings_info_label.configure(text=self._get_status_text())
    
    def _get_login_status_text(self):
        """获取登录状态文本"""
        platforms = {
            'bilibili': 'B站',
            'youtube': 'YouTube',
            'douyin': '抖音',
        }
        
        status_parts = []
        for platform, name in platforms.items():
            is_logged = self.queue_manager.is_logged_in(platform)
            if is_logged:
                status_parts.append(f"✅ {name}: 已登录")
            else:
                status_parts.append(f"❌ {name}: 未登录")
        
        return " | ".join(status_parts)
    
    def _load_cookie(self):
        """加载Cookie"""
        try:
            if self.queue_manager.cookie_file.exists():
                with open(self.queue_manager.cookie_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.cookie_text.delete("1.0", "end")
                self.cookie_text.insert("1.0", content)
        except Exception as e:
            print(f"加载Cookie失败: {e}")
    
    def _save_cookie(self):
        """保存Cookie"""
        try:
            content = self.cookie_text.get("1.0", "end").strip()
            
            if not content:
                messagebox.showwarning("警告", "⚠️ Cookie内容为空")
                return
            
            # 验证B站Cookie是否包含必要的登录信息
            if 'bilibili' in content.lower() or 'bili' in content.lower() or 'DedeUserID' in content:
                # 检查是否有登录凭证（SESSDATA 或 DedeUserID+bili_jct）
                has_sessdata = 'SESSDATA' in content
                has_uid_and_jct = 'DedeUserID' in content and 'bili_jct' in content
                
                if not has_sessdata and not has_uid_and_jct:
                    result = messagebox.askyesno(
                        "Cookie验证警告",
                        "⚠️ 未检测到完整的登录凭证\n\n"
                        "建议Cookie包含以下之一：\n"
                        "• SESSDATA（最佳）\n"
                        "• DedeUserID + bili_jct（可用）\n\n"
                        "当前Cookie可能无法下载会员专享画质。\n"
                        "是否继续保存？"
                    )
                    if not result:
                        return
            
            # 保存到文件
            with open(self.queue_manager.cookie_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # 更新登录状态显示
            self.login_status_label.configure(
                text=self._get_login_status_text(),
                text_color=self.colors['success'] if self.queue_manager.is_logged_in('bilibili') else self.colors['text_secondary']
            )
            
            # 检查是否成功识别为已登录
            if self.queue_manager.is_logged_in('bilibili'):
                # 检查是哪种登录方式
                has_sessdata = 'SESSDATA' in content
                if has_sessdata:
                    messagebox.showinfo("成功", "✅ Cookie已保存\n\n🌟 检测到完整登录凭证（SESSDATA）\n下载时将自动获取最高画质（包括会员专享）")
                else:
                    messagebox.showinfo("成功", "✅ Cookie已保存\n\n✨ 检测到登录凭证（DedeUserID）\n将尝试下载最高画质\n如无效果请重新获取含SESSDATA的Cookie")
            else:
                messagebox.showwarning("警告", "⚠️ Cookie已保存，但未检测到有效登录凭证\n\n可能原因：\n1. Cookie不包含登录信息\n2. Cookie已过期\n3. Cookie格式不正确\n\n将仅下载公开画质")
            
        except Exception as e:
            messagebox.showerror("错误", f"❌ 保存Cookie失败：\n{str(e)}")
    
    def _clear_cookie(self):
        """清空Cookie"""
        result = messagebox.askyesno(
            "确认清空",
            "🗑️ 确认清空Cookie？\n\n"
            "清空后将无法下载会员专享画质\n"
            "（仅下载公开可用画质）"
        )
        
        if result:
            try:
                # 清空文本框
                self.cookie_text.delete("1.0", "end")
                
                # 删除Cookie文件
                if self.queue_manager.cookie_file.exists():
                    self.queue_manager.cookie_file.unlink()
                
                # 更新登录状态显示
                self.login_status_label.configure(
                    text=self._get_login_status_text(),
                    text_color=self.colors['text_secondary']
                )
                
                messagebox.showinfo("成功", "✅ Cookie已清空")
                
            except Exception as e:
                messagebox.showerror("错误", f"❌ 清空Cookie失败：\n{str(e)}")
    
    def _show_cookie_help(self):
        """显示Cookie获取帮助"""
        help_text = (
            "📖 如何获取Cookie\n\n"
            "【B站 Cookie 获取方法】\n"
            "1. 打开浏览器，登录B站\n"
            "2. 按F12打开开发者工具\n"
            "3. 切换到 Network（网络） 标签\n"
            "4. 刷新页面，点击任意请求\n"
            "5. 在 Request Headers 中找到 Cookie\n"
            "6. 复制整个Cookie内容粘贴到此处\n\n"
            "【YouTube Cookie 获取方法】\n"
            "1. 打开浏览器，登录YouTube\n"
            "2. 按F12打开开发者工具\n"
            "3. 在 Console 中输入：document.cookie\n"
            "4. 复制输出内容粘贴到此处\n\n"
            "⚠️ 注意事项：\n"
            "• Cookie包含登录凭证，请妥善保管\n"
            "• Cookie有效期通常为30天\n"
            "• 过期后需要重新获取\n"
            "• 本工具仅本地存储，不会上传"
        )
        
        messagebox.showinfo("Cookie获取帮助", help_text)
    
    def _apply_settings(self):
        """应用设置"""
        try:
            # 安全地获取并发数量
            value_str = self.max_concurrent_var.get()
            new_max = int(float(value_str))  # 先转float再转int，处理可能的浮点数
            
            if 1 <= new_max <= 5:
                old_max = self.queue_manager.max_concurrent
                self.queue_manager.max_concurrent = new_max
                
                # 保存并发数量到设置管理器（持久化）
                settings_manager.set_max_concurrent(new_max)
                
                # 应用路径设置（如果有待应用的路径）
                if self.pending_path:
                    try:
                        from pathlib import Path
                        Path(self.pending_path).mkdir(parents=True, exist_ok=True)
                        self.queue_manager.set_download_path(self.pending_path)
                        print(f"路径已应用: {self.pending_path}")
                        self.pending_path = None
                    except Exception as e:
                        messagebox.showerror("错误", f"路径设置失败：\n{str(e)}")
                
                # 更新信息标签
                self.update_info()
                
                # 调用回调
                if self.apply_callback:
                    self.apply_callback(old_max, new_max)
                
                # 如果有等待的任务，尝试启动
                if self.check_tasks_callback:
                    self.check_tasks_callback()
                    
            else:
                messagebox.showerror("错误", "并发数量必须在1-5之间")
        except Exception as e:
            messagebox.showerror("错误", f"设置应用失败：\n{str(e)}")
    
    def _on_theme_changed(self):
        """主题切换事件"""
        new_theme = self.theme_var.get()
        
        # 应用主题
        ctk.set_appearance_mode(new_theme)
        
        # 调用回调函数通知主程序
        if self.theme_changed_callback:
            self.theme_changed_callback(new_theme)
        
        # 显示提示
        theme_names = {
            "Dark": "🌙 深色模式",
            "Light": "☀️ 浅色模式",
            "System": "💻 跟随系统"
        }
        
        messagebox.showinfo(
            "主题已切换",
            f"✅ 已切换到{theme_names.get(new_theme, new_theme)}\n\n界面正在刷新..."
        )
    
    def _browse_download_path(self):
        """浏览选择下载路径"""
        from tkinter import filedialog
        
        # 打开文件夹选择对话框
        selected_dir = filedialog.askdirectory(title="选择默认下载路径")
        
        if selected_dir:
            # 只更新UI显示，不立即应用
            self.path_var.set(selected_dir)
            self.pending_path = selected_dir
            print(f"路径已选择（待应用）: {selected_dir}")
    
    def _on_path_changed(self, new_path):
        """路径变更回调 - 当其他页面修改路径时同步更新"""
        # 更新路径显示
        self.path_var.set(new_path)
        
        # 更新状态信息
        self._update_status_info()
    
    def _sync_path_to_settings(self, new_path):
        """同步路径到系统设置 - 从下载页面调用"""
        # 更新系统设置的路径显示
        self.path_var.set(new_path)
        
        # 更新queue_manager的路径
        self.queue_manager.set_download_path(new_path)
        
        # 更新状态信息
        self._update_status_info()
    
    def update_info(self):
        """更新状态信息"""
        if hasattr(self, 'settings_info_label'):
            self.settings_info_label.configure(text=self._get_status_text())
        
        # 通知主程序更新队列标签
        if self.queue_label_update_callback:
            self.queue_label_update_callback()
    
    def _open_log_folder(self):
        """打开日志文件夹"""
        import subprocess
        import platform
        from pathlib import Path
        from datetime import datetime
        
        # 打开当天的日志目录
        today = datetime.now().strftime('%Y%m%d')
        log_dir = Path("logs") / today
        
        # 如果目录不存在，创建它
        if not log_dir.exists():
            log_dir.mkdir(parents=True, exist_ok=True)
            messagebox.showinfo("提示", "日志文件夹已创建\n\n首次下载时会生成日志文件")
        
        try:
            # 根据操作系统打开文件夹
            system = platform.system()
            
            if system == 'Windows':
                # Windows: 使用explorer打开
                subprocess.Popen(f'explorer "{log_dir.absolute()}"')
            elif system == 'Darwin':
                # macOS: 使用Finder打开
                subprocess.Popen(['open', str(log_dir.absolute())])
            else:
                # Linux: 使用xdg-open打开
                subprocess.Popen(['xdg-open', str(log_dir.absolute())])
                
        except Exception as e:
            messagebox.showerror("错误", f"打开日志文件夹失败：\n{str(e)}")
    
    def get_widget(self):
        """获取页面组件"""
        return self.page
    
    def set_apply_callback(self, callback):
        """设置应用设置的回调函数"""
        self.apply_callback = callback
    
    def set_check_tasks_callback(self, callback):
        """设置检查任务的回调函数"""
        self.check_tasks_callback = callback
    
    def set_theme_changed_callback(self, callback):
        """设置主题切换的回调函数"""
        self.theme_changed_callback = callback
    
    def set_queue_label_update_callback(self, callback):
        """设置队列标签更新的回调函数"""
        self.queue_label_update_callback = callback
