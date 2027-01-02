// Motor de eventos discretos de la planta: estado de una réplica y sus reglas.
//
// Los nombres llegan ya convertidos en números y el caso, validado: de eso se ocupa
// ``motor.py``. Con las mismas entradas y sorteos, dos corridas dan lo mismo bit a bit;
// por eso importan el orden de las sumas y el de los eventos simultáneos.
#pragma once

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <deque>
#include <limits>
#include <mdspan>
#include <mutex>
#include <set>
#include <utility>
#include <vector>

namespace simulador {

using std::deque;
using std::vector;

constexpr double INFINITO = std::numeric_limits<double>::infinity();
constexpr double NADA = std::numeric_limits<double>::quiet_NaN();  // El ``None`` de Python.
inline bool hay(double x) { return !std::isnan(x); }
// Suma a un total que no existe hasta su primer uso.
inline void sumar(double& total, double x) { total = hay(total) ? total + x : x; }

// Cociente entero de dos positivos, como ``//`` de Python: dividir antes podría redondear al
// entero siguiente.
inline int cociente(double a, double b) {
    return static_cast<int>(std::lround((a - std::fmod(a, b)) / b));
}

// Escribe ``bloque`` sorteos del flujo pedido de ``replica``, en el orden en que los daría NumPy.
using PedirSorteos = bool (*)(int replica, int flujo, double* destino, int bloque);
using Exponencial = double (*)(double);

// Orden de los eventos simultáneos. Corte y horizonte solo miden: no mueven la planta.
enum Clase : int8_t { CORTE = -1, CIERRE, FIN, APERTURA, LLEGADA, HORIZONTE };
enum Estado : int8_t { LIBRE, OCUPADA, BLOQUEADA, AVERIADA };
enum Fase : int8_t { SIN_FASE, ESPERANDO_PERSONAL, EJECUTANDO_MANUAL, EJECUTANDO_AUTOMATICO };
enum Tecnico { MECANICO, ELECTRICO, POLIVALENTE, TECNICOS };
// Lo que pide cada parada; indexa ``orden_tecnicos``.
enum Especialidad { ES_MECANICA, ES_ELECTRICA, CUALQUIERA, PREVENTIVO, ESPECIALIDADES };
constexpr int CMM = 0;  // Primer equipo del laboratorio: el único con incidencias.

enum class Accion : uint8_t {
    LLEGAR,
    CORTAR,
    ACABAR_HORIZONTE,
    TERMINAR_PASO,
    TERMINAR_SEGMENTO,
    FALLAR,
    SONDAR_FALLO,
    PARAR,
    TERMINAR_REPARACION,
    ATERRIZAR,
    RECOGER,
    ENTREGAR,
    DEJAR_LISTO,
    RETORNAR,
    INICIAR_SOLAPE,
    EMPEZAR_TURNO,
    ESCALONAR_PAUSAS,
    REVISAR_PAUSA,
    PEDIR_PREVENTIVO,
    TERMINAR_PREVENTIVO,
    ABRIR,
    VENCER_ESPERA,
    ENTREGAR_MUESTRAS,
    CALIBRAR_CMM,
    FIN_CORTE_CMM,
    AVERIAR_CMM,
    REPONER_CMM,
    SOLTAR_TECNICO,
    TERMINAR_ENSAYO,
    SALIR_DE_CUARENTENA,
    TERMINAR_RECARGA_VEHICULO,
    AVERIAR_VEHICULO,
    REPONER_VEHICULO,
    PEDIR_TRABAJO,
    TERMINAR_TRABAJO,
    TERMINAR_OBRA,
};

// ``p1, p2, p3`` desempatan: ``(familia, pieza, paso)``, o ``(-1, -1, índice)`` en los hitos
// de máquina y calendario, que preceden a los de pieza.
struct Evento {
    double instante;
    int64_t secuencia;
    double x;
    int p1, p2, p3;
    int a, b, c;
    Clase clase;
    Accion accion;
};

class Lector;

struct Escritor {
    vector<double> datos;
    template <class... T>
    void operator()(T... x) {
        (datos.push_back(static_cast<double>(x)), ...);
    }
    template <class T>
    void lista(const vector<T>& v) {
        (*this)(v.size());
        datos.insert(datos.end(), v.begin(), v.end());
    }
};

struct Flujo {
    vector<double> bloque;
    size_t usados = 0;
};

// Pieza dentro de un lote o de una cola, con el instante desde el que espera.
struct EnLote {
    int id;
    double desde;
};

inline vector<int> ids_de(const vector<EnLote>& piezas) {
    vector<int> ids;
    for (const EnLote& e : piezas) ids.push_back(e.id);
    return ids;
}

// En la traza los ordinales positivos identifican las fases de proceso.
enum Preparacion : int8_t {
    NORMAL = 0,
    REPOSICION = -1,
    REPOSICION_CON_AJUSTE = -2,
    VERIFICACION = -3
};

struct Segmento {
    double duracion;
    bool manual;
    bool es_prep;
    Preparacion motivo = NORMAL;
};

// Parámetros de una duración: con ``sigma`` ausente es fija y no consume sorteos.
struct Tiempo {
    double media, centro, sigma;
};

struct Suboperacion {
    int nombre, contador, lote_preparacion;
    Tiempo preparacion, proceso;
    int vida;
    bool verificar_cambio;
    double cambio;
    vector<int> usos;  // Por unidad física, también cuando alterna amarres.
    vector<Segmento> fases;
};

// Tramo del paso sin personal, medido desde el inicio de la unidad.
struct TramoTrabajo {
    int nombre;
    double inicio, fin_prep, fin;
};

struct Pendiente {
    const Suboperacion* sub;
    double escala, cobro;
    Preparacion motivo;
};

struct Paso {
    int recurso = -1, piezas_ciclo = 1, flujo_ciclos = -1;
    int amarre = 0;  // Sin campañas todos los pasos comparten la misma cola.
    double traslado = 0.0;
    int cola = -1;                  // Primer tramo de la cadena que llega a este paso.
    int registro_maquina = -1;      // Registro horario que suma lo que espera ante la máquina.
    bool ciclo_automatico = false;  // La máquina trabaja sola alguna fase.
    vector<Suboperacion> subs;
    vector<int> auditorias, retornos;
    // Estado.
    vector<EnLote> formando;
    vector<int> en_vuelo;
    int lotes = 0;  // Grupos en formación, en cola o en máquina.
    int entradas = 0, salidas = 0, conteo_calidad = 0;
};

struct Pieza {
    double llegada;
    double fin = NADA;
    double sobre_recurso = 0.0, formacion = 0.0, espera_personal = 0.0, averia = 0.0;
    int nodo_entrada = -1;  // Plaza retenida hasta empezar el proceso.
    double inicio_retencion = 0;
    int auditorias = 0;  // Lotes de auditoría sin resultado.
    int revision = 0;    // Última comprobación que la encontró en la planta.
};

struct Operacion {
    int nombre;
    double inicio, fin;
    int unidad;
};

struct Familia {
    int rango_nombre = 0;
    int pasos = 0;
    vector<Paso> ruta;  // Con un paso final sin máquina para auditorías, salidas y su cadena.
    vector<double> llegadas;
    int retencion_max = -1, desecho_cada = 0;
    // Estado.
    vector<Pieza> piezas;
    vector<vector<Operacion>> operaciones;
    int terminadas = 0, total_pre_pausa = 0;
    bool completa = false;  // Ya entraron todas las piezas de la etapa de calendario.
    std::set<int> retenidas, cuarentena;
    std::set<std::pair<int, int>> retrabajadas;  // ``(pieza, paso)``.
    vector<double> fines_proceso;
    int salidas_calidad = 0, desechadas = 0, desechadas_al_corte = 0;
    int liberadas_directas = 0, liberadas_retencion = 0;
    int bloqueos_retencion = 0;
    double bloqueo_retencion = 0.0;
    int pico_wip = 0, pico_retencion = 0;
};

// Generadores y próxima avería ya sorteada de una máquina o de una flota.
struct SorteoAverias {
    int flujo_fallos = -1, flujo_reparaciones = -1, flujo_tipos = -1;
    int fallos = 0;
    bool tope_fallos = false;
    double ttf_restante = NADA, reparacion_siguiente = 0.0;
    int tipo_siguiente = 0;
};

struct Unidad : SorteoAverias {
    int id, recurso, indice, grupo;
    Estado estado = LIBRE;
    // Trabajo en máquina. ``retenida`` conserva el lote ya contabilizado que no cabe en destino.
    bool con_trabajo = false, retenida = false;
    int familia = 0, paso = 0, primera_pieza = 0;
    vector<EnLote> piezas;
    vector<TramoTrabajo> tramos;
    double inicio = 0.0, preparacion = 0.0, proceso = 0.0, bloqueo_desde = 0.0;
    int motivo_bloqueo = 0, requerido = -1;
    double desde_motivo = 0.0;
    int token = 0;  // Invalida los fines programados antes de una interrupción.
    // Avería y reloj operativo.
    double interrumpida_desde = NADA, espera_desde = NADA, reparacion_inicio = NADA;
    double reparacion_prevista = 0.0;
    bool fallo_al_soltar = false;
    bool fallo_previsto = false;  // Su próxima avería de reloj de pared ya tiene fecha.
    int tipo = -1;                // De la avería en curso, si la sorteó una ley.
    double exposicion_desde = NADA;
    int token_sonda = 0;
    bool sonda_en_cola = false;
    int especialidad = -1, tecnico = -1;
    double respaldo_ocupado_hasta = 0.0;  // Fin de la reparación anterior si aún no ha vuelto.
    bool tecnico_aparte = false;          // Su técnico no se suelta al volver a producir.
    // Parada fijada en curso. No toca ``ttf_restante``: la máquina no se desgasta ni se renueva.
    struct Parada {
        double pedida, duracion;
    };
    bool en_parada = false;
    bool parada_preventiva = false;
    double parada_pedida = 0.0;
    deque<Parada> paradas_en_espera;
    // Suboperación y segmento en curso cuando la fase depende de personal.
    vector<Pendiente> pendientes;
    size_t siguiente_sub = 0;
    vector<Segmento> segmentos;
    size_t siguiente_segmento = 0;
    bool con_segmento = false;
    bool por_verificar = false;  // Su próxima pieza se comprueba antes de soltarla.
    bool ciclo_cortado = false;  // Una parada interrumpió un ciclo que no se puede retomar.
    double caliente_desde = 0.0;
    bool por_abrir = false;  // Trabajaba en la apertura y se calienta al cargar otra pieza.
    // Amarre montado, como índice en ``Recurso::amarres``, y piezas hechas desde que se montó.
    int montado = 0, en_campana = 0;
    double ocupada_desde = 0.0;
    bool cambio_amarre = false;
    Segmento segmento{};
    double duracion_segmento = 0.0, escala = 1.0;
    int sub_actual = -1;
    double sub_inicio = 0.0;
    bool sub_anotada = false;
    Fase fase = SIN_FASE;
    double fase_inicio = 0.0, fase_fin = 0.0, solicitud_desde = 0.0, asignada_desde = 0.0;
    int persona = -1, traza = -1;
    int ciclo = 0, ordinal_fase = 0;
    double aviso = 0, peticion = 0, primera_reparacion = 0;
};

struct Lote {
    int familia, paso;
    vector<EnLote> piezas;
};

struct Amarre {
    deque<Lote> lotes;
    int esperando = 0;  // Incluye las piezas del lote en formación.
    int en_vuelo = 0;   // Cargas que ya reservaron sitio en este amarre.
};

// Clase de avería de una ley. Sin ``trabajo_inicial`` el técnico está toda la reparación. Con él
// solo está al principio y al final; ``rearranque`` es lo que tarda en volver a producir después.
// Con ``apartado``, la pieza sale de la máquina parada, espera ese tiempo y repite el paso.
struct TipoAveria {
    double fija = 0.0;  // Duración mínima, a la que se suma lo sorteado.
    double media = 0.0, centro = NADA, sigma = NADA;  // Exponencial si no hay sigma.
    double acumulada = 1.0;  // Probabilidad de que salga este tipo o uno anterior.
    double mecanica = NADA;  // Probabilidad de que sea mecánica; ausente, la de la planta.
    double trabajo_inicial = NADA, trabajo_final = 0.0, rearranque = 0.0;
    double apartado = NADA;
    int averias = 0;
};

struct Ley {
    double media_ttf = NADA;
    int max_fallos = 0;
    bool operativo = false;
    vector<TipoAveria> tipos;
    bool existe() const { return hay(media_ttf); }
};

// Reparación que no acaba a la vez que la visita del técnico: la de un vehículo, la de una máquina
// con respaldo o la que deja libre al técnico mientras espera un repuesto o se enfría.
struct Obra {
    int unidad = -1, flota = -1, vehiculo = -1;  // La máquina, o la flota y su vehículo.
    int flota_respaldo = -1;  // Flota cuya reserva ocupa el respaldo de ``unidad``.
    int especialidad = -1, tecnico = -1;
    double trabajo = 0.0;  // Del técnico, en la visita pedida o en curso.
    double espera = 0.0, trabajo_final = 0.0, rearranque = 0.0;
    double pedida = 0.0, fin_previsto = 0.0;
    bool aparte = false;  // Mientras tanto produce el respaldo o circula la reserva.
};

// Petición de técnico de una máquina recién parada o, si no es negativa, de una obra.
struct PeticionTecnico {
    int unidad = -1, obra = -1;
};

// Tiempos que suma un recurso, en el orden en que se escriben.
struct Acumulados {
    double preparacion = 0.0, proceso = 0.0, bloqueo = 0.0;
    double reparacion = 0.0, espera_mantenimiento = 0.0, espera_personal = 0.0,
           reserva_personal = 0.0;
};

struct Recurso : Acumulados {
    int unidades = 0, primera_unidad = 0, siguiente_unidad = 0;
    int cola_max = -1;  // Con manutención limita los viajes; sin ella bloquea al paso anterior.
    // Piezas mínimas entre cambios de amarre; sin límite de mezcla si es negativa.
    int campana = -1;
    int cuna_cambio = 0;  // Piezas que caben junto a la máquina para cambiar sin poder descargar.
    Ley ley;
    double verificacion = 0.0, calentamiento = 0.0;
    double cuarentena_interrumpidos = NADA;  // Ausente si el ciclo cortado se retoma.
    // Máquina de respaldo: lo que tarda en entrar desde la avería, la parte del flujo que cubre y
    // la flota cuya reserva comparte (-1 si no usa vehículo de reserva).
    double cambio_respaldo = NADA, parte_respaldo = 0.0;
    int flota_respaldo = -1;
    vector<int> registros;  // Registros horarios que cuentan lo que espera aquí.
    // Estado.
    vector<Amarre> amarres;
    int lotes_en_cola = 0;
    void sumar_espera(int amarre, int piezas) {
        esperando += piezas;
        amarres[amarre].esperando += piezas;
    }
    deque<int> bloqueados;
    int esperando = 0, libres = 0;
    int inact_libres = 0;
    double inact_desde = 0.0;
    bool esperando_medio = false;
    int pico_cola = 0;
    int fallos = 0, demoradas = 0;
    double bloqueo_ventana = 0.0, inactividad = 0.0, inactividad_sin_medio = 0.0;
    double preventivo_fijado = 0.0;
    double ocupado = 0.0;  // Lo que cuenta el reloj operativo de averías.
};

struct Persona {
    bool libre = true;
    int ubicacion = -1, entrante = -1;  // Unidad actual y la del relevo, si se conocen.
};

struct Grupo {
    int dotacion = 0;
    int presentes = 0;
    int libres = 0;
    deque<int> peticiones;
    vector<Persona> personas;  // Se guarda el estado desde la primera asignación.
    // Recurso que atiende cada persona mientras el grupo está completo; vacío si lo comparten.
    vector<int> puestos;
    double caminata = 0.0;
    int pico_cola = -1;
};

struct Nodo {
    int capacidad = -1;  // Sin límite si es negativa.
    int cuna = -1;       // Recurso en cuya cuna de cambio esperan las piezas que no caben.
    bool medido = false;
    int reservado = 0, entregado = 0, pico_reservado = 0, pico_entregado = 0;
    int ocupacion_medida = 0, pico_medido = -1;
};

struct Vehiculo {
    int nodo = 0;
    double trabajo_recarga = 0.0;
    bool ocupado = false;
    bool en_recarga = false;
    bool averiado = false;
    double averia_pendiente = 0.0;
    double espera_cargador_desde = 0.0;
    bool disponible() const { return !ocupado && !en_recarga && !averiado; }
};

struct Flota {
    int medios = -1;  // Sin límite si es negativo.
    double umbral_recarga = NADA;
    int cargadores = -1;  // Sin límite si es negativo.
    bool con_posicion = false;
    int ocupados = 0;
    int en_mision = 0;
    int en_recarga_actual = 0;
    int pico_recargas_simultaneas = 0;
    double uso = 0.0, desde = 0.0, trabajo_desde_recarga = 0.0;
    int recargas = 0;
    double tiempo_recarga = 0.0;
    double espera_cargador = 0.0;
    deque<int> cola_cargador;
    double tiempo_cargado = 0.0;
    double tiempo_devolucion_vacio = 0.0;
    double tiempo_aproximacion_vacia = 0.0;
    double tiempo_averia = 0.0;
    // Averías sorteadas sobre las horas en misión de toda la flota.
    Ley ley;
    SorteoAverias sorteo;
    int reservas = 0;  // Vehículos parados que sustituyen a uno averiado.
    double cambio_reserva = 0.0;
    int averiados = 0;
    double averiados_desde = 0.0;
    int libres_pos = 0;
    vector<Vehiculo> vehiculos;
    vector<vector<double>> t_vacio;  // ``[nodo_fisico_a][nodo_fisico_b]``.
    vector<int> conteo_vacio;        // ``[origen, destino]`` dentro de la ventana.
    auto conteos_vacio() {
        return std::mdspan<int, std::dextents<size_t, 2>>(conteo_vacio.data(), t_vacio.size(),
                                                          t_vacio.size());
    }
    auto conteos_vacio() const {
        return std::mdspan<const int, std::dextents<size_t, 2>>(conteo_vacio.data(), t_vacio.size(),
                                                                t_vacio.size());
    }
    int disponibles() const {
        if (!con_posicion) return medios < 0 ? 1 : std::max(0, medios - ocupados - averiados);
        return libres_pos;
    }
};

struct AveriaFlota {
    int flota, vehiculo;
    double inicio, duracion;
};

// Espera que acumula una cola según lo que le falta para salir.
enum Falta { AGRUPACION, SIN_MEDIO, SIN_DESTINO, SIN_NADA, FALTAS, NINGUNA = FALTAS };

struct Cola {
    int familia, paso, indice;
    int origen, destino, flota, carga;
    double ida, retorno, recogida, deposito, espera_destino;
    int recurso;
    bool final;
    double espera_max;  // Tras ella sale la carga incompleta; ausente si no hay límite.
    int tope_en_paso;   // Piezas desde que salen hacia este paso hasta que lo dejan; -1 sin límite.
    int registro = -1;
    // Posición y devolución obligatoria de vacíos (usados si la flota tiene matriz de vacío).
    int nodo_origen_fis = -1, nodo_destino_fis = -1, nodo_fin_vacio_fis = -1;
    double devolucion_vacio = 0.0;
    int pila_vacios = 0;
    int viajes_totales = 0;
    // Estado.
    deque<EnLote> piezas;
    int en_viaje = 0;
    double agrupando_desde = NADA;
    bool lista = false;  // Tiene al menos una carga completa.
    double esperas[FALTAS] = {};
    int motivo_trazado = NINGUNA;
    double desde_motivo = 0.0;
    int viajes = 0, pico = 0;
};

struct Viaje {
    int cola;
    int vehiculo = -1;
    int nodo_final_fis = -1;
    double trabajo_vehiculo = 0.0;
    vector<int> ids;
    bool cargado = false;  // Sus piezas aún no han llegado al final del tramo.
    int hitos = 0;         // Eventos que aún lo usan.
};

struct LoteAuditoria {
    double inicio = 0.0;
    bool en_ensayo = true, repetido = false;
    std::set<int> piezas;
};

struct Auditoria {
    int familia, equipo, cada;
    double equipo_s, tecnico_s;
    int conteo = 0;
    vector<LoteAuditoria> lotes;
};

struct Muestra {
    double desde;
    int auditoria, ordinal;
};

struct Retorno {
    int familia, paso_deteccion, paso_destino, cada;
    double demora;
    bool por_lote;
    int piezas = 0;
};

struct Retrabajo {
    int familia, paso;
    deque<vector<int>> grupos;  // Los que se apartaron juntos.
};

struct Turno {
    vector<int> bajas_grupo, bajas_tecnicos;
    vector<int> pausas_grupo;  // Personas cuya pausa no cubre nadie.
};

struct ParadaFijada {
    int unidad;
    double inicio, duracion;
    bool preventiva;
};

struct ParadaHecha {
    int unidad;
    double pedida, fin, duracion;
    bool preventiva;
};

struct FalloExplicito {
    int unidad;
    double inicio, reparacion;
};

struct Traza {
    int recurso, unidad, grupo, persona, nombre;
    bool es_prep;
    double solicitud, inicio, fin;
    bool anulada = false;
};

// Máximo por hora de lo que espera en una cola y, si procede, ante la máquina siguiente.
struct RegistroCola {
    int cola, maquina;
    int primera_hora = -1;
    vector<double> horas;
};

class Motor {
public:
    Motor(Lector& caso, PedirSorteos pedir, int replica, std::mutex* mutex_sorteos,
          Exponencial exponencial);
    void correr();
    void escribir(Escritor& salida);

private:
    // Caso.
    void leer_plantilla(Lector& caso);
    void leer_rutas(Lector& caso, bool desgaste);
    void leer_averias(Lector& caso);
    void leer_ley(Lector& caso, Ley& ley);
    void leer_flujos_averia(Lector& caso, SorteoAverias& s);
    void leer_manutencion(Lector& caso);
    void leer_cadenas(Lector& caso);
    void leer_laboratorio(Lector& caso);
    void leer_calendario(Lector& caso);

