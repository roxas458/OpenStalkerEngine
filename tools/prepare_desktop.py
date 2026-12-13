"""Apply OSE's audited gameplay corrections to the pinned desktop baseline."""
import argparse
import subprocess
from engine_sources import verify, by_id
from prepare_android import atomic_write, normalize

PATCHES = {
    "src/xrScriptEngine/script_engine.cpp": [
        ("    string_path gamedataPath;\n    string_path packagePath;\n\n    FS.update_path(gamedataPath, \"$game_data$\", \"?.script;\");\n    xr_sprintf(packagePath, \"package.path = package.path .. [[%s]]\", gamedataPath);\n\n    luaL_dostring(L, packagePath);", "    string_path gamedataPath;\n    FS.update_path(gamedataPath, \"$game_data$\", \"?.script\");\n    const int stackTop = lua_gettop(L);\n    lua_getglobal(L, \"package\");\n    if (lua_istable(L, -1))\n    {\n        lua_getfield(L, -1, \"path\");\n        if (lua_type(L, -1) == LUA_TSTRING)\n        {\n            lua_pushliteral(L, \";\");\n            lua_pushstring(L, gamedataPath);\n            lua_concat(L, 3);\n            lua_setfield(L, -2, \"path\");\n        }\n    }\n    lua_settop(L, stackTop);"),
    ],
    "src/xrGame/alife_simulator.cpp": [
        ("    const bool isNewGame = xr_strcmp(p.m_new_or_load, \"new\") != -1;", "    const bool isNewGame = xr_strcmp(p.m_new_or_load, \"new\") == 0;"),
    ],
}

def transform(path, original):
    text = original.decode("utf-8")
    for anchor, replacement in PATCHES[path]:
        if text.count(anchor) != 1:
            raise RuntimeError(f"Unexpected desktop source anchor: {path}")
        text = text.replace(anchor, replacement, 1)
    return text.encode("utf-8")

def prepare(check_only=False):
    root = verify(by_id("openxray"))
    pending = []
    for path in PATCHES:
        target = root / path
        original = normalize(subprocess.check_output(["git", "-C", str(root), "show", "HEAD:" + path]))
        raw = target.read_bytes()
        current = normalize(raw)
        expected = transform(path, original)
        if current == expected:
            continue
        if current != original:
            raise RuntimeError(f"Refusing unrelated desktop edits: {path}")
        pending.append((target, expected.replace(b"\n", b"\r\n") if b"\r\n" in raw else expected))
    if not check_only:
        for path, data in pending:
            atomic_write(path, data)
    print(f"OSE desktop overlay: {len(pending)} file(s) {'would change' if check_only else 'updated'}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    prepare(parser.parse_args().check)
