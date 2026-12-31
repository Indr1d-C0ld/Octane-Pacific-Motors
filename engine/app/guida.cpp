#include "guida.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <map>
#include <mutex>
#include <numbers>
#include <stdexcept>

#include "grafica/acquedotto.hpp"
#include "grafica/costa.hpp"
#include "grafica/collina.hpp"
#include "grafica/passo.hpp"
#include "grafica/passoalto.hpp"
#include "grafica/pista.hpp"
#include "grafica/rumore.hpp"
#include "grafica/dati.hpp"
#include "impostazioni.hpp"

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr float PIG = std::numbers::pi_v<float>;
float F(double v) { return static_cast<float>(v); }
bool fuori(const Luogo& l, float d) { return d < l.ripresa().fuori_destra || d > l.ripresa().fuori_sinistra; }
// La vista di fianco, sempre alla stessa distanza dalla corsia di chi gioca: da soli si guarda da sinistra; con un rivale da destra, così sta dietro e non copre
float occhio_di_fianco(const Luogo& l, bool da_destra) { return l.ripresa().corsia_mia + (da_destra ? -1.0f : 1.0f) * l.ripresa().fianco; }

std::unique_ptr<Luogo> apri(const std::string& nome, const Percorso& p) {
    if (nome == "litoranea") return std::make_unique<Costa>(p, 1965);
    if (nome == "pista") return std::make_unique<Pista>(p, 1965);
    if (nome == Collina::NOME) return std::make_unique<Collina>(Collina::leggi(DATI + "/luoghi"));
    if (Acquedotto::e_un_acquedotto(nome)) return std::make_unique<Acquedotto>(Acquedotto::leggi(nome, DATI + "/luoghi"));
    if (PassoAlto::e_il_passo_alto(nome)) return std::make_unique<PassoAlto>(PassoAlto::giornata_di(nome, DATI + "/luoghi"));
    if (Passo::e_un_passo(nome)) return std::make_unique<Passo>(Passo::giornata_di(nome, DATI + "/luoghi"));
    throw std::runtime_error("luogo sconosciuto «" + nome + "»");
}
Percorso percorso_di(const std::string& luogo) {
    if (PassoAlto::e_il_passo_alto(luogo)) return PassoAlto::giornata_di(luogo, DATI + "/luoghi").strada;
    return Passo::e_un_passo(luogo) ? Passo::giornata_di(luogo, DATI + "/luoghi").strada : Percorso::carica(DATI + "/luoghi/" + (Acquedotto::e_un_acquedotto(luogo) ? "acquedotto" : luogo) + ".toml");
}
std::string maiuscole(std::string s) {
    for (char& c : s) c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
    return s;
}
}  // namespace

// ---------------------------------------------------------------- il mezzo

Allestimento Allestimento::di_serie(const std::string& id, const std::string& colore) {
    Allestimento a;
    a.id = id, a.scheda = Scheda::carica(dato(DATI + "/auto/" + id + ".toml")), a.colore = colore;
    const Catalogo c = Catalogo::carica(DATI + "/officina/" + id + ".toml");
    a.voce = octane::voce(c, c.di_serie(), a.scheda);
    return a;
}

namespace {
struct Guardate {
    std::mutex m;
    std::map<std::string, std::weak_ptr<const FoglioAuto>> tutte;   // anche quelle che tiene qualcun altro
    std::vector<std::shared_ptr<const FoglioAuto>> ultime;          // l'ultima guardata in fondo
};
Guardate& guardate() { static Guardate g; return g; }
}  // namespace

std::shared_ptr<const FoglioAuto> fogli_di(const std::string& id) {
    Guardate& g = guardate();
    const std::lock_guard blocco(g.m);
    const std::string chiave = std::to_string(giro_dati()) + " " + id;
    const auto c = g.tutte.find(chiave);
    auto f = c == g.tutte.end() ? nullptr : c->second.lock();
    if (const auto q = std::find(g.ultime.begin(), g.ultime.end(), f); f && q != g.ultime.end()) return std::rotate(q, q + 1, g.ultime.end()), f;
    if (g.ultime.size() >= AUTO_PRONTE) g.ultime.erase(g.ultime.begin());   // prima si fa posto, poi si legge
    if (!f) {
        std::erase_if(g.tutte, [](const auto& x) { return x.second.expired(); });
        g.tutte[chiave] = f = std::make_shared<const FoglioAuto>(FoglioAuto::apri(DATI + "/sprite/auto/" + id));
    }
    g.ultime.push_back(f);
    return f;
}

std::size_t fogli_in_memoria() {
    Guardate& g = guardate();
    const std::lock_guard blocco(g.m);
    return static_cast<std::size_t>(std::count_if(g.tutte.begin(), g.tutte.end(), [](const auto& x) { return !x.second.expired(); }));
}

std::shared_ptr<const FoglioAuto> fogli_interi(const std::string& id) {
    static std::mutex m;
    static std::vector<std::pair<std::string, std::shared_ptr<const FoglioAuto>>> ultimi;   // l'ultimo usato in fondo
    const std::lock_guard blocco(m);
    const std::string chiave = std::to_string(giro_dati()) + " " + id;
    if (const auto q = std::find_if(ultimi.begin(), ultimi.end(), [&](const auto& x) { return x.first == chiave; }); q != ultimi.end()) {
        std::rotate(q, q + 1, ultimi.end());
        return ultimi.back().second;
    }
    if (ultimi.size() >= 2) ultimi.erase(ultimi.begin());   // prima si fa posto, poi si legge
    ultimi.emplace_back(chiave, std::make_shared<const FoglioAuto>(FoglioAuto::carica(DATI + "/sprite/auto/" + id)));
    return ultimi.back().second;
}

Tinte tinte_auto(Palette& p, const ModelloAuto& m, const std::string& nome, Rampa banco, const std::vector<Veste>& veste, int cerchi, Vere vere) {   // i fogli sono dipinti con VERNICE_A e VERNICE_C
    const auto c = std::find_if(m.colori.begin(), m.colori.end(), [&](const auto& x) { return x.first == nome; });
    if (c == m.colori.end()) throw std::runtime_error(m.nome + ": colore sconosciuto «" + nome + "»");
    p.vernicia(banco, c->second);
    Tinte t = tinte_uguali();
    const auto copia = [&](Rampa segno, int rampa) { for (std::size_t i = 0; i < 16; ++i) t[static_cast<std::size_t>(segno) * 16 + i] = static_cast<std::uint8_t>(rampa * 16 + static_cast<int>(i)); };
    // Che cosa vuole ogni zona: come esce di fabbrica, poi come l'ha voluta chi guida. Chi non è qui segue la carrozzeria
    std::map<Rampa, Rgb> vuole{{VERNICE_C, m.seconda}};
    std::vector<Rampa> come_lei{VERNICE_A};
    if (m.scoperta) vuole[zona::TETTO] = m.capote;
    if (m.livrea) vuole[zona::LIVREA] = *m.livrea;
    if (m.fianchi) vuole[zona::FIANCHI] = *m.fianchi;
    if (m.sedili) vuole[zona::SEDILI] = *m.sedili;
    if (m.fascia == "rossa") vuole[zona::FASCIA] = {190, 30, 30};
    else std::fill_n(t.begin() + zona::FASCIA * 16, 16, static_cast<std::uint8_t>(m.fascia == "nera" ? VETRO * 16 + 2 : NEUTRO * 16 + 14));
    copia(zona::VETRI, VETRO), copia(zona::SEDILI, VETRO), copia(zona::BORCHIE, CROMO), copia(zona::CERCHI, CROMO);
    if (m.ruota.verniciata && (cerchi <= 0 || m.altre_ruote.at(static_cast<std::size_t>(cerchi) - 1).verniciata)) {   // sull'auto dai cerchi verniciati, quelli cromati montati dopo restano cromati
        if (m.cerchi && cerchi <= 0) vuole[zona::CERCHI] = *m.cerchi;
        else come_lei.push_back(zona::CERCHI);
    }
    static const std::map<std::string, Rampa> ZONE{{"tetto", zona::TETTO}, {"livrea", zona::LIVREA}, {"fianchi", zona::FIANCHI}, {"vetri", zona::VETRI}, {"sedili", zona::SEDILI},
                                                   {"borchie", zona::BORCHIE}, {"cerchi", zona::CERCHI}, {"fascia", zona::FASCIA}, {"seconda", VERNICE_C}, {"cromature", CROMO}};
    for (const Veste& v : veste) {
        const auto z = ZONE.find(v.zona);
        if (z == ZONE.end()) continue;            // quello che si vede solo dal posto di guida
        const auto u = [&](std::size_t i) { return static_cast<std::uint8_t>(v.tinta[i]); };
        if (v.tinta[0] < 0) vuole.erase(z->second), come_lei.push_back(z->second);
        else vuole[z->second] = {u(0), u(1), u(2)}, std::erase(come_lei, z->second);   // scelta in officina: non segue più la carrozzeria
    }
    for (const Rampa z : {zona::TETTO, zona::LIVREA, zona::FIANCHI}) if (!vuole.contains(z)) come_lei.push_back(z);
    // I colori fissi non hanno né un rosso né un blu pieno. Il colore che ci perderebbe di più, contando quanto si vede, prende la rampa libera; se la carrozzeria
    // è bianca, grigia o nera, che nei colori fissi sta benissimo, gli cede la sua, e la rampa libera va al secondo
    struct Tinta { Rgb colore; double perde; std::vector<Rampa> zone; };
    std::vector<Tinta> tinte;
    for (const auto& [z, colore] : vuole) {
        const double pesa = z == zona::TETTO || z == zona::LIVREA || z == zona::FIANCHI || z == VERNICE_C ? 1.0 : z == zona::CERCHI ? 0.6 : 0.25, lontana = p.ritingi(t, z, colore);
        if (lontana < 0.055) continue;
        const auto uguale = std::find_if(tinte.begin(), tinte.end(), [&](const Tinta& x) { return std::abs(x.colore[0] - colore[0]) + std::abs(x.colore[1] - colore[1]) + std::abs(x.colore[2] - colore[2]) < 36; });
        if (uguale == tinte.end()) tinte.push_back({colore, pesa * lontana, {z}});
        else {
            if (pesa * lontana > uguale->perde) uguale->colore = colore;
            uguale->perde += pesa * lontana, uguale->zone.push_back(z);
        }
    }
    std::stable_sort(tinte.begin(), tinte.end(), [](const Tinta& a, const Tinta& b) { return a.perde > b.perde; });
    const auto da_sola = [&](const Tinta& x, Rampa dove) { p.vernicia(dove, x.colore); for (const Rampa z : x.zone) copia(z, dove); };
    std::size_t prossima = 0;
    Tinte lei = t;
    const bool cede = vere.cede && tinte.size() > (vere.libera >= 0 ? 1u : 0u) && p.ritingi(lei, VERNICE_A, c->second) < 0.04;
    if (cede) da_sola(tinte[prossima++], banco);
    if (vere.libera >= 0 && prossima < tinte.size()) da_sola(tinte[prossima++], static_cast<Rampa>(vere.libera));
    for (const Rampa z : come_lei) {
        if (cede) std::copy_n(lei.begin() + VERNICE_A * 16, 16, t.begin() + z * 16);
        else copia(z, banco);
    }
    return t;
}

