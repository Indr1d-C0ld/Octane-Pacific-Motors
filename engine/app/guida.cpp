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
// La vista di fianco, sempre a 9,4 m dalla corsia di destra: da soli si guarda dal monte verso il mare; con un rivale dal mare, così sta dietro e non copre l'auto di chi gioca
constexpr float DAL_MONTE = CORSIA_DESTRA + 9.4f, DAL_MARE = CORSIA_DESTRA - 9.4f;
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

// ---------------------------------------------------------------- la scena

Guida::Guida(const std::string& id, const std::string& colore, const std::string& luogo, float partenza, double lancio, const std::string& rivale, float davanti)
    : percorso_(Percorso::carica(DATI + "/luoghi/" + luogo + ".toml")), costa_(percorso_, 1965), io_(id, percorso_, costa_, CORSIA_DESTRA), piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")),
      medio_(Carattere::carica(DATI + "/caratteri/stampino16.fnt")), doppio_(piccolo_.doppio()), grande_(doppio_.doppio()), abitacolo_(Abitacolo::carica(DATI + "/abitacoli/" + id + ".toml", piccolo_, medio_)),
      palette_(Palette::carica(DATI + "/palette/tramonto.pal")), specchio_(abitacolo_.specchio.w, abitacolo_.specchio.h) {
    costa_.carica_sprite(DATI + "/sprite");
    ombra_ = palette_.ombra(0.62);
    const auto prepara = [&](Mezzo& m, const std::string& nome, Rampa banco) {   // i fogli sono dipinti con VERNICE_A e VERNICE_C: qui prendono i colori di quest'auto
        const auto c = std::find_if(m.modello.colori.begin(), m.modello.colori.end(), [&](const auto& x) { return x.first == nome; });
        if (c == m.modello.colori.end()) throw std::runtime_error(m.modello.nome + ": colore sconosciuto «" + nome + "»");
        palette_.vernicia(banco, c->second);
        m.tinte = tinte_uguali();
        palette_.ritingi(m.tinte, VERNICE_C, m.modello.seconda);
        for (std::size_t i = 0; i < 16; ++i) m.tinte[VERNICE_A * 16 + i] = static_cast<std::uint8_t>(banco * 16 + static_cast<int>(i));
        m.tinte_freno = m.tinte;
        for (std::size_t i = 0; i < 4; ++i) m.tinte_freno[LUCI * 16 + i] = static_cast<std::uint8_t>(LUCI * 16 + 4 + (i > 1));
    };
    const std::string mio = colore.empty() ? io_.modello.colore : colore;
    prepara(io_, mio, VERNICE_A);
    io_.sprite = std::make_shared<const FoglioAuto>(FoglioAuto::carica(DATI + "/sprite/auto/" + id));
    cofano_ = Immagine::png(DATI + "/sprite/auto/" + id + "/cofano.png");
    if (!rivale.empty()) {
        rivale_ = std::make_unique<Mezzo>(rivale, percorso_, costa_, CORSIA_SINISTRA);
        std::string tinta = rivale_->modello.colore;
        if (rivale == id)   // due auto uguali non si presentano dello stesso colore
            for (const auto& [n, c] : rivale_->modello.colori) if (n != mio) tinta = n;
        prepara(*rivale_, tinta, VERNICE_B);
        rivale_->sprite = rivale == id ? io_.sprite : std::make_shared<const FoglioAuto>(FoglioAuto::carica(DATI + "/sprite/auto/" + rivale));
        rivale_->colloca(partenza + davanti, lancio);
    }
    io_.colloca(partenza, lancio);
    camera_d_ = CORSIA_DESTRA * 0.7f, camera_dir_ = io_.dir0;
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
    const float h = F(std::min(dt, 0.05)), molle = 1.0f - std::exp(-F(dt) * 6.0f);
    // chi insegue tiene la strada, non l'auto: così le derapate si vedono di lato, dal foglio delle angolazioni
    camera_d_ += (io_.posto.d * 0.78f - camera_d_) * molle;
    const V3 da = percorso_.punto_a(io_.posto.s - 4.0f, camera_d_), verso = percorso_.punto_a(io_.posto.s + 12.0f, camera_d_ * 0.8f);
    camera_dir_ += std::remainder(std::atan2(verso.y - da.y, verso.x - da.x) - camera_dir_, 2 * PIG) * molle;
    vdado_ += h * (-26.0f * std::sin(dado_) - 1.6f * vdado_ + 2.6f * std::clamp(F(st.ay), -9.0f, 9.0f)), dado_ = std::clamp(dado_ + h * vdado_, -1.2f, 1.2f);
    // guardrail e scarpata fermano l'auto. Chi passa da un varco, o sfonda, arriva al ciglio: lì lo si rimette in strada
    if (fuori(io_.posto.d)) soccorso();
    if (io_.posto.s > percorso_.lunghezza() - 160.0f) {
        io_.colloca(12.0f, 0.0), camera_dir_ = io_.dir0;
        if (rivale_) rivale_->colloca(27.0f, 0.0, true);
    }
    if (rivale_ && (fuori(rivale_->posto.d) || std::abs(distacco()) > 160.0f || rivale_->posto.s > percorso_.lunghezza() - 100.0f))
        rivale_->colloca(std::clamp(io_.posto.s + 25.0f, 5.0f, percorso_.lunghezza() - 110.0f), std::max(0.0, st.u), true);
}

