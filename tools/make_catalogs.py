"""Writes config/<module>.functions.json for the lift from the game's analysis (analysis/, see docs/ANALYSIS.md): disasm32's function
starts (not its alias entries, which sit inside other bodies) and the seeds the PC runs and scans found (CRT
initializer tables, run-time misses, functions after int3 padding). The lift's own closure adds the rest.

usage: python tools/make_catalogs.py
"""
import glob
import json
from pathlib import Path

import pefile

import local_paths

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = local_paths.analysis_dir()
SOURCES = {
    "asylum": ("functions_aug.json", "seeds_*.json"),
    "msvcr80": ("crt/msvcr80_functions.json", "seeds_crt_*.json"), "msvcp80": ("crt/msvcp80_functions.json", "seeds_crt_*.json"),
}
# disasm32 also took text the VC8 linker keeps in .text for code: the export and import directories (msvcp80's
# decorated names decode as one "function"). Starts inside a data directory are dropped.
MODULES = {row["name"]: row for row in json.load(open(ROOT / "config" / "modules.json"))["modules"]}


def data_ranges(name):
    row = MODULES[name]
    source = str(local_paths.module_source(row))
    pe = pefile.PE(source, fast_load=True)
    base = int(row["base"], 16)
    spans = []
    for entry in pe.OPTIONAL_HEADER.DATA_DIRECTORY:
        if entry.VirtualAddress and entry.Size and entry.name != "IMAGE_DIRECTORY_ENTRY_SECURITY":
            spans.append((base + entry.VirtualAddress, base + entry.VirtualAddress + entry.Size))
    return spans


for name, (catalog, seeds) in SOURCES.items():
    rows = json.load(open(ANALYSIS / catalog))["functions"]
    starts = {r["address"] for r in rows if r.get("entry_kind", "start") != "alias"}
    # The extents of disasm32's bodies (aliases included) tell the lift which addresses are code (lift_asylum.py).
    extents = sorted((r["address"], r.get("end") or r["address"] + 1) for r in rows)
    if seeds:
        for path in glob.glob(str(ANALYSIS / seeds)):
            starts |= set(json.load(open(path)))
    spans = data_ranges(name)
    dropped = {a for a in starts if any(lo <= a < hi for lo, hi in spans)}
    starts -= dropped
    out = ROOT / "config" / f"{name}.functions.json"
    extents = [(a, e) for a, e in extents if not any(lo <= a < hi for lo, hi in spans)]
    out.write_text(json.dumps({"functions": [{"address": a} for a in sorted(starts)],
                               "extents": extents}) + "\n")
    print(f"{name}: {len(starts)} entries, {len(dropped)} in data directories dropped")
