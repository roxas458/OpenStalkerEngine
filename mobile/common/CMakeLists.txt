add_library(ose_runtime STATIC data_paths.cpp ose_runtime.cpp ose_graphics.cpp ose_resources.cpp ose_compatibility.cpp)
target_compile_features(ose_runtime PUBLIC cxx_std_17)
target_include_directories(ose_runtime PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}")
set_target_properties(ose_runtime PROPERTIES POSITION_INDEPENDENT_CODE ON)
