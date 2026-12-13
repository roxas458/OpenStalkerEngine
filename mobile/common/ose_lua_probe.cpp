#include "ose_lua_probe.hpp"
extern "C" {
#include <lua.h>
#include <lauxlib.h>
#include <luajit.h>
}
namespace ose::scripting {
namespace {
struct StackRestore {
    lua_State* state;
    int top;
    ~StackRestore() { lua_settop(state, top); }
};
}
bool verify_lua51(lua_State* state, bool interpreter_only) noexcept {
    if (!state) return false;
    StackRestore restore{state, lua_gettop(state)};
    // Use the Lua 5.1 language and API actually required by X-Ray bindings.
    static constexpr char fixture[] =
        "local env = setmetatable({value=21}, {__index=_G}); "
        "local f = setfenv(function() return value*2 end, env); "
        "local co = coroutine.create(function() coroutine.yield(f()); return 7 end); "
        "local a,b = coroutine.resume(co); local c,d = coroutine.resume(co); "
        "local ok = pcall(function() error('ose fixture') end); "
        "return a and b==42 and c and d==7 and not ok";
    if (luaL_loadbuffer(state, fixture, sizeof(fixture)-1, "@ose_lua51_fixture") != 0 ||
        lua_pcall(state, 0, 1, 0) != 0 || !lua_isboolean(state,-1) ||
        !lua_toboolean(state,-1)) return false;
    lua_pop(state,1);
    if (!interpreter_only) return true;
    static constexpr char status[] = "return type(jit)=='table' and jit.status()==false";
    if (luaL_loadbuffer(state,status,sizeof(status)-1,"@ose_jit_status") != 0 ||
        lua_pcall(state,0,1,0) != 0) return false;
    return lua_isboolean(state,-1) && lua_toboolean(state,-1);
}
}
