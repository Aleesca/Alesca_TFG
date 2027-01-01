// Lectura del caso y entrada desde Python.
//
// El caso y el resultado son listas de ``double`` que ``motor.py`` escribe y lee en este
// mismo orden. Un real ausente es ``NaN`` y un índice opcional ausente es -1.
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <limits>
#include <memory>
#include <mutex>
#include <span>
#include <stdexcept>
#include <thread>

#include "motor.hpp"

namespace simulador {

// Cambiar junto con _VERSION_FORMATO en motor.py si cambia el caso o el resultado.
constexpr int VERSION_FORMATO = 24;
constexpr int FORMATO_EVENTOS = 25;
constexpr int FORMATO_DESGASTE = 26;
constexpr int FORMATO_DESGASTE_EVENTOS = 27;

class Lector {
    std::span<const double> datos;

public:
    explicit Lector(std::span<const double> caso) : datos(caso) {}

    double real() {
        if (datos.empty()) throw std::invalid_argument("El caso termina antes de lo previsto");
        const double x = datos.front();
        datos = datos.subspan(1);
        return x;
    }

    int entero(int minimo = 0) {
        const double x = real();
        if (!std::isfinite(x) || x < minimo || x > std::numeric_limits<int>::max() ||
            x != std::trunc(x))
            throw std::invalid_argument("Entero inválido en el caso");
        return static_cast<int>(x);
    }

    bool logico() {
        const double x = real();
        if (x != 0 && x != 1) throw std::invalid_argument("Valor lógico inválido en el caso");
        return x == 1;
    }

    // Cada elemento ocupa al menos un campo. Comprobar antes de reservar memoria.
    size_t cantidad() {
        const auto n = static_cast<size_t>(entero());
        if (n > datos.size()) throw std::invalid_argument("Longitud superior a los datos del caso");
        return n;
    }

    int indice(size_t limite, int minimo = 0) {
        const int i = entero(minimo);
        if (i >= 0 && static_cast<size_t>(i) >= limite)
            throw std::invalid_argument("Índice fuera de rango en el caso");
        return i;
    }

    vector<double> reales() {
        const size_t n = cantidad();
        const auto tramo = datos.first(n);
        datos = datos.subspan(tramo.size());
        return {tramo.begin(), tramo.end()};
    }

    vector<int> indices(size_t limite) {
        vector<int> v(cantidad());
        for (int& i : v) i = indice(limite);
        return v;
    }

    vector<int> enteros(size_t esperados) {
        if (cantidad() != esperados) throw std::invalid_argument("Dotación de turno incompleta");
        vector<int> v(esperados);
        for (int& i : v) i = entero();
        return v;
    }

