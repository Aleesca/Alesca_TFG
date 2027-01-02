// Efecto de los cortes de suministro en las puertas de entrada de un almacén.
//
// Los camiones de un año están fijados de antemano y cada corte los retiene o los anula.
// ``puertas.py`` prepara los datos; con las mismas entradas, el resultado es exacto.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <mdspan>
#include <span>
#include <tuple>
#include <utility>
#include <vector>

#ifdef _WIN32
#define EXPORTAR extern "C" __declspec(dllexport)
#else
#define EXPORTAR extern "C" __attribute__((visibility("default")))
#endif

namespace {

using std::vector;

// En el mismo orden que ``_CAMION`` en puertas.py.
struct Camion {
    double llegada, fin, cantidad, familia, hasta_fin, ocupa, cita;
};

struct Corte {
    double desde, hasta;
};

// En el mismo orden que ``_Puertas`` en puertas.py.
struct Entrada {
    const Camion* camiones;
    int64_t n_camiones;
    const int64_t* nivel;
    const int64_t* minimo;      // Menor liberado de cada familia sin ningún corte.
    const int64_t* consumidos;  // Por familia y minuto.
    int64_t familias, minutos;
    const double* descarga_extra;  // Minutos que añade cada tamaño de carga.
    double liberacion, aviso;
    int64_t puertas, carga_max;
    double por_bastidor;  // Minutos en vaciar del suelo un bastidor lleno.
    double margen_suelo;  // Los que tarda en vaciarse el suelo donde aún cabe un viaje.
};

struct Visita {
    double llegada, entrada, camion, descargado_antes, quedan_esperando;
};

class Puertas {
    const Entrada& e;
    std::span<const Camion> camiones;
    std::mdspan<const int64_t, std::dextents<size_t, 2>> consumidos;  // [familia, minuto].
    vector<int64_t> entregado;  // De cada familia antes de cada camión, y al acabar.
    vector<std::pair<double, size_t>> citas;

    std::span<const int64_t> entregado_antes(size_t k) const {
        return {entregado.data() + k * familias(), familias()};
    }
    size_t familias() const { return consumidos.extent(0); }

    // Bastidores liberados justo antes de liberar una descarga que acaba en ``fin``.
    int64_t liberados(size_t f, int64_t descargados, double fin) const {
        const auto minuto = static_cast<int64_t>(std::ceil(fin + e.liberacion));
        return e.nivel[f] + descargados - consumidos[f, std::min(minuto, e.minutos) - 1];
    }

public:
    explicit Puertas(const Entrada& entrada)
        : e(entrada),
          camiones(entrada.camiones, static_cast<size_t>(entrada.n_camiones)),
          consumidos(entrada.consumidos, static_cast<size_t>(entrada.familias),
                     static_cast<size_t>(entrada.minutos)) {
        entregado.assign((camiones.size() + 1) * familias(), 0);
        const std::mdspan<int64_t, std::dextents<size_t, 2>> ent(entregado.data(),
                                                                 camiones.size() + 1, familias());
        for (size_t k = 0; k < camiones.size(); ++k) {
            const auto antes = entregado.begin() + static_cast<int64_t>(k * familias());
            std::copy_n(antes, familias(), antes + e.familias);
            ent[k + 1, static_cast<size_t>(camiones[k].familia)] +=
                static_cast<int64_t>(camiones[k].cantidad);
            citas.emplace_back(camiones[k].cita, k);
        }
        std::sort(citas.begin(), citas.end());
    }