    // Eventos y sorteos.
    void programar(double instante, Clase clase, int p1, int p2, int p3, Accion accion, int a = 0,
                   int b = 0, int c = 0, double x = 0.0);
    void programar_hito(double instante, Clase clase, Accion accion, int indice = 0, int a = 0,
                        int b = 0, int c = 0, double x = 0.0);
    void programar_llegada(int familia, int ordinal);
    bool ejecutar(const Evento& e);
    double sortear(int flujo);
    double sortear_tiempo(int flujo, const Tiempo& tiempo);
    Paso& paso_de(int familia, int paso) { return familias[familia].ruta[paso]; }
    Pieza& pieza_de(const Unidad& u, const EnLote& e) { return familias[u.familia].piezas[e.id]; }

    // Máquinas.
    void fijar_estado(Unidad& u, Estado estado);
    void sincronizar_inactividad(Recurso& r);
    bool cabe(const Recurso& r) const;
    void crear(int familia, int id);
    void entrar(int familia, int id, int paso, double desde);
    void entrar_en_maquina(int familia, int id, int paso, double desde);
    void salir(int familia, int id);
    void finalizar(Familia& f, int id);
    void encolar(int familia, int id, int paso, double desde);
    void encolar_lote(int familia, int paso, vector<EnLote> piezas);
    void cerrar_lote(int familia, int paso);
    void arrancar(int recurso);
    Unidad* elegir_unidad(Recurso& r);
    void cambiar_amarre(const Recurso& r, Unidad& u);
    int campana_pendiente(const Unidad& u) const;
    void montar_amarre(Unidad& u, int amarre);
    int en_cuna(int recurso) const;
    bool puede_ceder(const Nodo& salida, const Unidad& u) const;
    void ocupar(Unidad& u);
    int iniciar_lotes(const Suboperacion& sub, const Unidad& u);
    void programar_paso(Unidad& u, double fin);
    void programar_fin(Unidad& u, double fin, Accion accion);
    void terminar(Unidad& u, bool bloqueada = false);
    void contabilizar_y_pasar(Unidad& u);
    void transferir(Unidad& u);
    void quitar_trabajo(Unidad& u);
    void apartar_lote(Unidad& u);
    void quitar_lote(Unidad& u);
    void avisar_sitio(const Paso& p);
    enum Motivo { RETENCION_LLENA = 4, SALIDA_LLENA, COLA_LLENA, PERSONAL, MANTENIMIENTO };
    void bloquear(Unidad& u, Motivo motivo, int requerido);
    void bloqueo_salida(Unidad& u, const Cola& q);
    double imputar_bloqueo(Unidad& u);
    double desbloquear(Unidad& u);
    void soltar_unidad(Unidad& u);
    void soltar_bloqueos(int recurso);
    void anotar_operacion(const Unidad& u, double desde, double hasta, int nombre);
    void imputar_piezas(const Unidad& u, double tiempo, double Pieza::* detalle = nullptr);
    void hecho_tramos(const Unidad& u, double& preparacion, double& proceso) const;
    void devengar_tramos(Unidad& u);

