"""Apply a small, revision-checked local overlay to the real Android engine.

No upstream code is vendored into the OSE parent. Refuse unrelated local edits;
reapplying an identical overlay is safe. Run only on an initialized checkout.
"""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engines" / "openxrdroid16"
PIN = "f5d6b2b215e44dcbfa9d17fbb73e87fbd1828925"
NATIVE = "android/app/src/main/cpp/"
PATCHES = {
    NATIVE + "AndroidVulkanRenderDevice.cpp": [
        ("float MaximumTransformScale(const Fmatrix& transform)\n", "void OSECopyWorldRotation(const Fmatrix& transform, float (&rotation)[9])\n{\n    rotation[0] = transform._11;\n    rotation[1] = transform._12;\n    rotation[2] = transform._13;\n    rotation[3] = transform._21;\n    rotation[4] = transform._22;\n    rotation[5] = transform._23;\n    rotation[6] = transform._31;\n    rotation[7] = transform._32;\n    rotation[8] = transform._33;\n}\n\nfloat MaximumTransformScale(const Fmatrix& transform)\n"),
        ("                levelDraws.push_back(draw);", "                OSECopyWorldRotation(draw.transform, draw.worldRotation);\n                levelDraws.push_back(draw);"),
        ("        dynamicDraws.push_back(draw);", "        OSECopyWorldRotation(transform, draw.worldRotation);\n        dynamicDraws.push_back(draw);"),
        ("                draw.vertexOffset, &worldViewProjection._11, draw.texture,", "                draw.vertexOffset, &worldViewProjection._11, draw.worldRotation, draw.texture,"),
        ("                &Device.mFullTransform._11, model.texture, 0, 0, 0, 1.f, 8u | 16u);", "                &Device.mFullTransform._11, nullptr, model.texture, 0, 0, 0, 1.f, 8u | 16u);"),
        ("            draw.worldViewProjection, draw.texture, 0, 0, 0, 1.f,", "            draw.worldViewProjection, draw.worldRotation, draw.texture, 0, 0, 0, 1.f,"),
    ],
    "android/app/build.gradle": [
        ("applicationId 'org.openxray.android'", "applicationId 'org.openstalkerengine.android'"),
        ("versionCode 8", "versionCode 1000001"),
        ("versionName '0.8.0-alpha.1'", "versionName '1.0.0-alpha.1'"),
    ],
    "android/app/src/main/res/values/strings.xml": [
        ("<string name=\"app_name\">OpenXRdroid16</string>", "<string name=\"app_name\">OpenStalkerEngine</string>"),
        ("<string name=\"launcher_title\">OpenXRdroid16</string>", "<string name=\"launcher_title\">OpenStalkerEngine</string>"),
        ("<string name=\"launcher_description\">Version: 0.8.0 alpha -- SoC/Clear Sky/Call of Pripyat + mods(Портирование в процессе, баги\\вылеты возможны (И скорее всего будут, простите). В случае вылета снимайте adb logcat и шлите мне в QMS (4pda: BardOwOeSaLo/r15)</string>", "<string name=\"launcher_description\">OSE 1.0.0 Alpha 1 — original game data required. Gameplay is not yet validated.</string>"),
    ],
    "android/app/src/main/AndroidManifest.xml": [
        ("android:name=\".OpenXRayActivity\"", "android:name=\"org.openxray.android.OpenXRayActivity\""),
        ("android:name=\".LauncherActivity\"", "android:name=\"org.openxray.android.LauncherActivity\""),
    ],
    NATIVE + "AndroidVulkanBootstrap.cpp": [
        ("#include <vector>", "#include <vector>\n#include <utility>"),
        ("        for (const UiTexture& texture : uiTextures)\n            textures.push_back({texture.name, texture.width, texture.height, texture.pixels});", "        for (UiTexture& texture : uiTextures)\n            textures.push_back({std::move(texture.name), texture.width, texture.height, std::move(texture.pixels)});"),
        ("        for (const WorldGpuMesh& mesh : worldMeshes)\n            meshes.push_back({mesh.alive, mesh.vertices, mesh.indices});", "        for (WorldGpuMesh& mesh : worldMeshes)\n            meshes.push_back({mesh.alive, std::move(mesh.vertices), std::move(mesh.indices)});"),
        ("        uiTextures.push_back(uploaded);", "        uiTextures.push_back(std::move(uploaded));"),
        ("        const std::size_t requiredBytes =\n            static_cast<std::size_t>(texture.width) * texture.height * 4;\n        if (byteCount != requiredBytes)", "        if (!ose::graphics::valid_rgba8(texture.width, texture.height, byteCount))"),
        ("#include \"AndroidVulkanBootstrap.hpp\"", "#include \"AndroidVulkanBootstrap.hpp\"\n#include \"ose_graphics.hpp\""),
        ("byteCount != static_cast<std::size_t>(width) * height * 4 ||", "!ose::graphics::valid_rgba8(width, height, byteCount) ||"),
        ("        texture.width = width;\n        texture.height = height;\n        return true;", "        texture.width = width;\n        texture.height = height;\n        const bool wasOver = oseTextureMemory.over_budget(ose::graphics::texture_warning_budget);\n        if (!oseTextureMemory.add(requirements.size))\n            __android_log_write(ANDROID_LOG_WARN, LogTag, \"OSE texture accounting overflow\");\n        else if (!wasOver && oseTextureMemory.over_budget(ose::graphics::texture_warning_budget))\n            __android_log_print(ANDROID_LOG_WARN, LogTag, \"OSE tracked Vulkan textures exceed 256 MiB: %llu bytes\", static_cast<unsigned long long>(oseTextureMemory.resident_bytes));\n        return true;"),
        ("        uiTextures.clear();", "        if (oseTextureMemory.texture_count)\n            __android_log_print(ANDROID_LOG_INFO, LogTag, \"OSE Vulkan texture teardown: %llu bytes peak, %llu textures\", static_cast<unsigned long long>(oseTextureMemory.peak_bytes), static_cast<unsigned long long>(oseTextureMemory.texture_count));\n        oseTextureMemory.reset();\n        uiTextures.clear();"),
        ("    std::vector<UiTexture> uiTextures;", "    ose::graphics::TextureMemory oseTextureMemory;\n    std::vector<UiTexture> uiTextures;"),
    ],
    NATIVE + "android_main.cpp": [
        ("#include <SDL.h>", "#include \"ose_lua_probe.hpp\"\n#include <SDL.h>"),
        ("    lua_close(state);\n\n    if (valueMatches && engineSymbolWorks)", "    const bool oseLuaWorks = ose::scripting::verify_lua51(state, false);\n    lua_close(state);\n    if (!oseLuaWorks)\n        __android_log_write(ANDROID_LOG_ERROR, LogTag, \"OSE Lua 5.1 compatibility fixture failed\");\n\n    if (valueMatches && engineSymbolWorks && oseLuaWorks)"),
        ("    return valueMatches && engineSymbolWorks;", "    return valueMatches && engineSymbolWorks && oseLuaWorks;"),
        ("        !systemConfig.line_exist(\"alife\", \"time_factor\"))", "        !systemConfig.line_exist(\"alife\", \"time_factor\") ||\n        !systemConfig.line_exist(\"alife\", \"start_game_callback\"))"),
        ("    IReader* gameReader = FS.r_open(gamePath);", "    const char* oseStartCallback = systemConfig.r_string(\"alife\", \"start_game_callback\");\n    if (!oseStartCallback || !oseStartCallback[0])\n    {\n        __android_log_write(ANDROID_LOG_ERROR, LogTag, \"OSE campaign preflight: empty A-Life start callback\");\n        return false;\n    }\n\n    IReader* gameReader = FS.r_open(gamePath);"),
        ("#include <SDL.h>", "#include \"ose_resources.hpp\"\n#include \"ose_loose_import.hpp\"\n#include <SDL.h>"),
        ("            if (entry.name.empty())\n                continue;", "            if (!ose::resources::valid_component(entry.name))\n                return false;"),
        ("    if (layout.gameRoot.empty())\n    {", "    if (bestFsgame.empty())\n    {"),
        ("    GameLayout layout;\n    const bool gameDetected", "    std::sort(treeFiles.begin(), treeFiles.end(), [](const auto& a, const auto& b) { return a.path < b.path; });\n    GameLayout layout;\n    const bool gameDetected"),
        ("    std::string fixtureConfig;\n    const std::string& fsgame = layout.fsgameContent.empty()", "    std::string fixtureConfig;\n    std::string fsgame = layout.fsgameContent.empty()"),
        ("    if (!PrepareFilesystemFixture(appFilesPath, fsgame, fixtureConfig))", "    std::vector<ose::android::LooseFile> looseFiles;\n    if (!layout.archives.empty())\n        for (const auto& file : treeFiles)\n            if (!file.archive)\n                if (auto rel = ose::resources::loose_path(PathRelativeToRoot(file.path, layout.gameRoot)))\n                    looseFiles.push_back({file.path, std::move(*rel)});\n    if (!looseFiles.empty() && !ose::resources::redirect_game_data(fsgame))\n    {\n        __android_log_write(ANDROID_LOG_ERROR, LogTag, \"OSE loose import requires conventional gamedata alias\");\n        SDL_Quit();\n        return 21;\n    }\n    if (!PrepareFilesystemFixture(appFilesPath, fsgame, fixtureConfig))"),
        ("    SafGameMirror archiveMirror;\n    archiveMirror.Initialize(fixtureRoot, layout);", "    ose::android::LooseImport looseImport;\n    if (!looseImport.stage(fixtureRoot, looseFiles, AndroidSafOpenFile))\n    {\n        __android_log_write(ANDROID_LOG_ERROR, LogTag, \"OSE loose resource import failed; check storage, layout and stale staging directory\");\n        SDL_Quit();\n        return 22;\n    }\n    __android_log_print(ANDROID_LOG_INFO, LogTag, \"OSE staged %zu loose files (%llu bytes)\", looseFiles.size(), static_cast<unsigned long long>(looseImport.bytes()));\n    SafGameMirror archiveMirror;\n    archiveMirror.Initialize(fixtureRoot, layout);"),
        ('#include <SDL.h>', '#include <SDL.h>\n#include "ose_android_runtime.hpp"'),
        (
            "        CApplication application(commandLine.c_str(), &xrGame, renderModules);\n"
            "        return application.Run();",
            "        return ose::run_native(\n"
            "            {ose::profile_from_upstream(GameFlavorName(layout.flavor)),\n"
            "             ose::GraphicsBackend::Vulkan, archiveMirror.size()},\n"
            "            ose::android::log_runtime_event, [&]() {\n"
            "                CApplication application(commandLine.c_str(), &xrGame, renderModules);\n"
            "                return application.Run();\n"
            "            });",
        ),
    ],
    "src/xrScriptEngine/script_engine.cpp": [
        ("        string_path gamedataPath;\n        string_path packagePath;\n\n        FS.update_path(gamedataPath, \"$game_data$\", \"?.script;\");\n        xr_sprintf(packagePath, \"package.path = package.path .. [[%s]]\", gamedataPath);\n\n        luaL_dostring(lua(), packagePath);", "        string_path gamedataPath;\n        FS.update_path(gamedataPath, \"$game_data$\", \"?.script\");\n        lua_State* state = lua();\n        const int stackTop = lua_gettop(state);\n        lua_getglobal(state, \"package\");\n        if (lua_istable(state, -1))\n        {\n            lua_getfield(state, -1, \"path\");\n            if (lua_type(state, -1) == LUA_TSTRING)\n            {\n                lua_pushliteral(state, \";\");\n                lua_pushstring(state, gamedataPath);\n                lua_concat(state, 3);\n                lua_setfield(state, -2, \"path\");\n            }\n        }\n        lua_settop(state, stackTop);"),
    ],
    "src/xrGame/alife_simulator.cpp": [
        ("    const bool isNewGame = xr_strcmp(p.m_new_or_load, \"new\") != -1;", "    const bool isNewGame = xr_strcmp(p.m_new_or_load, \"new\") == 0;"),
    ],
    NATIVE + "CMakeLists.txt": [
        ('add_library(main SHARED\n',
         'add_library(main SHARED\n'),
    ],
}
CMAKE_TAIL = '\n# OSE local integration overlay\ninclude("${OPENXRAY_ROOT}/../../cmake/OSEAndroid.cmake")\nose_attach_android(main)\n'

