"""Reconstruye dónde está cada bastidor durante unos días de producción.

Une las misiones del piloto, una réplica del DES de muelles, la reposición y las expediciones en una sola historia
de bastidores identificados. Las misiones y los camiones conservan sus tiempos. Las carretillas se reparten aquí con
los ciclos publicados. Los tiempos van en segundos desde el inicio del primer día productivo.
"""

import heapq
import math
from bisect import bisect_right
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from itertools import batched, count

import numpy as np

import almacen_datos as datos
import comprobar_entregas_cliente as entregas
import comprobar_reposicion as reposicion
import dimensionar_muelles_des as muelles
import geometria_logistica as geometria
import modelo_rechazo_produccion as rechazo
from programacion_turnos import construir_calendario_anual_2025
from servicio_manutencion import INTRA

PIEZAS = entregas.PIEZAS_BASTIDOR
FAMILIAS = entregas.NOMBRES
DE_NOMBRE = {nombre: f for f, nombre in FAMILIAS.items()}
DIA_S, HORA_S = 86400, 3600
OP_IN = "SUP-01-07-OP-IN"
# Primera operación que saca piezas del bastidor de preformas.
CONSUMO = {"CUL": "CUL-01.1", "TAP": "TAP-01", "CIG": "OP-15"}
RETRACTILES = {"ENT": 1, "PT": 3}
PLAZAS_ESPERA = {"IN": (2, 3, 4, 1), "OUT": (1, 2, 3, 4)}
# Parte del ciclo de una carretilla en la que toma la carga y en la que la deja. El resto anda en vacío.
TOMA, DEJA = 0.4, 0.95
# Supuestos de la reconstrucción: vacíos que esperan al empezar en cada final de línea, llenos por familia
# en el suelo y antelación con la que se acerca un bastidor a su misión o a su cita.
VACIOS_FINAL = 3
LLENOS_INICIO = 5
ACERCAR_S = 1800
ACERCAR_VACIO_S = 180
PREPARAR_S = 3 * HORA_S
# Plazo para subir un bastidor desde la transferencia, y ciclos que faltan cuando un encargo ya no puede esperar
# a que se libere un hueco reservado. Cinco cubren las misiones que se juntan tras una parada.
GUARDAR_S = 900
URGE_CICLOS = 5
# Días anteriores al primero con los que se llega al equilibrio de la reposición.
PREVIOS = 3
SITIO_LLENOS = 3  # huecos libres de la transferencia que hacen falta para bajar un vacío
MARCHA_AGV_M_S = 1.2
MANEJO_AGV_S = 30
REINTENTO_S = 60
# Un pedido que sigue sin completarse tras este plazo sale con lo que haya y el resto se aplaza.
ESPERA_PEDIDO_S = 4 * HORA_S
COLUMNAS = ("bastidor", "toma_s", "deja_s", "origen", "destino", "medio", "unidad", "piezas", "ref")
# De dónde sale la hora de cada movimiento según su medio.
PROCEDENCIA = {
    "mision": "registrada por el simulador de planta",
    "contrapesada": "interpolada dentro de la cita del DES de muelles o calculada en los traslados a ALM-PT",
    "retractil": "calculada con el ciclo publicado de cada almacén",
    "agv": "sin registro: vuelta con un vacío a marcha nominal",
}
# Zonas de suelo: hacia dónde se llena cada calle y por qué extremo se vacía.
ZONAS = {"LLENOS": (1, min), "VACIOS": (1, min), "PEDIDO": (-1, min), "RETORNO": (-1, min)}


@dataclass
class Bastidor:
    k: int
    id: str
    circuito: str
    familia: str
    sitio: str
    piezas: int
    estado: str
    desde_s: float = 0.0
    reservado: bool = False


@dataclass
class Visita:
    """Camión con lo que trae, lo que se lleva y su paso por el recinto."""

    id: str
    camion: muelles.Camion
    familia: str
    trae: int
    lleva: int
    plazas: int = 22
    dentro: list = field(default_factory=list)
    por_subir: int | None = None
    servidos: int = 0
    espera: float = 0.0
    zona: str = ""
    aplazada: bool = False
    contrapesada: int | None = None
    admitido_s: float = 0.0
    conjunto: str = "convencional"
    fases: list = field(default_factory=list)

    @property
    def puerta(self):
        return f"{self.camion.flujo}-{self.camion.muelle_idx % 2 + 1}"

    @property
    def cita_s(self):
        return 60 * self.camion.cita_min

    def paso_s(self, sentido):
        """Segundos por bastidor al descargar (0) o al cargar (1), con la variación de su cita."""
        flujo = self.camion.flujo
        ritmo = self.camion.t_manip / muelles.MANIP_MIN[flujo]
        return 60 * ritmo * muelles.TIEMPOS_CITA_MIN[flujo][sentido] / muelles.BASTIDORES_CITA


@dataclass
class Tarea:
    """Encargo de una retráctil. ``bastidor`` solo se conoce al guardar; al sacar se elige el más antiguo."""

    tipo: str
    vence_s: float
    familia: str
    bastidor: Bastidor | None = None
    visita: Visita | None = None


def _muelles(jornada, camiones, escenario, rng_averias, dias):
    """El DES de muelles con la manipulación de cada cita y los traslados S-01 y S-02 hechos bastidor a bastidor
    en la jornada. Los conductores se cuentan en el DES para todo."""
    carga = muelles.cargas_auxiliares(muelles.leer_entradas_repositorio()["carga_residual_agv"])
    del carga["carga_out_por_camion_min"]  # S-01 y S-02
    return muelles.SimuladorMuelles(
        camiones,
        n_in=2,
        n_out=2,
        n_operarios=escenario.n_operarios,
        plazas_espera=len(PLAZAS_ESPERA["IN"]),
        dias_warmup=0,
        dias_medicion=dias,
        averias=(escenario, rng_averias),
        avisos=(jornada.llegar, jornada.empezar_cita, jornada.marchar),
        **carga,
    )