    // Personal.
    void suboperacion(Unidad& u);
    void avanzar_fases(Unidad& u);
    void iniciar_segmento(Unidad& u);
    void cerrar_visita(Unidad& u);
    bool puede_atender(const Grupo& g, int persona, int recurso) const;
    void solicitar(Unidad& u);
    bool elegir_persona(const Grupo& g, const Unidad& u, int& persona, double& viaje) const;
    void despachar_personal(int grupo);
    void asignar_persona(int grupo, Unidad& u, int persona, double viaje);
    void imputar_espera_personal(Unidad& u, double espera);
    void empezar_manual(Unidad& u, double viaje);
    void imputar_segmento(Unidad& u, double hecho);
    void soltar_persona(Unidad& u);
    double hecho_segmento(const Unidad& u) const;
    void terminar_segmento(Unidad& u);
    void abandonar_peticion(Unidad& u, bool despachar);
    void cerrar_suboperacion(Unidad& u);
    void partir_suboperacion(Unidad& u);
    bool queda_trabajo(const Unidad& u) const;
    void despertar_grupos();

    // Averías y mantenimiento.
    void programar_fallos();
    void programar_fallo(Unidad& u, double instante, double reparacion, int tipo = -1);
    bool sortear_fallo(const Ley& ley, SorteoAverias& s, double& ttf);
    void siguiente_fallo(Unidad& u);
    void preparar_fallo_operativo(Unidad& u);
    void programar_sonda(Unidad& u, double instante);
    void activar_reloj_operativo(Unidad& u, double limite = INFINITO);
    void pausar_reloj_operativo(Unidad& u);
    bool sondar_fallo(Unidad& u, int token);
    void fallar(Unidad& u, double reparacion, int tipo);
    TipoAveria* tipo_de(const Unidad& u);
    int sortear_especialidad(const TipoAveria* tipo);
    void detener(Unidad& u, double reparacion);
    void averiar_vacia(Unidad& u);
    void averiar_con_pieza(Unidad& u);
    void interrumpir_paso(Unidad& u);
    void interrumpir_atencion(Unidad& u);
    bool en_corte_comun(const Unidad& u) const;
    void pedir_mantenimiento(Unidad& u);
    void iniciar_reparacion(Unidad& u);
    double vuelta_con_respaldo(Unidad& u, double fin);
    void soltar_mantenedor(int tecnico);
    bool para_maquina(const PeticionTecnico& p) const;
    void encolar_peticion(const PeticionTecnico& p);
    int abrir_obra(const TipoAveria* tipo, double duracion);
    void seguir_obra(int obra);
    void pedir_trabajo(int obra);
    void empezar_trabajo(int obra);
    void terminar_trabajo(int obra);
    void terminar_obra(int obra);
    void imputar_espera_mantenimiento(Unidad& u);
    void cerrar_reparacion(Unidad& u, double duracion);
    void imputar_reparacion(Unidad& u, double duracion);
    bool imputar_averia_pieza(Unidad& u);
    void terminar_reparacion(Unidad& u, double duracion);
    void encadenar_parada(Unidad& u);
    void anotar_parada(Unidad& u, double duracion);
    void activar_parada(Unidad& u, double pedida, bool preventiva = false);
    void parar(Unidad& u, double duracion);
    struct Preventivo {
        int unidad;
        double pedido, duracion;
    };
    void pedir_preventivo(Unidad& u, double duracion);
    bool toca_preventivo(const Preventivo& p) const;
    void empezar_preventivo(const Preventivo& p);
    void reanudar(Unidad& u);
    void retirar_interrumpidas(Unidad& u);
    void sacar_piezas(Unidad& u, double apartado);
    int elegir_tecnico(int especialidad) const;
    bool tomar_tecnico(int& tecnico, int especialidad);
    void despachar_mantenedores();

