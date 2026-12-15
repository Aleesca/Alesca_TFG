"""Simulación determinista de las rutas de culata, tapa y cigüeñal.

El motor usa ``heapq``. No añade dependencias. Los tiempos salen de los
registros que leen ``vista_entradas_fabricacion`` y ``vista_balance_fabricacion``.

La corrida de contraste no adopta como dato de planta el transporte, el tamaño
de los buffers, la mano de obra, el laboratorio, el rechazo, ``OP-95`` ni el
enfriamiento exterior de ``OP-80``. La preparación se cobra una vez por lote
de piezas en cada grupo, con contador de planta: 9.000 no es múltiplo de
unidades por lote, y un contador por máquina cambiaría los segundos por pieza.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from heapq import heappop, heappush
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[3]
CUL = "data/fabricacion/tiempos-ruta-estudio.json"
TAP = "data/fabricacion/resultados/balance-tapa.json"
CIG = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
RECUENTO = "data/fabricacion/resultados/recuento-puestos.json"

FAMILIAS = ("CUL", "TAP", "CIG")
_RANGO_FAMILIA = {f: i for i, f in enumerate(FAMILIAS)}
ENTRADAS_CONTRASTE = 9000
CIERRE, FIN, APERTURA, LLEGADA = 0, 1, 2, 3
LIBRE, OCUPADA, CERRADA, BLOQUEADA = 0, 1, 2, 3
_EVENTO_OBSOLETO = object()


@dataclass(frozen=True)
class Suboperacion:
    """Tramo que no suelta la unidad. El proceso es el del ciclo publicado."""

    id: str
    proceso_s: float
    preparacion_s: float
    lote_preparacion: int
    grupo: str


@dataclass(frozen=True)
class Paso:
    """Identifica el recurso, el tamaño de lote y las suboperaciones de un paso."""

    recurso: str
    piezas_ciclo: int
    suboperaciones: tuple[Suboperacion, ...]


@dataclass(frozen=True)
class Llegadas:
    """Define una secuencia regular de entradas de una familia."""

    familia: str
    piezas: int
    intervalo_s: float
    inicio_s: float = 0.0


@dataclass(frozen=True)
class Parada:
    """Intervalo semicerrado ``[inicio_s, fin_s)`` en el que la unidad no toma trabajo."""

    recurso: str
    inicio_s: float
    fin_s: float
    unidad: int | None = None


@dataclass
class Resultado:
    """Agrupa piezas, tiempos y trazas de una ejecución determinista."""

    terminadas: dict[str, int]
    en_curso: int
    makespan_s: float
    proceso_s: dict[str, float]
    preparacion_s: dict[str, float]
    bloqueo_s: dict[str, float]
    espera_media_s: dict[str, float]
    formacion_media_s: dict[str, float]
    intervalos: dict[tuple[str, int], tuple[tuple[str, float, float, int], ...]]

    def segundos_por_pieza(self, recurso: str, piezas: int) -> float:
        """Divide el proceso y la preparación acumulados entre las piezas indicadas."""
        return (self.proceso_s[recurso] + self.preparacion_s[recurso]) / piezas


@dataclass
class _Unidad:
    """Conserva el estado y el trabajo de una unidad individual del parque."""

    _estado: int = LIBRE
    inicio: float = 0.0
    fin_trabajo: float = 0.0
    preparacion: float = 0.0
    proceso: float = 0.0
    bloqueo_desde: float = 0.0
    cerrar_hasta: float | None = None
    trabajo: tuple | None = None
    retenida: tuple | None = None
    _recurso: _Recurso | None = field(default=None, repr=False, compare=False)

    @property
    def estado(self) -> int:
        """Devuelve el estado actual de la unidad."""
        return self._estado

    @estado.setter
    def estado(self, valor: int) -> None:
        """Actualiza el estado y mantiene sincronizado el contador de libres."""
        anterior = self._estado
        if valor == anterior:
            return
        self._estado = valor
        recurso = self._recurso
        if recurso is not None:
            if anterior == LIBRE:
                recurso.libres -= 1
                recurso._sync_inactivo()
            elif valor == LIBRE:
                recurso.libres += 1
                recurso._sync_inactivo()


@dataclass
class _Recurso:
    """Conserva las unidades, colas y contadores de un recurso del parque."""

    unidades: int
    cola_max: int | None
    nombre: str = ""
    cola: list = field(default_factory=list)
    formando: dict = field(default_factory=dict)
    contadores: dict = field(default_factory=dict)
    parque: list = field(default_factory=list)
    bloqueados: list = field(default_factory=list)
    proceso_s: float = 0.0
    preparacion_s: float = 0.0
    bloqueo_s: float = 0.0
    libres: int = 0
    _esperando: int = 0
    _inact_libres: int = 0
    _inact_desde: float = 0.0
    _on_inact: object = field(default=None, repr=False, compare=False)

    def __post_init__(self):
        """Crea una instancia de estado por cada unidad del recurso."""
        self.parque = [_Unidad(_recurso=self) for _ in range(self.unidades)]
        self.libres = self.unidades

    def _sync_inactivo(self) -> None:
        """Notifica al motor si cambia el número de unidades libres sin cola."""
        if self._on_inact is not None:
            nuevo = self.libres if not self.cola and self.libres else 0
            if nuevo != self._inact_libres:
                self._on_inact(self, nuevo)

    def esperando(self) -> int:
        """Cuenta piezas en cola o en formación de lote."""
        return self._esperando

    def hay_libre(self, ahora: float) -> bool:
        """Comprueba si una unidad libre puede admitir trabajo en ese instante."""
        return any(
            unidad.estado == LIBRE
            and (unidad.cerrar_hasta is None or unidad.cerrar_hasta <= ahora)
            for unidad in self.parque
        )

    def cabe(self, ahora: float) -> bool:
        """Comprueba el espacio de espera o el acceso directo con cola nula."""
        if self.cola_max is None:
            return True
        if self.esperando() < self.cola_max:
            return True
        return self.cola_max == 0 and self.esperando() == 0 and self.hay_libre(ahora)

    def tomar_libre(self) -> int | None:
        """Devuelve el índice de la primera unidad libre o None."""
        for indice, unidad in enumerate(self.parque):
            if unidad.estado == LIBRE:
                return indice
        return None


def _inicios_de_lote(contador: int, piezas: int, lote: int) -> int:
    """Cuenta índices ``[contador, contador + piezas)`` que abren lote."""
    if lote <= 0 or piezas <= 0:
        return 0
    resto = contador % lote
    primero = contador if resto == 0 else contador + (lote - resto)
    if primero >= contador + piezas:
        return 0
    return 1 + (contador + piezas - 1 - primero) // lote


class Motor:
    """Cola de eventos con desempate total. El cierre de calendario precede al fin."""

    def __init__(self, rutas, parque, cola_max=None):
        """Inicializa rutas, recursos, calendario de eventos y contabilidad de piezas."""
        self.rutas = rutas
        self.recursos = {
            nombre: _Recurso(
                unidades, None if cola_max is None else cola_max.get(nombre), nombre
            )
            for nombre, unidades in parque.items()
        }
        self.piezas: dict[tuple[str, int], dict] = {}
        self.eventos: list = []
        self.secuencia = 0
        self.ahora = 0.0
        self.creadas = 0
        self.terminadas = dict.fromkeys(FAMILIAS, 0)
        self.eventos_procesados = 0
        self._comprobar = False
        self._total_llegadas = {}
        self._envolver_eventos = False
        self._conservar_intervalos = True

    def programar(self, instante, clase, familia, identificador, paso, accion, args=None):
        """Encola una acción con sus claves de prioridad, desempate y argumentos opcionales."""
        self.secuencia += 1
        heappush(
            self.eventos,
            (
                instante,
                clase,
                _RANGO_FAMILIA.get(familia, -1),
                identificador,
                paso,
                self.secuencia,
                accion,
                args,
            ),
        )

    def correr(
        self, llegadas, paradas=(), *, comprobar=False, limite_eventos=2_000_000
    ):
        """Procesa los eventos y devuelve las métricas al detenerse el reloj."""
        self._comprobar = comprobar
        self._total_llegadas = {llegada.familia: llegada.piezas for llegada in llegadas}
        for llegada in llegadas:
            self._programar_llegada(llegada, 0)
        for parada in paradas:
            self._programar_parada(parada)
        eventos_heap = self.eventos
        pop = heappop
        obsoleto = _EVENTO_OBSOLETO
        envolver = self._envolver_eventos
        activar = self._activar if envolver else None
        eventos = 0
        while eventos_heap:
            eventos += 1
            if eventos > limite_eventos:
                raise RuntimeError("La corrida superó el límite de eventos")
            ev = pop(eventos_heap)
            if envolver and len(ev) == 8:
                self.ahora = ev[0]
                args = ev[7]
                ev[6](*args) if args is not None else ev[6]()
                activar()
            else:
                ahora_previa = self.ahora
                self.ahora = ev[0]
                args = ev[7] if len(ev) == 8 else None
                res = ev[6](*args) if args is not None else ev[6]()
                if res is obsoleto:
                    self.ahora = ahora_previa
            if comprobar:
                self._conservacion()
        self.eventos_procesados = eventos
        en_curso = self.creadas - sum(self.terminadas.values())
        return self._resultado(en_curso)

    def _ejecutar_llegada(self, llegada, ordinal, instante):
        """Crea la pieza y programa la siguiente llegada de la serie."""
        self._crear(llegada.familia, ordinal, instante)
        self._programar_llegada(llegada, ordinal + 1)

    def _programar_llegada(self, llegada, ordinal):
        """Programa la siguiente entrada de la serie si quedan piezas."""
        if ordinal >= llegada.piezas:
            return
        instante = llegada.inicio_s + ordinal * llegada.intervalo_s
        self.programar(
            instante,
            LLEGADA,
            llegada.familia,
            ordinal,
            0,
            self._ejecutar_llegada,
            (llegada, ordinal, instante),
        )

    def _programar_parada(self, parada):
        """Programa el cierre de la unidad indicada o de todo el recurso."""
        if parada.fin_s <= parada.inicio_s:
            raise ValueError("La parada no tiene duración positiva")
        indices = (
            range(self.recursos[parada.recurso].unidades)
            if parada.unidad is None
            else (parada.unidad,)
        )
        for indice in indices:

            def cerrar(parada=parada, indice=indice):
                self._cerrar(parada.recurso, indice, parada.fin_s)

            self.programar(parada.inicio_s, CIERRE, "", -1, indice, cerrar)

    def _crear(self, familia, identificador, instante):
        """Registra una pieza nueva y la envía al primer paso de su ruta."""
        self.creadas += 1
        self.piezas[(familia, identificador)] = {
            "llegada": instante,
            "fin": None,
            "sobre_recurso": 0.0,
            "formacion": 0.0,
            "ops": [] if self._conservar_intervalos else (),
        }
        self._entrar(familia, identificador, 0, instante)

    def _entrar(self, familia, identificador, paso, lista_desde):
        """Da entrada a una pieza, forma su lote o registra el final de la ruta."""
        ruta = self.rutas[familia]
        if paso >= len(ruta):
            ficha = self.piezas[(familia, identificador)]
            ficha["fin"] = self.ahora
            self.terminadas[familia] += 1
            return
        recurso = self.recursos[ruta[paso].recurso]
        if not recurso.cabe(self.ahora):
            raise RuntimeError(
                "Entrada sin hueco: el bloqueo tiene que retener la unidad"
            )
        clave = (familia, paso)
        grupo = recurso.formando.setdefault(clave, [])
        grupo.append((identificador, lista_desde))
        recurso._esperando += 1
        if len(grupo) < ruta[paso].piezas_ciclo and not self._debe_cerrar_lote_parcial(
            familia, paso
        ):
            return
        piezas = tuple(recurso.formando.pop(clave))
        for identificador_lote, desde in piezas:
            self.piezas[(familia, identificador_lote)]["formacion"] += (
                self.ahora - desde
            )
        recurso.cola.append((familia, paso, piezas))
        if len(recurso.cola) == 1:
            recurso._sync_inactivo()
        self._arrancar(ruta[paso].recurso)

    def _debe_cerrar_lote_parcial(self, familia, paso):
        """Indica si un lote incompleto en formación corresponde a la cola final."""
        return False

    def _arrancar(self, nombre):
        """Asigna los trabajos pendientes a las unidades libres del recurso."""
        recurso = self.recursos[nombre]
        while recurso.cola and (indice := recurso.tomar_libre()) is not None:
            familia, paso, piezas = recurso.cola.pop(0)
            recurso._esperando -= len(piezas)
            if not recurso.cola:
                recurso._sync_inactivo()
            self._ocupar(nombre, indice, familia, paso, piezas)
            self._soltar_bloqueos(nombre)

    def _ocupar(self, nombre, indice, familia, paso, piezas):
        """Reserva una unidad y programa el fin de su preparación y proceso."""
        recurso = self.recursos[nombre]
        definicion = self.rutas[familia][paso]
        preparacion = 0.0
        proceso = 0.0
        cursor = 0.0
        tramos = []
        for sub in definicion.suboperaciones:
            contador = recurso.contadores.get(sub.grupo, 0)
            cobro = (
                _inicios_de_lote(contador, len(piezas), sub.lote_preparacion)
                * sub.preparacion_s
            )
            recurso.contadores[sub.grupo] = contador + len(piezas)
            inicio = cursor
            cursor += cobro
            fin_prep = cursor
            cursor += sub.proceso_s
            preparacion += cobro
            proceso += sub.proceso_s
            tramos.append((sub.id, inicio, fin_prep, cursor))
        unidad = recurso.parque[indice]
        unidad.estado = OCUPADA
        unidad.inicio = self.ahora
        unidad.fin_trabajo = self.ahora + cursor
        unidad.preparacion = preparacion
        unidad.proceso = proceso
        unidad.trabajo = (familia, paso, piezas, tramos)
        self.programar(
            unidad.fin_trabajo,
            FIN,
            familia,
            piezas[0][0],
            paso,
            lambda nombre=nombre, indice=indice: self._terminar(nombre, indice),
        )

    def _terminar(self, nombre, indice):
        """Contabiliza el trabajo y transfiere el lote o lo retiene por bloqueo."""
        recurso = self.recursos[nombre]
        unidad = recurso.parque[indice]
        familia, paso, piezas, tramos = unidad.trabajo
        recurso.preparacion_s += unidad.preparacion
        recurso.proceso_s += unidad.proceso
        duracion = unidad.preparacion + unidad.proceso
        conservar = self._conservar_intervalos and tramos
        piezas_map = self.piezas
        if duracion != 0.0 or conservar:
            for identificador, _desde in piezas:
                ficha = piezas_map[(familia, identificador)]
                if duracion != 0.0:
                    ficha["sobre_recurso"] += duracion
                if conservar:
                    ops = ficha["ops"]
                    inicio_u = unidad.inicio
                    for identificador_op, inicio, _fin_prep, fin in tramos:
                        ops.append(
                            (
                                identificador_op,
                                inicio_u + inicio,
                                inicio_u + fin,
                                indice,
                            )
                        )
        unidad.trabajo = None
        destino = (
            self.rutas[familia][paso + 1].recurso
            if paso + 1 < len(self.rutas[familia])
            else None
        )
        if destino is not None and not self.recursos[destino].cabe(self.ahora):
            unidad.estado = BLOQUEADA
            unidad.bloqueo_desde = self.ahora
            unidad.retenida = (familia, paso, piezas)
            self.recursos[destino].bloqueados.append((nombre, indice))
            return
        self._soltar_unidad(nombre, indice)
        for identificador, _desde in piezas:
            self._entrar(familia, identificador, paso + 1, self.ahora)
        self._arrancar(nombre)
        self._soltar_bloqueos(nombre)

    def _soltar_unidad(self, nombre, indice):
        """Libera la unidad o la mantiene cerrada si sigue en parada."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.cerrar_hasta is not None and self.ahora < unidad.cerrar_hasta:
            unidad.estado = CERRADA
            return
        unidad.estado = LIBRE
        unidad.cerrar_hasta = None

    def _soltar_bloqueos(self, nombre):
        """Desbloquea los lotes retenidos cuando el destino vuelve a admitirlos."""
        recurso = self.recursos[nombre]
        while recurso.bloqueados and recurso.cabe(self.ahora):
            origen, indice = recurso.bloqueados.pop(0)
            unidad = self.recursos[origen].parque[indice]
            familia, paso, piezas = unidad.retenida
            espera = self.ahora - unidad.bloqueo_desde
            self.recursos[origen].bloqueo_s += espera
            for identificador, _desde in piezas:
                self.piezas[(familia, identificador)]["sobre_recurso"] += espera
            unidad.retenida = None
            self._soltar_unidad(origen, indice)
            for identificador, _desde in piezas:
                self._entrar(familia, identificador, paso + 1, self.ahora)
            self._arrancar(origen)
            self._soltar_bloqueos(origen)

    def _cerrar(self, nombre, indice, fin):
        """Activa una parada y programa la reapertura sin cortar el ciclo en curso."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.cerrar_hasta is not None and self.ahora < unidad.cerrar_hasta:
            raise ValueError(f"Paradas solapadas en {nombre} unidad {indice}")
        if unidad.estado == LIBRE:
            unidad.estado = CERRADA
            unidad.cerrar_hasta = fin
        elif unidad.estado in (OCUPADA, BLOQUEADA):
            unidad.cerrar_hasta = fin
        else:
            raise ValueError(
                f"No se puede cerrar {nombre} unidad {indice} en estado {unidad.estado}"
            )
        self.programar(
            fin,
            APERTURA,
            "",
            -1,
            indice,
            lambda nombre=nombre, indice=indice: self._abrir(nombre, indice),
        )

    def _abrir(self, nombre, indice):
        """Restablece la disponibilidad y despacha la cola si la unidad queda libre."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.estado in (OCUPADA, BLOQUEADA):
            if unidad.cerrar_hasta is not None and self.ahora >= unidad.cerrar_hasta:
                unidad.cerrar_hasta = None
            return
        if unidad.estado != CERRADA:
            return
        unidad.estado = LIBRE
        unidad.cerrar_hasta = None
        self._arrancar(nombre)
        self._soltar_bloqueos(nombre)

    def _conservacion(self):
        """Verifica el recuento de piezas y que la ocupación respete el parque."""
        en_cola = sum(recurso.esperando() for recurso in self.recursos.values())
        en_maquina = 0
        for recurso in self.recursos.values():
            for unidad in recurso.parque:
                if unidad.trabajo is not None:
                    en_maquina += len(unidad.trabajo[2])
                elif unidad.retenida is not None:
                    en_maquina += len(unidad.retenida[2])
        total = sum(self.terminadas.values()) + en_cola + en_maquina
        if total != self.creadas:
            raise RuntimeError(
                f"No se conservan las piezas: {self.creadas} creadas y {total} contadas"
            )
        for recurso in self.recursos.values():
            ocupadas = sum(
                unidad.estado in (OCUPADA, BLOQUEADA) for unidad in recurso.parque
            )
            if ocupadas > recurso.unidades:
                raise RuntimeError("Hay más unidades ocupadas que el parque")

    def _resultado(self, en_curso):
        """Construye el resumen de tiempos y la traza de las piezas terminadas."""
        espera = dict.fromkeys(FAMILIAS, 0.0)
        formacion = dict.fromkeys(FAMILIAS, 0.0)
        cuentas = dict.fromkeys(FAMILIAS, 0)
        intervalos = {}
        conservar = self._conservar_intervalos
        for (familia, identificador), ficha in self.piezas.items():
            if ficha["fin"] is None:
                continue
            cuentas[familia] += 1
            espera[familia] += ficha["fin"] - ficha["llegada"] - ficha["sobre_recurso"]
            formacion[familia] += ficha["formacion"]
            if conservar:
                intervalos[(familia, identificador)] = tuple(ficha["ops"])
        return Resultado(
            terminadas=dict(self.terminadas),
            en_curso=en_curso,
            makespan_s=self.ahora,
            proceso_s={
                nombre: recurso.proceso_s for nombre, recurso in self.recursos.items()
            },
            preparacion_s={
                nombre: recurso.preparacion_s
                for nombre, recurso in self.recursos.items()
            },
            bloqueo_s={
                nombre: recurso.bloqueo_s for nombre, recurso in self.recursos.items()
            },
            espera_media_s={
                familia: (
                    espera[familia] / cuentas[familia] if cuentas[familia] else 0.0
                )
                for familia in FAMILIAS
            },
            formacion_media_s={
                familia: (
                    formacion[familia] / cuentas[familia] if cuentas[familia] else 0.0
                )
                for familia in FAMILIAS
            },
            intervalos=intervalos,
        )


