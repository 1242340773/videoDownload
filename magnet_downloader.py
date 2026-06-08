#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
磁力下载模块（基于 aria2）
功能：处理磁力链接、解析torrent文件、管理下载任务
使用 aria2 作为下载引擎，无需 libtorrent 依赖
"""

import os
import time
import json
import subprocess
import threading
from pathlib import Path
import logging

# 导入日志模块
from log_manager import logger


class MagnetDownloader:
    """磁力链接下载器（基于 aria2）"""
    
    def __init__(self):
        """初始化磁力下载器"""
        self.download_path = None
        self.selected_files = []
        self.progress_callback = None
        self.aria2_process = None
        self.aria2c_path = self._find_aria2()
        
        if not self.aria2c_path:
            logger.warning("aria2 未找到，将尝试下载...")
            self._download_aria2()
        
        logger.info(f"磁力下载器初始化成功 (aria2: {self.aria2c_path})")
    
    def _find_aria2(self):
        """查找 aria2c 可执行文件"""
        # 检查项目目录中的 aria2 文件夹
        for item in Path(os.path.dirname(__file__)).iterdir():
            if item.is_dir() and item.name.startswith('aria2-'):
                aria2_path = item / 'aria2c.exe'
                if aria2_path.exists():
                    return str(aria2_path)
        
        # 检查系统 PATH
        for path in os.environ.get('PATH', '').split(';'):
            aria2_path = os.path.join(path, 'aria2c.exe')
            if os.path.exists(aria2_path):
                return aria2_path
        
        return None
    
    def _download_aria2(self):
        """下载 aria2"""
        try:
            logger.info("正在下载 aria2...")
            aria2_url = "https://github.com/aria2/aria2/releases/download/release-1.37.0/aria2-1.37.0-win-64bit-build1.zip"
            local_zip = os.path.join(os.path.dirname(__file__), 'aria2_temp.zip')
            
            import urllib.request
            import zipfile
            
            # 下载 zip 文件
            urllib.request.urlretrieve(aria2_url, local_zip)
            
            # 解压
            with zipfile.ZipFile(local_zip, 'r') as zip_ref:
                zip_ref.extractall(os.path.dirname(__file__))
            
            # 找到 aria2c.exe
            aria2_dir = os.path.join(os.path.dirname(__file__), 'aria2-1.37.0-win-64bit-build1')
            self.aria2c_path = os.path.join(aria2_dir, 'aria2c.exe')
            
            if os.path.exists(self.aria2c_path):
                logger.info(f"aria2 下载成功: {self.aria2c_path}")
            else:
                logger.error("aria2 下载失败")
                
            # 清理 zip 文件（延迟删除，避免权限问题）
            try:
                if os.path.exists(local_zip):
                    time.sleep(0.5)  # 等待文件释放
                    os.remove(local_zip)
            except Exception as e:
                logger.debug(f"清理临时文件失败（可忽略）: {e}")
                
        except Exception as e:
            logger.error(f"下载 aria2 失败: {e}")
    
    def get_torrent_files(self, magnet_url, callback=None):
        """
        解析磁力链接并获取文件列表
        
        参数:
            magnet_url: 磁力链接
            callback: 进度回调函数 callback(progress, message)
            
        返回:
            list: 文件信息列表
        """
        if not magnet_url.startswith('magnet:?'):
            raise ValueError("无效的磁力链接格式")
        
        if not self.aria2c_path or not os.path.exists(self.aria2c_path):
            raise RuntimeError("aria2 未找到，无法解析磁力链接")
        
        logger.info(f"开始解析磁力链接: {magnet_url[:50]}...")
        
        try:
            # 使用 aria2 RPC 模式解析
            import socket
            import json
            
            # 找一个可用的端口
            rpc_port = 6800
            while True:
                try:
                    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                        s.bind(('127.0.0.1', rpc_port))
                        break
                except OSError:
                    rpc_port += 1
            
            temp_dir = Path(os.path.dirname(__file__)) / 'temp_magnet'
            temp_dir.mkdir(exist_ok=True)
            
            # 启动 aria2 RPC 服务
            cmd = [
                self.aria2c_path,
                '--enable-rpc=true',
                f'--rpc-listen-port={rpc_port}',
                '--rpc-allow-origin-all=true',
                '--dir=' + str(temp_dir),
                '--seed-time=0',
                '--max-upload-limit=1K',
                '--auto-file-renaming=false',
                '--allow-overwrite=true',
                '--check-integrity=false',
                '--follow-torrent=mem',  # 只在内存中跟踪
                '--listen-port=6881',
                '--dht-listen-port=6881',
                '--dht=on',
            ]
            
            if callback:
                callback(10, "正在启动 aria2...")
            
            # 启动 aria2 进程
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='ignore',
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            # 等待 RPC 服务启动
            time.sleep(2)
            
            if callback:
                callback(20, "正在连接 DHT 网络...")
            
            # 使用 aria2 RPC 添加磁力链接
            import urllib.request
            
            rpc_url = f'http://127.0.0.1:{rpc_port}/jsonrpc'
            
            # 添加磁力链接
            add_params = {
                "jsonrpc": "2.0",
                "id": "add",
                "method": "aria2.addUri",
                "params": [[magnet_url], {"dir": str(temp_dir)}]
            }
            
            req = urllib.request.Request(
                rpc_url,
                data=json.dumps(add_params).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            
            try:
                response = urllib.request.urlopen(req, timeout=10)
                result = json.loads(response.read().decode('utf-8'))
                gid = result.get('result')
                
                if not gid:
                    raise RuntimeError("添加磁力链接失败")
                
                if callback:
                    callback(30, "正在获取元数据...")
                
                # 轮询获取状态
                timeout = 120  # 增加到 120 秒
                start_time = time.time()
                
                while time.time() - start_time < timeout:
                    time.sleep(2)
                    
                    # 获取状态
                    status_params = {
                        "jsonrpc": "2.0",
                        "id": "status",
                        "method": "aria2.tellStatus",
                        "params": [str(gid)]
                    }
                    
                    try:
                        req = urllib.request.Request(
                            rpc_url,
                            data=json.dumps(status_params).encode('utf-8'),
                            headers={'Content-Type': 'application/json'}
                        )
                        
                        response = urllib.request.urlopen(req, timeout=5)
                        status = json.loads(response.read().decode('utf-8'))
                        
                        status_result = status.get('result', {})
                        bt_status = status_result.get('bittorrent', {})
                        
                        # 检查是否有文件信息
                        if bt_status and 'info' in bt_status:
                            if callback:
                                callback(80, "元数据获取成功，正在列出文件...")
                            
                            # 获取文件列表
                            files = bt_status.get('file', [])
                            if not files and 'files' in status_result:
                                files = status_result['files']
                            
                            file_list = []
                            for idx, file_info in enumerate(files):
                                file_list.append({
                                    'index': idx,
                                    'path': file_info.get('path', f'file_{idx}'),
                                    'size': int(file_info.get('length', 0)),
                                    'selected': file_info.get('selected', 'true') == 'true'
                                })
                            
                            logger.info(f"解析到 {len(file_list)} 个文件")
                            
                            # 停止下载
                            stop_params = {
                                "jsonrpc": "2.0",
                                "id": "stop",
                                "method": "aria2.remove",
                                "params": [str(gid)]
                            }
                            
                            try:
                                req = urllib.request.Request(
                                    rpc_url,
                                    data=json.dumps(stop_params).encode('utf-8'),
                                    headers={'Content-Type': 'application/json'}
                                )
                                urllib.request.urlopen(req, timeout=5)
                            except:
                                pass
                            
                            if callback:
                                callback(100, "解析完成")
                            
                            process.terminate()
                            return file_list
                        
                        # 更新进度
                        progress = 30 + int((time.time() - start_time) / timeout * 50)
                        if callback:
                            callback(min(progress, 75), f"正在连接 peers... ({int(time.time() - start_time)}秒)")
                            
                    except Exception as e:
                        logger.debug(f"获取状态失败: {e}")
                        continue
                
                # 超时
                process.terminate()
                raise TimeoutError("解析磁力链接超时，请检查网络连接或尝试其他磁力链接")
                
            except Exception as e:
                process.terminate()
                raise
                
        except Exception as e:
            logger.error(f"解析磁力链接失败: {e}")
            raise
    
    def start_download(self, magnet_url, download_path, selected_files, progress_callback=None):
        """
        开始下载磁力链接
        
        参数:
            magnet_url: 磁力链接
            download_path: 下载保存路径
            selected_files: 选中的文件列表
            progress_callback: 进度回调函数
            
        返回:
            bool: 是否成功启动下载
        """
        if not self.aria2c_path or not os.path.exists(self.aria2c_path):
            raise RuntimeError("aria2 未找到，无法进行磁力下载")
        
        self.download_path = download_path
        self.selected_files = selected_files
        self.progress_callback = progress_callback
        
        # 确保下载路径存在
        Path(download_path).mkdir(parents=True, exist_ok=True)
        
        logger.info(f"开始下载磁力链接")
        logger.info(f"保存路径: {download_path}")
        logger.info(f"aria2 路径: {self.aria2c_path}")
        
        return True
    
    def download_with_progress(self, magnet_url, task):
        """
        执行下载并更新进度
        
        参数:
            magnet_url: 磁力链接
            task: DownloadTask 对象
            
        返回:
            bool: 是否下载成功
        """
        try:
            # 构建 aria2 命令
            cmd = [
                self.aria2c_path,
                '--dir=' + self.download_path,
                '--seed-time=0',  # 下载完成后不做种
                '--max-upload-limit=1K',  # 限制上传速度
                '--auto-file-renaming=false',
                '--allow-overwrite=true',
                '--check-integrity=false',
                '--summary-interval=1',  # 每秒输出进度
                '--console-log-level=warn',
                magnet_url
            ]
            
            logger.info(f"启动 aria2 下载...")
            logger.info(f"命令: {' '.join(cmd)}")
            
            # 启动 aria2 进程
            self.aria2_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='ignore',
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            # 读取输出并解析进度
            import re
            for line in self.aria2_process.stdout:
                # 解析进度信息
                # 格式: [#8a3c4f 2.3GiB/4.5GiB(51%) CN:2 DL:3.4MiB ETA:10m30s]
                match = re.search(r'\[.*?(\d+\.?\d*\w+)/(\d+\.?\d*\w+)\((\d+)%\).*?DL:(\d+\.?\d*\w+).*?ETA:(.+?)\]', line)
                
                if match:
                    downloaded = match.group(1)
                    total = match.group(2)
                    progress = float(match.group(3))
                    speed = match.group(4)
                    eta = match.group(5).strip()
                    
                    # 更新 task
                    task.progress = progress
                    task.speed = f"{speed}/s"
                    task.eta = eta
                    task.title = '下载中'
                    
                    # 调用回调
                    if self.progress_callback:
                        self.progress_callback({
                            'progress': progress,
                            'speed': f"{speed}/s",
                            'eta': eta,
                            'status': 'downloading'
                        })
                    
                    logger.debug(f"进度: {progress}%, 速度: {speed}/s, ETA: {eta}")
            
            # 等待进程结束
            self.aria2_process.wait()
            
            if self.aria2_process.returncode == 0:
                logger.info(f"下载完成")
                
                # 获取下载的文件
                downloaded_files = list(Path(self.download_path).rglob('*'))
                downloaded_files = [f for f in downloaded_files if f.is_file()]
                
                if downloaded_files:
                    task.file_path = str(downloaded_files[0])
                    task.title = downloaded_files[0].name
                    logger.info(f"下载文件: {task.file_path}")
                
                return True
            else:
                raise RuntimeError(f"aria2 下载失败，退出码: {self.aria2_process.returncode}")
                
        except Exception as e:
            logger.error(f"磁力下载失败: {e}")
            raise


# 磁力链接解析辅助函数
def is_magnet_link(url):
    """
    检查URL是否为磁力链接
    
    参数:
        url: URL字符串
        
    返回:
        bool: 是否为磁力链接
    """
    return url.startswith('magnet:?')


def extract_magnet_hash(magnet_url):
    """
    从磁力链接中提取hash值
    
    参数:
        magnet_url: 磁力链接
        
    返回:
        str: hash值
    """
    try:
        # 格式: magnet:?xt=urn:btih:HASH
        if 'xt=urn:btih:' in magnet_url:
            hash_start = magnet_url.index('xt=urn:btih:') + len('xt=urn:btih:')
            hash_end = magnet_url.index('&', hash_start) if '&' in magnet_url[hash_start:] else len(magnet_url)
            return magnet_url[hash_start:hash_end]
    except:
        pass
    
    return None
