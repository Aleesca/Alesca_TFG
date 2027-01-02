// Jornada de los muelles: playa única, plazas de espera, puertas y conductores, por eventos.
//
// ``muelles.py`` prepara los datos y sortea las averías, de modo que con las mismas entradas el
// resultado es exacto. Los tiempos van en minutos. Quien llama corre la simulación entera o la
// avanza instante a instante y decide cuándo acaba cada cita.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <deque>
#include <functional>
#include <limits>
#include <mdspan>
#include <optional>
#include <queue>
#include <tuple>
#include <vector>

#ifdef _WIN32
#define EXPORTAR extern "C" __declspec(dllexport)
#else
#define EXPORTAR extern "C" __attribute__((visibility("default")))
#endif

namespace {

using std::vector;

// En el mismo orden que ``ENTRADAS`` y ``SALIDAS`` en muelles.py.
struct Camion {
    double flujo;  // 0 entrada, 1 salida.
    double vid, cita, llegada, elegible, bastidores, sin_cita;
    double setup, manip, cierre, maniobra_entrada, maniobra_salida;
    double entrada_playa, atraque, fin_setup, inicio_manip, listo_salida, salida;
    double muelle, reintentos;

    size_t f() const { return static_cast<size_t>(flujo); }
    size_t m() const { return static_cast<size_t>(muelle); }
};

// En el mismo orden que ``Reglas`` en muelles.py.
struct Reglas {
    int64_t n_in, n_out, operarios, plazas_espera;
    int64_t dia_inicio, dia_fin;  // Días de la ventana de medida.
    double jornada;
    double reintento_externo;
    double carga_out;    // Trabajo de almacén que deja cada cita de salida.
    int64_t lotes_dia;   // Servicios auxiliares de planta por jornada.
    double lote;         // Minutos de cada uno.
    int64_t pausas_dia;  // Turnos con pausa por jornada.
    double turno, inicio_pausa, separacion_pausas, pausa;
    int64_t con_averias;
    int64_t muelle_puntual;  // Puerta de la avería fijada, o -1.
    double t_puntual, parada_puntual;
};

// En el mismo orden que ``Medida`` en muelles.py.
struct Medida {
    double cola_elegible, playa, op_trabajo, op_pausa;  // Integrales en la ventana.
    int64_t fisica_max, externa_max, elegible_max, en_pausa_max, bastidores_max[2];
    int64_t averias_diferidas;
    int64_t hubo_puntual, puntual_diferida;
    double cierre_puntual;
    const double* por_muelle;  // Minutos ocupado, averiado y cerrado a entradas de cada puerta.
    const int64_t* cola_medianoche;
    int64_t n_medianoches;
    const double* esperas_auxiliares;
    int64_t n_esperas;
};

enum class Sorteo : int { HASTA_FALLO, REPARACION };
enum class Aviso : int { LLEGA, EMPIEZA, MARCHA };

// Devuelven falso si falla el código de Python, y la simulación se detiene.
using Sortear = bool (*)(int que, double* valor);
using Avisar = bool (*)(int que, double t, int64_t camion);
struct Detenida {};

enum class Accion {
    LLEGADA,
    ADMITIR,
    FIN_ENTRADA_PLAYA,
    FIN_SETUP,
    FIN_MANIP,
    FIN_CIERRE,
    FIN_SALIDA_PLAYA,
    INICIO_PAUSA,
    FIN_PAUSA,
    LOTE_AUXILIAR,
    FIN_ALMACEN,
    FALLO_MUELLE,
    FALLO_PUNTUAL,
    FIN_REPARACION,
    FIN_REPARACION_PUNTUAL,
    MEDIANOCHE,
};

struct Evento {
    double t;
    int prioridad;
    int64_t orden;
    Accion accion;
    size_t indice;  // Camión o puerta.

    bool operator>(const Evento& otro) const {
        return std::tie(t, prioridad, orden) > std::tie(otro.t, otro.prioridad, otro.orden);
    }
};

struct Parada {
    double minutos;
    bool puntual;
};

struct Muelle {
    enum { LIBRE, OCUPADO, AVERIADO } estado = LIBRE;
    std::optional<Parada> pendiente;  // Avería que espera a que salga el camión.
};

struct Servicio {
    double minutos, llegada;
};

class Muelles {
    Camion* camiones;
    Reglas r;
    Sortear sortear;
    Avisar avisar;
    double inicio_medida, fin_medida;

