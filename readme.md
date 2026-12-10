# Batman: Arkham Asylum for Android

Native Android ARM64 port of **Batman: Arkham Asylum GOTY** (PC, Steam, AppID 35140), built by statically
recompiling the original 32-bit x86 executable and its C runtime to C, compiling that C for AArch64 with the
Android NDK, and supplying an Android Win32 / Direct3D 9 compatibility host. Direct3D 9 runs on Vulkan
through DXVK, on the device's driver or a bundled Mesa Turnip. No x86 emulator runs on the phone.

> **Work in progress.** The port is at the scaffold stage: the build and analysis pipeline exists, but the
> game has not been analysed or lifted yet, and audio/video are open work items (see below). Expect missing
> pieces.

**Bring your own game.** The port needs the files of the **Steam version** of Batman: Arkham Asylum GOTY.
This repository contains the port, its build tools and pinned dependencies. Original executables, DLLs, game
assets, the analysis of the game's code and the C generated from it are not part of it; every input is
checked against the SHA-256 recorded in `config/inputs.json` and `config/modules.json` (the CRT rows are
`TBD` until the first analysis: run `tools/make_config.py` on Windows).

This is an unofficial fan project, not affiliated with or endorsed by Warner Bros. Games, Rocksteady
Studios, DC or the other rights holders of Batman: Arkham Asylum. The game and its content belong to their
respective owners.

## The game copy and the Spanish mod

The reference copy is the GOTY Steam release: `Binaries/ShippingPC-BmGame.exe` (37 MB, PE32 i386, VS2005,
rebuilt 2013) plus `BmGame/CookedPC` (~8.9 GB total). A Latin-American Spanish mod was checked against this
setup: it replaces only data (`*_LOC_ESN.upk`, `Texture2D_1.tfc`, ESN localization text) and leaves the
executable untouched, so the recomp targets the vanilla binary and the dub stays working as game data. The
launcher offers the game's own languages (`INT/FRA/DEU/ITA/ESN/RUS`).

## Status and priorities

