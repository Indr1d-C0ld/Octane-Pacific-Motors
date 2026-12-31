cmake_minimum_required(VERSION 3.25)
project(octane VERSION 0.10.0 LANGUAGES CXX)

# Motore di OCTANE. Struttura ripresa da Prizrak e da melchior-688:
#   nucleo       simulazione deterministica a passo fisso, senza SDL né grafica
#   grafica      tela 960x540 a 256 colori (cartella propria, con il suo CMakeLists.txt)
#   piattaforma  finestra, ingressi e audio con SDL3 (cartella propria, con il suo CMakeLists.txt)
#   collaudo     programma da riga di comando: prove su strada delle auto a confronto con quelle d'epoca

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
set(CMAKE_CXX_FLAGS_RELEASE "-O2")   # gli assert restano attivi

set(OCTANE_DATI "${CMAKE_CURRENT_SOURCE_DIR}/../data" CACHE PATH "Cartella dei dati del gioco")

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  # Niente contrazioni FMA: cambiano gli arrotondamenti e con loro i replay
  add_compile_options(-ffp-contract=off -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wno-sign-conversion)
endif()

add_library(nucleo STATIC
  nucleo/src/curva.cpp
  nucleo/src/scheda.cpp
  nucleo/src/gomma.cpp
  nucleo/src/motore.cpp
  nucleo/src/trasmissione.cpp
  nucleo/src/freni.cpp
  nucleo/src/liquidi.cpp
  nucleo/src/urto.cpp
  nucleo/src/scontro.cpp
  nucleo/src/sciolto.cpp
  nucleo/src/veicolo.cpp
  nucleo/src/aiuti.cpp
  nucleo/src/collaudo.cpp)
target_include_directories(nucleo PUBLIC nucleo/include)
target_include_directories(nucleo SYSTEM PRIVATE terzi/tomlplusplus)
target_compile_definitions(nucleo PRIVATE "TOML_ASSERT=(void)sizeof")   # un file rovinato dà un errore, non un assert

find_package(Threads REQUIRED)

add_executable(collaudo strumenti/collaudo.cpp)
target_link_libraries(collaudo PRIVATE nucleo Threads::Threads)
target_compile_definitions(collaudo PRIVATE OCTANE_DATI_PREDEFINITI="${OCTANE_DATI}")

# Le altre parti si aggiungono da sole quando esistono
foreach(parte grafica piattaforma app)
  if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${parte}/CMakeLists.txt")
    add_subdirectory(${parte})
  endif()
endforeach()

enable_testing()
# doctest si compila una volta sola, i programmi di prova lo riusano
add_library(doctest_main OBJECT test/doctest_main.cpp)
target_include_directories(doctest_main SYSTEM PRIVATE terzi)
foreach(prova nucleo schede collaudo meccanica urto scontro sciolto dosso liquidi)
  add_executable(prove_${prova} test/prove_${prova}.cpp $<TARGET_OBJECTS:doctest_main>)
  target_include_directories(prove_${prova} SYSTEM PRIVATE terzi)
  target_link_libraries(prove_${prova} PRIVATE nucleo Threads::Threads)
  target_compile_definitions(prove_${prova} PRIVATE OCTANE_DATI="${OCTANE_DATI}")
endforeach()
add_test(NAME nucleo COMMAND prove_nucleo)
add_test(NAME schede COMMAND prove_schede)
add_test(NAME urto COMMAND prove_urto)
add_test(NAME scontro COMMAND prove_scontro)
add_test(NAME sciolto COMMAND prove_sciolto)
add_test(NAME dosso COMMAND prove_dosso)
add_test(NAME liquidi COMMAND prove_liquidi)
target_compile_definitions(prove_meccanica PRIVATE OCTANE_CAMPIONI="${CMAKE_CURRENT_SOURCE_DIR}/test/campioni")
foreach(gruppo campioni trazione integrale semiassi turbo giunto "ad aria" Turismo schede)
  string(REPLACE " " "_" nome "${gruppo}")
  add_test(NAME meccanica_${nome} COMMAND prove_meccanica "--test-case=${gruppo}:*")
endforeach()
# I casi del collaudo sono lunghi: ctest li lancia insieme. I primi tre usano le stesse misure e stanno in un processo solo
add_test(NAME collaudo_auto COMMAND prove_collaudo "--test-case=epoca:*,carattere:*,curva:*")
foreach(gruppo preparate determinismo stabilità ferma carichi aiuti freni motore)
  add_test(NAME collaudo_${gruppo} COMMAND prove_collaudo "--test-case=${gruppo}:*")
endforeach()