    std::priority_queue<Evento, vector<Evento>, std::greater<>> eventos;
    int64_t orden = 0;
    double ultimo_t = 0.0;

    vector<Muelle> muelles;
    bool playa_ocupada = false;
    int64_t op_muelle = 0, op_aux = 0, op_en_pausa = 0, pausas_pendientes = 0;
    int64_t bastidores[2] = {0, 0};

    vector<size_t> cola_espera;
    vector<bool> fuera;            // Camiones que esperan fuera de la planta.
    int64_t externos[2] = {0, 0};  // Los mismos, por flujo.
    std::deque<size_t> cola_salidas, cola_manip;
    std::deque<Servicio> cola_almacen;

    Medida total{};
    vector<double> por_muelle;
    vector<int64_t> cola_medianoche;
    vector<double> esperas_auxiliares;

    void programar(double t, int prioridad, Accion accion, size_t indice = 0) {
        eventos.push({t, prioridad, orden++, accion, indice});
    }

    double sorteo(Sorteo que) const {
        double valor;
        if (!sortear(static_cast<int>(que), &valor)) throw Detenida{};
        return valor;
    }

    // El código avisado puede llamar a ``trasladar`` y ``acabar``.
    void aviso(Aviso que, double t, size_t k) const {
        if (avisar && !avisar(static_cast<int>(que), t, static_cast<int64_t>(k))) throw Detenida{};
    }

    int64_t cola_elegible() const {
        return static_cast<int64_t>(cola_espera.size()) + externos[0] + externos[1];
    }

    void acumular_hasta(double t) {
        const double dt = std::min(t, fin_medida) - std::max(ultimo_t, inicio_medida);
        ultimo_t = t;
        if (dt <= 0) return;
        const auto fisica = static_cast<int64_t>(cola_espera.size());
        const int64_t elegible = cola_elegible();
        total.cola_elegible += dt * static_cast<double>(elegible);
        if (playa_ocupada) total.playa += dt;
        total.op_trabajo += dt * static_cast<double>(op_muelle + op_aux);
        total.op_pausa += dt * static_cast<double>(op_en_pausa);
        const std::mdspan<double, std::extents<size_t, std::dynamic_extent, 3>> tiempos_muelle(
            por_muelle.data(), muelles.size());
        for (size_t m = 0; m < muelles.size(); ++m) {
            const bool averiado = muelles[m].estado == Muelle::AVERIADO;
            if (muelles[m].estado == Muelle::OCUPADO) tiempos_muelle[m, 0] += dt;
            if (averiado) tiempos_muelle[m, 1] += dt;
            if (averiado || muelles[m].pendiente) tiempos_muelle[m, 2] += dt;
        }
        total.fisica_max = std::max(total.fisica_max, fisica);
        total.externa_max = std::max(total.externa_max, elegible - fisica);
        total.elegible_max = std::max(total.elegible_max, elegible);
        total.en_pausa_max = std::max(total.en_pausa_max, op_en_pausa);
        for (size_t f = 0; f < 2; ++f) {
            total.bastidores_max[f] = std::max(total.bastidores_max[f], bastidores[f]);
        }
    }

    void despachar_operarios(double t) {
        while (queda_conductor()) {
            if (!cola_manip.empty()) {
                const size_t k = cola_manip.front();
                cola_manip.pop_front();
                ++op_muelle;
                camiones[k].inicio_manip = t;
                if (avisar) {
                    aviso(Aviso::EMPIEZA, t, k);  // Quien recibe el aviso llama a ``acabar``.
                } else {
                    programar(t + camiones[k].manip, 1, Accion::FIN_MANIP, k);
                }
            } else if (pausas_pendientes && !op_en_pausa) {
                --pausas_pendientes;
                op_en_pausa = 1;
                programar(t + r.pausa, 1, Accion::FIN_PAUSA);
            } else if (!cola_almacen.empty()) {
                const Servicio s = cola_almacen.front();
                cola_almacen.pop_front();
                if (s.llegada >= inicio_medida) esperas_auxiliares.push_back(t - s.llegada);
                ++op_aux;
                programar(t + s.minutos, 2, Accion::FIN_ALMACEN);
            } else {
                break;
            }
        }
    }

    std::optional<size_t> muelle_libre(size_t flujo) const {
        const auto n_in = static_cast<size_t>(r.n_in);
        const size_t fin = flujo ? muelles.size() : n_in;
        for (size_t m = flujo ? n_in : 0; m < fin; ++m) {
            if (muelles[m].estado == Muelle::LIBRE) return m;
        }
        return std::nullopt;
    }