The port is being started, modelled on the playable
[Batman: Arkham City Android port](https://github.com/Plastiquewind/BatmanArkhamCityRecomp). Its priorities:

1. **Analysis and lift.** Run `docs/ANALYSIS.md` on a Windows machine with the Steam game, then lift and boot.
2. **Turnip.** DXVK on Mesa's Turnip driver (Adreno GPUs) is the renderer the port is built and tuned for.
3. **A physical controller.** The game is played with a gamepad: a handheld's built-in controls or a connected
   controller.

Everything else is secondary: other GPUs and drivers (the system Vulkan driver, OpenGL ES), touch controls,
and phones without active cooling.

## Known gaps (scaffold stage)

- **Analysis.** `config/modules.json` pins the exe hash but `TBD` CRT hashes until `tools/make_config.py`
  runs on the analyst's machine. Nothing is lifted yet.
- **Bink video.** Asylum plays `BmGame/Movies/*.bik` through `binkw32.dll`; the host path for Bink is still
  to be confirmed during analysis.
- **Audio.** Asylum selects `FMODAudio.FMODAudioDevice` (`Packages/SoundFMOD`); no FMOD DLL ships beside
  the exe. How audio reaches the host (DirectSound/WinMM or a new bridge) is still to be confirmed.
- **PhysX/APEX set.** `NxCooking`, `PhysXExtensions`, `APEX_release` and siblings are imported directly;
  the lift set vs. keep-binary decision is pending (`tools/rebase_dlls.py` reports their bases).
- **wxWidgets linkage.** The exe imports thousands of `wxmsw28u_*` functions; what it uses them for at
  runtime is pending.
- **Launcher art.** The title backdrop reuses the splash until Asylum's Frontend packages are identified
  (`tools/launcher_art.py`).

## Requirements

- Windows 10 or 11 (x64) with the Steam version of Batman: Arkham Asylum GOTY installed.
- [Steamless](https://github.com/atom0s/Steamless) in case your copy of `ShippingPC-BmGame.exe` is still
  SteamStub-packed (see `docs/ANALYSIS.md` for how to tell).
- The Microsoft Visual C++ 2005 SP1 runtime (x86) (`msvcr80.dll`, `msvcp80.dll` in WinSxS; their hashes
  are pinned in `config/modules.json` once `tools/make_config.py` runs). The recompiler reads them there.
- Python 3.12 or newer with the packages of `requirements.txt`.
- Android SDK with build-tools 36.0.0, platform android-37.0, CMake and NDK 27.2.12479018; a JDK 17 or newer.
- Git, and the [Vulkan SDK](https://vulkan.lunarg.com/) for `glslangValidator` (shader compiler for DXVK).

## Configure

The tools find the game through Steam's library folders, the VC++ runtime in WinSxS, the SDK through
`ANDROID_SDK_ROOT` and the JDK through `JAVA_HOME`. When something lives elsewhere, copy `local.example.json`
to `local.json` (gitignored) and set it there, or use the environment variables named in `tools/local_paths.py`.

```powershell
python -m pip install -r requirements.txt
$env:ANDROID_SDK_ROOT = Join-Path $env:LOCALAPPDATA "Android\Sdk"
$env:JAVA_HOME = "C:\Path\To\JDK"
```

## Build the APK

1. **Analyse the game's code once** (about an hour for the 37 MB exe): see [docs/ANALYSIS.md](docs/ANALYSIS.md).
   It writes `game_pc/` and `analysis/`, both derived from your copy of the game and gitignored.
2. **Lift and build:**

   ```powershell
   python tools/make_config.py      # config/modules.json and config/inputs.json (fills the TBD hashes)
   python tools/make_catalogs.py    # config/<module>.functions.json from analysis/
   python tools/lift_asylum.py      # generated/: C for ShippingPC-BmGame.exe and the CRT
   python tools/port_steam.py       # android/game/steam.c: the fake Steam (AppID 35140)
   python ext/android-port-build/tools/build_apk.py         # build/apk/asylum.apk (builds build/android/libasylum.so first)
   ```

   `lift_asylum.py --module <name>` lifts one module again, `--function 0x...` single functions.

The native libraries the APK bundles are built from upstream sources; the repository holds no prebuilt
binaries. `ext/android-port-build/tools/build_android.py` (run by `build_apk.py`) first runs
`ext/android-port-native-libs/tools/fetch_sources.py`, which downloads the pinned sources
(`ext/android-port-native-libs/dependencies-sources.json`: Mesa, DXVK, OpenAL Soft, Oboe) into
`ext/android-port-native-libs/build/src/` and the host tools (meson, mako, win_flex_bison) into
`ext/android-port-native-libs/build/host-tools/`. The first build downloads a few hundred MB and compiles
Mesa, which adds about 15 minutes; later builds reuse both.

The app icon and the launcher's splash are composed at build time from the installed game
(`tools/launcher_art.py` + `tools/game_build.py`), so the repository holds none of the game's art.

`build_apk.py` signs with a local debug key (`build/android/debug.keystore`) unless a release key is
configured (see below). An APK installs as an update only over one signed with the same key.

## Releases and updates

The launcher checks this repository's GitHub releases for a newer version (at most every 6 hours, and on
**Check for updates**). It reads `update.json` from the latest release, shows the new version with its notes,
and opens the APK's link in the browser; the player installs it from there.

To publish a release:

1. **Tag the version**: `git tag v0.1.0-dev` (MAJOR.MINOR[.PATCH], optionally `-dev`, `-alpha`, `-beta` or
   `-rc` with a digit). `build_apk.py` takes the version from a `v*` tag on the checked-out commit (or
   `--version`), and derives the versionCode from it, so every later version installs over an earlier one.
2. **Build with the release key**. Updates install only over an APK signed with the same key, so every
   release must use the same keystore; keep it, and its password, outside the repository:

   ```powershell
   $env:PORT_KEYSTORE = "keys\asylum-release.jks"                     # or "keystore" in local.json
   $env:PORT_KEY_ALIAS = "release"                                    # or "key_alias" in local.json
   $env:PORT_KEYSTORE_PASSWORD_FILE = "keys\asylum-release.password"  # or "keystore_password_file";
   python ext/android-port-build/tools/build_apk.py                    # or PORT_KEYSTORE_PASSWORD
   ```

   `keys/` is gitignored; back the keystore and its password up elsewhere too.

   A new keystore: `keytool -genkeypair -keystore asylum-release.jks -alias release -keyalg RSA -keysize 4096
   -validity 10000`. Losing it means no further updates for existing installs.
3. **Publish a GitHub release** for the tag with the APK attached, not marked as a pre-release (pre-releases
   are not offered to players).

## Install and supply the game

1. Install the APK (Android 11+, arm64-v8a): `adb install -r --no-incremental build/apk/asylum.apk`.
   (Incremental installs leave copies of earlier versions behind on some devices until a reboot.)
2. Copy the `BmGame` and `Engine` folders of the Steam installation to the device, for example to
   `/sdcard/BatmanAsylum/game`, or pack them into a ZIP. In the launcher choose **Folder…** or **ZIP
   archive…** on the **Game** page.
3. **Play**. The game's settings, saves and logs are in
   `Android/data/com.asylumrecomp.port/files/userdata` (`asylum.log`; an empty `verbose` file there turns
   on the host's verbose log).

## Checks

```powershell
python -m unittest tests.test_port_config
python ext/android-port-launcher/tests/run_tests.py   # the launcher base
python ext/android-win32-d3d9-host/tools/check_host_generic.py --dir ext/android-port-native-libs/dxvk --word asylum --word bmgame   # the host and the DXVK bridge name no game
```

## Repository layout

| Path | Contents |
| --- | --- |
| `ext/android-win32-d3d9-host` | The Win32 / Direct3D 9 host, its runtime headers, tests and tools: a shared repository held here as a git subtree (its own README says how to update it) |
| `android/game` | What the host needs to know about Arkham Asylum: `port_game.h` (paths, executable, log names, Java package, Steam app id), tables and hooks (`game.c`), the wraps of game functions (`build.json`) and the generated PE tables |
| `ext/android-win32-d3d9-host/runtime` | Runtime headers of the recompiled code |
| `ext/x86-recomp-lifter` | The x86-to-C lift on pcrecomp and the whole-program passes over the lifted code (call protocol, x87 locals, coverage): a shared repository held here as a git subtree |
| `ext/android-port-native-libs` | DXVK with the Android WSI and the port's bridge, Mesa Turnip, vkd3d-shader and OpenAL Soft, built from pinned sources: a shared repository held here as a git subtree |
| `android/steam` | The fake Steam the game talks to (generated by `tools/gen_steam.py`, answers by hand) |
| `android/app` | The game activity, touch controls and settings in Java; manifest and icons |
| `ext/android-port-launcher` | The launcher, from phys-winner's launcher base: a shared repository held here as a git subtree |
| `ext/android-port-app` | Shared Java of the game activity (crash journal, game files in a folder or ZIP, FPS overlay, system info): a shared repository held here as a git subtree |
| `ext/android-port-build` | The native and APK builders, PE tables, profiling and device tools: a shared repository held here as a git subtree |
| `android/port.json` | The launcher's description of the port |
| `config` | The pinned original inputs and the recompiler's module list |
| `docs` | How to analyse the game's code |
| `tools` | This game's tools: analysis helpers, the lift driver (`lift_asylum.py`), the APK build hook (`game_build.py`), launcher art, Steam generators |
| `tests` | This game's host and device tests |
| `CLAUDE.md`, `.claude/settings.json` | Notes for AI agents, and the settings that enable the android-port-devkit plugin |

## License and credits

The port is licensed under the GNU General Public License, version 3 or (at your option) any later version;
see `LICENSE`. It is modelled on the Batman: Arkham City Android port, and through it on
[phys-winner](https://github.com/phys-winner)'s
[Unreal Tournament 3 port](https://github.com/phys-winner/pc_decomp_ut3) (GPL-3.0). Third-party components
keep their own licenses, listed with their notices in `THIRD_PARTY_NOTICES.md`.
