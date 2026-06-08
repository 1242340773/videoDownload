# 视频下载器 EXE 打包说明

## 打包脚本

**文件位置**：`打包成EXE.bat`

## 打包配置说明

### 1. 入口文件

```batch
desktop_downloader_modular.py
```

**启动流程**：
```
desktop_downloader_modular.py (入口)
    ↓
导入 app_main.py (QueueDownloaderApp)
    ↓
导入 pages/*.py (页面模块)
    ↓
导入 download_manager.py (下载管理)
    ↓
导入 settings_manager.py (设置管理)
    ↓
导入 log_manager.py (日志管理)
```

### 2. 关键参数

```batch
--name "视频下载器"          # EXE文件名
--windowed                    # 无控制台窗口（GUI模式）
--noconfirm                   # 覆盖旧文件不提示
--onefile                     # 打包为单个EXE
--icon=icon_64x64.ico        # 应用图标
```

### 3. 数据文件

```batch
--add-data "pages;pages"              # 页面模块目录
--add-data "app_settings.json;."      # 默认配置文件
```

**说明**：
- `pages` 目录包含所有GUI页面
- `app_settings.json` 是默认配置模板
- Windows 使用分号 `;` 分隔源和目标路径

### 4. 隐藏导入

```batch
--hidden-import customtkinter                  # GUI框架
--hidden-import yt_dlp                         # 下载引擎
--hidden-import yt_dlp.extractor               # 提取器基类
--hidden-import yt_dlp.extractor.bilibili      # B站提取器
--hidden-import yt_dlp.extractor.youtube       # YouTube提取器
--hidden-import json                           # JSON处理
--hidden-import threading                      # 多线程
--hidden-import pathlib                        # 路径处理
--hidden-import uuid                           # 唯一ID生成
--hidden-import logging                        # 日志系统
--hidden-import glob                           # 文件匹配
--hidden-import subprocess                     # 系统调用
--hidden-import tkinter                        # Tkinter基础
--hidden-import tkinter.filedialog             # 文件对话框
--hidden-import tkinter.messagebox             # 消息框
```

**为什么要隐藏导入？**
- PyInstaller 无法自动检测动态导入的模块
- yt-dlp 的提取器是动态加载的
- tkinter 的子模块需要显式声明

## 打包步骤

### 1. 准备工作

确保以下文件存在：
```
d:\videoDownload\
├── desktop_downloader_modular.py    ✅ 入口文件
├── app_main.py                       ✅ 主应用
├── download_manager.py               ✅ 下载管理
├── settings_manager.py               ✅ 设置管理
├── log_manager.py                    ✅ 日志管理
├── pages\                            ✅ 页面目录
│   ├── __init__.py
│   ├── add_download_page.py
│   ├── task_list_page.py
│   └── settings_page.py
├── icon_64x64.ico                    ✅ 图标文件
└── app_settings.json                 ✅ 配置文件
```

### 2. 执行打包

双击运行：
```
打包成EXE.bat
```

或命令行执行：
```batch
cd d:\videoDownload
打包成EXE.bat
```

### 3. 打包过程

```
[1/3] 检查PyInstaller...
✅ PyInstaller已安装

[2/3] 开始打包...
这可能需要几分钟时间，请耐心等待...

167 INFO: PyInstaller: 6.3.0
234 INFO: Python: 3.13.x
...
[成功] 生成 dist\视频下载器.exe

[3/3] 打包完成！
✅ EXE文件位置: dist\视频下载器.exe
```

### 4. 打包结果

```
d:\videoDownload\
├── build\                    # 临时文件（可删除）
├── dist\                     # 输出目录
│   └── 视频下载器.exe        # ← 打包后的EXE（约80-120MB）
├── 视频下载器.spec           # PyInstaller配置文件
└── ...
```

## EXE 使用说明

### 首次运行

1. **双击 EXE 文件**
   ```
   dist\视频下载器.exe
   ```

2. **自动生成的文件**
   ```
   视频下载器.exe (运行位置)
   ├── app_settings.json          ← 首次运行生成
   ├── download_history.json      ← 首次下载生成
   ├── cookies.txt                ← 手动放置（可选）
   └── logs\                      ← 首次下载生成
       └── 20260603\
           └── download.log
   ```

### 正常运行

```
双击 视频下载器.exe
    ↓
读取 app_settings.json (配置)
    ↓
加载 GUI 界面
    ↓
添加下载任务
    ↓
开始下载 (生成 logs/)
    ↓
保存历史记录 (download_history.json)
```

### 登录下载（可选）

