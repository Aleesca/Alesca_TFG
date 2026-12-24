// Fases atendidas: peticiones por orden de llegada, elección de persona y relevos.
#include <algorithm>

#include "motor.hpp"

namespace simulador {

// Avanza a la siguiente suboperación o cierra el paso si no quedan.
void Motor::suboperacion(Unidad& u) {
    if (u.siguiente_sub == u.pendientes.size()) {
        soltar_persona(u);
        terminar(u);
        return;
    }
    const Pendiente& p = u.pendientes[u.siguiente_sub++];
    u.escala = p.escala;
    u.sub_actual = p.sub->nombre;
    u.sub_inicio = ahora;
    u.sub_anotada = false;
    u.segmentos.clear();
    u.siguiente_segmento = 0;
    if (u.caliente_desde > ahora) u.segmentos.push_back({u.caliente_desde - ahora, false, true});
    if (p.cobro > 0) u.segmentos.push_back({p.cobro, true, true});
    u.segmentos.insert(u.segmentos.end(), p.sub->fases.begin(), p.sub->fases.end());
    avanzar_fases(u);
}

void Motor::avanzar_fases(Unidad& u) {
    const bool acabada = u.siguiente_segmento == u.segmentos.size();
    if (acabada && u.por_verificar && u.siguiente_sub == u.pendientes.size()) {
        // Se comprueba en el puesto y la máquina no sigue hasta darla por buena.
        u.por_verificar = false;
        u.segmentos.push_back({recursos[u.recurso].verificacion, true, true});
    } else if (acabada) {
        cerrar_suboperacion(u);
        suboperacion(u);
        return;
    }
    u.segmento = u.segmentos[u.siguiente_segmento++];
    u.con_segmento = true;
    u.duracion_segmento = u.segmento.es_prep ? u.segmento.duracion : u.segmento.duracion * u.escala;
    iniciar_segmento(u);
}

// Quien acaba una fase manual sigue con la siguiente de la misma pieza, sin atender antes a
// otra máquina, salvo que el relevo haya reducido su grupo.
void Motor::iniciar_segmento(Unidad& u) {
    const bool manual = u.segmento.manual && u.duracion_segmento > 0;
    if (!manual || u.persona >= grupos[recursos[u.recurso].grupo].presentes) soltar_persona(u);
    if (manual && u.persona < 0) {
        solicitar(u);
        return;
    }
    if (manual) {
        u.solicitud_desde = ahora;
        empezar_manual(u, 0.0);
        return;
    }
    u.fase = EJECUTANDO_AUTOMATICO;
    u.fase_inicio = ahora;
    u.fase_fin = ahora + u.duracion_segmento;
    programar_fin(u, u.fase_fin, Accion::TERMINAR_SEGMENTO);
}

void Motor::solicitar(Unidad& u) {
    const int grupo = recursos[u.recurso].grupo;
    Grupo& g = grupos[grupo];
    u.fase = ESPERANDO_PERSONAL;
    u.solicitud_desde = ahora;
    g.peticiones.push_back(u.id);
    despachar_personal(grupo);
    g.pico_cola = std::max(g.pico_cola, static_cast<int>(g.peticiones.size()));
}

// Con puestos fijos atiende la titular si está libre. Si está ocupada ayuda quien no tenga
// peticiones en su propio puesto, y si falta ese turno, cualquiera.
bool Motor::puede_atender(const Grupo& g, const Unidad& u, int persona) const {
    if (!g.puestos_fijos) return true;
    const int titular = recursos[u.recurso].titular;
    if (persona == titular || titular >= g.presentes) return true;
    return !g.libre[titular] && std::none_of(g.peticiones.begin(), g.peticiones.end(), [&](int id) {
        return recursos[unidades[id].recurso].titular == persona;
    });
}

// Elige a quien menos tarda en llegar entre los presentes libres.
bool Motor::elegir_persona(const Grupo& g, const Unidad& u, int& persona, double& viaje) const {
    persona = -1;
    for (int i = 0; i < std::min(g.dotacion, g.presentes); ++i) {
        if (!g.libre[i] || !puede_atender(g, u, i)) continue;
        const int junto_a = g.ubicacion[i];
        const double tarda =
            junto_a < 0 || junto_a == u.id ? 0.0 : viaje_entre[u.recurso][unidades[junto_a].recurso];
        if (persona < 0 || tarda < viaje) {
            persona = i;
            viaje = tarda;
        }
    }
    return persona >= 0;
}

void Motor::despachar_personal(int grupo) {
    Grupo& g = grupos[grupo];
    int persona;
    double viaje = 0.0;
    if (g.puestos_fijos) {
        // Una petición sin persona no retiene a las de otros puestos.
        const deque<int> cola = g.peticiones;
        for (int id : cola)
            if (elegir_persona(g, unidades[id], persona, viaje)) {
                std::erase(g.peticiones, id);
                asignar_persona(grupo, unidades[id], persona, viaje);
            }
        return;
    }
    while (g.libres > 0 && !g.peticiones.empty()) {
        Unidad& u = unidades[g.peticiones.front()];
        if (!elegir_persona(g, u, persona, viaje)) break;
        g.peticiones.pop_front();
        asignar_persona(grupo, u, persona, viaje);
    }
}

void Motor::asignar_persona(int grupo, Unidad& u, int persona, double viaje) {
    Grupo& g = grupos[grupo];
    if (solape_activo) g.entrante[persona] = u.id;
    u.persona = persona;
    g.libre[persona] = false;
    --g.libres;
    imputar_espera_personal(u, ahora - u.solicitud_desde);
    empezar_manual(u, viaje);
}

void Motor::empezar_manual(Unidad& u, double viaje) {
    u.asignada_desde = ahora;
    u.fase = EJECUTANDO_MANUAL;
    u.fase_inicio = ahora + viaje;
    u.fase_fin = u.fase_inicio + u.duracion_segmento;
    programar_fin(u, u.fase_fin, Accion::TERMINAR_SEGMENTO);
    if (registrar_traza) {
        u.traza = static_cast<int>(trazas.size());
        trazas.push_back({u.recurso, u.indice, recursos[u.recurso].grupo, u.persona, u.sub_actual, u.segmento.es_prep,
                          u.solicitud_desde, u.fase_inicio, u.fase_fin});
    }
}

void Motor::imputar_espera_personal(Unidad& u, double espera) {
    if (espera <= 0.0) return;
    recursos[u.recurso].espera_personal += espera;
    ++recursos[u.recurso].demoradas;
    imputar_piezas(u, espera, &Pieza::espera_personal);
}

// Devenga trabajo de un segmento. La persona sigue asignada hasta ``soltar_persona``.
void Motor::imputar_segmento(Unidad& u, double hecho) {
    Recurso& r = recursos[u.recurso];
    (u.segmento.es_prep ? r.preparacion : r.proceso) += hecho;
    imputar_piezas(u, hecho);
    const bool manual = u.fase == EJECUTANDO_MANUAL;
    u.fase = SIN_FASE;
    if (!manual) return;
    r.reserva_personal += hecho;
    if (u.traza >= 0) {
        Traza& t = trazas[u.traza];
        if (ahora < t.inicio)
            t.anulada = true;
        else
            t.fin = ahora;
        u.traza = -1;
    }
    Grupo& g = grupos[r.grupo];
    const double viaje = std::min(ahora, u.fase_inicio) - u.asignada_desde;
    caminata += viaje;
    g.caminata += viaje;
    // Quien no llegó al equipo queda sin posición conocida.
    g.ubicacion[u.persona] = ahora >= u.fase_inicio ? u.id : -1;
}

// Deja libre a la persona, si la hay, y atiende la cola de su grupo.
void Motor::soltar_persona(Unidad& u) {
    if (u.persona < 0) return;
    const int grupo = recursos[u.recurso].grupo;
    grupos[grupo].libre[u.persona] = true;
    ++grupos[grupo].libres;
    u.persona = -1;
    despachar_personal(grupo);
}

// Tiempo ya trabajado del segmento activo, sin contar el viaje de la persona.
double Motor::hecho_segmento(const Unidad& u) const {
    return std::max(0.0, std::min(u.duracion_segmento, ahora - u.fase_inicio));
}

void Motor::terminar_segmento(Unidad& u) {
    imputar_segmento(u, u.duracion_segmento);
    u.con_segmento = false;
    avanzar_fases(u);
}

void Motor::abandonar_peticion(Unidad& u, bool despachar) {
    const int grupo = recursos[u.recurso].grupo;
    std::erase(grupos[grupo].peticiones, u.id);
    if (despachar) despachar_personal(grupo);
    imputar_espera_personal(u, ahora - u.solicitud_desde);
    u.fase = SIN_FASE;
}

// Anota el último tramo de la suboperación, aunque sea nulo si es el único.
void Motor::cerrar_suboperacion(Unidad& u) {
    if (ahora > u.sub_inicio || !u.sub_anotada)
        anotar_operacion(u, u.sub_inicio, ahora, u.sub_actual);
    u.sub_actual = -1;
}

// Anota el tramo no vacío de la suboperación que interrumpe una avería.
void Motor::partir_suboperacion(Unidad& u) {
    if (ahora > u.sub_inicio) {
        anotar_operacion(u, u.sub_inicio, ahora, u.sub_actual);
        u.sub_anotada = true;
    }
}

bool Motor::queda_trabajo(const Unidad& u) const {
    for (size_t i = u.siguiente_segmento; i < u.segmentos.size(); ++i)
        if (u.segmentos[i].duracion * u.escala > 0) return true;
    for (size_t i = u.siguiente_sub; i < u.pendientes.size(); ++i) {
        const Pendiente& p = u.pendientes[i];
        if (p.cobro > 0) return true;
        for (const Segmento& s : p.sub->fases)
            if (s.duracion * p.escala > 0) return true;
    }
    return false;
}

void Motor::despertar_grupos() {
    for (size_t g = 0; g < grupos.size(); ++g) despachar_personal(static_cast<int>(g));
}

// Transfiere la posición de cada puesto de trabajo al personal entrante.
void Motor::iniciar_solape() {
    solape_activo = true;
    for (Grupo& g : grupos) g.entrante = g.ubicacion;
    for (const Unidad& u : unidades)
        if (u.persona >= 0) grupos[recursos[u.recurso].grupo].entrante[u.persona] = u.id;
}

}  // namespace simulador
