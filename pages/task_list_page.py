#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
下载列表页面模块
"""

import customtkinter as ctk
from tkinter import messagebox
import os


class TaskListPage:
    """下载列表页面"""
    
    def __init__(self, parent, colors, queue_manager):
        """
        初始化下载列表页面
        
        Args:
            parent: 父容器
            colors: 配色方案字典
            queue_manager: 队列管理器实例
        """
        self.parent = parent
        self.colors = colors
        self.queue_manager = queue_manager
        
        # UI组件映射
        self.task_cards = {}
        
        # 创建页面
        self.page = ctk.CTkFrame(self.parent, fg_color="transparent")
        self._build_ui()
    
    def _build_ui(self):
        """构建界面"""
        # 滚动容器
        list_container = ctk.CTkFrame(self.page, fg_color="transparent")
        list_container.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.task_canvas = ctk.CTkCanvas(
            list_container,
            bg=self.colors['bg_dark'],
            highlightthickness=0,
            borderwidth=0
        )
        self.task_canvas.pack(side="left", fill="both", expand=True)
        
        task_scrollbar = ctk.CTkScrollbar(
            list_container,
            orientation="vertical",
            command=self.task_canvas.yview
        )
        task_scrollbar.pack(side="right", fill="y")
        
        self.task_canvas.configure(yscrollcommand=task_scrollbar.set)
        
        # 内部滚动框架（居中显示）
        self.task_inner_frame = ctk.CTkFrame(self.task_canvas, fg_color="transparent")
        
        # 绑定配置事件
        self.task_inner_frame.bind(
            "<Configure>",
            self._on_frame_configure
        )
        
        # 绑定Canvas大小变化事件
        self.task_canvas.bind(
            "<Configure>",
            self._on_canvas_configure
        )
        
        self.task_canvas.create_window(
            (0, 0),
            window=self.task_inner_frame,
            anchor="nw"
        )
        
        def _on_mousewheel(event):
            self.task_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.task_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # 空状态提示（居中显示）
        self.empty_label = ctk.CTkLabel(
            self.task_inner_frame,
            text="📭 暂无下载任务\n\n在\"添加下载\"页面添加视频链接开始下载",
            font=ctk.CTkFont(size=15),
            text_color=self.colors['text_secondary'],
            justify="center"
        )
        self.empty_label.pack(expand=True)
        
        # 禁用滚动（当没有内容时）
        self.is_empty = True
        
        # 初始化时刷新显示（加载历史记录）
        self.update_display()
    
    def _on_canvas_configure(self, event):
        """Canvas大小变化时更新窗口大小和内部框架宽度"""
        # 让内部框架填充整个Canvas宽度
        try:
            # 更新Canvas中窗口的宽度
            self.task_canvas.itemconfig(
                self.task_canvas.find_withtag("all")[0],
                width=event.width
            )
        except:
            pass
        # 更新内部框架宽度
        self.task_inner_frame.configure(width=event.width)
    
    def _on_frame_configure(self, event):
        """框架大小变化时更新滚动区域"""
        # 只有在非空状态时才更新滚动区域
        if not self.is_empty:
            self.task_canvas.configure(scrollregion=self.task_canvas.bbox("all"))
    
    def update_display(self):
        """更新显示"""
        # 清除旧卡片
        for card in self.task_cards.values():
            card.destroy()
        self.task_cards.clear()
        
        # 获取所有任务
        all_tasks = self.queue_manager.tasks + self.queue_manager.completed_tasks
        
        if not all_tasks:
            # 显示空状态
            self.is_empty = True
            self.empty_label.pack(expand=True)
            # 禁用滚动
            self.task_canvas.configure(scrollregion=(0, 0, self.task_canvas.winfo_width(), self.task_canvas.winfo_height()))
        else:
            # 隐藏空状态提示
            self.is_empty = False
            self.empty_label.pack_forget()
            
            # 创建任务卡片
            for task in all_tasks:
                self._create_task_card(task)
    
    def refresh_list(self):
        """刷新列表 - 别名方法，与update_display功能相同"""
        self.update_display()
    
    def update_task_card(self, task):
        """只更新单个任务卡片的进度（不重建整个页面）"""
        # 检查卡片是否存在
        if task.id not in self.task_cards:
            # 如果卡片不存在，刷新整个列表
            self.update_display()
            return
        
        card = self.task_cards[task.id]
        
        # 使用字典获取组件引用
        if not hasattr(card, 'widgets'):
            return
        
        widgets = card.widgets
        
        # 更新状态标签
        if 'status_label' in widgets and 'status_labels' in widgets:
            status_text = widgets['status_labels'].get(task.status, task.status)
            widgets['status_label'].configure(text=status_text)
        
        # 更新进度文本
        if 'progress_label' in widgets:
            try:
                # 确保progress是数字
                if isinstance(task.progress, str):
                    # 如果是字符串，尝试解析
                    try:
                        progress_num = float(task.progress.replace('%', ''))
                    except:
                        progress_num = 0.0
                else:
                    progress_num = float(task.progress)
                
                progress_text = f"{progress_num:.1f}%"
                if task.speed:
                    progress_text += f" | {task.speed}"
                if task.eta:
                    progress_text += f" | 剩余: {task.eta}"
                if task.elapsed:
                    progress_text += f" | 已用: {task.elapsed}"
                widgets['progress_label'].configure(text=progress_text)
            except Exception as e:
                # 如果更新失败，不阻断后续操作
                pass
        
        # 更新进度条
        if 'progress_bar' in widgets:
            try:
                # 确保progress是数字
                if isinstance(task.progress, str):
                    try:
                        progress_num = float(task.progress.replace('%', ''))
                    except:
                        progress_num = 0.0
                else:
                    progress_num = float(task.progress)
                
                progress_value = progress_num / 100.0
                if 0 <= progress_value <= 1:
                    widgets['progress_bar'].set(progress_value)
            except:
                pass
    
    def _create_task_card(self, task):
        """创建任务卡片"""
        card = ctk.CTkFrame(
            self.task_inner_frame,
            fg_color=self.colors['bg_card'],
            corner_radius=10
        )
        card.pack(fill="x", padx=20, pady=6, anchor="center")
        self.task_cards[task.id] = card
        
        # 任务信息
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(fill="x", padx=12, pady=8)
        
        # 标题和状态
        title_label = ctk.CTkLabel(
            info_frame,
            text=task.title[:50] + "..." if len(task.title) > 50 else task.title,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.colors['text_primary'],
            anchor="w"
        )
        title_label.pack(fill="x", pady=(0, 4))
        
        # 显示下载模式标签
        mode_label_text = "🧲 磁力" if task.mode == 'magnet' else "🔗 视频"
        mode_label = ctk.CTkLabel(
            info_frame,
            text=mode_label_text,
            font=ctk.CTkFont(size=9),
            text_color=self.colors['text_secondary'],
            anchor="w"
        )
        mode_label.pack(fill="x", pady=(0, 4))
        
        status_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        status_frame.pack(fill="x")
        
        status_colors = {
            'waiting': self.colors['warning'],
            'downloading': self.colors['primary'],
            'paused': self.colors['text_secondary'],
            'completed': self.colors['success'],
            'error': self.colors['error']
        }
        
        status_labels = {
            'waiting': '⏸ 等待中',
            'downloading': '⬇️ 下载中',
            'paused': '⏸ 已暂停',
            'completed': '✅ 已完成',
            'error': '❌ 错误'
        }
        
        status_label = ctk.CTkLabel(
            status_frame,
            text=status_labels.get(task.status, task.status),
            font=ctk.CTkFont(size=10),
            text_color=status_colors.get(task.status, self.colors['text_secondary'])
        )
        status_label.pack(side="left")
        
        progress_text = f"{task.progress:.1f}%"
        if task.speed:
            progress_text += f" | {task.speed}"
        if task.eta:
            progress_text += f" | 剩余: {task.eta}"
        if task.elapsed:
            progress_text += f" | 已用: {task.elapsed}"
        
        progress_label = ctk.CTkLabel(
            status_frame,
            text=progress_text,
            font=ctk.CTkFont(size=10),
            text_color=self.colors['text_secondary']
        )
        progress_label.pack(side="right")
        
        # 进度条
        progress_bar = ctk.CTkProgressBar(
            card,
            height=6,
            corner_radius=3,
            fg_color=self.colors['bg_input'],
            progress_color=self.colors['primary']
        )
        progress_bar.pack(fill="x", padx=12, pady=(0, 8))
        progress_bar.set(task.progress / 100.0)
        
        # 使用字典保存组件引用（更可靠）
        card.widgets = {
            'status_label': status_label,
            'progress_label': progress_label,
            'progress_bar': progress_bar,
            'status_colors': status_colors,
            'status_labels': status_labels
        }
        
        # 操作按钮
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(fill="x", padx=12, pady=(0, 8))
        
        # 左侧：任务ID
        id_label = ctk.CTkLabel(
            btn_frame,
            text=f"ID: {task.id}",
            font=ctk.CTkFont(size=9),
            text_color=self.colors['text_secondary']
        )
        id_label.pack(side="left")
        
        # 右侧：操作按钮
        right_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        right_frame.pack(side="right")
        
        # 暂停/继续按钮
        if task.status == 'downloading':
            pause_btn = ctk.CTkButton(
                right_frame,
                text="⏸",
                width=32,
                height=30,
                font=ctk.CTkFont(size=14),
                command=lambda t=task: self._pause_task(t),
                fg_color=self.colors['warning'],
                hover_color="#d97706",
                corner_radius=6,
                text_color="white"
            )
            pause_btn.pack(side="left", padx=(0, 6))
        elif task.status == 'paused':
            resume_btn = ctk.CTkButton(
                right_frame,
                text="▶️",
                width=32,
                height=30,
                font=ctk.CTkFont(size=14),
                command=lambda t=task: self._resume_task(t),
                fg_color=self.colors['success'],
                hover_color="#059669",
                corner_radius=6,
                text_color="white"
            )
            resume_btn.pack(side="left", padx=(0, 6))
        
        # 停止按钮
        if task.status in ['downloading', 'paused', 'waiting']:
            stop_btn = ctk.CTkButton(
                right_frame,
                text="⏹",
                width=32,
                height=30,
                font=ctk.CTkFont(size=14),
                command=lambda t=task: self._stop_task(t),
                fg_color=self.colors['error'],
                hover_color="#dc2626",
                corner_radius=6,
                text_color="white"
            )
            stop_btn.pack(side="left", padx=(0, 6))
        
        # 打开文件位置按钮（已完成的任务都显示）
        if task.status == 'completed':
            open_btn = ctk.CTkButton(
                right_frame,
                text="📂",
                width=32,
                height=30,
                font=ctk.CTkFont(size=14),
                command=lambda t=task: self._open_file_location(t),
                fg_color=self.colors['success'],
                hover_color="#059669",
                corner_radius=6,
                text_color="white"
            )
            open_btn.pack(side="left", padx=(0, 6))
        
        # 删除按钮
        delete_btn = ctk.CTkButton(
            right_frame,
            text="🗑",
            width=32,
            height=30,
            font=ctk.CTkFont(size=14),
            command=lambda t=task: self._delete_task(t),
            fg_color=self.colors['bg_input'],
            hover_color=self.colors['border'],
            corner_radius=6,
            text_color=self.colors['text_primary']
        )
        delete_btn.pack(side="left")
    
    def _pause_task(self, task):
        """暂停任务"""
        if self.queue_manager.pause_task(task.id):
            self.update_display()
    
    def _resume_task(self, task):
        """继续任务"""
        # 需要回调到主应用启动下载
        if hasattr(self, 'resume_callback'):
            self.resume_callback(task)
    
    def _stop_task(self, task):
        """停止任务"""
        task.stop_flag = True
        if task.status == 'paused':
            task.pause_flag = False
        self.update_display()
    
    def _open_file_location(self, task):
        """打开文件所在位置"""
        import subprocess
        import platform
        
        # 检查文件路径
        if not task.file_path:
            messagebox.showwarning(
                "提示", 
                "⚠️ 该任务没有文件路径信息\n\n"
                "可能原因：\n"
                "1. 下载尚未完成\n"
                "2. 下载过程中出错\n"
                "3. 文件已被删除"
            )
            return
        
        if not os.path.exists(task.file_path):
            messagebox.showwarning(
                "提示", 
                f"⚠️ 文件不存在\n\n"
                f"路径：{task.file_path}\n\n"
                f"可能原因：\n"
                f"1. 文件已被手动删除\n"
                f"2. 文件被移动到其他位置\n"
                f"3. 下载时路径记录有误"
            )
            return
        
        try:
            # 获取文件所在目录
            file_dir = os.path.dirname(task.file_path)
            
            # 根据操作系统选择打开方式
            system = platform.system()
            
            if system == 'Windows':
                # Windows: 使用explorer打开文件夹并选中文件
                subprocess.Popen(f'explorer /select,"{task.file_path}"')
            elif system == 'Darwin':
                # macOS: 使用Finder打开
                subprocess.Popen(['open', '-R', task.file_path])
            else:
                # Linux: 打开文件管理器
                subprocess.Popen(['xdg-open', file_dir])
                
        except Exception as e:
            messagebox.showerror("错误", f"❌ 打开文件位置失败：\n{str(e)}")
    
    def _delete_task(self, task):
        """删除任务"""
        # 检查是否有已下载的文件
        has_file = task.file_path and os.path.exists(task.file_path)
        
        # 构建弹窗消息
        if has_file:
            # 有文件时提供三个选项
            result = messagebox.askyesnocancel(
                "删除任务",
                f"🗑️ 删除下载任务\n\n"
                f"任务: {task.title[:50]}{'...' if len(task.title) > 50 else ''}\n"
                f"ID: {task.id}\n\n"
                f"📁 已下载文件: {task.file_path}\n\n"
                f"请选择删除方式：\n"
                f"• 是 - 删除任务记录和本地文件\n"
                f"• 否 - 仅删除任务记录，保留本地文件\n"
                f"• 取消 - 不删除"
            )
            
            # result: True=是, False=否, None=取消
            if result is None:
                return  # 用户取消，不执行删除
            
            # 从队列中移除任务记录
            if task in self.queue_manager.tasks:
                self.queue_manager.tasks.remove(task)
            elif task in self.queue_manager.completed_tasks:
                self.queue_manager.completed_tasks.remove(task)
            
            # 如果用户选择删除文件
            if result is True:
                try:
                    os.remove(task.file_path)
                    messagebox.showinfo("成功", "✅ 已删除任务记录和本地文件")
                except Exception as e:
                    messagebox.showerror("错误", f"❌ 删除文件失败：\n{str(e)}")
            else:
                messagebox.showinfo("成功", "✅ 已删除任务记录，文件已保留")
        else:
            # 没有文件时只需确认删除记录
            result = messagebox.askyesno(
                "删除任务",
                f"🗑️ 删除下载任务\n\n"
                f"任务: {task.title[:50]}{'...' if len(task.title) > 50 else ''}\n"
                f"ID: {task.id}\n\n"
                f"⚠️ 该任务没有已下载的文件\n"
                f"将仅删除任务记录"
            )
            
            if not result:
                return  # 用户取消
            
            # 从队列中移除
            if task in self.queue_manager.tasks:
                self.queue_manager.tasks.remove(task)
            elif task in self.queue_manager.completed_tasks:
                self.queue_manager.completed_tasks.remove(task)
            
            messagebox.showinfo("成功", "✅ 已删除任务记录")
        
        # 保存历史记录
        self.queue_manager.save_history()
        
        # 刷新显示
        self.update_display()
    
    def get_widget(self):
        """获取页面组件"""
        return self.page
    
    def set_resume_callback(self, callback):
        """设置继续任务的回调函数"""
        self.resume_callback = callback