Tinte tinte_di_notte(const Tinte& giorno, const Tinte& luce, int quanta, bool frena) {
    static constexpr float VERNICE[4] = {0.40f, 0.60f, 0.82f, 1.0f};
    Tinte q{};
    for (std::size_t i = 0; i < 256; ++i) {
        const std::uint8_t c = giorno[i];
        const int rampa = c / 16, tono = c % 16;
        if (rampa >= VERNICE_A && rampa <= VERNICE_C) q[i] = static_cast<std::uint8_t>(rampa * 16 + static_cast<int>(VERNICE[std::clamp(quanta, 0, 3)] * static_cast<float>(tono)));
        else if (i / 16 == LUCI) q[i] = i % 16 < 4 && !frena ? static_cast<std::uint8_t>(LUCI * 16 + (i % 16 > 1 ? 4 : 3)) : c;
        else q[i] = luce[c];
    }
    return q;
}

// Un motore pesca aria: dove ce n'è meno, brucia meno benzina e spinge meno. Chi la comprime ne risente poco: la turbina gira più in fretta e quasi pareggia, una cinghia recupera a metà
Scheda in_quota(Scheda s, double densa) {
    if (densa >= 1) return s;
    const double perde = s.motore.soffio == Soffio::nessuno ? 1.0 : s.motore.soffio == Soffio::turbo ? 0.35 : 0.65, resta = 1 - (1 - densa) * perde;
    s.motore.potenza *= resta, s.motore.coppia *= resta;
    return s;
}

Mezzo::Mezzo(const Allestimento& a, const Percorso& p, const Luogo& bordi, float c)
    : id(a.id), voce(a.voce), cerchi(a.cerchi), capote((a.arredo.contains("capote") && a.arredo.at("capote") == "su") || (a.arredo.contains("tetto") && a.arredo.at("tetto") == "tagliato")), modello(ModelloAuto::carica(DATI + "/modelli/" + a.id + ".toml")), ribasso(a.ribasso), veicolo(std::make_unique<Veicolo>(in_quota(a.scheda, static_cast<double>(bordi.aria().densa)))), corsia(c), p_(p), bordi_(bordi) {
    if (a.benzina >= 0) {
        StatoLiquidi l = veicolo->stato().liquidi;
        l.benzina = std::min(a.benzina, a.scheda.liquidi.serbatoio);
        veicolo->liquidi(l);
    }
    if (a.miscela >= 0) {
        StatoLiquidi l = veicolo->stato().liquidi;
        l.miscela = std::min(a.miscela, a.scheda.liquidi.miscela);
        veicolo->liquidi(l);
    }
    veicolo->danni(a.ammaccatura, a.storta);
}

Mezzo::Assetto Mezzo::assetto() const {
    const auto& st = veicolo->stato();
    return {F(st.z - 0.5 * (ribasso[0] + ribasso[1])), F(st.beccheggio + (ribasso[0] - ribasso[1]) / veicolo->scheda().telaio.passo)};
}

void Mezzo::colloca(float s, double velocita, bool officina) {
    const StatoLiquidi prima = veicolo->stato().liquidi;
    const auto lamiera = veicolo->stato().urto.ammaccatura;
    const auto storta = veicolo->stato().urto.storta;
    const auto& ruote = veicolo->stato().ruote;
    const std::array<double, 4> caldi{ruote[0].freno, ruote[1].freno, ruote[2].freno, ruote[3].freno};
    veicolo = std::make_unique<Veicolo>(veicolo->scheda());   // nasce caldo e con il pieno
    StatoLiquidi ora = officina ? veicolo->stato().liquidi : prima;
    if (officina) ora.benzina = std::min(ora.benzina, std::max(prima.benzina, 10.0)), ora.miscela = prima.miscela;
    veicolo->liquidi(ora);
    if (!officina) veicolo->danni(lamiera, storta), veicolo->freni(caldi);
    pilota = Pilota(pilota.aiuti()), in_linea = false, di_sotto = false, cade = 0;
    const auto q = p_.in(s);
    origine_ = p_.punto_a(s, corsia), dir0 = q.dir, posto = {s, corsia}, spostata = true;
    if (velocita > 1.0) {   // la marcia più alta che tiene il motore sopra i 1900 giri
        int m = 1;
        const auto& r = veicolo->scheda();
        for (int i = 1; i <= static_cast<int>(r.trasmissione.rapporti.size()); ++i)
            if (velocita / r.gomme.raggio * veicolo->rapporto(i) > 1900 * PI / 30) m = i;
        veicolo->lancia(velocita, m);
    }
}

void Mezzo::passo(ComandiGiocatore& comandi) {
    const Fondo f = fondo();
    comandi.integrale = comandi.integrale || quattro_ruote, comandi.ridotte = comandi.ridotte || ridotte;
    ultimi = in_linea ? alla_linea(comandi) : pilota.traduci(comandi, *veicolo, PASSO, f);
    comandi.cambio = 0;   // la leva si muove una volta sola
    veicolo->passo(ultimi, f, barriere());
    stanca();
    const auto& st = veicolo->stato();
    for (std::size_t i = 0; i < 4; ++i) giro_[i] = std::remainder(giro_[i] + st.ruote[i].omega * PASSO, 2 * PI);
    const float c = std::cos(dir0), s = std::sin(dir0), x = F(st.x), y = F(st.y);
    posto = p_.proietta(origine_.x + c * x - s * y, origine_.y + s * x + c * y, posto.s);
}

// Il lavoro che finisce in calore: gomme che strisciano, ceppi, frizione che slitta. E i giri, che per valvole e candele contano al cubo
void Mezzo::stanca() {
    const auto& st = veicolo->stato();
    const auto& s = veicolo->scheda();
    double striscia = 0, trattiene = 0;
    for (std::size_t i = 0; i < 4; ++i) {
        const auto& r = st.ruote[i];
        const double px = i < 2 ? veicolo->braccio_ant() : -veicolo->braccio_post(), py = (i % 2 == 0 ? 0.5 : -0.5) * (i < 2 ? s.telaio.carreggiata_ant : s.telaio.carreggiata_post);
        const double ux = st.u - st.r * py, uy = st.v + st.r * px, d = i < 2 ? st.sterzo : 0.0;
        const double lungo = ux * std::cos(d) + uy * std::sin(d), traverso = uy * std::cos(d) - ux * std::sin(d);
        striscia += std::abs(r.fx * (r.omega * s.gomme.raggio - lungo)) + std::abs(r.fy * traverso);
        trattiene -= std::min(0.0, r.fx);
    }
    const double dt = PASSO, v = std::hypot(st.u, st.v), k = st.omega_motore / s.motore.omega_potenza;
    fatica.km += v * dt * 1e-3, fatica.gomme += striscia * dt * 1e-6, fatica.giri += k * k * k * dt / 60;
    if (ultimi.freno > 0.02) fatica.freni += trattiene * v * dt * 1e-6;
    if (const double tot = st.marcia == 0 ? 0.0 : veicolo->rapporto(st.marcia); tot != 0)
        fatica.frizione += std::abs(st.coppia_albero * s.trasmissione.ponte / tot * (st.omega_motore - veicolo->omega_motrici() * tot)) * dt * 1e-6;
}

