#pragma once
// La scheda di un'auto: tutto quel che la distingue dalle altre. Si legge da data/auto/<id>.toml (formato in
// data/auto/FORMATO.md). Nel nucleo solo unità SI; nel file le unità sono nel nome del campo.

#include <map>
#include <string>
#include <vector>

namespace octane {

inline constexpr double GRAVITA = 9.80665;
inline constexpr double PI = 3.14159265358979323846;

enum Ruota { AS = 0, AD = 1, PS = 2, PD = 3 };   // anteriore sinistra e destra, posteriore sinistra e destra

enum class Soffio { nessuno, turbo, centrifugo };

struct DatiMotore {
    std::string sigla;
    double cilindrata = 0.0;        // m³
    int cilindri = 8;
    double compressione = 0.0;
    double potenza = 0.0, omega_potenza = 0.0;   // W e rad/s, come pubblicati
    double coppia = 0.0, omega_coppia = 0.0;     // Nm e rad/s, come pubblicati
    double resa = 1.0;              // dal valore pubblicato (lordo) a quello al volano con gli accessori
    double inerzia = 0.25;          // kg m², volano compreso
    double omega_minimo = 0.0, omega_massimo = 0.0;   // minimo e sfarfallamento delle valvole
    double ritardo_gas = 0.08;      // s
    // Chi soffia nel motore. Potenza e coppia pubblicate lo comprendono già: qui sta solo quando arriva la spinta
    Soffio soffio = Soffio::nessuno;
    double sovrapressione = 0.0;    // bar sopra l'atmosfera, a tutto gas
    double omega_soffio = 0.0;      // turbo, rad/s: sotto questo regime la turbina non spinge
    double omega_soffio_pieno = 0.0;   // centrifugo, rad/s: da qui il regolatore tiene ferma la pressione; se manca, al regime di potenza
    double ritardo_soffio = 0.0;    // turbo, s: quanto ci mette ad arrivare in pressione al regime di coppia
};

enum class TipoCambio { manuale, automatico };
enum class Trazione { posteriore, anteriore, integrale };   // integrale: inseribile, senza differenziale centrale

struct DatiTrasmissione {
    TipoCambio tipo = TipoCambio::manuale;
    Trazione trazione = Trazione::posteriore;
    double ridotte = 1.0;           // integrale: rapporto del riduttore; 1 se non c'è
    std::vector<double> rapporti;
    double retromarcia = 3.0, ponte = 3.5;
    double rendimento = 0.93;
    double tempo_cambiata = 0.45;   // s, a coppia interrotta
    std::vector<double> cambiate;   // automatico, rad/s a tutto gas: a che regime lascia ogni marcia; vuoto: le migliori
    double coppia_frizione = 0.0;   // Nm
    double omega_stallo = 0.0, moltiplicazione = 2.0;   // convertitore: regime di stallo a piena coppia, rapporto di coppia; 1 è un giunto idraulico
    int parte_in = 1;               // automatico: marcia con cui si muove a gas parziale; a gas a fondo parte sempre in prima
    bool autobloccante = false;
    double precarico = 30.0, rampa = 0.05;              // Nm e quota della coppia al ponte
};

struct DatiTelaio {
    double massa = 0.0;             // kg, in ordine di marcia
    double carico_prova = 150.0;    // kg, persone e strumenti nelle prove d'epoca
    double ripartizione = 0.55;     // quota sull'asse anteriore
    double passo = 0.0, carreggiata_ant = 0.0, carreggiata_post = 0.0;
    double baricentro = 0.55;       // m da terra
    double lunghezza = 0.0, larghezza = 0.0, altezza = 0.0;
    double sbalzo_ant = 0.0;        // m dall'asse anteriore alla punta del muso
    double inerzia_imbardata = 0.0, inerzia_beccheggio = 0.0, inerzia_rollio = 0.0;   // kg m²; se mancano si stimano
};

struct DatiAsse {
    bool rigido = false;
    double semiasse = 0.0;          // m dal giunto alla ruota, solo per i semiassi oscillanti: la ruota si inclina con loro
    double campanatura = 0.0;       // rad ad assetto fermo, positiva se la ruota è aperta in alto; solo con i semiassi oscillanti
    double molla = 0.0;             // N/m alla ruota, per lato
    double barra = 0.0;             // N/m alla ruota
    double smorz_compressione = 0.0, smorz_estensione = 0.0;   // N s/m alla ruota
    double corsa = 0.09;            // m prima del tampone
    double centro_rollio = 0.0;     // m da terra
    double antiaffondamento = 0.0;  // quota del trasferimento longitudinale che non passa dalle molle
    double sterzata_rollio = 0.0;   // rad di sterzata dell'asse per rad di rollio, positivo se fa sottosterzo
    double cedevolezza = 0.0;       // rad/N: quanto l'asse si raddrizza sotto la spinta laterale, positivo se fa sottosterzo
};

struct DatiGomme {
    std::string misura, tipo;
    double raggio = 0.33;           // m, sotto carico
    double carico_nominale = 5500.0;   // N per gomma
    double aderenza = 0.77;         // coefficiente di picco al carico nominale, asfalto asciutto
    double laterale = 0.87;         // quota dell'aderenza disponibile di lato
    double coda = 0.78;             // quota del picco a scorrimento pieno
    double deriva_picco = 0.21;     // tangente dell'angolo di deriva al picco, al carico nominale
    double scorrimento_picco = 0.13;
    double sensibilita_carico = 0.12;   // perdita di aderenza al raddoppio del carico
    double rotolamento = 0.015;
    double rigidezza = 180000.0;    // N/m verticali
    double massa_ruota = 20.0;      // kg, gomma e cerchio
};

enum class TipoFreno { tamburo_semplice, tamburo_servo, disco };

struct DatiFreni {
    TipoFreno ant = TipoFreno::tamburo_servo, post = TipoFreno::tamburo_servo;
    double decelerazione = 0.95;    // in g: forza a pedale pieno e freni freddi, riferita al peso
    double ripartizione = 0.60;     // quota anteriore
    double massa_ant = 8.0, massa_post = 7.0;   // kg di metallo per ruota
};

struct DatiAero {
    double cx = 0.45, area = 2.0;
    double cz_ant = 0.10, cz_post = 0.08;       // portanza: positivo alleggerisce
};

struct DatiSterzo {
    double rapporto = 20.0;
    double angolo_massimo = 0.58;   // rad alla ruota
};

// Quello che leggono gli strumenti. Se la scheda non lo dice valgono questi numeri, buoni per una V8 degli anni Sessanta
struct DatiLiquidi {
    double serbatoio = 64.0;        // litri
    double acqua = 15.0;            // litri nel circuito; zero: raffreddamento ad aria
    double termostato = 82.0;       // °C a cui comincia ad aprirsi; zero: non c'è
    double ebollizione = 120.0;     // °C con il suo tappo; 100 senza pressione
    double calore_acqua = 0.24;     // quota del calore della benzina che finisce nell'acqua
    double radiatore = 1.0;         // 1: a piena potenza e 60 miglia/h tiene l'acqua 75 gradi sopra l'aria
    double miscela = 0.0;           // litri di acqua e metanolo contro la detonazione; zero: il motore non la vuole
    double olio_minimo = 1.3;       // bar al minimo, a motore caldo
    double olio_valvola = 3.8;      // bar a cui taglia la valvola
};

// Le riviste non misuravano tutte lo stesso numero: una prova è un intervallo fra la migliore e la peggiore pubblicate
struct Intervallo {
    double minimo = 0.0, massimo = 0.0;
    bool c_e() const { return massimo > 0.0; }
    double scarto(double v) const;   // zero dentro l'intervallo, fuori la distanza relativa dall'estremo più vicino
};

struct ProveEpoca {
    Intervallo t_0_60;              // s, 0-60 miglia/h
    Intervallo t_quarto;            // s
    Intervallo v_quarto;            // m/s
    Intervallo v_massima;           // m/s
    Intervallo frenata_60;          // m, 60-0 miglia/h
    std::vector<std::pair<double, double>> tempi;   // velocità in m/s e secondi da fermo, da una prova sola
};

struct Fonte {
    char grado = 'C';               // A documento o prova d'epoca, B fonte secondaria, C stima
    std::string testo;
};

struct Scheda {
    std::string id, nome, marca, allestimento;
    int anno = 0;
    int indice = -1;                // posto nel catalogo dei 60
    DatiMotore motore;
    DatiTrasmissione trasmissione;
    DatiTelaio telaio;
    DatiAsse ant, post;
    DatiGomme gomme;
    DatiFreni freni;
    DatiAero aero;
    DatiSterzo sterzo;
    DatiLiquidi liquidi;
    ProveEpoca prove;
    std::map<std::string, Fonte> fonti;   // «sezione» o «sezione.campo»

    static Scheda carica(const std::string& percorso);   // lancia std::runtime_error con file e campo
    const Fonte* fonte(const std::string& campo) const;  // quella del campo o, se manca, della sezione
};

std::vector<Scheda> carica_catalogo(const std::string& cartella);   // tutte le schede, in ordine di indice

}  // namespace octane
