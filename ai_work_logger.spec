# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file for AI Work Logger

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        # pynput (Windows backend)
        'pynput.keyboard._win32',
        'pynput.mouse._win32',
        'pynput.keyboard._base',
        'pynput.mouse._base',
        # mss (Windows backend)
        'mss.windows',
        # pywin32
        'win32api',
        'win32con',
        'win32gui',
        'win32process',
        'pywintypes',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ai-work-logger',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,   # Ctrl+C で停止するためコンソールを維持
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