    void ocupar_muelle(size_t k, size_t m, double t) {
        Camion& c = camiones[k];
        bastidores[c.f()] += static_cast<int64_t>(c.bastidores) * 2;
        playa_ocupada = true;
        muelles[m].estado = Muelle::OCUPADO;
        c.muelle = static_cast<double>(m);
        c.entrada_playa = t;
        programar(t + c.maniobra_entrada, 1, Accion::FIN_ENTRADA_PLAYA, k);
    }

    // Tiene paso quien sale; después, el camión que antes pudo entrar de los que tienen puerta.
    void despachar_playa(double t) {
        if (playa_ocupada) return;
        if (!cola_salidas.empty()) {
            const size_t k = cola_salidas.front();
            cola_salidas.pop_front();
            playa_ocupada = true;
            programar(t + camiones[k].maniobra_salida, 0, Accion::FIN_SALIDA_PLAYA, k);
            return;
        }
        const std::optional<size_t> libre[2] = {muelle_libre(0), muelle_libre(1)};
        auto elegido = cola_espera.end();
        for (auto i = cola_espera.begin(); i != cola_espera.end(); ++i) {
            const Camion& c = camiones[*i];
            if (libre[c.f()] && (elegido == cola_espera.end() ||
                                 std::tie(c.elegible, c.vid) < std::tie(camiones[*elegido].elegible,
                                                                        camiones[*elegido].vid))) {
                elegido = i;
            }
        }
        if (elegido == cola_espera.end()) return;
        const size_t k = *elegido;
        cola_espera.erase(elegido);
        ocupar_muelle(k, *libre[camiones[k].f()], t);
    }

    // Lleva el camión al muelle, a una plaza de espera o, si no hay, fuera de la planta.
    void admitir(double t, size_t k) {
        Camion& c = camiones[k];
        const bool desde_fuera = fuera[k];
        if (desde_fuera) {
            fuera[k] = false;
            --externos[c.f()];
        }
        const std::optional<size_t> libre[2] = {muelle_libre(0), muelle_libre(1)};
        const bool espera_otro = std::ranges::any_of(
            cola_espera, [&](size_t i) { return libre[camiones[i].f()].has_value(); });
        if (!playa_ocupada && cola_salidas.empty() && libre[c.f()] && !espera_otro &&
            (desde_fuera || !externos[c.f()])) {
            ocupar_muelle(k, *libre[c.f()], t);
        } else if (static_cast<int64_t>(cola_espera.size()) < r.plazas_espera) {
            cola_espera.push_back(k);
            despachar_playa(t);
        } else {
            ++c.reintentos;
            fuera[k] = true;
            ++externos[c.f()];
            programar(t + r.reintento_externo, 4, Accion::ADMITIR, k);
            return;
        }
        aviso(Aviso::LLEGA, t, k);
    }

    void programar_fallo(size_t m, double t) {
        const double t_fallo = t + sorteo(Sorteo::HASTA_FALLO);
        if (t_fallo < fin_medida + 2 * r.jornada) programar(t_fallo, 3, Accion::FALLO_MUELLE, m);
    }

    void parar_muelle(double t, size_t m, Parada parada) {
        muelles[m].estado = Muelle::AVERIADO;
        if (parada.puntual) total.cierre_puntual += t + parada.minutos - r.t_puntual;
        programar(t + parada.minutos, 2,
                  parada.puntual ? Accion::FIN_REPARACION_PUNTUAL : Accion::FIN_REPARACION, m);
    }

    // Para la puerta o, si la ocupa un camión, la deja pendiente de su salida.
    void fallar_muelle(double t, size_t m, bool puntual) {
        Muelle& muelle = muelles[m];
        const bool ocupado = muelle.estado == Muelle::OCUPADO;
        if (puntual) {
            total.hubo_puntual = 1;
            total.puntual_diferida = ocupado;
        }
        const Parada parada{puntual ? r.parada_puntual : sorteo(Sorteo::REPARACION), puntual};
        if (muelle.estado == Muelle::LIBRE) {
            parar_muelle(t, m, parada);
        } else if (ocupado && !muelle.pendiente) {
            muelle.pendiente = parada;
            total.averias_diferidas += inicio_medida <= t && t < fin_medida;
        } else if (!puntual) {
            programar_fallo(m, t);
        }
    }

