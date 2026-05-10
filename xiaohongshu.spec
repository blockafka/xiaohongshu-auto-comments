# -*- mode: python ; coding: utf-8 -*-
import os
import sys

block_cipher = None

a = Analysis(
    ['gui_main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('config.json', '.'),
        ('xiaohongshu_mcp.py', '.'),
        ('main.py', '.'),
    ],
    hiddenimports=[
        # 核心模块
        'playwright',
        'playwright.sync_api',
        'playwright.async_api',
        'asyncio',
        'pandas',

        # GUI
        'tkinter',
        'tkinter.ttk',
        'tkinter.scrolledtext',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 排除不需要的模块以减小体积
        'fastmcp',
        'mcp',
        'key_value',
        'beartype',
        'diskcache',
        'pathvalidate',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='小红书自动评论',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='小红书自动评论',
)

app = BUNDLE(
    exe,
    coll,
    name='小红书自动评论.app',
    icon='app_icon.icns',
    bundle_identifier='com.xiaohongshu.autocomment',
    info_plist={
        'NSPrincipalClass': 'NSApplication',
        'NSHighResolutionCapable': 'True',
        'CFBundleName': '小红书自动评论',
        'CFBundleDisplayName': '小红书自动评论',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
    },
)
