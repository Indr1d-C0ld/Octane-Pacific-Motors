#include "guida.hpp"

#include <algorithm>
#include <cstdio>
#include <numbers>
#include <stdexcept>

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr float PIG = std::numbers::pi_v<float>;
constexpr float CORSIA_DESTRA = -1.72f, CORSIA_SINISTRA = 1.72f;
float F(double v) { return static_cast<float>(v); }
bool fuori(float d) { return d < -7.5f || d > 9.5f; }   // a destra il ciglio; a sinistra oltre la scarpata non si dovrebbe arrivare mai
}  // namespace

// ---------------------------------------------------------------- il mezzo

Mezzo::Mezzo(const std::string& id, const Percorso& p, const Costa& bordi, float c)
    : modello(ModelloAuto::carica(DATI + "/modelli/" + id + ".toml")), veicolo(std::make_unique<Veicolo>(Scheda::carica(DATI + "/auto/" + id + ".toml"))), corsia(c), p_(p), bordi_(bordi) {}

void Mezzo::colloca(float s, double velocita, bool officina) {
    const StatoLiquidi prima = veicolo->stato().liquidi;
    veicolo = std::make_unique<Veicolo>(veicolo->scheda());   // nasce caldo e con il pieno
    StatoLiquidi ora = officina ? veicolo->stato().liquidi : prima;
    if (officina) ora.benzina = std::min(ora.benzina, std::max(prima.benzina, 10.0));
    veicolo->liquidi(ora);
    pilota = Pilota(pilota.aiuti());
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
    ultimi = pilota.traduci(comandi, *veicolo, PASSO, f);
    comandi.cambio = 0;   // la leva si muove una volta sola
    veicolo->passo(ultimi, f, barriere());
    const auto& st = veicolo->stato();
    for (std::size_t i = 0; i < 4; ++i) giro_[i] = std::remainder(giro_[i] + st.ruote[i].omega * PASSO, 2 * PI);
    const float c = std::cos(dir0), s = std::sin(dir0), x = F(st.x), y = F(st.y);
    posto = p_.proietta(origine_.x + c * x - s * y, origine_.y + s * x + c * y, posto.s);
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
    const auto linea = [&](int id, TipoBarriera tipo, float d, float da, float a) {   // la tangente nel punto più vicino all'auto
        const V3 w = p_.punto_a(posto.s, d);
        const double ex = w.x - origine_.x, ey = w.y - origine_.y, lato = d < 0 ? 1.0 : -1.0;
        Barriera& b = vicine_[n++];
        b = {id, tipo, c * ex + s * ey, c * ey - s * ex, -std::sin(dir) * lato, std::cos(dir) * lato};
        if (d < 0) b.da = da, b.a = a;   // a destra la tangente va nel verso di marcia
    };
    linea(0, TipoBarriera::scarpata, Costa::FILO_SCARPATA, 0, 0);
    const auto& g = bordi_.guardrail();
    const float k = 1.0f - q.curva * Costa::FILO_GUARDRAIL;
    for (std::size_t i = 0; i < g.size() && n < vicine_.size(); ++i)
        if (g[i].a > posto.s - 9.0f && g[i].da < posto.s + 9.0f) linea(static_cast<int>(i) + 1, TipoBarriera::guardrail, Costa::FILO_GUARDRAIL, (g[i].da - posto.s) * k, (g[i].a - posto.s) * k);
    return {vicine_.data(), n};
}