    void salir(double t, size_t k) {
        Camion& c = camiones[k];
        playa_ocupada = false;
        c.salida = t;
        bastidores[c.f()] -= static_cast<int64_t>(c.bastidores) * 2;
        Muelle& muelle = muelles[c.m()];
        if (muelle.pendiente) {
            const Parada parada = *muelle.pendiente;
            muelle.pendiente.reset();
            parar_muelle(t, c.m(), parada);
        } else {
            muelle.estado = Muelle::LIBRE;
        }
        aviso(Aviso::MARCHA, t, k);
    }

    void procesar(double t, const Evento& e) {
        const size_t i = e.indice;
        switch (e.accion) {
            case Accion::LLEGADA:
                if (camiones[i].elegible > t + 1e-9) {
                    programar(camiones[i].elegible, 4, Accion::ADMITIR, i);
                } else {
                    admitir(t, i);
                }
                break;
            case Accion::ADMITIR: admitir(t, i); break;
            case Accion::FIN_ENTRADA_PLAYA:
                playa_ocupada = false;
                camiones[i].atraque = t;
                programar(t + camiones[i].setup, 2, Accion::FIN_SETUP, i);
                break;
            case Accion::FIN_SETUP:
                camiones[i].fin_setup = t;
                cola_manip.push_back(i);
                break;
            case Accion::FIN_MANIP:
                --op_muelle;
                // La carga se reparte entre las citas: un camión sin cita no trae la suya.
                if (camiones[i].flujo && !camiones[i].sin_cita && r.carga_out > 0.0) {
                    cola_almacen.push_back({r.carga_out, t});
                }
                programar(t + camiones[i].cierre, 0, Accion::FIN_CIERRE, i);
                break;
            case Accion::FIN_CIERRE:
                camiones[i].listo_salida = t;
                cola_salidas.push_back(i);
                break;
            case Accion::FIN_SALIDA_PLAYA: salir(t, i); break;
            case Accion::INICIO_PAUSA: ++pausas_pendientes; break;
            case Accion::FIN_PAUSA: op_en_pausa = 0; break;
            case Accion::LOTE_AUXILIAR: cola_almacen.push_back({r.lote, t}); break;
            case Accion::FIN_ALMACEN: --op_aux; break;
            case Accion::FALLO_MUELLE: fallar_muelle(t, i, false); break;
            case Accion::FALLO_PUNTUAL: fallar_muelle(t, i, true); break;
            case Accion::FIN_REPARACION:
                muelles[i].estado = Muelle::LIBRE;
                programar_fallo(i, t);
                break;
            case Accion::FIN_REPARACION_PUNTUAL: muelles[i].estado = Muelle::LIBRE; break;
            case Accion::MEDIANOCHE: cola_medianoche.push_back(cola_elegible()); break;
        }
    }

    // Procesa el siguiente evento si es de ``t`` y no pasa de la prioridad dada.
    bool procesar_uno(double t, int prioridad_max) {
        if (eventos.empty() || std::abs(eventos.top().t - t) > 1e-12 ||
            eventos.top().prioridad > prioridad_max) {
            return false;
        }
        const Evento e = eventos.top();
        eventos.pop();
        procesar(t, e);
        return true;
    }

public:
    Muelles(Camion* camiones_, int64_t n, const Reglas& reglas, Sortear sortear_, Avisar avisar_)
        : camiones(camiones_),
          r(reglas),
          sortear(sortear_),
          avisar(avisar_),
          inicio_medida(static_cast<double>(r.dia_inicio) * r.jornada),
          fin_medida(static_cast<double>(r.dia_fin) * r.jornada),
          muelles(static_cast<size_t>(r.n_in + r.n_out)),
          fuera(static_cast<size_t>(n), false),
          por_muelle(3 * muelles.size(), 0.0) {
        for (size_t k = 0; k < fuera.size(); ++k) {
            programar(camiones[k].llegada, 5, Accion::LLEGADA, k);
        }
        for (int64_t d = r.dia_inicio; d < r.dia_fin; ++d) {
            programar(static_cast<double>(d + 1) * r.jornada, 6, Accion::MEDIANOCHE);
        }
        if (r.lote > 0.0) {
            const double paso = r.jornada / static_cast<double>(r.lotes_dia);
            for (int64_t d = 0; d < r.dia_fin; ++d) {
                for (int64_t i = 0; i < r.lotes_dia; ++i) {
                    programar(
                        static_cast<double>(d) * r.jornada + (static_cast<double>(i) + 0.5) * paso,
                        3, Accion::LOTE_AUXILIAR);
                }
            }
        }
        if (r.pausas_dia) {
            // Dos turnos más, para los camiones que acaban después de la ventana.
            for (int64_t turno = 0; turno < r.dia_fin * r.pausas_dia + 2; ++turno) {
                const double t = static_cast<double>(turno) * r.turno + r.inicio_pausa;
                for (int64_t i = 0; i < r.operarios; ++i) {
                    programar(t + static_cast<double>(i) * r.separacion_pausas, 3,
                              Accion::INICIO_PAUSA);
                }
            }
        }
        if (r.con_averias) {
            for (size_t m = 0; m < muelles.size(); ++m) programar_fallo(m, 0.0);
        }
        if (r.muelle_puntual >= 0) {
            programar(r.t_puntual, 3, Accion::FALLO_PUNTUAL, static_cast<size_t>(r.muelle_puntual));
        }
    }