Comandi Mezzo::alla_linea(const ComandiGiocatore& g) const {
    const auto& st = veicolo->stato();
    const auto& sc = veicolo->scheda();
    Comandi c;
    c.freno = c.freno_a_mano = 1, c.marcia = 1, c.gas = g.gas, c.avviamento = !st.acceso;
    double tetto = regime_linea;
    if (sc.trasmissione.tipo == TipoCambio::manuale) c.frizione = 1;
    else tetto = 0.72 * sc.trasmissione.omega_stallo;          // un automatico sta in presa: oltre, le ruote vincono i freni
    if (tetto > 0) c.gas = std::clamp((sc.motore.omega_minimo + g.gas * (tetto - sc.motore.omega_minimo) - st.omega_motore) * 0.02 + 0.08, 0.0, g.gas);
    return c;
}

PostoAuto Mezzo::posto_comune() const {
    const auto& st = veicolo->stato();
    const double d = dir0, c = std::cos(d), s = std::sin(d);
    return {origine_.x + c * st.x - s * st.y, origine_.y + s * st.x + c * st.y, d + st.imbardata};
}

std::span<const Barriera> Mezzo::barriere() {
    const auto q = p_.in(posto.s);
    const double c = std::cos(dir0), s = std::sin(dir0), dir = q.dir - dir0;
    std::size_t n = 0;
    const auto linea = [&](int quale, TipoBarriera tipo, float d, float da, float a) {   // la tangente nel punto più vicino all'auto
        const V3 w = p_.punto_a(posto.s, d);
        const double ex = w.x - origine_.x, ey = w.y - origine_.y, lato = d < 0 ? 1.0 : -1.0;
        Barriera& b = vicine_[n++];
        b = {quale, tipo, c * ex + s * ey, c * ey - s * ex, -std::sin(dir) * lato, std::cos(dir) * lato};
        if (d < 0) b.da = da, b.a = a;   // a destra la tangente va nel verso di marcia
        else b.da = -a, b.a = -da;
    };
    for (const Luogo::Bordo& b : bordi_.bordi()) {
        if (n == vicine_.size()) break;
        if (b.a <= posto.s - 9.0f || b.da >= posto.s + 9.0f) continue;
        const float k = 1.0f - q.curva * b.d;
        linea(b.id, b.guardrail ? TipoBarriera::guardrail : b.pietra ? TipoBarriera::muro : TipoBarriera::scarpata, b.d, (b.da - posto.s) * k, (b.a - posto.s) * k);
    }
    return {vicine_.data(), n};
}

Fondo Mezzo::fondo() const {
    Fondo f;
    const auto& st = veicolo->stato();
    const auto q = p_.in(posto.s);
    const float yaw = dir0 + F(st.imbardata), rel = yaw - q.dir, c = std::cos(rel), s = std::sin(rel);
    // pendenza e inclinazione della strada viste dall'auto, che può essere di traverso
    f.pendenza = q.pendenza * c + q.inclinazione * s, f.inclinazione = -q.pendenza * s + q.inclinazione * c;
    const double k = static_cast<double>(p_.gobba(posto.s) * c * c);
    f.curvatura = k;
    if (const auto aria = bordi_.aria(); aria.densa < 1) f.densita_aria *= static_cast<double>(aria.densa), f.ambiente = static_cast<double>(aria.gradi);
    const auto& t = veicolo->scheda().telaio;
    for (std::size_t i = 0; i < 4; ++i) {
        const float px = F(i < 2 ? veicolo->braccio_ant() : -veicolo->braccio_post()), py = F((i % 2 == 0 ? 0.5 : -0.5) * (i < 2 ? t.carreggiata_ant : t.carreggiata_post));
        const float d = posto.d + px * s + py * c, ss = posto.s + px * c - py * s;
        const float a = std::abs(d), onda = std::sin(ss * 0.71f) * 0.4f + std::sin(ss * 1.93f + d) * 0.35f + std::sin(ss * 4.7f + 2.0f * d) * 0.25f;
        if (const auto letto = bordi_.suolo(ss, d); letto.tiene >= 0) f.aderenza[i] = static_cast<double>(letto.tiene), f.quota[i] = (a < p_.corsia ? 0.0035 : 0.010 * static_cast<double>(letto.mosso)) * static_cast<double>(onda);
        else if (a < p_.corsia + 0.08f) f.aderenza[i] = 1.0, f.quota[i] = 0.0035 * static_cast<double>(onda);
        else if (a < 5.6f) f.aderenza[i] = 0.62, f.quota[i] = 0.012 * static_cast<double>(onda) - 0.01;
        else f.aderenza[i] = 0.5, f.quota[i] = 0.03 * static_cast<double>(onda) - 0.03;
        f.quota[i] += 0.5 * k * static_cast<double>(px * px);    // sul colmo le ruote stanno già più in basso del mezzo dell'auto
    }
    return f;
}

ComandiGiocatore Mezzo::pilota_automatico(double velocita) const {
    ComandiGiocatore g;
    const auto& st = veicolo->stato();
    const auto& sc = veicolo->scheda();
    const float u = F(std::max(st.u, 2.0)), avanti = 5.0f + 0.62f * u;
    const V3 mira = p_.punto_a(posto.s + avanti, corsia), qui = a_terra().t;
    const float yaw = dir0 + F(st.imbardata), ang = std::remainder(std::atan2(mira.y - qui.y, mira.x - qui.x) - yaw, 2 * PIG);
    const double curva = 2.0 * std::sin(static_cast<double>(ang)) / static_cast<double>(avanti), g_lat = 0.94 * sc.gomme.aderenza * sc.gomme.laterale * GRAVITA;
    const double stretta = std::tan(sc.sterzo.angolo_massimo) / sc.telaio.passo;
    g.sterzo = std::clamp(curva / std::min(stretta, g_lat / static_cast<double>(u * u)), -1.0, 1.0);
    double voluta = velocita;   // la velocità che permette di arrivare a ogni curva in vista senza chiedere troppo ai freni
    for (float a = 0; a < 170; a += 6) {
        const double k = std::abs(static_cast<double>(p_.in(posto.s + a).curva)), vc = std::sqrt(0.62 * g_lat / std::max(k, 1e-4));
        voluta = std::min(voluta, std::sqrt(vc * vc + 2 * 3.0 * static_cast<double>(a)));
    }
    const double errore = voluta - st.u;
    g.gas = std::clamp(0.25 + 0.6 * errore, 0.0, 1.0), g.freno = std::clamp(-0.22 * (errore + 0.8), 0.0, 0.8);
    return g;
}

float Mezzo::stacco() const {
    const auto& st = veicolo->stato();
    if (st.volo.aria <= 0) return 0;
    const auto& sc = veicolo->scheda();
    const float gira = std::cos(imbardata() - p_.in(posto.s).dir);
    const double k = static_cast<double>(p_.gobba(posto.s) * gira * gira);
    double su = 1e9;
    for (std::size_t i = 0; i < 4; ++i) {                    // la ruota pende fin dove arriva la molla, poi viene su anche lei
        const double x = i < 2 ? veicolo->braccio_ant() : veicolo->braccio_ant() - sc.telaio.passo, y = (i % 2 ? -0.5 : 0.5) * (i < 2 ? sc.telaio.carreggiata_ant : sc.telaio.carreggiata_post);
        su = std::min(su, st.z - x * st.beccheggio + y * st.rollio - 0.5 * k * x * x - (i < 2 ? sc.ant.corsa : sc.post.corsa));
    }
    return F(std::max(0.0, su));
}

Posa Mezzo::a_terra() const {
    const auto& st = veicolo->stato();
    const float c = std::cos(dir0), s = std::sin(dir0), x = F(st.x), y = F(st.y);
    V3 p{origine_.x + c * x - s * y, origine_.y + s * x + c * y, 0};
    p.z = p_.punto_a(posto.s, posto.d).z - cade;
    const auto q = p_.in(posto.s);
    return {giro_z(q.dir) * giro_y(-q.pendenza) * giro_x(q.inclinazione) * giro_z(dir0 + F(st.imbardata) - q.dir), p};
}

// ---------------------------------------------------------------- la scena

