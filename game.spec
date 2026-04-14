# -*- mode: python ; coding: utf-8 -*-
# Сборка одного exe: pyinstaller --clean --noconfirm game.spec
# Запускайте из корня репозитория (рядом с main.py и ассетами).

import os

block_cipher = None

try:
    _SPEC_DIR = os.path.dirname(os.path.abspath(SPEC))
except NameError:
    _SPEC_DIR = os.path.dirname(os.path.abspath(__file__))

# Все файлы, на которые ссылается main.py (_RES); stats.json не включаем — создаётся рядом с exe.
ASSET_FILES = [
    "полная банка.png",
    "путсая банка.png",
    "seedream-4.5_сделай_у_куста_стебли_и_листья_что_бы_он_не_в-0.jpg",
    "поле.png",
    "фон вместо зеленого.png",
    "куст.png",
    "жук обычный.png",
    "красный жук который маленький.png",
    "жук танк.png",
    "жук который туда сюда ходит.png",
    "soviet-meme-fucking-jackal-v0-z2lt0gctu4ge1.png",
    "заморозка.png",
    "бомба.png",
    "лечение растений когда есть.png",
    "иконка бонуса лечения когда нету.png",
]

datas = []
for fn in ASSET_FILES:
    src = os.path.join(_SPEC_DIR, fn)
    if os.path.isfile(src):
        datas.append((src, "."))

a = Analysis(
    [os.path.join(_SPEC_DIR, "main.py")],
    pathex=[_SPEC_DIR],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="ZashchitaOtVrediteley",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