1. **获取 Cookie**
   - 浏览器 F12 → Console
   - 输入 `document.cookie`
   - 复制输出内容

2. **创建 cookies.txt**
   ```
   在 EXE 同目录创建 cookies.txt
   粘贴 Cookie 内容
   保存
   ```

3. **重启 EXE**
   - Cookie 会自动加载
   - 可下载会员专享画质

## 常见问题

### Q1: 打包后运行闪退

**原因**：缺少依赖或路径错误

**解决**：
```batch
# 1. 带控制台运行（查看错误）
cd dist
视频下载器.exe

# 2. 检查日志
# 如果有错误信息，根据提示修复
```

### Q2: 提示缺少模块

**原因**：hidden-import 不完整

**解决**：
```batch
# 在打包脚本中添加缺失的模块
--hidden-import 缺失的模块名
```

### Q3: pages 目录未找到

**原因**：--add-data 路径错误

**解决**：
```batch
# Windows 格式
--add-data "pages;pages"

# macOS/Linux 格式（如果使用）
--add-data "pages:pages"
```

### Q4: EXE 文件太大（>100MB）

**原因**：包含完整 Python 运行时和所有依赖

**说明**：
- ✅ 正常现象，PyInstaller 打包会包含所有依赖
- ✅ 用户无需安装 Python 即可运行
- 可使用 UPX 压缩（但可能影响启动速度）

### Q5: 杀毒软件误报

**原因**：PyInstaller 打包的 EXE 可能被误判

**解决**：
1. 添加杀毒软件白名单
2. 使用代码签名证书（商业软件）
3. 向杀毒软件厂商提交误报

## 高级打包选项

### 1. 压缩 EXE（使用 UPX）

```batch
# 安装 UPX
# 下载: https://github.com/upx/upx/releases

# 打包时启用 UPX
.venv\Scripts\pyinstaller.exe ^
    --name "视频下载器" ^
    --windowed ^
    --onefile ^
    --upx-dir="C:\upx" ^
    desktop_downloader_modular.py
```

**效果**：EXE 大小减少 30-50%

### 2. 添加版本信息

创建 `version.txt`：
```
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(4, 8, 0, 0),
    prodvers=(4, 8, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'视频下载器'),
        StringStruct(u'FileDescription', u'多任务视频下载工具'),
        StringStruct(u'FileVersion', u'4.8.0.0'),
        StringStruct(u'ProductName', u'视频下载器'),
        StringStruct(u'ProductVersion', u'4.8.0.0')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [2052, 1200])])
  ]
)
```

打包时添加：
```batch
--version-file=version.txt
```

### 3. 分离数据文件（非单文件模式）

```batch
.venv\Scripts\pyinstaller.exe ^
    --name "视频下载器" ^
    --windowed ^
    --noconfirm ^
    --onedir ^                    # 目录模式（非单文件）
    --icon=icon_64x64.ico ^
    --add-data "pages;pages" ^
    desktop_downloader_modular.py
```

**效果**：
```
dist\视频下载器\
├── 视频下载器.exe      # 较小（约10MB）
├── pages\              # 页面模块
├── python313.dll       # Python运行时
└── ...                 # 其他依赖
```

**优势**：启动更快，更新模块无需重新打包

## 打包检查清单

打包前确认：

- [ ] 代码能正常运行（`python desktop_downloader_modular.py`）
- [ ] 所有模块文件存在
- [ ] `pages` 目录完整
- [ ] 图标文件 `icon_64x64.ico` 存在
- [ ] `app_settings.json` 配置正确
- [ ] PyInstaller 已安装
- [ ] 虚拟环境激活

打包后确认：

- [ ] `dist\视频下载器.exe` 已生成
- [ ] EXE 文件大小合理（80-120MB）
- [ ] 双击 EXE 能正常启动
- [ ] 添加下载任务正常
- [ ] 下载功能正常
- [ ] 设置保存正常
- [ ] 日志生成正常

## 分发建议

### 方式1：直接分发 EXE

```
视频下载器.exe
```

**适用**：熟悉软件的用户

### 方式2：打包为 ZIP

```
视频下载器-v4.8.zip
├── 视频下载器.exe
├── README.txt           # 使用说明
├── cookies示例.txt      # Cookie配置示例
└── 常见问题.txt         # FAQ
```

**适用**：普通用户

### 方式3：制作安装包

使用 Inno Setup 或 NSIS 制作安装程序

**适用**：商业软件

## 更新日志

- **2026-06-03**: 
  - 更新打包脚本，添加所有必要的隐藏导入
  - 添加 app_settings.json 数据文件
  - 优化打包提示信息
  - 添加注意事项说明