Guida::Guida(const Allestimento& mia, const std::string& luogo, const std::optional<Allestimento>& rivale, float partenza, double lancio, float davanti)
    : percorso_(percorso_di(luogo)), luogo_(apri(luogo, percorso_)), io_(mia, percorso_, *luogo_, luogo_->ripresa().corsia_mia), piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")),
      medio_(Carattere::carica(DATI + "/caratteri/stampino16.fnt")), doppio_(piccolo_.doppio()), grande_(doppio_.doppio()), abitacolo_(Abitacolo::carica(DATI + "/abitacoli/" + mia.id + ".toml", piccolo_, medio_, mia.arredo)),
      palette_(Palette::carica(DATI + "/palette/tramonto.pal")), specchio_(abitacolo_.specchio.w, abitacolo_.specchio.h) {
    nome_luogo_ = luogo;
    luogo_->carica_sprite(DATI + "/sprite");
    ombra_ = palette_.ombra(0.62);
    danni_restano_ = mia.danni_restano;
    const auto prepara = [&](Mezzo& m, const std::string& nome, Rampa banco, const std::vector<Veste>& veste) {
        // in strada la terza rampa di vernice è libera, e va a chi guida. Se dentro c'è lamiera a vista, il banco resta alla carrozzeria
        m.tinte = tinte_auto(palette_, m.modello, nome, banco, veste, m.cerchi, banco == VERNICE_A ? Vere{VERNICE_C, !abitacolo_.verniciato()} : Vere{-1, true});
        m.tinte_freno = m.tinte;
        for (std::size_t i = 0; i < 4; ++i) m.tinte_freno[LUCI * 16 + i] = static_cast<std::uint8_t>(LUCI * 16 + 4 + (i > 1));
    };
    const std::string mio = mia.colore.empty() ? io_.modello.colore : mia.colore;
    prepara(io_, mio, VERNICE_A, mia.veste);
    io_.sprite = fogli_interi(mia.id);
    // chi ha la coda più lunga di quanto la scena contiene: chi insegue guarda un filo più in basso, e il paraurti resta dentro
    for (const float gradi : {-10.0f, 0.0f, 10.0f}) {
        const Vignetta& v = io_.sprite->scegli(true, gradi, scala_sprite::misura(1)).vista->scocca;
        coda_ = std::clamp(146 + static_cast<int>(std::ceil(scala_sprite::QUOTA_ALTA * scala_sprite::misura(1))) + v.h - v.ay + 3 - FASCIA_BASSA, coda_, 40);
    }
    cofano_ = Immagine::png(DATI + "/sprite/auto/" + mia.id + "/cofano.png");
    if (rivale) {
        rivale_ = std::make_unique<Mezzo>(*rivale, percorso_, *luogo_, luogo_->ripresa().corsia_sua);
        std::string tinta = rivale->colore.empty() ? rivale_->modello.colore : rivale->colore;
        if (rivale->id == mia.id && tinta == mio)   // due auto uguali non si presentano dello stesso colore
            for (const auto& [n, c] : rivale_->modello.colori) if (n != mio) tinta = n;
        prepara(*rivale_, tinta, VERNICE_B, rivale->veste);
        rivale_->sprite = fogli_interi(rivale->id);
        rivale_->colloca(partenza + davanti, lancio);
    }
    io_.colloca(partenza, lancio);
    passo_ = dynamic_cast<const Passo*>(luogo_.get()), collina_ = dynamic_cast<const Collina*>(luogo_.get()), acquedotto_ = dynamic_cast<const Acquedotto*>(luogo_.get()), passo_alto_ = dynamic_cast<const PassoAlto*>(luogo_.get()), versante_ = dynamic_cast<const Versante*>(luogo_.get());
    if (versante_)
        for (const auto& b : versante_->giornata().barili) {
            Barile x;
            const V3 p = percorso_.punto_a(b.s, b.d);
            x.pieno = Passo::pieno(b), x.posto = x.prima = {b.s, b.d};
            x.corpo.dati = x.pieno ? barile_acqua() : barile_vuoto(), x.corpo.x = static_cast<double>(p.x), x.corpo.y = static_cast<double>(p.y);
            barili_.push_back(x);
        }
    if (luogo_->luce(0)) {
        for (Mezzo* m : {&io_, rivale_.get()})
            for (std::size_t l = 0; m && l < 4; ++l) m->di_notte[0][l] = tinte_di_notte(m->tinte, *luogo_->luce(static_cast<int>(l)), static_cast<int>(l), false), m->di_notte[1][l] = tinte_di_notte(m->tinte_freno, *luogo_->luce(static_cast<int>(l)), static_cast<int>(l), true);
        buio_ = *luogo_->luce(0);
        for (const int r : {VERNICE_A, VERNICE_B, VERNICE_C}) for (int t = 0; t < 16; ++t) buio_[static_cast<std::size_t>(r * 16 + t)] = static_cast<std::uint8_t>(r * 16 + t * 2 / 5);
    }
    pianta_teste();
    camera_d_ = luogo_->ripresa().corsia_mia * luogo_->ripresa().insegue, camera_dir_ = io_.dir0;
}

void Guida::avanza(double dt, const ComandiGiocatore& g) {
    resto_ += dt, tempo_ += dt, leva_da_ += dt;
    ComandiGiocatore miei = g, suoi;
    if (rivale_ && !direttore_) {   // resta in vista: tira se è vicino, aspetta se è lontano. Guida con gli stessi comandi e la stessa fisica del giocatore
        const double u = io_.veicolo->stato().u;
        suoi = rivale_->pilota_automatico(std::clamp(u + 0.30 * (15.0 - static_cast<double>(distacco())), 0.0, 60.0));
        if (u < 1.5 && distacco() > 12.0f) suoi.gas = 0, suoi.freno = 0.6;
    }
    while (resto_ >= PASSO) {
        resto_ -= PASSO;
        if (direttore_) direttore_->prima(miei, suoi);
        io_.passo(miei);
        if (rivale_) {
            rivale_->passo(suoi);
            if (io_.spostata || rivale_->spostata) contatto_ = {};
        }
        botto_da_ += PASSO;
        if (!barili_.empty()) muovi_barili();
        if (!teste_.empty()) batti_teste();
        if (rivale_) scontra(*io_.veicolo, io_.posto_comune(), *rivale_->veicolo, rivale_->posto_comune(), contatto_), rivale_->spostata = false;
        io_.spostata = false;
        if (direttore_) direttore_->dopo();
    }
    const auto& st = io_.veicolo->stato();
    const float h = F(std::min(dt, 0.05)), molle = 1.0f - std::exp(-F(dt) * 6.0f);
    // chi insegue tiene la strada, non l'auto: così le derapate si vedono di lato, dal foglio delle angolazioni
    camera_d_ += (io_.posto.d * luogo_->ripresa().insegue - camera_d_) * molle;
    const V3 da = percorso_.punto_a(io_.posto.s - 4.0f, camera_d_), verso = percorso_.punto_a(io_.posto.s + 12.0f, camera_d_ * 0.8f);
    camera_dir_ += std::remainder(std::atan2(verso.y - da.y, verso.x - da.x) - camera_dir_, 2 * PIG) * molle;
    if (!io_.di_sotto) dal_ciglio_.reset();
    else if (!dal_ciglio_ && vista_ == Inquadratura::inseguimento) dal_ciglio_ = sguardo();
    vdado_ += h * (-26.0f * std::sin(dado_) - 1.6f * vdado_ + 2.6f * std::clamp(F(st.ay), -9.0f, 9.0f)), dado_ = std::clamp(dado_ + h * vdado_, -1.2f, 1.2f);
    for (Sbuffo& f : fumo_) f.eta += h, f.p.z += h * 0.55f, f.raggio += h * (0.75f - 0.45f * f.eta / f.vita), f.p.y += h * 0.35f;
    std::erase_if(fumo_, [](const Sbuffo& f) { return f.eta > f.vita; });
    if (dt > 0) {
        fuma(io_, h);
        if (rivale_) fuma(*rivale_, h);
    }
    if (direttore_) return;                                   // la gara finisce dove dice lui
    // guardrail e scarpata fermano l'auto. Chi passa da un varco, o sfonda, arriva al ciglio: lì lo si rimette in strada
    if (fuori(*luogo_, io_.posto.d)) soccorso();
    if (io_.posto.s > percorso_.lunghezza() - 160.0f) {
        io_.colloca(12.0f, 0.0), camera_dir_ = io_.dir0;
        if (rivale_) rivale_->colloca(27.0f, 0.0, true);
    }
    if (rivale_ && (fuori(*luogo_, rivale_->posto.d) || std::abs(distacco()) > 160.0f || rivale_->posto.s > percorso_.lunghezza() - 100.0f))
        rivale_->colloca(std::clamp(io_.posto.s + 25.0f, 5.0f, percorso_.lunghezza() - 110.0f), std::max(0.0, st.u), true);
}

void Guida::muovi_barili() {
    const std::array<Mezzo*, 2> chi{&io_, rivale_.get()};
    for (Barile& b : barili_) {
        if (b.sotto) continue;
        std::array<bool, 2> qui{};
        for (std::size_t k = 0; k < 2; ++k) {
            qui[k] = chi[k] && std::abs(chi[k]->posto.s - b.posto.s) < 7.0f && std::abs(chi[k]->posto.d - b.posto.d) < 6.0f;
            if (!qui[k] || chi[k]->spostata) b.contatti[k] = {};
        }
        if (!qui[0] && !qui[1] && b.corpo.fermo()) continue;
        const auto q = percorso_.in(b.posto.s);
        const double c = std::cos(static_cast<double>(q.dir)), s = std::sin(static_cast<double>(q.dir)), sale = std::tan(static_cast<double>(q.pendenza)), pende = std::tan(static_cast<double>(q.inclinazione));
        const float letto = luogo_->suolo(b.posto.s, b.posto.d).tiene;
        octane::avanza(b.corpo, {letto >= 0 ? static_cast<double>(letto) : std::abs(b.posto.d) < percorso_.corsia ? 1.0 : 0.62, sale * c - pende * s, sale * s + pende * c});
        for (const Luogo::Bordo& r : luogo_->bordi()) {
            if (r.a <= b.posto.s - 1.5f || r.da >= b.posto.s + 1.5f || std::abs(r.d - b.posto.d) > 2.0f) continue;
            const V3 w = percorso_.punto_a(b.posto.s, r.d);
            const double lato = r.d < 0 ? 1.0 : -1.0;
            Barriera x{r.id, r.guardrail ? TipoBarriera::guardrail : r.pietra ? TipoBarriera::muro : TipoBarriera::scarpata, static_cast<double>(w.x), static_cast<double>(w.y), -s * lato, c * lato};
            const double da = static_cast<double>(r.da - b.posto.s), a = static_cast<double>(r.a - b.posto.s);
            x.da = r.d < 0 ? da : -a, x.a = r.d < 0 ? a : -da;
            rimbalza(b.corpo, x);
        }
        for (std::size_t k = 0; k < 2; ++k) {
            if (qui[k] && batte(k, b.corpo, b.contatti[k]) && b.colpito < 0) b.colpito = static_cast<int>(k);
        }
        b.posto = percorso_.proietta(F(b.corpo.x), F(b.corpo.y), b.posto.s);
        const V3 da = percorso_.punto_a(b.prima.s, b.prima.d);
        b.volo = std::max(b.volo, std::hypot(b.corpo.x - static_cast<double>(da.x), b.corpo.y - static_cast<double>(da.y)));
        b.sotto = fuori(*luogo_, b.posto.d);
    }
}

