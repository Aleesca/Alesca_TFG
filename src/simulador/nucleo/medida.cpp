// Comprobaciones de balance, instantáneas en los cortes y resultado de la réplica.
#include <algorithm>
#include <array>
#include <ranges>
#include <stdexcept>
#include <string>

#include "motor.hpp"

namespace simulador {

namespace {
void exigir(bool condicion, const char* mensaje) {
    if (!condicion) throw std::runtime_error(mensaje);
}

void escribir_acumulados(Escritor& e, const Acumulados& a) {
    e(a.preparacion, a.proceso, a.bloqueo, a.reparacion, a.espera_mantenimiento);
    e(a.espera_personal, a.reserva_personal);
}
}  // namespace

void Motor::comprobar_conservacion() {
    ++revisiones;
    for (size_t f = 0; f < familias.size(); ++f) comprobar_piezas(static_cast<int>(f));
    comprobar_personal();
    for (const Nodo& n : nodos)
        exigir(n.capacidad < 0 || (0 <= n.entregado && n.entregado <= n.reservado &&
                                   (n.cuna >= 0 || n.reservado <= n.capacidad)),
               "Ocupación incoherente en un nodo");
    for (size_t r = 0; r < recursos.size(); ++r) {
        if (!recursos[r].cuna_cambio) continue;
        exigir(en_cuna(static_cast<int>(r)) <= recursos[r].cuna_cambio,
               "No caben más piezas en una cuna de cambio");
    }
}

// Cada pieza en curso de la familia está en un solo sitio.
void Motor::comprobar_piezas(int familia) {
    Familia& f = familias[familia];
    int presentes = 0;
    auto ver = [&](int id) {
        Pieza& pieza = f.piezas[id];
        exigir(pieza.revision != revisiones && !hay(pieza.fin),
               "Pieza duplicada o contabilizada a la vez como salida y en curso");
        pieza.revision = revisiones;
        ++presentes;
    };
    for (int id : f.retenidas) ver(id);
    for (int id : f.cuarentena) ver(id);
    for (const Paso& p : f.ruta) {
        for (int id : p.en_vuelo) ver(id);
        for (const EnLote& e : p.formando) ver(e.id);
    }
    for (const Recurso& r : recursos)
        for (const Amarre& a : r.amarres)
            for (const Lote& lote : a.lotes)
                if (lote.familia == familia)
                    for (const EnLote& e : lote.piezas) ver(e.id);
    for (const Unidad& u : unidades)
        if (u.familia == familia && (u.con_trabajo || u.retenida))
            for (const EnLote& e : u.piezas) ver(e.id);
    for (const Cola& q : colas)
        if (q.familia == familia)
            for (const EnLote& e : q.piezas) ver(e.id);
    for (const Viaje& v : viajes)
        if (v.cargado && colas[v.cola].familia == familia)
            for (int id : v.ids) ver(id);
    const int contadas = presentes + f.terminadas;
    if (contadas != static_cast<int>(f.piezas.size()))
        throw std::runtime_error("No se conservan las piezas: " + std::to_string(f.piezas.size()) +
                                 " creadas y " + std::to_string(contadas) + " contadas");
}

// Concilia los estados de las unidades con sus recursos y con las personas que las atienden.
void Motor::comprobar_personal() {
    auto& libres = libres_revision;
    auto& pidiendo = peticiones_revision;
    auto& asignada = asignadas_revision;
    libres.assign(recursos.size(), 0);
    pidiendo.assign(grupos.size(), 0);
    asignada.resize(grupos.size());
    for (auto&& [asig, g] : std::views::zip(asignada, grupos))
        asig.assign(g.personas.size(), false);
    for (const Unidad& u : unidades) {
        libres[u.recurso] += u.estado == LIBRE;
        const bool atendible = con_personal && u.estado == OCUPADA;
        exigir(
            atendible == (u.fase != SIN_FASE) && (u.persona >= 0) == (u.fase == EJECUTANDO_MANUAL),
            "Estado de atención incoherente");
        if (u.fase == SIN_FASE) continue;
        const int grupo = u.grupo;
        if (u.persona >= 0)
            exigir(!std::exchange(asignada[grupo][u.persona], true),
                   "Persona asignada a dos fases");
        pidiendo[grupo] += u.fase == ESPERANDO_PERSONAL;
    }
    for (const auto& [libres_r, r] : std::views::zip(libres, recursos))
        exigir(libres_r == r.libres, "Recuento de unidades incoherente");
    for (const auto& [g, asignada_g, pidiendo_g] : std::views::zip(grupos, asignada, pidiendo)) {
        int ocupadas = 0;
        for (const auto& [asig, p] : std::views::zip(asignada_g, g.personas)) {
            exigir(asig == !p.libre, "Asignación de personal incoherente");
            ocupadas += asig;
        }
        exigir(ocupadas == g.dotacion - g.libres, "No se conserva el personal");
        exigir(pidiendo_g == static_cast<int>(g.peticiones.size()),
               "Las peticiones no coinciden con las unidades en espera");
        int persona;
        double viaje;
        for (int id : g.peticiones)
            exigir(!elegir_persona(g, unidades[id], persona, viaje),
                   "Petición sin atender con personal libre");
    }
}

// Acumulados y estado de la planta justo antes de los eventos del corte, con los tramos que
// lo cruzan fraccionados.
void Motor::capturar_corte(double instante) {
    comprobar_conservacion();
    ++capturas;
    Escritor& e = capturado;
    vector<Acumulados> filas(recursos.begin(), recursos.end());
    double reparacion = reparacion_total, espera = espera_mantenimiento_total;
    int en_reparacion = 0, en_espera_mantenimiento = 0;
    for (const Unidad& u : unidades) {
        Acumulados& f = filas[u.recurso];
        if (u.estado == OCUPADA && !con_personal) {
            double hecho_preparacion, hecho_proceso;
            hecho_tramos(u, hecho_preparacion, hecho_proceso);
            f.preparacion += hecho_preparacion;
            f.proceso += hecho_proceso;
        } else if (u.fase == ESPERANDO_PERSONAL) {
            f.espera_personal += ahora - u.solicitud_desde;
        } else if (u.estado == OCUPADA) {
            const double hecho = hecho_segmento(u);
            (u.segmento.es_prep ? f.preparacion : f.proceso) += hecho;
            if (u.fase == EJECUTANDO_MANUAL) f.reserva_personal += hecho;
        } else if (u.estado == BLOQUEADA) {
            f.bloqueo += ahora - u.bloqueo_desde;
        } else if (hay(u.reparacion_inicio)) {
            ++en_reparacion;
            reparacion += ahora - u.reparacion_inicio;
            f.reparacion += ahora - u.reparacion_inicio;
        } else if (hay(u.espera_desde)) {
            ++en_espera_mantenimiento;
            espera += ahora - u.espera_desde;
            f.espera_mantenimiento += ahora - u.espera_desde;
        }
    }
    e(instante, reparacion, espera);
    e(fallos, en_reparacion, en_espera_mantenimiento);
    e(cola_mant.size(), cola_lab.size(), relevos);
    for (const Familia& f : familias) e(f.piezas.size(), f.terminadas);
    for (const Acumulados& f : filas) escribir_acumulados(e, f);
    for (const Recurso& r : recursos) e(r.fallos, r.demoradas, r.esperando);
    for (const Grupo& g : grupos) e(g.peticiones.size());
    for (const Nodo& n : nodos) e(n.reservado);
    escribir_wip(e);
}

// Imputa el trabajo, las esperas y las averías que siguen en curso al detenerse el reloj.
void Motor::liquidar() {
    for (Unidad& u : unidades) {
        if (u.estado == OCUPADA) {
            if (!con_personal)
                devengar_tramos(u);
            else if (u.fase == ESPERANDO_PERSONAL)
                abandonar_peticion(u, false);
            else
                imputar_segmento(u, hecho_segmento(u));
        } else if (u.estado == AVERIADA) {
            if (hay(u.reparacion_inicio))
                imputar_reparacion(u, ahora - u.reparacion_inicio);
            else
                imputar_espera_mantenimiento(u);
            imputar_averia_pieza(u);
        }
    }
    contar_esperas();
    cerrar_agrupaciones();
    for (Flota& f : flotas) {
        cambiar_ocupados(f, 0);
        cambiar_averiados(f, 0);
    }
    for (Recurso& r : recursos) actualizar_inactividad(r, r.inact_libres);
    for (int id : bloqueos_salida) {
        const Unidad& u = unidades[id];
        recursos[u.recurso].bloqueo_ventana += en_ventana(u.bloqueo_desde, ahora);
    }
}

// Existencias en curso y caudales acumulados por familia y paso.
void Motor::escribir_wip(Escritor& e) const {
    enum Lugar { FORMANDO, EN_COLA, EN_MAQUINA, EN_TRANSPORTE = EN_MAQUINA + 3, EN_VUELO, LUGARES };
    vector<vector<std::array<int, LUGARES>>> wip;
    for (const Familia& f : familias) {
        wip.emplace_back(f.pasos);
        for (int p = 0; p < f.pasos; ++p) {
            wip.back()[p][FORMANDO] = static_cast<int>(f.ruta[p].formando.size());
            wip.back()[p][EN_VUELO] = static_cast<int>(f.ruta[p].en_vuelo.size());
        }
    }
    for (const Recurso& r : recursos)
        for (const Amarre& a : r.amarres)
            for (const Lote& lote : a.lotes)
                wip[lote.familia][lote.paso][EN_COLA] += static_cast<int>(lote.piezas.size());
    for (const Unidad& u : unidades)
        if (u.con_trabajo || u.retenida)
            // Tres sitios seguidos: ocupada, bloqueada y averiada, como los estados.
            wip[u.familia][u.paso][EN_MAQUINA + (u.estado - OCUPADA)] +=
                static_cast<int>(u.piezas.size());
    vector<int> transporte_final(familias.size());  // En la cadena que sigue a la última máquina.
    for (const Cola& q : colas) {
        if (q.paso == familias[q.familia].pasos) {
            transporte_final[q.familia] += static_cast<int>(q.piezas.size()) + q.en_viaje;
        } else {
            wip[q.familia][q.paso][EN_TRANSPORTE] += static_cast<int>(q.piezas.size());
            wip[q.familia][q.paso][EN_VUELO] += q.en_viaje;
        }
    }
    for (const auto& [f, final, filas] : std::views::zip(familias, transporte_final, wip)) {
        e(f.retenidas.size(), f.liberadas_directas, f.liberadas_retencion, f.cuarentena.size());
        e(final);
        // ``f.ruta`` añade un paso final sin máquina que no entra en ``wip``.
        for (const auto& [paso, cuenta] :
             std::views::zip(f.ruta | std::views::take(f.pasos), filas)) {
            e(paso.entradas, paso.salidas);
            for (int n : cuenta) e(n);
        }
    }
}

void Motor::escribir_familia(Escritor& e, const Familia& f) const {
    // Las medias solo cuentan piezas terminadas; la avería y el personal, también las en curso.
    double espera = 0.0, formacion = 0.0, sobre_recurso = 0.0;
    vector<double> salidas, espera_personal, averia;
    for (size_t id = 0; id < f.piezas.size(); ++id) {
        const Pieza& p = f.piezas[id];
        const double clave = static_cast<double>(id);
        if (p.espera_personal > 0.0)
            espera_personal.insert(espera_personal.end(), {clave, p.espera_personal});
        if (p.averia > 0.0) averia.insert(averia.end(), {clave, p.averia});
        if (!hay(p.fin)) continue;
        espera += p.fin - p.llegada - p.sobre_recurso;
        formacion += p.formacion;
        sobre_recurso += p.sobre_recurso - p.espera_personal - p.averia;
        salidas.insert(salidas.end(), {clave, p.llegada, p.fin});
    }
    const double n = f.terminadas ? f.terminadas : 1.0;
    e(espera / n, formacion / n, sobre_recurso / n, f.bloqueo_retencion);
    e(f.piezas.size(), f.terminadas, f.pico_wip, f.pico_retencion, f.bloqueos_retencion);
    e(f.desechadas, f.desechadas_al_corte);
    e.lista(salidas);
    e.lista(espera_personal);
    e.lista(averia);
    e.lista(f.fines_proceso);
    vector<double> operaciones;
    for (size_t id = 0; id < f.operaciones.size(); ++id)
        if (hay(f.piezas[id].fin))
            for (const Operacion& o : f.operaciones[id])
                operaciones.insert(operaciones.end(),
                                   {static_cast<double>(id), static_cast<double>(o.nombre),
                                    o.inicio, o.fin, static_cast<double>(o.unidad)});
    e.lista(operaciones);
}

void Motor::escribir_manutencion(Escritor& e) {
    int en_transito = 0;
    for (const Cola& q : colas) en_transito += static_cast<int>(q.piezas.size()) + q.en_viaje;
    e(en_transito);
    for (const Recurso& r : recursos) e(r.bloqueo_ventana, r.inactividad, r.inactividad_sin_medio);
    for (const Flota& f : flotas) e(f.uso, f.tiempo_recarga);
    for (const Flota& f : flotas) e(f.recargas, f.con_posicion ? f.en_mision : f.ocupados);
    for (const Nodo& n : nodos) e(n.pico_reservado, n.pico_entregado, n.reservado, n.pico_medido);
    for (const Cola& q : colas)
        for (double espera : q.esperas) e(espera);
    for (const Cola& q : colas) e(q.viajes, q.pico);
    for (const RegistroCola& r : registros) {
        e(r.primera_hora);
        e.lista(r.horas);
    }
    for (const Flota& f : flotas) {
        e(f.sorteo.tope_fallos);
        for (const TipoAveria& t : f.ley.tipos) e(t.averias);
        e(f.tiempo_cargado, f.tiempo_devolucion_vacio, f.tiempo_aproximacion_vacia, f.tiempo_averia,
          f.espera_cargador, f.pico_recargas_simultaneas);
        int pares = 0;
        for (int n : f.conteo_vacio)
            if (n > 0) ++pares;
        e(pares);
        if (pares > 0) {
            const auto conteos = f.conteos_vacio();
            for (size_t a = 0; a < conteos.extent(0); ++a)
                for (size_t b = 0; b < conteos.extent(1); ++b)
                    if (const int n = conteos[a, b]; n > 0) e(a, b, n);
        }
    }
}

void Motor::escribir(Escritor& e) {
    e(ahora, reparacion_total, espera_mantenimiento_total, caminata, preventivo_ejecutado);
    e(tiempo_traslado_lab, trabajo_tecnico, fin_vaciado_pausa, fin_vaciado);
    // Una obra sin técnico que no para ninguna máquina no impide acabar.
    const auto paradas =
        std::ranges::count_if(cola_mant, [&](const PeticionTecnico& p) { return para_maquina(p); });
    e(eventos_procesados, fallos, pico_cola_mantenimiento,
      static_cast<size_t>(paradas) + cola_preventivos.size());
    e(pico_lab, viajes_lab, calibraciones, lotes_repetidos, lotes_en_ensayo);
    e(cola_lab.size(), bolsa.size(), traslados_en_curso, pico_cuarentena);
    int maximo_fallos = 0;
    vector<int> en_tope(recursos.size());
    for (const Unidad& u : unidades) {
        maximo_fallos = std::max(maximo_fallos, u.fallos);
        en_tope[u.recurso] += u.tope_fallos;
    }
    e(maximo_fallos);
    for (const Recurso& r : recursos) escribir_acumulados(e, r);
    for (const Recurso& r : recursos) e(r.preventivo_fijado, r.ocupado);
    for (const auto& [r, tope] : std::views::zip(recursos, en_tope))
        e(r.fallos, r.demoradas, r.pico_cola, tope);
    for (const Recurso& r : recursos)
        for (const TipoAveria& t : r.ley.tipos) e(t.averias);
    for (const Grupo& g : grupos) e(g.caminata, g.pico_cola);
    for (const auto& [espera, fallos_esp] :
         std::views::zip(espera_especialidad, fallos_especialidad))
        e(espera, fallos_esp);
    for (const auto& [ocupacion, pico] : std::views::zip(ocupacion_equipo, pico_por_equipo))
        e(ocupacion, pico);
    for (const Retorno& r : retornos) e(r.piezas);
    e.lista(inicios_reparacion);
    e.lista(fines_reparacion);
    e.lista(esperas_agrupacion_lab);
    e.lista(esperas_lab);
    e.lista(tiempos_liberacion);
    e(paradas_hechas.size());
    for (const ParadaHecha& p : paradas_hechas)
        e(p.unidad, p.pedida, p.fin, p.duracion, p.preventiva);
    for (const Familia& f : familias) escribir_familia(e, f);
    e(std::count_if(trazas.begin(), trazas.end(), [](const Traza& t) { return !t.anulada; }));
    for (const Traza& t : trazas)
        if (!t.anulada)
            e(t.recurso, t.unidad, t.grupo, t.persona, t.nombre, t.es_prep, t.solicitud, t.inicio,
              t.fin);
    if (registrar_eventos) {
        e.lista(fases_ejecutadas.datos);
        e.lista(misiones.datos);
        e.lista(incidentes.datos);
        e.lista(bloqueos.datos);
        e.lista(colas_pieza.datos);
        e.lista(retenciones.datos);
        e.lista(esperas_transporte.datos);
        e.lista(laboratorio.datos);
        e.lista(ensayos.datos);
        e.lista(preventivos.datos);
        e.lista(causas.datos);
        e.lista(clasificaciones.datos);
    }
    escribir_manutencion(e);
    e(capturas);
    e.datos.insert(e.datos.end(), capturado.datos.begin(), capturado.datos.end());
}

}  // namespace simulador