    void terminar() const {
        if (!datos.empty()) throw std::invalid_argument("Sobran datos del caso");
    }
};

Motor::Motor(Lector& c, PedirSorteosLote pedir_lote, int replica, std::mutex* mutex_sorteos_,
             Exponencial exponencial_)
    : Motor(c, nullptr, exponencial_) {
    pedir_sorteos_lote = pedir_lote;
    replica_lote = replica;
    mutex_sorteos = mutex_sorteos_;
}

Motor::Motor(Lector& c, PedirSorteos pedir, Exponencial exponencial_)
    : pedir_sorteos(pedir), exponencial(exponencial_) {
    const int version = c.entero();
    registrar_eventos = version == FORMATO_EVENTOS || version == FORMATO_DESGASTE_EVENTOS;
    const bool desgaste = version == FORMATO_DESGASTE || version == FORMATO_DESGASTE_EVENTOS;
    if (!registrar_eventos && !desgaste && version != VERSION_FORMATO)
        throw std::invalid_argument("Versión incompatible del caso");
    horizonte = c.real();
    limite_eventos = c.entero(1);
    comprobar = c.logico();
    conservar_operaciones = c.logico();
    registrar_traza = c.logico();
    con_personal = c.logico();
    con_manutencion = c.logico();
    con_turnos = c.logico();
    mantenedores = c.entero(1);
    flujos.resize(c.cantidad());
    cortes = c.reales();
    leer_plantilla(c);
    leer_rutas(c, desgaste);
    leer_averias(c);
    if (con_manutencion) leer_manutencion(c);
    if (con_turnos) {
        leer_laboratorio(c);
        leer_calendario(c);
    }
    c.terminar();
}

void Motor::leer_plantilla(Lector& c) {
    grupos.resize(c.cantidad());
    for (Grupo& g : grupos) g.dotacion = g.presentes = g.libres = c.entero(1);
    recursos.resize(c.cantidad());
    sin_medio_buf.assign(recursos.size(), false);
    for (Recurso& r : recursos) {
        r.unidades = r.libres = c.entero(1);
        r.cola_max = c.entero(-1);
        r.campana = c.entero(-1);
        r.cuna_cambio = c.entero();
        r.primera_unidad = static_cast<int>(unidades.size());
        for (int i = 0; i < r.unidades; ++i) {
            Unidad u{};
            u.id = static_cast<int>(unidades.size());
            u.recurso = static_cast<int>(&r - recursos.data());
            u.indice = i;
            u.grupo = c.indice(grupos.size(), con_personal ? 0 : -1);
            leer_flujos_averia(c, u);
            unidades.push_back(std::move(u));
        }
        if (con_manutencion) r.inact_libres = r.libres;
    }
    if (con_personal) {
        viaje_entre.resize(unidades.size());
        for (auto& fila : viaje_entre) {
            fila.resize(unidades.size());
            for (double& viaje : fila) viaje = c.real();
        }
        for (Grupo& g : grupos) {
            g.puestos = c.indices(recursos.size());
            g.personas.resize(g.puestos.size());
        }
    }
}

void Motor::leer_rutas(Lector& c, bool desgaste) {
    reparto_rotativo = c.logico();
    reglaje_por_unidad = c.logico();
    const bool escalonar = desgaste && c.logico();
    contadores.resize(c.cantidad());
    familias.resize(c.cantidad());
    for (Familia& f : familias) {
        f.rango_nombre = c.indice(familias.size());
        f.llegadas = c.reales();
        f.pasos = static_cast<int>(c.cantidad());
        f.ruta.resize(static_cast<size_t>(f.pasos) + 1);
        for (int i = 0; i < f.pasos; ++i) {
            Paso& p = f.ruta[i];
            p.recurso = c.indice(recursos.size());
            Recurso& r = recursos[p.recurso];
            if (r.campana >= 0 || r.amarres.empty()) {
                p.amarre = static_cast<int>(r.amarres.size());
                r.amarres.emplace_back();
            }
            p.piezas_ciclo = c.entero(1);
            p.flujo_ciclos = c.indice(flujos.size(), -1);
            p.traslado = c.real();
            p.subs.resize(c.cantidad());
            for (Suboperacion& s : p.subs) {
                s.nombre = c.entero();
                s.contador = c.indice(contadores.size());
                contadores[s.contador].resize(reglaje_por_unidad ? r.unidades : 1);
                s.lote_preparacion = c.entero();
                s.vida = c.entero();
                s.cambio = c.real();
                s.verificar_cambio = !desgaste || c.logico();
                if (s.vida) {
                    s.usos.resize(r.unidades);
                    if (escalonar)
                        for (int i = 1; i < r.unidades; ++i)
                            s.usos[i] = static_cast<long long>(i) * s.vida / r.unidades;
                }
                for (Tiempo* t : {&s.preparacion, &s.proceso}) {
                    t->media = c.real();
                    t->centro = c.real();
                    t->sigma = c.real();
                }
                s.fases.resize(c.cantidad());
                for (Segmento& fase : s.fases) {
                    fase.duracion = c.real();
                    fase.manual = c.logico();
                    fase.es_prep = false;
                    p.ciclo_automatico |= !fase.manual && fase.duracion > 0;
                }
            }
        }
    }
    for (Unidad& u : unidades)
        if (u.indice < static_cast<int>(recursos[u.recurso].amarres.size())) u.montado = u.indice;
}

void Motor::leer_flujos_averia(Lector& c, SorteoAverias& s) {
    s.flujo_fallos = c.indice(flujos.size(), -1);
    s.flujo_reparaciones = c.indice(flujos.size(), -1);
    s.flujo_tipos = c.indice(flujos.size(), -1);
}

void Motor::leer_ley(Lector& c, Ley& ley) {
    ley.media_ttf = c.real();
    if (!ley.existe()) return;
    ley.max_fallos = c.entero(1);
    ley.operativo = c.logico();
    ley.tipos.resize(c.cantidad());
    for (TipoAveria& t : ley.tipos) {
        t.fija = c.real();
        t.media = c.real();
        t.centro = c.real();
        t.sigma = c.real();
        t.acumulada = c.real();
        t.mecanica = c.real();
        t.trabajo_inicial = c.real();
        t.trabajo_final = c.real();
        t.rearranque = c.real();
        t.apartado = c.real();
    }
}

void Motor::leer_averias(Lector& c) {
    orden_alfabetico = c.indices(recursos.size());
    for (Recurso& r : recursos) leer_ley(c, r.ley);
    for (Recurso& r : recursos) {
        r.cambio_respaldo = c.real();
        if (hay(r.cambio_respaldo)) {
            r.parte_respaldo = c.real();
            r.flota_respaldo = c.entero(-1);
        }
    }
    fallos_explicitos.resize(c.cantidad());
    for (FalloExplicito& f : fallos_explicitos) {
        f.unidad = c.indice(unidades.size());
        f.inicio = c.real();
        f.reparacion = c.real();
    }
}

void Motor::leer_manutencion(Lector& c) {
    ventana_inicio = c.real();
    ventana_fin = c.real();
    ultima_carga_parcial = c.logico();
    duracion_recarga = c.real();
    espera_max_despacho = c.real();
    n_nodos_fisicos = c.entero();
    nodos.resize(c.cantidad());
    for (Nodo& n : nodos) {
        n.capacidad = c.entero(-1);
        n.medido = c.logico();
    }
    flotas.resize(c.cantidad());
    for (Flota& f : flotas) {
        f.medios = c.entero(-1);
        f.umbral_recarga = c.real();
        f.con_posicion = c.logico();
        f.cargadores = c.entero(-1);
        if (f.con_posicion) {
            f.vehiculos.resize(static_cast<size_t>(f.medios));
            f.libres_pos = f.medios;
            for (int i = 0; i < f.medios; ++i) {
                f.vehiculos[i].nodo = c.indice(static_cast<size_t>(n_nodos_fisicos));
                if (hay(f.umbral_recarga))
                    f.vehiculos[i].trabajo_recarga =
                        (static_cast<double>(i) / f.medios) * f.umbral_recarga;
            }
            f.t_vacio.assign(static_cast<size_t>(n_nodos_fisicos),
                             vector<double>(static_cast<size_t>(n_nodos_fisicos), 0.0));
            for (int a = 0; a < n_nodos_fisicos; ++a)
                for (int b = 0; b < n_nodos_fisicos; ++b) f.t_vacio[a][b] = c.real();
            f.conteo_vacio.assign(
                static_cast<size_t>(n_nodos_fisicos) * static_cast<size_t>(n_nodos_fisicos), 0);
        }
    }
    leer_cadenas(c);
    averias_flota.resize(c.cantidad());
    for (AveriaFlota& af : averias_flota) {
        af.flota = c.indice(flotas.size());
        af.vehiculo = c.indice(flotas[af.flota].vehiculos.size());
        af.inicio = c.real();
        af.duracion = c.real();
    }
    for (Flota& f : flotas) {
        leer_flujos_averia(c, f.sorteo);
        leer_ley(c, f.ley);
        f.reservas = c.entero();
        f.cambio_reserva = c.real();
    }
    registros.resize(c.cantidad());
    for (RegistroCola& r : registros) {
        const int registro = static_cast<int>(&r - registros.data());
        r.cola = c.indice(colas.size());
        r.maquina = c.indice(recursos.size(), -1);
        Cola& q = colas[r.cola];
        q.registro = registro;
        if (r.maquina < 0) continue;
        paso_de(q.familia, q.paso).registro_maquina = registro;
        recursos[r.maquina].registros.push_back(registro);
    }
}

void Motor::leer_cadenas(Lector& c) {
    colas.resize(c.cantidad());
    for (Cola& q : colas) {
        q.familia = c.indice(familias.size());
        q.paso = c.indice(familias[q.familia].ruta.size());
        q.indice = c.entero();
        q.final = c.logico();
        q.origen = c.indice(nodos.size());
        q.destino = c.indice(nodos.size());
        q.flota = c.indice(flotas.size());
        q.carga = c.entero(1);
        q.ida = c.real();
        q.retorno = c.real();
        q.recogida = c.real();
        q.deposito = c.real();
        q.espera_destino = c.real();
        q.espera_max = c.real();
        q.tope_en_paso = c.entero(-1);
        q.nodo_origen_fis = c.indice(static_cast<size_t>(n_nodos_fisicos), -1);
        q.nodo_destino_fis = c.indice(static_cast<size_t>(n_nodos_fisicos), -1);
        q.nodo_fin_vacio_fis = c.indice(static_cast<size_t>(n_nodos_fisicos), -1);
        q.devolucion_vacio = c.real();
        q.pila_vacios = c.entero();
        Paso& p = paso_de(q.familia, q.paso);
        q.recurso = p.recurso;
        if (q.indice > 0) continue;
        // Los tramos de una cadena llegan seguidos: ``dejar_listo`` pasa al siguiente.
        p.cola = static_cast<int>(&q - colas.data());
        if (q.paso > 0) {
            const int previo = paso_de(q.familia, q.paso - 1).recurso;
            if (recursos[previo].cuna_cambio) nodos[q.origen].cuna = previo;
        }
    }
}

void Motor::leer_laboratorio(Lector& c) {
    flujo_laboratorio = c.indice(flujos.size(), -1);
    agrupacion_muestras = c.entero(1);
    traslado_muestras = c.real();
    atencion_cierre = c.real();
    tasa_repeticion = c.real();
    calibracion_cada = c.real();
    calibracion_s = c.real();
    averia_cmm_inicio = c.real();
    averia_cmm_s = c.real();
    const size_t equipos = c.cantidad();
    equipo_ocupado.assign(equipos, false);
    ocupacion_equipo.assign(equipos, NADA);
    cola_por_equipo.assign(equipos, 0);
    pico_por_equipo.assign(equipos, 0);
    auditorias.resize(c.cantidad());
    for (Auditoria& a : auditorias) {
        a.familia = c.indice(familias.size());
        a.equipo = c.indice(equipos);
        a.cada = c.entero(1);
        a.equipo_s = c.real();
        a.tecnico_s = c.real();
    }
    for (Familia& f : familias) {
        f.retencion_max = c.entero(-1);
        f.desecho_cada = c.entero();
        for (Paso& p : f.ruta) {
            p.auditorias = c.indices(auditorias.size());
        }
    }
    retornos.resize(c.cantidad());
    for (Retorno& r : retornos) {
        r.familia = c.indice(familias.size());
        r.paso_deteccion = c.indice(familias[r.familia].pasos);
        r.paso_destino = c.indice(r.paso_deteccion + 1);
        r.cada = c.entero(1);
        r.demora = c.real();
        r.por_lote = c.logico();
        paso_de(r.familia, r.paso_deteccion)
            .retornos.push_back(static_cast<int>(&r - retornos.data()));
    }
}

void Motor::leer_calendario(Lector& c) {
    turno_s = c.real();
    solape_s = c.real();
    pausa_inicio = c.real();
    cierre_inicio = c.real();
    pausa_fin = c.real();
    con_cobertura = c.logico();
    flujo_mantenimiento = c.indice(flujos.size(), -1);
    reparto_mecanico = c.real();
    desplazamiento_mantenedor = c.real();
    fin_preventivo = c.real();
    duracion_bloque_preventivo = c.real();
    bloques_turno = c.entero();
    for (int& libres_ : tecnicos_libres) libres_ = c.entero();
    for (vector<int>& orden : orden_tecnicos) orden = c.indices(TECNICOS);
    pausa_sin_relevo = c.real();
    turnos.resize(c.cantidad());
    for (Turno& t : turnos) {
        t.bajas_grupo = c.enteros(grupos.size());
        t.bajas_tecnicos = c.enteros(TECNICOS);
        t.pausas_grupo = c.enteros(grupos.size());
    }
    paradas_fijadas.resize(c.cantidad());
    for (ParadaFijada& p : paradas_fijadas) {
        p.unidad = c.indice(unidades.size());
        p.inicio = c.real();
        p.duracion = c.real();
        p.preventiva = c.logico();
    }
    verificar_reglaje = c.logico();
    corte_cmm = c.logico();
    corte_electrico_inicio = c.real();
    corte_electrico_duracion = c.real();
    aperturas = c.reales();
    for (Recurso& r : recursos) {
        r.verificacion = c.real();
        r.calentamiento = c.real();
        r.cuarentena_interrumpidos = c.real();
    }
}

}  // namespace simulador