Sguardo Guida::sguardo() const {
    const V3 p = io_.a_terra().t;
    const auto& st = io_.veicolo->stato();
    const auto q = percorso_.in(io_.posto.s);
    const float yaw = io_.imbardata(), quota = q.p.z;
    Sguardo g;
    if (vista_ == Inquadratura::abitacolo) {   // gli occhi stanno nella cassa: se il muso affonda, l'orizzonte sale
        const V3 o = io_.modello.occhio_guida() + abitacolo_.occhio;
        const float x = o.x + F(io_.veicolo->braccio_ant()), c = std::cos(yaw), s = std::sin(yaw);
        g.pos = {p.x + c * x - s * o.y, p.y + s * x + c * o.y, quota + o.z + F(st.z)}, g.dir = yaw;
        g.focale = abitacolo_.focale, g.cx = abitacolo_.cx, g.orizzonte = abitacolo_.cy + g.focale * (std::sin(q.pendenza) * std::cos(yaw - q.dir) - F(st.beccheggio));
        return g;
    }
    if (vista_ == Inquadratura::fianco) {
        g.campo = {0, FASCIA_ALTA, LARGHEZZA_TELA, FASCIA_BASSA - FASCIA_ALTA}, g.focale = scala_sprite::FOCALE, g.orizzonte = 262;
        g.dir = q.dir + (rivale_ ? PIG : -PIG) * 0.5f, g.pos = percorso_.punto_a(io_.posto.s, rivale_ ? DAL_MARE : DAL_MONTE), g.pos.z = quota + scala_sprite::QUOTA_BASSA;
        return g;
    }
    // il centro dell'auto sta sempre a 8,5 m: è la distanza a cui è disegnata, e i suoi pixel restano interi
    const float centro = F(io_.veicolo->braccio_ant()) - io_.modello.passo * 0.5f, dist = scala_sprite::FOCALE / scala_sprite::misura(1);
    const V3 c = {p.x + std::cos(yaw) * centro, p.y + std::sin(yaw) * centro, 0};
    const float cd = std::cos(camera_dir_), sd = std::sin(camera_dir_), lato = (io_.posto.d - camera_d_);
    g.campo = {0, FASCIA_ALTA, LARGHEZZA_TELA, FASCIA_BASSA - FASCIA_ALTA}, g.focale = scala_sprite::FOCALE, g.dir = camera_dir_;
    g.pos = {c.x - cd * dist + sd * lato, c.y - sd * dist - cd * lato, quota + scala_sprite::QUOTA_ALTA};
    const float pend = std::sin(q.pendenza) * std::cos(camera_dir_ - q.dir);
    g.pos.z -= pend * dist, g.orizzonte = 146 + g.focale * pend;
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

void Guida::incolla(Tela& t, const Mezzo& m, const Sguardo& g, bool alta, int fondo) const {
    const auto& st = m.veicolo->stato();
    const float yaw = m.imbardata(), centro = F(m.veicolo->braccio_ant()) - m.modello.passo * 0.5f;
    V3 p = m.a_terra().t + V3{std::cos(yaw), std::sin(yaw), 0} * centro;
    p.z = percorso_.in(m.posto.s).p.z;
    auto q = g.proietta(p);
    if (q.lontano < 1.2f) return;
    float ang = std::remainder(yaw - std::atan2(p.y - g.pos.y, p.x - g.pos.x), 2 * PIG);
    if (vista_ == Inquadratura::fianco) {   // la strada è srotolata: conta solo quanto è lontano lungo e di traverso
        const float lato = rivale_ ? -1.0f : 1.0f, dist = lato * ((rivale_ ? DAL_MARE : DAL_MONTE) - m.posto.d);
        if (dist < 1.5f) return;
        q.misura = g.focale / dist, q.x = g.cx - lato * (m.posto.s - io_.posto.s) * q.misura, q.y = g.orizzonte + scala_sprite::QUOTA_BASSA * q.misura;
        ang = std::remainder(yaw - percorso_.in(m.posto.s).dir, 2 * PIG) + lato * PIG * 0.5f;
    }
    const auto s = m.sprite->scegli(alta, ang * 180 / PIG, q.misura);
    Posa_sprite posa{std::round(q.x), std::round(q.y), q.misura / s.misura, 0, fondo, false};
    if (std::abs(posa.scala - 1.0f) < 0.07f) posa.scala = 1.0f;
    const Tinte& tinte = m.ultimi.freno > 0.02 ? m.tinte_freno : m.tinte;
    octane::incolla(t, *s.foglio, std::abs(st.u) > 6 ? s.vista->ruote_mosse : s.vista->ruote, posa, tinte, ombra_);
    // la cassa sulle molle: su e giù, e inclinata a gradini. Da dietro si vede il rollio, di fianco il beccheggio
    const float becc = F(st.beccheggio), roll = F(st.rollio), ca = std::cos(ang), sa = std::sin(ang);
    posa.y -= std::round((F(st.z) + becc * 1.35f * ca) * q.misura);
    posa.pende = std::clamp(roll * ca - becc * sa, -0.08f, 0.08f);
    octane::incolla(t, *s.foglio, s.vista->scocca, posa, tinte, ombra_);
}

Costa::Comparsa Guida::comparsa(const Mezzo& m, const Sguardo& g, bool alta) const {
    return {m.posto.s, [this, &m, g, alta](Tela& t, int fondo) { incolla(t, m, g, alta, fondo); }};
}

// Lo specchietto è una seconda vista del mondo, piccola, girata all'indietro: ci si vede davvero chi sta dietro. A scambiare destra e sinistra pensa l'abitacolo
void Guida::rifletti() {
    const Sguardo g = retrovisore();
    std::vector<Costa::Comparsa> v;
    if (rivale_ && distacco() < 1.0f && distacco() > -120.0f) v.push_back(comparsa(*rivale_, g, false));
    costa_.disegna(specchio_, g, io_.posto.s, tempo_, ombra_, std::move(v));
}

// Quello che chi guida deve sapere subito; vuoto se va tutto bene
std::string Guida::messaggio() const {
    const auto& st = io_.veicolo->stato();
    char b[96];
    if (st.liquidi.benzina <= 0) return "SENZA BENZINA: TASTO R";
    if (st.liquidi.bolle) return "L'ACQUA BOLLE";
    if (const auto& u = st.urto; u.urti > 0 && u.libera < 3.0) {   // per tre secondi la riga racconta il colpo
        const double lamiera = *std::max_element(u.ammaccatura.begin(), u.ammaccatura.end());
        std::snprintf(b, sizeof b, "%s %.0f KM/H  %.1f G  LAMIERA %.0f CM", u.sfondata >= 0 ? "GUARDRAIL SFONDATO" : "URTO", u.velocita * 3.6, u.picco_g, lamiera * 100);
        return b;
    }
    return {};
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
    if (const std::string m = messaggio(); !m.empty()) l.centro = m;
    std::snprintf(b, sizeof b, "%.0f MPH   %.0f KM/H   %s", l.mph, l.mph * 1.609344, nome_aiuti()), l.destra = b;
    return l;
}

void Guida::soccorso() {
    ++rientri_;
    io_.colloca(std::min(io_.posto.s, percorso_.lunghezza() - 170.0f), 0.0, true);   // un veicolo nuovo: niente ammaccature né ruote storte
    camera_dir_ = percorso_.in(io_.posto.s).dir;
}

void Guida::cambia_aiuti() {
    livello_aiuti_ = (livello_aiuti_ + 1) % 3;
    io_.pilota.aiuti() = livello_aiuti_ == 0 ? Aiuti::turismo() : livello_aiuti_ == 1 ? Aiuti::sportivo() : Aiuti::esperto();
}

const char* Guida::nome_aiuti() const { return livello_aiuti_ == 0 ? "TURISMO" : livello_aiuti_ == 1 ? "SPORTIVO" : "ESPERTO"; }

void Guida::disegna(Tela& t, bool strumenti) {
    const Sguardo g = sguardo();
    const bool dentro = vista_ == Inquadratura::abitacolo, fianco = vista_ == Inquadratura::fianco;
    std::vector<Costa::Comparsa> scena;
    if (rivale_) scena.push_back(comparsa(*rivale_, g, !dentro && !fianco));
    if (!dentro) scena.push_back(comparsa(io_, g, !fianco));
    if (fianco) {
        if (rivale_ && rivale_->posto.d < io_.posto.d) std::swap(scena[0], scena[1]);   // prima chi sta più lontano da chi guarda
        costa_.disegna_fianco(t, g, io_.posto.s, rivale_ ? DAL_MARE : DAL_MONTE, tempo_, ombra_, std::move(scena));
    } else {
        costa_.disegna(t, g, io_.posto.s - (dentro ? 0.0f : 8.5f), tempo_, ombra_, std::move(scena));
    }
    if (dentro) {
        rifletti();
        octane::incolla(t, cofano_, {0, 0, cofano_.w, cofano_.h, 0, 0}, Posa_sprite{}, io_.tinte, ombra_);
        abitacolo_.disegna(t, lettura(), specchio_);
        return;
    }
    if (!strumenti) return;
    const Abitacolo::Lettura l = lettura();
    disegna_strumenti(t, *io_.veicolo, io_.ultimi, l, {"LITORANEA", io_.posto.s / percorso_.lunghezza(), rivale_ ? rivale_->modello.nome : std::string{}, messaggio(), nome_aiuti(), distacco(), rivale_ != nullptr, tempo_},
                      piccolo_, doppio_, grande_);
}

}  // namespace octane
