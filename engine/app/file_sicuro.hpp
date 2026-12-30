#pragma once
// Scrivere un file senza rischiare quello di prima, e mettere un testo qualunque in un file TOML. Lo usano partita, comandi, impostazioni e mod:
// chi salva passa di qui, così un nome con le virgolette o un disco pieno si trattano in un posto solo.

#include <cstdint>
#include <filesystem>
#include <string>
#include <system_error>

namespace octane {

// Una stringa TOML, con le sue virgolette: quello che ha dentro torna uguale quando si rilegge. I byte che non sono UTF-8 diventano «?», perché il TOML non li ammette
std::string fra_virgolette(const std::string& s);
std::string chiave_toml(const std::string& s);           // nuda se si può, se no fra virgolette

// Prima di fianco, poi al suo posto, e tutte e due le volte si aspetta che il disco abbia scritto: se manca la corrente resta quello di prima.
// Lancia std::runtime_error con il motivo; il file di prima non si tocca
void scrivi_al_sicuro(const std::filesystem::path& file, const std::string& testo);

// Un TOML che arriva da fuori si guarda prima di darlo a chi lo legge: a.b.c.d… con centomila punti, o centomila parentesi una dentro l'altra, lo farebbe cadere.
// Lancia std::runtime_error se un nome ha più di 16 pezzi o se si va più in dentro di 32
void toml_ragionevole(const std::string& testo);
std::string leggi_ragionevole(const std::filesystem::path& file, std::uintmax_t massimo = 2u << 20);   // tutto il file, se non è troppo grande e se va bene a toml_ragionevole()

std::string motivo_disco(const std::error_code& e);      // «IL DISCO È PIENO», da leggere a schermo

}  // namespace octane
