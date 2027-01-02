// Bucle de eventos, colas, lotes, preparaciones y bloqueos.
#include <algorithm>
#include <ranges>
#include <stdexcept>

#include "motor.hpp"

namespace simulador {

namespace {
inline bool antes(const Evento& a, const Evento& b) {
    if (a.instante != b.instante) return a.instante < b.instante;
    if (a.clase != b.clase) return a.clase < b.clase;
    if (a.p1 != b.p1) return a.p1 < b.p1;
    if (a.p2 != b.p2) return a.p2 < b.p2;
    if (a.p3 != b.p3) return a.p3 < b.p3;
    return a.secuencia < b.secuencia;
}

inline void heap_push(vector<Evento>& h, Evento ev) {
    size_t i = h.size();
    h.push_back(ev);
    while (i > 0) {
        const size_t padre = (i - 1) >> 2;
        if (!antes(ev, h[padre])) break;
        h[i] = h[padre];
        i = padre;
    }
    h[i] = ev;
}

inline Evento heap_pop(vector<Evento>& h) {
    const Evento raiz = h[0];
    const Evento ultimo = h.back();
    h.pop_back();
    const size_t n = h.size();
    if (n > 0) {
        size_t i = 0;
        while (true) {
            const size_t c0 = (i << 2) + 1;
            if (c0 >= n) break;
            size_t mejor = c0;
            const size_t fin = std::min(c0 + 4, n);
            for (size_t c = c0 + 1; c < fin; ++c)
                if (antes(h[c], h[mejor])) mejor = c;
            if (!antes(h[mejor], ultimo)) break;
            h[i] = h[mejor];
            i = mejor;
        }
        h[i] = ultimo;
    }
    return raiz;
}
}  // namespace

void Motor::programar(double instante, Clase clase, int p1, int p2, int p3, Accion accion, int a,
                      int b, int c, double x) {
    if (!std::isfinite(instante)) throw std::invalid_argument("Instante de evento no finito");
    heap_push(eventos, {instante, ++secuencia, x, p1, p2, p3, a, b, c, clase, accion});
}

void Motor::programar_hito(double instante, Clase clase, Accion accion, int indice, int a, int b,
                           int c, double x) {
    programar(instante, clase, -1, -1, indice, accion, a, b, c, x);
}

double Motor::sortear(int flujo) {
    constexpr int BLOQUE = 256;
    if (flujo < 0) throw std::runtime_error("Falta un generador de sorteos");
    Flujo& f = flujos[flujo];
    if (f.usados == f.bloque.size()) {
        f.bloque.resize(BLOQUE);
        bool ok;
        if (mutex_sorteos) {
            std::lock_guard<std::mutex> candado(*mutex_sorteos);
            ok = pedir_sorteos(replica_lote, flujo, f.bloque.data(), BLOQUE);
        } else {
            ok = pedir_sorteos(replica_lote, flujo, f.bloque.data(), BLOQUE);
        }
        if (!ok) throw std::runtime_error("Falló el generador de sorteos");
        f.usados = 0;
    }
    return f.bloque[f.usados++];
}

double Motor::sortear_tiempo(int flujo, const Tiempo& tiempo) {
    if (!hay(tiempo.sigma)) return tiempo.media;
    return exponencial(tiempo.centro + tiempo.sigma * sortear(flujo));
}

void Motor::programar_llegada(int familia, int ordinal) {
    const vector<double>& llegadas = familias[familia].llegadas;
    if (ordinal >= static_cast<int>(llegadas.size()) || llegadas[ordinal] >= horizonte) return;
    programar(llegadas[ordinal], LLEGADA, familia, ordinal, 0, Accion::LLEGAR, familia, ordinal);
}

void Motor::correr() {
    eventos.reserve(1024);
    if (con_turnos) preparar_calendario();
    for (double t : cortes)
        if (t <= horizonte) programar_hito(t, CORTE, Accion::CORTAR);
    if (horizonte < INFINITO) programar_hito(horizonte, HORIZONTE, Accion::ACABAR_HORIZONTE);
    programar_fallos();
    if (con_manutencion) programar_averias_flota();
    for (size_t f = 0; f < familias.size(); ++f) programar_llegada(static_cast<int>(f), 0);
    while (!eventos.empty()) {
        if (++eventos_procesados > limite_eventos)
            throw std::runtime_error("La corrida superó el límite de eventos");
        const Evento e = heap_pop(eventos);
        const double previa = ahora;
        ahora = e.instante;
        const bool vigente = ejecutar(e);
        if (con_manutencion && CORTE < e.clase && e.clase < HORIZONTE)
            activar();
        else if (!vigente)
            ahora = previa;
        if (comprobar) comprobar_conservacion();
    }
    liquidar();
}

// Devuelve falso si una avería o un cambio posterior dejó el evento sin efecto.
bool Motor::ejecutar(const Evento& e) {
    switch (e.accion) {
        case Accion::LLEGAR:
            crear(e.a, e.b);
            programar_llegada(e.a, e.b + 1);
            break;
        case Accion::CORTAR: capturar_corte(ahora); break;
        case Accion::ACABAR_HORIZONTE: eventos.clear(); break;
        case Accion::TERMINAR_PASO:
            if (unidades[e.a].token != e.b) return false;
            terminar(unidades[e.a]);
            break;
        case Accion::TERMINAR_SEGMENTO:
            if (unidades[e.a].token != e.b) return false;
            terminar_segmento(unidades[e.a]);
            break;
        case Accion::FALLAR:
            unidades[e.a].fallo_previsto = false;
            fallar(unidades[e.a], e.x, e.b);
            break;
        case Accion::SONDAR_FALLO: return sondar_fallo(unidades[e.a], e.b);
        case Accion::PARAR:
            if (e.b)
                pedir_preventivo(unidades[e.a], e.x);
            else
                parar(unidades[e.a], e.x);
            break;
        case Accion::TERMINAR_REPARACION: terminar_reparacion(unidades[e.a], e.x); break;
        case Accion::ATERRIZAR: aterrizar(e.a, e.b, e.c); break;
        case Accion::RECOGER: recoger(viajes[e.a]); break;
        case Accion::ENTREGAR: entregar_viaje(e.a); break;
        case Accion::DEJAR_LISTO: dejar_listo(e.a); break;
        case Accion::RETORNAR: retornar(e.a); break;
        case Accion::INICIAR_SOLAPE: iniciar_solape(); break;
        case Accion::EMPEZAR_TURNO: empezar_turno(ahora); break;
        case Accion::ESCALONAR_PAUSAS: escalonar_pausas(e.a, e.b); break;
        case Accion::REVISAR_PAUSA: revisar_pausa(); break;
        case Accion::PEDIR_PREVENTIVO:
            ++bloques_preventivos;
            despachar_mantenedores();
            break;
        case Accion::TERMINAR_PREVENTIVO:
            ++tecnicos_libres[e.a];
            preventivo_ejecutado += duracion_bloque_preventivo;
            despachar_mantenedores();
            break;
        case Accion::PEDIR_TRABAJO: pedir_trabajo(e.a); break;
        case Accion::TERMINAR_TRABAJO: terminar_trabajo(e.a); break;
        case Accion::TERMINAR_OBRA: terminar_obra(e.a); break;
        case Accion::ABRIR: abrir(); break;
        case Accion::VENCER_ESPERA: vencer_espera(colas[e.a]); break;
        case Accion::ENTREGAR_MUESTRAS:
            tecnico_ocupado = false;
            entregar_muestras(e.a);
            break;
        case Accion::CALIBRAR_CMM: ++calibraciones_pendientes; break;
        case Accion::FIN_CORTE_CMM: break;  // activar() vuelve a despachar el laboratorio.
        case Accion::AVERIAR_CMM: averia_cmm_pendiente += averia_cmm_s; break;
        case Accion::REPONER_CMM:
            equipo_ocupado[CMM] = false;
            tecnico_ocupado = false;
            break;
        case Accion::SOLTAR_TECNICO: tecnico_ocupado = false; break;
        case Accion::TERMINAR_ENSAYO: terminar_ensayo(e.a, e.b); break;
        case Accion::SALIR_DE_CUARENTENA: salir_de_cuarentena(e.a); break;
        case Accion::TERMINAR_RECARGA_VEHICULO: terminar_recarga_vehiculo(e.a, e.b); break;
        case Accion::AVERIAR_VEHICULO: averiar_vehiculo(e.a, e.b, e.x); break;
        case Accion::REPONER_VEHICULO: reponer_vehiculo(e.a, e.b); break;
    }
    return true;
}

// Mantiene sincronizados el contador de libres y la inactividad del recurso.
void Motor::fijar_estado(Unidad& u, Estado estado) {
    const Estado anterior = u.estado;
    if (estado == anterior) return;
    u.estado = estado;
    if (anterior == OCUPADA) recursos[u.recurso].ocupado += ahora - u.ocupada_desde;
    if (estado == OCUPADA) u.ocupada_desde = ahora;
    if (anterior == LIBRE || estado == LIBRE) {
        Recurso& r = recursos[u.recurso];
        r.libres += estado == LIBRE ? 1 : -1;
        sincronizar_inactividad(r);
    }
}

void Motor::sincronizar_inactividad(Recurso& r) {
    if (!con_manutencion) return;
    const int nuevo = r.lotes_en_cola == 0 ? r.libres : 0;
    if (nuevo != r.inact_libres) actualizar_inactividad(r, nuevo);
}

// Con manutención el límite de cola lo aplican los viajes, no la descarga de la máquina.
bool Motor::cabe(const Recurso& r) const {
    return con_manutencion || r.cola_max < 0 || r.esperando < r.cola_max ||
           (r.cola_max == 0 && r.esperando == 0 && r.libres > 0);
}

void Motor::crear(int familia, int id) {
    Familia& f = familias[familia];
    ++creadas;
    f.piezas.push_back({ahora});
    if (conservar_operaciones) f.operaciones.emplace_back();
    if (f.ruta[0].cola >= 0) reservar(colas[f.ruta[0].cola].origen, 1);
    entrar(familia, id, 0, ahora);
    if (ultima_carga_parcial && !f.completa && admision_completa(f)) {
        por_clasificar = true;
        cerrar_agrupaciones();
        f.completa = true;
        ++familias_completas;
    }
    f.pico_wip = std::max(f.pico_wip, static_cast<int>(f.piezas.size()) - f.terminadas);
}

// Desvía retornos de calidad, abre auditorías y retiene las salidas pendientes de resultado. Si
// una cadena llega al paso, la pieza ya ocupa plaza en su origen.
void Motor::entrar(int familia, int id, int paso, double desde) {
    Familia& f = familias[familia];
    Paso& p = f.ruta[paso];
    const EnLote pieza{id, desde};
    const int retorno = retorno_de_calidad(familia, paso, &pieza, 1, false);
    if (retorno >= 0) {
        if (p.cola >= 0) {
            liberar(colas[p.cola].origen, 1);
            if (paso > 0) avisar_sitio(f.ruta[paso - 1]);
        }
        poner_en_cuarentena(retorno, {id});
        return;
    }
    auditar(familia, id, paso);
    if (paso == f.pasos) {
        f.fines_proceso.push_back(ahora);
        if (f.piezas[id].auditorias > 0) {
            f.piezas[id].inicio_retencion = ahora;
            f.retenidas.insert(id);
            f.pico_retencion = std::max(f.pico_retencion, static_cast<int>(f.retenidas.size()));
            return;
        }
        ++f.liberadas_directas;
        salir(familia, id);
    } else if (p.cola >= 0) {
        encolar_tramo(p.cola, id);
    } else {
        ++p.entradas;
        entrar_en_maquina(familia, id, paso, desde);
        Recurso& r = recursos[p.recurso];
        r.pico_cola = std::max(r.pico_cola, r.esperando);
    }
}

// Clasifica una pieza liberada y la entrega a la cadena final, si la hay.
void Motor::salir(int familia, int id) {
    Familia& f = familias[familia];
    clasificar_salida(familia, id);
    const int cola = f.ruta[f.pasos].cola;
    if (cola >= 0)
        encolar_tramo(cola, id);
    else
        finalizar(f, id);
}

void Motor::finalizar(Familia& f, int id) {
    f.piezas[id].fin = ahora;
    ++f.terminadas;
    ++terminadas;
}

// Encola la pieza ante la máquina, tras el traslado simple si el paso lo tiene.
void Motor::entrar_en_maquina(int familia, int id, int paso, double desde) {
    Paso& p = paso_de(familia, paso);
    Recurso& r = recursos[p.recurso];
    if (con_manutencion && r.cola_max >= 0) por_clasificar = true;
    if (paso > 0 && p.traslado > 0) {
        p.en_vuelo.push_back(id);
        ++r.esperando;
        programar(ahora + p.traslado, LLEGADA, familia, id, paso, Accion::ATERRIZAR, familia, id,
                  paso);
        return;
    }
    if (!cabe(r))
        throw std::runtime_error("Entrada sin hueco: el bloqueo tiene que retener la unidad");
    encolar(familia, id, paso, desde);
}

// Forma un lote con piezas admitidas o con plaza reservada en transporte.
void Motor::encolar(int familia, int id, int paso, double desde) {
    Paso& p = paso_de(familia, paso);
    const int antes = en_espera(p.registro_maquina);
    recursos[p.recurso].sumar_espera(p.amarre, 1);
    if (p.piezas_ciclo == 1) {
        encolar_lote(familia, paso, {{id, desde}});
    } else {
        if (p.formando.empty()) ++p.lotes;
        p.formando.push_back({id, desde});
        if (static_cast<int>(p.formando.size()) == p.piezas_ciclo) cerrar_lote(familia, paso);
    }
    anotar_cola(p.registro_maquina, antes);
}

// Pone en cola el lote en formación, aunque esté incompleto.
void Motor::cerrar_lote(int familia, int paso) {
    Paso& p = paso_de(familia, paso);
    --p.lotes;
    encolar_lote(familia, paso, std::exchange(p.formando, {}));
}

void Motor::encolar_lote(int familia, int paso, vector<EnLote> piezas) {
    Paso& p = paso_de(familia, paso);
    for (const EnLote& e : piezas)
        if (e.desde != ahora) familias[familia].piezas[e.id].formacion += ahora - e.desde;
    Recurso& r = recursos[p.recurso];
    r.amarres[p.amarre].lotes.push_back({familia, paso, std::move(piezas)});
    ++p.lotes;
    if (++r.lotes_en_cola == 1) sincronizar_inactividad(r);
    if (r.libres) arrancar(p.recurso);
}

void Motor::arrancar(int recurso) {
    Recurso& r = recursos[recurso];
    vector<int> antes;
    if (!r.registros.empty()) {
        antes.reserve(r.registros.size());
        for (int i : r.registros) antes.push_back(en_espera(i));
    }
    while (r.lotes_en_cola && r.libres > 0) {
        Unidad* elegida = elegir_unidad(r);
        if (!elegida) break;
        Unidad& u = *elegida;
        auto& cola = r.amarres[u.montado].lotes;
        Lote lote = std::move(cola.front());
        cola.pop_front();
        --paso_de(lote.familia, lote.paso).lotes;
        r.sumar_espera(u.montado, -static_cast<int>(lote.piezas.size()));
        if (--r.lotes_en_cola == 0) sincronizar_inactividad(r);
        u.familia = lote.familia;
        u.paso = lote.paso;
        u.piezas = std::move(lote.piezas);
        u.primera_pieza = u.piezas.front().id;
        ocupar(u);
        if (!r.bloqueados.empty()) soltar_bloqueos(recurso);
    }
    for (const auto& [reg, a] : std::views::zip(r.registros, antes)) anotar_cola(reg, a);
}

// La primera unidad libre con trabajo toma el lote más antiguo de su amarre.
Unidad* Motor::elegir_unidad(Recurso& r) {
    for (int i = 0; i < r.unidades; ++i) {
        const int indice = (r.siguiente_unidad + i) % r.unidades;
        Unidad& u = unidades[r.primera_unidad + indice];
        if (u.estado != LIBRE) continue;
        if (r.campana >= 0) cambiar_amarre(r, u);
        if (r.amarres[u.montado].lotes.empty()) continue;
        if (reparto_rotativo) r.siguiente_unidad = (indice + 1) % r.unidades;
        return &u;
    }
    return nullptr;
}

// Paso que ya reúne una campaña y al que puede pasar la unidad, o -1. Las primeras unidades tienen
// uno fijo cada una.
int Motor::campana_pendiente(const Unidad& u) const {
    const Recurso& r = recursos[u.recurso];
    const int pasos = static_cast<int>(r.amarres.size());
    for (int i = 0; u.indice >= pasos && i < pasos; ++i)
        if (i != u.montado && r.amarres[i].esperando >= r.campana) return i;
    return -1;
}

void Motor::montar_amarre(Unidad& u, int amarre) {
    u.montado = amarre;
    u.en_campana = 0;
    u.cambio_amarre = true;
}

// Las unidades sin paso fijo cambian cuando otro reúne una campaña y ellas ya han hecho la suya o
// no tienen más trabajo.
void Motor::cambiar_amarre(const Recurso& r, Unidad& u) {
    if (u.en_campana < r.campana && r.amarres[u.montado].esperando) return;
    if (const int otro = campana_pendiente(u); otro >= 0) montar_amarre(u, otro);
}

// Piezas en la cuna de cambio de un recurso, que es la misma para las salidas de todos sus pasos.
int Motor::en_cuna(int recurso) const {
    int piezas = 0;
    for (const Nodo& n : nodos)
        if (n.cuna == recurso) piezas += std::max(0, n.reservado - n.capacidad);
    return piezas;
}

// Si se avería la unidad fija de un paso, la línea se llena hasta él y la compartida se quedaría
// bloqueada con una pieza del otro. Puede dejarla en la cuna de cambio y pasar a cubrirlo.
bool Motor::puede_ceder(const Nodo& salida, const Unidad& u) const {
    if (salida.cuna < 0 || campana_pendiente(u) < 0) return false;
    const int huecos = std::max(0, salida.capacidad - salida.reservado);
    return en_cuna(salida.cuna) + static_cast<int>(u.piezas.size()) - huecos <=
           recursos[salida.cuna].cuna_cambio;
}

// Cuenta los lotes que abre este ciclo en el grupo de preparación.
int Motor::iniciar_lotes(const Suboperacion& sub, const Unidad& u) {
    const int piezas = static_cast<int>(u.piezas.size());
    int& contador = contadores[sub.contador][reglaje_por_unidad ? u.indice : 0];
    const int inicio = contador;
    const int fin = contador += piezas;
    const int lote = sub.lote_preparacion;
    if (lote <= 0 || piezas <= 0) return 0;
    // Cada múltiplo del tamaño de lote en [inicio, fin) abre una preparación.
    return (fin - 1) / lote - (inicio > 0 ? (inicio - 1) / lote : -1);
}

// Sortea una vez la preparación y el proceso de cada suboperación y toma la unidad.
void Motor::ocupar(Unidad& u) {
    Recurso& r = recursos[u.recurso];
    if (con_manutencion && r.cola_max >= 0) por_clasificar = true;
    Familia& f = familias[u.familia];
    Paso& p = f.ruta[u.paso];
    for (const EnLote& e : u.piezas) {
        const int nodo = std::exchange(f.piezas[e.id].nodo_entrada, -1);
        if (nodo >= 0) liberar(nodo, 1);
    }
    if (registrar_eventos) {
        u.ciclo = ++ciclos;
        for (const EnLote& e : u.piezas)
            if (e.desde < ahora) colas_pieza(u.id, u.familia, u.ciclo, e.desde, ahora, 1, e.id);
    }
    u.pendientes.clear();
    u.siguiente_sub = 0;
    u.tramos.clear();
    u.preparacion = u.proceso = 0.0;
    double cursor = 0.0;
    for (Suboperacion& sub : p.subs) {
        const double preparacion = sortear_tiempo(p.flujo_ciclos, sub.preparacion);
        const double proceso = sortear_tiempo(p.flujo_ciclos, sub.proceso);
        // Montar el amarre ya incluye el reglaje si coincide con el inicio de lote.
        const int lotes = iniciar_lotes(sub, u);
        double cobro = std::max(lotes, int(u.cambio_amarre)) * preparacion;
        if (verificar_reglaje && r.verificacion > 0 && (cobro > 0 || u.cambio_amarre))
            u.por_verificar = true;
        Preparacion motivo = NORMAL;
        if (sub.vida) {
            int& usos = sub.usos[u.indice];
            if (usos == sub.vida) {
                motivo = cobro > 0 ? REPOSICION_CON_AJUSTE : REPOSICION;
                cobro += sub.cambio;
                usos = 0;
                if (sub.verificar_cambio && r.verificacion > 0) u.por_verificar = true;
            }
            ++usos;
        }
        if (con_personal) {
            const double escala = sub.proceso.media ? proceso / sub.proceso.media : 1.0;
            u.pendientes.push_back({&sub, escala, cobro, motivo});
            continue;
        }
        const double inicio = cursor;
        const double fin_prep = inicio + cobro;
        cursor = fin_prep + proceso;
        u.preparacion += cobro;
        u.proceso += proceso;
        u.tramos.push_back({sub.nombre, inicio, fin_prep, cursor});
    }
    if (u.por_abrir) abrir(u);
    u.cambio_amarre = false;
    u.en_campana += static_cast<int>(u.piezas.size());
    fijar_estado(u, OCUPADA);
    u.inicio = ahora;
    u.con_trabajo = true;
    ++p.lotes;
    if (con_personal) {
        activar_reloj_operativo(u);
        suboperacion(u);
    } else {
        programar_paso(u, ahora + cursor);
    }
}

void Motor::programar_paso(Unidad& u, double fin) {
    programar_fin(u, fin, Accion::TERMINAR_PASO);
    activar_reloj_operativo(u, fin - ahora);
}

// Encola el fin del trabajo en curso e invalida el que hubiera pendiente.
void Motor::programar_fin(Unidad& u, double fin, Accion accion) {
    ++u.token;
    programar(fin, FIN, u.familia, u.primera_pieza, u.paso, accion, u.id, u.token);
}

void Motor::quitar_trabajo(Unidad& u) {
    u.con_trabajo = false;
    --paso_de(u.familia, u.paso).lotes;
}

// Saca de la unidad un lote que ya está en cuarentena y no pasa al paso siguiente.
void Motor::quitar_lote(Unidad& u) {
    Paso& p = paso_de(u.familia, u.paso);
    p.salidas += static_cast<int>(u.piezas.size());
    avisar_sitio(p);
    quitar_trabajo(u);
}

// Deja además la unidad libre para otro lote.
void Motor::apartar_lote(Unidad& u) {
    quitar_lote(u);
    soltar_unidad(u);
    arrancar(u.recurso);
}

// Sus piezas ya no ocupan el paso: si tiene tope, puede llegarle otra carga. Cuando las retira un
// vehículo no hace falta, porque ``despachar`` ya revisa las colas.
void Motor::avisar_sitio(const Paso& p) {
    if (p.cola >= 0 && colas[p.cola].tope_en_paso >= 0) por_clasificar = true;
}

void Motor::bloquear(Unidad& u, Motivo motivo, int requerido) {
    u.desde_motivo = ahora;
    u.motivo_bloqueo = motivo;
    u.requerido = requerido;
    fijar_estado(u, BLOQUEADA);
    u.bloqueo_desde = ahora;
}

// Aplica los retornos por lote y los límites de retención y de salida antes de descargar. Si la
// unidad estaba ``bloqueada``, su lote ya se contó en la puerta de calidad.
void Motor::terminar(Unidad& u, bool bloqueada) {
    pausar_reloj_operativo(u);
    Familia& f = familias[u.familia];
    Paso& p = f.ruta[u.paso];
    const Paso& siguiente = f.ruta[u.paso + 1];
    const int n = static_cast<int>(u.piezas.size());
    const int retorno = bloqueada ? -1
                                  : retorno_de_calidad(u.familia, u.paso + 1, u.piezas.data(),
                                                       u.piezas.size(), true);
    if (retorno >= 0) {
        poner_en_cuarentena(retorno, ids_de(u.piezas));
        apartar_lote(u);
        return;
    }
    if (u.paso + 1 == f.pasos && !cabe_retencion(u.familia, u.piezas)) {
        bloquear(u, RETENCION_LLENA, u.familia);
        bloqueos_retencion.push_back(u.id);
        ++f.bloqueos_retencion;
        return;
    }
    revisar_vaciado();
    if (siguiente.cola >= 0) {
        const Cola& q = colas[siguiente.cola];
        if (!salida_admite(q, n)) {
            if (!puede_ceder(nodos[q.origen], u)) {
                bloquear(u, SALIDA_LLENA, q.origen);
                bloqueo_salida(u, q);
                bloqueos_salida.push_back(u.id);
                return;
            }
            montar_amarre(u, campana_pendiente(u));
        }
        reservar(q.origen, n);
        entregar(q.origen, n);
    }
    contabilizar_y_pasar(u);
    if (u.estado == BLOQUEADA) return;
    p.salidas += n;
    if (siguiente.cola < 0) avisar_sitio(p);
}

// Contabiliza el trabajo y transfiere el lote o lo retiene si no cabe en destino.
void Motor::contabilizar_y_pasar(Unidad& u) {
    Recurso& r = recursos[u.recurso];
    r.preparacion += u.preparacion;
    r.proceso += u.proceso;
    imputar_piezas(u, u.preparacion + u.proceso);
    for (const TramoTrabajo& t : u.tramos)
        anotar_operacion(u, u.inicio + t.inicio, u.inicio + t.fin, t.nombre);
    quitar_trabajo(u);
    const Familia& f = familias[u.familia];
    if (u.paso + 1 < f.pasos) {
        Recurso& destino = recursos[f.ruta[u.paso + 1].recurso];
        if (!cabe(destino)) {
            bloquear(u, COLA_LLENA, f.ruta[u.paso + 1].recurso);
            u.retenida = true;
            destino.bloqueados.push_back(u.id);
            return;
        }
    }
    transferir(u);
}

// Libera el origen antes de transferir el lote y despacha su cola pendiente.
void Motor::transferir(Unidad& u) {
    // La unidad puede tomar otro lote mientras se reparten las piezas de este.
    const vector<EnLote> piezas = std::exchange(u.piezas, {});
    const int familia = u.familia, paso = u.paso;
    soltar_unidad(u);
    for (const EnLote& e : piezas) entrar(familia, e.id, paso + 1, ahora);
    if (recursos[u.recurso].lotes_en_cola) arrancar(u.recurso);
    if (!recursos[u.recurso].bloqueados.empty()) soltar_bloqueos(u.recurso);
}

void Motor::soltar_unidad(Unidad& u) {
    revisar_vaciado();
    fijar_estado(u, LIBRE);
    if (u.fallo_al_soltar)
        averiar_vacia(u);
    else if (!cola_preventivos.empty())
        despachar_mantenedores();
}

void Motor::soltar_bloqueos(int recurso) {
    Recurso& r = recursos[recurso];
    while (!r.bloqueados.empty() && cabe(r)) {
        Unidad& u = unidades[r.bloqueados.front()];
        r.bloqueados.pop_front();
        imputar_bloqueo(u);
        u.retenida = false;
        transferir(u);
    }
}

double Motor::imputar_bloqueo(Unidad& u) {
    if (registrar_eventos) {
        if (ahora > u.desde_motivo)
            causas(u.desde_motivo, ahora, u.id, u.motivo_bloqueo, u.requerido);
        bloqueos(u.id, u.familia, u.ciclo, u.bloqueo_desde, ahora);
        bloqueos.lista(ids_de(u.piezas));
    }
    const double espera = ahora - u.bloqueo_desde;
    recursos[u.recurso].bloqueo += espera;
    imputar_piezas(u, espera);
    return espera;
}

// Imputa el bloqueo de una máquina que retenía su trabajo y vuelve a terminar el paso.
double Motor::desbloquear(Unidad& u) {
    const double espera = imputar_bloqueo(u);
    fijar_estado(u, OCUPADA);
    terminar(u, true);
    return espera;
}

void Motor::anotar_operacion(const Unidad& u, double desde, double hasta, int nombre) {
    if (!conservar_operaciones) return;
    for (const EnLote& e : u.piezas)
        familias[u.familia].operaciones[e.id].push_back({nombre, desde, hasta, u.indice});
}

void Motor::imputar_piezas(const Unidad& u, double tiempo, double Pieza::* detalle) {
    for (const EnLote& e : u.piezas) {
        Pieza& pieza = pieza_de(u, e);
        pieza.sobre_recurso += tiempo;
        if (detalle) pieza.*detalle += tiempo;
    }
}

// Preparación y proceso devengados del paso sin personal en curso.
void Motor::hecho_tramos(const Unidad& u, double& preparacion, double& proceso) const {
    const double hecho = ahora - u.inicio;
    preparacion = proceso = 0.0;
    for (const TramoTrabajo& t : u.tramos) {
        const double corte = std::min(t.fin, hecho);
        if (corte > t.inicio) {
            preparacion += std::min(corte, t.fin_prep) - t.inicio;
            proceso += std::max(corte - t.fin_prep, 0.0);
        }
    }
}

void Motor::devengar_tramos(Unidad& u) {
    double preparacion, proceso;
    hecho_tramos(u, preparacion, proceso);
    recursos[u.recurso].preparacion += preparacion;
    recursos[u.recurso].proceso += proceso;
    imputar_piezas(u, preparacion + proceso);
}

}  // namespace simulador