    // Transporte.
    double en_ventana(double desde, double hasta) const;
    void actualizar_inactividad(Recurso& r, int nuevo);
    void aterrizar(int familia, int id, int paso);
    void cambiar_ocupados(Flota& f, int cantidad);
    void cambiar_averiados(Flota& f, int cantidad);
    void cerrar_agrupacion(Cola& q);
    void cerrar_agrupaciones();
    void reanudar_agrupacion(Cola& q);
    void vencer_espera(Cola& q);
    void contar_esperas();
    struct Situacion {
        int cola, carga, falta;
    };
    void clasificar();
    void fijar_esperas();
    bool admision_completa(const Familia& f) const;
    bool hay_piezas_antes(int familia, int paso, int indice) const;
    void cerrar_lotes_parciales();
    bool espera_vencida(const Cola& q) const;
    int carga_lista(const Cola& q) const;
    bool cabe_en_nodo(int nodo, int cantidad) const;
    bool respeta_tope(int familia, int paso, int cantidad) const;
    bool admite_recurso(int familia, int paso, int cantidad) const;
    bool destino_admite(const Cola& q, int cantidad) const;
    bool salida_admite(const Cola& q, int cantidad) const;
    void reservar(int nodo, int cantidad);
    void entregar(int nodo, int cantidad);
    void liberar(int nodo, int cantidad);
    void revisar_vaciado() {
        if (familias_completas) por_clasificar = true;
    }
    void encolar_tramo(int cola, int id);
    int abrir_viaje(int cola, int carga);
    double recargar(Flota& f, double trabajo);
    void despachar(int cola, int carga, int vehiculo = -1);
    void despachar_cargas();
    void descargar_bloqueadas();
    void programar_viaje(double instante, Clase clase, Accion accion, int viaje);
    void recoger(Viaje& v);
    void entregar_viaje(int viaje);
    void dejar_listo(int viaje);
    void retornar(int viaje);
    void iniciar_recarga_vehiculo(int flota, int vehiculo);
    void terminar_recarga_vehiculo(int flota, int vehiculo);
    void programar_averias_flota();
    void averiar_vehiculo(int flota, int vehiculo, double duracion);
    void apartar_vehiculo(int flota, int vehiculo);
    void iniciar_averia_vehiculo(int flota, int vehiculo, double duracion);
    void reponer_vehiculo(int flota, int vehiculo);
    bool gastar_vehiculo(Flota& f, double trabajo);
    void reparar_vehiculo(int flota, int vehiculo = -1);
    void sustituir_vehiculo(Obra& o);
    void terminar_obra_vehiculo(const Obra& o);
    void soltar_viaje(int viaje);
    int en_espera(int registro) const;
    void anotar_cola(int registro, int antes);