bool Guida::batte(std::size_t chi, Sciolto& corpo, ContattoSciolto& c) {
    const Mezzo& m = chi == 0 ? io_ : *rivale_;
    const bool prima = c.attivo;
    travolgi(*m.veicolo, m.posto_comune(), corpo, c);
    if (!c.attivo || prima) return false;
    if (chi == 0) ++botti_, botto_ = c.arrivo, botto_da_ = 0;
    return true;
}

void Guida::pianta_teste() {
    const auto& bordi = luogo_->bordi();
    for (const Luogo::Bordo& b : bordi) {
        if (!b.guardrail && !b.pietra) continue;
        for (const bool fine : {false, true}) {
            const float capo = fine ? b.a : b.da;
            if (capo <= 0 || capo >= percorso_.lunghezza() - 1) continue;
            const auto prosegue = [&](const Luogo::Bordo& x) { return x.d * b.d > 0 && std::abs((fine ? x.da : x.a) - capo) < 0.5f; };
            if (std::any_of(bordi.begin(), bordi.end(), prosegue)) continue;
            Testa t;
            t.corpo.dati = paracarro(), t.corpo.dati.altezza = 0.75, t.corpo.dati.raggio = b.pietra ? 0.24 : 0.12;
            // un poco dietro il filo: chi striscia lungo il muretto e arriva alla fine non ci si impunta
            const float r = F(t.corpo.dati.raggio);
            t.posto = {capo + (fine ? -r : r), b.d + (b.d > 0 ? 1.0f : -1.0f) * (r + 0.06f)};
            const V3 p = percorso_.punto_a(t.posto.s, t.posto.d);
            t.corpo.x = static_cast<double>(p.x), t.corpo.y = static_cast<double>(p.y);
            teste_.push_back(t);
        }
    }
    for (const Luogo::Ostacolo& o : luogo_->ostacoli()) {      // i pilastri
        Testa t;
        t.corpo.dati = paracarro(), t.corpo.dati.altezza = 4, t.corpo.dati.raggio = static_cast<double>(o.raggio), t.posto = {o.s, o.d};
        const V3 p = percorso_.punto_a(o.s, o.d);
        t.corpo.x = static_cast<double>(p.x), t.corpo.y = static_cast<double>(p.y);
        teste_.push_back(t);
    }
}

void Guida::batti_teste() {
    const std::array<Mezzo*, 2> chi{&io_, rivale_.get()};
    for (Testa& t : teste_)
        for (std::size_t k = 0; k < 2; ++k) {
            const bool qui = chi[k] && std::abs(chi[k]->posto.s - t.posto.s) < 7.0f && std::abs(chi[k]->posto.d - t.posto.d) < 6.0f;
            if (!qui || chi[k]->spostata) t.contatti[k] = {};
            if (qui) batte(k, t.corpo, t.contatti[k]);
        }
}

bool Guida::tocca(std::size_t chi) const {
    const auto attivo = [&](const auto& x) { return x.contatti[chi].attivo; };
    return std::any_of(barili_.begin(), barili_.end(), attivo) || std::any_of(teste_.begin(), teste_.end(), attivo);
}

void Guida::tira_su(bool mia, float da) {
    Mezzo& m = mia ? io_ : *rivale_;
    auto lamiera = m.veicolo->stato().urto.ammaccatura;
    for (const std::size_t k : {MUSO_S, MUSO_D, FIANCO_AS, CODA_D}) lamiera[k] = std::min(0.45, lamiera[k] + 0.05);
    const auto acceso = m.veicolo->stato().liquidi;
    m.colloca(da, 0.0, false);
    m.veicolo->liquidi(acceso), m.veicolo->danni(lamiera, {});   // la lamiera resta segnata, le ruote no: si deve poter finire la corsa
    if (mia) camera_dir_ = percorso_.in(m.posto.s).dir, camera_d_ = m.posto.d * luogo_->ripresa().insegue;
}

void Guida::metti_barili(std::vector<Luogo::Comparsa>& scena, const Sguardo& g, bool di_fianco) const {
    for (const Barile& b : barili_) {
        if (b.sotto || std::abs(b.posto.s - io_.posto.s) > 220) continue;
        scena.push_back({b.posto.s, [this, &b, g, di_fianco](Tela& t, int fondo) {
            V3 p{F(b.corpo.x), F(b.corpo.y), percorso_.punto_a(b.posto.s, b.posto.d).z};
            auto q = g.proietta(p);
            if (di_fianco) {
                const float lato = da_destra() ? -1.0f : 1.0f, dist = lato * (occhio_di_fianco(*luogo_, da_destra()) - b.posto.d);
                if (dist < 1.5f) return;
                q.lontano = dist, q.misura = g.focale / dist, q.x = g.cx - lato * (b.posto.s - centro_fianco()) * q.misura, q.y = g.orizzonte + scala_sprite::QUOTA_BASSA * q.misura;
            }
            if (q.lontano > 1.2f && std::abs(q.x) < 2000) versante_->incolla_barile(t, q.x, q.y, q.misura, b.corpo.caduta > 0.7, b.corpo.angolo, b.pieno, ombra_, fondo, p);
        }, b.posto.d > io_.posto.d, b.posto.d, 0.45f});
    }
}

// Le gomme che slittano: uno sbuffo dietro ogni ruota motrice, tanto più fitto quanto più lavoro si perde
void Guida::fuma(const Mezzo& m, float h) {
    const auto& st = m.veicolo->stato();
    const float yaw = m.imbardata(), c = std::cos(yaw), s = std::sin(yaw);
    const V3 p = m.a_terra().t;
    for (std::size_t i = 2; i < 4; ++i) {
        const auto& r = st.ruote[i];
        const double slitta = std::abs(r.omega * m.veicolo->scheda().gomme.raggio - st.u);
        if (r.impegno < 1.3 || slitta < 2.0) continue;
        static constexpr float QUANTO[] = {0, 0.4f, 1, 2};      // il fumo si sceglie nelle impostazioni: si vede, e non tocca niente altro
        const auto voglio = static_cast<std::size_t>(impostazioni().di(V::fumo));
        da_fumare_ += h * QUANTO[voglio] * F(std::min(26.0, 5.0 + 2.2 * slitta));
        for (; da_fumare_ > 1; --da_fumare_) {
            if (fumo_.size() > (voglio == 3 ? 180u : 90u)) fumo_.erase(fumo_.begin());
            const float x = -F(m.veicolo->braccio_post()) - 0.35f, y = (i == 2 ? 0.5f : -0.5f) * F(m.veicolo->scheda().telaio.carreggiata_post), q = sorte(++sbuffi_, 3) - 0.5f;
            fumo_.push_back({{p.x + c * (x - 0.4f * q) - s * (y + 0.3f * q), p.y + s * (x - 0.4f * q) + c * (y + 0.3f * q), p.z + 0.12f}, 0, 0.7f + 0.9f * sorte(sbuffi_, 4), 0.16f, sbuffi_});
        }
    }
}

