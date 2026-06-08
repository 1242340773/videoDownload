#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
设置管理模块
功能：持久化存储和加载应用设置
"""

import json
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class SettingsManager:
    """应用设置管理器"""
    
    def __init__(self, config_file="app_settings.json"):
        """
        初始化设置管理器
        
        参数:
            config_file: 配置文件路径
        """
        self.config_file = Path(config_file)
        self.settings = {}
        
        # 默认设置
        self.default_settings = {
            'download_path': str(Path.home() / "Downloads" / "videos"),
            'max_concurrent': 3,
            'theme': 'Dark',
            'last_updated': datetime.now().isoformat()
        }
        
        # 加载设置
        self.load_settings()
    
    def load_settings(self):
        """
        从文件加载设置
        
        返回:
            dict: 设置字典
        """
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.settings = json.load(f)
                
                # 合并默认设置（补充缺失的键）
                for key, value in self.default_settings.items():
                    if key not in self.settings:
                        self.settings[key] = value
                
                logger.info(f"已加载设置文件: {self.config_file}")
            else:
                # 使用默认设置
                self.settings = self.default_settings.copy()
                logger.info("使用默认设置")
                
        except Exception as e:
            logger.error(f"加载设置失败: {e}")
            self.settings = self.default_settings.copy()
        
        return self.settings
    
    def save_settings(self):
        """
        保存设置到文件
        
        返回:
            bool: 是否成功保存
        """
        try:
            # 更新时间戳
            self.settings['last_updated'] = datetime.now().isoformat()
            
            # 确保目录存在
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            
            # 写入文件
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
            
            logger.info(f"设置已保存: {self.config_file}")
            return True
            
        except Exception as e:
            logger.error(f"保存设置失败: {e}")
            return False
    
    def get(self, key, default=None):
        """
        获取设置值
        
        参数:
            key: 设置键名
            default: 默认值
        
        返回:
            设置值
        """
        return self.settings.get(key, default)
    
    def set(self, key, value, auto_save=True):
        """
        设置值
        
        参数:
            key: 设置键名
            value: 设置值
            auto_save: 是否自动保存
        
        返回:
            bool: 是否成功
        """
        try:
            self.settings[key] = value
            
            # 自动保存
            if auto_save:
                return self.save_settings()
            
            return True
            
        except Exception as e:
            logger.error(f"设置 {key} 失败: {e}")
            return False
    
    def get_download_path(self):
        """
        获取下载路径
        
        返回:
            str: 下载路径
        """
        path = self.settings.get('download_path', self.default_settings['download_path'])
        
        # 确保路径存在
        Path(path).mkdir(parents=True, exist_ok=True)
        
        return path
    
    def set_download_path(self, path):
        """
        设置下载路径
        
        参数:
            path: 下载路径
        
        返回:
            bool: 是否成功
        """
        try:
            # 确保路径存在
            Path(path).mkdir(parents=True, exist_ok=True)
            
            # 保存设置
            return self.set('download_path', path)
            
        except Exception as e:
            logger.error(f"设置下载路径失败: {e}")
            return False
    
    def get_max_concurrent(self):
        """
        获取最大并发数
        
        返回:
            int: 最大并发数
        """
        return self.settings.get('max_concurrent', self.default_settings['max_concurrent'])
    
    def set_max_concurrent(self, value):
        """
        设置最大并发数
        
        参数:
            value: 并发数
        
        返回:
            bool: 是否成功
        """
        return self.set('max_concurrent', value)
    
    def get_theme(self):
        """
        获取主题设置
        
        返回:
            str: 主题名称
        """
        return self.settings.get('theme', self.default_settings['theme'])
    
    def set_theme(self, theme):
        """
        设置主题
        
        参数:
            theme: 主题名称
        
        返回:
            bool: 是否成功
        """
        return self.set('theme', theme)
    
    def get_all_settings(self):
        """
        获取所有设置
        
        返回:
            dict: 所有设置
        """
        return self.settings.copy()
    
    def reset_to_default(self):
        """
        重置为默认设置
        
        返回:
            bool: 是否成功
        """
        try:
            self.settings = self.default_settings.copy()
            return self.save_settings()
        except Exception as e:
            logger.error(f"重置设置失败: {e}")
            return False


# 创建全局设置管理器实例
settings_manager = SettingsManager()