def camiones_replica(dias, escenario=muelles.ESCENARIOS[0], replica=0):
    """Camiones de una réplica del dimensionado y el generador de sus averías."""
    hijos = np.random.SeedSequence(muelles.SEMILLA).spawn(len(muelles.ESCENARIOS))
    semilla = hijos[muelles.ESCENARIOS.index(escenario)].spawn(muelles.REPLICAS_BASE)[replica]
    *s_camiones, s_averias = (np.random.default_rng(s) for s in semilla.spawn(4))
    return muelles.generar_camiones_campana(escenario, dias, *s_camiones), s_averias


def cantidades_citas(consumos, takt, dias):
    """Familia y ``(trae, lleva)`` de cada camión, y las existencias físicas de preforma al empezar.

    Cada entrada repone lo que falta hasta el nivel al autorizarla. Antes del primer día se supone el consumo
    nominal, para que las primeras citas vengan ya autorizadas.
    """
    fechas = construir_calendario_anual_2025()["fechas_abiertas"]
    cliente = entregas.dias_cliente()
    niveles, _, _ = reposicion.niveles_y_huecos()
    piezas = {f: [t for t, g in consumos if g == f] for f in FAMILIAS}
    del_dia = muelles.citas_dia()
    pedidos = {}
    for f in FAMILIAS:
        citas = [n for _, n in entregas.citas_anuales(f, cliente, fechas, 0.0)]
        por_dia = batched(citas, len(citas) // len(cliente), strict=True)
        pedidos |= {(f, dia): iter(c) for dia, c in zip(cliente, por_dia, strict=True)}
    familia, cantidad, autorizado, antes = {}, {}, {}, {}
    for vid in range(-PREVIOS * len(del_dia), dias * len(del_dia)):
        dia, viaje = divmod(vid, len(del_dia))
        v = del_dia[viaje]
        f = familia[vid] = DE_NOMBRE[v.familia]
        if v.flujo == "OUT":
            if dia >= 0 and (f, fechas[dia]) in pedidos:
                n = next(pedidos[f, fechas[dia]])
                cantidad[vid] = (n, n)
            continue
        t = dia * DIA_S + 60 * v.cita - reposicion.AVISO_H * HORA_S
        consumido = (
            bisect_right(piezas[f], t)
            if t >= 0
            else math.floor(t / (takt[f] if isinstance(takt, dict) else takt))
        ) // PIEZAS
        pide = min(reposicion.CARGA_MAX, max(0, consumido - autorizado.setdefault(f, consumido)))
        autorizado[f] += pide
        if vid < 0:
            antes[f] = autorizado[f]
        elif pide:
            cantidad[vid] = (pide, pide)
    existencias = {f: niveles[nombre] + antes[f] for f, nombre in FAMILIAS.items()}
    return familia, cantidad, existencias


def fases_visita(v, plaza, dura, entra):
    """Tramos seguidos de una visita que con plaza de espera entra en ``entra``. ``dura`` da los segundos de cada recorrido."""
    c, puerta = v.camion, v.puerta
    entrada = 60 * c.entrada_playa_min
    suf = "" if v.conjunto == "convencional" else f"_{v.conjunto}"
    if plaza:
        dentro = entra + dura["acceso"]
        tramos = [
            ("acceso", dentro, "acceso"),
            ("espera", entrada, f"espera/{plaza}"),
            ("maniobra", 60 * c.atraque_min, f"espera/{plaza}/{puerta}"),
        ]
        t = entra
    else:
        tramos = [
            ("acceso", entrada + dura[f"acceso{suf}"], f"acceso{suf}"),
            ("maniobra", 60 * c.atraque_min, f"directo{suf}/{puerta}"),
        ]
        t = entrada
    tramos += [
        ("preparacion", 60 * c.fin_setup_min, None),
        ("espera_conductor", 60 * c.inicio_manip_min, None),
        ("manipulacion", 60 * (c.inicio_manip_min + c.t_manip), None),
        ("cierre", 60 * c.listo_salida_min, None),
        ("listo", 60 * (c.salida_min - c.t_man_out), None),
        ("salida", 60 * c.salida_min, f"salida{suf}/{puerta}"),
    ]
    fases = []
    for nombre, fin, ruta in tramos:
        if fin > t + 1e-6:
            fases.append({"nombre": nombre, "inicio_s": t, "fin_s": fin, "ruta": ruta})
            t = fin
    return fases


def existencias_iniciales(preformas):
    """Bastidores de preforma, de terminado y vacíos de terminado al empezar el año, por familia."""
    traslado = datos.load(
        "data/fabricacion/resultados/traslado-vacios-alm-pt.json", pointer="/alm_pt"
    )
    terminado = datos.load(
        entregas.DESTINO, pointer="/series/cota_inferior_semilla_critica/cliente_valladolid_235"
    )
    return {
        f: (
            n,
            terminado[f]["stock_inicial_minimo_bastidores"],
            traslado["vacios_trasladados"] // len(FAMILIAS),
        )
        for f, n in preformas.items()
    }


def dar_fases(lista, dura):
    """Plaza de espera y fases de cada visita. Quien sale tiene prioridad y quien va a la espera entra después.
    Quien no llegaría a aparcar antes de su turno va a la puerta."""
    libre = Counter()
    salidas = sorted(
        (60 * (v.camion.salida_min - v.camion.t_man_out), 60 * v.camion.salida_min) for v in lista
    )
    out2 = [(v.admitido_s, 60 * v.camion.salida_min) for v in lista if v.puerta == "OUT-2"]
    directas = []
    for v in sorted(lista, key=lambda v: v.admitido_s):
        entrada = 60 * v.camion.entrada_playa_min
        plaza = entra = None
        for p in PLAZAS_ESPERA[v.camion.flujo]:
            camino = dura["acceso"] + dura[f"espera/{p}"]
            entra = v.admitido_s
            for sale, fuera in salidas:
                if sale < entra + camino and entra < fuera:
                    entra = fuera
            if libre[p] <= entra and entra + camino <= entrada:
                plaza, libre[p] = p, entrada
                break
        if (
            plaza is None
            and v.puerta == "OUT-1"
            and "directo_ems/OUT-1" in dura
            and not any(a < 60 * v.camion.salida_min and v.admitido_s < b for a, b in out2)
        ):
            directas.append(v)
        v.fases = fases_visita(v, plaza, dura, entra)

    # El dúo necesita el patio libre al maniobrar. Ya atracado, admite la salida
    # de IN-2 por el recorrido que rodea su tractora.
    for v in directas:
        inicio, fin = v.fases[0]["inicio_s"], v.fases[-1]["fin_s"]
        cruces = [
            f
            for otra in lista
            if otra is not v
            for f in otra.fases
            if f["ruta"] and f["inicio_s"] < fin and inicio < f["fin_s"]
        ]
        desvio = "salida_duo_aparcado/IN-2"
        admite_duo = all(
            f["ruta"] == "salida/IN-2"
            and desvio in dura
            and f["inicio_s"] >= 60 * v.camion.atraque_min
            and f["fin_s"] <= v.fases[-1]["inicio_s"]
            for f in cruces
        )
        v.conjunto = "duo" if admite_duo else "ems"
        v.fases = fases_visita(v, None, dura, None)
        if admite_duo:
            for f in cruces:
                f["ruta"] = desvio


class Jornada:
    """Historia de los bastidores desde el arranque hasta ``fin_s``, por eventos."""

    def __init__(
        self,
        misiones,
        consumos,
        caminos,
        takt,
        fin_s,
        escenario=muelles.ESCENARIOS[0],
        existencias=None,
        politica="preferente",
    ):
        self.t, self.fin_s, self.caminos = 0.0, fin_s, caminos
        self.eta = rechazo.calcular()["calidad_estimada"]
        self.cola, self.orden = [], count()
        self.bastidores, self.inicial = [], []
        self.cambios, self.movimientos, self.avisos = [], [], []
        self.vias, self.vias_vuelta = {}, {}
        self.sitios = geometria.huecos() | geometria.suelo()
        self.ocupa = {}  # sitio: bastidor que está en él o que va hacia él
        self.fuera = defaultdict(deque)
        self.guardados = defaultdict(list)
        self.taller, self.sin_vacio = defaultdict(deque), defaultdict(deque)
        self.adelantadas = Counter()
        self.numero, self.buenas, self.finales = Counter(), Counter(), Counter()
        reservados = geometria.transferencias()
        contiguos = geometria.transferencias_contiguas()
        self.interfaz = {k: reservados[k] + contiguos[k] for k in reservados}
        self.reservados = {h for grupo in reservados.values() for h in grupo}
        self.calles = defaultdict(lambda: defaultdict(list))
        for s in geometria.suelo():
            zona, calle, _ = s.split("/")
            self.calles[zona][calle].append(s)
        if politica not in ("cercania", "preferente", "fija"):
            raise ValueError(politica)
        self.politica = politica
        self.lejos, self.libres, self.sector = {}, defaultdict(list), {}
        self.sin_hueco = set()
        self._ordenar_huecos()
        almacenes = datos.load(INTRA, pointer="/desglose_cargas_y_flujos/almacenes_5n")
        self.ciclo = {
            (z, lado): almacenes[f"alm_{z.lower()}"][f"ciclo_simple_{nombre}_s"]
            for z in RETRACTILES
            for lado, nombre in (("muelle", "muelle"), ("taller", "este_taller"))
        }
        flujos = datos.load(INTRA, pointer="/desglose_cargas_y_flujos/flujos_od_medidos")
        self.ciclo_out = next(f["tiempo_ciclo_s"] for f in flujos if f["id"] == "S-01")
        self.retractil = {(z, k + 1): 0.0 for z, n in RETRACTILES.items() for k in range(n)}
        self.tareas = {z: [] for z in RETRACTILES}
        self.traslados = {"S-01": deque(), "S-02": deque()}
        self.zonas_pedido = {}
        self.cola_pedidos = []
        self.contrapesada = dict.fromkeys(range(1, muelles.CONDUCTORES_TURNO + 1), 0.0)
        # Un día más que la historia, para que los últimos camiones no salgan a un recinto vacío.
        dias = math.ceil(fin_s / DIA_S) + 1
        familia, cantidades, preformas = cantidades_citas(consumos, takt, dias)
        camiones, averias = camiones_replica(dias, escenario)
        por_dia = len(muelles.citas_dia())
        # Los camiones sin cita de algunos escenarios no traen bastidores de esta historia.
        citados = sorted((c for c in camiones if not c.es_sin_cita), key=lambda c: c.vid)
        self.visitas = {
            c.vid: Visita(
                f"{c.flujo}-{k // por_dia + 1:02d}-{k % por_dia // 2 + 1:02d}",
                c,
                familia[k],
                *cantidades[k],
            )
            for k, c in enumerate(citados)
            if k in cantidades
        }
        self.saldo = (
            Counter()
        )  # bastidores aplazados de cada familia, que salen con sus citas siguientes
        self.en_recinto = set()
        vienen = [v.camion for v in self.visitas.values()]
        self.muelles = _muelles(self, vienen, escenario, averias, dias)
        self._poblar(existencias or existencias_iniciales(preformas))
        self._programar(misiones, consumos)

    # Preparación
    def _ordenar_huecos(self):
        """Los huecos de almacenamiento se llenan empezando por los más cercanos a las dos interfaces."""
        transferencia = {h for grupo in self.interfaz.values() for h in grupo}
        self.almacenes = geometria.almacenes()
        centro = defaultdict(list)
        for (zona, _), grupo in self.interfaz.items():
            centro[zona].append(np.mean([self.sitios[h][:2] for h in grupo[:2]], axis=0))
        for h, (x, y, z, _) in self.sitios.items():
            zona = h.split("/")[0]
            if zona in RETRACTILES and h not in transferencia:
                cerca = sum(abs(x - a) + abs(y - b) for a, b in centro[zona])
                # La horquilla sube a menos de la cuarta parte de la velocidad a la que anda.
                self.lejos[h] = float(cerca + 4 * z)
                grupo = "comun"
                if self.politica != "cercania":
                    _, pasillo, lado, columna, _ = h.split("/")
                    par = int(pasillo) - (lado == "S")
                    if zona == "ENT":
                        if par <= len(FAMILIAS):
                            grupo = tuple(FAMILIAS)[par - 1]
                    else:
                        pares = self.almacenes[zona]["pares"] // len(FAMILIAS)
                        grupo = tuple(FAMILIAS)[(par - 1) // pares]
                        if int(columna) == self.almacenes[zona]["columnas"]:
                            grupo += "-Q"
                        elif (par - 1) % pares == 0 and lado == "N":
                            grupo += "-V"
                        elif self.politica == "preferente" and int(columna) == 1:
                            grupo = "comun"
                self.sector[h] = zona, grupo
                heapq.heappush(self.libres[self.sector[h]], (self.lejos[h], h))

    def _poblar(self, existencias):
        for f, (preformas, llenos, vacios) in existencias.items():
            for i in range(preformas):
                sitio = self.hueco_suelo("LLENOS", f) if i < LLENOS_INICIO else self.hueco("ENT", f)
                self.nuevo("preforma", f, sitio, PIEZAS, "libre")
            for _ in range(llenos):
                self.nuevo("terminado", f, self.hueco("PT", f), PIEZAS, "libre")
            for _ in range(vacios):
                self.nuevo("terminado", f, self.hueco("PT", f, "vacio"))
            for _ in range(VACIOS_FINAL):
                self.taller["final", f].append(self.nuevo("terminado", f, "TALLER/FINAL"))

    def _programar(self, misiones, consumos):
        for m in misiones:
            if m["recogida_s"] >= self.fin_s:
                continue
            f, t = m["familia"], m["recogida_s"]
            if m["origen"] == OP_IN:
                self.en(t, self.recibir, m)
            elif m["origen"] == "ALM-ENT":
                self.en(t - ACERCAR_S, self.encargar, "ENT", Tarea("sacar", t, f))
                self.en(t, self.abastecer, m)
            elif m["destino"] == "ALM-PT":
                self.en(t, self.terminar, m)
                self.en(
                    m["entrega_s"] - ACERCAR_VACIO_S,
                    self.encargar,
                    "PT",
                    Tarea("vacio", m["entrega_s"], f),
                )
            else:
                self.en(t, self.a_linea, m)
        for t, f in consumos:
            if t < self.fin_s:
                self.en(t, self.consumir, f)
        for v in self.visitas.values():
            if v.camion.flujo == "OUT":
                self.en(v.cita_s - PREPARAR_S, self.pedir, v)

    # Eventos y sitios
    def en(self, t, hacer, *args):
        heapq.heappush(self.cola, (max(t, self.t), next(self.orden), hacer, args))

    def correr(self):
        """Avanza a la vez los muelles, que cuentan en minutos, y los movimientos de bastidores."""
        while True:
            suyo = self.cola[0][0] if self.cola else math.inf
            muelle = 60 * self.muelles.siguiente_t
            if min(suyo, muelle) >= self.fin_s:
                break
            if muelle <= suyo:
                self.t = max(self.t, muelle)
                self.muelles.avanzar()
            else:
                self.t, _, hacer, args = heapq.heappop(self.cola)
                hacer(*args)
            self.repartir()
        return self

    def avisar(self, clase, familia, ref):
        self.avisos.append((self.t, clase, familia, str(ref)))

    def nuevo(self, circuito, familia, sitio, piezas=0, estado="vacio"):
        if sitio is None:
            raise ValueError(f"Sin hueco inicial para {circuito} {familia}")
        self.numero[circuito, familia] += 1
        nombre = f"{circuito[0].upper()}-{familia}-{self.numero[circuito, familia]:04d}"
        b = Bastidor(len(self.bastidores), nombre, circuito, familia, sitio, piezas, estado)
        self.bastidores.append(b)
        self.inicial.append((sitio, piezas, estado))
        if sitio in self.sitios:
            self.ocupa[sitio] = b
            self.apuntar(b)
        return b

    def anotar(self, b, **valores):
        for k, v in valores.items():
            setattr(b, k, v)
        self.cambios.append((self.t, b.k, b.sitio, b.piezas, b.estado))
        self.apuntar(b)

    def apuntar(self, b):
        """Deja un bastidor guardado al alcance de quien lo busque por su estado."""
        if b.sitio in self.lejos:
            cola = self.guardados[b.sitio.split("/")[0], b.familia, b.estado]
            heapq.heappush(cola, (b.desde_s, b.k))

    def mover(self, b, toma_s, deja_s, destino, medio, unidad, ref, al_dejar=None):
        """El bastidor pasa al medio en ``toma_s`` y a su destino, reservado desde ahora, en ``deja_s``."""
        if destino in self.sitios:
            if destino in self.ocupa:
                raise ValueError(f"{destino} ya está ocupado")
            self.ocupa[destino] = b
        b.reservado = True
        fila = (b.k, toma_s, deja_s, b.sitio, destino, medio, unidad, b.piezas, str(ref))

        def tomar():
            self.movimientos.append(fila)
            if self.ocupa.get(b.sitio) is b:
                del self.ocupa[b.sitio]
                if b.sitio in self.lejos:
                    heapq.heappush(
                        self.libres[self.sector[b.sitio]], (self.lejos[b.sitio], b.sitio)
                    )
            self.anotar(b, sitio=f"{medio}/{unidad}")

        def dejar():
            self.anotar(b, sitio=destino, desde_s=self.t, reservado=False)
            if al_dejar:
                al_dejar(b)

        self.en(toma_s, tomar)
        self.en(deja_s, dejar)

    def hueco(self, zona, familia, estado="libre"):
        grupos = (familia, "comun")
        if zona == "PT" and self.politica != "cercania":
            if estado == "no_apto":
                grupos = (familia + "-Q",)
            elif estado == "vacio":
                grupos = (familia + "-V",)
        for grupo in grupos:
            cola = self.libres[zona, grupo]
            if cola:
                return heapq.heappop(cola)[1]
        return None

    def hueco_suelo(self, zona, familia):
        """Siguiente sitio de una calle de la familia o, si no hay, de la primera calle vacía.

        Los llenos y los retornos se mezclan, porque van al almacén por orden de llegada.
        """
        sentido, _ = ZONAS[zona.split("-")[0]]
        vacia = None
        for calle in self.calles[zona].values():
            orden = calle[::sentido]
            dentro = [i for i, s in enumerate(orden) if s in self.ocupa]
            if not dentro:
                vacia = vacia or orden[0]
            elif dentro[-1] + 1 < len(orden) and (
                not zona.startswith(("VACIOS", "PEDIDO"))
                or all(self.ocupa[orden[i]].familia == familia for i in dentro)
            ):
                return orden[dentro[-1] + 1]
        return vacia

    def tomar_suelo(self, zona, familia):
        """El que lleva más tiempo entre los que quedan accesibles en cada calle."""
        _, extremo = ZONAS[zona.split("-")[0]]
        accesibles = []
        for calle in self.calles[zona].values():
            quedan = [
                i
                for i, s in enumerate(calle)
                if s in self.ocupa and not (self.ocupa[s].reservado and self.ocupa[s].sitio == s)
            ]
            if quedan:
                sitio = calle[extremo(quedan)]
                b = self.ocupa[sitio]
                if b.sitio == sitio and familia in (None, b.familia):
                    accesibles.append(b)
        return min(accesibles, key=lambda b: (b.desde_s, b.k), default=None)

    def transferencia(self, zona, lado, urge, vacio=False):
        """Un hueco de la interfaz. Los contiguos a los reservados solo se usan si el bastidor no puede esperar.

        Los vacíos no pasan de la mitad de los huecos ni ocupan los últimos libres. Si los llenaran, no se podría
        dejar el lleno que se los lleva.
        """
        huecos = self.interfaz[zona, lado]
        if vacio and sum(h not in self.ocupa for h in huecos) < SITIO_LLENOS:
            return None
        for h in huecos[1 if vacio else 0 :: 2 if vacio else 1]:
            if h not in self.ocupa:
                if h in self.reservados:
                    return h
                if urge:
                    self.avisar("transferencia", None, h)
                    return h
        return None

    def en_transferencia(self, zona, lado, familia, vacio):
        listos = [
            b
            for h in self.interfaz[zona, lado]
            if (b := self.ocupa.get(h))
            and b.sitio == h
            and not b.reservado
            and b.familia == familia
            and (b.piezas == 0) == vacio
        ]
        return min(listos, key=lambda b: b.desde_s, default=None)

    # Retráctiles
    def encargar(self, zona, tarea):
        self.tareas[zona].append(tarea)

    def guardar(self, b):
        self.encargar(b.sitio.split("/")[0], Tarea("guardar", self.t + GUARDAR_S, b.familia, b))

    def _almacenado(self, zona, familia, estado):
        """El más antiguo de los guardados que no tiene ya un encargo."""
        cola = self.guardados[zona, familia, estado]
        while cola:
            desde_s, k = cola[0]
            b = self.bastidores[k]
            if b.sitio in self.lejos and not b.reservado and b.desde_s == desde_s:
                return b
            heapq.heappop(cola)
        return None

    def _empezar(self, zona, unidad, tarea):
        """Intenta hacer una tarea. No se empieza sin bastidor ni sin sitio donde dejarlo."""
        lado = "taller" if tarea.tipo in ("sacar", "vacio") else "muelle"
        if tarea.tipo == "guardar":
            b = tarea.bastidor
            lado = next(la for (z, la), g in self.interfaz.items() if z == zona and b.sitio in g)
            destino = self.hueco(zona, b.familia, b.estado)
            clave = (zona, b.k, b.desde_s)
            if not destino and clave not in self.sin_hueco:
                self.sin_hueco.add(clave)
                self.avisar("espacio", b.familia, b.id)
        else:
            urge = tarea.vence_s - self.t < URGE_CICLOS * self.ciclo[zona, lado]
            b = self._almacenado(zona, tarea.familia, "vacio" if tarea.tipo == "vacio" else "libre")
            destino = b and self.transferencia(zona, lado, urge, tarea.tipo == "vacio")
        if not destino:
            return False
        c = self.ciclo[zona, lado]
        self.retractil[zona, unidad] = self.t + c
        ref, al_dejar = tarea.tipo, None
        if tarea.visita:
            ref = tarea.visita.id
            al_dejar = lambda b: self.al_pedido(b, tarea.visita)  # noqa: E731
        elif tarea.tipo == "vacio":
            al_dejar = self.vacio_listo
        self.mover(
            b,
            self.t + TOMA * c,
            self.t + DEJA * c,
            destino,
            "retractil",
            f"{zona}-{unidad}",
            ref,
            al_dejar,
        )
        self.en(self.t + c, lambda: None)
        return True

    def repartir(self):
        """Da a cada carretilla libre lo que antes vence de lo que ya se puede hacer."""
        for (zona, unidad), libre in self.retractil.items():
            if libre <= self.t and self.tareas[zona]:
                hechas = set()
                for tarea in sorted(self.tareas[zona], key=lambda x: x.vence_s):
                    clave = (tarea.tipo, tarea.familia, id(tarea.bastidor))
                    if clave in hechas:
                        continue
                    if self._empezar(zona, unidad, tarea):
                        self.tareas[zona].remove(tarea)
                        break
                    hechas.add(clave)
        # Los traslados del almacén los hace quien no está en un camión ni en su pausa.
        for k, libre in self.contrapesada.items():
            if libre <= self.t and self.muelles.queda_conductor() and (hasta := self._trasladar(k)):
                self.contrapesada[k] = hasta
                self.muelles.trasladar(hasta / 60)
                self.en(hasta, lambda: None)

    # Misiones de los AGV
    def por_mision(self, m, b, destino, al_dejar=None):
        self.vias[m["id"]] = self.via(m, b.sitio, destino)
        self.mover(
            b, m["recogida_s"], m["entrega_s"], destino, "mision", str(m["id"]), m["id"], al_dejar
        )

    def via(self, m, origen, destino):
        """Camino de la misión, con sus extremos llevados al sitio del bastidor."""
        nodos = [tuple(p) for p in self.caminos[f"{m['origen']}/{m['destino']}"]]
        if m["origen"] == OP_IN:
            (x0, y0), (x1, y1) = self.sitios[origen][:2], self.sitios[destino][:2]
            frente, troncal = 73.9, 90.2
            return [
                (x0, y0),
                (x0, frente),
                (22.6, frente),
                (22.6, troncal),
                (x1, troncal),
                (x1, y1),
            ]
        if origen in self.sitios:
            nodos = self._desde_troncal(nodos, origen)
        if destino in self.sitios:
            nodos = self._desde_troncal(nodos[::-1], destino)[::-1]
        return nodos

    def _desde_troncal(self, nodos, sitio):
        """Cambia el primer nodo, que es el acceso del almacén, por el sitio y su salida al troncal.

        Se entra al hueco por el pasillo, porque el montante cierra la cabecera de la fila.
        """
        zona, pasillo, *_ = sitio.split("/")
        x, fondo = self.sitios[sitio][:2]
        y = geometria.pasillo_y(self.almacenes[zona], int(pasillo))
        troncal = nodos[0][0]
        nodos = nodos[1:]
        while (
            len(nodos) > 1 and nodos[1][0] == troncal and (nodos[0][1] - y) * (nodos[1][1] - y) < 0
        ):
            nodos = nodos[1:]
        return [
            (x, fondo),
            (x, y),
            (troncal, y),
            *(nodos if nodos[0] != (troncal, y) else nodos[1:]),
        ]

    def recibir(self, m):
        # Si no hay ninguno accesible de la familia del viaje, sale el que lleva más tiempo en el suelo.
        b = self.tomar_suelo("LLENOS", m["familia"]) or self.tomar_suelo("LLENOS", None)
        destino = self.transferencia("ENT", "muelle", True)
        if not b or not destino:
            return self.avisar("espacio" if b else "material", m["familia"], f"misión {m['id']}")
        self.por_mision(m, b, destino, self.guardar)

    def abastecer(self, m):
        f = m["familia"]
        b = self.en_transferencia("ENT", "taller", f, False)
        if not b:
            return self.avisar("material", f, f"misión {m['id']}")
        al_llegar = self.taller["recepcion", f].append
        self.por_mision(m, b, "TALLER/" + m["destino"].split(":")[0], al_llegar)

    def a_linea(self, m):
        f = m["familia"]
        if not self.taller["recepcion", f]:
            return self.avisar("material", f, f"misión {m['id']}")
        b = self.taller["recepcion", f].popleft()

        def dejar(b):
            self.taller["linea", f].append(b)
            for _ in range(self.adelantadas.pop(f, 0)):
                self.consumir(f)
            if self.taller["vacios", f]:
                sitio = self.hueco_suelo("VACIOS", f)
                if not sitio:
                    return self.avisar("espacio", f, "VACIOS")
                self.por_vuelta(self.taller["vacios", f].popleft(), m, sitio, self.sitios[sitio])

        self.por_mision(m, b, "TALLER/" + m["destino"].split(":")[0], dejar)

    def via_vuelta(self, m, origen, destino):
        """Camino ilustrativo de vuelta con un vacío, desde su sitio real hasta su destino."""
        nodos = [tuple(p) for p in self.caminos[f"{m['origen']}/{m['destino']}"][::-1]]
        if origen in self.sitios:
            pts = self._desde_troncal(nodos, origen)
        else:
            x1, y1 = self.sitios[destino][:2]
            # Entrada al carril de vacíos por la cabecera Este desde TRUNK-MID1 (x = 44.9 m).
            troncal_x = 44.9
            pts = [*nodos, (troncal_x, nodos[-1][1]), (troncal_x, y1), (x1, y1)]
        limpios = [pts[0]]
        for p in pts[1:]:
            if math.hypot(p[0] - limpios[-1][0], p[1] - limpios[-1][1]) > 1e-3:
                limpios.append(p)
        return limpios

    def por_vuelta(self, b, m, destino, hasta, cola=None):
        """Vuelta de una misión con un vacío. El motor solo registra cuándo queda libre el vehículo, así que se hace
        a marcha nominal y, si el vacío estaba listo a tiempo, no acaba más tarde."""
        desde = self.sitios.get(b.sitio) or self.caminos[f"{m['origen']}/{m['destino']}"][-1]
        anda = (abs(hasta[0] - desde[0]) + abs(hasta[1] - desde[1])) / MARCHA_AGV_M_S
        t = self.t + MANEJO_AGV_S
        fin = t + anda + MANEJO_AGV_S
        if m["retorno_s"] > t:
            fin = min(fin, m["retorno_s"])
        self.vias_vuelta[m["id"]] = (t, fin, m["flota"], self.via_vuelta(m, b.sitio, destino))
        al_dejar = None if cola is None else cola.append
        self.mover(b, t, fin, destino, "agv", str(m["id"]), m["id"], al_dejar)

    def consumir(self, f):
        # Una pieza que viajó suelta entra antes que su bastidor. Se descuenta en cuanto este llega a la línea.
        linea = self.taller["linea", f]
        if not linea:
            self.adelantadas[f] += 1
            return
        b = linea[0]
        self.anotar(b, piezas=b.piezas - 1, estado="libre" if b.piezas > 1 else "vacio")
        if not b.piezas:
            self.taller["vacios", f].append(linea.popleft())

    def terminar(self, m):
        f = m["familia"]
        destino = self.transferencia("PT", "taller", True)
        if not self.taller["final", f]:
            return self.avisar("material", f, f"misión {m['id']}")
        if not destino:
            # El lleno espera cargado a que haya sitio.
            self.avisar("espacio", f, f"misión {m['id']}")
            tarde = {k: m[k] + REINTENTO_S for k in ("recogida_s", "entrega_s")}
            return self.en(tarde["recogida_s"], self.terminar, m | tarde)
        b = self.taller["final", f].popleft()
        # Las no aptas se juntan hasta llenar un bastidor, así que cada uno lleva solo un estado.
        self.finales[f] += PIEZAS
        n = self.finales[f]
        buenas = math.floor(n * self.eta) - entregas.muestras_destructivas(f, n)
        apto = buenas - self.buenas[f] >= PIEZAS
        self.buenas[f] += PIEZAS * apto
        self.anotar(b, piezas=PIEZAS, estado="libre" if apto else "no_apto")

        def dejar(b):
            self.guardar(b)
            vacio = self.en_transferencia("PT", "taller", f, True)
            if vacio:
                self.a_final(vacio, m)
            else:
                self.sin_vacio[f].append(m)

        self.por_mision(m, b, destino, dejar)

    def vacio_listo(self, b):
        """Se lo lleva el AGV que dejó un lleno sin encontrar vacío. Los demás esperan al siguiente lleno."""
        if self.sin_vacio[b.familia]:
            self.a_final(b, self.sin_vacio[b.familia].popleft())

    def a_final(self, b, m):
        """El AGV que ha dejado un lleno vuelve al final de línea con un vacío."""
        final = self.taller["final", b.familia]
        self.por_vuelta(
            b, m, "TALLER/FINAL", self.caminos[f"{m['origen']}/{m['destino']}"][0], final
        )

    # Camiones y contrapesadas
    def llegar(self, t_min, vid):
        self.t = 60 * t_min
        v = self.visitas[vid]
        v.admitido_s = self.t
        self.en_recinto.add(vid)
        entra = v.camion.flujo == "IN"
        # Quien entrega se lleva los vacíos listos que le quepan, aunque traiga menos llenos.
        listos = self.vacios_listos(v.familia) if entra else v.lleva
        v.plazas = 22 if max(v.trae, listos) <= 22 else reposicion.CARGA_MAX
        circuito = "preforma" if entra else "terminado"
        for i in range(v.trae):
            pool = self.fuera[circuito, v.familia]
            b = pool.popleft() if pool else self.nuevo(circuito, v.familia, "FUERA")
            sitio = f"CAMION/{v.id}/{i}"
            if entra:
                self.anotar(b, sitio=sitio, piezas=PIEZAS, estado="retenido")
            else:
                self.anotar(b, sitio=sitio, piezas=0, estado="vacio")
            v.dentro.append(b)

    def vacios_listos(self, familia):
        return sum(
            b.familia == familia and b.sitio == s
            for s, b in self.ocupa.items()
            if s.startswith("VACIOS/")
        )

    def marchar(self, t_min, vid):
        self.t = 60 * t_min
        v = self.visitas[vid]
        self.en_recinto.remove(vid)
        for b in v.dentro:
            self.anotar(b, sitio="FUERA")
            self.fuera[b.circuito, b.familia].append(b)

    def pedir(self, v):
        """Encola el pedido y lo baja a una zona libre por orden de cita."""
        if v.aplazada:
            return
        self.cola_pedidos.append(v)
        self._asignar_pedidos()

    def _asignar_pedidos(self):
        self.cola_pedidos = [v for v in self.cola_pedidos if not v.aplazada and not v.zona]
        for z in ("PEDIDO-1", "PEDIDO-2"):
            if z in self.zonas_pedido or not self.cola_pedidos:
                continue
            v = min(self.cola_pedidos, key=lambda x: (x.cita_s, x.id))
            self.cola_pedidos.remove(v)
            v.zona = z
            self.zonas_pedido[z] = v
            aplazados = min(self.saldo[v.familia], reposicion.CARGA_MAX - v.lleva)
            self.saldo[v.familia] -= aplazados
            v.lleva += aplazados
            for _ in range(v.lleva):
                self.encargar("PT", Tarea("pedido", v.cita_s, v.familia, visita=v))

    def al_pedido(self, b, v):
        """Un bastidor bajado para un pedido que ya se ha cerrado vuelve a su hueco."""
        if v.aplazada:
            self.guardar(b)
        else:
            self.traslados["S-01"].append((b, v))

    def cerrar_pedido(self, v):
        """Lo que no ha llegado a tiempo deja de prepararse y queda para las citas siguientes."""
        self.avisar("aplazado", v.familia, v.id)
        self.saldo[v.familia] += v.lleva - v.servidos
        v.aplazada = True
        self.tareas["PT"] = [x for x in self.tareas["PT"] if x.visita is not v]
        suyos = [x for x in self.traslados["S-01"] if x[1] is v]
        self.traslados["S-01"] = deque(x for x in self.traslados["S-01"] if x[1] is not v)
        for b, _ in suyos:
            self.guardar(b)

    def _trasladar(self, k):
        """Lleva un bastidor del pedido a su zona o un vacío del cliente al almacén. Da la hora a la que acaba."""
        destino = None
        if self.traslados["S-01"]:
            b, v = self.traslados["S-01"][0]
            destino, tipo = self.hueco_suelo(v.zona, v.familia), "S-01"
        if not destino and self.traslados["S-02"]:
            b, tipo = self.tomar_suelo(self.traslados["S-02"][0], None), "S-02"
            destino = b and self.transferencia("PT", "muelle", False, True)
        if not destino:
            return None
        self.traslados[tipo].popleft()
        c = self.ciclo_out
        self.mover(
            b,
            self.t + TOMA * c,
            self.t + DEJA * c,
            destino,
            "contrapesada",
            str(k),
            tipo,
            None if tipo == "S-01" else self.guardar,
        )
        return self.t + c

    def empezar_cita(self, t_min, vid):
        self.t = 60 * t_min
        self.servir(self.visitas[vid])

    def servir(self, v):
        """Un bastidor de la cita: primero baja lo que trae y luego sube lo que se lleva."""
        if v.contrapesada is None:
            v.contrapesada = next(
                (k for k, libre in self.contrapesada.items() if libre <= self.t), None
            )
            if v.contrapesada is None:
                return self.en(min(self.contrapesada.values()), self.servir, v)
            self.contrapesada[v.contrapesada] = math.inf
        entra = v.camion.flujo == "IN"
        if v.por_subir is None and v.dentro:
            if entra:
                zonas = ("LLENOS",)
            else:
                zonas = sorted(("RETORNO-1", "RETORNO-2"), key=lambda z: z[-1] != v.puerta[-1])
            destino = next((s for z in zonas if (s := self.hueco_suelo(z, v.familia))), None)
            if not destino:
                # El camión espera en el muelle a que quepa su carga.
                return self._esperar(v, "espacio")
            return self._mover_cita(v, v.dentro.pop(), destino, 0, self._descargado)
        if v.por_subir is None:
            v.por_subir = min(self.vacios_listos(v.familia), v.plazas) if entra else v.lleva
        if v.servidos < v.por_subir:
            b = (
                self.tomar_suelo("VACIOS" if entra else v.zona, v.familia)
                if entra or v.zona
                else None
            )
            if b:
                v.servidos += 1
                sitio = f"CAMION/{v.id}/{v.servidos - 1}"
                return self._mover_cita(v, b, sitio, 1, v.dentro.append)
            en_camino = v.zona and any(
                s in self.ocupa for calle in self.calles[v.zona].values() for s in calle
            )
            if not entra and (en_camino or self.t < v.cita_s + ESPERA_PEDIDO_S):
                return self._esperar(v, "pedido")
            if not entra:
                self.cerrar_pedido(v)
        self.zonas_pedido.pop(v.zona, None)
        self._asignar_pedidos()
        self.contrapesada[v.contrapesada] = self.t
        self.muelles.acabar(self.t / 60, v.camion)
        return None

    def _esperar(self, v, motivo):
        """Mientras espera, su conductor sigue con los traslados, que son los que hacen sitio y bajan el pedido."""
        if not v.espera:
            self.avisar(motivo, v.familia, v.id)
        sigue = self._trasladar(v.contrapesada) or self.t + REINTENTO_S
        v.espera += sigue - self.t
        self.en(sigue, self.servir, v)

    def _mover_cita(self, v, b, destino, sentido, al_dejar):
        paso = v.paso_s(sentido)
        self.mover(
            b,
            self.t + TOMA * paso,
            self.t + DEJA * paso,
            destino,
            "contrapesada",
            str(v.contrapesada),
            v.id,
            al_dejar,
        )
        self.en(self.t + paso, self.servir, v)

    def _descargado(self, b):
        if b.circuito == "preforma":
            self.en(self.t + reposicion.LIBERACION_H * HORA_S, self.liberar, b)
        else:
            self.traslados["S-02"].append(b.sitio.split("/")[0])

    def liberar(self, b):
        self.anotar(b, estado="libre")


def visitas_completas(jornada, cierre_s, dura):
    """Visitas que ya han salido, con sus fases. Las que entran antes del cierre tienen que haber acabado."""
    dentro = [jornada.visitas[k] for k in jornada.en_recinto]
    if faltan := sorted(v.id for v in dentro if v.admitido_s < cierre_s):
        raise ValueError(f"Siguen en el recinto al acabar la historia: {faltan}")
    lista = [v for v in jornada.visitas.values() if v.camion.salida_min]
    dar_fases(lista, dura)
    return lista


def tablas(jornada, inicio_s, fin_s, dura):
    """Lo ocurrido en ``[inicio_s, fin_s)``: apertura, movimientos, cambios y visitas para el visor."""
    apertura = [list(e) for e in jornada.inicial]
    cambios = []
    for t, k, *estado in jornada.cambios:
        if t < inicio_s:
            apertura[k] = estado
        elif t < fin_s:
            cambios.append([t, k, *estado])
    movimientos = [m for m in jornada.movimientos if m[1] < fin_s and m[2] > inicio_s]
    en_mision = {int(m[8]) for m in movimientos if m[5] == "mision"}
    en_agv = {int(m[8]) for m in movimientos if m[5] == "agv"}
    return {
        "bastidores": [[b.id, b.circuito, b.familia] for b in jornada.bastidores],
        "sectores": {h: grupo for h, (_, grupo) in jornada.sector.items()},
        "apertura": apertura,
        "movimientos": [list(COLUMNAS), *map(list, movimientos)],
        "cambios": cambios,
        "vias": [[i, via] for i, via in jornada.vias.items() if i in en_mision],
        "vueltas": [[i, *datos_v] for i, datos_v in jornada.vias_vuelta.items() if i in en_agv],
        "camiones": [
            {
                "id": v.id,
                "flujo": v.camion.flujo,
                "puerta": v.puerta,
                "plazas": v.plazas,
                "conjunto": v.conjunto,
                "familia": v.familia,
                "trae": v.trae,
                "lleva": v.servidos,
                "cita_s": v.cita_s,
                "llegada_s": 60 * v.camion.llegada_min,
                "admision_s": v.admitido_s,
                "fases": v.fases,
            }
            for v in visitas_completas(jornada, fin_s, dura)
            if v.fases[0]["inicio_s"] < fin_s and v.fases[-1]["fin_s"] > inicio_s
        ],
        "avisos": [a for a in jornada.avisos if inicio_s <= a[0] < fin_s],
        "procedencia": PROCEDENCIA,
    }
