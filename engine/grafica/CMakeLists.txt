# Tela, tavolozza e disegno in tre dimensioni. Non conosce SDL né il nucleo fisico.
find_package(Threads REQUIRED)
add_library(grafica STATIC src/tela.cpp src/palette.cpp src/caratteri.cpp src/resa.cpp src/scritte.cpp src/modello_auto.cpp src/modello_lettura.cpp
  src/rumore.cpp src/percorso.cpp src/luogo.cpp src/costa.cpp src/pista.cpp src/tracciato.cpp src/rilievo.cpp src/passo.cpp src/passoalto.cpp src/collina.cpp src/acquedotto.cpp src/dati.cpp src/immagine.cpp src/foglio.cpp src/strizza.cpp src/abitacolo.cpp src/abitacolo_lettura.cpp)
target_include_directories(grafica PUBLIC include)
target_include_directories(grafica SYSTEM PRIVATE ../terzi/tomlplusplus)
target_compile_definitions(grafica PRIVATE "TOML_ASSERT=(void)sizeof")   # un file rovinato dà un errore, non un assert: uguale in ogni modulo
target_compile_options(grafica PRIVATE -O3 -fno-math-errno -fno-trapping-math)
target_link_libraries(grafica PUBLIC Threads::Threads)
