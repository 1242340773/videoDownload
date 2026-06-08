# 快速解决 libtorrent DLL 加载问题

## 问题诊断结果

```
❌ libtorrent未安装或导入失败
   错误信息: DLL load failed while importing libtorrent: 找不到指定的模块。
```

## 根本原因

**缺少 Microsoft Visual C++ Redistributable 运行库**

libtorrent是用C++编译的,需要VC++运行库才能加载DLL文件。

## 🚀 快速解决步骤

### 步骤1: 下载 Visual C++ Redistributable

1. 打开链接: https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist
2. 找到 "Visual Studio 2015, 2017, 2019, and 2022" 部分
3. 下载 **vc_redist.x64.exe** (因为你是64位系统)

**直接下载链接**:
https://aka.ms/vs/17/release/vc_redist.x64.exe

### 步骤2: 安装

1. 双击运行 `vc_redist.x64.exe`
2. 勾选 "我同意许可条款和条件"
3. 点击 "安装"
4. 等待安装完成

### 步骤3: 重启电脑

**重要**: 安装后必须重启电脑才能生效!

### 步骤4: 验证

重启后,运行诊断脚本:

```bash
py 诊断libtorrent安装.py
```

如果看到以下输出,说明成功:

```
✅ libtorrent安装成功!
   版本: 2.0.11.0
✅ libtorrent会话创建成功
✅ 诊断完成: libtorrent可以正常使用
```

## 备用方案

如果安装VC++运行库后仍然失败,可以考虑:

### 方案A: 使用Python 3.11或3.12

Python 3.13太新,libtorrent可能不完全支持。

```bash
# 1. 下载Python 3.11
# 访问: https://www.python.org/downloads/
# 下载 Python 3.11.9

# 2. 重新创建虚拟环境
cd D:\videoDownload
rmdir /s /q .venv
py -3.11 -m venv .venv
.venv\Scripts\activate

# 3. 重新安装依赖
pip install -r requirements.txt

# 4. 测试
py 诊断libtorrent安装.py
```

### 方案B: 暂时不使用磁力下载功能

磁力下载功能在libtorrent不可用时会自动禁用,不影响视频下载功能。

程序启动时会显示警告:

```
⚠️ libtorrent未安装或导入失败，磁力下载功能将不可用
```

但你仍然可以:
- ✅ 下载B站视频
- ✅ 下载YouTube视频
- ✅ 下载抖音等其他平台视频
- ❌ 无法使用磁力链接下载

## 常见问题

### Q: 安装VC++运行库安全吗?

**A**: 完全安全!这是Microsoft官方提供的运行库,很多Windows程序都需要它。

### Q: 为什么其他Python库不需要VC++?

**A**: 纯Python库不需要,但C/C++扩展库(如libtorrent、numpy等)需要。

### Q: 我已经安装了VC++,为什么还是不行?

**A**: 
1. 确认安装的是最新版本(2015-2022)
2. 确认安装的是64位版本(x64)
3. 必须重启电脑
4. 尝试修复安装(再次运行安装程序,选择"修复")

### Q: 能不能不用libtorrent?

**A**: 可以!程序已经做了优雅降级:
- libtorrent不可用时,磁力下载功能自动禁用
- 不影响其他视频下载功能
- 可以考虑使用qBittorrent API作为替代方案

## 联系支持

如果按照以上步骤仍然无法解决:

1. 查看完整文档: `libtorrent安装问题解决.md`
2. 检查日志: `logs/当天日期/download.log`
3. 提供以下信息:
   - Python版本: `py --version`
   - VC++版本: 控制面板 -> 程序和功能 -> 查找 "Microsoft Visual C++"
   - 诊断结果: `py 诊断libtorrent安装.py`

## 总结

**最简单的解决流程**:

```
1. 下载 vc_redist.x64.exe
   ↓
2. 安装
   ↓  
3. 重启电脑
   ↓
4. 运行: py 诊断libtorrent安装.py
   ↓
5. 看到 ✅ 成功!
```

祝你好运! 🎉
