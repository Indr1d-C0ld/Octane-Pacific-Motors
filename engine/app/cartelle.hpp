#pragma once
// Dove vanno le cose di chi gioca: partita, comandi, telemetria
#include <cstdlib>
#include <filesystem>

namespace octane {

inline std::filesystem::path cartella_personale() {
    if (const char* x = std::getenv("XDG_DATA_HOME"); x && *x) return std::filesystem::path(x) / "octane";
#ifdef _WIN32
    if (const char* a = std::getenv("APPDATA"); a && *a) return std::filesystem::path(a) / "octane";
#endif
    const char* h = std::getenv("HOME");
    return std::filesystem::path(h && *h ? h : ".") / ".local/share/octane";
}

}  // namespace octane
