# Function analysis of the game's executables

The lift (`tools/lift_asylum.py`) needs to know where the functions of each x86 image start. That knowledge
comes from a one-time analysis of your own copy of the game, written to `analysis/` (and `game_pc/` for the
inputs it needs). Both folders are derived from the game and stay out of the repository.

Tools: the pcrecomp copy in `ext/x86-recomp-lifter/reference/pcrecomp/tools` (MIT), Python with `requirements.txt`.
Paths below are relative to the repository root; `T=ext/x86-recomp-lifter/reference/pcrecomp/tools`.

Observed about ShippingPC-BmGame.exe (GOTY SteamRip, 2013 re-release): PE32 i386, `Machine 0x14c`,
`ImageBase 0x400000`, entry RVA `0x163826f` (VA `0x1a3826f`), `SizeOfImage 0x26b3000`, 5 sections
(`.text`, `.rdata`, `.data`, `.rsrc`, `.reloc`), linker 8.0 (VS2005). It carries an export table (Scaleform
GFx symbols), delay imports (`nvtt.dll`, `PhysXLoader.dll`), a bound-import directory and a certificate:
the sections that SteamStub adds are present, so treat the copy as packed until proven otherwise. Confirm
before trusting it:

```powershell
python -c "import pefile; pe=pefile.PE('ShippingPC-BmGame.exe'); pe.parse_data_directories(); print([(e.name, hex(e.VirtualAddress), e.Size) for e in pe.OPTIONAL_HEADER.DATA_DIRECTORY])"
```

If a `.bind` section shows up, or the import table is stub-like (a handful of `KERNEL32` imports instead of
the game's ~40 DLLs), the copy is still SteamStub-packed: unpack your own copy with
[Steamless](https://github.com/atom0s/Steamless) and save the result as `game_pc/ShippingPC-BmGame.unpacked.exe`
(or point `ASYLUM_UNPACKED_EXE` / `unpacked_exe` in `local.json` at it). A leftover `SECURITY` certificate
(Authenticode) alone does NOT mean packed: the verified SteamRIP copy carries one and still decodes to valid
CRT startup code at its entry point with a complete import table, i.e. it is already unpacked.

## 1. Inputs

- **ShippingPC-BmGame.exe, unpacked** (see above): `game_pc/ShippingPC-BmGame.unpacked.exe`.
- **The VC++ 2005 runtime** (`msvcr80.dll`, `msvcp80.dll`) is read from WinSxS (`VC80_CRT_DIR`), not from
  the game's `Binaries/` (which only carries the older `msvcr71.dll`).
- **No game DLL is lifted yet.** The exe imports `NxCooking.dll`, `PhysXExtensions.dll`, `APEX_release.dll`,
  `binkw32.dll` and `libresample.dll` directly, delay-loads `nvtt.dll` and `PhysXLoader.dll`, and links the
  `wxmsw28u_*` editor libraries. `python tools/rebase_dlls.py` reports their preferred bases; analysis
  decides which join the lift (config/modules.json), and then they are appended to `tools/make_config.py`.

## 2. ShippingPC-BmGame.exe

```powershell
$E = "game_pc/ShippingPC-BmGame.unpacked.exe"
python $T/pe/pe_analyze.py $E --json analysis/pe_analysis.json
python $T/cpp/rtti.py $E -o analysis/rtti.json
python $T/cpp/vtable_scan.py $E -o analysis/vtables.json
python $T/disasm/disasm32.py $E -o analysis/functions.json > analysis/disasm32.log
python ext/x86-recomp-lifter/tools/augment_catalog.py $E analysis/functions.json analysis/vtables.json -o analysis/functions_aug.json
python ext/x86-recomp-lifter/tools/gap_seeds.py $E analysis/functions_aug.json -o analysis/seeds_gaps.json
```

`disasm32.py` takes on the order of an hour on one core for a 37 MB image. `augment_catalog.py` adds
vtable slot targets that look like real function starts; `gap_seeds.py` seeds function starts in code no
scan reached (int3/nop padding followed by decodable code).

Any other `analysis/seeds_*.json` (a JSON list of addresses) is passed to the lift as extra starts too.
Starts the analysis misses show up at run time as unresolved dispatch targets in `userdata/asylum.log`;
add them to a seeds file and lift again.

The UE3 build is Rocksteady's fork ("Amadeus", `BmGame.u` ~58 MB, cooked `BmGame/CookedPC`, package
signature `0x9E2A83C1`, changelist ~198408). `BmGame.u`/`Core.u`/`Engine.u` are data for the object reader
(`android/game`, modeled on the City port's `ac_objects.c`) once the port boots, not lift inputs.

## 3. The CRT DLLs

```powershell
foreach ($n in "msvcr80", "msvcp80") {
    $dll = "<vc80 folder>/$n.dll"
    python $T/pe/pe_analyze.py $dll --json analysis/crt/${n}_pe.json
    python $T/disasm/disasm32.py $dll -o analysis/crt/${n}_functions.json > analysis/crt/${n}_disasm32.log
}
```

## 4. Catalogs for the lift

```powershell
python tools/make_config.py      # config/modules.json and config/inputs.json (fills the TBD hashes; only after a game update)
python tools/make_catalogs.py    # config/<module>.functions.json from analysis/
python tools/lift_asylum.py      # generated/: the C the APK build compiles
```

The tracked `config/*.json` hold the hashes of the GOTY Steam release the port is made with, and
`lift_asylum.py` refuses files that differ (and refuses `TBD` placeholders outright, telling to run
`make_config.py`). `make_config.py` records the hashes of the files it finds, so run it
only on purpose (a game update), and expect the lift to differ from the one the port was tested with.

## 5. Open questions for this game (not yet analyzed)

- **Bink video** (`binkw32.dll`, `BmGame/Movies/*.bik`): the host plays movies through its own paths;
  confirm how the exe reaches Bink and what shim or lift it needs.
- **Audio** (`[Engine.Engine] AudioDevice=FMODAudio.FMODAudioDevice`, `BmGame/CookedPC/Packages/SoundFMOD`):
  no FMOD DLL ships beside the exe. Find how audio reaches the host (DirectSound/WinMM like City's Wwise,
  or a new bridge).
- **PhysX/APEX set**: `NxCooking` + `PhysXExtensions` + `APEX_release` (+ `APEX_Destructible`, `APEX_Particles`,
  `APEX_RRB`, `cudart32_30_9`, `RRB`) — lift set vs. keep-binary, preferred-base collisions (see
  `tools/rebase_dlls.py`).
- **wxWidgets linkage**: the exe imports thousands of `wxmsw28u_*` functions and those DLLs ship in
  `Binaries/`. Find what the game uses them for at runtime (editor leftovers vs. live UI).
- **First start without settings**: confirm whether Asylum seeds `UserEngine.ini` and quits after a
  one-time step like City did (the Java layer currently carries City's seed and quirks unverified).
- **Title backdrop**: `tools/launcher_art.py` reuses the splash until Asylum's Frontend package contents
  and texture names are identified.
