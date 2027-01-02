// Averías, paradas fijadas y mantenimiento.
#include <algorithm>
#include <utility>

#include "motor.hpp"

namespace simulador {

namespace {
// Suma compensada de Neumaier: la que usa ``sum`` de Python con decimales.
struct Suma {
    double total = 0.0, resto = 0.0;
    void operator+=(double x) {
        const double t = total + x;
        resto += std::fabs(total) >= std::fabs(x) ? (total - t) + x : (x - t) + total;
        total = t;
    }
    double valor() const { return resto != 0.0 && std::isfinite(resto) ? total + resto : total; }
};
}  // namespace

void Motor::programar_fallos() {
    for (const FalloExplicito& f : fallos_explicitos)
        programar_fallo(unidades[f.unidad], f.inicio, f.reparacion);
    for (int recurso : orden_alfabetico) {
        const Recurso& r = recursos[recurso];
        if (!r.ley.existe()) continue;
        for (int i = 0; i < r.unidades; ++i) {
            Unidad& u = unidades[r.primera_unidad + i];
            if (r.ley.operativo)
                preparar_fallo_operativo(u);
            else
                siguiente_fallo(u);
        }
    }
    for (Flota& f : flotas)
        if (f.ley.existe()) sortear_fallo(f.ley, f.sorteo, f.sorteo.ttf_restante);
}

void Motor::programar_fallo(Unidad& u, double instante, double reparacion, int tipo) {
    u.fallo_previsto = true;
    if (instante < horizonte)
        programar_hito(instante, CIERRE, Accion::FALLAR, u.indice, u.id, tipo, 0, reparacion);
}

// Extrae el tiempo hasta la próxima avería, su tipo y su reparación, salvo que se llegue al tope.
bool Motor::sortear_fallo(const Ley& ley, SorteoAverias& s, double& ttf) {
    if (s.fallos >= ley.max_fallos) {
        s.tope_fallos = true;
        return false;
    }
    ttf = ley.media_ttf * sortear(s.flujo_fallos);
    s.tipo_siguiente = 0;
    if (ley.tipos.size() > 1) {
        const double azar = sortear(s.flujo_tipos);
        while (azar >= ley.tipos[s.tipo_siguiente].acumulada) ++s.tipo_siguiente;
    }
    const TipoAveria& t = ley.tipos[s.tipo_siguiente];
    const double sorteada = hay(t.sigma)
                                ? exponencial(t.centro + t.sigma * sortear(s.flujo_reparaciones))
                                : t.media * sortear(s.flujo_fallos);
    s.reparacion_siguiente = t.fija + sorteada;
    return true;
}

void Motor::siguiente_fallo(Unidad& u) {
    double espera;
    if (sortear_fallo(recursos[u.recurso].ley, u, espera))
        programar_fallo(u, ahora + espera, u.reparacion_siguiente, u.tipo_siguiente);
}

// Tras una parada fijada conserva la avería ya sorteada, sin extraer otra.
void Motor::preparar_fallo_operativo(Unidad& u) {
    u.exposicion_desde = NADA;
    u.sonda_en_cola = false;
    ++u.token_sonda;
    if (u.en_parada) return;
    u.ttf_restante = NADA;
    sortear_fallo(recursos[u.recurso].ley, u, u.ttf_restante);
}

void Motor::programar_sonda(Unidad& u, double instante) {
    if (instante >= horizonte) return;
    ++u.token_sonda;
    u.sonda_en_cola = true;
    programar_hito(instante, CIERRE, Accion::SONDAR_FALLO, u.indice, u.id, u.token_sonda);
}

// El tiempo hasta el fallo solo se descuenta con la unidad ocupada. Basta una sonda pendiente
// por unidad: la fecha del fallo no puede adelantarse a la ya programada.
void Motor::activar_reloj_operativo(Unidad& u, double limite) {
    const double restante = u.ttf_restante;
    if (!hay(restante) || hay(u.exposicion_desde)) return;
    u.exposicion_desde = ahora;
    if (restante <= limite && !(u.sonda_en_cola && restante > 0.0))
        programar_sonda(u, ahora + restante);
}

void Motor::pausar_reloj_operativo(Unidad& u) {
    if (!hay(u.exposicion_desde)) return;
    const double consumido = std::max(0.0, ahora - u.exposicion_desde);
    u.ttf_restante = std::max(0.0, u.ttf_restante - consumido);
    u.exposicion_desde = NADA;
}

// Ejecuta el fallo si agotó su tiempo o reprograma la sonda.
bool Motor::sondar_fallo(Unidad& u, int token) {
    if (u.token_sonda != token) return false;
    u.sonda_en_cola = false;
    if (!hay(u.exposicion_desde) || u.estado != OCUPADA) return false;
    const double consumido = std::max(0.0, ahora - u.exposicion_desde);
    const double restante = u.ttf_restante - consumido;
    const double instante = ahora + restante;
    if (instante > ahora) {
        u.ttf_restante = restante;
        u.exposicion_desde = ahora;
        programar_sonda(u, instante);
        return false;
    }
    u.exposicion_desde = NADA;
    u.ttf_restante = NADA;
    fallar(u, u.reparacion_siguiente, u.tipo_siguiente);
    return true;
}

// Clase de la avería en curso, o nulo en los preventivos, en el corte eléctrico y en los fallos
// fijados por el escenario. Una parada fijada es una avería mayor si la ley las distingue.
TipoAveria* Motor::tipo_de(const Unidad& u) {
    vector<TipoAveria>& tipos = recursos[u.recurso].ley.tipos;
    if (!u.en_parada) return u.tipo < 0 ? nullptr : &tipos[u.tipo];
    if (u.parada_preventiva || u.parada_pedida == corte_electrico_inicio) return nullptr;
    for (TipoAveria& t : tipos)
        if (hay(t.apartado)) return &t;
    return nullptr;
}

void Motor::fallar(Unidad& u, double reparacion, int tipo) {
    if (u.estado == AVERIADA || u.fallo_al_soltar) return;
    pausar_reloj_operativo(u);
    ++fallos;
    ++recursos[u.recurso].fallos;
    ++u.fallos;
    u.tipo = tipo;
    if (TipoAveria* t = tipo_de(u)) ++t->averias;
    detener(u, reparacion);
}

// Para la unidad ya, con su pieza dentro si la tiene, o al soltarla si está bloqueada.
void Motor::detener(Unidad& u, double reparacion) {
    u.aviso = ahora;
    u.reparacion_prevista = reparacion;
    if (u.estado == LIBRE)
        averiar_vacia(u);
    else if (u.estado == BLOQUEADA)
        u.fallo_al_soltar = true;
    else if (con_personal)
        interrumpir_atencion(u);
    else
        interrumpir_paso(u);
}

void Motor::averiar_vacia(Unidad& u) {
    u.fallo_al_soltar = false;
    fijar_estado(u, AVERIADA);
    pedir_mantenimiento(u);
}

// Retiene la pieza, reasigna a la persona que la atendía y pide mantenimiento.
void Motor::averiar_con_pieza(Unidad& u) {
    fijar_estado(u, AVERIADA);
    u.interrumpida_desde = ahora;
    soltar_persona(u);
    pedir_mantenimiento(u);
}

// Parte el paso sin personal y guarda los tramos que quedan por hacer.
void Motor::interrumpir_paso(Unidad& u) {
    const double hecho = ahora - u.inicio;
    devengar_tramos(u);
    vector<TramoTrabajo> pendientes;
    Suma preparacion, proceso;
    for (const TramoTrabajo& t : u.tramos) {
        const double desde = u.inicio + t.inicio, hasta = u.inicio + std::min(t.fin, hecho);
        if (hasta > desde) anotar_operacion(u, desde, hasta, t.nombre);
        if (t.fin > hecho) {
            const TramoTrabajo resto{t.nombre, std::max(t.inicio - hecho, 0.0),
                                     std::max(t.fin_prep - hecho, 0.0), t.fin - hecho};
            preparacion += resto.fin_prep - resto.inicio;
            proceso += resto.fin - resto.fin_prep;
            pendientes.push_back(resto);
        }
    }
    ++u.token;
    u.tramos = std::move(pendientes);
    u.preparacion = preparacion.valor();
    u.proceso = proceso.valor();
    if (!u.tramos.empty()) {
        averiar_con_pieza(u);
    } else {
        u.fallo_al_soltar = true;
        terminar(u);
    }
}

// Interrumpe la fase en curso, libera a su persona y guarda el tiempo restante.
void Motor::interrumpir_atencion(Unidad& u) {
    ++u.token;
    // Si la avería cancela la petición o el desplazamiento, no habrá fase manual
    // de la que recuperar la espera. -2 identifica una espera sin trabajo iniciado.
    if (registrar_eventos && ahora > u.solicitud_desde &&
        (u.fase == ESPERANDO_PERSONAL || (u.fase == EJECUTANDO_MANUAL && ahora <= u.fase_inicio))) {
        fases_ejecutadas(u.id, u.familia, u.ciclo, u.sub_actual,
                         u.segmento.es_prep ? u.segmento.motivo : u.ordinal_fase, -2,
                         u.solicitud_desde, u.solicitud_desde, ahora);
        fases_ejecutadas.lista(ids_de(u.piezas));
    }
    if (u.fase == ESPERANDO_PERSONAL) {
        abandonar_peticion(u, true);
        partir_suboperacion(u);
        averiar_con_pieza(u);
        return;
    }
    const double hecho = hecho_segmento(u);
    const double restante = ahora >= u.fase_fin ? 0.0 : u.duracion_segmento - hecho;
    // Si falla en el instante exacto de fin del segmento, el cierre precede al fin.
    u.con_segmento = restante > 0;
    u.ciclo_cortado = u.con_segmento && u.fase == EJECUTANDO_AUTOMATICO && !u.segmento.es_prep &&
                      hay(recursos[u.recurso].cuarentena_interrumpidos);
    imputar_segmento(u, u.con_segmento ? hecho : u.duracion_segmento);
    if (u.con_segmento) u.duracion_segmento = restante;
    if (u.con_segmento || queda_trabajo(u)) {
        if (u.con_segmento || u.siguiente_segmento < u.segmentos.size())
            partir_suboperacion(u);
        else
            cerrar_suboperacion(u);
        averiar_con_pieza(u);
        return;
    }
    // Solo quedan segmentos nulos o ninguno: el paso termina en este instante.
    partir_suboperacion(u);
    u.siguiente_segmento = u.segmentos.size();
    u.siguiente_sub = u.pendientes.size();
    u.fallo_al_soltar = true;
    soltar_persona(u);
    terminar(u);
}

// Oficio que repara la avería: el reparto de su tipo o, si no lo tiene, el de toda la planta.
int Motor::sortear_especialidad(const TipoAveria* tipo) {
    const double mecanica = tipo && hay(tipo->mecanica) ? tipo->mecanica : reparto_mecanico;
    const int especialidad = sortear(flujo_mantenimiento) < mecanica ? ES_MECANICA : ES_ELECTRICA;
    ++fallos_especialidad[especialidad];
    return especialidad;
}

bool Motor::en_corte_comun(const Unidad& u) const {
    return u.en_parada && !u.parada_preventiva && u.parada_pedida == corte_electrico_inicio;
}

// Encola la unidad por tipo de parada y especialidad, y despacha.
void Motor::pedir_mantenimiento(Unidad& u) {
    u.espera_desde = ahora;
    if (en_corte_comun(u)) {
        // El corte acaba a la vez en toda la planta y sin técnico. Una unidad bloqueada o en
        // reparación puede llegar aquí con el corte ya terminado.
        u.especialidad = u.tecnico = -1;
        u.reparacion_prevista =
            std::max(0.0, corte_electrico_inicio + corte_electrico_duracion - ahora);
        iniciar_reparacion(u);
        return;
    }
    if (con_cobertura)  // Una parada no sortea: así no altera las averías.
        u.especialidad = u.en_parada ? CUALQUIERA : sortear_especialidad(tipo_de(u));
    encolar_peticion({u.id});
}

bool Motor::para_maquina(const PeticionTecnico& p) const {
    return p.obra < 0 || (obras[p.obra].unidad >= 0 && !obras[p.obra].aparte);
}

// Las máquinas paradas van por orden de petición y pasan por delante de los vehículos y de las
// máquinas que sustituye su respaldo.
void Motor::encolar_peticion(const PeticionTecnico& p) {
    auto lugar = cola_mant.end();
    if (para_maquina(p))
        lugar = std::ranges::find_if_not(cola_mant, [&](const auto& q) { return para_maquina(q); });
    cola_mant.insert(lugar, p);
    despachar_mantenedores();
    pico_cola_mantenimiento = std::max(pico_cola_mantenimiento, static_cast<int>(cola_mant.size()));
}

int Motor::elegir_tecnico(int especialidad) const {
    for (int t : orden_tecnicos[especialidad])
        if (tecnicos_libres[t] > 0) return t;
    return -1;
}

// Asigna un técnico libre que sirva, si lo hay.
bool Motor::tomar_tecnico(int& tecnico, int especialidad) {
    if (!con_cobertura) return mantenedores_ocupados < mantenedores;
    const int elegido = elegir_tecnico(especialidad);
    if (elegido < 0) return false;
    --tecnicos_libres[elegido];
    tecnico = elegido;
    return true;
}

// Atiende primero correctivos y luego preventivos; los bloques generales van al final.
void Motor::despachar_mantenedores() {
    for (size_t i = 0; i < cola_mant.size();) {
        const auto [unidad, obra] = cola_mant[i];
        if (!(obra < 0 ? tomar_tecnico(unidades[unidad].tecnico, unidades[unidad].especialidad)
                       : tomar_tecnico(obras[obra].tecnico, obras[obra].especialidad))) {
            ++i;
            continue;
        }
        cola_mant.erase(cola_mant.begin() + static_cast<std::ptrdiff_t>(i));
        if (obra < 0)
            iniciar_reparacion(unidades[unidad]);
        else
            empezar_trabajo(obra);
    }
    for (size_t i = 0; i < cola_preventivos.size();) {
        const Preventivo p = cola_preventivos[i];
        if (!toca_preventivo(p) || !tomar_tecnico(unidades[p.unidad].tecnico, PREVENTIVO)) {
            ++i;
            continue;
        }
        cola_preventivos.erase(cola_preventivos.begin() + static_cast<std::ptrdiff_t>(i));
        empezar_preventivo(p);
    }
    int tecnico;
    while (bloques_preventivos && (tecnico = elegir_tecnico(PREVENTIVO)) >= 0) {
        --bloques_preventivos;
        --tecnicos_libres[tecnico];
        if (registrar_eventos) preventivos(tecnico, ahora, ahora + duracion_bloque_preventivo);
        programar_hito(ahora + duracion_bloque_preventivo, APERTURA, Accion::TERMINAR_PREVENTIVO, 0,
                       tecnico);
    }
}

void Motor::iniciar_reparacion(Unidad& u) {
    u.peticion = u.espera_desde;
    u.primera_reparacion = ahora;
    if (con_cobertura && u.especialidad >= 0)
        sumar(espera_especialidad[u.especialidad], ahora - u.espera_desde);
    const TipoAveria* tipo = tipo_de(u);
    const bool con_espera = tipo && hay(tipo->trabajo_inicial);
    if (!u.en_parada) {
        double minimo = desplazamiento_mantenedor;
        if (u.especialidad != ES_ELECTRICA && u.especialidad != PREVENTIVO)
            minimo += recursos[u.recurso].verificacion;
        u.reparacion_prevista = std::max(u.reparacion_prevista, minimo);
    }
    if (!en_corte_comun(u)) ++mantenedores_ocupados;
    const double fin = ahora + u.reparacion_prevista, vuelta = vuelta_con_respaldo(u, fin);
    const bool con_respaldo = vuelta < fin;
    u.tecnico_aparte = con_espera || con_respaldo;
    if (u.tecnico_aparte) {
        const int obra = abrir_obra(tipo, u.reparacion_prevista);
        Obra& o = obras[obra];
        o.unidad = u.id;
        o.especialidad = u.especialidad;
        o.tecnico = u.tecnico;
        o.aparte = con_respaldo;
        if (con_respaldo && recursos[u.recurso].flota_respaldo >= 0) {
            const int fl = recursos[u.recurso].flota_respaldo;
            --flotas[fl].reservas;
            o.flota_respaldo = fl;
        }
        programar_hito(ahora + o.trabajo, APERTURA, Accion::TERMINAR_TRABAJO, u.indice, obra);
    }
    imputar_espera_mantenimiento(u);
    u.reparacion_inicio = ahora;
    if (con_respaldo) u.reparacion_prevista = vuelta - ahora;
    if (con_respaldo || !con_espera)
        programar_hito(ahora + u.reparacion_prevista, APERTURA, Accion::TERMINAR_REPARACION,
                       u.indice, u.id, 0, 0, u.reparacion_prevista);
}

// Reparte la duración total de la avería entre las visitas del técnico y lo que pasa sin él. Si no
// da para las dos visitas, el técnico está toda la reparación y la pieza sigue en la máquina.
int Motor::abrir_obra(const TipoAveria* tipo, double duracion) {
    int obra;
    if (obras_libres.empty()) {
        obra = static_cast<int>(obras.size());
        obras.emplace_back();
    } else {
        obra = obras_libres.back();
        obras_libres.pop_back();
        obras[obra] = {};
    }
    Obra& o = obras[obra];
    o.fin_previsto = ahora + duracion;
    o.trabajo = duracion;
    if (!tipo || !hay(tipo->trabajo_inicial)) return obra;
    const double sin_tecnico =
        duracion - tipo->trabajo_inicial - tipo->trabajo_final - tipo->rearranque;
    if (sin_tecnico <= 0.0) return obra;
    o.rearranque = tipo->rearranque;
    o.espera = sin_tecnico;
    o.trabajo = tipo->trabajo_inicial;
    o.trabajo_final = tipo->trabajo_final;
    return obra;
}

// Pasa a lo que queda tras una visita: la espera y el montaje, o el fin de la reparación.
void Motor::seguir_obra(int obra) {
    Obra& o = obras[obra];
    o.trabajo = std::exchange(o.trabajo_final, 0.0);
    const double espera = std::exchange(o.espera, 0.0);
    if (o.trabajo > 0.0)
        programar_hito(ahora + espera, APERTURA, Accion::PEDIR_TRABAJO, obra, obra);
    else if (espera + o.rearranque > 0.0)
        programar_hito(ahora + espera + o.rearranque, APERTURA, Accion::TERMINAR_OBRA, obra, obra);
    else
        terminar_obra(obra);
}

// Ya está el repuesto o la máquina se ha enfriado: pide otra vez al técnico para el montaje.
void Motor::pedir_trabajo(int obra) {
    Obra& o = obras[obra];
    o.pedida = ahora;
    if (o.unidad >= 0) {
        Unidad& u = unidades[o.unidad];
        if (o.aparte) {
            u.respaldo_ocupado_hasta = std::numeric_limits<double>::infinity();
        } else {
            cerrar_reparacion(u, ahora - u.reparacion_inicio);
            u.espera_desde = ahora;
        }
    }
    encolar_peticion({-1, obra});
}

void Motor::empezar_trabajo(int obra) {
    const Obra& o = obras[obra];
    ++mantenedores_ocupados;
    if (con_cobertura) sumar(espera_especialidad[o.especialidad], ahora - o.pedida);
    if (o.unidad >= 0) {
        Unidad& u = unidades[o.unidad];
        if (o.aparte) {
            u.respaldo_ocupado_hasta = ahora + o.trabajo + o.rearranque;
        } else {
            imputar_espera_mantenimiento(u);
            u.reparacion_inicio = ahora;
        }
    }
    programar_hito(ahora + o.trabajo, APERTURA, Accion::TERMINAR_TRABAJO, obra, obra);
}

void Motor::terminar_trabajo(int obra) {
    const Obra& o = obras[obra];
    soltar_mantenedor(o.tecnico);
    if (o.unidad >= 0 && !o.aparte && o.espera > 0.0) {
        Unidad& u = unidades[o.unidad];
        const double apartado = tipo_de(u)->apartado;
        if (hay(apartado) && imputar_averia_pieza(u)) sacar_piezas(u, apartado);
    }
    seguir_obra(obra);
    despachar_mantenedores();
}

void Motor::terminar_obra(int obra) {
    const Obra o = std::exchange(obras[obra], {});
    obras_libres.push_back(obra);
    if (o.flota_respaldo >= 0) {
        ++flotas[o.flota_respaldo].reservas;
        for (Obra& otra : obras)
            if (otra.flota == o.flota_respaldo) sustituir_vehiculo(otra);
    }
    if (o.flota >= 0) {
        terminar_obra_vehiculo(o);
    } else if (!o.aparte) {
        Unidad& u = unidades[o.unidad];
        terminar_reparacion(u, ahora - u.reparacion_inicio);
    }
}

// Instante en que el puesto recupera el flujo si la avería acaba en ``fin``. El respaldo entra con
// el técnico ya en la máquina, no está si aún se repara de la avería anterior y, si usa vehículo
// de reserva de una flota, exige que quede alguno libre. Si solo cubre una parte, lo que falta se
// pierde como parada.
double Motor::vuelta_con_respaldo(Unidad& u, double fin) {
    const Recurso& r = recursos[u.recurso];
    if (u.en_parada || !hay(r.cambio_respaldo)) return fin;
    if (r.flota_respaldo >= 0 && flotas[r.flota_respaldo].reservas <= 0) return fin;
    const double entra = std::max(u.espera_desde + r.cambio_respaldo, u.respaldo_ocupado_hasta);
    if (entra >= fin) return fin;
    u.respaldo_ocupado_hasta = fin;
    return std::max(ahora, entra + (fin - entra) * (1.0 - r.parte_respaldo));
}

void Motor::soltar_mantenedor(int tecnico) {
    if (tecnico >= 0) ++tecnicos_libres[tecnico];
    --mantenedores_ocupados;
}

void Motor::imputar_espera_mantenimiento(Unidad& u) {
    const double espera = ahora - u.espera_desde;
    if (registrar_eventos && espera > 0)
        causas(u.espera_desde, ahora, u.id, MANTENIMIENTO, u.especialidad);
    espera_mantenimiento_total += espera;
    recursos[u.recurso].espera_mantenimiento += espera;
    u.espera_desde = NADA;
}

// Anota un tramo de reparación acabado: entero o hasta que falta el técnico para el montaje.
void Motor::cerrar_reparacion(Unidad& u, double duracion) {
    inicios_reparacion.push_back(u.reparacion_inicio);
    fines_reparacion.push_back(ahora);
    imputar_reparacion(u, duracion);
}

void Motor::imputar_reparacion(Unidad& u, double duracion) {
    reparacion_total += duracion;
    recursos[u.recurso].reparacion += duracion;
    if (u.en_parada && u.parada_preventiva) recursos[u.recurso].preventivo_fijado += duracion;
    u.reparacion_inicio = NADA;
}

// Imputa la avería a las piezas retenidas e indica si había alguna.
bool Motor::imputar_averia_pieza(Unidad& u) {
    if (!hay(u.interrumpida_desde)) return false;
    imputar_piezas(u, ahora - u.interrumpida_desde, &Pieza::averia);
    u.interrumpida_desde = NADA;
    return true;
}

void Motor::terminar_reparacion(Unidad& u, double duracion) {
    const int tecnico = u.tecnico;
    if (!std::exchange(u.tecnico_aparte, false) && !en_corte_comun(u)) soltar_mantenedor(u.tecnico);
    u.tecnico = -1;
    if (registrar_eventos) {
        const bool retenida = hay(u.interrumpida_desde);
        const int op = !retenida ? -1 : con_personal ? u.sub_actual : u.tramos.front().nombre;
        incidentes(u.id, retenida ? u.familia : -1, retenida ? u.ciclo : -1, op, u.en_parada,
                   u.parada_preventiva, tecnico, u.en_parada ? u.parada_pedida : u.aviso,
                   u.peticion, u.primera_reparacion, ahora,
                   u.ciclo_cortado ? recursos[u.recurso].cuarentena_interrumpidos : 0,
                   u.ciclo_cortado);
        if (retenida)
            incidentes.lista(ids_de(u.piezas));
        else
            incidentes(0);
    }
    cerrar_reparacion(u, duracion);
    // Tras una parada fijada no preventiva se verifica la primera pieza; en averías ya entra
    // en la duración de reparación.
    if (u.en_parada && recursos[u.recurso].verificacion > 0.0 && u.especialidad != PREVENTIVO)
        u.por_verificar = true;
    u.especialidad = -1;
    const Ley& ley = recursos[u.recurso].ley;
    if (ley.existe() && ley.operativo) preparar_fallo_operativo(u);
    // Se cierra antes de soltar la unidad, que puede empezar en este instante un preventivo.
    anotar_parada(u, ahora - u.primera_reparacion);
    if (!u.paradas_en_espera.empty()) {
        encadenar_parada(u);
        return;
    }
    const bool tenia_pieza = imputar_averia_pieza(u);
    if (tenia_pieza && u.ciclo_cortado) {
        retirar_interrumpidas(u);
    } else if (tenia_pieza) {
        reanudar(u);
    } else {
        fijar_estado(u, LIBRE);
        arrancar(u.recurso);
    }
    despachar_mantenedores();
    soltar_bloqueos(u.recurso);
    // Una parada fijada conserva la avería pendiente del reloj de pared. Si ya venció, durante
    // la parada o antes, falta sortear la siguiente.
    if (ley.existe() && !ley.operativo && !u.fallo_previsto) siguiente_fallo(u);
}

void Motor::anotar_parada(Unidad& u, double duracion) {
    if (!u.en_parada) return;
    paradas_hechas.push_back({u.id, u.parada_pedida, ahora, duracion, u.parada_preventiva});
    u.en_parada = false;
    u.parada_preventiva = false;
}

// Pasa a la siguiente parada fijada sin reanudar ni cargar la máquina entre ambas.
void Motor::encadenar_parada(Unidad& u) {
    despachar_mantenedores();
    // La unidad sigue averiada: conserva su pieza interrumpida y el reloj ya preparado.
    const Unidad::Parada siguiente = u.paradas_en_espera.front();
    u.paradas_en_espera.pop_front();
    activar_parada(u, siguiente.pedida);
    u.reparacion_prevista = siguiente.duracion;
    pedir_mantenimiento(u);
}

void Motor::activar_parada(Unidad& u, double pedida, bool preventiva) {
    u.en_parada = true;
    u.parada_preventiva = preventiva;
    u.parada_pedida = pedida;
}

// Para una unidad ``duracion`` desde que tiene técnico; si ya está averiada, después.
void Motor::parar(Unidad& u, double duracion) {
    if (u.en_parada || u.estado == AVERIADA || u.fallo_al_soltar) {
        u.paradas_en_espera.push_back({ahora, duracion});
        return;
    }
    pausar_reloj_operativo(u);
    activar_parada(u, ahora);
    detener(u, duracion);  // No cuenta como fallo ni consume el tope de la ley.
}

void Motor::pedir_preventivo(Unidad& u, double duracion) {
    cola_preventivos.push_back({u.id, ahora, duracion});
    despachar_mantenedores();
}

// El preventivo no corta un ciclo: espera a que la máquina quede libre. Mientras tenga trabajo
// en cola se aplaza hasta un turno, para que en los cuellos caiga en un hueco si lo hay.
bool Motor::toca_preventivo(const Preventivo& p) const {
    const Unidad& u = unidades[p.unidad];
    return u.estado == LIBRE &&
           (recursos[u.recurso].lotes_en_cola == 0 || ahora - p.pedido >= turno_s);
}

// La máquina para cuando ya tiene al técnico.
void Motor::empezar_preventivo(const Preventivo& p) {
    Unidad& u = unidades[p.unidad];
    activar_parada(u, p.pedido, true);
    fijar_estado(u, AVERIADA);
    u.especialidad = PREVENTIVO;
    u.espera_desde = ahora;
    u.reparacion_prevista = p.duracion;
    iniciar_reparacion(u);
}

// Aparta el lote de un ciclo que no se puede retomar hasta que Calidad lo libere; después
// repite el paso entero.
void Motor::retirar_interrumpidas(Unidad& u) {
    sacar_piezas(u, recursos[u.recurso].cuarentena_interrumpidos);
    soltar_unidad(u);
    arrancar(u.recurso);
}

void Motor::sacar_piezas(Unidad& u, double apartado) {
    apartar(u.familia, u.paso, apartado, ids_de(u.piezas));
    u.ciclo_cortado = u.con_segmento = false;
    u.sub_actual = -1;
    quitar_lote(u);
}

void Motor::reanudar(Unidad& u) {
    fijar_estado(u, OCUPADA);
    if (!con_personal) {
        u.inicio = ahora;
        programar_paso(u, ahora + u.preparacion + u.proceso);
        return;
    }
    u.sub_inicio = ahora;
    activar_reloj_operativo(u);
    if (u.con_segmento)
        iniciar_segmento(u);
    else if (u.sub_actual >= 0)
        avanzar_fases(u);
    else
        suboperacion(u);
}

}  // namespace simulador
