/* Shader pairs the GLES renderer links while a map loads (d3d9_shader.c, "program prelinking").
 * Each entry: FNV-1a 64 of the vertex and of the pixel shader bytecode as the game creates them,
 * then (D3DCOLOR input mask << 8) | alpha-test variant. Hashes only, no shader code: the programs
 * are translated from the player's own game data. Collected on device play; regenerate with
 * ext/android-port-build/tools/shader_pairs.py from a userdata/ShaderCache/pairs.txt. */
#include <stdint.h>

const uint64_t d3d_shipped_pairs[][3] = {
};
const uint32_t d3d_shipped_pair_count = 0;