def git(*args):
    return subprocess.check_output(["git", "-C", str(ENGINE), *args])

def normalize(data):
    return data.replace(b"\r\n", b"\n")

def transform(path, original, previous=None):
    text = original.decode("utf-8")
    patches = PATCHES[path]
    if previous == "0.9" and path in ("android/app/build.gradle", "android/app/src/main/res/values/strings.xml"):
        patches = [(a, b.replace("1000001", "900").replace("1.0.0-alpha.1", "0.9.0-experimental").replace("1.0.0 Alpha 1", "0.9.0 experimental")) for a, b in patches]
    if path == NATIVE + "AndroidVulkanBootstrap.cpp" and previous == "0.7":
        patches = patches[5:]
    if path == NATIVE + "android_main.cpp":
        if previous == "0.5":
            patches = patches[5:]
        elif previous == "0.4":
            patches = patches[12:]
    for anchor, replacement in patches:
        if text.count(anchor) != 1:
            raise RuntimeError(f"Unexpected upstream anchor in {path}")
        text = text.replace(anchor, replacement, 1)
    if path.endswith("CMakeLists.txt"):
        if "ose_attach_android(" in text:
            raise RuntimeError("Unexpected existing OSE integration")
        text = text.rstrip("\n") + "\n" + CMAKE_TAIL
    return text.encode("utf-8")