// Uno sbuffo: tre tondi a scacchiera, che si aprono e si diradano
void Guida::incolla_fumo(Tela& t, const Sguardo& g, std::size_t quale) const {
    const Sbuffo& f = fumo_[quale];
    auto q = g.proietta(f.p);
    if (vista_ == Inquadratura::fianco) {
        const float occhio = occhio_di_fianco(*luogo_, da_destra()), lato = da_destra() ? -1.0f : 1.0f;
        const auto posto = percorso_.proietta(f.p.x, f.p.y, io_.posto.s);
        const float dist = lato * (occhio - posto.d);
        if (dist < 1.5f) return;
        q.lontano = dist, q.misura = g.focale / dist, q.x = g.cx - lato * (posto.s - centro_fianco()) * q.misura, q.y = g.orizzonte + (g.pos.z - f.p.z) * q.misura;
    }
    if (q.lontano < 5.5f) return;                              // addosso a chi guarda coprirebbe tutto
    const float r = std::min(46.0f, f.raggio * q.misura), k = f.eta / f.vita;
    const int fitto = k < 0.25f ? 0 : k < 0.6f ? 1 : 2;       // pieno, scacchiera, un punto su quattro
    const Tinte* notte = luogo_->luce(std::max(0, luogo_->chiaro(f.p)));
    for (int n = 0; n < 4; ++n) {
        const float a = 6.2831853f * sorte(f.seme, static_cast<std::uint32_t>(n + 10)), cx = q.x + 0.55f * r * std::cos(a), cy = q.y - r * 0.6f + 0.35f * r * std::sin(a), rr = r * (0.42f + 0.36f * sorte(f.seme, static_cast<std::uint32_t>(n + 20)));
        for (int y = static_cast<int>(cy - rr); y <= static_cast<int>(cy + rr); ++y)
            for (int x = static_cast<int>(cx - rr); x <= static_cast<int>(cx + rr); ++x) {
                const float dx = static_cast<float>(x) - cx, dy = static_cast<float>(y) - cy, d = (dx * dx + dy * dy) / std::max(1.0f, rr * rr);
                if (d > 1 || y >= ALTEZZA_TELA) continue;
                const int trama = d > 0.6f ? std::max(1, fitto) : fitto;
                if ((trama == 1 && (x + y) % 2) || (trama == 2 && (x % 2 || y % 2))) continue;
                const float lx = dx - 0.34f * rr, ly = dy + 0.42f * rr, luce = (lx * lx + ly * ly) / std::max(1.0f, rr * rr);   // il sole è a destra, basso: tre campiture curve
                const auto c = luce < 0.30f ? static_cast<std::uint8_t>(NUVOLE * 16 + 15) : static_cast<std::uint8_t>(NEUTRO * 16 + (luce < 1.05f ? 11 : 8) - (k > 0.6f));
                t.pixel(x, y, notte ? (*notte)[c] : c);
            }
    }
}

// In gara chi guarda di fianco tiene dentro tutte e due le auto finché può, e poi sta con chi gioca
float Guida::centro_fianco() const {
    if (!direttore_) return io_.posto.s;
    if (!rivale_) return io_.posto.s + 2.0f;
    const float d = distacco(), solo = std::clamp((std::abs(d) - 9.0f) / 6.0f, 0.0f, 1.0f);   // oltre i nove metri l'altra è fuori quadro: si torna su chi gioca
    return io_.posto.s + std::lerp(std::clamp(2.4f + d * 0.5f, -3.8f, 4.2f), 2.0f, solo);     // un po' avanti: alla partenza il muso di chi sta dietro spunta
}

static constexpr float DIETRO_LA_LAMIERA = 4.6f;   // m dall'asse, sulla Collina: il guardrail sta a 5,75

Sguardo Guida::sguardo() const {
    const V3 p = io_.a_terra().t;
    const auto& st = io_.veicolo->stato();
    const auto q = percorso_.in(io_.posto.s);
    if (dal_ciglio_ && vista_ == Inquadratura::inseguimento) return *dal_ciglio_;
    const float yaw = io_.imbardata(), quota = q.p.z - (vista_ == Inquadratura::abitacolo ? io_.cade : 0.0f);
    Sguardo g;
    if (vista_ == Inquadratura::abitacolo) {   // gli occhi stanno nella cassa: se il muso affonda, l'orizzonte sale
        const V3 o = io_.modello.occhio_guida() + abitacolo_.occhio;
        const float x = o.x + F(io_.veicolo->braccio_ant()), c = std::cos(yaw), s = std::sin(yaw);
        g.pos = {p.x + c * x - s * o.y, p.y + s * x + c * o.y, quota + o.z + io_.assetto().z}, g.dir = yaw;
        g.focale = abitacolo_.focale, g.cx = abitacolo_.cx, g.orizzonte = abitacolo_.cy + g.focale * (std::sin(q.pendenza) * std::cos(yaw - q.dir) - F(st.beccheggio));
        return g;
    }
    if (vista_ == Inquadratura::fianco) {
        g.campo = {0, FASCIA_ALTA, LARGHEZZA_TELA, FASCIA_BASSA - FASCIA_ALTA}, g.focale = scala_sprite::FOCALE, g.orizzonte = 262;
        g.dir = q.dir + (da_destra() ? PIG : -PIG) * 0.5f, g.pos = percorso_.punto_a(centro_fianco(), occhio_di_fianco(*luogo_, da_destra())), g.pos.z = quota + scala_sprite::QUOTA_BASSA;
        return g;
    }
    // il centro dell'auto sta sempre a 8,5 m: è la distanza a cui è disegnata, e i suoi pixel restano interi
    const float centro = F(io_.veicolo->braccio_ant()) - io_.modello.passo * 0.5f, dist = scala_sprite::FOCALE / scala_sprite::misura(1);
    const V3 c = {p.x + std::cos(yaw) * centro, p.y + std::sin(yaw) * centro, 0};
    const float cd = std::cos(camera_dir_), sd = std::sin(camera_dir_), lato = (io_.posto.d - camera_d_);
    g.campo = {0, FASCIA_ALTA, LARGHEZZA_TELA, FASCIA_BASSA - FASCIA_ALTA}, g.focale = scala_sprite::FOCALE, g.dir = camera_dir_;
    g.pos = {c.x - cd * dist + sd * lato, c.y - sd * dist - cd * lato, quota + scala_sprite::QUOTA_ALTA};
    if (collina_) {                                          // chi insegue resta fra i due guardrail, anche quando l'auto li sfiora
        const float s_qui = io_.posto.s - dist, d = percorso_.proietta(g.pos.x, g.pos.y, s_qui).d, dentro = std::clamp(d, -DIETRO_LA_LAMIERA, DIETRO_LA_LAMIERA), dir = percorso_.in(s_qui).dir;
        g.pos.x -= std::sin(dir) * (dentro - d), g.pos.y += std::cos(dir) * (dentro - d);
    }
    const float pend = std::sin(q.pendenza) * std::cos(camera_dir_ - q.dir);
    g.pos.z -= pend * dist, g.orizzonte = 146 - F(coda_) + g.focale * pend;
    return g;
}

Sguardo Guida::retrovisore() const {
    const V3 p = io_.a_terra().t;
    const auto q = percorso_.in(io_.posto.s);
    const float yaw = io_.imbardata(), x = F(io_.veicolo->braccio_ant()) - io_.modello.passo - 0.6f;
    Sguardo g;
    g.campo = {0, 0, specchio_.larghezza(), specchio_.altezza()}, g.dir = std::remainder(yaw + PIG, 2 * PIG);
    g.focale = F(static_cast<double>(g.campo.w)) * 0.95f, g.cx = F(static_cast<double>(g.campo.w)) * 0.5f;
    g.orizzonte = F(static_cast<double>(g.campo.h)) * 0.46f - g.focale * std::sin(q.pendenza) * std::cos(yaw - q.dir);
    g.pos = {p.x + std::cos(yaw) * x, p.y + std::sin(yaw) * x, q.p.z + scala_sprite::QUOTA_BASSA + 0.1f};
    return g;
}

// Quanta luce ha addosso si legge a metà auto: i suoi fari guardano avanti, quelli di chi la segue la prendono in pieno
const Tinte& Guida::tinte_di(const Mezzo& m) const {
    const bool frena = m.ultimi.freno > 0.02;
    const V3 p = m.a_terra().t;
    const float yaw = m.imbardata(), dietro = F(m.veicolo->braccio_ant()) - m.modello.passo * 0.5f;
    if (const int l = luogo_->chiaro({p.x + dietro * std::cos(yaw), p.y + dietro * std::sin(yaw), p.z}); l >= 0) return m.di_notte[frena][static_cast<std::size_t>(l)];
    return frena ? m.tinte_freno : m.tinte;
}

void Guida::accendi_fari() const {
    if (!luogo_->luce(0)) return;
    std::vector<Luogo::Faro> v;
    for (const Mezzo* m : {&io_, static_cast<const Mezzo*>(rivale_.get())}) {
        if (!m) continue;
        const V3 p = m->a_terra().t;
        const float yaw = m->imbardata(), avanti = F(m->veicolo->braccio_ant()) + 0.6f, q = percorso_.in(m->posto.s).pendenza;
        v.push_back({{p.x + avanti * std::cos(yaw), p.y + avanti * std::sin(yaw), p.z + 0.65f}, yaw, q - m->assetto().becc - 0.01f});
    }
    luogo_->fari(v);
}

void Guida::abbaglia(Tela& t, const Mezzo& m, const Sguardo& g, float ang, int fondo) const {
    const float guarda = -std::cos(ang);                      // 1 se punta dritto verso chi guarda
    if (!luogo_->luce(0) || guarda < 0.25f || vista_ == Inquadratura::fianco) return;
    const V3 p = m.a_terra().t;
    const float yaw = m.imbardata(), avanti = F(m.veicolo->braccio_ant()) + 0.72f, largo = 0.37f * F(m.veicolo->scheda().telaio.larghezza);
    const auto* fondi = t.fondi();
    for (const float d : {-largo, largo}) {
        const auto q = g.proietta({p.x + avanti * std::cos(yaw) - d * std::sin(yaw), p.y + avanti * std::sin(yaw) + d * std::cos(yaw), p.z + 0.66f - m.cade});
        if (q.lontano < 1.5f) continue;
        const float r = std::max(1.0f, 0.10f * q.misura), alone = r * (1.6f + 1.7f * guarda);
        const int R = static_cast<int>(alone) + 1, x0 = static_cast<int>(q.x), y0 = static_cast<int>(q.y);
        for (int y = -R; y <= R; ++y)
            for (int x = -R; x <= R; ++x) {
                const int xx = x0 + x, yy = y0 + y;
                if (yy >= fondo || xx < 0 || xx >= t.larghezza() || (fondi && yy >= fondi[xx])) continue;
                const float h = std::hypot(static_cast<float>(x), static_cast<float>(y));
                if (h <= r) t.pixel(xx, yy, static_cast<std::uint8_t>(LUCI * 16 + (h < 0.6f * r ? 15 : 13)));
                else if (h <= alone && (xx + yy) % 2 == 0) t.pixel(xx, yy, static_cast<std::uint8_t>(LUCI * 16 + (h < 0.5f * (r + alone) ? 12 : 10)));
            }
    }
}