    double siguiente() const {
        return eventos.empty() ? std::numeric_limits<double>::infinity() : eventos.top().t;
    }

    // Procesa todos los eventos del siguiente instante.
    void avanzar() {
        const double t = siguiente();
        acumular_hasta(t);
        if (procesar_uno(t, 3)) {
            while (procesar_uno(t, 3)) {
            }
            despachar_operarios(t);
            despachar_playa(t);
        }
        while (procesar_uno(t, 5)) {
            despachar_playa(t);
            despachar_operarios(t);
        }
        while (procesar_uno(t, 6)) {
        }
    }

    void correr() {
        while (!eventos.empty()) avanzar();
    }

    bool queda_conductor() const { return op_muelle + op_aux + op_en_pausa < r.operarios; }

    void trasladar(double hasta) {
        ++op_aux;
        programar(hasta, 2, Accion::FIN_ALMACEN);
    }

    void acabar(double t, size_t k) { programar(t, 1, Accion::FIN_MANIP, k); }

    Medida medida() const {
        Medida m = total;
        m.por_muelle = por_muelle.data();
        m.cola_medianoche = cola_medianoche.data();
        m.n_medianoches = static_cast<int64_t>(cola_medianoche.size());
        m.esperas_auxiliares = esperas_auxiliares.data();
        m.n_esperas = static_cast<int64_t>(esperas_auxiliares.size());
        return m;
    }
};

}  // namespace

// Prepara una simulación sobre ``camiones``, que recibe sus tiempos y debe durar tanto como ella.
// Sin ``avisar``, cada cita dura lo previsto. Da nulo si falla un sorteo.
EXPORTAR void* muelles_crear(Camion* camiones, int64_t n, const Reglas* reglas, Sortear sortear,
                             Avisar avisar) {
    try {
        return new Muelles(camiones, n, *reglas, sortear, avisar);
    } catch (const Detenida&) {
        return nullptr;
    }
}

EXPORTAR void muelles_soltar(void* m) { delete static_cast<Muelles*>(m); }

// Instante del siguiente evento, o infinito si no quedan.
EXPORTAR double muelles_siguiente(const void* m) {
    return static_cast<const Muelles*>(m)->siguiente();
}

// Avanza un instante, o hasta el final con ``todo``. Da falso si falla un sorteo o un aviso.
EXPORTAR bool muelles_avanzar(void* m, bool todo) {
    auto& muelles = *static_cast<Muelles*>(m);
    try {
        if (todo) {
            muelles.correr();
        } else {
            muelles.avanzar();
        }
        return true;
    } catch (const Detenida&) {
        return false;
    }
}

EXPORTAR bool muelles_queda_conductor(const void* m) {
    return static_cast<const Muelles*>(m)->queda_conductor();
}

EXPORTAR void muelles_trasladar(void* m, double hasta) {
    static_cast<Muelles*>(m)->trasladar(hasta);
}

EXPORTAR void muelles_acabar(void* m, double t, int64_t camion) {
    static_cast<Muelles*>(m)->acabar(t, static_cast<size_t>(camion));
}

// Lo medido hasta ahora. Sus punteros valen hasta el siguiente avance.
EXPORTAR void muelles_medida(const void* m, Medida* medida) {
    *medida = static_cast<const Muelles*>(m)->medida();
}
