"""Writes config/modules.json and config/inputs.json for Batman: Arkham Asylum GOTY (Steam, AppID 35140):
the ShippingPC-BmGame.exe (local_paths.unpacked_exe(); SteamStub-unpacked when the Steam build still carries
it, see docs/ANALYSIS.md) and the Visual C++ 2005 SP1 runtime (msvcr80.dll, msvcp80.dll) read from WinSxS.
Steam is answered by the host, not lifted.

Each module keeps its own preferred ImageBase as read from its PE header; overlapping images abort with the
overlapping pair. The hashes are of the original files. The game's own DLLs (PhysX/APEX/Bink/wxWidgets) are
not lifted yet: analysis decides the lift set (docs/ANALYSIS.md), and then they are appended here.

usage: python tools/make_config.py
"""
import hashlib
import json
from pathlib import Path

import pefile

import local_paths

ROOT = local_paths.ROOT
GAME = local_paths.game_dir()
CRT = local_paths.vc80_dir()
UNPACKED = local_paths.unpacked_exe()
MODULES = [
    # name, file, path below the game folder or absolute source, exe
    ("asylum", "ShippingPC-BmGame.exe", UNPACKED, True),
    ("msvcr80", "msvcr80.dll", CRT / "msvcr80.dll", False),
    ("msvcp80", "msvcp80.dll", CRT / "msvcp80.dll", False),
]

modules, inputs, spans = [], [], []
for name, file, where, exe in MODULES:
    source = where if isinstance(where, Path) else GAME / where
    if not source.is_file():
        raise SystemExit(f"Missing input for {name}: {source} (see local.example.json)")
    raw = source.read_bytes()
    pe = pefile.PE(data=raw, fast_load=True)
    if pe.FILE_HEADER.Machine != 0x14C or pe.OPTIONAL_HEADER.Magic != 0x10B:
        raise SystemExit(f"Expected PE32 i386 for {name}: {source}")
    base = pe.OPTIONAL_HEADER.ImageBase
    size = pe.OPTIONAL_HEADER.SizeOfImage
    spans.append((base, base + size, file))
    row = {"name": name, "file": file, "sha256": hashlib.sha256(raw).hexdigest(), "base": hex(base), "exe": exe}
    if isinstance(where, Path):
        row["path"] = file if where == UNPACKED else where.name
        row["source"] = "unpacked" if where == UNPACKED else "vc80/" + file
    else:
        row["path"] = where
    modules.append(row)
    inputs.append({"path": row["path"], "size": len(raw), "sha256": row["sha256"], "machine": hex(pe.FILE_HEADER.Machine),
                   "image_base": hex(pe.OPTIONAL_HEADER.ImageBase),
                   "entry_point": hex(pe.OPTIONAL_HEADER.ImageBase + pe.OPTIONAL_HEADER.AddressOfEntryPoint),
                   "image_size": size})
    print(f"{name:18s} {file:28s} {base:#010x} {size:#9x}")
spans.sort()
for (a, b, f), (c, d, g) in zip(spans, spans[1:]):
    if b > c:
        raise SystemExit(f"Image overlap: {f} ({a:#x}-{b:#x}) and {g} ({c:#x}-{d:#x}); lifted DLLs must not overlap")
(ROOT / "config/modules.json").write_text(json.dumps({"modules": modules}, indent=1) + "\n")
(ROOT / "config/inputs.json").write_text(json.dumps({"schema_version": 1,
                                                     "main_module": "Binaries/ShippingPC-BmGame.exe",
                                                     "modules": inputs}, indent=1) + "\n")
