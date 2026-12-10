"""Batman: Arkham Asylum's hooks of the shared APK build (ext/android-port-build/tools/build_apk.py).

resources(res): the app icon (the largest image of ShippingPC-BmGame.exe's icon) and the launcher's backdrop
and splash, all taken from the player's installed game at build time, so the repository holds none of the
game's art.

The backdrop is a TODO: Arkham City rebuilt its title screen from Frontend.upk textures, but Asylum's
Frontend packages and texture names are identified during analysis (docs/ANALYSIS.md). Until then the
backdrop reuses the loading splash, which exists in every install (BmGame/Splash/PC/Splash.bmp).

usage:
    python tools/launcher_art.py backdrop|splash OUT.jpg     (build_apk.py calls both itself)
"""
import sys
from pathlib import Path

import local_paths

ROOT = Path(__file__).resolve().parents[1]


def game_folder():
    return local_paths.game_dir()


def splash(target, width=1920, height=1080):
    """The game's loading screen on Android: the PC splash (BmGame/Splash/PC/Splash.bmp)."""
    from PIL import Image
    source = game_folder() / "BmGame/Splash/PC/Splash.bmp"
    if not source.is_file():
        raise SystemExit(f"The game's splash for the loading screen is missing: {source}")
    image = Image.open(source).convert("RGB")
    image.thumbnail((width, height), Image.LANCZOS)
    canvas = Image.new("RGB", (width, height), (0, 0, 0))
    canvas.paste(image, ((width - image.width) // 2, (height - image.height) // 2))
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(target, "JPEG", quality=90)


def backdrop(target, width=1920, height=1080):
    """Placeholder until analysis identifies Asylum's title-screen sources: reuse the splash."""
    splash(target, width, height)


def main():
    {"backdrop": backdrop, "splash": splash}[sys.argv[1]](Path(sys.argv[2]))


if __name__ == "__main__":
    main()
