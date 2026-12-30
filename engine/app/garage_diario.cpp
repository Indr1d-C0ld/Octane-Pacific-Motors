// Il taccuino sul bancone: tutto quello che la partita ha contato, giorno per giorno, auto per auto, metro per metro
#include <algorithm>
#include <cmath>

#include "garage.hpp"
#include "scritte.hpp"
#include "grafica/dati.hpp"

namespace octane {

namespace {
constexpr int W = LARGHEZZA_TELA, QUADRO = 400, SINISTRA = 20, DESTRA = 940, CIMA = 66, FONDO = 516, RIGA = 14;
constexpr std::uint8_t CARTA = PAGLIA * 16 + 15, RIGHE = PAGLIA * 16 + 13, PENNA = SISTEMA * 16 + 0, BLU = MARE * 16 + 4, MATITA = TERRA * 16 + 5, CORREZIONE = LUCI * 16 + 2;
constexpr const char* PAGINA_NOME[] = {"STATISTICHE", "LE AUTO", "REGISTRO", "TELEMETRIA", "OBIETTIVI"};
constexpr const char* GRADO[] = {"BRONZO", "ARGENTO", "ORO", "PLATINO", "IMPRESA"};
constexpr std::uint8_t METALLO[] = {TERRA * 16 + 9, CROMO * 16 + 12, LUCI * 16 + 9, CIELO * 16 + 13, LUCI * 16 + 5};

std::string conto(double v, int decimali = 0) {   // 12.345,6
    std::string s = numero(v, decimali);
    const auto v0 = s.find(',');
    for (int k = static_cast<int>(v0 == std::string::npos ? s.size() : v0) - 3; k > (s[0] == '-' ? 1 : 0); k -= 3) s.insert(static_cast<std::size_t>(k), ".");
    return s;
}
std::string durata(double s) {
    const int m = static_cast<int>(s / 60);
    return m >= 60 ? std::to_string(m / 60) + " H " + std::to_string(m % 60) + " MIN" : std::to_string(m) + " MIN";
}

struct Misura { const char *nome, *conta, *unita; double fattore = 1; int decimali = 0; };
struct Gruppo {
    const char* nome;
    std::vector<Misura> misure;
    bool elenco = false;                        // una riga per persona: accanto al titolo quante ce ne sono, e se non ci sta tutto si volta il foglio
};
constexpr int ALTE = 27, INTERO = 270, MEZZO = 128;   // righe in una colonna, sotto il titolo; larghezza di una colonna intera e di una delle due metà
int fogli_di_un_elenco(const Gruppo& g) { return g.elenco ? std::max(1, (static_cast<int>(g.misure.size()) + 2 * ALTE - 1) / (2 * ALTE)) : 1; }
std::vector<Misura> da_chi() {                  // una riga per venditore, dai dati
    const auto& v = Venditore::tutti();
    const auto& conti = letto<std::vector<std::string>>([&] { std::vector<std::string> c; for (const Venditore& x : v) c.push_back("comprata_da:" + x.id); return c; });   // i puntatori restano buoni
    std::vector<Misura> m;
    for (std::size_t i = 0; i < v.size(); ++i) m.push_back({v[i].nome.c_str(), conti[i].c_str(), ""});
    return m;
}
template <int LUOGO>
std::vector<Misura> battuti_lassu() {           // una riga per rivale; 0 il Passo, 1 la Collina, 2 l'Acquedotto, 3 il Passo Alto
    const auto& R = letto<std::vector<Rivale>>([] { return carica_piloti(std::string(OCTANE_DATI) + "/piloti.toml"); });
    const auto& conti = letto<std::vector<std::string>>([&] {
        std::vector<std::string> c;
        for (const Rivale& r : R) c.push_back((LUOGO == 3 ? "alto_vinte:" : LUOGO == 2 ? "acquedotto_vinte:" : LUOGO ? "collina_vinte:" : "passo_vinte:") + r.id);
        return c;
    });
    std::vector<Misura> m;
    for (std::size_t i = 0; i < R.size(); ++i) m.push_back({R[i].nome.c_str(), conti[i].c_str(), ""});
    return m;
}
using Facciata = std::vector<std::vector<Gruppo>>;   // tre colonne
std::vector<Facciata> tutte_le_facciate() {       // guidare e lavorare; il Passo; la Collina; l'Acquedotto; il Passo Alto; comprare e vendere
    const Facciata STRADA{
        {{"SULLA STRADA", {{"CHILOMETRI", "km", "km", 1, 1}, {"SULLA LITORANEA", "km_litoranea", "km", 1, 1}, {"CON GLI OCCHI DEL PILOTA", "km_abitacolo", "km", 1, 1}, {"SENZA AIUTI", "km_esperto", "km", 1, 1}, {"TEMPO AL VOLANTE", "secondi", "t"}, {"OLTRE I 160", "km_oltre_160", "km", 1, 1},
                           {"USCITE IN STRADA", "uscite_strada", ""}, {"USCITA PIÙ LUNGA", "uscita_max", "km", 1, 1}, {"SULLO STERRATO", "sterrato_m", "m"}, {"SORPASSI", "sorpassi", ""}, {"SOCCORSI CHIAMATI", "soccorsi", ""}}},
         {"PRIMATI", {{"VELOCITÀ", "kmh_max", "km/h", 1, 1}, {"GIRI DEL MOTORE", "giri_max", ""}, {"IN CURVA", "g_curva_max", "g", 1, 2}, {"IN FRENATA", "g_frenata_max", "g", 1, 2}, {"IN PARTENZA", "g_scatto_max", "g", 1, 2}, {"DERAPATA PIÙ LUNGA", "derapata_max", "m"},
                      {"URTO PIÙ FORTE", "urto_max", "g", 1, 1}, {"ACQUA PIÙ CALDA", "acqua_max", "°C"}, {"FRENI PIÙ CALDI", "freni_max", "°C"}}}},
        {{"IN PISTA", {{"GARE", "gare", ""}, {"LANCI", "lanci", ""}, {"VINTE", "vinte", ""}, {"PERSE", "perse", ""}, {"VITTORIE DI FILA", "serie_max", ""}, {"PARTENZE ROSSE", "rosse", ""}, {"QUARTO DI MIGLIO", "quarto_min", "s", 1, 2}, {"TUTTA DI SERIE", "quarto_di_serie_min", "s", 1, 2},
                       {"VELOCITÀ D'USCITA", "trappola_max", "km/h", 1, 1}, {"REAZIONE", "reazione_min", "s", 1, 3}, {"VITTORIA PIÙ STRETTA", "scarto_min", "s", 1, 3}, {"LIBRETTI VINTI", "libretti_vinti", ""}, {"LIBRETTI PERSI", "libretti_persi", ""}, {"LIBRETTI RIPRESI", "libretti_ripresi", ""}}},
         {"MANI E PIEDI", {{"CAMBIATE", "cambiate", ""}, {"GOMMA LASCIATA A TERRA", "sgommata_m", "m"}, {"IN DERAPATA", "derapata_m", "m"}, {"TESTACODA", "testacoda", ""}, {"IN FUMO", "fumo_s", "s"}, {"MOTORE SPENTO", "spento", "volte"}, {"RIMASTI A SECCO", "a_secco", "volte"}, {"ACQUA BOLLITA", "bollita", "volte"}, {"URTI", "urti", ""}}}},
        {{"IN OFFICINA", {{"PEZZI COMPRATI", "pezzi", ""}, {"MONTAGGI", "montaggi", ""}, {"REGISTRAZIONI", "tarature", ""}, {"MESSE A PUNTO", "messe_a_punto", ""}, {"RICAMBI SOSTITUITI", "ricambi", ""}, {"PORTATI ALLA FINE", "ricambi_finiti", ""}, {"RIPARAZIONI", "riparazioni", ""}, {"TIRATE AL BANCO", "banco", ""},
                          {"POTENZA AL BANCO", "banco_cv_max", "CV"}, {"VERNICIATURE", "verniciature", ""}, {"LAVORI DI STILE", "stili", ""}}},
         {"SOLDI", {{"PAGHE", "paghe", "$"}, {"INCASSATI IN PISTA", "incassi", "$"}, {"BORSA PIÙ RICCA", "borsa_max", "$"}, {"CASSA PIÙ PIENA", "cassa_max", "$"}, {"SPESI IN PEZZI", "spesa_pezzi", "$"}, {"IN OFFICINA", "spesa_officina", "$"}, {"IN STILE", "spesa_stile", "$"}, {"IN BENZINA", "spesa_benzina", "$"},
                    {"LITRI DI BENZINA", "litri_comprati", "l"}, {"GIORNI DI LAVORO", "giorni_lavoro", ""}}}}};
    const Facciata PASSO{
        {{"SUL PASSO", {{"CORSE ARRIVATE IN FONDO", "passo_corse", ""}, {"IN SALITA", "passo_salite", ""}, {"IN DISCESA", "passo_discese", ""}, {"STRADE DIVERSE", "passo_codice:*", ""}, {"CHILOMETRI", "km_passo", "km", 1, 1}, {"DISLIVELLO SALITO", "passo_dislivello_m", "m"},
                        {"TORNANTI", "tornanti", ""}, {"IN DERAPATA", "passo_derapata_m", "m"}, {"CORSE PULITE", "passo_pulite", ""}, {"PULITE DI FILA", "passo_pulite_serie_max", ""}, {"FINITI DI SOTTO", "passo_voli", "volte"}}},
         {"BARILI", {{"SCHIVATI", "barili_schivati", ""}, {"PRESI", "barili_presi", ""}, {"IL PIÙ LONTANO", "passo_barile_max", "m", 1, 1}}}},
        {{"LE SFIDE DI LASSÙ", {{"GARE", "passo_gare", ""}, {"VINTE", "passo_vinte", ""}, {"PERSE", "passo_perse", ""}, {"VITTORIE DI FILA", "passo_serie_max", ""}, {"VINTE IN SALITA", "passo_vinte_salita", ""}, {"VINTE IN DISCESA", "passo_vinte_discesa", ""}, {"IN RIMONTA", "passo_rimonte", ""},
                                 {"SENZA AIUTI", "passo_esperto", ""}, {"DAL POSTO DI GUIDA", "passo_abitacolo", ""}, {"TUTTA DI SERIE", "passo_serie", ""}, {"VITTORIA PIÙ STRETTA", "passo_scarto_min", "s", 1, 2}, {"PARTENZE ANTICIPATE", "passo_false", ""}}},
         {"PRIMATI", {{"SALITA PIÙ SVELTA", "passo_su_min", "s", 1, 2}, {"DISCESA PIÙ SVELTA", "passo_giu_min", "s", 1, 2}, {"MEDIA", "passo_media_max", "km/h", 1, 1}, {"VELOCITÀ", "passo_kmh_max", "km/h", 1, 1}, {"DENTRO UN TORNANTE", "tornante_kmh_max", "km/h", 1, 1}, {"FRENI PIÙ CALDI", "passo_freni_max", "°C"},
                      {"STRADALE SEMINATA", "passo_battuta", "volte"}, {"DI QUANTO", "passo_margine_max", "%", 1, 1}}}},
        {{"BATTUTI LASSÙ", battuti_lassu<0>(), true}}};
    const Facciata COLLINA{
        {{"SULLA COLLINA", {{"CORSE ARRIVATE IN FONDO", "collina_corse", ""}, {"CHILOMETRI", "km_collina", "km", 1, 1}, {"CORSE PULITE", "collina_pulite", ""}, {"PULITE DI FILA", "collina_pulite_serie_max", ""}, {"USCITE DI STRADA", "uscite_collina", ""}, {"FINITI SOTTO IL CIGLIO", "collina_fuori", "volte"}}},
         {"IL DOSSO", {{"IL PASSAGGIO PIÙ FORTE", "collina_dosso_max", "km/h", 1, 1}, {"IL PIÙ FORTE SENZA STACCARSI", "collina_a_terra_max", "km/h", 1, 1}, {"SEMPRE A TERRA", "collina_a_terra", "volte"}, {"VOLI", "collina_salti", ""}, {"VOLO PIÙ LUNGO", "collina_volo_max", "m", 1, 1}, {"IN ARIA PER", "collina_volo_s_max", "s", 1, 2},
                       {"PIÙ IN ALTO", "collina_alto_max", "m", 1, 2}, {"METRI VOLATI IN TUTTO", "collina_voli_m", "m"}, {"RICADUTE MORBIDE", "collina_piume", ""}, {"RICADUTA PIÙ DURA", "collina_botta_max", "pesi", 1, 1}}}},
        {{"LE SFIDE SUL DOSSO", {{"GARE", "collina_gare", ""}, {"VINTE", "collina_vinte", ""}, {"PERSE", "collina_perse", ""}, {"VITTORIE DI FILA", "collina_serie_max", ""}, {"IN RIMONTA", "collina_rimonte", ""}, {"SENZA AIUTI", "collina_esperto", ""},
                                  {"DAL POSTO DI GUIDA", "collina_abitacolo", ""}, {"TUTTA DI SERIE", "collina_serie", ""}, {"VITTORIA PIÙ STRETTA", "collina_scarto_min", "s", 1, 2}, {"PARTENZE ANTICIPATE", "collina_false", ""}}},
         {"PRIMATI", {{"MEZZO MIGLIO", "collina_min", "s", 1, 2}, {"MEDIA", "collina_media_max", "km/h", 1, 1}, {"VELOCITÀ", "collina_kmh_max", "km/h", 1, 1}, {"CAPOSQUADRA SEMINATO", "collina_battuta", "volte"}, {"DI QUANTO", "collina_margine_max", "%", 1, 1}}}},
        {{"BATTUTI FRA I POZZI", battuti_lassu<1>(), true}}};
    const Facciata ACQUEDOTTO{
        {{"SOTTO LE ARCATE", {{"CORSE ARRIVATE IN FONDO", "acquedotto_corse", ""}, {"GIORNATE DIVERSE", "acquedotto_codice:*", ""}, {"CHILOMETRI", "km_acquedotto", "km", 1, 1}, {"CORSE PULITE", "acquedotto_pulite", ""}, {"PULITE DI FILA", "acquedotto_pulite_serie_max", ""}, {"USCITE NEL CANALE", "uscite_acquedotto", ""},
                              {"PIÙ FORTE NELL'ACQUA", "acquedotto_bagnato_max", "km/h", 1, 1}, {"IN DERAPATA", "acquedotto_derapata_m", "m"}}},
         {"I VARCHI", {{"PASSATI IN REGOLA", "acquedotto_varchi", ""}, {"CORSE IN REGOLA DI FILA", "acquedotto_regola_serie_max", ""}, {"PRESI A FILO", "acquedotto_a_filo", ""}, {"IL PIÙ VICINO AL LIMITE", "acquedotto_filo_min", "km/h", 1, 1}, {"MULTE", "acquedotto_multe", ""}, {"SECONDI DI MULTA", "acquedotto_multa_s", "s", 1, 1},
                       {"IL PASSAGGIO PIÙ SFACCIATO", "acquedotto_sgarro_max", "km/h", 1, 1}}}},
        {{"LE SFIDE NEL CANALE", {{"GARE", "acquedotto_gare", ""}, {"VINTE", "acquedotto_vinte", ""}, {"PERSE", "acquedotto_perse", ""}, {"VITTORIE DI FILA", "acquedotto_serie_max", ""}, {"IN RIMONTA", "acquedotto_rimonte", ""}, {"SENZA AIUTI", "acquedotto_esperto", ""},
                                  {"DAL POSTO DI GUIDA", "acquedotto_abitacolo", ""}, {"TUTTA DI SERIE", "acquedotto_serie", ""}, {"NONOSTANTE UNA MULTA", "acquedotto_vinta_con_multa", ""}, {"VITTORIA PIÙ STRETTA", "acquedotto_scarto_min", "s", 1, 2}, {"PARTENZE ANTICIPATE", "acquedotto_false", ""}}},
         {"PRIMATI", {{"1.800 METRI", "acquedotto_min", "s", 1, 2}, {"MEDIA", "acquedotto_media_max", "km/h", 1, 1}, {"VELOCITÀ", "acquedotto_kmh_max", "km/h", 1, 1}, {"GUARDIANO SEMINATO", "acquedotto_battuta", "volte"}, {"DI QUANTO", "acquedotto_margine_max", "%", 1, 1}}}},
        {{"BATTUTI QUAGGIÙ", battuti_lassu<2>(), true}}};
    const Facciata ALTO{
        {{"IN CRESTA", {{"CORSE ARRIVATE IN FONDO", "alto_corse", ""}, {"VERSO EST", "alto_est", ""}, {"VERSO OVEST", "alto_ovest", ""}, {"NOTTI DIVERSE", "alto_codice:*", ""}, {"CHILOMETRI", "km_alto", "km", 1, 1}, {"CORSE PULITE", "alto_pulite", ""}, {"PULITE DI FILA", "alto_pulite_serie_max", ""},
                        {"URTI", "alto_urti", ""}, {"FINITI DI SOTTO", "alto_voli", "volte"}, {"IN DERAPATA", "alto_derapata_m", "m"}}},
         {"GOMME E GHIACCIO", {{"CORSE DENTRO IL LIMITE", "alto_limite", ""}, {"DENTRO IL LIMITE DI FILA", "alto_limite_serie_max", ""}, {"LIMITE SFIORATO", "alto_a_filo", "volte"}, {"LIMITE PASSATO", "alto_sforate", "volte"}, {"CONSUMO PIÙ BASSO", "alto_usura_min", "%", 1, 1}, {"CONSUMO PIÙ ALTO", "alto_usura_max", "%", 1, 1},
                               {"LASTRE SCANSATE", "alto_lastre_schivate", ""}, {"LASTRE PRESE", "alto_lastre", ""}, {"PIÙ FORTE SUL GHIACCIO", "alto_ghiaccio_max", "km/h", 1, 1}, {"SECONDI DI PENALE", "alto_pene_s", "s", 1, 1}}}},
        {{"LE SFIDE DI NOTTE", {{"GARE", "alto_gare", ""}, {"VINTE", "alto_vinte", ""}, {"PERSE", "alto_perse", ""}, {"VITTORIE DI FILA", "alto_serie_max", ""}, {"VINTE VERSO EST", "alto_vinte_est", ""}, {"VINTE VERSO OVEST", "alto_vinte_ovest", ""}, {"IN RIMONTA", "alto_rimonte", ""}, {"SENZA AIUTI", "alto_esperto", ""},
                                 {"DAL POSTO DI GUIDA", "alto_abitacolo", ""}, {"TUTTA DI SERIE", "alto_serie", ""}, {"NONOSTANTE UNA PENALE", "alto_vinta_con_pena", ""}, {"VITTORIA PIÙ STRETTA", "alto_scarto_min", "s", 1, 2}, {"PARTENZE ANTICIPATE", "alto_false", ""}}},
         {"PRIMATI", {{"VERSO EST", "alto_est_min", "s", 1, 2}, {"VERSO OVEST", "alto_ovest_min", "s", 1, 2}, {"MEDIA", "alto_media_max", "km/h", 1, 1}, {"VELOCITÀ", "alto_kmh_max", "km/h", 1, 1}, {"CORRIERE SEMINATO", "alto_battuta", "volte"}, {"DI QUANTO", "alto_margine_max", "%", 1, 1}}}},
        {{"BATTUTI IN QUOTA", battuti_lassu<3>(), true}}};
    const Facciata USATO{
        {{"ANNUNCI E VISITE", {{"AUTO VISTE", "visite", ""}, {"DIFETTI MESSI SUL TAVOLO", "segni_giusti", ""}, {"SCAMBIATI PER DIFETTI", "segni_sbagliati", ""}, {"VISITE CON DORA", "amico", ""}, {"ATTREZZI COMPRATI", "attrezzi", ""},
                               {"OFFERTE FATTE", "offerte", ""}, {"MANDATO VIA", "trattative_rotte", ""}}},
         {"COMPRATE", {{"AUTO", "comprate", ""}, {"SPESI IN AUTO", "spesa_auto", "$"}, {"RISPARMIATI TRATTANDO", "risparmiati", "$"}, {"AFFARONI", "affaroni", ""}, {"DATE IN CAMBIO", "permute", ""}, {"IN RIMESSA, AL MASSIMO", "rimessa_max", ""}}}},
        {{"VENDUTE", {{"INSERZIONI", "inserzioni", ""}, {"AUTO", "vendute", ""}, {"INCASSATI", "incasso_auto", "$"}, {"GUADAGNATI", "guadagno_auto", "$"}, {"GUADAGNO PIÙ GROSSO", "guadagno_max", "$"}, {"DICENDO TUTTO", "vendite_oneste", ""},
                      {"TACENDO QUALCOSA", "vendite_furbe", ""}, {"COMPRATORI TORNATI", "compratori_tornati", ""}}},
         {"DIFETTI", {{"REVISIONI", "revisioni", ""}, {"SCOPERTI", "difetti_scoperti", ""}, {"RIPARATI", "difetti_riparati", ""}}}},
        {{"COMPRATE DA", da_chi(), true}}};
    return std::vector<Facciata>{STRADA, PASSO, COLLINA, ACQUEDOTTO, ALTO, USATO};
}
const std::vector<Facciata>& facciate() { return letto<std::vector<Facciata>>([] { return tutte_le_facciate(); }); }
// Voltando pagina si passano una dopo l'altra le facciate, e di ognuna tutti i fogli del suo elenco più lungo
struct Foglio_aperto { std::size_t facciata; int foglio; };
const std::vector<Foglio_aperto>& fogli_aperti() {
    return letto<std::vector<Foglio_aperto>>([] {
        std::vector<Foglio_aperto> v;
        const auto& F = facciate();
        for (std::size_t i = 0; i < F.size(); ++i) {
            int quanti = 1;
            for (const auto& colonna : F[i]) for (const Gruppo& g : colonna) quanti = std::max(quanti, fogli_di_un_elenco(g));
            for (int k = 0; k < quanti; ++k) v.push_back({i, k});
        }
        return v;
    });
}
}  // namespace

const std::vector<Garage::Targa>& Garage::targhe() {
    return letto<std::vector<Targa>>([] {
        std::vector<Targa> v;
        std::string serie;
        for (const Obiettivo& o : Obiettivi::del_gioco().tutti) {
            if (o.serie.empty() || o.serie != serie) v.emplace_back();
            v.back().gradi.push_back(&o), serie = o.serie;
        }
        return v;
    });
}

void Garage::premi_diario(Tasto t) {
    const auto p = static_cast<std::size_t>(pagina_);
    const int oriz = t == Tasto::destra ? 1 : t == Tasto::sinistra ? -1 : 0, vert = t == Tasto::giu ? 1 : t == Tasto::su ? -1 : 0;
    const auto gira = [](int& v, int di, int n) { v = n > 0 ? ((v + di) % n + n) % n : 0; };
    const auto ferma = [](int& v, int di, int n) { v = std::clamp(v + di, 0, std::max(0, n - 1)); };
    if (t == Tasto::indietro) { vai(Stanza::piazzale); return; }
    if (t == Tasto::gira_a_destra || t == Tasto::gira_a_sinistra) return gira(pagina_, t == Tasto::gira_a_destra ? 1 : -1, PAGINE);
    switch (pagina_) {
        case STATISTICHE: gira(colonna_[p], oriz, static_cast<int>(partita_.rimessa.size()) + 1), gira(riga_[p], vert, static_cast<int>(fogli_aperti().size())); break;
        case SCHEDA_AUTO: gira(colonna_[p], oriz + vert, static_cast<int>(partita_.rimessa.size())); break;
        case REGISTRO: ferma(riga_[p], vert + oriz * 20, static_cast<int>(partita_.diario.note.size())); break;
        case TELEMETRIA: gira(riga_[p], vert, static_cast<int>(partita_.tracce.tracce().size())), ferma(colonna_[p], oriz * 2, 101); break;
        case OBIETTIVI: ferma(riga_[p], oriz + vert * 16, static_cast<int>(targhe().size())); break;
        default: break;
    }
}

void Garage::disegna_diario(Tela& t) {
    fascia(t, "TACCUINO");
    sfondo(t, interno_, &buio_);
    for (int y = QUADRO; y < 540; ++y) std::fill_n(t.riga(y), W, tinta::INCHIOSTRO);
    // la pagina: carta a righe, il margine rosso, i fori degli anelli; sotto, il bordo delle altre
    t.rettangolo_pieno(SINISTRA + 6, CIMA + 6, DESTRA - SINISTRA, FONDO - CIMA, tinta::NERO), t.rettangolo_pieno(SINISTRA + 3, CIMA + 3, DESTRA - SINISTRA, FONDO - CIMA, PAGLIA * 16 + 10);
    const bool bacheca = pagina_ == OBIETTIVI;
    t.rettangolo_pieno(SINISTRA, CIMA, DESTRA - SINISTRA, FONDO - CIMA, bacheca ? tinta::INCHIOSTRO : CARTA), t.cornice(SINISTRA, CIMA, DESTRA - SINISTRA, FONDO - CIMA, bacheca ? tinta::FUMO : PAGLIA * 16 + 8);
    if (!bacheca) {
        if (pagina_ == TELEMETRIA) {            // carta millimetrata
            for (int x = SINISTRA + 1; x < DESTRA - 1; ++x) if ((x - SINISTRA) % 10 == 0) for (int y = CIMA + 1; y < FONDO - 1; y += (x - SINISTRA) % 50 ? 2 : 1) t.pixel(x, y, RIGHE);
            for (int y = CIMA + 1; y < FONDO - 1; ++y) if ((y - CIMA) % 10 == 0) for (int x = SINISTRA + 1; x < DESTRA - 1; x += (y - CIMA) % 50 ? 2 : 1) t.pixel(x, y, RIGHE);
        } else for (int y = CIMA + 24; y < FONDO - 4; y += RIGA) t.linea_orizzontale(SINISTRA + 1, DESTRA - 2, y, RIGHE);
    }
    int x = SINISTRA + 16;
    for (int i = 0; i < PAGINE; ++i) {
        const bool qui = i == pagina_;
        const int largo = doppio_.misura(PAGINA_NOME[i]) + 26;
        t.rettangolo_pieno(x, qui ? CIMA - 24 : CIMA - 21, largo, qui ? 25 : 21, qui ? bacheca ? tinta::INCHIOSTRO : CARTA : PAGLIA * 16 + 9);
        t.linea_verticale(x, CIMA - 22, CIMA - 1, PAGLIA * 16 + 6), t.linea_verticale(x + largo - 1, CIMA - 22, CIMA - 1, PAGLIA * 16 + 6), t.linea_orizzontale(x + 1, x + largo - 2, qui ? CIMA - 25 : CIMA - 22, PAGLIA * 16 + 6);
        doppio_.disegna(t, x + largo / 2, CIMA - 18, PAGINA_NOME[i], qui && bacheca ? tinta::AVORIO : qui ? PENNA : TERRA * 16 + 3, Allinea::centro);
        zona({x, CIMA - 24, largo, 24}, [this, i] { pagina_ = i; });
        x += largo + 4;
    }
    switch (pagina_) {
        case STATISTICHE: pagina_statistiche(t); break;
        case SCHEDA_AUTO: pagina_auto(t); break;
        case REGISTRO: pagina_registro(t); break;
        case TELEMETRIA: pagina_telemetria(t); break;
        default: pagina_obiettivi(t); break;
    }
}

// ---------------------------------------------------------------- statistiche

void Garage::pagina_statistiche(Tela& t) {
    const int quale = std::min(colonna_[STATISTICHE], static_cast<int>(partita_.rimessa.size()));
    const std::string modello = quale ? partita_.rimessa[static_cast<std::size_t>(quale - 1)].tipo->id : "";
    doppio_.disegna(t, SINISTRA + 24, CIMA + 8, quale ? grande_scritto(partita_.rimessa[static_cast<std::size_t>(quale - 1)].tipo->modello.nome) : "TUTTA LA PARTITA", CORREZIONE);
    piccolo_.disegna(t, DESTRA - 24, CIMA + 12, std::to_string(quale + 1) + " DI " + std::to_string(partita_.rimessa.size() + 1), MATITA, Allinea::destra);
    const Foglio_aperto& aperto = fogli_aperti()[std::min(static_cast<std::size_t>(std::max(0, riga_[STATISTICHE])), fogli_aperti().size() - 1)];
    const auto vale = [&](const Misura& m) {
        const std::string chiave = m.conta;
        return chiave.back() == '*' ? partita_.diario.quanto(modello.empty() ? chiave : modello + "|" + chiave) : partita_.diario.di(modello, chiave);
    };
    int x = SINISTRA + 24;
    for (const auto& colonna : facciate()[aperto.facciata]) {
        int y = CIMA + 24 + 2 * RIGA - 10;
        for (const Gruppo& g : colonna) {
            const int tutte = static_cast<int>(g.misure.size()), fogli = fogli_di_un_elenco(g);
            piccolo_.disegna(t, x, y, g.nome, BLU), t.linea_orizzontale(x, x + INTERO, y + 9, BLU);
            if (g.elenco) piccolo_.disegna(t, x + INTERO, y, std::to_string(std::count_if(g.misure.begin(), g.misure.end(), [&](const Misura& m) { return vale(m) > 0; })) + " SU " + std::to_string(tutte), BLU, Allinea::destra);
            y += RIGA;
            const int da = std::min(aperto.foglio, fogli - 1) * 2 * ALTE, n = std::min(tutte - da, fogli > 1 ? 2 * ALTE : tutte);
            const int meta = fogli > 1 ? ALTE : n >= ALTE ? (n + 1) / 2 : n, largo = tutte >= ALTE ? MEZZO : INTERO;   // un elenco lungo va su due mezze colonne; uno più lungo ancora continua sul foglio dopo
            for (int i = 0; i < n; ++i) {
                const Misura& m = g.misure[static_cast<std::size_t>(da + i)];
                const int xi = x + i / meta * (INTERO - largo), yi = y + i % meta * RIGA;
                const double v = vale(m);
                const std::string u = m.unita;
                piccolo_.disegna(t, xi, yi, m.nome, PENNA);
                const std::string f = v == 0 ? "-" : u == "t" ? durata(v) : u == "$" ? "$" + conto(v) : conto(v * m.fattore, m.decimali) + (u.empty() ? "" : " " + grande_scritto(u));
                piccolo_.disegna(t, xi + largo, yi, f, v == 0 ? MATITA : PENNA, Allinea::destra);
                for (int k = xi + piccolo_.misura(m.nome) + 8; k < xi + largo - 6 - piccolo_.misura(f); k += 4) t.pixel(k, yi + 6, MATITA);   // i puntini che portano al numero
            }
            y += meta * RIGA;
            if (fogli > 1) {
                piccolo_.disegna(t, x + INTERO, y, "DA " + std::to_string(da + 1) + " A " + std::to_string(da + n) + (da + n < tutte ? ", CONTINUA" : ""), CORREZIONE, Allinea::destra);
                zona({x + INTERO - MEZZO, y - 3, MEZZO, RIGA}, [this] { premi_diario(Tasto::giu); });
            }
            y += RIGA;
        }
        x += 304;
    }
    aiuto(t, "{sinistra}{destra} AUTO   {su}{giu} STRADA, PASSO, COLLINA, ACQUEDOTTO, PASSO ALTO, USATO   {gira_sinistra}{gira_destra} PAGINA   {indietro} PIAZZALE");
}

// ---------------------------------------------------------------- la scheda di un'auto

void Garage::pagina_auto(Tela& t) {
    const Esemplare& e = partita_.rimessa[static_cast<std::size_t>(std::min(colonna_[SCHEDA_AUTO], static_cast<int>(partita_.rimessa.size()) - 1))];
    const Catalogo& c = e.tipo->catalogo;
    const Scheda s = e.scheda(e.montati);
    const auto foglio = fogli_di(e.tipo->id);
    const float misura = std::min(scala_sprite::misura(1), 372.0f / static_cast<float>(s.telaio.lunghezza));
    const auto v = foglio->scegli(false, 90, misura);
    const Tinte tinte = tinte_auto(palette_, e.tipo->modello, e.colore, VERNICE_A, e.veste(e.stile), e.ruote(), vere());
    Posa_sprite p;
    p.scala = misura / v.misura, p.y = CIMA + 176;
    p.x = SINISTRA + 227 + (static_cast<float>(v.vista->scocca.ax) - static_cast<float>(v.vista->scocca.w) / 2) * p.scala;
    // una fotografia attaccata con due strisce di carta gommata
    t.rettangolo_pieno(SINISTRA + 18, CIMA + 32, 418, 166, tinta::BIANCO), t.cornice(SINISTRA + 18, CIMA + 32, 418, 166, PAGLIA * 16 + 8);
    for (int y = 0; y < 150; ++y) std::fill_n(t.riga(CIMA + 40 + y) + SINISTRA + 26, 402, static_cast<std::uint8_t>(y < 112 ? CIELO * 16 + 13 - y / 22 : ASFALTO * 16 + 9 - (y - 112) / 13));
    t.imposta_ritaglio({SINISTRA + 26, CIMA + 40, 402, 150});
    incolla(t, *v.foglio, v.vista->ruote(e.ruote()), p, tinte, ombra_), incolla(t, *v.foglio, v.vista->cassa(false, e.capote()), p, tinte, ombra_), t.togli_ritaglio();
    t.rettangolo_pieno(SINISTRA + 6, CIMA + 26, 44, 13, PAGLIA * 16 + 11), t.rettangolo_pieno(SINISTRA + 404, CIMA + 26, 44, 13, PAGLIA * 16 + 11);
    doppio_.disegna(t, SINISTRA + 24, CIMA + 8, grande_scritto(e.tipo->modello.nome), CORREZIONE);
    piccolo_.disegna(t, DESTRA - 24, CIMA + 12, std::to_string(colonna_[SCHEDA_AUTO] + 1) + " DI " + std::to_string(partita_.rimessa.size()), MATITA, Allinea::destra);

    const Numeri& n = banco_.chiedi(e.chiave(e.montati), s);
    const auto riga = [&](int x, int largo, int y, const std::string& nome, const std::string& valore, std::uint8_t tono = PENNA) {
        piccolo_.disegna(t, x, y, nome, PENNA), piccolo_.disegna(t, x + largo, y, valore, tono, Allinea::destra);
        for (int k = x + piccolo_.misura(nome) + 8; k < x + largo - 6 - piccolo_.misura(valore); k += 4) t.pixel(k, y + 6, MATITA);
    };
    const auto titolo = [&](int x, int largo, int y, const char* nome) { piccolo_.disegna(t, x, y, nome, BLU), t.linea_orizzontale(x, x + largo, y + 9, BLU); };
    const int prima = CIMA + 24 + 2 * RIGA - 10, x1 = SINISTRA + 24, x2 = SINISTRA + 462, x3 = SINISTRA + 694, l1 = 412, l2 = 212, l3 = 202;
    const Diario& d = partita_.diario;
    const std::string& id = e.tipo->id;
    int y = prima;
    titolo(x2, l2, y, "COM'È ADESSO"), y += RIGA;
    const auto speso = [&](double q) { return "$" + conto(q); };
    for (const auto& [nome, valore] : std::vector<std::pair<std::string, std::string>>{
             {"COLORE", grande_scritto(e.colore)}, {"POTENZA", numero(n.cv) + " CV A " + conto(std::round(n.giri_cv / 50) * 50)}, {"COPPIA", numero(n.nm) + " NM A " + conto(std::round(n.giri_nm / 50) * 50)}, {"PESO", conto(n.kg) + " KG"},
             {"0-100", n.pronti ? numero(n.t100, 1) + " S" : "…"}, {"400 METRI", n.pronti ? numero(n.t400, 1) + " S" : "…"}, {"MASSIMA", n.pronti ? numero(n.massima) + " KM/H" : "…"}, {"PEZZI NON DI SERIE", std::to_string(e.modifiche())},
             {"LAVORI DI STILE", std::to_string(std::count_if(e.stile.begin(), e.stile.end(), [](int q) { return q != 0; }))}})
        riga(x2, l2, y, nome, valore), y += RIGA;
    y += RIGA, titolo(x2, l2, y, "CON QUEST'AUTO"), y += RIGA;
    for (const auto& [nome, valore] : std::vector<std::pair<std::string, std::string>>{
             {"CHILOMETRI", conto(e.km, 1)}, {"QUARTO DI MIGLIO", e.record > 0 ? numero(e.record, 2) + " S" : "-"}, {"USCITA", e.record > 0 ? numero(e.record_kmh, 1) + " KM/H" : "-"}, {"VINTE E PERSE", conto(d.di(id, "vinte")) + " - " + conto(d.di(id, "perse"))},
             {"VELOCITÀ MASSIMA", d.di(id, "kmh_max") > 0 ? numero(d.di(id, "kmh_max")) + " KM/H" : "-"}, {"IN CURVA", d.di(id, "g_curva_max") > 0 ? numero(d.di(id, "g_curva_max"), 2) + " G" : "-"}, {"CAMBIATE", conto(d.di(id, "cambiate"))},
             {"SPESI IN PEZZI", speso(d.di(id, "spesa_pezzi"))}, {"IN OFFICINA E RICAMBI", speso(d.di(id, "spesa_officina"))}, {"IN STILE", speso(d.di(id, "spesa_stile"))}, {"IN BENZINA", speso(d.di(id, "spesa_benzina"))}})
        riga(x2, l2, y, nome, valore), y += RIGA;
    y = prima, titolo(x3, l3, y, "PEZZI MONTATI"), y += RIGA;
    for (std::size_t i = 0; i < c.pezzi.size() && y < FONDO - RIGA; ++i) {   // in blu quelli scelti, a matita quelli di fabbrica
        const int k = e.montati.pezzi[i];
        std::string nome = c.pezzi[i].nome, scelta = c.pezzi[i].scelte[static_cast<std::size_t>(k)].nome;
        const int posto = l3 - 8;
        while (nome.size() > 3 && piccolo_.misura(nome) > posto / 2 - 6) nome.pop_back();
        while (scelta.size() > 3 && piccolo_.misura(scelta) > posto - piccolo_.misura(nome)) scelta.pop_back();
        riga(x3, l3, y, nome, scelta, k ? BLU : MATITA), y += RIGA;
    }
    // sotto la fotografia: usura a sinistra, tarature a destra
    const int meta = l1 / 2 - 8;
    y = CIMA + 24 + 13 * RIGA + 4, titolo(x1, meta, y, "CONSUMO"), titolo(x1 + meta + 16, meta, y, "TARATURE");
    int yy = y + RIGA;
    for (std::size_t i = 0; i < c.ricambi.size(); ++i) {
        std::string nome = c.ricambi[i].nome;
        while (piccolo_.misura(nome) > 118) nome.pop_back();
        piccolo_.disegna(t, x1, yy, nome, PENNA);
        const double u = e.montati.usura[i];
        t.cornice(x1 + 124, yy, 40, 8, PENNA), t.rettangolo_pieno(x1 + 126, yy + 2, I(36 * std::min(1.0, u)), 4, u > 0.7 ? CORREZIONE : BLU);
        piccolo_.disegna(t, x1 + meta, yy, numero(u * 100) + "%", u > 0.7 ? CORREZIONE : PENNA, Allinea::destra), yy += RIGA;
    }
    yy = y + RIGA;
    for (std::size_t i = 0; i < c.tarature.size(); ++i) {
        const Taratura& r = c.tarature[i];
        if (!c.va_bene(r.vuole, e.montati)) continue;
        std::string nome = r.nome;
        while (piccolo_.misura(nome) > 124) nome.pop_back();
        riga(x1 + meta + 16, meta, yy, nome, r.scritto(e.montati.tarature[i]), e.montati.tarature[i] == r.di_serie() ? MATITA : BLU), yy += RIGA;
    }
    aiuto(t, "{sinistra}{destra} AUTO   {gira_sinistra}{gira_destra} PAGINA   {indietro} PIAZZALE");
}

// ---------------------------------------------------------------- il registro

void Garage::pagina_registro(Tela& t) {
    const auto& note = partita_.diario.note;
    doppio_.disegna(t, SINISTRA + 24, CIMA + 8, note.empty() ? "ANCORA NIENTE DA RACCONTARE" : "CHE COSA È SUCCESSO", CORREZIONE);
    t.linea_verticale(SINISTRA + 104, CIMA + 26, FONDO - 2, LUCI * 16 + 4);
    const int da = std::min(riga_[REGISTRO], std::max(0, static_cast<int>(note.size()) - 1));
    int y = CIMA + 24 + 2 * RIGA - 10, prima = -1;
    for (int i = da; i < static_cast<int>(note.size()) && y < FONDO - RIGA; ++i, y += RIGA) {   // la più nuova in cima
        const auto& n = note[note.size() - 1 - static_cast<std::size_t>(i)];
        if (n.giorno != prima) piccolo_.disegna(t, SINISTRA + 24, y, "GIORNO " + std::to_string(n.giorno), BLU), prima = n.giorno;
        const std::uint8_t tono = n.tipo == "obiettivo" ? CORREZIONE : n.tipo == "gara" ? BLU : PENNA;
        piccolo_.disegna(t, SINISTRA + 116, y, grande_scritto(n.tipo), MATITA), piccolo_.disegna(t, SINISTRA + 196, y, n.testo, tono);
    }
    if (!note.empty()) piccolo_.disegna(t, DESTRA - 24, CIMA + 12, std::to_string(da + 1) + " DI " + std::to_string(note.size()), MATITA, Allinea::destra);
    aiuto(t, "{su}{giu} SCORRI   {sinistra}{destra} VENTI RIGHE   {gira_sinistra}{gira_destra} PAGINA   {indietro} PIAZZALE");
}

// ---------------------------------------------------------------- la telemetria

void Garage::pagina_telemetria(Tela& t) {
    const auto& tutte = partita_.tracce.tracce();
    if (tutte.empty()) {
        doppio_.disegna(t, W / 2, 270, "NESSUNA TRACCIA: IL REGISTRATORE PARTE CON L'AUTO", CORREZIONE, Allinea::centro);
        return aiuto(t, "{gira_sinistra}{gira_destra} PAGINA   {indietro} PIAZZALE");
    }
    const int q = std::min(riga_[TELEMETRIA], static_cast<int>(tutte.size()) - 1);
    const Traccia& a = tutte[static_cast<std::size_t>(q)];
    const Traccia* meglio = nullptr;            // la gara migliore dello stesso modello, a matita rossa
    const auto strada = [](const Traccia& x) { return x.titolo.starts_with("COLLINA") ? std::string("COLLINA") : x.titolo.starts_with("PASSO ") || x.titolo.starts_with("ACQUEDOTTO ") ? x.titolo.substr(0, x.titolo.find(" CONTRO ")) : std::string(); };
    const bool monte = !strada(a).empty(), metro = a.gara || monte;   // sul Passo e sulla Collina si confronta la stessa strada, nello stesso verso, con qualunque auto
    for (const Traccia& x : tutte)
        if (&x != &a && x.tempo > 0 && x.punti.size() > 1 && (monte ? strada(x) == strada(a) : a.gara && x.gara && x.modello == a.modello) && (!meglio || x.tempo < meglio->tempo)) meglio = &x;
    int y = CIMA + 10;
    for (int i = 0; i < static_cast<int>(tutte.size()); ++i, y += 27) {
        const Traccia& x = tutte[static_cast<std::size_t>(i)];
        if (i == q) t.rettangolo_pieno(SINISTRA + 8, y - 4, 214, 25, CIELO * 16 + 14), t.cornice(SINISTRA + 8, y - 4, 214, 25, BLU);
        std::string titolo = x.titolo;
        while (piccolo_.misura(titolo) > 200) titolo.pop_back();
        piccolo_.disegna(t, SINISTRA + 14, y, titolo, &x == meglio ? CORREZIONE : PENNA);
        const auto tipo = std::find_if(partita_.rimessa.begin(), partita_.rimessa.end(), [&](const Esemplare& e) { return e.tipo->id == x.modello; });
        std::string sotto = tipo == partita_.rimessa.end() ? x.modello : grande_scritto(tipo->tipo->modello.nome);
        while (piccolo_.misura(sotto) > 116 && sotto.find(' ') != std::string::npos) sotto.resize(sotto.rfind(' '));   // via l'anno, poi la versione: mai una parola a metà
        piccolo_.disegna(t, SINISTRA + 14, y + 10, sotto, MATITA), piccolo_.disegna(t, SINISTRA + 216, y + 10, "G" + std::to_string(x.giorno) + (x.tempo > 0 ? "  " + (x.gara ? numero(x.tempo, 2) + " S" : strada(x).empty() ? durata(x.tempo) : minuti(x.tempo, 2)) : ""), MATITA, Allinea::destra);
        zona({SINISTRA + 8, y - 4, 214, 25}, [this, i] { riga_[TELEMETRIA] = i; });
    }
    if (a.punti.size() < 2) return aiuto(t, "TRACCIA TROPPO CORTA   {su}{giu} USCITA   {indietro} PIAZZALE");

    const auto ascissa = [&](const Campione& c) { return metro ? static_cast<double>(c.metri) : static_cast<double>(c.t); };
    const double x_da = ascissa(a.punti.front()), x_a = std::max(x_da + 1, ascissa(a.punti.back()));
    const int g0 = SINISTRA + 280, g1 = DESTRA - 18;
    const auto campione = [&](const Traccia& x, double dove) -> const Campione& {
        const auto i = std::lower_bound(x.punti.begin(), x.punti.end(), dove, [&](const Campione& c, double v) { return ascissa(c) < v; });
        return i == x.punti.end() ? x.punti.back() : *i;
    };
    struct Serie { const char *nome, *unita; float Campione::* cosa; std::uint8_t tono; int decimali; };
    struct Striscia { double basso, alto; int h; std::vector<Serie> serie; };
    float kmh = 60, giri = 4000, acqua = 100;
    for (const Traccia* x : {&a, meglio}) if (x) for (const Campione& c : x->punti) kmh = std::max(kmh, c.kmh), giri = std::max(giri, c.giri), acqua = std::max({acqua, c.acqua, c.freni});
    const std::vector<Striscia> strisce{
        {0, std::ceil(kmh / 20) * 20, 116, {{"VELOCITÀ", "KM/H", &Campione::kmh, BLU, 0}}},
        {0, std::ceil(giri / 1000) * 1000, 84, {{"MOTORE", "GIRI", &Campione::giri, CIPRESSO * 16 + 5, 0}}},
        {0, 1, 36, {{"GAS", "", &Campione::gas, CIPRESSO * 16 + 7, 2}, {"FRENO", "", &Campione::freno, CORREZIONE, 2}}},
        {-1.2, 1.2, 70, {{"AVANTI", "G", &Campione::ax, BLU, 2}, {"DI LATO", "G", &Campione::ay, LUCI * 16 + 6, 2}}},
        {0, std::ceil(acqua / 50) * 50, 36, {{"ACQUA", "°C", &Campione::acqua, MARE * 16 + 7, 0}, {"FRENI", "°C", &Campione::freni, CORREZIONE, 0}}}};
    const double dove = x_da + (x_a - x_da) * std::clamp(colonna_[TELEMETRIA], 0, 100) / 100.0;
    const Campione &qui = campione(a, dove);
    y = CIMA + 22;
    for (const Striscia& s : strisce) {
        const auto py = [&](double v) { return y + s.h - I(s.h * (std::clamp(v, s.basso, s.alto) - s.basso) / (s.alto - s.basso)); };
        t.linea_orizzontale(g0, g1, y + s.h, PENNA), t.linea_verticale(g0, y, y + s.h, PENNA);
        if (s.basso < 0) t.linea_orizzontale(g0, g1, py(0), MATITA);
        piccolo_.disegna(t, g0 - 5, y - 3, numero(s.alto, s.alto < 5 ? 1 : 0), MATITA, Allinea::destra), piccolo_.disegna(t, g0 - 5, y + s.h - 4, numero(s.basso, s.basso < 0 ? 1 : 0), MATITA, Allinea::destra);
        const auto traccia = [&](const Traccia& x, float Campione::* cosa, std::uint8_t tono, bool intera) {
            int prima = py(static_cast<double>(campione(x, x_da).*cosa));
            for (int px = g0 + 1; px <= g1; ++px) {
                const int ora = py(static_cast<double>(campione(x, x_da + (x_a - x_da) * (px - g0) / (g1 - g0)).*cosa));
                if (intera || px % 4 < 2) t.linea_verticale(px, std::min(prima, ora), std::max(prima, ora), tono);
                prima = ora;
            }
        };
        if (meglio) for (const Serie& k : s.serie) traccia(*meglio, k.cosa, MATITA, false);
        int tx = g0 + 6;
        for (const Serie& k : s.serie) {
            traccia(a, k.cosa, k.tono, true);
            tx = piccolo_.disegna(t, tx, y - 10, std::string(k.nome) + " " + conto(static_cast<double>(qui.*k.cosa), k.decimali) + (*k.unita ? " " : "") + k.unita, k.tono) + 16;
        }
        if (s.serie[0].cosa == &Campione::giri) piccolo_.disegna(t, tx, y - 10, qui.marcia < 0 ? "RETRO" : qui.marcia == 0 ? "FOLLE" : std::to_string(qui.marcia) + "a MARCIA", PENNA);
        y += s.h + 15;
    }
    const int cx = g0 + I((g1 - g0) * (dove - x_da) / (x_a - x_da));
    for (int k = CIMA + 22; k < y - 15; ++k) if (k % 3) t.pixel(cx, k, CORREZIONE);
    const std::string posto = metro ? numero(static_cast<double>(qui.metri - a.punti.front().metri)) + " M,  " + numero(static_cast<double>(qui.t - a.punti.front().t), 2) + " S" : durata(static_cast<double>(qui.t)) + " " + std::to_string(static_cast<int>(qui.t) % 60) + " S,  " + numero(static_cast<double>(qui.metri) / 1000, 2) + " KM";
    piccolo_.disegna(t, g1, CIMA + 8, posto + (meglio ? "   TRATTEGGIO: LA MIGLIORE, " + (monte ? minuti(meglio->tempo, 2) : numero(meglio->tempo, 2) + " S") : ""), PENNA, Allinea::destra);
    zona({g0, CIMA + 22, g1 - g0, FONDO - CIMA - 24}, [this] { colonna_[TELEMETRIA] = (colonna_[TELEMETRIA] + 10) % 101; });
    aiuto(t, "{su}{giu} USCITA   {sinistra}{destra} SPOSTA IL CURSORE   {gira_sinistra}{gira_destra} PAGINA   {indietro} PIAZZALE");
}

// ---------------------------------------------------------------- gli obiettivi

void Garage::pagina_obiettivi(Tela& t) {
    if (!traguardi_.ha("ignota")) traguardi_ = FoglioCose::carica(std::string(OCTANE_DATI) + "/sprite/traguardi");
    const auto& T = targhe();
    const Diario& d = partita_.diario;
    const int scelta = std::min(riga_[OBIETTIVI], static_cast<int>(T.size()) - 1), IN_RIGA = 16, LARGA = 57, RIGHE_VISTE = 5;
    const Tinte uguali = tinte_uguali(), spento = palette_.ombra(0.24);
    const auto disegna = [&](const std::string& nome, float x, float y, float scala, const Tinte& come) {
        Posa_sprite p;
        p.x = x, p.y = y;
        traguardi_.incolla(t, traguardi_.trova(traguardi_.ha(nome) ? nome : "ignota"), scala, p, come, ombra_);
    };
    // di una serie si vede il grado raggiunto; sotto il primo, la targa è spenta e si accende dal basso
    const auto targa = [&](const Targa& g, float x, float y, float scala) {
        const Obiettivo* fatto = nullptr;
        for (const Obiettivo* o : g.gradi) if (d.raggiunto(o->id)) fatto = o;
        const Obiettivo& primo = *g.gradi[0];
        const auto nome = [](const Obiettivo& o) { return o.serie.empty() ? o.id : o.serie + "_" + std::to_string(o.grado); };
        if (fatto) return disegna(nome(*fatto), x, y, scala, uguali);
        if (primo.segreto) return disegna("ignota", x, y, scala, uguali);
        disegna(nome(primo), x, y, scala, spento);
        const int alto = I(48 * static_cast<double>(scala) * d.avanzamento(primo));
        if (alto < 2) return;
        t.imposta_ritaglio({static_cast<int>(x) - 48, static_cast<int>(y + 24 * scala) - alto, 96, alto});
        disegna(nome(primo), x, y, scala, uguali), t.togli_ritaglio();
    };
    const int prima_riga = std::clamp(scelta / IN_RIGA - 2, 0, std::max(0, (static_cast<int>(T.size()) + IN_RIGA - 1) / IN_RIGA - RIGHE_VISTE));
    for (int i = prima_riga * IN_RIGA; i < std::min(static_cast<int>(T.size()), (prima_riga + RIGHE_VISTE) * IN_RIGA); ++i) {
        const Targa& g = T[static_cast<std::size_t>(i)];
        const int x = SINISTRA + 4 + i % IN_RIGA * LARGA, y = CIMA + 6 + (i / IN_RIGA - prima_riga) * 62;
        if (i == scelta) t.rettangolo_pieno(x, y, LARGA - 1, 61, tinta::BOTTIGLIA), t.cornice(x, y, LARGA - 1, 61, tinta::TURCHESE);
        targa(g, static_cast<float>(x + 28), static_cast<float>(y + 27), 1);
        for (std::size_t k = 0; k < g.gradi.size() && g.gradi.size() > 1; ++k) t.rettangolo_pieno(x + 9 + static_cast<int>(k) * 10, y + 54, 8, 3, d.raggiunto(g.gradi[k]->id) ? METALLO[k] : tinta::NOTTE);
        zona({x, y, LARGA - 1, 61}, [this, i] { riga_[OBIETTIVI] = i; });
    }
    // il cartellino di quello scelto
    const Targa& g = T[static_cast<std::size_t>(scelta)];
    const Obiettivo* prossimo = g.gradi.back();
    for (auto q = g.gradi.rbegin(); q != g.gradi.rend(); ++q) if (!d.raggiunto((*q)->id)) prossimo = *q;
    const bool fatto = d.raggiunto(prossimo->id), segreto = prossimo->segreto && !fatto;
    const int y = CIMA + 324;
    t.linea_orizzontale(SINISTRA + 8, DESTRA - 9, y - 4, tinta::FUMO);
    targa(g, SINISTRA + 62, static_cast<float>(y + 54), 2);
    const auto& cat = Obiettivi::del_gioco().categorie;
    const auto c = std::find_if(cat.begin(), cat.end(), [&](const auto& x) { return x.first == prossimo->categoria; });
    const int dopo = doppio_.disegna(t, SINISTRA + 124, y + 4, segreto ? "???" : grande_scritto(prossimo->nome), tinta::AVORIO);
    piccolo_.disegna(t, dopo + 14, y + 10, std::string(GRADO[prossimo->grado]) + "   " + (c == cat.end() ? "" : grande_scritto(c->second)), METALLO[prossimo->grado]);
    int riga = y + 26;
    for (const std::string& r : a_capo(doppio_, segreto ? "Non si sa finché non succede." : prossimo->testo, 640)) doppio_.disegna(t, SINISTRA + 124, riga, r, tinta::SABBIA), riga += 17;
    if (fatto) piccolo_.disegna(t, SINISTRA + 124, y + 68, "RAGGIUNTO IL GIORNO " + std::to_string(d.sbloccati.at(prossimo->id)), tinta::TURCHESE);
    else if (!segreto) {
        const double ora = d.quanto(prossimo->conta), a = d.avanzamento(*prossimo);
        const int dec = prossimo->soglia < 100 && (std::floor(prossimo->soglia) != prossimo->soglia || std::floor(ora) != ora) ? 1 : 0;
        t.rettangolo_pieno(SINISTRA + 124, y + 66, 420, 12, tinta::NOTTE), t.cornice(SINISTRA + 124, y + 66, 420, 12, tinta::FUMO), t.rettangolo_pieno(SINISTRA + 126, y + 68, I(416 * a), 8, METALLO[prossimo->grado]);
        piccolo_.disegna(t, SINISTRA + 554, y + 68, (ora == 0 ? "-" : conto(ora, dec)) + (prossimo->sotto ? " → " : " / ") + conto(prossimo->soglia, dec), tinta::GRIGIO);
    }
    if (g.gradi.size() > 1) {                   // i quattro gradi, con il giorno
        int gx = SINISTRA + 124;
        for (const Obiettivo* o : g.gradi) {
            const bool si = d.raggiunto(o->id);
            t.rettangolo_pieno(gx, y + 88, 9, 9, si ? METALLO[o->grado] : tinta::NOTTE), t.cornice(gx, y + 88, 9, 9, METALLO[o->grado]);
            gx = piccolo_.disegna(t, gx + 14, y + 89, grande_scritto(o->nome) + (si ? ", GIORNO " + std::to_string(d.sbloccati.at(o->id)) : ""), si ? tinta::AVORIO : tinta::GRIGIO) + 18;
        }
    }
    const auto tutti = Obiettivi::del_gioco().tutti.size();
    doppio_.disegna(t, DESTRA - 14, y + 4, std::to_string(d.sbloccati.size()) + "/" + std::to_string(tutti), tinta::TURCHESE, Allinea::destra);
    piccolo_.disegna(t, DESTRA - 14, y + 24, "OBIETTIVI", tinta::GRIGIO, Allinea::destra);
    aiuto(t, "{su}{giu}{sinistra}{destra} SCEGLI   {gira_sinistra}{gira_destra} PAGINA   {indietro} PIAZZALE");
}

}  // namespace octane