#ifdef _WIN32
#define EXPORTAR extern "C" __declspec(dllexport)
#else
#define EXPORTAR extern "C" __attribute__((visibility("default")))
#endif

// ctypes distingue el caso inválido (1) del fallo en ejecución (2). Solo en éxito se llama a
// soltar.
EXPORTAR int simular(const double* caso, size_t n, simulador::PedirSorteos pedir,
                     simulador::Exponencial exponencial, double** resultado, size_t* n_salida,
                     char* error, size_t n_error) {
    try {
        simulador::Lector lector({caso, n});
        const auto motor = std::make_unique<simulador::Motor>(lector, pedir, exponencial);
        motor->correr();
        simulador::Escritor salida;
        salida(caso[0]);
        motor->escribir(salida);
        *n_salida = salida.datos.size();
        *resultado = new double[salida.datos.size()];
        std::memcpy(*resultado, salida.datos.data(), salida.datos.size() * sizeof(double));
        return 0;
    } catch (const std::invalid_argument& e) {
        std::snprintf(error, n_error, "%s", e.what());
        return 1;
    } catch (const std::exception& e) {
        std::snprintf(error, n_error, "%s", e.what());
        return 2;
    }
}

EXPORTAR void soltar(double* resultado) { delete[] resultado; }

EXPORTAR int simular_lote(const double* const* casos, const size_t* longitudes, size_t n_replicas,
                          int hilos, simulador::PedirSorteosLote pedir,
                          simulador::Exponencial exponencial, double** resultados,
                          size_t* longitudes_salida, char* error, size_t n_error) {
    for (size_t i = 0; i < n_replicas; ++i) {
        resultados[i] = nullptr;
        longitudes_salida[i] = 0;
    }
    if (n_replicas == 0) return 0;
    const size_t n_hilos =
        std::max<size_t>(1, std::min<size_t>(n_replicas, static_cast<size_t>(std::max(1, hilos))));
    std::atomic<size_t> siguiente{0};
    std::atomic<int> primer_estado{0};
    std::mutex mutex_sorteos;
    std::mutex mutex_error;

    auto trabajador = [&]() {
        while (true) {
            if (primer_estado.load(std::memory_order_relaxed) != 0) return;
            const size_t idx = siguiente.fetch_add(1, std::memory_order_relaxed);
            if (idx >= n_replicas) return;
            try {
                simulador::Lector lector({casos[idx], longitudes[idx]});
                const auto motor = std::make_unique<simulador::Motor>(
                    lector, pedir, static_cast<int>(idx), &mutex_sorteos, exponencial);
                motor->correr();
                simulador::Escritor salida;
                salida(casos[idx][0]);
                motor->escribir(salida);
                longitudes_salida[idx] = salida.datos.size();
                resultados[idx] = new double[salida.datos.size()];
                std::memcpy(resultados[idx], salida.datos.data(),
                            salida.datos.size() * sizeof(double));
            } catch (const std::invalid_argument& e) {
                std::lock_guard<std::mutex> candado(mutex_error);
                if (primer_estado.load(std::memory_order_relaxed) == 0) {
                    std::snprintf(error, n_error, "%s", e.what());
                    primer_estado.store(1, std::memory_order_relaxed);
                }
                return;
            } catch (const std::exception& e) {
                std::lock_guard<std::mutex> candado(mutex_error);
                if (primer_estado.load(std::memory_order_relaxed) == 0) {
                    std::snprintf(error, n_error, "%s", e.what());
                    primer_estado.store(2, std::memory_order_relaxed);
                }
                return;
            }
        }
    };

    std::vector<std::thread> trabajadores;
    trabajadores.reserve(n_hilos - 1);
    for (size_t t = 1; t < n_hilos; ++t) trabajadores.emplace_back(trabajador);
    trabajador();
    for (std::thread& t : trabajadores) t.join();

    const int estado = primer_estado.load(std::memory_order_relaxed);
    if (estado != 0) {
        for (size_t i = 0; i < n_replicas; ++i) {
            delete[] resultados[i];
            resultados[i] = nullptr;
            longitudes_salida[i] = 0;
        }
    }
    return estado;
}
