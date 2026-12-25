# Compilare OCTANE per Windows x86-64 da Linux con llvm-mingw (clang, libc++, UCRT) e la SDL3 ufficiale per MinGW:
#   cmake -S engine -B build_win -G Ninja -DCMAKE_TOOLCHAIN_FILE=tools/rilascio/windows.cmake \
#         -DLLVM_MINGW=/percorso/llvm-mingw -DSDL3_MINGW=/percorso/SDL3-3.x.y/x86_64-w64-mingw32 -DOCTANE_DATI:STRING=data
set(CMAKE_SYSTEM_NAME Windows)
set(CMAKE_SYSTEM_PROCESSOR x86_64)
set(CMAKE_TRY_COMPILE_PLATFORM_VARIABLES LLVM_MINGW SDL3_MINGW)
set(T x86_64-w64-mingw32)
set(CMAKE_CXX_COMPILER "${LLVM_MINGW}/bin/${T}-clang++")
set(CMAKE_RC_COMPILER "${LLVM_MINGW}/bin/${T}-windres")
set(CMAKE_AR "${LLVM_MINGW}/bin/${T}-llvm-ar" CACHE FILEPATH "")
set(CMAKE_RANLIB "${LLVM_MINGW}/bin/${T}-llvm-ranlib" CACHE FILEPATH "")
# Librerie e intestazioni solo da qui, mai dal sistema Linux
set(CMAKE_FIND_ROOT_PATH "${LLVM_MINGW}/${T}" "${SDL3_MINGW}")
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)
set(SDL3_DIR "${SDL3_MINGW}/lib/cmake/SDL3" CACHE PATH "")