void Guida::incolla(Tela& t, const Mezzo& m, const Sguardo& g, bool alta, int fondo) const {
    const auto& st = m.veicolo->stato();
    const float yaw = m.imbardata(), centro = F(m.veicolo->braccio_ant()) - m.modello.passo * 0.5f;
    V3 p = m.a_terra().t + V3{std::cos(yaw), std::sin(yaw), 0} * centro;
    p.z = percorso_.in(m.posto.s).p.z - m.cade;
    auto q = g.proietta(p);
    if (q.lontano < 1.2f) return;
    float ang = std::remainder(yaw - std::atan2(p.y - g.pos.y, p.x - g.pos.x), 2 * PIG), curva = 0;
    if (vista_ == Inquadratura::fianco) {   // la strada è srotolata: conta solo quanto è lontano lungo e di traverso
        const float lato = da_destra() ? -1.0f : 1.0f, dist = lato * (occhio_di_fianco(*luogo_, da_destra()) - m.posto.d);
        if (dist < 1.5f) return;
        const auto gobba = luogo_->gobba(m.posto.s, centro_fianco());
        q.misura = g.focale / dist, q.x = g.cx - lato * (m.posto.s - centro_fianco()) * q.misura, q.y = g.orizzonte + (scala_sprite::QUOTA_BASSA - gobba.su) * q.misura;
        curva = lato * gobba.pende;                          // px in giù per ogni px verso destra
        ang = std::remainder(yaw - percorso_.in(m.posto.s).dir, 2 * PIG) + lato * PIG * 0.5f;
    }
    const auto s = m.sprite->scegli(alta, ang * 180 / PIG, q.misura);
    Posa_sprite posa{std::round(q.x), std::round(q.y), q.misura / s.misura, 0, fondo, false};
    if (std::abs(posa.scala - 1.0f) < 0.07f) posa.scala = 1.0f;
    const Tinte& tinte = tinte_di(m);
    posa.pende = std::abs(curva) < 0.004f ? 0.0f : curva;
    const auto& ruote = s.vista->ruote(m.cerchi, std::abs(st.u) > 6);
    const float su = std::round(m.stacco() * q.misura);
    if (su < 1) octane::incolla(t, *s.foglio, ruote, posa, tinte, ombra_);
    else octane::incolla_ombra(t, *s.foglio, ruote, posa, ombra_);   // in volo l'ombra resta a terra, e le ruote no
    // la cassa sulle molle: su e giù, e inclinata a gradini. Da dietro si vede il rollio, di fianco il beccheggio
    const auto [z, becc] = m.assetto();
    const float roll = F(st.rollio), ca = std::cos(ang), sa = std::sin(ang);
    const float limite = su < 1 ? 0.08f : 0.22f;
    if (su >= 1) {                                           // in volo cassa e ruote sono una cosa sola: il muso resta su mentre la strada scende
        static const Tinte SENZA = tinte_uguali();
        const float terra = posa.y;
        posa.y -= su, posa.pende = std::clamp(-becc * sa, -limite, limite) + curva;
        octane::incolla(t, *s.foglio, ruote, posa, tinte, SENZA), posa.y = terra;
    }
    posa.y -= std::round((z + becc * 1.35f * ca) * q.misura);
    posa.pende = std::clamp(roll * ca - becc * sa, -limite, limite) + curva;
    octane::incolla(t, *s.foglio, s.vista->cassa(true, m.capote), posa, tinte, ombra_);
    abbaglia(t, m, g, ang, fondo);
}

Luogo::Comparsa Guida::comparsa(const Mezzo& m, const Sguardo& g, bool alta) const {
    return {m.posto.s, [this, &m, g, alta](Tela& t, int fondo) { incolla(t, m, g, alta, fondo); }, false, m.posto.d};
}

// Lo specchietto è una seconda vista del mondo, piccola, girata all'indietro: ci si vede davvero chi sta dietro. A scambiare destra e sinistra pensa l'abitacolo
void Guida::rifletti() {
    const Sguardo g = retrovisore();
    std::vector<Luogo::Comparsa> v;
    if (rivale_ && (passo_ || (distacco() < 1.0f && distacco() > -120.0f))) v.push_back(comparsa(*rivale_, g, false));   // sul Passo chi sta davanti può essere dietro, una traversa più giù
    metti_barili(v, g, false);
    luogo_->disegna(specchio_, g, io_.posto.s, tempo_, ombra_, std::move(v));
}

// Quello che chi guida deve sapere subito; vuoto se va tutto bene
std::string Guida::messaggio() const {
    const auto& st = io_.veicolo->stato();
    char b[96];
    if (!annuncio_.empty()) return annuncio_;
    if (st.liquidi.benzina <= 0) return legenda_->testo("SENZA BENZINA: SOCCORSO CON {soccorso}");
    if (st.liquidi.bolle) return "L'ACQUA BOLLE";
    if (io_.veicolo->scheda().liquidi.acqua <= 0 && st.liquidi.acqua > 230) return "TESTE ROVENTI: ALZA IL PIEDE";
    if (leva_da_ < 2.2) return avvisa_leva_;
    if (io_.ridotte && !st.ridotte) return "RIDOTTE: FERMATI PER INNESTARLE";
    if (!io_.ridotte && st.ridotte) return "RIDOTTE: FERMATI PER TOGLIERLE";
    if (io_.veicolo->scheda().liquidi.miscela > 0 && st.liquidi.miscela <= 0) return "MISCELA FINITA: IL TURBO NON SPINGE";
    if (const auto& u = st.urto; u.urti > 0 && u.libera < 3.0) {   // per tre secondi la riga racconta il colpo
        const double lamiera = *std::max_element(u.ammaccatura.begin(), u.ammaccatura.end());
        std::snprintf(b, sizeof b, "%s %.0f KM/H  %.1f G  LAMIERA %.0f CM", u.sfondata >= 0 ? "GUARDRAIL SFONDATO" : "URTO", u.velocita * 3.6, u.picco_g, lamiera * 100);
        return b;
    }
    return {};
}

QuadroSonoro Guida::suono() const {
    QuadroSonoro q;
    const Sguardo g = sguardo();
    const bool dentro = vista_ == Inquadratura::abitacolo;
    const auto velocita = [](const Mezzo& m) { const auto& st = m.veicolo->stato(); const double a = static_cast<double>(m.imbardata()); return std::array{st.u * std::cos(a) - st.v * std::sin(a), st.u * std::sin(a) + st.v * std::cos(a)}; };
    const auto mia = velocita(io_);
    const auto ascolta = [&](const Mezzo& m, SuonoAuto& a, bool propria) {
        const auto& st = m.veicolo->stato();
        const auto& mo = m.veicolo->scheda().motore;
        a.voce = m.voce, a.omega = st.omega_motore, a.minimo = mo.omega_minimo, a.massimo = mo.omega_massimo, a.acceso = st.acceso, a.carico = std::clamp(st.farfalla, 0.0, 1.0), a.dentro = dentro && propria;
        double stride = 0;
        for (const auto& r : st.ruote) {
            const double striscia = std::max(std::abs(r.omega * m.veicolo->scheda().gomme.raggio - st.u), 0.8 * std::abs(st.v) + 0.02 * std::abs(st.u));
            stride = std::max(stride, std::clamp((r.impegno - 0.92) * 1.6, 0.0, 1.0) * std::clamp(striscia / 3, 0.0, 1.0));
        }
        a.gomme = stride;
        if (mo.soffio == Soffio::turbo && mo.sovrapressione > 0) a.turbina = std::clamp(st.sovrapressione / mo.sovrapressione, 0.0, 1.0);
        const V3 p = m.a_terra().t;
        const double dx = static_cast<double>(p.x - g.pos.x), dy = static_cast<double>(p.y - g.pos.y), lontano = std::max(1.0, std::hypot(dx, dy));
        const double riferimento = vista_ == Inquadratura::fianco ? static_cast<double>(luogo_->ripresa().fianco) : 8.5;
        a.volume = propria ? 1.0 : std::min(1.0, 1.15 * riferimento / (riferimento * 0.35 + lontano)) * (dentro ? 0.55 : 0.9);
        a.lato = dentro && propria ? 0.0 : (dx * std::sin(static_cast<double>(g.dir)) - dy * std::cos(static_cast<double>(g.dir))) / lontano * (propria ? 0.4 : 0.9);
        if (!propria) {   // chi guarda corre con chi gioca: conta quanto in fretta il rivale si allontana
            const auto sua = velocita(m);
            a.altezza = 343 / std::clamp(343 + ((sua[0] - mia[0]) * dx + (sua[1] - mia[1]) * dy) / lontano, 240.0, 460.0);
        }
    };
    ascolta(io_, q.auto_[0], true);
    if (rivale_) ascolta(*rivale_, q.auto_[1], false);
    else q.auto_[1].volume = 0;
    q.vento = std::hypot(io_.veicolo->stato().u, io_.veicolo->stato().v) * (dentro ? 0.7 : 1.0);
    if (passo_alto_) q.vento = std::hypot(q.vento, (dentro ? 5.0 : 9.0) * (1 + 0.35 * std::sin(tempo() * 0.41) + 0.2 * std::sin(tempo() * 1.13)));   // in cresta soffia sempre, a raffiche
    q.urti = io_.veicolo->stato().urto.urti + botti_, q.colpo = botto_da_ < 0.3 ? 0.6 * botto_ : io_.veicolo->stato().urto.velocita;
    return q;
}

