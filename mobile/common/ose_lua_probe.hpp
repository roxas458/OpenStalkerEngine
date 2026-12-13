#pragma once
extern "C" { struct lua_State; }
namespace ose::scripting {
// Exercises a caller-owned LuaJIT state with trusted, embedded fixtures only.
// Restores the Lua stack. If interpreter_only is true, the engine must already
// be disabled; no game scripts or external libraries are loaded here.
bool verify_lua51(lua_State* state, bool interpreter_only) noexcept;
}
