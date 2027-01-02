// Auditorías de laboratorio, retención de fin de línea y retornos de calidad.
#include <algorithm>

#include "motor.hpp"

namespace simulador {

// Asigna la pieza a los lotes de auditoría de su etapa y toma la muestra del primero.
void Motor::auditar(int familia, int id, int paso) {
    for (int i : paso_de(familia, paso).auditorias) {
        Auditoria& a = auditorias[i];
        const int ordinal = a.conteo / a.cada;
        if (a.conteo++ % a.cada == 0) {
            a.lotes.emplace_back().inicio = ahora;
            ++lotes_en_ensayo;
            if (agrupacion_muestras > 1 || traslado_muestras) {
                bolsa.push_back({ahora, i, ordinal});
                despachar_muestras(false);
            } else {
                encolar_lab(i, ordinal);
            }
        }
        // El resto del lote comparte el resultado mientras dure el ensayo.
        LoteAuditoria& lote = a.lotes[ordinal];
        if (lote.en_ensayo && lote.piezas.insert(id).second)
            ++familias[familia].piezas[id].auditorias;
    }
}

// Agrupa muestras en la bolsa y pide su viaje al laboratorio.
void Motor::despachar_muestras(bool forzar) {
    const size_t grupo = static_cast<size_t>(agrupacion_muestras);
    while (bolsa.size() >= grupo || (forzar && !bolsa.empty())) {
        const auto fin = bolsa.begin() + static_cast<std::ptrdiff_t>(std::min(grupo, bolsa.size()));
        const int traslado = static_cast<int>(traslados.size());
        traslados.emplace_back(bolsa.begin(), fin);
        bolsa.erase(bolsa.begin(), fin);
        for (const Muestra& m : traslados.back()) esperas_agrupacion_lab.push_back(ahora - m.desde);
        ++viajes_lab;
        tiempo_traslado_lab += traslado_muestras;
        ++traslados_en_curso;
        if (traslado_muestras > 0.0)
            traslados_pendientes.push_back(traslado);
        else
            entregar_muestras(traslado);
    }
}

void Motor::entregar_muestras(int traslado) {
    --traslados_en_curso;
    for (const Muestra& m : traslados[traslado]) encolar_lab(m.auditoria, m.ordinal);
}

void Motor::encolar_lab(int auditoria, int ordinal) {
    cola_lab.push_back({ahora, auditoria, ordinal});
    pico_lab = std::max(pico_lab, static_cast<int>(cola_lab.size()));
    const int equipo = auditorias[auditoria].equipo;
    pico_por_equipo[equipo] = std::max(pico_por_equipo[equipo], ++cola_por_equipo[equipo]);
}

// Asigna al técnico incidencias de la CMM, la petición más antigua con equipo libre o, si no
// hay, la recogida de otro grupo de muestras.
void Motor::despachar_lab() {
    const bool sin_aire = corte_cmm && corte_electrico_inicio <= ahora &&
                          ahora < corte_electrico_inicio + corte_electrico_duracion;
    if (!sin_aire && !equipo_ocupado[CMM]) {
        if (averia_cmm_pendiente > 0.0) {
            detener_cmm(std::exchange(averia_cmm_pendiente, 0.0));
            return;
        }
        if (calibraciones_pendientes) {
            --calibraciones_pendientes;
            ++calibraciones;
            trabajo_tecnico += calibracion_s;
            detener_cmm(calibracion_s);
            return;
        }
    }
    const auto peticion = std::find_if(cola_lab.begin(), cola_lab.end(), [&](const Muestra& m) {
        const int equipo = auditorias[m.auditoria].equipo;
        return !equipo_ocupado[equipo] && !(sin_aire && equipo == CMM);
    });
    if (peticion == cola_lab.end()) {
        if (traslados_pendientes.empty()) return;
        tecnico_ocupado = true;
        trabajo_tecnico += traslado_muestras;
        if (registrar_eventos) {
            const Muestra& primera = traslados[traslados_pendientes.front()].front();
            const double vuelta = ahora + traslado_muestras;
            ensayos(auditorias[primera.auditoria].familia, -1, ahora, vuelta, vuelta);
        }
        programar_hito(ahora + traslado_muestras, LLEGADA, Accion::ENTREGAR_MUESTRAS, 0,
                       traslados_pendientes.front());
        traslados_pendientes.pop_front();
        return;
    }
    const Muestra m = *peticion;
    cola_lab.erase(peticion);
    const Auditoria& a = auditorias[m.auditoria];
    --cola_por_equipo[a.equipo];
    tecnico_ocupado = true;
    equipo_ocupado[a.equipo] = true;
    esperas_lab.push_back(ahora - m.desde);
    const double atencion = std::max(0.0, a.tecnico_s - atencion_cierre);
    trabajo_tecnico += atencion;
    if (registrar_eventos)
        ensayos(a.familia, a.equipo, ahora, ahora + atencion, ahora + a.equipo_s + atencion_cierre);
    programar(ahora + atencion, FIN, a.familia, m.ordinal, 0, Accion::SOLTAR_TECNICO);
    programar(ahora + a.equipo_s + atencion_cierre, FIN, a.familia, m.ordinal, 0,
              Accion::TERMINAR_ENSAYO, m.auditoria, m.ordinal);
}

// Ocupa la CMM y al técnico con una avería o una calibración.
void Motor::detener_cmm(double duracion) {
    tecnico_ocupado = true;
    equipo_ocupado[CMM] = true;
    sumar(ocupacion_equipo[CMM], duracion);
    programar_hito(ahora + duracion, FIN, Accion::REPONER_CMM);
}

// Libera el equipo y las piezas cuyo último ensayo acaba con conformidad.
void Motor::terminar_ensayo(int auditoria, int ordinal) {
    const Auditoria& a = auditorias[auditoria];
    LoteAuditoria& lote = auditorias[auditoria].lotes[ordinal];
    equipo_ocupado[a.equipo] = false;
    sumar(ocupacion_equipo[a.equipo], a.equipo_s);
    trabajo_tecnico += atencion_cierre;
    if (a.equipo == CMM && tasa_repeticion > 0.0 && !lote.repetido &&
        sortear(flujo_laboratorio) < tasa_repeticion) {
        lote.repetido = true;
        ++lotes_repetidos;
        encolar_lab(auditoria, ordinal);
        return;
    }
    tiempos_liberacion.push_back(ahora - lote.inicio);
    lote.en_ensayo = false;
    --lotes_en_ensayo;
    Familia& f = familias[a.familia];
    for (int id : std::exchange(lote.piezas, {})) {
        if (--f.piezas[id].auditorias || !f.retenidas.erase(id)) continue;
        if (registrar_eventos) laboratorio(a.familia, id, f.piezas[id].inicio_retencion, ahora);
        ++f.liberadas_retencion;
        salir(a.familia, id);
    }
    soltar_bloqueos_retencion(a.familia);
}

// Incluye las auditorías que se crean al descargar la última máquina.
bool Motor::cabe_retencion(int familia, const vector<EnLote>& piezas) const {
    const Familia& f = familias[familia];
    if (f.retencion_max < 0) return true;
    int nuevas = 0;
    for (size_t posicion = 0; posicion < piezas.size(); ++posicion) {
        bool retenida = f.piezas[piezas[posicion].id].auditorias > 0;
        for (int i : f.ruta[f.pasos].auditorias) {
            const Auditoria& a = auditorias[i];
            const size_t ordinal =
                (static_cast<size_t>(a.conteo) + posicion) / static_cast<size_t>(a.cada);
            retenida = retenida || ordinal >= a.lotes.size() || a.lotes[ordinal].en_ensayo;
        }
        nuevas += retenida;
    }
    return static_cast<int>(f.retenidas.size()) + nuevas <= f.retencion_max;
}

// Desbloquea puestos finales detenidos si se liberó espacio en retención.
void Motor::soltar_bloqueos_retencion(int familia) {
    if (bloqueos_retencion.empty()) return;
    const vector<int> bloqueadas = bloqueos_retencion;
    for (int id : bloqueadas) {
        Unidad& u = unidades[id];
        if (u.familia != familia || !cabe_retencion(familia, u.piezas)) continue;
        std::erase(bloqueos_retencion, id);
        familias[familia].bloqueo_retencion += desbloquear(u);
    }
}

// Cuenta la pieza o el lote en su puerta y devuelve la regla que lo hace volver, o -1.
int Motor::retorno_de_calidad(int familia, int paso, const EnLote* piezas, size_t n,
                              bool por_lote) {
    Familia& f = familias[familia];
    Paso& p = f.ruta[paso];
    for (int i : p.retornos) {
        const Retorno& retorno = retornos[i];
        if (retorno.por_lote != por_lote || std::any_of(piezas, piezas + n, [&](const EnLote& e) {
                return f.retrabajadas.contains({e.id, paso});
            }))
            continue;
        if (++p.conteo_calidad % retorno.cada == 0) return i;
    }
    return -1;
}

// Aparta las piezas y programa su reingreso en el paso de destino.
void Motor::poner_en_cuarentena(int retorno, vector<int> ids) {
    Retorno& r = retornos[retorno];
    for (int id : ids) familias[r.familia].retrabajadas.insert({id, r.paso_deteccion});
    r.piezas += static_cast<int>(ids.size());
    apartar(r.familia, r.paso_destino, r.demora, std::move(ids));
}

void Motor::apartar(int familia, int paso_destino, double demora, vector<int> ids) {
    for (int id : ids) en_cuarentena += familias[familia].cuarentena.insert(id).second;
    if (registrar_eventos) {
        retenciones(familia, paso_destino, ahora, ahora + demora);
        retenciones.lista(ids);
    }
    pico_cuarentena = std::max(pico_cuarentena, en_cuarentena);
    programar(ahora + demora, LLEGADA, familia, ids.front(), paso_destino,
              Accion::SALIR_DE_CUARENTENA, static_cast<int>(cuarentenas.size()));
    cuarentenas.push_back({familia, paso_destino, std::move(ids)});
}

// Pone las piezas a la espera de sitio en la estación de destino.
void Motor::salir_de_cuarentena(int cuarentena) {
    const Cuarentena& c = cuarentenas[cuarentena];
    auto destino = std::find_if(retrabajos.begin(), retrabajos.end(), [&](const Retrabajo& r) {
        return r.familia == c.familia && r.paso == c.paso;
    });
    if (destino == retrabajos.end()) destino = retrabajos.insert(destino, {c.familia, c.paso, {}});
    destino->grupos.push_back(c.ids);
    despachar_retrabajos();
}

// Reintroduce piezas tras cuarentena cuando la estación de destino admite carga. Si trabaja por
// lotes, el grupo apartado repite como lote propio, sin mezclarse con el que se está formando.
// No vuelve a pasar por la cadena que llega al paso.
void Motor::despachar_retrabajos() {
    for (Retrabajo& r : retrabajos) {
        Familia& f = familias[r.familia];
        Paso& p = f.ruta[r.paso];
        Recurso& recurso = recursos[p.recurso];
        while (!r.grupos.empty()) {
            vector<int>& ids = r.grupos.front();
            const int n = p.piezas_ciclo > 1 ? static_cast<int>(ids.size()) : 1;
            if (!admite_recurso(r.familia, r.paso, n) || !respeta_tope(r.familia, r.paso, n)) break;
            revisar_vaciado();
            for (int i = 0; i < n; ++i) f.cuarentena.erase(ids[i]);
            en_cuarentena -= n;
            p.entradas += n;
            if (p.piezas_ciclo > 1) {
                vector<EnLote> lote;
                for (int id : ids) lote.push_back({id, ahora});
                recurso.sumar_espera(p.amarre, n);
                encolar_lote(r.familia, r.paso, std::move(lote));
            } else {
                entrar_en_maquina(r.familia, ids.front(), r.paso, ahora);
            }
            recurso.pico_cola = std::max(recurso.pico_cola, recurso.esperando);
            ids.erase(ids.begin(), ids.begin() + n);
            if (ids.empty()) r.grupos.pop_front();
        }
    }
    std::erase_if(retrabajos, [](const Retrabajo& r) { return r.grupos.empty(); });
}

// El balance físico incluye desechos; la entrega conforme los excluye.
void Motor::clasificar_salida(int familia, int id) {
    Familia& f = familias[familia];
    ++f.salidas_calidad;
    const bool rechazo = f.desecho_cada && f.salidas_calidad % f.desecho_cada == 0;
    if (registrar_eventos) clasificaciones(familia, id, ahora, rechazo);
    if (!rechazo) return;
    ++f.desechadas;
    if (ahora <= ventana_fin) ++f.desechadas_al_corte;
}

}  // namespace simulador