Fondo Mezzo::fondo() const {
    Fondo f;
    const auto& st = veicolo->stato();
    const auto q = p_.in(posto.s);
    const float yaw = dir0 + F(st.imbardata), rel = yaw - q.dir, c = std::cos(rel), s = std::sin(rel);
    // pendenza e inclinazione della strada viste dall'auto, che può essere di traverso
    f.pendenza = q.pendenza * c + q.inclinazione * s, f.inclinazione = -q.pendenza * s + q.inclinazione * c;
    const auto& t = veicolo->scheda().telaio;
    for (std::size_t i = 0; i < 4; ++i) {
        const float px = F(i < 2 ? veicolo->braccio_ant() : -veicolo->braccio_post()), py = F((i % 2 == 0 ? 0.5 : -0.5) * (i < 2 ? t.carreggiata_ant : t.carreggiata_post));
        const float d = posto.d + px * s + py * c, ss = posto.s + px * c - py * s;
        const float a = std::abs(d), onda = std::sin(ss * 0.71f) * 0.4f + std::sin(ss * 1.93f + d) * 0.35f + std::sin(ss * 4.7f + 2.0f * d) * 0.25f;
        if (a < p_.corsia + 0.08f) f.aderenza[i] = 1.0, f.quota[i] = 0.0035 * static_cast<double>(onda);
        else if (a < 5.6f) f.aderenza[i] = 0.62, f.quota[i] = 0.012 * static_cast<double>(onda) - 0.01;
        else f.aderenza[i] = 0.5, f.quota[i] = 0.03 * static_cast<double>(onda) - 0.03;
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

Posa Mezzo::a_terra() const {
    const auto& st = veicolo->stato();
    const float c = std::cos(dir0), s = std::sin(dir0), x = F(st.x), y = F(st.y);
    V3 p{origine_.x + c * x - s * y, origine_.y + s * x + c * y, 0};
    p.z = p_.punto_a(posto.s, posto.d).z;
    const auto q = p_.in(posto.s);
    return {giro_z(q.dir) * giro_y(-q.pendenza) * giro_x(q.inclinazione) * giro_z(dir0 + F(st.imbardata) - q.dir), p};
}

AspettoAuto Mezzo::aspetto() const {
    const auto& st = veicolo->stato();
    const Posa terra = a_terra();
    const float a = F(veicolo->braccio_ant()), h = F(veicolo->scheda().telaio.baricentro);
    AspettoAuto v;
    // la cassa beccheggia e rolla attorno al baricentro; le ruote restano sulla strada
    v.cassa = terra * Posa{giro_y(F(st.beccheggio)) * giro_x(F(st.rollio)), {0, 0, F(st.z) + h}} * Posa{{}, {a, 0, -h}};
    for (std::size_t i = 0; i < 4; ++i) {
        const float lato = i % 2 == 0 ? 1.0f : -1.0f, x = i < 2 ? a : a - modello.passo, sterzo = i < 2 ? F(st.sterzo) : 0.0f;
        v.ruote[i] = terra * Posa{giro_z(sterzo + (lato > 0 ? 0.0f : PIG)), {x, lato * modello.carreggiata[i / 2] * 0.5f, modello.ruota.raggio}};
        v.giro[i] = F(giro_[i]), v.strisciata[i] = std::abs(F(st.ruote[i].omega)) / 60.0f;
    }
    v.freno = ultimi.freno > 0.02, v.targa = targa, v.vernice = vernice;
    return v;
}

// ---------------------------------------------------------------- la scena

Guida::Guida(const std::string& id, const std::string& colore, const std::string& luogo, float partenza, double lancio, const std::string& rivale, float davanti)
    : percorso_(Percorso::carica(DATI + "/luoghi/" + luogo + ".toml")), costa_(percorso_, 1965), io_(id, percorso_, costa_, CORSIA_DESTRA), piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")),
      medio_(Carattere::carica(DATI + "/caratteri/stampino16.fnt")), abitacolo_(Abitacolo::carica(DATI + "/abitacoli/" + id + ".toml", piccolo_, medio_)),
      palette_(Palette::carica(DATI + "/palette/giorno.pal")), quadro_specchio_(abitacolo_.specchio.w, abitacolo_.specchio.h), specchio_(abitacolo_.specchio.w, abitacolo_.specchio.h) {
    const auto tingi = [&](const ModelloAuto& m, const std::string& nome, Rampa banco) {
        for (const auto& [n, c] : m.colori)
            if (n == nome) { palette_.vernicia(banco, c); return; }
        throw std::runtime_error(m.nome + ": colore sconosciuto «" + nome + "»");
    };
    tingi(io_.modello, colore.empty() ? io_.modello.colore : colore, VERNICE_A);
    palette_.vernicia(VERNICE_C, io_.modello.seconda);
    io_.targa = "OCT 965";
    if (!rivale.empty()) {
        rivale_ = std::make_unique<Mezzo>(rivale, percorso_, costa_, CORSIA_SINISTRA);
        std::string tinta = rivale_->modello.colore;
        if (rivale == id)   // due auto uguali non si presentano dello stesso colore
            for (const auto& [n, c] : rivale_->modello.colori) if (n != (colore.empty() ? io_.modello.colore : colore)) tinta = n;
        tingi(rivale_->modello, tinta, VERNICE_B);
        rivale_->vernice = VERNICE_B, rivale_->targa = "KING 69";
        rivale_->colloca(partenza + davanti, lancio);
    }
    foschia_.calcola(palette_, {150, 206, 255});
    luce_.sole = unita({0.52f, -0.80f, 0.40f});
    io_.colloca(partenza, lancio);
    dir_camera_ = io_.dir0;
}

void Guida::avanza(double dt, const ComandiGiocatore& g) {
    resto_ += dt, tempo_ += dt;
    ComandiGiocatore miei = g, suoi;
    if (rivale_) {   // resta in vista: tira se è vicino, aspetta se è lontano. Guida con gli stessi comandi e la stessa fisica del giocatore
        const double u = io_.veicolo->stato().u;
        suoi = rivale_->pilota_automatico(std::clamp(u + 0.30 * (15.0 - static_cast<double>(distacco())), 0.0, 60.0));
        if (u < 1.5 && distacco() > 12.0f) suoi.gas = 0, suoi.freno = 0.6;
    }
    while (resto_ >= PASSO) {
        resto_ -= PASSO;
        io_.passo(miei);
        if (!rivale_) continue;
        rivale_->passo(suoi);
        if (io_.spostata || rivale_->spostata) contatto_ = {}, io_.spostata = rivale_->spostata = false;
        scontra(*io_.veicolo, io_.posto_comune(), *rivale_->veicolo, rivale_->posto_comune(), contatto_);
    }
    const auto& st = io_.veicolo->stato();
    const float scia = st.u > 3 ? F(std::atan2(st.v, st.u)) : 0.0f, voluta = io_.imbardata() + 0.7f * scia, h = F(std::min(dt, 0.05));
    dir_camera_ += std::remainder(voluta - dir_camera_, 2 * PIG) * (1.0f - std::exp(-F(dt) * 5.5f));
    vdado_ += h * (-26.0f * std::sin(dado_) - 1.6f * vdado_ + 2.6f * std::clamp(F(st.ay), -9.0f, 9.0f)), dado_ = std::clamp(dado_ + h * vdado_, -1.2f, 1.2f);
    // guardrail e scarpata fermano l'auto. Chi passa da un varco, o sfonda, arriva al ciglio: lì lo si rimette in strada
    if (fuori(io_.posto.d)) soccorso();
    if (io_.posto.s > percorso_.lunghezza() - 160.0f) {
        io_.colloca(12.0f, 0.0), dir_camera_ = io_.dir0;
        if (rivale_) rivale_->colloca(27.0f, 0.0, true);
    }
    if (rivale_ && (fuori(rivale_->posto.d) || std::abs(distacco()) > 160.0f || rivale_->posto.s > percorso_.lunghezza() - 100.0f))
        rivale_->colloca(std::clamp(io_.posto.s + 25.0f, 5.0f, percorso_.lunghezza() - 110.0f), std::max(0.0, st.u), true);
}

Camera Guida::camera() const {
    const V3 p = io_.a_terra().t;
    const auto dir = [](float a) { return V3{std::cos(a), std::sin(a), 0}; };
    const float yaw = io_.imbardata(), pend = std::sin(percorso_.in(io_.posto.s).pendenza * std::cos(dir_camera_ - percorso_.in(io_.posto.s).dir));
    if (vista_ == Inquadratura::abitacolo) {   // gli occhi stanno nella cassa: se il muso affonda, l'orizzonte sale
        const Posa cassa = io_.aspetto().cassa;
        Camera c;
        c.pos = cassa * (io_.modello.occhio_guida() + abitacolo_.occhio), c.r = {-cassa.r.b, cassa.r.c, cassa.r.a}, c.focale = abitacolo_.focale, c.cx = abitacolo_.cx, c.cy = abitacolo_.cy;
        return c;
    }
    switch (vista_) {
        case Inquadratura::bassa: return Camera::guarda(p - dir(dir_camera_ + 0.42f) * 5.0f + V3{0, 0, 0.75f - 5.0f * pend}, p + V3{0, 0, 0.72f} + dir(dir_camera_) * 0.9f, 800);
        case Inquadratura::laterale: return Camera::guarda(p + dir(yaw + PIG * 0.5f) * 7.2f + dir(yaw) * 0.6f + V3{0, 0, 1.05f}, p + V3{0, 0, 0.72f}, 1050);
        case Inquadratura::elicottero: return Camera::guarda(p - dir(dir_camera_ - 0.75f) * 24.0f + V3{0, 0, 13.0f}, p + dir(dir_camera_) * 9.0f, 780);
        case Inquadratura::muso: return Camera::guarda(p + dir(yaw + 0.55f) * 6.2f + V3{0, 0, 1.0f}, p + V3{0, 0, 0.62f}, 860);
        default: return Camera::guarda(p - dir(dir_camera_) * 7.9f + V3{0, 0, 2.15f - 7.9f * pend}, p + dir(dir_camera_) * 9.0f + V3{0, 0, 1.0f + 9.0f * pend}, 850);
    }
}

Camera Guida::retrovisore() const {
    const Posa cassa = io_.aspetto().cassa;
    const V3 o = io_.modello.occhio_guida();
    Camera c;
    c.pos = cassa * V3{-io_.modello.passo - 0.6f, 0, o.z + 0.12f}, c.r = {cassa.r.b, cassa.r.c, -cassa.r.a};
    c.w = F(abitacolo_.specchio.w), c.h = F(abitacolo_.specchio.h), c.cx = c.w * 0.5f, c.cy = c.h * 0.42f, c.focale = c.w * 0.95f;
    return c;
}

// Lo specchietto è una seconda vista del mondo, piccola: ci si vede davvero chi sta dietro
void Guida::rifletti() {
    const Camera c = retrovisore();
    costa_.prepara(c, luce_, io_.posto.s, tempo_, 420.0f);
    std::vector<const ModelloAuto::Vista*> v;
    if (rivale_ && distacco() < 1.0f && distacco() > -90.0f) rivale_->modello.prepara(rivale_->vista_riflessa, rivale_->aspetto(), c, luce_), v.push_back(&rivale_->vista_riflessa);
    a_fasce(quadro_specchio_.altezza(), [&](Fascia f) {
        quadro_specchio_.pulisci(f);
        for (const auto* a : v) rivale_->modello.disegna(quadro_specchio_, f, *a, c, luce_, 2);
        costa_.disegna(quadro_specchio_, f, c, luce_, v);
        costa_.sfondo(quadro_specchio_, f, c, luce_);
    });
    a_fasce(quadro_specchio_.altezza(), [&](Fascia f) { quadro_specchio_.risolvi(specchio_, f, foschia_, [](float) { return 0.0f; }); });
}

Abitacolo::Lettura Guida::lettura() const {
    const auto& v = *io_.veicolo;
    const auto& st = v.stato();
    Abitacolo::Lettura l;
    l.mph = std::hypot(st.u, st.v) / 0.44704, l.giri = v.giri(), l.rosso = v.scheda().motore.omega_massimo * 30 / PI - 500;
    l.benzina = st.liquidi.benzina / v.scheda().liquidi.serbatoio;
    l.acqua = std::clamp((st.liquidi.acqua - 38.0) / 83.0, 0.0, 1.0);        // da 100 a 250 °F
    l.olio = std::clamp(st.liquidi.pressione_olio / 5.5, 0.0, 1.0);          // da 0 a 80 libbre
    l.ampere = std::clamp(0.36 + l.giri / 9000.0, 0.0, 0.68);                // dal regime: l'impianto elettrico non c'è
    l.volante = st.sterzo * v.scheda().sterzo.rapporto, l.marcia = st.marcia, l.automatico = v.scheda().trasmissione.tipo == TipoCambio::automatico;
    l.oscilla = dado_;
    char b[96];
    std::snprintf(b, sizeof b, "%s   MILE %.1f", "LITORANEA", static_cast<double>(io_.posto.s) / 1609.344), l.sinistra = b;
    if (rivale_) {
        std::string n = rivale_->modello.nome;
        for (char& c : n) c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
        std::snprintf(b, sizeof b, "%s  %+.0f M", n.c_str(), static_cast<double>(distacco())), l.centro = b;
    }
    if (st.liquidi.benzina <= 0) l.centro = "SENZA BENZINA: TASTO R";
    else if (st.liquidi.bolle) l.centro = "L'ACQUA BOLLE";
    if (const auto& u = st.urto; u.urti > 0 && u.libera < 3.0) {   // per tre secondi la riga racconta il colpo
        const double lamiera = *std::max_element(u.ammaccatura.begin(), u.ammaccatura.end());
        std::snprintf(b, sizeof b, "%s %.0f KM/H  %.1f G  LAMIERA %.0f CM", u.sfondata >= 0 ? "GUARDRAIL SFONDATO" : "URTO", u.velocita * 3.6, u.picco_g, lamiera * 100), l.centro = b;
    }
    std::snprintf(b, sizeof b, "%.0f MPH   %.0f KM/H   %s", l.mph, l.mph * 1.609344, nome_aiuti()), l.destra = b;
    return l;
}

void Guida::soccorso() {
    ++rientri_;
    io_.colloca(std::min(io_.posto.s, percorso_.lunghezza() - 170.0f), 0.0, true);   // un veicolo nuovo: niente ammaccature né ruote storte
    dir_camera_ = io_.dir0;
}

void Guida::cambia_aiuti() {
    livello_aiuti_ = (livello_aiuti_ + 1) % 3;
    io_.pilota.aiuti() = livello_aiuti_ == 0 ? Aiuti::turismo() : livello_aiuti_ == 1 ? Aiuti::sportivo() : Aiuti::esperto();
}

const char* Guida::nome_aiuti() const { return livello_aiuti_ == 0 ? "TURISMO" : livello_aiuti_ == 1 ? "SPORTIVO" : "ESPERTO"; }

void Guida::disegna(Tela& t, bool strumenti) {
    const bool dentro = vista_ == Inquadratura::abitacolo;
    costa_.aggiorna_cielo(luce_);
    if (dentro) rifletti();
    Camera c = camera();
    if (vista_ == Inquadratura::inseguimento || vista_ == Inquadratura::bassa)   // chi riprende da vicino resta di qua dal guardrail
        if (const auto dove = percorso_.proietta(c.pos.x, c.pos.y, io_.posto.s); dove.d < -5.1f) {
            const V3 q = percorso_.punto_a(dove.s, -5.1f);
            c.pos.x = q.x, c.pos.y = q.y;
        }
    if (!dentro) c.pos.z = std::max(c.pos.z, costa_.quota(io_.posto.s, std::clamp(percorso_.proietta(c.pos.x, c.pos.y, io_.posto.s).d, -60.0f, 60.0f)) + 0.35f);   // mai sotto terra
    io_.vista.dall_interno = dentro;
    std::vector<const ModelloAuto::Vista*> in_scena{&io_.vista};
    if (rivale_) in_scena.push_back(&rivale_->vista);
    in_parallelo(rivale_ ? 3 : 2, [&](int i) {
        if (i == 0) costa_.prepara(c, luce_, io_.posto.s, tempo_);
        else if (Mezzo& m = i == 1 ? io_ : *rivale_; true) m.modello.prepara(m.vista, m.aspetto(), c, luce_);
    });
    quadro_.copri(dentro ? abitacolo_.maschera() : nullptr);
    a_fasce(quadro_.altezza(), [&](Fascia f) {
        quadro_.pulisci(f);
        io_.modello.disegna(quadro_, f, io_.vista, c, luce_, 1);
        if (rivale_) rivale_->modello.disegna(quadro_, f, rivale_->vista, c, luce_, 2);
        costa_.disegna(quadro_, f, c, luce_, in_scena);
        costa_.sfondo(quadro_, f, c, luce_);
    });
    a_fasce(quadro_.altezza(), [&](Fascia f) { quadro_.risolvi(t, f, foschia_, [](float d) { return d > 9e4f ? 0.0f : Costa::velo(d); }); });
    if (dentro) abitacolo_.disegna(t, lettura(), specchio_);
    else if (strumenti) disegna_strumenti(t, *io_.veicolo, io_.ultimi, piccolo_, medio_, nome_aiuti());
}

}  // namespace octane
