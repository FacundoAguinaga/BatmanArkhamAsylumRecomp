"""Reports the preferred ImageBases of Asylum's game DLLs, so analysis can decide the lift set.

Unlike Arkham City (whose PhysX/APEX/CUDA DLLs all preferred 0x10000000 and had to be rebased apart into
game_pc/physx/), this port starts by lifting only the exe and the VC8 CRT. When a game DLL joins the lift
and its preferred base collides with another lifted image, this script grows a BASES table (copies from
Binaries/ into game_pc/libs/, each rebased to a base of its own) like the City port's rebase_dlls.py did.

usage: python tools/rebase_dlls.py
"""
import local_paths

CANDIDATES = [
    "NxCooking.dll",
    "PhysXExtensions.dll",
    "APEX_release.dll",
    "APEX_Destructible.dll",
    "APEX_Particles.dll",
    "APEX_RRB.dll",
    "cudart32_30_9.dll",
    "RRB.dll",
    "binkw32.dll",
    "libresample.dll",
    "msvcr71.dll",
]

try:
    import pefile
except ImportError:
    raise SystemExit("pip install -r requirements.txt (pefile)")


def main():
    game = local_paths.game_dir()
    spans = []
    for name in CANDIDATES:
        path = game / "Binaries" / name
        if not path.is_file():
            print(f"{name:24s} missing from Binaries/")
            continue
        pe = pefile.PE(str(path), fast_load=True)
        base = pe.OPTIONAL_HEADER.ImageBase
        size = pe.OPTIONAL_HEADER.SizeOfImage
        spans.append((base, base + size, name))
        print(f"{name:24s} {base:#010x}-{base + size:#010x}")
    spans.sort()
    for (a, b, f), (c, d, g) in zip(spans, spans[1:]):
        if b > c:
            print(f"OVERLAP: {f} ({a:#x}-{b:#x}) and {g} ({c:#x}-{d:#x}): rebasing needed before lifting both")
    print("No rebasing is done yet: the lift set is exe + VC8 CRT (config/modules.json).")


if __name__ == "__main__":
    main()
