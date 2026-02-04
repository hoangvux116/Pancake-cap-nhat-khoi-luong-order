# -*- mode: python ; coding: utf-8 -*-

# Collect all Rich data files to fix ModuleNotFoundError
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

rich_hiddenimports = collect_submodules('rich')
rich_datas = collect_data_files('rich')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=rich_datas,  # Include Rich data files (unicode data)
    hiddenimports=rich_hiddenimports,  # Include all Rich submodules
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
    name='Pancake-thay-doi-can-nang-don-hang',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