def atomic_write(path, data):
    fd, temporary = tempfile.mkstemp(prefix=".ose-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.chmod(temporary, (path.stat().st_mode & 0o777) if path.exists() else 0o644)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

def prepare(check_only=False):
    if git("rev-parse", "HEAD").decode().strip() != PIN:
        raise RuntimeError("Unsupported Android source revision; review and rebase the OSE overlay")
    pending = []
    for path in PATCHES:
        target = ENGINE / path
        original = normalize(git("show", f"{PIN}:{path}"))
        current_bytes = target.read_bytes()
        current = normalize(current_bytes)
        expected = transform(path, original)
        if current == expected:
            continue
        allowed = [original]
        if path == NATIVE + "android_main.cpp":
            allowed.extend(transform(path, original, previous=v) for v in ("0.5", "0.4"))
        if path == NATIVE + "AndroidVulkanBootstrap.cpp":
            allowed.append(transform(path, original, previous="0.7"))
        if path in ("android/app/build.gradle", "android/app/src/main/res/values/strings.xml"):
            allowed.append(transform(path, original, previous="0.9"))
        if current not in allowed:
            raise RuntimeError(f"Refusing to overwrite unrelated edits in {path}")
        data = expected.replace(b"\n", b"\r\n") if b"\r\n" in current_bytes else expected
        pending.append((target, data))
    # The pinned Android tree is missing the native buildvm CMake project.
    host_project = ENGINE / "Externals/LuaJIT-proj/HostBuildTools/buildvm/CMakeLists.txt"
    host_expected = normalize((ROOT / "cmake/LuaJITBuildVM/CMakeLists.txt").read_bytes())
    if host_project.exists():
        if normalize(host_project.read_bytes()) != host_expected:
            raise RuntimeError(f"Refusing unrelated host buildvm project: {host_project}")
    else:
        pending.append((host_project, host_expected))
    if not check_only:
        for path, data in pending:
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(path, data)
    print(f"OSE overlay {'validated' if check_only else 'ready'}; {len(pending)} file(s) {'would change' if check_only else 'updated'}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    prepare(args.check)