    // Los camiones de un corte llegan juntos a su fin y esperan con las citas normales a una
    // puerta. Durante un corte no entra ninguno, cada visita ocupa la puerta su duración entera y
    // entra primero la familia con menos bastidores descargados sin consumir, cuando un viaje
    // completo cabe en el suelo. Acaba cuando no queda cola.
    vector<Visita> retenidos(std::span<const Corte> cortes) const {
        const auto sin_corte = [&](double t) {
            for (const Corte& c : cortes) {
                if (c.desde <= t && t < c.hasta) t = c.hasta;
            }
            return t;
        };
        const auto llegada = [&](size_t k) { return sin_corte(camiones[k].llegada); };
        size_t j = static_cast<size_t>(
            std::ranges::lower_bound(camiones, cortes.front().desde, {}, &Camion::llegada) -
            camiones.begin());
        const auto antes_j = entregado_antes(j);
        vector<int64_t> descargado(antes_j.begin(), antes_j.end());
        const auto puertas = static_cast<size_t>(e.puertas);
        vector<double> libres(puertas, 0.0);
        for (size_t p = 0; p < std::min(puertas, j); ++p) {
            libres[p] = camiones[j - 1 - p].llegada + camiones[j - 1 - p].ocupa;
        }
        std::ranges::sort(libres);
        vector<size_t> espera;
        vector<Visita> visitas;
        double suelo_vacio = 0.0;  // Minuto en que el suelo quedaría sin llenos.
        while (j < camiones.size() || !espera.empty()) {
            const double t = sin_corte(std::max({libres.front(), suelo_vacio - e.margen_suelo,
                                                 llegada(espera.empty() ? j : espera.front())}));
            for (; j < camiones.size() && llegada(j) <= t; ++j) espera.push_back(j);
            const int64_t minuto = std::min(static_cast<int64_t>(t), e.minutos - 1);
            const auto elegido = std::ranges::min_element(espera, {}, [&](size_t k) {
                const auto f = static_cast<size_t>(camiones[k].familia);
                return e.nivel[f] + descargado[f] - consumidos[f, minuto];
            });
            const size_t k = *elegido;
            espera.erase(elegido);
            const Camion& c = camiones[k];
            libres.front() = t + c.ocupa;
            suelo_vacio = std::max(suelo_vacio, t) + c.cantidad * e.por_bastidor;
            std::ranges::sort(libres);
            int64_t& suyos = descargado[static_cast<size_t>(c.familia)];
            visitas.push_back({llegada(k), t, static_cast<double>(k), static_cast<double>(suyos),
                               espera.empty() ? 0.0 : 1.0});
            suyos += static_cast<int64_t>(c.cantidad);
            if (j < camiones.size() && espera.empty() &&
                llegada(j) >= std::max(libres.back(), cortes.back().hasta)) {
                break;
            }
        }
        return visitas;
    }

    // Baja ``minimo`` a lo menor liberado por familia y da los minutos desde el último corte hasta
    // liberar la última descarga que dejó camiones esperando.
    double retener(std::span<const Corte> cortes, std::span<int64_t> minimo) const {
        vector<int64_t> descargado(familias(), -1);
        vector<std::tuple<double, size_t, int64_t, bool>> descargas;
        for (const Visita& v : retenidos(cortes)) {
            const Camion& c = camiones[static_cast<size_t>(v.camion)];
            const auto f = static_cast<size_t>(c.familia);
            if (descargado[f] < 0) descargado[f] = static_cast<int64_t>(v.descargado_antes);
            descargas.emplace_back(v.entrada + c.hasta_fin, f, static_cast<int64_t>(c.cantidad),
                                   v.quedan_esperando != 0.0);
        }
        // Con varias puertas, un camión más cargado puede acabar después que otro que entró más
        // tarde.
        std::ranges::sort(descargas);
        double retraso = 0.0;
        for (const auto& [fin, f, cantidad, quedan] : descargas) {
            minimo[f] = std::min(minimo[f], liberados(f, descargado[f], fin));
            descargado[f] += cantidad;
            if (quedan) retraso = std::max(retraso, fin + e.liberacion - cortes.back().hasta);
        }
        return retraso;
    }