def simular(rutas, parque, llegadas, paradas=(), cola_max=None, *, comprobar=False):
    """Ejecuta una configuración cerrada. ``parque`` es el número de unidades por recurso."""
    motor = Motor(rutas, parque, cola_max)
    for paso in (item for ruta in rutas.values() for item in ruta):
        if paso.recurso not in motor.recursos:
            raise KeyError(paso.recurso)
        if paso.piezas_ciclo < 1:
            raise ValueError(paso.recurso)
    return motor.correr(llegadas, paradas, comprobar=comprobar)


def _sub(identificador, proceso, preparacion, lote, grupo):
    """Construye una suboperación con su preparación y el grupo que la comparte."""
    return Suboperacion(identificador, proceso, preparacion, lote, grupo)


def _paso(recurso, piezas, suboperaciones):
    """Construye un paso preservando el orden de sus suboperaciones."""
    return Paso(recurso, piezas, tuple(suboperaciones))


def construir_referencia(raiz: Path | None = None):
    """Lee el parque condicionado y separa los amarres que el registro agrupa."""
    raiz = ROOT if raiz is None else raiz
    culata = datos.load(raiz / CUL)
    tapa = datos.load(raiz / TAP)
    ciguenal = datos.load(raiz / CIG)
    recuento = datos.load(raiz / RECUENTO)
    programa = ciguenal["programa"]
    if programa["horas_nominales_anuales"] != recuento["horas_nominales_comunes"]:
        raise ValueError("Los calendarios no comparten apertura")
    intervalo = (
        programa["horas_nominales_anuales"]
        * 3600
        / programa["entradas_anuales_hipotesis"]
    )
    por_id = {op["id"]: op for op in culata["operaciones"]}
    grupos = recuento["preparaciones_culata_hipotesis"]

    def culata_paso(ids, recurso):
        ops = [por_id[identificador] for identificador in ids]
        grupo = next(item for item in grupos if item["operaciones"] == ids)
        if grupo["recurso"] != recurso:
            raise ValueError(recurso)
        return _paso(
            recurso,
            1,
            [
                _sub(
                    "+".join(ids),
                    sum(op["ocupacion_s_ciclo"] for op in ops),
                    grupo["preparacion_s_lote"],
                    grupo["piezas_lote_preparacion"],
                    f"{recurso}:{grupo['caso']}",
                )
            ],
        )

    escenario = next(
        item
        for item in tapa["comparativa_escenarios_TAP_01"]
        if item["escenario"] == 1
    )
    if escenario["estado"] != "escenario_activo_validado_des":
        raise ValueError("TAP-01 E1 no figura como escenario activo validado")
    lote_tapa = tapa["campana_preparacion_piezas_hipotesis"]
    finales = {op["id"]: op for op in tapa["operaciones_finales_hipotesis"]}

    def tapa_paso(identificador, proceso, preparacion, piezas):
        return _paso(
            finales[identificador]["recurso"]
            if identificador != "TAP-01"
            else "centro_tapa",
            piezas,
            [
                _sub(
                    identificador,
                    proceso,
                    preparacion,
                    lote_tapa,
                    f"tapa:{identificador}",
                )
            ],
        )

    def cig_sub(op):
        return _sub(
            op["op"],
            op["ciclo_estacion_s"],
            op["prep_lote_s"],
            op["lote_prep"],
            f"{op['recurso']}:{op['op']}",
        )

    operaciones = {op["op"]: op for op in ciguenal["operaciones"]}
    parque = {
        puesto["recurso"]: puesto["unidades_con_calidad_y_disponibilidad_hipotesis"]
        for puesto in recuento["puestos"]
    }
    for puesto in ciguenal["puestos_funcionales"]:
        parque[puesto["recurso"]] = puesto["unidades_condicionadas_eta_A"]
    rutas = {
        "CUL": [
            culata_paso(["CUL-R"], "recepcion"),
            culata_paso(["CUL-01.1"], "centro_culata"),
            culata_paso(["CUL-01.2", "CUL-01.3", "CUL-01.4"], "centro_culata"),
            culata_paso(["CUL-01.5G", "CUL-01.5C"], "centro_culata"),
            culata_paso(["CUL-02"], "banco_culata"),
            culata_paso(["CUL-03"], "lavadora_culata"),
            culata_paso(["CUL-04"], "metrologia_culata"),
        ],
        "TAP": [
            tapa_paso(
                "TAP-R",
                finales["TAP-R"]["ciclo_s"],
                finales["TAP-R"]["preparacion_s_campana"],
                1,
            ),
            tapa_paso(
                "TAP-01", escenario["ciclo_s"], tapa["preparacion_centro_s_campana"], 1
            ),
            tapa_paso(
                "TAP-02",
                finales["TAP-02"]["ciclo_s"],
                finales["TAP-02"]["preparacion_s_campana"],
                1,
            ),
            tapa_paso(
                "TAP-03",
                finales["TAP-03"]["ciclo_s"],
                finales["TAP-03"]["preparacion_s_campana"],
                4,
            ),
            tapa_paso(
                "TAP-04",
                finales["TAP-04"]["ciclo_s"],
                finales["TAP-04"]["preparacion_s_campana"],
                1,
            ),
        ],
        "CIG": [
            _paso("recepcion_ciguenal", 1, [cig_sub(operaciones["OP-10"])]),
            _paso("torno_pistas_OP20", 1, [cig_sub(operaciones["OP-20"])]),
            _paso(
                "turn_mill_OP30_40_50",
                1,
                [cig_sub(operaciones[op]) for op in ("OP-30", "OP-40", "OP-50")],
            ),
            _paso("centro_taladrado_OP60_110", 1, [cig_sub(operaciones["OP-60"])]),
            _paso("celda_induccion_OP70", 1, [cig_sub(operaciones["OP-70"])]),
            _paso("horno_revenido_OP80", 36, [cig_sub(operaciones["OP-80"])]),
            _paso("rectificadora_cbn_OP90", 1, [cig_sub(operaciones["OP-90"])]),
            _paso("torno_extremos_OP100", 1, [cig_sub(operaciones["OP-100"])]),
            _paso("centro_taladrado_OP60_110", 1, [cig_sub(operaciones["OP-110"])]),
            _paso("desbarbado_lavado_OP120", 1, [cig_sub(operaciones["OP-120"])]),
            _paso("equilibradora_OP130", 1, [cig_sub(operaciones["OP-130"])]),
            _paso("control_final_OP140", 1, [cig_sub(operaciones["OP-140"])]),
        ],
    }
    cargas = _cargas_modelo(rutas)
    publicadas = _cargas_publicadas(recuento, ciguenal)
    return {
        "intervalo_s": intervalo,
        "entradas_anuales": programa["entradas_anuales_hipotesis"],
        "rutas": {familia: tuple(pasos) for familia, pasos in rutas.items()},
        "parque": parque,
        "carga_modelo_s": cargas,
        "carga_publicada_s": publicadas,
        "espera_tapa_publicada_s": tapa["residencia_fisica_serie_s"][
            "TAP_03_espera_formacion_lote_3_intervalos_s"
        ],
        "estado_tap01": escenario["estado"],
    }


