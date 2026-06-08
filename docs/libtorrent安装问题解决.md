# libtorrent 安装问题解决方案

## 问题现象

```
ImportError: DLL load failed while importing libtorrent
```

## 原因分析

这个错误通常是因为:
1. 缺少 Visual C++ Redistributable 运行库
2. Python版本太新(3.13),libtorrent还未完全支持
3. 系统架构不匹配

## 解决方案

### 方案1: 安装Visual C++ Redistributable (推荐)

1. 下载 Microsoft Visual C++ Redistributable:
   - 访问: https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist
   - 下载 `vc_redist.x64.exe`
   - 安装后重启电脑

2. 重新测试:
   ```bash
   python -c "import libtorrent; print('成功!')"
   ```

### 方案2: 使用conda安装 (最稳定)

如果你有conda环境:

```bash
conda install -c conda-forge libtorrent
```

### 方案3: 降级Python版本

libtorrent对Python 3.13的支持可能不稳定,建议使用Python 3.11或3.12:

```bash
# 使用pyenv-windows或其他工具切换到Python 3.11
pyenv install 3.11.9
pyenv local 3.11.9

# 重新创建虚拟环境
python -m venv .venv
.venv\Scripts\activate
pip install libtorrent
```

### 方案4: 使用备用磁力下载方案

如果libtorrent确实无法安装,可以考虑以下替代方案:

#### 4.1 使用qBittorrent API

如果你的电脑安装了qBittorrent:

```bash
pip install qbittorrent-api
```

优点:
- 不需要编译
- 利用已有的qBittorrent
- 更稳定的下载

缺点:
- 需要先安装并运行qBittorrent
- 需要额外配置

#### 4.2 使用系统BitTorrent客户端

通过命令行调用系统已安装的BitTorrent客户端:
- qBittorrent
- uTorrent  
- BitComet

### 方案5: 使用预编译的wheel文件

从非官方源下载预编译的wheel:

1. 访问: https://www.lfd.uci.edu/~gohlke/pythonlibs/
2. 搜索 libtorrent
3. 下载对应Python版本的wheel文件
4. 安装:
   ```bash
   pip install 下载的文件名.whl
   ```

## 验证安装

安装完成后,运行以下命令验证:

```bash
python -c "import libtorrent as lt; print('libtorrent版本:', lt.version)"
```

应该输出:
```
libtorrent版本: 2.0.11.0
```

## 磁力下载功能降级方案

如果libtorrent确实无法使用,程序会自动检测并提示用户:

```python
try:
    import libtorrent as lt
    LIBTORRENT_AVAILABLE = True
except ImportError:
    LIBTORRENT_AVAILABLE = False
    print("⚠️ libtorrent未安装,磁力下载功能不可用")
```

## 推荐配置

对于Windows系统,最稳定的配置是:

- **Python**: 3.11 或 3.12
- **libtorrent**: 2.0.11
- **Visual C++**: 最新版本

## 快速检查清单

- [ ] 已安装 Visual C++ Redistributable
- [ ] Python版本 <= 3.12
- [ ] 使用命令 `pip install libtorrent` 成功
- [ ] 导入测试 `python -c "import libtorrent"` 通过
- [ ] 虚拟环境已正确激活

## 联系支持

如果以上方案都无法解决问题,可以:

1. 查看程序日志: `logs/当天日期/download.log`
2. 报告问题时附上:
   - Python版本: `python --version`
   - 系统版本: Windows 23H2
   - 错误完整堆栈
   - libtorrent版本: `pip show libtorrent`
