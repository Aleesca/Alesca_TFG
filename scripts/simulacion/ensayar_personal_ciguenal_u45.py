"""Personal de cigüeñal de U-45: recorridos enteros, repartos 4+2, 3+3 y 4+3, bajas y relevos.

Los repartos se nombran como personas en ``OP-20/60/110`` + ``OP-30–50/100``. No cambia el
reparto vigente de ``reparto_u45``: las alternativas solo existen dentro de este ensayo.

    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_personal_ciguenal_u45.py
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_personal_ciguenal_u45.py --bajas

Con ``--bajas`` conserva los caudales guardados y repite solo bajas, cesiones y relevos.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from unittest.mock import patch

import almacen_datos as datos
import cuadrante_anual_u45 as cuadrante
import dimensionar_ajuste_minimo_u45 as ajuste
import dimensionar_relevistas_u45 as rel
import ensayar_capacidad_reparto_u45 as ensayo
import ensayar_fase2_huecos_u45 as fase2
import ensayar_fiabilidad_plazo_cobertura_continua_u45 as fiab
import piloto_integrado_u45 as piloto
import programacion_turnos_u45 as prog
import reparto_u45 as diseno
import validar_plazo_reparto_u45 as plazo
from simulacion_estocastica.motor import ESPERANDO_PERSONAL
from simular_cobertura_turno_u45 import OLEADAS_PAUSA, PAUSA_S, TURNO_S

DESTINO = "data/fabricacion/resultados/personal-ciguenal-u45.json"
PIEZAS = 36_000
VENTANA_H = (ensayo.VENTANA_INICIO_H, 576)
ZONA_20, ZONA_30 = "CIG_OP20_60_110", "CIG_OP30_50_100"
ZONAS = (ZONA_20, ZONA_30)
VIGENTE = tuple(diseno.DOTACION[z] for z in ZONAS)
PROPUESTO = (3, 3)
MATRIZ = (VIGENTE, PROPUESTO, (4, 3))
RESTO_CIG = tuple(g for g in diseno.GRUPOS_CIG if g not in ZONAS)
INICIO_OLEADAS_S = 2 * 3600.0
GRUPO_COMUN = "cig_op20_60_110_op30_50_100"


class MotorOleadas(piloto.MotorPiloto):
    """Régimen de pausas retirado: 20 min por persona en ocho oleadas, sin relevistas.

    Nadie empieza una tarea que no acabe antes de su oleada. Solo ``CUL-03`` tenía relevo,
    a cargo de la tercera persona de ``CUL``, que por eso para tres oleadas seguidas.
    """

    def _seleccionar_persona(self, grupo, nombre, indice):
        inicio = self.ahora // TURNO_S * TURNO_S + INICIO_OLEADAS_S
        if grupo == "lavado_culata" or self.ahora >= inicio + OLEADAS_PAUSA * PAUSA_S:
            return super()._seleccionar_persona(grupo, nombre, indice)
        fin = self.ahora + self.recursos[nombre].parque[indice].duracion_segmento_s
        libres = self.libres[grupo]

        def acaba_antes(persona):
            ubicacion = self._ubic_grupo[grupo][persona]
            viaje = (
                0.0
                if ubicacion is None or ubicacion == (nombre, indice)
                else self._viaje_hacia[nombre][ubicacion[0]]
            )
            releva = grupo == "CUL" and persona == 2
            pausa = inicio + (0 if releva else persona % OLEADAS_PAUSA) * PAUSA_S
            return self.ahora >= pausa + (3 if releva else 1) * PAUSA_S or fin + viaje <= pausa

        self.libres[grupo] = type(libres)(p for p in libres if acaba_antes(p))
        try:
            return super()._seleccionar_persona(grupo, nombre, indice)
        finally:
            self.libres[grupo] = libres

    def _despachar_personal(self, grupo):
        """Una petición sin persona que acabe a tiempo no retiene a las siguientes."""
        cola, self.peticiones[grupo] = self.peticiones[grupo], deque()
        while cola:
            peticion = cola.popleft()
            solicitud, nombre, indice, token = peticion
            unidad = self.recursos[nombre].parque[indice]
            if (
                unidad.token != token
                or unidad.estado != piloto.det.OCUPADA
                or unidad.fase_estado != ESPERANDO_PERSONAL
            ):
                continue
            asignacion = self._seleccionar_persona(grupo, nombre, indice)
            if asignacion is None:
                self.peticiones[grupo].append(peticion)
            else:
                self._asignar_persona(grupo, nombre, indice, solicitud, asignacion)

    def _programar_turno(self, comienzo):
        super()._programar_turno(comienzo)
        for i in range(1, OLEADAS_PAUSA + 1):
            self.programar(
                comienzo + INICIO_OLEADAS_S + i * PAUSA_S,
                piloto.det.APERTURA, "", -1, i, self._despertar_grupos,
            )


def recorridos(modo):
    """``media`` es el modelo vigente; ``entera_sin_desagregar`` dobla su matriz tal cual."""
    base = datos.load(piloto.COBERTURA_TURNO, pointer="/desplazamientos_u45")
    if modo == "media":
        return base
    if modo == "entera":
        return fase2.recorridos_enteros(base, "planta")
    return {
        **base,
        "distancias_entre_recursos_m": {
            a: {b: m if a == b else 2 * m for b, m in fila.items()}
            for a, fila in base["distancias_entre_recursos_m"].items()
        },
    }


def _caso(zonas=VIGENTE, *, tornos=1, distancia="entera", oleadas=False, **resto):
    """Configuración de un caso; ``resto`` cambia la dotación de otras zonas."""
    return {
        "dotacion": {**diseno.DOTACION, **dict(zip(ZONAS, zonas, strict=True)), **resto},
        "tornos": tornos,
        "distancia": distancia,
        "oleadas": oleadas,
    }


def nombre(zonas):
    return "+".join(map(str, zonas))


def clave_baja(zonas, bajas):
    return f"{nombre(zonas)}/{diseno.clave_bajas(bajas)}"


def bajas_ensayadas(zonas):
    """Una baja en cada zona de cigüeñal, dos en las unidas y una en cada una de ellas."""
    return (
        {},
        *({g: 1} for g in diseno.GRUPOS_CIG),
        *({g: 2} for g, n in zip(ZONAS, zonas, strict=True) if n > 2),
        dict.fromkeys(ZONAS, 1),
    )


def casos():
    """Bloques del registro: clave -> configuración."""
    return {
        "recorridos": {
            f"{'oleadas' if o else 'continua'}/{d}": _caso(distancia=d, oleadas=o)
            for o in (True, False)
            for d in ("media", "entera_sin_desagregar", "entera")
        },
        "matriz": {
            f"{nombre(z)}/{t}_tornos": _caso(z, tornos=t) for z in MATRIZ for t in (1, 2)
        },
        "bajas": {
            clave_baja(z, b): _caso(
                tuple(n - b.get(g, 0) for g, n in zip(ZONAS, z, strict=True)),
                **{g: diseno.DOTACION[g] - b.get(g, 0) for g in RESTO_CIG},
            )
            for z in (VIGENTE, PROPUESTO)
            for b in bajas_ensayadas(z)
        },
    }


def _replica(caso, semilla):
    motor = MotorOleadas if caso["oleadas"] else piloto.MotorPiloto
    with patch.object(piloto, "MotorPiloto", motor):
        _, familias = ensayo._correr_replica(
            ("personal", caso["dotacion"], diseno.ZONA_POR_RECURSO, PIEZAS, semilla, VENTANA_H),
            parque_extra={fase2.OP20: caso["tornos"] - 1} if caso["tornos"] > 1 else None,
            desplazamientos=recorridos(caso["distancia"]),
        )
    return {f: v["caudal_pz_h"] for f, v in familias.items()}


def _fijar_nucleos():
    """Limita el proceso, y los que cree, a los núcleos de rendimiento."""
    nucleos = fiab._orden_nucleos_preferidos(ajuste.PROCESOS_MAX)
    if nucleos and fiab._kernel is not None:
        fiab._kernel.SetProcessAffinityMask(
            fiab._kernel.GetCurrentProcess(), sum(1 << n for n in nucleos)
        )


def caudales(pool):
    """Corre una sola vez cada configuración distinta y la reparte entre los bloques."""
    bloques = casos()
    distintos = []
    for caso in (c for b in bloques.values() for c in b.values()):
        if caso not in distintos:
            distintos.append(caso)
    futuros = [[pool.submit(_replica, c, s) for s in ensayo.SEMILLAS] for c in distintos]
    filas = []
    for i, (caso, grupo) in enumerate(zip(distintos, futuros, strict=True), 1):
        replicas = [f.result() for f in grupo]
        filas.append({
            "caso": {
                "zonas": {g: caso["dotacion"][g] for g in diseno.GRUPOS_CIG},
                **{k: v for k, v in caso.items() if k != "dotacion"},
            },
            "caudal_pz_h": {
                f: {
                    "media": sum(r[f] for r in replicas) / len(replicas),
                    "minimo": min(r[f] for r in replicas),
                    "por_semilla": [r[f] for r in replicas],
                }
                for f in replicas[0]
            },
        })
        print(f"{i}/{len(distintos)} {filas[-1]['caso']} "
              f"CIG {filas[-1]['caudal_pz_h']['CIG']}", flush=True)
    return {
        b: {k: filas[distintos.index(c)] for k, c in contenido.items()}
        for b, contenido in bloques.items()
    }


def contraste_recorridos(filas):
    """Separa el efecto del régimen de pausas y el de desagregar ``CUL-01``."""
    cig = {k: f["caudal_pz_h"]["CIG"] for k, f in filas.items()}

    def efecto(despues, antes):
        return {k: round(cig[despues][k] - cig[antes][k], 3) for k in ("media", "minimo")}

    return {
        "ciguenal_pz_h": {k: {m: round(v[m], 2) for m in ("media", "minimo")} for k, v in cig.items()},
        "efecto_de_quitar_las_oleadas": {
            d: efecto(f"continua/{d}", f"oleadas/{d}") for d in ("media", "entera_sin_desagregar")
        },
        "efecto_de_desagregar_cul01": efecto("continua/entera", "continua/entera_sin_desagregar"),
        "causa": (
            "La cifra antigua a distancia entera es oleadas/entera_sin_desagregar: pausas de 20 min "
            "en ocho oleadas sin relevistas. El motor vigente supone cobertura continua."
        ),
    }


def ensayo_ausencias(zonas, caudales):
    """Capacidad con bajas: aluminio del registro vigente y cigüeñal de este ensayo.

    En cigüeñal cuentan las personas que quedan en cada zona. Si esa dotación no se ha ensayado
    se usa el mayor caudal ensayado con menos personas.
    """
    vigente = datos.load(prog.ENSAYO_AUSENCIAS)
    ensayados = {
        tuple(fila["caso"]["zonas"][g] for g in diseno.GRUPOS_CIG): fila["caudal_pz_h"]["CIG"]["minimo"]
        for bloque in ("matriz", "bajas")
        for fila in caudales[bloque].values()
        if fila["caso"]["tornos"] == 1
    }
    dotacion = {**diseno.DOTACION, **dict(zip(ZONAS, zonas, strict=True))}
    casos_cig = {}
    for b in bajas_ensayadas(zonas):
        quedan = tuple(dotacion[g] - b.get(g, 0) for g in diseno.GRUPOS_CIG)
        minimo = ensayados.get(quedan) or max(
            v for k, v in ensayados.items() if all(x <= y for x, y in zip(k, quedan, strict=True))
        )
        margen = minimo - diseno.CADENCIA
        casos_cig[diseno.clave_bajas(b)] = {
            "margen_minimo_sobre_admision_pz_h": margen,
            "sostiene_admision": margen >= 0,
        }
    tolerancia = dict(vigente["tolerancia_individual_bajas"])
    for g in diseno.GRUPOS_CIG:
        tolerancia[g] = 0
        while casos_cig.get(f"{g}={tolerancia[g] + 1}", {}).get("sostiene_admision"):
            tolerancia[g] += 1
    return {
        "tolerancia_individual_bajas": tolerancia,
        "casos": {
            **{k: v for k, v in vigente["casos"].items() if "CIG_" not in k},
            **casos_cig,
        },
    }


@contextmanager
def reparto(zonas):
    """Aplica un reparto alternativo al cuadrante y a los relevistas solo dentro del bloque."""
    dotacion = dict(zip(ZONAS, zonas, strict=True))
    with (
        patch.dict(diseno.DOTACION, dotacion),
        patch.dict(diseno.ZONAS_CIG, {g: (n, diseno.ZONAS_CIG[g][1]) for g, n in dotacion.items()}),
        patch.dict(prog.DESGLOSE_PUESTOS_ROL),
    ):
        prog.DESGLOSE_PUESTOS_ROL["ciguenal"] = diseno.subpuestos_directos()["ciguenal"]
        yield


def cuadrante_titulares():
    """Cuadrante nominativo de titulares y su ausencia, con la nómina de los puestos de cigüeñal.

    Dentro de ``reparto`` cuenta los puestos de ese reparto: 15 en ``4+2`` y ``3+3``, 16 en ``4+3``.
    """
    escenarios, _ = cuadrante._calcular_escenarios(
        datos.load(cuadrante.COSTES_LABORAL), datos.load(cuadrante.VALIDACION_SUP08)
    )
    caso = escenarios[plazo.ESCENARIO]
    rol = caso["roles"]["ciguenal"]
    caso["roles"]["ciguenal"] = cuadrante.nomina_rol(
        sum(diseno.DOTACION[g] for g in diseno.GRUPOS_CIG),
        rol["horas_relevo_presencial"],
        rol["horas_puesto_abierto"] / rol["puestos_turno"],
        rol["horas_contratadas"] / rol["personas_nomina"],
        caso["ausencia"],
    )
    return cuadrante._nominativo(caso, prog.construir_calendario_anual_2025()), caso["ausencia"]


def _con_tercer_relevista(caso, habilitacion):
    """Conserva los tres relevistas por turno de las dos zonas y su nómina de partida.

    Con ternas completas bastan dos. El tercero queda libre: habilitado en ambas zonas los
    tres forman un grupo; si no, solo refuerza ``OP-20/60/110``.
    """
    grupos = dict(caso["grupos"])
    if habilitacion == "ambas":
        # Tres puestos de relevista: misma nómina y mismo cuadrante que OP-10/120/130/140.
        for z in ZONAS:
            del grupos[z.lower()]
        grupos[GRUPO_COMUN] = {**grupos["cig_op10_120_130_140"], "titulares_por_turno": 6}
    elif habilitacion == "op20":
        # Dos puestos, como en mantenimiento.
        dos = grupos["mantenimiento_multiespecialidad"]
        grupos[ZONA_20.lower()] = {
            **grupos[ZONA_20.lower()],
            **{k: dos[k] for k in ("relevistas_por_turno", "nomina_reserva_ausencias")},
        }
    return {**caso, "grupos": grupos}


ESCENARIOS = {
    # clave: (reparto, zonas que ceden, habilitación del tercer relevista, exige competencia térmica)
    "4+2_sin_exigir_termica": (VIGENTE, prog.CEDENTES_CIG, None, False),
    "4+2": (VIGENTE, prog.CEDENTES_CIG, None, True),
    "3+3_sin_ceder_op30": (PROPUESTO, prog.CEDENTES_CIG, None, True),
    "3+3_dos_relevistas": (PROPUESTO, ZONAS, None, True),
    "3+3_tercero_solo_op20": (PROPUESTO, ZONAS, "op20", True),
    "3+3_tercero_ambas_zonas": (PROPUESTO, ZONAS, "ambas", True),
    "4+3": ((4, 3), ZONAS, None, True),
}
ZONAS_TERCERO = {None: (), "op20": (ZONA_20,), "ambas": ZONAS}
GRUPO_TERCERO = {"op20": ZONA_20.lower(), "ambas": GRUPO_COMUN}


def bajas_y_relevos(tarea):
    """Bajas, cesiones y huecos de relevo de un escenario, con el sorteo de los relevistas vigentes."""
    clave, caudales = tarea
    zonas, cedentes, habilitacion, termica = ESCENARIOS[clave]
    ausencias = ensayo_ausencias(zonas, caudales)
    cuenta = Counter()

    def sostiene(faltan, grupos):
        k = diseno.clave_bajas({g: faltan.get(g, 0) for g in grupos})
        return ausencias["casos"].get(k, {}).get("sostiene_admision", False)

    def observar(_dia, _turno, _caidos, huecos, fila):
        sin, con = fila["bajas_sin_polivalencia"], fila["bajas_con_polivalencia"]
        huecos = dict(huecos)
        libre = False
        if habilitacion:
            # Quien sobra cubre primero la falta de otro relevista de su grupo.
            grupo = GRUPO_TERCERO[habilitacion]
            libre = huecos[grupo] == 0
            huecos[grupo] = max(0, huecos[grupo] - 1)
        hueco_zonas = any(huecos.get(g, 0) for g in (*(z.lower() for z in ZONAS), GRUPO_COMUN))
        cig = sostiene(con, diseno.GRUPOS_CIG)
        al = sostiene(con, diseno.GRUPOS_AL)
        apoyo = not cig and libre and any(
            con.get(z, 0) and sostiene({**con, z: con[z] - 1}, diseno.GRUPOS_CIG)
            for z in ZONAS_TERCERO[habilitacion]
        )
        cuenta.update({
            "baja_titular_en_las_dos_zonas": any(sin.get(z) for z in ZONAS),
            "cesion_en_ciguenal": any(sin.get(g, 0) != con.get(g, 0) for g in diseno.GRUPOS_CIG),
            "ciguenal_sin_admision_sin_cesiones": not sostiene(sin, diseno.GRUPOS_CIG),
            "ciguenal_sin_admision_con_cesiones": not cig,
            "ciguenal_sin_admision_con_tercer_relevista": not (cig or apoyo),
            "planta_sin_admision_con_cesiones": not (cig and al),
            "planta_sin_admision_con_tercer_relevista": not ((cig or apoyo) and al),
            "tercer_relevista_cubre_titular": apoyo,
            "hueco_de_relevo_en_las_dos_zonas": hueco_zonas,
            "hueco_de_relevo_en_algun_grupo": any(huecos.values()),
        })

    with reparto(zonas), patch.dict(rel.SERVIDOS, {GRUPO_COMUN: set(ZONAS)}):
        caso = _con_tercer_relevista(rel.calcular(), habilitacion)
        resultado = rel.bajas_relevistas(
            caso,
            observador=observar,
            cesiones=prog.preparar_cesiones(ausencias, cedentes=cedentes, exigir_termica=termica),
            titulares=cuadrante_titulares()[0],
        )
    turnos = resultado["replicas"] * prog.construir_calendario_anual_2025()["turnos_anuales"]
    grupos = {
        n: g for n, g in caso["grupos"].items() if n in (*(z.lower() for z in ZONAS), GRUPO_COMUN)
    }
    return clave, {
        "personas_por_zona": dict(zip(ZONAS, zonas, strict=True)),
        "zonas_que_ceden": list(cedentes),
        "exige_competencia_termica": termica,
        "tercer_relevista_habilitado_en": list(ZONAS_TERCERO[habilitacion]),
        "relevistas_por_turno": sum(g["relevistas_por_turno"] for g in caso["grupos"].values()),
        "relevistas_por_turno_en_las_dos_zonas": sum(g["relevistas_por_turno"] for g in grupos.values()),
        "nomina_relevistas_en_las_dos_zonas": sum(
            g["nomina_reserva_ausencias"]["personas_nomina"] for g in grupos.values()
        ),
        "tolerancia_individual_bajas": {
            g: ausencias["tolerancia_individual_bajas"][g] for g in diseno.GRUPOS_CIG
        },
        "turnos_pct": {k: round(100 * n / turnos, 3) for k, n in cuenta.items()},
    }


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--bajas", action="store_true", help="repite solo bajas y relevos")
    args = parser.parse_args()
    _fijar_nucleos()
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
        if args.bajas:
            informe = datos.load(DESTINO)
        else:
            informe = {
                "hipotesis": {
                    "necesario_pz_h": diseno.CADENCIA,
                    "piezas_por_familia": PIEZAS,
                    "cadencia_entrada_saturada_pz_h": ensayo.CADENCIA_ENTRADA,
                    "ventana_evaluacion_h": list(VENTANA_H),
                    "semillas": list(ensayo.SEMILLAS),
                    "disponibilidad_maquinas": 0.98,
                    "bajas_aluminio": f"{prog.ENSAYO_AUSENCIAS}#/casos",
                },
                "caudales": caudales(pool),
            }
            datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
        informe["contraste_recorridos"] = contraste_recorridos(informe["caudales"]["recorridos"])
        tareas = [(c, informe["caudales"]) for c in ESCENARIOS]
        informe["bajas_y_relevos"] = dict(pool.map(bajas_y_relevos, tareas))
    datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
    print(informe["contraste_recorridos"], flush=True)
    for clave, fila in informe["bajas_y_relevos"].items():
        print(clave, fila["relevistas_por_turno"], fila["turnos_pct"], flush=True)


if __name__ == "__main__":
    main()