def _cargas_modelo(rutas):
    """Suma por recurso la carga equivalente con proceso y preparación prorrateados."""
    cargas = {}
    for ruta in rutas.values():
        for paso in ruta:
            for sub in paso.suboperaciones:
                cargas[paso.recurso] = cargas.get(paso.recurso, 0.0) + (
                    sub.proceso_s / paso.piezas_ciclo
                    + sub.preparacion_s / sub.lote_preparacion
                )
    return cargas


def _cargas_publicadas(recuento, ciguenal):
    """Reúne las cargas por recurso de los registros de las tres familias."""
    cargas = {
        puesto["recurso"]: puesto["residencia_equivalente_s_pieza"]
        for puesto in recuento["puestos"]
    }
    for puesto in ciguenal["puestos_funcionales"]:
        cargas[puesto["recurso"]] = puesto["carga_equivalente_s_pieza"]
    return cargas


def ejecutar_referencia(piezas: int = ENTRADAS_CONTRASTE, *, comprobar=False):
    """Lanza ``piezas`` por familia, espaciadas con el takt efectivo, y vacía la planta."""
    if piezas % ENTRADAS_CONTRASTE:
        raise ValueError(
            "El contraste pide un múltiplo de 9000 para cerrar todos los lotes"
        )
    caso = construir_referencia()
    llegadas = [Llegadas(familia, piezas, caso["intervalo_s"]) for familia in FAMILIAS]
    resultado = simular(caso["rutas"], caso["parque"], llegadas, comprobar=comprobar)
    caso["resultado"] = resultado
    caso["piezas"] = piezas
    return caso