    // Laboratorio, retención y calidad.
    void auditar(int familia, int id, int paso);
    void despachar_muestras(bool forzar);
    void entregar_muestras(int traslado);
    void encolar_lab(int auditoria, int ordinal);
    void despachar_lab();
    void detener_cmm(double duracion);
    void terminar_ensayo(int auditoria, int ordinal);
    bool cabe_retencion(int familia, const vector<EnLote>& piezas) const;
    void soltar_bloqueos_retencion(int familia);
    int retorno_de_calidad(int familia, int paso, const EnLote* piezas, size_t n, bool por_lote);
    void poner_en_cuarentena(int retorno, vector<int> ids);
    void apartar(int familia, int paso_destino, double demora, vector<int> ids);
    void salir_de_cuarentena(int cuarentena);
    void despachar_retrabajos();
    void clasificar_salida(int familia, int id);

    // Calendario.
    void preparar_calendario();
    void activar();
    bool en_cierre(double instante) const;
    void revisar_pausa();
    void empezar_turno(double comienzo);
    void aplicar_bajas(double comienzo);
    void escalonar_pausas(int turno, int tramo);
    void abrir();
    void abrir(Unidad& u);
    void iniciar_solape();
    void programar_preventivo(double comienzo);
    bool planta_vacia() const;

