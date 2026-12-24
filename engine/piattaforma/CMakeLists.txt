# Finestra e ingressi con SDL3: quella in tools/deps se c'è, altrimenti quella del sistema.
# Senza SDL3 si compilano lo stesso nucleo, disegno, officina degli sprite e prove: manca solo il programma con la finestra.
set(SDL3_LIB "${CMAKE_CURRENT_SOURCE_DIR}/../../tools/deps/sysroot/usr/lib/x86_64-linux-gnu")
find_package(SDL3 CONFIG QUIET HINTS "${SDL3_LIB}/cmake/SDL3")
if(NOT SDL3_FOUND)
  message(WARNING "SDL3 non trovata: il programma octane non viene compilato")
  return()
endif()
add_library(piattaforma STATIC src/finestra.cpp src/altoparlante.cpp src/periferiche.cpp)
target_include_directories(piattaforma PUBLIC include)
target_link_libraries(piattaforma PUBLIC grafica SDL3::SDL3-shared)
