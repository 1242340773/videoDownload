# Python 3.12 降级安装指南

## 📥 下载完成

Python 3.12.9 已下载到: `%TEMP%\python-3.12.9-amd64.exe`

## 🔧 安装步骤

### 步骤1: 运行安装程序

1. 按 `Win + R` 打开运行对话框
2. 输入: `%TEMP%`
3. 找到文件: `python-3.12.9-amd64.exe`
4. 双击运行

### 步骤2: 配置安装选项

**重要**: 安装时务必勾选以下选项:

- ✅ **Add python.exe to PATH** (添加到环境变量)
- ✅ **Install launcher for all users (recommended)**

### 步骤3: 选择安装方式

选择 **"Customize installation"** (自定义安装)

### 步骤4: Optional Features

保持默认,全部勾选,点击 **Next**

### 步骤5: Advanced Options

- ✅ 勾选 **Install for all users**
- 记下安装路径(通常是 `C:\Python312\`)
- 点击 **Install**

### 步骤6: 等待安装完成

安装完成后点击 **Close**

## 🔄 重新创建虚拟环境

安装完成后,在项目目录执行以下命令:

```powershell
# 1. 删除旧的虚拟环境
Remove-Item -Recurse -Force .venv

# 2. 使用Python 3.12创建新的虚拟环境
py -3.12 -m venv .venv

# 3. 激活虚拟环境
.venv\Scripts\activate

# 4. 升级pip
python -m pip install --upgrade pip

# 5. 安装项目依赖
pip install -r requirements.txt

# 6. 测试libtorrent
python -c "import libtorrent as lt; print('✅ libtorrent版本:', lt.version)"
```

## ✅ 验证安装

运行诊断脚本:

```powershell
.venv\Scripts\python.exe docs/诊断libtorrent安装.py
```

应该看到:

```
✅ libtorrent安装成功!
   版本: 2.0.11.0
✅ libtorrent会话创建成功
✅ 诊断完成: libtorrent可以正常使用
```

## 🚀 启动程序

```powershell
py desktop_downloader_modular.py
```

## ⚠️ 注意事项

1. **不要卸载Python 3.13** - 保留它,项目使用3.12即可
2. **确保PATH正确** - 安装时务必勾选"Add to PATH"
3. **重启终端** - 安装完成后关闭并重新打开PowerShell
4. **虚拟环境** - 必须重新创建,旧的.venv不兼容

## 🆘 常见问题

### Q: py -3.12 提示找不到?

**A**: 说明安装时没有勾选"Install launcher for all users"
**解决**: 重新运行安装程序,选择"Repair"或重新安装

### Q: 仍然提示DLL load failed?

**A**: 可能需要安装Visual C++ Redistributable
**解决**: 
1. 下载: https://aka.ms/vs/17/release/vc_redist.x64.exe
2. 安装后重启电脑

### Q: 如何确认Python版本?

**A**: 运行 `py -3.12 --version` 应该显示 `Python 3.12.9`

## 📞 需要帮助?

如果遇到问题,提供以下信息:

```powershell
py --list
py -3.12 --version
.venv\Scripts\python.exe --version
```

---

准备好了吗?开始安装吧! 🚀