Abitacolo::Lettura Guida::lettura() const {
    const auto& v = *io_.veicolo;
    const auto& st = v.stato();
    Abitacolo::Lettura l;
    l.mph = std::hypot(st.u, st.v) / 0.44704, l.giri = v.giri(), l.rosso = v.scheda().motore.omega_massimo * 30 / PI - 500;
    l.benzina = st.liquidi.benzina / v.scheda().liquidi.serbatoio;
    l.ad_aria = v.scheda().liquidi.acqua <= 0;
    l.acqua = std::clamp(l.ad_aria ? (st.liquidi.acqua - 60.0) / 200.0 : (st.liquidi.acqua - 38.0) / 83.0, 0.0, 1.0);   // da 100 a 250 °F; le teste ad aria da 60 a 260 °C
    if (v.scheda().motore.soffio == Soffio::turbo) {                         // il manometro va dal vuoto alla spinta: a metà c'è l'aria di fuori
        const double piena = std::max(0.05, v.scheda().motore.sovrapressione);
        l.turbo = true, l.soffio = st.sovrapressione > 0.01 ? 0.5 + 0.45 * std::min(1.0, st.sovrapressione / piena) : 0.08 + 0.42 * std::clamp(st.farfalla, 0.0, 1.0);
        l.miscela = v.scheda().liquidi.miscela > 0 ? st.liquidi.miscela / v.scheda().liquidi.miscela : -1;
    }
    if (v.scheda().trasmissione.trazione == Trazione::integrale) l.riduttore = st.ridotte ? 2 : st.integrale ? 1 : 0;
    l.olio = std::clamp(st.liquidi.pressione_olio / 5.5, 0.0, 1.0);          // da 0 a 80 libbre
    l.spia_olio = st.liquidi.pressione_olio < 0.5;                           // il bulbo sul basamento scatta a sette libbre
    l.spia_dinamo = l.giri < 1.12 * v.scheda().motore.omega_minimo * 30 / PI;   // al minimo gira troppo piano per caricare
    l.ampere = std::clamp(0.36 + l.giri / 9000.0, 0.0, 0.68);                // dal regime: l'impianto elettrico non c'è
    l.volante = st.sterzo * v.scheda().sterzo.rapporto, l.marcia = st.marcia, l.automatico = v.scheda().trasmissione.tipo == TipoCambio::automatico;
    l.oscilla = dado_;
    char b[96];
    std::snprintf(b, sizeof b, "%s   MILE %.1f", maiuscole(percorso_.nome).c_str(), static_cast<double>(io_.posto.s) / 1609.344), l.sinistra = b;
    if (rivale_) {
        std::snprintf(b, sizeof b, "%s  %+.0f M", maiuscole(rivale_->modello.nome).c_str(), static_cast<double>(distacco())), l.centro = b;
    }
    if (const std::string m = messaggio(); !m.empty()) l.centro = m;
    std::snprintf(b, sizeof b, "%.0f MPH   %.0f KM/H   %s", l.mph, l.mph * 1.609344, nome_aiuti()), l.destra = b;
    return l;
}

void Guida::soccorso() {
    ++rientri_;
    const auto lamiera = io_.veicolo->stato().urto.ammaccatura;
    io_.colloca(std::min(io_.posto.s, percorso_.lunghezza() - 170.0f), 0.0, true);   // un veicolo nuovo: niente ammaccature né ruote storte
    if (danni_restano_) io_.veicolo->danni(lamiera, {});
    camera_dir_ = percorso_.in(io_.posto.s).dir;
}

void Guida::leva_quattro_ruote() {
    const bool ha = io_.veicolo->scheda().trasmissione.trazione == Trazione::integrale;
    if (ha) io_.quattro_ruote = !io_.quattro_ruote;
    if (ha && !io_.quattro_ruote) io_.ridotte = false;           // le ridotte portano con sé le quattro ruote: togliere queste toglie anche quelle
    avvisa_leva_ = !ha ? "QUEST'AUTO NON HA LE QUATTRO RUOTE MOTRICI" : io_.quattro_ruote ? "QUATTRO RUOTE MOTRICI" : "DUE RUOTE MOTRICI", leva_da_ = 0;
}

void Guida::leva_ridotte() {
    const auto& t = io_.veicolo->scheda().trasmissione;
    const bool ha = t.trazione == Trazione::integrale && t.ridotte > 1;
    if (ha) io_.ridotte = !io_.ridotte, io_.quattro_ruote = io_.quattro_ruote || io_.ridotte;
    avvisa_leva_ = !ha ? "QUEST'AUTO NON HA LE RIDOTTE" : io_.ridotte ? "RIDOTTE" : "MARCE NORMALI", leva_da_ = 0;
}

void Guida::cambia_aiuti() {
    aiuti((livello_aiuti_ + 1) % (impostazioni().di(V::aiuti) == 3 ? 4 : 3));   // MIEI c'è per chi se li è regolati
}

void Guida::aiuti(int livello) {
    livello_aiuti_ = std::clamp(livello, 0, 3);
    io_.pilota.aiuti() = livello_aiuti_ == 0 ? Aiuti::turismo() : livello_aiuti_ == 1 ? Aiuti::sportivo() : livello_aiuti_ == 2 ? Aiuti::esperto() : impostazioni().miei_aiuti();
}

const char* Guida::nome_aiuti() const { return livello_aiuti_ == 0 ? "TURISMO" : livello_aiuti_ == 1 ? "SPORTIVO" : livello_aiuti_ == 2 ? "ESPERTO" : "MIEI"; }

std::string marca_di(const std::string& modello, double ritmo, const std::string& luogo) {
    if (ritmo < 0.999) return "lento";
    return coperto("auto/" + modello + ".") || coperto("officina/" + modello + ".") || coperto("luoghi/" + luogo.substr(0, luogo.find('_')) + ".") ? "mod" : "";
}
std::string Guida::marca() const { return marca_di(io_.id, lenta_ ? 0 : ritmo_, nome_luogo_); }

void Guida::disegna_scena(Tela& t) {
    const Sguardo g = sguardo();
    accendi_fari();
    const bool dentro = vista_ == Inquadratura::abitacolo, fianco = vista_ == Inquadratura::fianco;
    std::vector<Luogo::Comparsa> scena;
    if (rivale_) scena.push_back(comparsa(*rivale_, g, !dentro && !fianco));
    if (!dentro) scena.push_back(comparsa(io_, g, !fianco));
    if (fianco) {
        metti_barili(scena, g, true);
        if (rivale_ && rivale_->posto.d < io_.posto.d) std::swap(scena[0], scena[1]);   // prima chi sta più lontano da chi guarda
        if (rivale_) scena[0].oltre = true;
        scena.push_back({io_.posto.s, [this, g](Tela& u, int) { for (std::size_t i = 0; i < fumo_.size(); ++i) incolla_fumo(u, g, i); }});
        luogo_->disegna_fianco(t, g, centro_fianco(), occhio_di_fianco(*luogo_, da_destra()), tempo_, ombra_, std::move(scena));
    } else {
        for (std::size_t i = 0; i < fumo_.size(); ++i) {
            const auto q = percorso_.proietta(fumo_[i].p.x, fumo_[i].p.y, io_.posto.s);
            scena.push_back({q.s, [this, g, i](Tela& u, int) { incolla_fumo(u, g, i); }, false, q.d, 0.5f});
        }
        metti_barili(scena, g, false);
        luogo_->disegna(t, g, io_.posto.s - (dentro ? 0.0f : 8.5f), tempo_, ombra_, std::move(scena));
    }
    if (dentro) {
        rifletti();
        octane::incolla(t, cofano_, {0, 0, cofano_.w, cofano_.h, 0, 0}, Posa_sprite{}, tinte_di(io_), ombra_);
        abitacolo_.disegna(t, lettura(), specchio_, luogo_->luce(0) ? &buio_ : nullptr);
    }
}

void Guida::disegna(Tela& t, bool strumenti) {
    disegna_scena(t);
    if (!strumenti || vista_ == Inquadratura::abitacolo) return;
    const std::string dove = maiuscole(percorso_.nome);
    const Abitacolo::Lettura l = lettura();
    disegna_strumenti(t, *io_.veicolo, io_.ultimi, l, {dove.c_str(), io_.posto.s / percorso_.lunghezza(), rivale_ ? rivale_->modello.nome : std::string{}, messaggio(), nome_aiuti(), distacco(), rivale_ != nullptr, tempo_, legenda_},
                      piccolo_, doppio_, grande_);
}

}  // namespace octane
