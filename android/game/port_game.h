/* What the generic host (ext/android-win32-d3d9-host/host) needs to know about the game it runs: Batman: Arkham Asylum GOTY (Steam, AppID 35140).
 *
 * Every port supplies this header and the definitions it declares (the C files of android/game). The host includes it as
 * "port_game.h"; nothing in ext/android-win32-d3d9-host/host names the game, its paths or its code addresses. */
#ifndef PORT_GAME_H
#define PORT_GAME_H
#include <stddef.h>
#include <stdint.h>

/* ------------------------------------------------------------ identity */
#define PORT_GAME_NAME "Batman: Arkham Asylum"
/* Android log tag (logcat) and the files the host writes into userdata. */
#define PORT_LOG_TAG "Asylum"
#define PORT_LOG_FILE "asylum.log"
#define PORT_CRASH_FILE "asylum-crash.txt"
/* The Java package of the game's activity (android/app), for JNI names and FindClass. */
#define PORT_JAVA_PACKAGE "com/asylumrecomp/port"
#define PORT_JNI(cls, method) Java_com_asylumrecomp_port_##cls##_##method

/* ------------------------------------------------------- guest layout */
/* The installation directory as the guest sees it, the executable's folder below it and its name.
 * Unlike Arkham City (Binaries/Win32/BatmanAC.exe), Asylum ships ShippingPC-BmGame.exe directly in Binaries/. */
#define PORT_GAME_ROOT "C:\\Games\\Asylum"
#define PORT_GAME_BIN "Binaries"
#define PORT_GAME_EXE "ShippingPC-BmGame.exe"
#define PORT_GAME_EXE_PATH PORT_GAME_ROOT "\\" PORT_GAME_BIN "\\" PORT_GAME_EXE
/* The arguments after the executable when nothing else gives a command line (the launcher builds its own,
 * android_main.c). TODO: confirm whether Asylum wants a flag (City used -forcelogflush); empty boots the frontend. */
#define PORT_GAME_ARGS ""
/* The game's data and userdata when no launcher passes folders (the command-line build). */
#define PORT_GAME_STORAGE "/sdcard/BatmanAsylum"

/* ---------------------------------------------------------- platform */
#define PORT_STEAM_APP_ID 35140u   /* Batman: Arkham Asylum GOTY */
/* Stack of guest threads: lifted bodies and their recursion need room. */
#define PORT_HOST_STACK_SIZE (256u << 20)
/* Turnip renders in sysmem unless the player's turnip-flags.txt says "gmem": kept at 1 from the Arkham City
 * port (same UE3 family; a GMEM submission hung on Adreno 650 there). TODO: re-evaluate on Asylum's maps. */
#define PORT_TURNIP_SYSMEM 1

/* ------------------------------------------------------------- tables */
/* System DLLs the host answers itself besides its own list (pe.c): no file is looked for. */
extern const char *const port_game_pseudo_dlls[];
extern const size_t port_game_pseudo_dll_count;

/* An import of one DLL that another lifted or host DLL answers (pe.c find_by_name). */
typedef struct { const char *from, *to; } port_dll_alias;
extern const port_dll_alias port_game_dll_aliases[];
extern const size_t port_game_dll_alias_count;

/* Registry values the guest reads (system.c), and the keys that exist without values. */
typedef struct { const char *key, *name; uint32_t type, dword; } port_reg_value;
extern const port_reg_value port_game_registry[];
extern const size_t port_game_registry_count;
extern const char *const port_game_registry_keys[];
extern const size_t port_game_registry_key_count;

/* Lines of the installation's UTF-16 text files (with a BOM) the port serves changed, from the overlay
 * (files.c void_files_port_texts): "key=" lines of `path` (below PORT_GAME_ROOT, '\\' separated) get `text`
 * (UTF-8, BMP only). Entries of one file are adjacent. */
typedef struct { const char *path, *key, *text; } port_text;
extern const port_text port_game_texts[];
extern const size_t port_game_text_count;

/* -------------------------------------------------------------- hooks */
/* The game thread, once a frame (XInputGetState of controller 0). */
void port_game_frame(void);
/* PORT_STATE_* bits from any thread; PORT_STATE_UNKNOWN before the game can tell. The touch pad shows in
 * PORT_STATE_GAMEPLAY. States are refined during analysis (android/game/game.c). */
enum {
    PORT_STATE_UNKNOWN = -1,
    PORT_STATE_GAMEPLAY = 1, PORT_STATE_PROMPT = 2, PORT_STATE_NO_PLAYER = 4, PORT_STATE_MOVIE = 8,
    PORT_STATE_CINEMATIC = 16, PORT_STATE_MENU = 32, PORT_STATE_PAUSED = 64, PORT_STATE_MINIGAME = 128,
};
int port_game_state(void);
/* Whether CreateFile of an existing file (leaf name) reports it missing, e.g. intro movies. */
int port_game_hidden_file(const char *leaf);

#endif
