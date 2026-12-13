# Android LuaJIT host generator fix

Run 49139065946 reached Ninja after installing the SDK and applying the OSE overlays, then failed because the pinned Android source lacks Externals/LuaJIT-proj/HostBuildTools/buildvm/CMakeLists.txt. The desktop upstream has a corresponding host generator project; the Android pin only contains minilua. OSE provides a small CMake project that compiles the original LuaJIT buildvm C sources with the generated target architecture header and native host compiler. It does not replace the target LuaJIT runtime or disable JIT.

prepare_android.py stages this project only if the expected file does not exist, accepts an identical staged copy and refuses unrelated content. The Windows direct TCC branch remains unchanged. The new project is tested by the subsequent Android build, not asserted to compile until that run succeeds.
