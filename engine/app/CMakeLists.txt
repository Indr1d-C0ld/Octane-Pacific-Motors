# I programmi: octane (il gioco) e officina (le fotografie da cui nascono gli sprite)
find_package(Threads REQUIRED)
add_library(scene STATIC file_sicuro.cpp impostazioni.cpp impostazioni_schermo.cpp economia.cpp pacco.cpp mod.cpp mod_schermo.cpp guida.cpp strumenti.cpp pezzi.cpp partita.cpp usato.cpp banco.cpp garage.cpp garage_usato.cpp garage_officina.cpp garage_diario.cpp garage_pista.cpp garage_passo.cpp gara.cpp monte.cpp gara_passo.cpp piloti.cpp suono.cpp diario.cpp telemetria.cpp notifiche.cpp comandi.cpp legenda.cpp comandi_schermo.cpp)
target_link_libraries(scene PUBLIC nucleo grafica Threads::Threads)
target_include_directories(scene SYSTEM PRIVATE ../terzi/tomlplusplus)
target_compile_definitions(scene PRIVATE "TOML_ASSERT=(void)sizeof")   # un file rovinato dà un errore, non un assert: uguale in ogni modulo
target_include_directories(scene PUBLIC ${CMAKE_CURRENT_SOURCE_DIR} ../piattaforma/include)   # di là usa solo ingressi.hpp, che non conosce SDL
target_compile_definitions(scene PUBLIC OCTANE_DATI="${OCTANE_DATI}")

# L'officina degli sprite: serve solo a chi rifà i fogli (tools/stile/fogli.py), non al gioco
add_executable(officina officina.cpp)
target_link_libraries(officina PRIVATE grafica)
target_compile_definitions(officina PRIVATE OCTANE_DATI="${OCTANE_DATI}")

if(TARGET piattaforma)
  add_executable(octane main.cpp)
  target_link_libraries(octane PRIVATE scene piattaforma)
  if(WIN32)   # icona, percorsi in UTF-8, niente finestra nera del terminale; accanto al programma basta SDL3.dll
    enable_language(RC)
    target_sources(octane PRIVATE ../../tools/rilascio/octane.rc)
    target_link_options(octane PRIVATE -mwindows -static)
  endif()
  # RPATH e non RUNPATH: vale anche per le librerie di cui SDL3 ha bisogno
  set(DEPS "${CMAKE_CURRENT_SOURCE_DIR}/../../tools/deps/sysroot/usr/lib/x86_64-linux-gnu")
  if(EXISTS "${DEPS}" AND NOT WIN32)
    set_target_properties(octane PROPERTIES BUILD_RPATH "${DEPS}")
    target_link_options(octane PRIVATE "-Wl,--disable-new-dtags" "-Wl,-rpath-link,${DEPS}")
  endif()
endif()

# Prove del disegno e della guida: una riga di ctest per gruppo, così girano insieme
enable_testing()
add_executable(prove_grafica ../test/prove_grafica.cpp ../test/prove_opzioni.cpp $<TARGET_OBJECTS:doctest_main>)
target_include_directories(prove_grafica SYSTEM PRIVATE ../terzi)
target_link_libraries(prove_grafica PRIVATE scene)
target_compile_definitions(prove_grafica PRIVATE OCTANE_SORGENTI="${CMAKE_CURRENT_SOURCE_DIR}" "TOML_ASSERT=(void)sizeof")
foreach(gruppo modelli percorso colori sprite disegno abitacolo bordi rivale liquidi miscela riduttore pezzi officina diario obiettivi telemetria taccuino memoria lavori partita gara passo collina acquedotto alto piloti garage libretto usato suono comandi impostazioni velocita mod)
  add_test(NAME grafica_${gruppo} COMMAND prove_grafica "--test-case=${gruppo}:*")
  set_tests_properties(grafica_${gruppo} PROPERTIES FAIL_REGULAR_EXPRESSION "test cases: +0 ")   # un gruppo vuoto non è un gruppo riuscito
