// Lectura del caso y entrada desde Python.
//
// El caso y el resultado son listas de ``double`` que ``motor.py`` escribe y lee en este
// mismo orden. Un real ausente es ``NaN`` y un índice opcional ausente es -1.
#include <cmath>
#include <cstdio>
#include <cstring>
#include <limits>
#include <memory>
#include <span>
#include <stdexcept>

#include "motor.hpp"

namespace simulador {

// Cambiar junto con _VERSION_FORMATO en motor.py si cambia el caso o el resultado.
constexpr int VERSION_FORMATO = 14;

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

Motor::Motor(Lector& c, PedirSorteos pedir, Exponencial exponencial_)
    : pedir_sorteos(pedir), exponencial(exponencial_) {
    if (c.entero() != VERSION_FORMATO) throw std::invalid_argument("Versión incompatible del caso");
    horizonte = c.real();
    limite_eventos = c.real();
    if (!(horizonte >= 0) || !std::isfinite(limite_eventos) || limite_eventos < 1 ||
        limite_eventos != std::trunc(limite_eventos))
        throw std::invalid_argument("Horizonte o límite de eventos inválido");
    comprobar = c.logico();
    conservar_operaciones = c.logico();
    registrar_traza = c.logico();
    con_personal = c.logico();
    con_manutencion = c.logico();
    con_turnos = c.logico();
    if (con_turnos && !(con_personal && con_manutencion))
        throw std::invalid_argument("Los turnos requieren personal y manutención");
    mantenedores = c.entero(1);
    flujos.resize(c.cantidad());
    cortes = c.reales();
    leer_plantilla(c);
    leer_rutas(c);
    leer_averias(c);
    if (con_manutencion) leer_manutencion(c);
    for (const Recurso& r : recursos)
        if (r.flota_respaldo >= 0 &&
            (!con_manutencion || r.flota_respaldo >= static_cast<int>(flotas.size())))
            throw std::invalid_argument("Flota de reserva del respaldo inválida");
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
        r.grupo = c.indice(grupos.size(), con_personal ? 0 : -1);
        r.cola_max = c.entero(-1);
        r.campana = c.entero(-1);
        r.cuna_cambio = c.entero();
        r.primera_unidad = static_cast<int>(unidades.size());
        for (int i = 0; i < r.unidades; ++i) {
            Unidad u{};
            u.id = static_cast<int>(unidades.size());
            u.recurso = static_cast<int>(&r - recursos.data());
            u.indice = i;
            leer_flujos_averia(c, u);
            unidades.push_back(std::move(u));
        }
        if (con_manutencion) r.inact_libres = r.libres;
    }
    if (con_personal) {
        viaje_entre.resize(recursos.size());
        for (auto& fila : viaje_entre) {
            fila.resize(recursos.size());
            for (double& viaje : fila) viaje = c.real();
        }
        for (Grupo& g : grupos) {
            g.puestos = c.indices(recursos.size());
            if (g.puestos.empty()) continue;
            if (g.puestos.size() != static_cast<size_t>(g.dotacion))
                throw std::invalid_argument("Puestos fijos distintos de la dotación");
            g.personas.resize(g.puestos.size());
        }
    }
}

void Motor::leer_rutas(Lector& c) {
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
                s.lote_preparacion = c.entero();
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
    if (ley.tipos.empty()) throw std::invalid_argument("Ley de fallo sin tipos de avería");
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
        if (hay(t.sigma) &&
            (!std::isfinite(t.sigma) || !(t.sigma > 0.0) || !std::isfinite(t.centro)))
            throw std::invalid_argument("Parámetros de reparación lognormal inválidos");
    }
}

void Motor::comprobar_flujos(const Ley& ley, const SorteoAverias& s) const {
    if (!ley.existe()) return;
    for (const TipoAveria& t : ley.tipos)
        if (hay(t.sigma) && s.flujo_reparaciones < 0)
            throw std::invalid_argument("Falta el generador de reparación lognormal");
    if (ley.tipos.size() > 1 && s.flujo_tipos < 0)
        throw std::invalid_argument("Falta el generador de tipos de avería");
}

