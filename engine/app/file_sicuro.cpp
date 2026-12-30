#include "file_sicuro.hpp"

#include <algorithm>
#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <stdexcept>

#ifdef _WIN32
#include <io.h>
#else
#include <fcntl.h>
#include <unistd.h>
#endif

namespace octane {

namespace {

// Quanti byte occupa il carattere che comincia in s[i]; zero se non è UTF-8 come si deve
std::size_t carattere(const std::string& s, std::size_t i) {
    const auto b = [&](std::size_t k) { return static_cast<std::uint32_t>(static_cast<unsigned char>(s[k])); };
    const std::uint32_t c = b(i);
    if (c < 0x80) return 1;
    const std::size_t n = c >= 0xF0 ? 4 : c >= 0xE0 ? 3 : c >= 0xC0 ? 2 : 0;
    if (n == 0 || c > 0xF4 || i + n > s.size()) return 0;
    std::uint32_t punto = c & (0x7Fu >> n);
    for (std::size_t k = 1; k < n; ++k) {
        if ((b(i + k) & 0xC0) != 0x80) return 0;
        punto = punto << 6 | (b(i + k) & 0x3F);
    }
    static constexpr std::uint32_t MINIMO[] = {0, 0, 0x80, 0x800, 0x10000};
    return punto < MINIMO[n] || punto > 0x10FFFF || (punto >= 0xD800 && punto < 0xE000) ? 0 : n;
}

[[noreturn]] void guaio(const std::filesystem::path& f, const std::error_code& e) { throw std::runtime_error("non riesco a scrivere " + f.string() + ": " + motivo_disco(e)); }
std::error_code ultimo() { return {errno, std::generic_category()}; }

// Aspetta che il disco abbia scritto davvero. Dove il file system non lo sa fare non è un errore
bool scritto_davvero(std::FILE* f) {
#ifdef _WIN32
    return _commit(_fileno(f)) == 0 || errno == EBADF || errno == EINVAL;
#else
    return fsync(fileno(f)) == 0 || errno == EINVAL || errno == ENOTSUP || errno == ENOSYS;
#endif
}

}  // namespace

std::string fra_virgolette(const std::string& s) {
    std::string r = "\"";
    for (std::size_t i = 0; i < s.size();) {
        const auto c = static_cast<unsigned char>(s[i]);
        const std::size_t n = carattere(s, i);
        if (c == '"' || c == '\\') r += '\\', r += s[i];
        else if (c == '\n') r += "\\n";
        else if (c == '\t') r += "\\t";
        else if (c < 32 || c == 127) { char b[8]; std::snprintf(b, sizeof b, "\\u%04X", static_cast<unsigned>(c)); r += b; }
        else if (n == 0) r += '?';
        else r.append(s, i, n);
        i += std::max<std::size_t>(n, 1);
    }
    return r + '"';
}

std::string chiave_toml(const std::string& s) {
    return !s.empty() && s.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-") == std::string::npos ? s : fra_virgolette(s);
}

void toml_ragionevole(const std::string& s) {
    constexpr int PUNTI = 16, DENTRO = 32;
    int punti = 0, dentro = 0;                           // punti nel nome che si sta leggendo, parentesi aperte
    for (std::size_t i = 0; i < s.size(); ++i) {
        const char c = s[i];
        if (c == '#') { while (i < s.size() && s[i] != '\n') ++i; punti = 0; continue; }
        if (c == '"' || c == '\'') {                       // dentro le virgolette non conta niente, nemmeno i punti
            const bool lunga = s.compare(i, 3, std::string(3, c)) == 0;
            for (i += lunga ? 3 : 1; i < s.size(); ++i) {
                if (c == '"' && s[i] == '\\') { ++i; continue; }
                if (lunga ? s.compare(i, 3, std::string(3, c)) == 0 : s[i] == c || s[i] == '\n') break;
            }
            if (lunga) i += 2;
            continue;
        }
        if (c == '.') { if (++punti > PUNTI) throw std::runtime_error("un nome con troppi punti: al massimo sedici"); continue; }
        if (static_cast<unsigned char>(c) >= 0x80 || c == ' ' || c == '\t' || c == '_' || c == '-' || (c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')) continue;
        punti = 0;
        if (c == '[' || c == '{') { if (++dentro > DENTRO) throw std::runtime_error("troppe parentesi una dentro l'altra: al massimo trentadue"); }
        else if ((c == ']' || c == '}') && dentro > 0) --dentro;
    }
}

std::string leggi_ragionevole(const std::filesystem::path& file, std::uintmax_t massimo) {
    const std::string nome = file.filename().string();
    std::ifstream f(file, std::ios::binary);
    if (!f) throw std::runtime_error("non si apre " + nome);
    if (std::error_code e; std::filesystem::file_size(file, e) > massimo && !e) throw std::runtime_error(nome + " è troppo grande: al massimo " + std::to_string(massimo >> 10) + " KB");
    std::string s{std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>()};
    try { toml_ragionevole(s); } catch (const std::runtime_error& e) { throw std::runtime_error(nome + ": " + e.what()); }
    return s;
}

std::string motivo_disco(const std::error_code& e) {
    if (e == std::errc::no_space_on_device) return "IL DISCO È PIENO";
    if (e == std::errc::permission_denied || e == std::errc::operation_not_permitted || e == std::errc::read_only_file_system) return "LA CARTELLA NON SI PUÒ SCRIVERE";
    if (e == std::errc::no_such_file_or_directory || e == std::errc::not_a_directory) return "LA CARTELLA NON C'È";
    if (e == std::errc::io_error) return "IL DISCO DÀ ERRORE";
    return e.message();
}

void scrivi_al_sicuro(const std::filesystem::path& file, const std::string& testo) {
    std::error_code e;
    if (const auto d = file.parent_path(); !d.empty())
        if (std::filesystem::create_directories(d, e); e) guaio(file, e);
    std::filesystem::path nuovo = file;
    nuovo += ".nuovo";
    errno = 0;
    {
#ifdef _WIN32
        std::FILE* p = _wfopen(nuovo.c_str(), L"wb");
#else
        std::FILE* p = std::fopen(nuovo.c_str(), "wb");
#endif
        if (!p) guaio(nuovo, ultimo());
        const bool bene = std::fwrite(testo.data(), 1, testo.size(), p) == testo.size() && std::fflush(p) == 0 && scritto_davvero(p);
        const std::error_code perche = ultimo();
        if (const bool chiuso = std::fclose(p) == 0; !bene || !chiuso) {
            const std::error_code vero = bene ? ultimo() : perche;
            std::filesystem::remove(nuovo, e);           // a metà non serve a nessuno, e su un disco pieno toglie posto
            guaio(nuovo, vero);
        }
    }
    if (std::filesystem::rename(nuovo, file, e); e) {
        const std::error_code perche = e;
        std::filesystem::remove(nuovo, e);
        guaio(file, perche);
    }
#ifndef _WIN32
    if (const int d = open(file.parent_path().empty() ? "." : file.parent_path().c_str(), O_RDONLY); d >= 0) (void)fsync(d), close(d);   // anche il cambio di nome, non solo i dati
#endif
}

}  // namespace octane
