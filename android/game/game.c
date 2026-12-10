/* Batman: Arkham Asylum's answers to the generic host (port_game.h): its tables and hooks.
 *
 * ShippingPC-BmGame.exe (PE32 i386, base 0x400000, Steam AppID 35140) imports: d3d9.dll
 * (Direct3DCreate9), DINPUT8.dll, XINPUT1_3.dll, d3dx9_43.dll, WINMM, KERNEL32, USER32, GDI32, ole32,
 * OLEAUT32, ADVAPI32, SHELL32, steam_api.dll, MSVCR80.dll and MSVCP80.dll (VS2005 CRT: the lifted modules
 * of config/modules.json), plus the game's own DLLs: NxCooking.dll, PhysXExtensions.dll, APEX_release.dll,
 * binkw32.dll (Bink video) and libresample.dll. nvtt.dll and PhysXLoader.dll arrive via delay imports.
 * Steam is answered by the host (android/game/steam.c, made by tools/port_steam.py), D3DX by the host's
 * pseudo DLL; the CRT DLLs are lifted.
 *
 * Open work items (see readme.md): Bink video playback (.bik movies), FMOD audio (AudioDevice=FMODAudio;
 * no FMOD DLL ships beside the exe, so it may be statically linked and reaching the host through
 * DirectSound/WinMM, to confirm), the PhysX/APEX set (lift vs. keep-binary, decided in analysis), and the
 * wxWidgets imports (the exe links wxmsw28u_* editor libraries; what it uses them for at runtime).
 */
#include <string.h>
#include <strings.h>
#include <stdlib.h>
#include "port_game.h"

/* ---------------------------------------------------------- DLLs (pe.c) */
/* System DLLs the host answers itself besides its own list (pe.c): no file is looked for. */
const char *const port_game_pseudo_dlls[] = {
    "steam_api.dll", "d3dx9_43.dll",
};
const size_t port_game_pseudo_dll_count = sizeof port_game_pseudo_dlls / sizeof port_game_pseudo_dlls[0];

/* No aliases yet: the exe imports MSVCR80/MSVCP80, which are the lifted modules themselves. Aliases are
 * added here if the analysis finds the game (or a delay-loaded library) importing another CRT name
 * (e.g. the PhysX/APEX set, which on City's newer PhysX imported the VC80 CRT). */
const port_dll_alias port_game_dll_aliases[] = {
};
const size_t port_game_dll_alias_count = sizeof port_game_dll_aliases / sizeof port_game_dll_aliases[0];

/* ---------------------------------------------------- registry (system.c) */
/* No game-specific registry answers are known yet; refined during analysis. */
const port_reg_value port_game_registry[] = {
};
const size_t port_game_registry_count = sizeof port_game_registry / sizeof port_game_registry[0];
const char *const port_game_registry_keys[] = {
};
const size_t port_game_registry_key_count = sizeof port_game_registry_keys / sizeof port_game_registry_keys[0];

/* ------------------------------------------------------------ files.c */
/* The startup logo movies (BmGame/Movies/*.bik: nvidia, utlogo, Legal). With PORT_SKIP_INTRO set (and not
 * "0"/"false") they are reported missing, so the game passes them over; without it they play. TODO: confirm
 * during analysis which .bik files are pure logos and whether any are load-bearing. */
int port_game_hidden_file(const char *leaf)
{
    const char *dot = strrchr(leaf, '.');
    if (!dot || strcasecmp(dot, ".bik"))
        return 0;
    const char *value = getenv("PORT_SKIP_INTRO");
    return !value || !*value || (strcmp(value, "0") && strcmp(value, "false"));
}

/* No port text overrides yet; refined during analysis. */
const port_text port_game_texts[] = {
};
const size_t port_game_text_count = sizeof port_game_texts / sizeof port_game_texts[0];

/* -------------------------------------------------------------- hooks */
/* Frame and state probes are refined during analysis (per-frame game addresses are not known yet). */
void port_game_frame(void)
{
}

int port_game_state(void) { return PORT_STATE_UNKNOWN; }
