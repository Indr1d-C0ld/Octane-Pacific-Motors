#pragma once
// Oggetti sulla strada: barili che partono via, paracarri che non si muovono. In pianta sono un cerchio, o due mezzi cerchi
// con un tratto diritto in mezzo quando stanno coricati. Restano a terra: niente voli, niente auto che ci salgono sopra.

#include <array>

#include "nucleo/scontro.hpp"

namespace octane {

// Le misure del barile da 55 galloni sono quelle vere, il resto è stimato (C)
struct DatiSciolto {
    double massa = 20.0;            // kg
    double raggio = 0.29;           // m
    double altezza = 0.88;          // m
    double attrito = 0.45;          // striscia sull'asfalto asciutto
    double rotolamento = 0.03;      // resistenza quando rotola su un fianco, come quota del peso
    double rotolo = 0.90;           // inerzia nel rotolare, come quota di massa · raggio²
    double rigidezza = 1.0e5;       // N/m, il fianco che si schiaccia
    double cede = 0.30;             // m, oltre è lamiera contro lamiera
    bool fisso = false;             // piantato in terra: si schiaccia solo l'auto
};
DatiSciolto barile_vuoto();
DatiSciolto barile_acqua();         // pieno per tre quarti: rotola quasi libero, l'acqua resta indietro
DatiSciolto barile_sabbia();        // la sabbia frana dentro e lo ferma
DatiSciolto paracarro();            // anche testa di parapetto, palo o tronco: basta cambiare raggio e altezza

struct Sciolto {
    DatiSciolto dati;
    double x = 0.0, y = 0.0;        // m, nel riferimento comune
    double vx = 0.0, vy = 0.0;      // m/s
    double asse = 0.0;              // rad: coricato, dove punta il suo asse; in piedi, quanto è girato su sé stesso
    double giro = 0.0;              // rad/s, attorno alla verticale
    double caduta = 0.0;            // rad: 0 in piedi, PI/2 coricato
    double cade = 0.0;              // rad/s, mentre va giù
    double rotola = 0.0;            // m/s della superficie quando rotola, lungo la normale sinistra dell'asse
    double angolo = 0.0;            // rad, quanto è rotolato: per il disegno
    double schiacciato = 0.0;       // m, quanto è ammaccato il fianco
    double contro_x = 0.0, contro_y = 0.0;   // la barriera a cui è appoggiato in questo passo, se c'è: la scrive rimbalza
    bool in_piedi() const { return caduta == 0.0; }
    bool fermo() const { return vx == 0.0 && vy == 0.0 && giro == 0.0 && rotola == 0.0 && (caduta == 0.0 || cade == 0.0); }
};

// Il suolo sotto l'oggetto: di quanti metri sale per ogni metro lungo x e lungo y.
// Su una strada con direzione d e pendenza p: salita_x = tan(p)·cos(d), salita_y = tan(p)·sin(d)
struct Terreno {
    double aderenza = 1.0;          // 1 asfalto asciutto
    double salita_x = 0.0, salita_y = 0.0;
};

// Uno per ogni coppia auto-oggetto, da conservare fra un passo e l'altro. Se uno dei due viene spostato a mano: contatto = {}
struct ContattoSciolto {
    bool attivo = false;
    int fase = 0;                   // 0 la lamiera cede, 1 restituisce, 2 è scarica
    double nx = 0.0, ny = 0.0, piano = 0.0;   // la faccia colpita, negli assi dell'auto: serve quando l'oggetto è molto dentro
    double base = 0.0;              // m, affondamento da cui la lamiera ricomincia a spingere
    double arrivo = 0.0;            // m/s all'inizio della spinta
    double picco = 0.0;             // N
    double sx = 0.0, sy = 0.0;      // m/s dati di recente all'oggetto: se sono tanti si rovescia
    std::array<PuntoUrto, SPIGOLI> punti{};
    // Da leggere per scintille e rumore
    double forza = 0.0;             // N
    double striscio = 0.0;          // m/s
    double x = 0.0, y = 0.0;        // dove si toccano, nel riferimento comune
};

// A ogni PASSO, nell'ordine: Veicolo::passo per ogni auto; avanza e poi rimbalza per ogni oggetto; travolgi per ogni coppia.
// rimbalza vuole le barriere nel riferimento comune e solo quelle vicine; chi spinge un barile contro un guardrail trova
// il guardrail, quindi il rimbalzo va fatto qui e non a parte
void avanza(Sciolto& o, const Terreno& t = {});
void rimbalza(Sciolto& o, const Barriera& b);
void travolgi(Veicolo& v, const PostoAuto& p, Sciolto& o, ContattoSciolto& c);

}  // namespace octane
