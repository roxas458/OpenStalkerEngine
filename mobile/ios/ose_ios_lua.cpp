#include "ose_ios_lua.hpp"
#include "ose_lua_probe.hpp"
extern "C" {
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>
#include <luajit.h>
}
namespace ose::scripting {
bool verify_ios_interpreter() noexcept {
    lua_State* state = luaL_newstate();
    if (!state) return false;
    luaL_openlibs(state);
    // The supplied static library must have been built with LUAJIT_DISABLE_JIT.
    // LuaJIT builds without a compiler may return zero for this mode change.
    // Verify the actual status in Lua instead of trusting the return code.
    luaJIT_setmode(state, 0, LUAJIT_MODE_ENGINE | LUAJIT_MODE_OFF);
    const bool result = verify_lua51(state, true);
    lua_close(state);
    return result;
}
}
