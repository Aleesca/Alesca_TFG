// Manutención por cargas completas, con reservas de capacidad, retorno vacío y flotas posicionadas.
//
// Sin matriz de vacío, el retorno cierra un circuito al origen; con posición, cada vehículo se
// aproxima desde su último nodo. Las esperas de las colas se devengan de forma perezosa: lo que
// altera a qué esperan activa ``por_clasificar`` y se revisa al acabar el evento.
#include <algorithm>
#include <tuple>

#include "motor.hpp"

namespace simulador {

// Duración del intervalo dentro de la ventana de medida.
double Motor::en_ventana(double desde, double hasta) const {
    if (hasta <= desde || hasta <= ventana_inicio || desde >= ventana_fin) return 0.0;
    return std::min(hasta, ventana_fin) - std::max(desde, ventana_inicio);
}

// Devenga la inactividad, y la causada por falta de medio, al cambiar el recurso.
void Motor::actualizar_inactividad(Recurso& r, int nuevo) {
    if (r.inact_libres) {
        const double tiempo = en_ventana(r.inact_desde, ahora) * r.inact_libres;
        r.inactividad += tiempo;
        if (r.esperando_medio) r.inactividad_sin_medio += tiempo;
    }
    r.inact_libres = nuevo;
    r.inact_desde = ahora;
}

// Ingresa en el destino la pieza que ya tenía sitio reservado.
void Motor::aterrizar(int familia, int id, int paso) {
    revisar_vaciado();
    Paso& p = paso_de(familia, paso);
    Recurso& r = recursos[p.recurso];
    if (con_manutencion && r.cola_max >= 0) por_clasificar = true;
    p.en_vuelo.erase(std::find(p.en_vuelo.begin(), p.en_vuelo.end(), id));
    --r.esperando;
    encolar(familia, id, paso, ahora);
}

void Motor::cambiar_ocupados(Flota& f, int cantidad) {
    f.uso += f.ocupados * en_ventana(f.desde, ahora);
    f.desde = ahora;
    f.ocupados += cantidad;
}

void Motor::cambiar_averiados(Flota& f, int cantidad) {
    f.tiempo_averia += f.averiados * en_ventana(f.averiados_desde, ahora);
    f.averiados_desde = ahora;
    f.averiados += cantidad;
}

// Devenga la espera de una cola que aún no reunía su carga.
void Motor::cerrar_agrupacion(Cola& q) {
    if (!hay(q.agrupando_desde)) return;
    q.esperas[AGRUPACION] += en_ventana(q.agrupando_desde, ahora);
    q.agrupando_desde = NADA;
}

void Motor::cerrar_agrupaciones() {
    for (Cola& q : colas) cerrar_agrupacion(q);
}

void Motor::reanudar_agrupacion(Cola& q) {
    if (!hay(q.agrupando_desde) && !q.piezas.empty() && static_cast<int>(q.piezas.size()) < q.carga)
        q.agrupando_desde = ahora;
}

// Acumula hasta ahora las esperas de las colas según lo que les falta.
void Motor::contar_esperas() {
    if (ahora <= contado_hasta) return;
    const double tiempo = en_ventana(contado_hasta, ahora);
    for (const auto& [cola, falta] : esperas_en_curso) colas[cola].esperas[falta] += tiempo;
    contado_hasta = ahora;
}

// Lista las colas que pueden despachar, su carga y lo que les falta para salir. En vaciado
// cuenta cualquiera con piezas; antes, solo las que reúnen una carga completa.
void Motor::clasificar() {
    situaciones.clear();
    for (size_t i = 0; i < colas.size(); ++i) {
        const Cola& q = colas[i];
        if (familias_completas ? q.piezas.empty() : !q.lista) continue;
        const int carga = carga_lista(q);
        int falta = AGRUPACION;
        if (carga) {
            const Flota& f = flotas[q.flota];
            const bool sin_medio = f.disponibles() == 0;
            const bool sin_destino = !destino_admite(q, carga);
            falta = sin_medio ? (sin_destino ? SIN_NADA : SIN_MEDIO)
                              : (sin_destino ? SIN_DESTINO : NINGUNA);
        }
        situaciones.push_back({static_cast<int>(i), carga, falta});
    }
}

// Cierra las esperas anteriores y deja cada cola acumulando lo que le falta.
void Motor::fijar_esperas() {
    contar_esperas();
    if (registrar_eventos) {
        // Cierre y apertura en el mismo instante al cambiar la restricción.
        for (const auto& [i, anterior] : esperas_en_curso) {
            Cola& q = colas[i];
            const auto actual = std::find_if(situaciones.begin(), situaciones.end(),
                                             [i](const Situacion& s) { return s.cola == i; });
            if (actual != situaciones.end() && actual->falta == anterior) continue;
            if (ahora > q.desde_motivo) causas(q.desde_motivo, ahora, i, anterior, -1);
            q.motivo_trazado = NINGUNA;
        }
        for (const Situacion& s : situaciones) {
            Cola& q = colas[s.cola];
            if (s.falta != q.motivo_trazado) {
                q.motivo_trazado = s.falta;
                q.desde_motivo = ahora;
            }
        }
    }
    esperas_en_curso.clear();
    std::fill(sin_medio_buf.begin(), sin_medio_buf.end(), false);
    for (const Situacion& s : situaciones) {
        if (s.falta != NINGUNA) esperas_en_curso.emplace_back(s.cola, s.falta);
        const int recurso = colas[s.cola].recurso;  // La cadena final no alimenta ninguna máquina.
        if (s.falta == SIN_MEDIO && recurso >= 0) sin_medio_buf[recurso] = true;
    }
    for (size_t i = 0; i < recursos.size(); ++i) {
        Recurso& r = recursos[i];
        if (r.esperando_medio == static_cast<bool>(sin_medio_buf[i])) continue;
        actualizar_inactividad(r, r.inact_libres);
        r.esperando_medio = sin_medio_buf[i];
    }
}

// Indica si la familia ya admitió todas las piezas de la etapa de calendario. Mientras no lo
// esté quedan piezas aguas arriba y ninguna carga parcial es la última.
bool Motor::admision_completa(const Familia& f) const {
    const int objetivo = en_pausa ? f.total_pre_pausa : static_cast<int>(f.llegadas.size());
    return objetivo > 0 && objetivo <= static_cast<int>(f.piezas.size());
}

// Indica si quedan piezas de la familia aguas arriba del tramo ``indice`` hacia ``paso``.
bool Motor::hay_piezas_antes(int familia, int paso, int indice) const {
    const Familia& f = familias[familia];
    if (!f.completa || !f.cuarentena.empty()) return true;
    // Las retenidas aún tienen que salir de la última máquina hacia el almacén.
    if (paso == f.pasos && !f.retenidas.empty()) return true;
    for (int p = 0; p < paso; ++p)
        if (f.ruta[p].lotes || !f.ruta[p].en_vuelo.empty()) return true;
    for (const Cola& q : colas)
        if (q.familia == familia && (q.paso < paso || (q.paso == paso && q.indice < indice)) &&
            (!q.piezas.empty() || q.en_viaje))
            return true;
    return false;
}

// Espera al final del evento para no dividir una transferencia de varias piezas.
void Motor::cerrar_lotes_parciales() {
    for (size_t f = 0; f < familias.size(); ++f)
        for (int paso = 0; paso < familias[f].pasos; ++paso) {
            Paso& p = familias[f].ruta[paso];
            const int familia = static_cast<int>(f);
            if (p.formando.empty() || !p.en_vuelo.empty() ||
                hay_piezas_antes(familia, paso, std::numeric_limits<int>::max()))
                continue;
            cerrar_lote(familia, paso);
        }
}

// Indica si la primera pieza agotó la espera admitida.
bool Motor::espera_vencida(const Cola& q) const {
    return !q.piezas.empty() && hay(q.espera_max) && ahora >= q.piezas.front().desde + q.espera_max;
}

// Deja salir la carga incompleta cuya primera pieza agotó la espera admitida.
void Motor::vencer_espera(Cola& q) {
    if (!espera_vencida(q)) return;
    cerrar_agrupacion(q);
    q.lista = true;
    por_clasificar = true;
}

// Piezas del próximo viaje: carga completa, espera agotada o última fracción de la familia.
int Motor::carga_lista(const Cola& q) const {
    const int n = static_cast<int>(q.piezas.size());
    if (n >= q.carga) return q.carga;
    if (espera_vencida(q)) return n;
    return n && ultima_carga_parcial && !hay_piezas_antes(q.familia, q.paso, q.indice) ? n : 0;
}

bool Motor::cabe_en_nodo(int nodo, int cantidad) const {
    const Nodo& n = nodos[nodo];
    return n.capacidad < 0 || n.reservado + cantidad <= n.capacidad;
}

// Indica si la cola acotada del recurso admite la carga más las que ya viajan. Si trabaja por
// campañas, cada paso tiene su propia cola.
bool Motor::admite_recurso(int familia, int paso, int cantidad) const {
    const Paso& p = familias[familia].ruta[paso];
    const Recurso& r = recursos[p.recurso];
    if (r.cola_max < 0) return true;
    const Amarre& a = r.amarres[p.amarre];
    const int esperando = r.campana >= 0 ? a.esperando : r.esperando;
    return cantidad <= r.cola_max - esperando - a.en_vuelo;
}

// Indica si el paso admite más piezas sin pasar de su tope. Cuenta las que viajan en el tramo
// final hacia él y las que esperan al vehículo junto a su salida.
bool Motor::respeta_tope(int familia, int paso, int cantidad) const {
    const vector<Paso>& ruta = familias[familia].ruta;
    const Paso& p = ruta[paso];
    if (p.cola < 0) return true;
    int c = p.cola;
    while (!colas[c].final) ++c;
    const Cola& entrada = colas[c];
    if (entrada.tope_en_paso < 0) return true;
    const int salida = ruta[paso + 1].cola;
    const int en_paso = entrada.en_viaje + p.entradas - p.salidas +
                        (salida < 0 ? 0 : static_cast<int>(colas[salida].piezas.size()));
    return en_paso + cantidad <= entrada.tope_en_paso;
}

bool Motor::destino_admite(const Cola& q, int cantidad) const {
    return (!q.final || respeta_tope(q.familia, q.paso, cantidad)) &&
           cabe_en_nodo(q.destino, cantidad) &&
           (!q.final || q.recurso < 0 || admite_recurso(q.familia, q.paso, cantidad));
}

// Comprueba el nodo de salida y, en un tramo directo, la cola de destino.
bool Motor::salida_admite(const Cola& q, int cantidad) const {
    if (!cabe_en_nodo(q.origen, cantidad)) return false;
    if (!q.final || q.recurso < 0 || recursos[q.recurso].cola_max < 0) return true;
    const int carga = carga_lista(q);
    return !carga || admite_recurso(q.familia, q.paso, carga);
}

void Motor::reservar(int nodo, int cantidad) {
    Nodo& n = nodos[nodo];
    if (n.capacidad >= 0) {
        por_clasificar = true;
        n.reservado += cantidad;
        n.pico_reservado = std::max(n.pico_reservado, n.reservado);
    }
    if (n.medido) {
        n.ocupacion_medida += cantidad;
        n.pico_medido = std::max({n.pico_medido, n.ocupacion_medida, 0});
    }
}

void Motor::entregar(int nodo, int cantidad) {
    Nodo& n = nodos[nodo];
    if (n.capacidad < 0) return;
    n.entregado += cantidad;
    n.pico_entregado = std::max(n.pico_entregado, n.entregado);
}

void Motor::liberar(int nodo, int cantidad) {
    Nodo& n = nodos[nodo];
    if (n.capacidad >= 0) {
        por_clasificar = true;
        n.reservado -= cantidad;
        n.entregado -= cantidad;
    }
    if (n.medido) n.ocupacion_medida -= cantidad;
}

void Motor::encolar_tramo(int cola, int id) {
    Cola& q = colas[cola];
    const int antes = en_espera(q.registro);
    const bool completa = static_cast<int>(q.piezas.size()) + 1 == q.carga;
    if (completa || familias_completas)
        por_clasificar = true;
    else if (q.piezas.empty())
        q.agrupando_desde = ahora;
    q.piezas.push_back({id, ahora});
    if (hay(q.espera_max))
        programar_hito(ahora + q.espera_max, FIN, Accion::VENCER_ESPERA, 0, cola);
    if (completa) {
        cerrar_agrupacion(q);
        q.lista = true;
    }
    q.pico = std::max(q.pico, static_cast<int>(q.piezas.size()));
    anotar_cola(q.registro, antes);
}

// Carga las primeras piezas de la cola en un viaje, reutilizando uno acabado si lo hay.
int Motor::abrir_viaje(int cola, int carga) {
    int viaje;
    if (viajes_libres.empty()) {
        viaje = static_cast<int>(viajes.size());
        viajes.emplace_back();
    } else {
        viaje = viajes_libres.back();
        viajes_libres.pop_back();
    }
    Viaje& v = viajes[viaje];
    v.cola = cola;
    v.cargado = true;
    v.hitos = 0;
    v.ids.clear();
    deque<EnLote>& piezas = colas[cola].piezas;
    for (int i = 0; i < carga; ++i) {
        if (registrar_eventos && piezas.front().desde < ahora)
            esperas_transporte(cola, piezas.front().id, piezas.front().desde, ahora);
        v.ids.push_back(piezas.front().id);
        piezas.pop_front();
    }
    return viaje;
}

// Duración de la recarga de oportunidad, al acumular el grupo su umbral de trabajo, o cero.
double Motor::recargar(Flota& f, double trabajo) {
    if (!hay(f.umbral_recarga)) return 0.0;
    f.trabajo_desde_recarga += trabajo;
    if (f.trabajo_desde_recarga < f.umbral_recarga) return 0.0;
    f.trabajo_desde_recarga -= f.umbral_recarga;
    ++f.recargas;
    f.tiempo_recarga += duracion_recarga;
    return duracion_recarga;
}

// Reserva destino y medio, y programa recogida, entrega y retorno vacío del viaje.
void Motor::despachar(int cola, int carga, int vehiculo) {
    Cola& q = colas[cola];
    const int antes = en_espera(q.registro);
    por_clasificar = true;
    const int viaje = abrir_viaje(cola, carga);
    // Lo que queda puede haber agotado su espera mientras faltaba medio o destino.
    q.lista = static_cast<int>(q.piezas.size()) >= q.carga || espera_vencida(q);
    if (q.piezas.empty())
        cerrar_agrupacion(q);
    else if (!familias_completas && !q.lista)
        reanudar_agrupacion(q);
    q.en_viaje += carga;
    reservar(q.destino, carga);
    if (q.final && q.recurso >= 0)
        recursos[q.recurso].amarres[paso_de(q.familia, q.paso).amarre].en_vuelo += carga;
    Flota& f = flotas[q.flota];
    Viaje& v = viajes[viaje];
    cambiar_ocupados(f, 1);
    if (ventana_inicio <= ahora && ahora < ventana_fin) ++q.viajes;
    auto anotar_mision = [&](double recogida, double entrega, double retorno, double libre) {
        if (!registrar_eventos) return;
        misiones(cola, f.con_posicion ? vehiculo : -1, ahora, recogida, entrega, retorno, libre);
        misiones.lista(v.ids);
    };
    if (!f.con_posicion) {
        v.trabajo_vehiculo = q.recogida + q.ida + q.deposito + q.retorno;
        const double recarga = recargar(f, v.trabajo_vehiculo);
        const double recogida = ahora + q.recogida;
        const double llegada = recogida + q.ida + q.deposito;
        const double fin_mision = llegada + q.retorno;
        f.tiempo_cargado += en_ventana(ahora, llegada);
        f.tiempo_aproximacion_vacia += en_ventana(llegada, fin_mision);
        programar_viaje(recogida, FIN, Accion::RECOGER, viaje);
        programar_viaje(llegada, FIN, Accion::ENTREGAR, viaje);
        anotar_mision(recogida, llegada, fin_mision, fin_mision + recarga);
        programar_viaje(fin_mision + recarga, FIN, Accion::RETORNAR, viaje);
        anotar_cola(q.registro, antes);
        return;
    }
    Vehiculo& veh = f.vehiculos[vehiculo];
    veh.ocupado = true;
    --f.libres_pos;
    ++f.en_mision;
    const double t_aprox = f.t_vacio[veh.nodo][q.nodo_origen_fis];
    if (ventana_inicio <= ahora && ahora < ventana_fin && t_aprox > 0.0)
        ++f.conteo_vacio[static_cast<size_t>(veh.nodo) * n_nodos_fisicos + q.nodo_origen_fis];
    ++q.viajes_totales;
    const bool hace_vacio = q.pila_vacios > 0 && (q.viajes_totales % q.pila_vacios == 0);
    const double t_dev = hace_vacio ? q.devolucion_vacio : 0.0;
    const int nodo_final = hace_vacio ? q.nodo_fin_vacio_fis : q.nodo_destino_fis;
    const double recogida = ahora + t_aprox + q.recogida;
    const double llegada = recogida + q.ida + q.deposito;
    const double fin_mision = llegada + t_dev;
    f.tiempo_aproximacion_vacia += en_ventana(ahora, ahora + t_aprox);
    f.tiempo_cargado += en_ventana(ahora + t_aprox, llegada);
    f.tiempo_devolucion_vacio += en_ventana(llegada, fin_mision);
    v.vehiculo = vehiculo;
    v.nodo_final_fis = nodo_final;
    v.trabajo_vehiculo = t_aprox + q.recogida + q.ida + q.deposito + t_dev;
    programar_viaje(recogida, FIN, Accion::RECOGER, viaje);
    programar_viaje(llegada, FIN, Accion::ENTREGAR, viaje);
    anotar_mision(recogida, llegada, fin_mision, fin_mision);
    programar_viaje(fin_mision, FIN, Accion::RETORNAR, viaje);
    anotar_cola(q.registro, antes);
}

void Motor::programar_viaje(double instante, Clase clase, Accion accion, int viaje) {
    Viaje& v = viajes[viaje];
    ++v.hitos;
    const Cola& q = colas[v.cola];
    programar(instante, clase, q.familia, v.ids.front(), q.paso, accion, viaje);
}

void Motor::soltar_viaje(int viaje) {
    if (--viajes[viaje].hitos == 0) viajes_libres.push_back(viaje);
}

void Motor::recoger(Viaje& v) {
    --v.hitos;  // Siempre le sigue la entrega.
    liberar(colas[v.cola].origen, static_cast<int>(v.ids.size()));
}

void Motor::entregar_viaje(int viaje) {
    const Viaje& v = viajes[viaje];
    const Cola& q = colas[v.cola];
    entregar(q.destino, static_cast<int>(v.ids.size()));
    if (!q.espera_destino) {
        dejar_listo(viaje);
        return;
    }
    programar_viaje(ahora + q.espera_destino, LLEGADA, Accion::DEJAR_LISTO, viaje);
    soltar_viaje(viaje);
}

// Completa la llegada de la carga al siguiente tramo, al recurso destino o al final de la ruta.
void Motor::dejar_listo(int viaje) {
    Viaje& v = viajes[viaje];
    Cola& q = colas[v.cola];
    const int n = static_cast<int>(v.ids.size());
    por_clasificar = true;
    v.cargado = false;
    q.en_viaje -= n;
    if (q.final && q.recurso < 0) {
        liberar(q.destino, n);
        for (int id : v.ids) finalizar(familias[q.familia], id);
    } else if (q.final) {
        Recurso& r = recursos[q.recurso];
        Paso& p = paso_de(q.familia, q.paso);
        r.amarres[p.amarre].en_vuelo -= n;
        for (int id : v.ids) {
            // La capacidad reservada se libera al comenzar el proceso.
            familias[q.familia].piezas[id].nodo_entrada = q.destino;
            ++p.entradas;
            encolar(q.familia, id, q.paso, ahora);
            r.pico_cola = std::max(r.pico_cola, r.esperando);
        }
        if (hay(q.espera_max) && n < q.carga && !p.formando.empty()) cerrar_lote(q.familia, q.paso);
    } else {
        for (int id : v.ids) encolar_tramo(v.cola + 1, id);
    }
    soltar_viaje(viaje);
}

void Motor::retornar(int viaje) {
    Viaje& v = viajes[viaje];
    const int flota_id = colas[v.cola].flota;
    Flota& f = flotas[flota_id];
    const bool averia = gastar_vehiculo(f, v.trabajo_vehiculo);
    if (!f.con_posicion) {
        por_clasificar = true;
        cambiar_ocupados(f, -1);
        soltar_viaje(viaje);
        if (averia) reparar_vehiculo(flota_id);
        return;
    }
    const int vid = v.vehiculo;
    Vehiculo& veh = f.vehiculos[vid];
    veh.nodo = v.nodo_final_fis;
    veh.ocupado = false;
    if (veh.disponible()) ++f.libres_pos;
    --f.en_mision;
    veh.trabajo_recarga += v.trabajo_vehiculo;
    soltar_viaje(viaje);
    if (veh.averia_pendiente > 0.0) {
        const double dur = veh.averia_pendiente;
        veh.averia_pendiente = 0.0;
        cambiar_ocupados(f, -1);
        iniciar_averia_vehiculo(flota_id, vid, dur);
        return;
    }
    if (averia) {
        cambiar_ocupados(f, -1);
        reparar_vehiculo(flota_id, vid);
        return;
    }
    if (hay(f.umbral_recarga) && veh.trabajo_recarga >= f.umbral_recarga) {
        veh.trabajo_recarga -= f.umbral_recarga;
        if (veh.disponible()) --f.libres_pos;
        veh.en_recarga = true;
        veh.espera_cargador_desde = ahora;
        if (f.cargadores >= 0 && f.en_recarga_actual >= f.cargadores)
            f.cola_cargador.push_back(vid);
        else
            iniciar_recarga_vehiculo(flota_id, vid);
        return;
    }
    por_clasificar = true;
    cambiar_ocupados(f, -1);
}

void Motor::iniciar_recarga_vehiculo(int flota_id, int vid) {
    Flota& f = flotas[flota_id];
    f.espera_cargador += en_ventana(f.vehiculos[vid].espera_cargador_desde, ahora);
    ++f.en_recarga_actual;
    f.pico_recargas_simultaneas = std::max(f.pico_recargas_simultaneas, f.en_recarga_actual);
    ++f.recargas;
    f.tiempo_recarga += en_ventana(ahora, ahora + duracion_recarga);
    programar_hito(ahora + duracion_recarga, FIN, Accion::TERMINAR_RECARGA_VEHICULO, vid, flota_id,
                   vid);
}

void Motor::terminar_recarga_vehiculo(int flota_id, int vid) {
    Flota& f = flotas[flota_id];
    Vehiculo& veh = f.vehiculos[vid];
    veh.en_recarga = false;
    if (veh.disponible()) ++f.libres_pos;
    --f.en_recarga_actual;
    if (!f.cola_cargador.empty()) {
        const int siguiente = f.cola_cargador.front();
        f.cola_cargador.pop_front();
        iniciar_recarga_vehiculo(flota_id, siguiente);
    }
    cambiar_ocupados(f, -1);
    if (veh.averia_pendiente > 0.0) {
        const double dur = veh.averia_pendiente;
        veh.averia_pendiente = 0.0;
        iniciar_averia_vehiculo(flota_id, vid, dur);
        return;
    }
    por_clasificar = true;
}

void Motor::programar_averias_flota() {
    for (size_t i = 0; i < averias_flota.size(); ++i) {
        const AveriaFlota& af = averias_flota[i];
        if (af.inicio < horizonte)
            programar_hito(af.inicio, CIERRE, Accion::AVERIAR_VEHICULO, static_cast<int>(i),
                           af.flota, af.vehiculo, 0, af.duracion);
    }
}

void Motor::averiar_vehiculo(int flota_id, int vid, double duracion) {
    Vehiculo& veh = flotas[flota_id].vehiculos[vid];
    if (veh.disponible())
        iniciar_averia_vehiculo(flota_id, vid, duracion);
    else
        veh.averia_pendiente += duracion;
}

void Motor::iniciar_averia_vehiculo(int flota_id, int vid, double duracion) {
    apartar_vehiculo(flota_id, vid);
    programar_hito(ahora + duracion, APERTURA, Accion::REPONER_VEHICULO, vid, flota_id, vid);
}

// Sin posición los vehículos no se distinguen: solo cuenta cuántos faltan.
void Motor::apartar_vehiculo(int flota_id, int vid) {
    Flota& f = flotas[flota_id];
    if (vid >= 0) {
        if (f.vehiculos[vid].disponible()) --f.libres_pos;
        f.vehiculos[vid].averiado = true;
    }
    cambiar_averiados(f, 1);
    por_clasificar = true;
}

void Motor::reponer_vehiculo(int flota_id, int vid) {
    Flota& f = flotas[flota_id];
    if (vid >= 0) {
        const bool antes = f.vehiculos[vid].disponible();
        f.vehiculos[vid].averiado = false;
        if (!antes && f.vehiculos[vid].disponible()) ++f.libres_pos;
    }
    cambiar_averiados(f, -1);
    por_clasificar = true;
}

// Descuenta una misión del tiempo hasta la próxima avería de la flota e indica si lo agota. Con una
// ley exponencial da igual contar las horas de cada vehículo o las de todos juntos.
bool Motor::gastar_vehiculo(Flota& f, double trabajo) {
    if (!hay(f.sorteo.ttf_restante)) return false;
    f.sorteo.ttf_restante -= trabajo;
    return f.sorteo.ttf_restante <= 0.0;
}

// El vehículo se avería al acabar la misión, con la carga ya entregada.
void Motor::reparar_vehiculo(int flota_id, int vid) {
    Flota& f = flotas[flota_id];
    TipoAveria& tipo = f.ley.tipos[f.sorteo.tipo_siguiente];
    const int obra = abrir_obra(&tipo, f.sorteo.reparacion_siguiente);
    ++f.sorteo.fallos;
    ++tipo.averias;
    f.sorteo.ttf_restante = NADA;
    sortear_fallo(f.ley, f.sorteo, f.sorteo.ttf_restante);
    apartar_vehiculo(flota_id, vid);
    Obra& o = obras[obra];
    o.flota = flota_id;
    o.vehiculo = vid;
    sustituir_vehiculo(o);
    if (o.trabajo > 0.0) {
        if (con_cobertura) o.especialidad = sortear_especialidad(&tipo);
        pedir_trabajo(obra);
    } else {
        seguir_obra(obra);  // Se rearma sin técnico.
    }
}

// Entra un vehículo de reserva, si lo hay y llega antes de lo previsto para la reparación.
void Motor::sustituir_vehiculo(Obra& o) {
    Flota& f = flotas[o.flota];
    if (o.aparte || !f.reservas || o.fin_previsto - ahora <= f.cambio_reserva) return;
    --f.reservas;
    o.aparte = true;
    programar_hito(ahora + f.cambio_reserva, APERTURA, Accion::REPONER_VEHICULO, o.vehiculo,
                   o.flota, o.vehiculo);
}

// El vehículo reparado vuelve a su puesto o, si lo cubría la reserva, pasa a serlo él.
void Motor::terminar_obra_vehiculo(const Obra& o) {
    if (!o.aparte) {
        reponer_vehiculo(o.flota, o.vehiculo);
        return;
    }
    ++flotas[o.flota].reservas;
    for (Obra& otra : obras)
        if (otra.flota == o.flota) sustituir_vehiculo(otra);
}

// Descarga máquinas bloqueadas y despacha cargas hasta que ninguna pueda salir.
void Motor::despachar_cargas() {
    while (por_clasificar) {
        por_clasificar = false;
        if (familias_completas) cerrar_lotes_parciales();
        descargar_bloqueadas();
        clasificar();
        auto turno = [&](const Situacion& s) {
            const Cola& q = colas[s.cola];
            return std::tuple(q.piezas[s.carga - 1].desde, familias[q.familia].rango_nombre, q.paso,
                              q.indice);
        };
        // Flotas sin posición conservan bit a bit la regla de carga más antigua.
        const Situacion* elegida_fija = nullptr;
        for (const Situacion& s : situaciones) {
            if (s.falta != NINGUNA || flotas[colas[s.cola].flota].con_posicion) continue;
            if (!elegida_fija || turno(s) < turno(*elegida_fija)) elegida_fija = &s;
        }
        if (elegida_fija) {
            despachar(elegida_fija->cola, elegida_fija->carga);
            continue;
        }
        // Flotas con posición: empareja carga y vehículo libre por aproximación más corta, con
        // salvaguarda de antigüedad máxima para evitar inanición.
        const Situacion* elegida_pos = nullptr;
        int mejor_vehiculo = -1;
        bool mejor_urgente = false;
        double mejor_aprox = INFINITO;
        for (const Situacion& s : situaciones) {
            if (s.falta != NINGUNA) continue;
            const Cola& q = colas[s.cola];
            const Flota& f = flotas[q.flota];
            if (!f.con_posicion) continue;
            int cand_veh = -1;
            double cand_aprox = INFINITO;
            for (int vid = 0; vid < f.medios; ++vid) {
                const Vehiculo& veh = f.vehiculos[vid];
                if (!veh.disponible()) continue;
                const double aprox = f.t_vacio[veh.nodo][q.nodo_origen_fis];
                if (cand_veh < 0 || aprox < cand_aprox) {
                    cand_veh = vid;
                    cand_aprox = aprox;
                }
            }
            if (cand_veh < 0) continue;
            const double edad = ahora - q.piezas[s.carga - 1].desde;
            const bool urgente = hay(espera_max_despacho) && edad >= espera_max_despacho;
            bool mejora = !elegida_pos;
            if (!mejora) {
                if (urgente != mejor_urgente)
                    mejora = urgente;
                else if (urgente)
                    mejora = std::tuple(turno(s), cand_aprox, cand_veh) <
                             std::tuple(turno(*elegida_pos), mejor_aprox, mejor_vehiculo);
                else
                    mejora = std::tuple(cand_aprox, turno(s), cand_veh) <
                             std::tuple(mejor_aprox, turno(*elegida_pos), mejor_vehiculo);
            }
            if (mejora) {
                elegida_pos = &s;
                mejor_vehiculo = cand_veh;
                mejor_urgente = urgente;
                mejor_aprox = cand_aprox;
            }
        }
        if (elegida_pos)
            despachar(elegida_pos->cola, elegida_pos->carga, mejor_vehiculo);
        else if (!por_clasificar)
            fijar_esperas();
    }
}

void Motor::bloqueo_salida(Unidad& u, const Cola& q) {
    if (!registrar_eventos) return;
    // Si cabe en el origen, salida_admite solo puede fallar en la cola del recurso.
    const Motivo motivo =
        cabe_en_nodo(q.origen, static_cast<int>(u.piezas.size())) ? COLA_LLENA : SALIDA_LLENA;
    if (motivo == u.motivo_bloqueo) return;
    if (ahora > u.desde_motivo) causas(u.desde_motivo, ahora, u.id, u.motivo_bloqueo, u.requerido);
    u.desde_motivo = ahora;
    u.motivo_bloqueo = motivo;
    u.requerido = motivo == COLA_LLENA ? q.recurso : q.origen;
}

void Motor::descargar_bloqueadas() {
    if (bloqueos_salida.empty()) return;
    const vector<int> bloqueadas = bloqueos_salida;
    for (int id : bloqueadas) {
        Unidad& u = unidades[id];
        const Cola& q = colas[paso_de(u.familia, u.paso + 1).cola];
        if (!salida_admite(q, static_cast<int>(u.piezas.size())) &&
            !puede_ceder(nodos[q.origen], u)) {
            bloqueo_salida(u, q);
            continue;
        }
        recursos[u.recurso].bloqueo_ventana += en_ventana(u.bloqueo_desde, ahora);
        std::erase(bloqueos_salida, id);
        desbloquear(u);
    }
}

// Piezas que cuenta un registro horario, o cero si no hay registro.
int Motor::en_espera(int registro) const {
    if (registro < 0) return 0;
    const RegistroCola& r = registros[registro];
    return static_cast<int>(colas[r.cola].piezas.size()) +
           (r.maquina >= 0 ? recursos[r.maquina].esperando : 0);
}

// Anota el máximo de la hora en curso. ``antes`` cubre también las horas sin cambios.
void Motor::anotar_cola(int registro, int antes) {
    if (registro < 0) return;
    RegistroCola& r = registros[registro];
    const int hora = cociente(ahora, 3600.0);
    if (r.primera_hora < 0) r.primera_hora = hora;
    while (r.primera_hora + static_cast<int>(r.horas.size()) < hora) r.horas.push_back(antes);
    if (r.primera_hora + static_cast<int>(r.horas.size()) == hora) r.horas.push_back(0);
    double& maximo = r.horas.back();
    maximo =
        std::max({maximo, static_cast<double>(antes), static_cast<double>(en_espera(registro))});
}

}  // namespace simulador
