# I programmi: octane (il gioco) e officina (le fotografie da cui nascono gli sprite)
find_package(Threads REQUIRED)
add_library(scene STATIC guida.cpp strumenti.cpp pezzi.cpp partita.cpp banco.cpp garage.cpp garage_officina.cpp garage_diario.cpp garage_pista.cpp gara.cpp piloti.cpp suono.cpp diario.cpp telemetria.cpp notifiche.cpp)
target_link_libraries(scene PUBLIC nucleo grafica Threads::Threads)
target_include_directories(scene SYSTEM PRIVATE ../terzi/tomlplusplus)
target_include_directories(scene PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_definitions(scene PUBLIC OCTANE_DATI="${OCTANE_DATI}")

# L'officina degli sprite: serve solo a chi rifà i fogli (tools/stile/fogli.py), non al gioco
add_executable(officina officina.cpp)
target_link_libraries(officina PRIVATE grafica)
target_compile_definitions(officina PRIVATE OCTANE_DATI="${OCTANE_DATI}")

if(TARGET piattaforma)
  add_executable(octane main.cpp)
  target_link_libraries(octane PRIVATE scene piattaforma)
  # RPATH e non RUNPATH: vale anche per le librerie di cui SDL3 ha bisogno
  set(DEPS "${CMAKE_CURRENT_SOURCE_DIR}/../../tools/deps/sysroot/usr/lib/x86_64-linux-gnu")
  if(EXISTS "${DEPS}")
    set_target_properties(octane PROPERTIES BUILD_RPATH "${DEPS}")
    target_link_options(octane PRIVATE "-Wl,--disable-new-dtags" "-Wl,-rpath-link,${DEPS}")
  endif()
endif()

# Prove del disegno e della guida: una riga di ctest per gruppo, così girano insieme
enable_testing()
add_executable(prove_grafica ../test/prove_grafica.cpp $<TARGET_OBJECTS:doctest_main>)
target_include_directories(prove_grafica SYSTEM PRIVATE ../terzi)
target_link_libraries(prove_grafica PRIVATE scene)
foreach(gruppo modelli percorso colori sprite disegno abitacolo bordi rivale liquidi pezzi officina diario obiettivi telemetria partita gara piloti garage libretto suono)
  add_test(NAME grafica_${gruppo} COMMAND prove_grafica "--test-case=${gruppo}:*")
  set_tests_properties(grafica_${gruppo} PROPERTIES FAIL_REGULAR_EXPRESSION "test cases: +0 ")   # un gruppo vuoto non è un gruppo riuscito
endforeach()
foreach(id ford_v8_tudor_1932 plymouth_valiant_v200_1961 chrysler_imperial_1961 chevrolet_corvette_sting_ray_1963 ford_mustang_fastback_1965 dodge_charger_daytona_1969)
  add_test(NAME grafica_strada_${id} COMMAND prove_grafica "--test-case=strada:*")
  set_tests_properties(grafica_strada_${id} PROPERTIES ENVIRONMENT "OCTANE_AUTO=${id}")
  add_test(NAME grafica_stile_${id} COMMAND prove_grafica "--test-case=stile:*")
  set_tests_properties(grafica_stile_${id} PROPERTIES ENVIRONMENT "OCTANE_AUTO=${id}")
endforeach()