void Motor::leer_averias(Lector& c) {
    orden_alfabetico = c.indices(recursos.size());
    for (Recurso& r : recursos) {
        leer_ley(c, r.ley);
        for (int i = 0; i < r.unidades; ++i)
            comprobar_flujos(r.ley, unidades[r.primera_unidad + i]);
    }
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
            if (f.medios < 1 || n_nodos_fisicos < 1)
                throw std::invalid_argument("Flota con posición sin medios o nodos físicos");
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
        af.vehiculo = c.entero();
        af.inicio = c.real();
        af.duracion = c.real();
        const Flota& f = flotas[af.flota];
        if (!f.con_posicion || af.vehiculo >= f.medios || !(af.duracion > 0.0))
            throw std::invalid_argument("Avería de flota inválida");
    }
    for (Flota& f : flotas) {
        leer_flujos_averia(c, f.sorteo);
        leer_ley(c, f.ley);
        comprobar_flujos(f.ley, f.sorteo);
        if (f.ley.existe() && (!f.ley.operativo || f.medios < 1))
            throw std::invalid_argument("Las averías de flota cuentan horas en misión");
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
    const Cola* anterior = nullptr;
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
        if (flotas[q.flota].con_posicion && (q.nodo_origen_fis < 0 || q.nodo_destino_fis < 0))
            throw std::invalid_argument("Faltan nodos físicos en un tramo con posición");
        if (q.pila_vacios > 0 && flotas[q.flota].con_posicion && q.nodo_fin_vacio_fis < 0)
            throw std::invalid_argument("Falta nodo final de devolución de vacío");
        Paso& p = paso_de(q.familia, q.paso);
        q.recurso = p.recurso;
        // Los tramos de una cadena llegan seguidos: ``dejar_listo`` pasa al siguiente.
        if (!anterior || anterior->final) {
            if (q.indice != 0 || p.cola >= 0)
                throw std::invalid_argument("Inicio de cadena inválido");
            p.cola = static_cast<int>(&q - colas.data());
            if (q.paso > 0) {
                const int previo = paso_de(q.familia, q.paso - 1).recurso;
                if (recursos[previo].cuna_cambio) nodos[q.origen].cuna = previo;
            }
        } else if (q.familia != anterior->familia || q.paso != anterior->paso ||
                   q.indice != anterior->indice + 1 || q.origen != anterior->destino) {
            throw std::invalid_argument("Cadena discontinua");
        }
        if (q.tope_en_paso >= 0 && q.recurso < 0) throw std::invalid_argument("Tope sin máquina");
        anterior = &q;
    }
    if (anterior && !anterior->final) throw std::invalid_argument("Cadena incompleta");
}

void Motor::leer_laboratorio(Lector& c) {
    flujo_laboratorio = c.indice(flujos.size(), -1);
    agrupacion_muestras = c.entero(1);
    traslado_muestras = c.real();
    atencion_cierre = c.real();
    tasa_repeticion = c.real();
    calibracion_cada = c.real();
    if (hay(calibracion_cada) && !(calibracion_cada > 0))
        throw std::invalid_argument("Intervalo de calibración inválido");
    calibracion_s = c.real();
    averia_cmm_inicio = c.real();
    averia_cmm_s = c.real();
    const size_t equipos = c.cantidad();
    if (!equipos) throw std::invalid_argument("Falta la CMM");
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
            for (int i : p.auditorias)
                if (&familias[auditorias[i].familia] != &f)
                    throw std::invalid_argument("Auditoría de otra familia");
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
    if (!(turno_s > 0) || !std::isfinite(turno_s)) throw std::invalid_argument("Turno inválido");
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
        salida(simulador::VERSION_FORMATO);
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