def diferencias(caso) -> dict[str, float]:
    """Resta la carga del puesto a los segundos ocupados por pieza completada."""
    resultado = caso["resultado"]
    piezas = caso["piezas"]
    return {
        recurso: resultado.segundos_por_pieza(recurso, piezas) - carga
        for recurso, carga in caso["carga_publicada_s"].items()
    }


def main():
    """Ejecuta el caso determinista de referencia e imprime su contraste con el balance."""
    caso = ejecutar_referencia()
    resultado = caso["resultado"]
    print("Recurso | s/pz modelo | s/pz puesto | Delta | Util. reloj | Util. estática")
    print("--- | ---: | ---: | ---: | ---: | ---:")
    reloj = resultado.makespan_s
    for recurso, carga in caso["carga_publicada_s"].items():
        segundos = resultado.segundos_por_pieza(recurso, caso["piezas"])
        unidades = caso["parque"][recurso]
        estatica = carga / (unidades * caso["intervalo_s"])
        observada = (
            resultado.proceso_s[recurso] + resultado.preparacion_s[recurso]
        ) / (unidades * reloj)
        print(
            f"{recurso} | {segundos:.6f} | {carga:.6f} | {segundos - carga:.6f} | "
            f"{observada:.2%} | {estatica:.2%}"
        )
    print(
        f"\nTerminadas {resultado.terminadas}, en curso {resultado.en_curso}, "
        f"makespan {resultado.makespan_s:.3f} s."
    )
    print(
        "La utilización del reloj incluye arranque en vacío y vaciado. "
        "La estática es la del balance, carga / (unidades × takt efectivo)."
    )
    print(
        f"Espera de formación publicada de TAP-03: {caso['espera_tapa_publicada_s']} s. "
        "La corrida no la inserta como demora fija."
    )


if __name__ == "__main__":
    main()
