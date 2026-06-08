# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['desktop_downloader_modular.py'],
    pathex=[],
    binaries=[],
    datas=[('pages', 'pages'), ('app_settings.json', '.')],
    hiddenimports=['customtkinter', 'yt_dlp', 'yt_dlp.extractor', 'yt_dlp.extractor.bilibili', 'yt_dlp.extractor.youtube', 'json', 'threading', 'pathlib', 'uuid', 'logging', 'glob', 'subprocess', 'tkinter', 'tkinter.filedialog', 'tkinter.messagebox'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='视频下载器',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icon_64x64.ico'],
)
