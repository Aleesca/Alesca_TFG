// Turnos, pausa de agosto, mantenimiento preventivo y revisión tras cada evento.
#include <algorithm>
#include <ranges>

#include "motor.hpp"

namespace simulador {

void Motor::preparar_calendario() {
    if (hay(pausa_inicio))
        for (Familia& f : familias)
            f.total_pre_pausa = static_cast<int>(
                std::lower_bound(f.llegadas.begin(), f.llegadas.end(), pausa_inicio) -
                f.llegadas.begin());
    empezar_turno(0.0);
    for (const ParadaFijada& p : paradas_fijadas)
        programar_hito(p.inicio, CIERRE, Accion::PARAR, unidades[p.unidad].indice, p.unidad,
                       p.preventiva, 0, p.duracion);
    // Dentro de la ventana, un relevo que coincide con la pausa ya la revisa. Tras el cierre
    // no se garantiza que se programe el turno de reapertura.
    for (double hito : {pausa_inicio, pausa_fin}) {
        const bool en_relevo = 0 < hito && hito < ventana_fin && std::fmod(hito, turno_s) == 0;
        if (hito < horizonte && hito != ventana_fin && !en_relevo)
            programar_hito(hito, CIERRE, Accion::REVISAR_PAUSA);
    }
    programar_hito(ventana_fin, CIERRE, Accion::REVISAR_PAUSA);
    if (hay(calibracion_cada))
        for (double t = calibracion_cada; t < ventana_fin; t += calibracion_cada)
            programar_hito(t, CIERRE, Accion::CALIBRAR_CMM);
    for (double t : aperturas) programar_hito(t, CIERRE, Accion::ABRIR);
    if (corte_cmm)
        programar_hito(corte_electrico_inicio + corte_electrico_duracion, APERTURA,
                       Accion::FIN_CORTE_CMM);
    if (hay(averia_cmm_inicio)) programar_hito(averia_cmm_inicio, CIERRE, Accion::AVERIAR_CMM);
}

// Actualiza manutención, laboratorio y cierre de vaciado después de cada evento.
void Motor::activar() {
    if (por_clasificar) despachar_cargas();
    if (!retrabajos.empty()) {
        despachar_retrabajos();
        if (por_clasificar) {
            clasificar();
            fijar_esperas();
        }
    }
    const bool tras_ventana = ahora >= ventana_fin;
    if (!bolsa.empty() &&
        (tras_ventana || !bloqueos_retencion.empty() ||
         (en_pausa && std::all_of(familias.begin(), familias.end(), [](const Familia& f) {
              return static_cast<int>(f.piezas.size()) >= f.total_pre_pausa;
          }))))
        despachar_muestras(true);
    if (!tecnico_ocupado && (!cola_lab.empty() || !traslados_pendientes.empty() ||
                             averia_cmm_pendiente || calibraciones_pendientes))
        despachar_lab();
    if (en_pausa && !hay(fin_vaciado_pausa) && planta_vacia()) fin_vaciado_pausa = ahora;
    if (tras_ventana && !hay(fin_vaciado) && planta_vacia()) fin_vaciado = ahora;
}

bool Motor::en_cierre(double instante) const {
    return cierre_inicio <= instante && instante < pausa_fin;
}

// Al empezar o acabar la pausa de admisión rehace las familias en vaciado y sus esperas.
void Motor::revisar_pausa() {
    if ((pausa_inicio <= ahora && ahora < pausa_fin) == en_pausa) return;
    por_clasificar = true;
    en_pausa = !en_pausa;
    if (en_pausa) cerrar_agrupaciones();
    if (ultima_carga_parcial) {
        familias_completas = 0;
        for (Familia& f : familias) familias_completas += f.completa = admision_completa(f);
    }
    if (!familias_completas)
        for (Cola& q : colas) reanudar_agrupacion(q);
    clasificar();
    fijar_esperas();
}

// Intercambia las dotaciones y programa los hitos del relevo y el preventivo del turno.
void Motor::empezar_turno(double comienzo) {
    revisar_pausa();
    if (comienzo >= std::max(ventana_fin, fin_preventivo) && (hay(fin_vaciado) || eventos.empty()))
        return;
    if (!turnos.empty()) aplicar_bajas(comienzo);
    if (comienzo) {
        ++relevos;
        solape_activo = false;
        for (Grupo& g : grupos)
            for (Persona& p : g.personas) p.ubicacion = p.entrante;
        despertar_grupos();
    }
    programar_preventivo(comienzo);
    const double cambio = comienzo + turno_s;
    programar_hito(cambio - solape_s, CIERRE, Accion::INICIAR_SOLAPE);
    programar_hito(cambio, CIERRE, Accion::EMPEZAR_TURNO);
}

// Tras un cierre, cada máquina se calienta y comprueba su primera pieza. El reloj no cuenta el
// cierre: el ciclo en curso se toma por acabado antes y la apertura afecta al siguiente.
void Motor::abrir() {
    for (Unidad& u : unidades)
        if (u.estado == LIBRE)
            abrir(u);
        else
            u.por_abrir = true;
}

void Motor::abrir(Unidad& u) {
    const Recurso& r = recursos[u.recurso];
    u.por_abrir = false;
    u.caliente_desde = ahora + r.calentamiento;
    u.por_verificar = u.por_verificar || r.verificacion > 0.0;
}

// Conserva el trabajo en curso y limita las nuevas asignaciones del turno.
void Motor::aplicar_bajas(double comienzo) {
    if (en_cierre(comienzo)) return;  // La última dotación termina el vaciado.
    const double reloj = comienzo >= pausa_fin ? comienzo - (pausa_fin - cierre_inicio) : comienzo;
    const size_t turno = static_cast<size_t>(cociente(reloj, turno_s));
    if (turno >= turnos.size()) return;  // Fuera de plazo solo se vacía con el último turno.
    const Turno& t = turnos[turno];
    for (auto&& [g, baja] : std::views::zip(grupos, t.bajas_grupo)) g.presentes = g.dotacion - baja;
    for (auto&& [libres, bajas, baja_turno] :
         std::views::zip(tecnicos_libres, bajas_tecnicos, t.bajas_tecnicos)) {
        // Un saldo negativo impide otra asignación hasta terminar la intervención.
        libres += bajas - baja_turno;
        bajas = baja_turno;
    }
    const int pausas = t.pausas_grupo.empty() ? 0 : std::ranges::max(t.pausas_grupo);
    for (int tramo = 0; pausas && tramo <= pausas; ++tramo)
        programar_hito(comienzo + (tramo + 0.5) * pausa_sin_relevo, CIERRE,
                       Accion::ESCALONAR_PAUSAS, 0, static_cast<int>(turno), tramo);
    despachar_mantenedores();
}

// En cada tramo falta una persona de los grupos que aún tienen pausas sin relevo.
void Motor::escalonar_pausas(int turno, int tramo) {
    const Turno& t = turnos[turno];
    for (auto&& [g, baja, pausas] : std::views::zip(grupos, t.bajas_grupo, t.pausas_grupo))
        g.presentes = g.dotacion - baja - (tramo < pausas);
    despertar_grupos();
}

// Reparte los bloques preventivos del turno, salvo durante la pausa.
void Motor::programar_preventivo(double comienzo) {
    if (en_cierre(comienzo)) return;
    for (int j = 0; j < bloques_turno; ++j) {
        const double instante = comienzo + (j + 0.5) * (turno_s / bloques_turno);
        if (instante < fin_preventivo)
            programar_hito(instante, CIERRE, Accion::PEDIR_PREVENTIVO, j);
    }
}

// Indica si no quedan piezas en curso ni medios de transporte en misión.
// Con flota posicionada, las recargas o averías de vehículos no bloquean el cierre.
bool Motor::planta_vacia() const {
    return creadas == terminadas && std::none_of(flotas.begin(), flotas.end(), [](const Flota& f) {
               return f.con_posicion ? f.en_mision > 0 : f.ocupados > 0;
           });
}

}  // namespace simulador
