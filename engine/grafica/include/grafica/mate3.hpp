#pragma once
// Vettori per il disegno, in virgola mobile semplice. Il nucleo fisico ha i suoi numeri in doppia precisione.

#include <algorithm>
#include <cmath>

namespace octane {

struct V3 {
    float x = 0, y = 0, z = 0;
    V3 operator+(V3 o) const { return {x + o.x, y + o.y, z + o.z}; }
    V3 operator-(V3 o) const { return {x - o.x, y - o.y, z - o.z}; }
    V3 operator*(float k) const { return {x * k, y * k, z * k}; }
    V3 operator-() const { return {-x, -y, -z}; }
};
inline float punto(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 vettore(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float lunghezza(V3 a) { return std::sqrt(punto(a, a)); }
inline V3 unita(V3 a) {
    const float l = lunghezza(a);
    return l > 1e-12f ? a * (1.0f / l) : V3{0, 0, 1};
}
inline float mescola(float a, float b, float t) { return a + (b - a) * t; }
inline V3 mescola(V3 a, V3 b, float t) { return a + (b - a) * t; }
// Parte intera verso il basso, senza passare dalla libreria: è l'operazione più chiamata di tutto il disegno
inline int basso(float x) {
    const int i = static_cast<int>(x);
    return i - (static_cast<float>(i) > x);
}
inline float quarta(float x) { return x * x * x * x; }
inline float gradino(float a, float b, float x) {
    const float t = std::clamp((x - a) / (b - a), 0.0f, 1.0f);
    return t * t * (3.0f - 2.0f * t);
}

// Rotazione: le colonne sono gli assi del corpo visti dal mondo
struct Giro {
    V3 a{1, 0, 0}, b{0, 1, 0}, c{0, 0, 1};
    V3 operator*(V3 v) const { return a * v.x + b * v.y + c * v.z; }
    V3 inverso(V3 v) const { return {punto(a, v), punto(b, v), punto(c, v)}; }
    Giro operator*(const Giro& o) const { return {*this * o.a, *this * o.b, *this * o.c}; }
};
inline Giro giro_z(float t) { return {{std::cos(t), std::sin(t), 0}, {-std::sin(t), std::cos(t), 0}, {0, 0, 1}}; }
inline Giro giro_y(float t) { return {{std::cos(t), 0, -std::sin(t)}, {0, 1, 0}, {std::sin(t), 0, std::cos(t)}}; }
inline Giro giro_x(float t) { return {{1, 0, 0}, {0, std::cos(t), std::sin(t)}, {0, -std::sin(t), std::cos(t)}}; }

struct Posa {
    Giro r;
    V3 t;
    V3 operator*(V3 p) const { return r * p + t; }
    Posa operator*(const Posa& o) const { return {r * o.r, r * o.t + t}; }
};

}  // namespace octane