    // Medida.
    void comprobar_conservacion();
    void comprobar_piezas(int familia);
    void comprobar_personal();
    void capturar_corte(double instante);
    void liquidar();
    void escribir_wip(Escritor& e) const;
    void escribir_familia(Escritor& e, const Familia& f) const;
    void escribir_manutencion(Escritor& e);

    // Datos del caso.
    PedirSorteos pedir_sorteos;
    int replica_lote;
    std::mutex* mutex_sorteos;
    Exponencial exponencial;
    double horizonte, limite_eventos;
    bool comprobar, conservar_operaciones, registrar_traza, registrar_eventos;
    int ciclos = 0;
    Escritor fases_ejecutadas, misiones, incidentes, bloqueos, colas_pieza, retenciones,
        esperas_transporte, laboratorio, ensayos, preventivos, causas, clasificaciones;
    bool con_personal, con_manutencion, con_turnos;
    vector<Familia> familias;
    vector<Recurso> recursos;
    vector<int> orden_alfabetico;
    vector<Grupo> grupos;
    vector<vector<double>> viaje_entre;  // Tiempo a pie entre máquinas ``[destino][origen]``.
    vector<double> cortes;
    int mantenedores = 1;
    vector<FalloExplicito> fallos_explicitos;
    double ventana_inicio = 0.0, ventana_fin = INFINITO;
    bool ultima_carga_parcial = false;
    double duracion_recarga = 0.0;
    double espera_max_despacho = NADA;
    int n_nodos_fisicos = 0;
    vector<AveriaFlota> averias_flota;
    double turno_s = 0.0, solape_s = 0.0;
    // La admisión para en ``pausa_inicio`` y la planta cierra en ``cierre_inicio``.
    double pausa_inicio = NADA, cierre_inicio = NADA, pausa_fin = NADA;
    vector<Turno> turnos;
    double pausa_sin_relevo = 0.0;
    vector<double> aperturas;
    vector<ParadaFijada> paradas_fijadas;
    bool verificar_reglaje = false, corte_cmm = false;
    double corte_electrico_inicio = NADA, corte_electrico_duracion = 0.0;
    bool con_cobertura = false;  // Mantenimiento por especialidades en vez de un grupo común.
    double reparto_mecanico = 0.0, desplazamiento_mantenedor = 0.0;
    double fin_preventivo = 0.0, duracion_bloque_preventivo = 0.0;
    int bloques_turno = 0;
    vector<int> orden_tecnicos[ESPECIALIDADES];
    int flujo_mantenimiento = -1, flujo_laboratorio = -1;
    vector<Auditoria> auditorias;
    vector<Retorno> retornos;
    int agrupacion_muestras = 1;
    double traslado_muestras = 0.0, atencion_cierre = 0.0, tasa_repeticion = 0.0;
    double calibracion_cada = NADA, calibracion_s = 0.0, averia_cmm_inicio = NADA,
           averia_cmm_s = 0.0;