    // Se anulan las citas de los cortes. Los pedidos siguientes reponen lo que falta y cada camión
    // conserva su hora; los citados hasta ``firme`` minutos después de un corte ya eran firmes y
    // traen lo previsto.
    void cancelar(std::span<const Corte> cortes, double firme, std::span<int64_t> minimo) const {
        vector<bool> anulada(camiones.size(), false);
        size_t primera = camiones.size(), ultima = 0;
        for (const Corte& c : cortes) {
            for (auto cita = std::ranges::lower_bound(citas, std::pair{c.desde, size_t{0}});
                 cita != citas.end() && cita->first < c.hasta; ++cita) {
                anulada[cita->second] = true;
                primera = std::min(primera, cita->second);
                ultima = std::max(ultima, cita->second);
            }
        }
        if (primera == camiones.size()) return;
        const auto antes_primera = entregado_antes(primera);
        vector<int64_t> pedido(antes_primera.begin(), antes_primera.end());
        for (size_t k = primera; k < camiones.size(); ++k) {
            if (anulada[k]) continue;
            const Camion& c = camiones[k];
            const auto f = static_cast<size_t>(c.familia);
            auto cantidad = static_cast<int64_t>(c.cantidad);
            const bool en_firme = std::ranges::any_of(cortes, [&](const Corte& corte) {
                return corte.hasta <= c.cita && c.cita < corte.hasta + firme;
            });
            if (!en_firme) {
                const double aviso = c.cita - e.aviso;
                const int64_t gastados =
                    aviso >= 0 ? consumidos[f, static_cast<int64_t>(aviso)] : 0;
                cantidad = std::clamp<int64_t>(gastados - pedido[f], 0, e.carga_max);
            }
            const double fin = c.fin + (e.descarga_extra[cantidad] -
                                        e.descarga_extra[static_cast<int64_t>(c.cantidad)]);
            minimo[f] = std::min(minimo[f], liberados(f, pedido[f], fin));
            pedido[f] += cantidad;
            // Cuando lo pedido alcanza al plan sin corte, el resto del año ya no cambia.
            if (k > ultima && std::ranges::equal(pedido, entregado_antes(k + 1))) {
                return;
            }
        }
        // Sin más entregas antes de acabar el año: cuenta lo que queda al cerrar.
        const auto total_entregado = entregado_antes(camiones.size());
        for (size_t f = 0; f < familias(); ++f) {
            if (pedido[f] < total_entregado[f]) {
                minimo[f] =
                    std::min(minimo[f], e.nivel[f] + pedido[f] - consumidos[f, e.minutos - 1]);
            }
        }
    }
};

}  // namespace

// Evalúa ``n_planes`` planes de ``n_cortes`` cortes. ``saldos`` recibe una fila por plan y una
// columna por familia; ``retrasos``, un valor por plan, cero si las citas se cancelan.
EXPORTAR void evaluar_cortes(const Entrada* entrada, const Corte* cortes, int64_t n_planes,
                             int64_t n_cortes, bool cancelados, double firme, int64_t* saldos,
                             double* retrasos) {
    const Puertas puertas(*entrada);
    for (int64_t i = 0; i < n_planes; ++i) {
        const std::span plan(cortes + i * n_cortes, static_cast<size_t>(n_cortes));
        const std::span saldo(saldos + i * entrada->familias,
                              static_cast<size_t>(entrada->familias));
        std::copy_n(entrada->minimo, entrada->familias, saldo.begin());
        retrasos[i] = 0.0;
        if (cancelados) {
            puertas.cancelar(plan, firme, saldo);
        } else {
            retrasos[i] = puertas.retener(plan, saldo);
        }
    }
}

// Escribe en ``visitas``, con sitio para todos los camiones, las de un plan y dice cuántas son.
EXPORTAR int64_t visitas_retenidos(const Entrada* entrada, const Corte* cortes, int64_t n_cortes,
                                   Visita* visitas) {
    const auto hechas = Puertas(*entrada).retenidos({cortes, static_cast<size_t>(n_cortes)});
    std::ranges::copy(hechas, visitas);
    return static_cast<int64_t>(hechas.size());
}
