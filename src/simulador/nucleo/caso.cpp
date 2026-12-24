// Lectura del caso y entrada desde Python.
//
// El caso y el resultado son listas de ``double`` que ``motor.py`` escribe y lee en este
// mismo orden. Un campo ausente es ``NaN``.
#include <cstring>
#include <memory>

#include "motor.hpp"

namespace simulador {

Motor::Motor(Lector& c, PedirSorteos pedir, Exponencial exponencial_)
    : pedir_sorteos(pedir), exponencial(exponencial_) {
    horizonte = c.real();
    limite_eventos = c.real();
    comprobar = c.logico();
    conservar_operaciones = c.logico();
    registrar_traza = c.logico();
    con_personal = c.logico();
    con_manutencion = c.logico();
    con_turnos = c.logico();
    medios = c.entero();
    mantenedores = c.entero();
    flujos.resize(static_cast<size_t>(c.entero()));
    cortes = c.reales();
    leer_plantilla(c);
    leer_rutas(c);
    leer_averias(c);
    if (con_manutencion) leer_manutencion(c);
    if (con_turnos) {
        leer_laboratorio(c);
        leer_calendario(c);
    }
    if (c.cursor != c.fin) throw std::logic_error("Sobran datos del caso");
}

void Motor::leer_plantilla(Lector& c) {
    grupos.resize(static_cast<size_t>(c.entero()));
    for (Grupo& g : grupos) {
        g.dotacion = g.presentes = g.libres = c.entero();
        g.libre.assign(static_cast<size_t>(g.dotacion), true);
        g.ubicacion.assign(static_cast<size_t>(g.dotacion), -1);
        g.entrante = g.ubicacion;
    }
    recursos.resize(static_cast<size_t>(c.entero()));
    for (Recurso& r : recursos) {
        r.unidades = r.libres = c.entero();
        r.grupo = c.entero();
        r.cola_max = c.entero();
        r.campana = c.entero();
        r.primera_unidad = static_cast<int>(unidades.size());
        for (int i = 0; i < r.unidades; ++i) {
            Unidad u{};
            u.id = static_cast<int>(unidades.size());
            u.recurso = static_cast<int>(&r - recursos.data());
            u.indice = i;
            u.flujo_fallos = c.entero();
            unidades.push_back(std::move(u));
        }
        if (con_manutencion) r.inact_libres = r.libres;
    }
    if (con_personal)
        for (size_t destino = 0; destino < recursos.size(); ++destino) {
            viaje_entre.emplace_back();
            for (size_t origen = 0; origen < recursos.size(); ++origen)
                viaje_entre.back().push_back(c.real());
        }
}

void Motor::leer_rutas(Lector& c) {
    contadores.resize(static_cast<size_t>(c.entero()));
    familias.resize(static_cast<size_t>(c.entero()));
    auto leer_tiempo = [&] {
        Tiempo t;
        t.media = c.real();
        t.centro = c.real();
        t.sigma = c.real();
        return t;
    };
    for (Familia& f : familias) {
        f.rango_nombre = c.entero();
        f.llegadas = c.reales();
        f.pasos = c.entero();
        f.ruta.resize(static_cast<size_t>(f.pasos) + 1);
        for (int i = 0; i < f.pasos; ++i) {
            Paso& p = f.ruta[i];
            p.recurso = c.entero();
            recursos[p.recurso].pasos.emplace_back(static_cast<int>(&f - familias.data()), i);
            p.piezas_ciclo = c.entero();
            p.flujo_ciclos = c.entero();
            p.traslado = c.real();
            p.subs.resize(static_cast<size_t>(c.entero()));
            for (Suboperacion& s : p.subs) {
                s.nombre = c.entero();
                s.contador = c.entero();
                s.lote_preparacion = c.entero();
                s.preparacion = leer_tiempo();
                s.proceso = leer_tiempo();
                s.fases.resize(static_cast<size_t>(c.entero()));
                for (Segmento& fase : s.fases) {
                    fase.duracion = c.real();
                    fase.manual = c.logico();
                    fase.es_prep = false;
                }
            }
        }
    }
}

void Motor::leer_averias(Lector& c) {
    for (Unidad& u : unidades)
        if (u.indice < static_cast<int>(recursos[u.recurso].pasos.size())) u.montado = u.indice;
    orden_alfabetico = c.enteros();
    for (Recurso& r : recursos) {
        r.ley.media_ttf = c.real();
        if (!r.ley.existe()) continue;
        r.ley.media_reparacion = c.real();
        r.ley.max_fallos = c.entero();
        r.ley.operativo = c.logico();
    }
    fallos_explicitos.resize(static_cast<size_t>(c.entero()));
    for (FalloExplicito& f : fallos_explicitos) {
        f.unidad = c.entero();
        f.inicio = c.real();
        f.reparacion = c.real();
    }
}

void Motor::leer_manutencion(Lector& c) {
    ventana_inicio = c.real();
    ventana_fin = c.real();
    ultima_carga_parcial = c.logico();
    duracion_recarga = c.real();
    nodos.resize(static_cast<size_t>(c.entero()));
    for (Nodo& n : nodos) {
        n.capacidad = c.entero();
        n.medido = c.logico();
    }
    flotas.resize(static_cast<size_t>(c.entero()));
    for (Flota& f : flotas) {
        f.medios = c.entero();
        f.umbral_recarga = c.real();
    }
    colas.resize(static_cast<size_t>(c.entero()));
    for (Cola& q : colas) {
        q.familia = c.entero();
        q.paso = c.entero();
        q.indice = c.entero();
        q.final = c.logico();
        q.origen = c.entero();
        q.destino = c.entero();
        q.flota = c.entero();
        q.carga = c.entero();
        q.ida = c.real();
        q.retorno = c.real();
        q.recogida = c.real();
        q.deposito = c.real();
        q.espera_destino = c.real();
        q.espera_max = c.real();
        q.tope_en_paso = c.entero();
        Paso& p = paso_de(q.familia, q.paso);
        q.recurso = p.recurso;
        // Los tramos de una cadena llegan seguidos: ``dejar_listo`` pasa al siguiente.
        if (q.indice == 0) p.cola = static_cast<int>(&q - colas.data());
    }
    registros.resize(static_cast<size_t>(c.entero()));
    for (RegistroCola& r : registros) {
        const int registro = static_cast<int>(&r - registros.data());
        r.cola = c.entero();
        r.maquina = c.entero();
        Cola& q = colas[r.cola];
        q.registro = registro;
        if (r.maquina < 0) continue;
        paso_de(q.familia, q.paso).registro_maquina = registro;
        recursos[r.maquina].registros.push_back(registro);
    }
}

void Motor::leer_laboratorio(Lector& c) {
    flujo_laboratorio = c.entero();
    agrupacion_muestras = c.entero();
    traslado_muestras = c.real();
    atencion_cierre = c.real();
    tasa_repeticion = c.real();
    calibracion_cada = c.real();
    calibracion_s = c.real();
    averia_cmm_inicio = c.real();
    averia_cmm_s = c.real();
    const size_t equipos = static_cast<size_t>(c.entero());
    equipo_ocupado.assign(equipos, false);
    ocupacion_equipo.assign(equipos, NADA);
    cola_por_equipo.assign(equipos, 0);
    pico_por_equipo.assign(equipos, 0);
    auditorias.resize(static_cast<size_t>(c.entero()));
    for (Auditoria& a : auditorias) {
        a.familia = c.entero();
        a.equipo = c.entero();
        a.cada = c.entero();
        a.equipo_s = c.real();
        a.tecnico_s = c.real();
    }
    for (Familia& f : familias) {
        f.retencion_max = c.entero();
        f.desecho_cada = c.entero();
        for (Paso& p : f.ruta) p.auditorias = c.enteros();
    }
    retornos.resize(static_cast<size_t>(c.entero()));
    for (Retorno& r : retornos) {
        r.familia = c.entero();
        r.paso_deteccion = c.entero();
        r.paso_destino = c.entero();
        r.cada = c.entero();
        r.demora = c.real();
        r.por_lote = c.logico();
        paso_de(r.familia, r.paso_deteccion).retornos.push_back(static_cast<int>(&r - retornos.data()));
    }
}

void Motor::leer_calendario(Lector& c) {
    turno_s = c.real();
    solape_s = c.real();
    pausa_inicio = c.real();
    cierre_inicio = c.real();
    pausa_fin = c.real();
    con_cobertura = c.logico();
    flujo_mantenimiento = c.entero();
    reparto_mecanico = c.real();
    desplazamiento_mantenedor = c.real();
    fin_preventivo = c.real();
    duracion_bloque_preventivo = c.real();
    bloques_turno = c.entero();
    for (int& libres_ : tecnicos_libres) libres_ = c.entero();
    for (vector<int>& orden : orden_tecnicos) orden = c.enteros();
    pausa_sin_relevo = c.real();
    turnos.resize(static_cast<size_t>(c.entero()));
    for (Turno& t : turnos) {
        t.bajas_grupo = c.enteros();
        t.bajas_tecnicos = c.enteros();
        t.pausas_grupo = c.enteros();
    }
    paradas_fijadas.resize(static_cast<size_t>(c.entero()));
    for (ParadaFijada& p : paradas_fijadas) {
        p.unidad = c.entero();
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

// Simula una réplica. Devuelve su resultado, que se libera con ``soltar``, o nulo si falla.
EXPORTAR double* simular(const double* caso, size_t n, simulador::PedirSorteos pedir,
                         simulador::Exponencial exponencial, size_t* n_salida, char* error,
                         size_t n_error) {
    try {
        simulador::Lector lector{caso, caso + n};
        const auto motor = std::make_unique<simulador::Motor>(lector, pedir, exponencial);
        motor->correr();
        simulador::Escritor salida;
        motor->escribir(salida);
        *n_salida = salida.datos.size();
        double* resultado = new double[salida.datos.size()];
        std::memcpy(resultado, salida.datos.data(), salida.datos.size() * sizeof(double));
        return resultado;
    } catch (const std::exception& e) {
        std::strncpy(error, e.what(), n_error - 1);
        return nullptr;
    }
}

EXPORTAR void soltar(double* resultado) { delete[] resultado; }