    // Reloj.
    vector<Evento> eventos;
    int64_t secuencia = 0;
    double ahora = 0.0;
    double eventos_procesados = 0.0;
    vector<Flujo> flujos;

    // Estado de la planta.
    vector<Unidad> unidades;
    bool reparto_rotativo = false, reglaje_por_unidad = false;
    vector<vector<int>> contadores;  // Piezas por grupo de preparación.
    int creadas = 0, terminadas = 0;
    int familias_completas = 0;

    int fallos = 0;
    double reparacion_total = 0.0, espera_mantenimiento_total = 0.0;
    int mantenedores_ocupados = 0;
    deque<PeticionTecnico> cola_mant;  // Averías y paradas sin técnico.
    vector<Obra> obras;
    vector<int> obras_libres;
    deque<Preventivo> cola_preventivos;  // Vencidos cuya máquina sigue disponible.
    int bloques_preventivos = 0;         // Vencidos sin técnico.
    int tecnicos_libres[TECNICOS] = {};
    int bajas_tecnicos[TECNICOS] = {};
    double preventivo_ejecutado = 0.0;
    int fallos_especialidad[ESPECIALIDADES] = {};
    double espera_especialidad[ESPECIALIDADES] = {NADA, NADA, NADA, NADA};
    int pico_cola_mantenimiento = 0;
    vector<double> inicios_reparacion, fines_reparacion;
    vector<ParadaHecha> paradas_hechas;