endforeach()
file(GLOB AUTO CONFIGURE_DEPENDS ../../data/modelli/*.toml)      # chi ha la carrozzeria ha anche le sue prove
foreach(modello ${AUTO})
  get_filename_component(id ${modello} NAME_WE)
  add_test(NAME grafica_strada_${id} COMMAND prove_grafica "--test-case=strada:*")
  set_tests_properties(grafica_strada_${id} PROPERTIES ENVIRONMENT "OCTANE_AUTO=${id}")
  add_test(NAME grafica_stile_${id} COMMAND prove_grafica "--test-case=stile:*")
  set_tests_properties(grafica_stile_${id} PROPERTIES ENVIRONMENT "OCTANE_AUTO=${id}")
endforeach()

# Le periferiche vere, con un pad finto attaccato a SDL: senza finestra e senza toccare quelli collegati al computer
if(TARGET piattaforma)
  add_executable(prove_pad ../test/prove_pad.cpp $<TARGET_OBJECTS:doctest_main>)
  target_include_directories(prove_pad SYSTEM PRIVATE ../terzi)
  target_link_libraries(prove_pad PRIVATE scene piattaforma)
  get_target_property(DOVE octane BUILD_RPATH)
  if(DOVE)
    set_target_properties(prove_pad PROPERTIES BUILD_RPATH "${DOVE}")
    target_link_options(prove_pad PRIVATE "-Wl,--disable-new-dtags" "-Wl,-rpath-link,${DOVE}")
  endif()
  add_test(NAME pad COMMAND prove_pad)
  # Il gioco intero, senza finestra e in una partita da buttare: un pad finto passa da ogni schermata e il programma dice dove si trova
  set(PROVA_CASA ${CMAKE_CURRENT_BINARY_DIR}/prova_casa)
  add_test(NAME giro_pulizia COMMAND ${CMAKE_COMMAND} -E rm -rf ${CMAKE_CURRENT_BINARY_DIR}/prova_casa)
  add_test(NAME giro COMMAND octane --partita ${PROVA_CASA}/partita.toml --copione "20 back 20 rb 10 b 20 destra*4 a 10 a 30 rt:600 start 10 giu*6 a 15 b 10 giu a 15 b 10 giu a 30 sinistra a 15 a 200 a 200 a 200 a 200 a 60 start 10 giu*8 a 30 b 10 b 10 a 15 giu a 200 a 200 a 200 a 200 a 60 start 10 giu*8 a 30 b 10 b 10 a 15 giu a 200 a 200 a 200 a 200 a 60 start 10 giu*8 a 30 b 10 b 10 a 15 giu a 200 a 200 a 200 a 200 a 60 start 10 giu*8 a 30 b 10 b 10 sinistra a 15 sinistra a 30 start 10 giu*5 a 15 b 20")
  set_tests_properties(giro_pulizia PROPERTIES FIXTURES_SETUP casa_pulita)
  string(REPLACE ">" "[^>]*> " GIRO ">PIAZZALE>COMANDI 0>COMANDI 1>PIAZZALE>STRADA>STRADA, SI VA>PAUSA>COMANDI 0>PAUSA>IMPOSTAZIONI 0>PAUSA>PIAZZALE>GARAGE 6>SUL PASSO, IN LINEA(>SUL PASSO)?>PAUSA SUL PASSO>GARAGE 6>PIAZZALE>GARAGE 7>SULLA COLLINA, IN LINEA(>SULLA COLLINA)?>PAUSA SULLA COLLINA>GARAGE 7>PIAZZALE>GARAGE 8>ALL'ACQUEDOTTO, IN LINEA(>ALL'ACQUEDOTTO)?>PAUSA ALL'ACQUEDOTTO>GARAGE 8>PIAZZALE>GARAGE 9>SUL PASSO ALTO, IN LINEA(>SUL PASSO ALTO)?>PAUSA SUL PASSO ALTO>GARAGE 9>PIAZZALE>GARAGE 3>IN PISTA>PAUSA IN PISTA>GARAGE 3>PIAZZALE")
  set_tests_properties(giro PROPERTIES FIXTURES_REQUIRED casa_pulita TIMEOUT 3000 PASS_REGULAR_EXPRESSION "${GIRO}" ENVIRONMENT "XDG_DATA_HOME=${PROVA_CASA};HOME=${PROVA_CASA};SDL_VIDEODRIVER=dummy;SDL_AUDIODRIVER=dummy;SDL_JOYSTICK_HIDAPI=0;SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1")
  set_tests_properties(pad PROPERTIES ENVIRONMENT "SDL_VIDEODRIVER=dummy;SDL_AUDIODRIVER=dummy;SDL_JOYSTICK_HIDAPI=0;SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1")
endif()

# Il parco auto progettato: dati completi, nomi unici, numeri che stanno in piedi
find_program(PYTHON3 python3)
if(PYTHON3)
  add_test(NAME parco COMMAND ${PYTHON3} ${CMAKE_CURRENT_SOURCE_DIR}/../../tools/stile/parco.py --controlla)
  # L'usato: ogni segno, difetto e annuncio rimanda a cose che esistono, e i testi stanno nelle righe
  add_test(NAME mercatino COMMAND ${PYTHON3} ${CMAKE_CURRENT_SOURCE_DIR}/../../tools/stile/usato_controlla.py)
endif()
