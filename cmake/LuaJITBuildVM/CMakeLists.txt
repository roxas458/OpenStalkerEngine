# OSE host buildvm project for the Android source revision missing this file.
# Compiles the original LuaJIT host sources; their licenses remain unchanged.
cmake_minimum_required(VERSION 3.22)
project(OSELuaJITBuildVM LANGUAGES C)

if(NOT EXISTS "${LUAJIT_DIR}/host/buildvm.c" OR NOT EXISTS "${BUILDVM_ARCH}")
    message(FATAL_ERROR "LuaJIT host sources or generated architecture header missing")
endif()

get_filename_component(arch_dir "${BUILDVM_ARCH}" DIRECTORY)
add_executable(buildvm
    "${LUAJIT_DIR}/host/buildvm.c"
    "${LUAJIT_DIR}/host/buildvm_asm.c"
    "${LUAJIT_DIR}/host/buildvm_fold.c"
    "${LUAJIT_DIR}/host/buildvm_lib.c"
    "${LUAJIT_DIR}/host/buildvm_peobj.c"
)
target_include_directories(buildvm PRIVATE "${LUAJIT_DIR}" "${arch_dir}")

# The parent supplies target VM defines but uses a native host C compiler.
# Support both semicolon-separated lists and legacy space-separated flags.
foreach(flag IN LISTS HOST_ACFLAGS)
    separate_arguments(parts NATIVE_COMMAND "${flag}")
    target_compile_options(buildvm PRIVATE ${parts})
endforeach()
foreach(flag IN LISTS HOST_ALDFLAGS)
    separate_arguments(parts NATIVE_COMMAND "${flag}")
    target_link_options(buildvm PRIVATE ${parts})
endforeach()
if(CMAKE_C_COMPILER_ID STREQUAL "GNU")
    target_compile_options(buildvm PRIVATE -Wno-discarded-qualifiers)
endif()
