// Manutención por cargas completas, con reservas de capacidad y retorno vacío.
//
// El retorno representa un circuito hasta el origen; no se modela el traslado de un medio
// entre orígenes distintos. Las esperas de las colas se devengan de forma perezosa: lo que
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
            const bool sin_medio = f.medios >= 0 && f.ocupados >= f.medios;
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
    esperas_en_curso.clear();
    vector<char> sin_medio(recursos.size(), false);
    for (const Situacion& s : situaciones) {
        if (s.falta != NINGUNA) esperas_en_curso.emplace_back(s.cola, s.falta);
        const int recurso = colas[s.cola].recurso;  // La cadena final no alimenta ninguna máquina.
        if (s.falta == SIN_MEDIO && recurso >= 0) sin_medio[recurso] = true;
    }
    for (size_t i = 0; i < recursos.size(); ++i) {
        Recurso& r = recursos[i];
        if (r.esperando_medio == static_cast<bool>(sin_medio[i])) continue;
        actualizar_inactividad(r, r.inact_libres);
        r.esperando_medio = sin_medio[i];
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

// Indica si el paso admite más piezas sin pasar de su tope. Cuenta las que viajan hacia él y las
// que esperan al vehículo junto a su salida.
bool Motor::respeta_tope(int familia, int paso, int cantidad) const {
    const vector<Paso>& ruta = familias[familia].ruta;
    const Paso& p = ruta[paso];
    if (p.cola < 0 || colas[p.cola].tope_en_paso < 0) return true;
    const Cola& entrada = colas[p.cola];
    const int salida = ruta[paso + 1].cola;
    const int en_paso = entrada.en_viaje + p.entradas - p.salidas +
                        (salida < 0 ? 0 : static_cast<int>(colas[salida].piezas.size()));
    return en_paso + cantidad <= entrada.tope_en_paso;
}

bool Motor::destino_admite(const Cola& q, int cantidad) const {
    return respeta_tope(q.familia, q.paso, cantidad) && cabe_en_nodo(q.destino, cantidad) &&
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
void Motor::despachar(int cola, int carga) {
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
    cambiar_ocupados(f, 1);
    if (ventana_inicio <= ahora && ahora < ventana_fin) ++q.viajes;
    const double recarga = recargar(f, q.recogida + q.ida + q.deposito + q.retorno);
    const double recogida = ahora + q.recogida;
    const double llegada = recogida + q.ida + q.deposito;
    programar_viaje(recogida, FIN, Accion::RECOGER, viaje);
    programar_viaje(llegada, FIN, Accion::ENTREGAR, viaje);
    programar_viaje(llegada + q.retorno + recarga, FIN, Accion::RETORNAR, viaje);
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
    por_clasificar = true;
    cambiar_ocupados(flotas[colas[viajes[viaje].cola].flota], -1);
    soltar_viaje(viaje);
}

// Descarga máquinas bloqueadas y despacha cargas hasta que ninguna pueda salir.
void Motor::despachar_cargas() {
    while (por_clasificar) {
        por_clasificar = false;
        if (familias_completas) cerrar_lotes_parciales();
        descargar_bloqueadas();
        clasificar();
        // Sale antes la carga cuya última pieza lleva más tiempo en cola.
        const Situacion* elegida = nullptr;
        auto turno = [&](const Situacion& s) {
            const Cola& q = colas[s.cola];
            return std::tuple(q.piezas[s.carga - 1].desde, familias[q.familia].rango_nombre, q.paso,
                              q.indice);
        };
        for (const Situacion& s : situaciones)
            if (s.falta == NINGUNA && (!elegida || turno(s) < turno(*elegida))) elegida = &s;
        if (elegida)
            despachar(elegida->cola, elegida->carga);
        else if (!por_clasificar)
            fijar_esperas();
    }
}

void Motor::descargar_bloqueadas() {
    const vector<int> bloqueadas = bloqueos_salida;
    for (int id : bloqueadas) {
        Unidad& u = unidades[id];
        const Cola& q = colas[paso_de(u.familia, u.paso + 1).cola];
        if (!salida_admite(q, static_cast<int>(u.piezas.size()))) continue;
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
