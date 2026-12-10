# Batman: Arkham Asylum Android port: notes for agents

A native Android ARM64 port of Batman: Arkham Asylum GOTY (Steam PC build, AppID 35140): the 32-bit x86
executable and its CRT are statically recompiled to C, compiled for ARM64 with a Win32 / Direct3D 9 host,
and rendered through DXVK on a bundled Mesa Turnip driver. Modelled on the Arkham City Android port, which
is playable; this one is at the scaffold stage (analysis not run, lift not run). Start with [readme.md](readme.md),
then the architecture and pitfalls shared by every port in
[android-port-devkit](https://github.com/Plastiquewind/android-port-devkit), and the game-specific notes at the end of
this file. Read its `docs/ARCHITECTURE.md` and `docs/PITFALLS.md` from a clone next to this repository
(`../android-port-devkit/docs/`), or on GitHub where there is none.

`NOTES.md` at the repository root (untracked, private) is the running log of findings: read it before starting, and
add a dated entry for anything learned that the code and git history do not record.

## Layout in one breath

`android/game` is the game layer (`port_game.h`, `game.c`, wraps, `build.json`), `android/app` the game's Java,
`android/port.json` the launcher spec, `config/` the pinned inputs, `tools/` this game's tools (`lift_asylum.py`,
`make_catalogs.py`, `game_build.py`, `launcher_art.py`, Steam generators), `tests/` this game's tests. `ext/` holds
the shared repositories as git subtrees, each with its own `CLAUDE.md`:

| Folder | Repository |
| --- | --- |
| `ext/android-win32-d3d9-host` | Plastiquewind/android-win32-d3d9-host |
| `ext/android-port-native-libs` | Plastiquewind/android-port-native-libs |
| `ext/x86-recomp-lifter` | Plastiquewind/x86-recomp-lifter (pcrecomp fork: Plastiquewind/pcrecomp, branch android-port-fixes) |
| `ext/android-port-launcher` | Plastiquewind/android-port-launcher |
| `ext/android-port-app` | Plastiquewind/android-port-app |
| `ext/android-port-build` | Plastiquewind/android-port-build |

The android-port-devkit plugin has procedures for this work: `device-loop`, `triage-crash`, `relift-function`,
`implement-win32-api`, `perf-profile`, `release`, `analyze-and-lift`, `new-port`. `.claude/settings.json` enables it
for this repository, so Claude Code offers to install it on the first session here; by hand it is
`/plugin marketplace add Plastiquewind/android-port-devkit` and `/plugin install android-port-devkit@android-port-devkit`.

## Build

```powershell
python tools/make_config.py                           # fills the TBD CRT hashes (Windows, game + WinSxS present)
python tools/make_catalogs.py                         # after a new analysis only
python tools/lift_asylum.py [--module <name>] [--function 0x...]
python ext/android-port-build/tools/make_pe_tables.py # after any lift
python ext/android-port-build/tools/build_apk.py      # build/apk/asylum.apk, build/android/libasylum.so
```

A full build takes about 15 minutes and a host-only change a minute or two; run long builds in the background. The
first build on a machine also fetches and compiles the native libraries (about 15 more minutes). The analysis inputs
and `generated/` come from the user's own game files (`docs/ANALYSIS.md`); they never go into git.

## Test

```powershell
python -m unittest tests.test_port_config
python ext/android-port-launcher/tests/run_tests.py
python ext/android-win32-d3d9-host/tools/check_host_generic.py --dir ext/android-port-native-libs/dxvk --word asylum --word bmgame
```

Each shared repository's README lists its own tests. Device tests take the serial from `PORT_TEST_ANDROID`.

## Device

Package `com.asylumrecomp.port`; userdata in `/sdcard/Android/data/com.asylumrecomp.port/files/userdata` (log
`asylum.log`, crash journal `asylum-crash.txt`, logcat tag `Asylum`); game data in `/sdcard/BatmanAsylum/game`.
No test device is assigned to this port yet.

- `adb shell df -h /data` before every install; stop when space is short.
- `adb install -r --no-incremental build/apk/asylum.apk`. Never uninstall and never lower the versionCode: both
  delete the user's saves and configuration.
- Start through the launcher (`am start -n com.asylumrecomp.port/com.asylumrecomp.port.launcher.LauncherActivity`).
- Do not delete or change anything on the device beyond the install without asking, and remove diagnosis files you
  leave in userdata.

## Rules

- **Names are the user's call.** Ask before naming a new repository, package, tag or release, and before creating or
  publishing anything on GitHub. Commit locally; push only when asked.
- **Shared repositories stay game-neutral.** Code, comments, tests and docs under `ext/` must not name this game or
  other ports (Arkham Asylum, Arkham City, Batman, UT3, Heroes V, The Void, Frostpunk, ...) except the existing credits in READMEs and
  `THIRD_PARTY_NOTICES.md`. Asylum-specific code goes into `android/game`, `android/app`, `tools/` or `tests/` here.
- **Subtree workflow.** A change to a shared repository is its own commit touching only `ext/<name>/`. This
  repository pulls without `--squash`:
  `git subtree pull --prefix ext/<name> https://github.com/Plastiquewind/<name>.git main`. Pushing such a change
  upstream (`git subtree push --prefix ext/<name> <url> <branch>`) is the user's decision.
- **`generated/` is output.** Fix the lifter, the inputs or the game layer, then lift again; never edit lifted C.
- **`.gitignore` is an allowlist.** New top-level files and new file types under `android/`, `tools/` or `tests/` are
  ignored until listed. Check `git status` after adding files.
- **No game content in git**: no executables, DLLs, assets, analysis output or lifted C, and no keys (`keys/`,
  `local.json`).
- Documentation in plain English prose.

## Arkham Asylum specifics

- **Layout differs from City.** The exe is `Binaries/ShippingPC-BmGame.exe` (no `Binaries/Win32/`), cooked data
  is `BmGame/CookedPC/` (no `CookedPCConsole/`), CRT is VS2005 (`msvcr80/msvcp80` from WinSxS `vc80`, not VC9).
- **Scaffold stage.** Only the exe hash is pinned (`config/modules.json`); the CRT rows are `TBD` until
  `make_config.py` runs on Windows. `wraps` is empty, the state probe returns `PORT_STATE_UNKNOWN`, and the
  Java config/seed is carried over from City unverified (see TODOs in `AsylumConfig.java`).
- **Open analysis items** (`docs/ANALYSIS.md` §5): Bink video, FMOD audio path, PhysX/APEX lift set,
  wxWidgets linkage, first-start seeding, title backdrop.
- **Spanish mod.** The Latin-dub mod replaces only ESN data/TFC, never the exe; treat it as game data. The
  launcher offers the six languages the game ships (`INT/FRA/DEU/ITA/ESN/RUS`).
- **Turnip sysmem is inherited, not proven.** `PORT_TURNIP_SYSMEM 1` comes from City's Adreno 650 GMEM hang;
  re-evaluate on Asylum's maps once the port boots.