    vector<Nodo> nodos;
    vector<Flota> flotas;
    vector<Cola> colas;
    vector<Viaje> viajes;
    vector<int> viajes_libres;
    vector<int> bloqueos_salida;
    bool por_clasificar = true;
    double contado_hasta = 0.0;
    vector<std::pair<int, int>> esperas_en_curso;  // ``(cola, falta)``.
    vector<Situacion> situaciones;
    vector<char> sin_medio_buf;
    vector<RegistroCola> registros;

    double caminata = 0.0;
    vector<Traza> trazas;
    int relevos = 0;
    bool solape_activo = false;

    vector<char> equipo_ocupado;
    vector<double> ocupacion_equipo;
    vector<int> cola_por_equipo, pico_por_equipo;
    bool tecnico_ocupado = false;
    deque<Muestra> cola_lab;
    vector<Muestra> bolsa;
    vector<vector<Muestra>> traslados;
    deque<int> traslados_pendientes;  // Esperan al técnico de laboratorio, que los lleva.
    int traslados_en_curso = 0, viajes_lab = 0, calibraciones = 0, calibraciones_pendientes = 0;
    int lotes_en_ensayo = 0, lotes_repetidos = 0, pico_lab = 0;
    double averia_cmm_pendiente = 0.0, tiempo_traslado_lab = 0.0, trabajo_tecnico = 0.0;
    vector<double> esperas_agrupacion_lab, esperas_lab, tiempos_liberacion;
    vector<int> bloqueos_retencion;

    struct Cuarentena {
        int familia, paso;
        vector<int> ids;
    };
    vector<Cuarentena> cuarentenas;
    vector<Retrabajo> retrabajos;  // En el orden en que se abrió cada destino.
    int en_cuarentena = 0, pico_cuarentena = 0;

    bool en_pausa = false;
    double fin_vaciado_pausa = NADA, fin_vaciado = NADA;

    int revisiones = 0;
    vector<int> libres_revision, peticiones_revision;
    vector<vector<char>> asignadas_revision;
    int capturas = 0;
    Escritor capturado;
};

}  // namespace simulador
