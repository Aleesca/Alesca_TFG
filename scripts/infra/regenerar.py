"""Regenera los resultados guardados y se salta los que no han cambiado.

Ejecuta siempre lo primero pendiente de ``TAREAS``, hasta que no queda nada. Un cálculo se repite si
ha cambiado su código, el de los módulos que importa o el motor, algún valor que leyó del almacén o
lo que dejó guardado. Si se interrumpe, la siguiente llamada sigue donde estaba. Lo que recuerda de cada cálculo queda junto a la base local, así que la
primera vez en un equipo los repite todos.

    bash scripts/uv.sh run --locked --extra cad --group geometria python scripts/infra/regenerar.py

Con ``--listar`` solo dice qué falta y por qué.
"""

import argparse
import ast
import hashlib
import importlib.util
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from functools import cache
from pathlib import Path

import almacen_datos as datos

# Algunos registros se leen entre sí: más veces seguidas indican que no se estabilizan.
VECES_MAX = 6
# Ningún cálculo llega a la mitad; uno que lo supere se ha quedado colgado.
LIMITE_S = 1800
PRESUPUESTO_CPU = 8
SIMULTANEAS = PRESUPUESTO_CPU
NUCLEO = datos.ROOT / "src/simulador/nucleo"
# Guardan valores o reparten trabajo: cambiarlos no cambia ningún resultado.
SIN_EFECTO = ("almacen_datos.py", "paralelo.py")
_CUPO_HILO = threading.local()
# Cada cálculo va detrás de los que lee, salvo donde se leen entre sí. Lo de una misma línea va a la
# vez; los que reparten su trabajo entre procesos van solos.
TAREAS = tuple(
    tuple(orden.strip() for orden in linea.split("|"))
    for linea in """
definicion_piezas/derivar_definicion_piezas.py | fabricacion/calcular_reservas_tapa.py | definicion_piezas/registrar_cobertura_requisitos_tapa.py | fabricacion/calcular_produccion_preliminar.py
fabricacion/calcular_reservas_ciguenal.py | fabricacion/amarres/calcular_amarres_tapa_culata.py | fabricacion/calcular_ruta_completa.py | emplazamiento/calcular_sensibilidad_ahp.py
fabricacion/amarres/calcular_mecanica_tapa.py | fabricacion/calcular_balance_tapa.py
fabricacion/validar_fabricacion_tapa.py | fabricacion/calcular_ruta_ciguenal.py | fabricacion/calcular_recuento_puestos.py | fabricacion/calcular_escenarios_produccion.py
distribucion_planta/calcular_recorridos_a_pie.py | distribucion_planta/comprobar_estanteria.py
plantilla/catalogar_fases_atencion.py
plantilla/contrastar_fases_atencion.py
simulacion/simular_reparto_local_culata.py
plantilla/contrastar_conductores_residuales.py
simulacion/contrastar_manutencion_comercial_iu.py
simulacion/cerrar_capacidad.py
simulacion/dimensionar_intralogistica.py
plantilla/cobertura_turno.py
plantilla/dimensionar_plantilla.py
fabricacion/calcular_costes_laboral.py
distribucion_planta/validar_sup08.py
distribucion_planta/calcular_aparcamiento_operativo.py
distribucion_planta/calcular_encaje_comercial.py
plantilla/analizar_metodo_humano_sup03.py | distribucion_planta/simular_trafico.py | distribucion_planta/comprobar_reservas.py | distribucion_planta/medir_giros_pci.py
distribucion_planta/replantear_muelles.py | plantilla/dimensionar_cobertura.py | simulacion/calcular_leyes_averia.py | simulacion/contrastar_continuidad_fabricacion.py
simulacion/contrastar_tornos_op20.py | simulacion/contrastar_parada_cul_a.py
simulacion/piloto_integrado.py --publicar
simulacion/sensibilidades_motor_des.py
simulacion/contrastar_disponibilidad_estocastica.py
simulacion/contrastar_disponibilidad_estocastica.py --modo largo
simulacion/dimensionar_muelles_des.py
plantilla/colas_almacen.py
simulacion/ensayar_capacidad_reparto.py
simulacion/ensayar_ausencias.py
plantilla/cuadrante_anual.py
simulacion/evaluar_parada_semanal.py
simulacion/sensibilidades_motor_des.py --anual
simulacion/ensayar_personal_ciguenal.py
simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py
plantilla/dimensionar_relevistas.py
distribucion_planta/dimensionar_servicios_personal.py
simulacion/ensayar_capacidad_reparto.py --con-bajas
simulacion/validar_plazo_cobertura_continua.py
plantilla/cubrir_huecos_relevistas.py
simulacion/ensayar_plazo_ausencias.py
simulacion/ensayar_averias_por_tipo.py
simulacion/ensayar_averias_y_preventivo.py --lanzar
simulacion/ensayar_averias_y_preventivo.py --lanzar --preagosto
simulacion/ensayar_averias_y_preventivo.py --lanzar --cierre
simulacion/comprobar_reposicion.py --rehacer
simulacion/comprobar_reposicion.py --criticas
simulacion/ensayar_prueba_conjunta.py --lanzar
simulacion/ensayar_intralogistica_agv_anual.py
simulacion/ensayar_cargadores_puestos_fijos.py
simulacion/ensayar_respaldos_planta_peor.py
simulacion/ensayar_parque_minimo.py
simulacion/planificar_respuesta_averias.py
simulacion/comprobar_contingencias_98_y_op20.py
simulacion/comprobar_entregas_cliente.py
plantilla/comprobar_mandos.py
fabricacion/calcular_costes_maquinaria_cnc.py | fabricacion/calcular_costes_emplazamiento_nave.py | fabricacion/calcular_costes_estanterias_manutencion.py | fabricacion/calcular_costes_preformas.py
fabricacion/calcular_costes_maquinaria_especial.py | fabricacion/verificar_suministro_preformas.py
fabricacion/calcular_costes_energia.py | fabricacion/calcular_costes_mantenimiento.py
fabricacion/comparar_refuerzo_mantenimiento.py
simulacion/evaluar_traslado_vacios_alm_pt.py
simulacion/comprobar_salvaguardas_retractiles.py
fabricacion/calcular_costes_consolidados.py
fabricacion/calcular_costes_cierre_plazo.py
fabricacion/calcular_costes_complementarios.py
fabricacion/calcular_costes_cierre_conjunto.py
""".strip().splitlines()
)
# Estos solo simulan los años que falten en su registro: para repetirlos hay que retirarlo antes.
RESULTADOS = "results/fabricacion"
REANUDAN = {
    "simulacion/ensayar_averias_y_preventivo.py --lanzar": f"{RESULTADOS}/fase2-huecos.json",
    "simulacion/ensayar_averias_y_preventivo.py --lanzar --preagosto": (
        f"{RESULTADOS}/averias-preagosto.json"
    ),
    "simulacion/ensayar_averias_y_preventivo.py --lanzar --cierre": (
        f"{RESULTADOS}/cierre-limitaciones.json"
    ),
    "simulacion/ensayar_prueba_conjunta.py --lanzar": f"{RESULTADOS}/prueba-conjunta.json",
    "simulacion/planificar_respuesta_averias.py": f"{RESULTADOS}/respuesta-averias.json",
}


@cache
def _modulo(nombre):
    """Archivo del repositorio que define un módulo, o ``None`` si es de fuera."""
    try:
        origen = importlib.util.find_spec(nombre).origin
    except AttributeError, ImportError, ValueError:
        return None
    dentro = origen and Path(origen).is_relative_to(datos.ROOT) and ".venv" not in origen
    return Path(origen) if dentro else None


@cache
def _analizar(archivo):
    """Huella del código sin comentarios, docstrings ni formato, y archivos que importa."""
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    importados, archivos = set(), set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            importados.update(alias.name for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom):
            nombres = [nodo.module or "", *(f"{nodo.module or ''}.{a.name}" for a in nodo.names)]
            if nodo.level:
                carpeta = archivo.parents[nodo.level - 1]
                archivos |= {
                    ruta
                    for nombre in nombres
                    if (ruta := carpeta / f"{nombre.strip('.').replace('.', '/')}.py").is_file()
                }
            else:
                importados.update(nombres)
        elif (
            isinstance(nodo, (ast.Module, ast.FunctionDef, ast.ClassDef))
            and ast.get_docstring(nodo, clean=False) is not None
        ):
            nodo.body[0].value.value = ""
    huella = hashlib.sha256(ast.dump(arbol).encode()).hexdigest()
    return huella, archivos | {ruta for nombre in importados if (ruta := _modulo(nombre))}


@cache
def huella_codigo(orden):
    """Huella de los guiones de la orden, de todo lo que importan y del motor si lo usan."""
    pendientes = {datos.ROOT / "scripts" / parte.split()[0] for parte in orden.split(" && ")}
    huellas = {}
    while pendientes:
        archivo = pendientes.pop()
        huellas[archivo.as_posix()], importados = _analizar(archivo)
        pendientes |= {
            i for i in importados if i.as_posix() not in huellas and i.name not in SIN_EFECTO
        }
    if any("simulador" in nombre for nombre in huellas):
        for fuente in NUCLEO.iterdir():
            # Un ``.cpp`` con módulo propio, como ``puertas``, solo cuenta para quien lo importa.
            modulo = NUCLEO.parent / f"{fuente.stem}.py"
            if not modulo.exists() or modulo.as_posix() in huellas:
                huellas[fuente.name] = hashlib.sha256(fuente.read_bytes()).hexdigest()
    return hashlib.sha256(repr(sorted(huellas.items())).encode()).hexdigest()


def _contenido(nombre, puntero):
    """Huella actual de un valor del almacén, como la anota ``almacen_datos``."""
    try:
        if puntero is None:
            return datos.digest(nombre)
        return hashlib.sha256(datos._leer(datos._snapshot_signature(), nombre, puntero)).hexdigest()
    except FileNotFoundError:
        return None


def motivo(orden, estado):
    """Por qué hay que repetir un cálculo, o ``None`` si lo guardado sigue valiendo."""
    previo = estado.get(orden)
    if previo is None:
        return "no se ha ejecutado aquí"
    if previo["codigo"] != huella_codigo(orden):
        return "cambia el código"
    for nombre, puntero, contenido in (*previo["lee"], *previo["escribe"]):
        if _contenido(nombre, puntero) != contenido:
            return f"cambia {nombre}{puntero or ''}"
    return None


def leer_accesos(carpeta):
    """Lo leído y lo escrito según las anotaciones de ``almacen_datos``; lo propio no cuenta como leído."""
    accesos = [
        json.loads(linea)
        for archivo in Path(carpeta).iterdir()
        for linea in archivo.read_text(encoding="utf-8").splitlines()
    ]
    escritos = {nombre for accion, nombre, *_ in accesos if accion == "escribe"}
    leidos = {tuple(a[1:]) for a in accesos if a[0] == "lee" and a[1] not in escritos}
    return {
        "lee": sorted(leidos, key=repr),
        "escribe": [(nombre, None, datos.digest(nombre)) for nombre in sorted(escritos)],
    }


def _lanzar(guion, argumentos, entorno):
    """Ejecuta un guion y, si se cuelga, cierra también los procesos que haya abierto."""
    with subprocess.Popen(
        [sys.executable, str(datos.ROOT / "scripts" / guion), *argumentos],
        env=entorno,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        start_new_session=os.name != "nt",
    ) as proceso:
        try:
            _, errores = proceso.communicate(timeout=LIMITE_S)
        except BaseException:
            if os.name == "nt":
                orden = ["taskkill", "/PID", str(proceso.pid), "/T", "/F"]
                subprocess.run(orden, check=False, capture_output=True)
            else:
                os.killpg(proceso.pid, signal.SIGKILL)
            raise
    if proceso.returncode:
        raise RuntimeError(errores[-2000:])


def ejecutar(orden):
    """Ejecuta un cálculo y devuelve lo que hay que recordar de él; falla si termina con error."""
    inicio = time.perf_counter()
    cupo = getattr(_CUPO_HILO, "cupo", None)
    extra_env = {"TFG_PROCESOS_MAX": str(cupo)} if cupo is not None else {}
    with tempfile.TemporaryDirectory(prefix="regenerar-") as carpeta:
        for parte in orden.split(" && "):
            if parte in REANUDAN:
                datos.unlink(REANUDAN[parte], missing_ok=True)
            guion, *argumentos = parte.split()
            _lanzar(
                guion,
                argumentos,
                {**os.environ, **extra_env, datos.REGISTRO: carpeta, "PYTHONUTF8": "1"},
            )
        accesos = leer_accesos(carpeta)
    segundos = round(time.perf_counter() - inicio, 1)
    return {"codigo": huella_codigo(orden), **accesos, "segundos": segundos}


@cache
def _es_paralelo(orden):
    """Indica si algún guion de la orden importa ``paralelo`` o ``simulador``."""
    try:
        pendientes_arch = {
            datos.ROOT / "scripts" / parte.split()[0] for parte in orden.split(" && ")
        }
        vistos = set()
        while pendientes_arch:
            archivo = pendientes_arch.pop()
            if not archivo.is_file() or archivo in vistos:
                continue
            vistos.add(archivo)
            _, importados = _analizar(archivo)
            for imp in importados:
                if imp.name == "paralelo.py" or "simulador" in imp.parts:
                    return True
                if imp not in vistos and imp.name not in SIN_EFECTO:
                    pendientes_arch.add(imp)
    except OSError:
        return False
    return False


def construir_grafo(tareas, estado):
    """Construye el DAG de dependencias reales entre órdenes a partir de ``estado``.

    Si una orden no tiene accesos registrados todavía, hereda dependencia sobre las líneas
    previas de ``tareas``. Los ciclos (lectura mutua) y las escrituras al mismo documento
    se ordenan según la posición declarada en ``tareas``.
    """
    linea_de = {orden: idx for idx, grupo in enumerate(tareas) for orden in grupo}
    posicion_de = {
        orden: pos for pos, orden in enumerate(orden for grupo in tareas for orden in grupo)
    }
    productores = {}
    for orden in posicion_de:
        for nombre, *_ in estado.get(orden, {}).get("escribe", ()):
            productores.setdefault(nombre, []).append(orden)

    deps = {orden: set() for orden in posicion_de}
    for orden in posicion_de:
        info = estado.get(orden)
        if not info or ("lee" not in info and "escribe" not in info):
            # Arranque en frío sin histórico: respeta el orden por líneas de TAREAS.
            mi_linea = linea_de[orden]
            deps[orden].update(o for o, lin in linea_de.items() if lin < mi_linea)
            continue
        for nombre, *_ in info.get("lee", ()):
            for prod in productores.get(nombre, ()):
                if prod == orden:
                    continue
                # Si hay lectura mutua (ciclo), solo depende del que aparece antes en TAREAS.
                leidos_prod = {n for n, *_ in estado.get(prod, {}).get("lee", ())}
                escritos_orden = {n for n, *_ in info.get("escribe", ())}
                if leidos_prod & escritos_orden and posicion_de[prod] > posicion_de[orden]:
                    continue
                deps[orden].add(prod)
        # Evita escrituras concurrentes al mismo documento por dos órdenes distintas.
        for nombre, *_ in info.get("escribe", ()):
            for otro in productores.get(nombre, ()):
                if otro != orden and posicion_de[otro] < posicion_de[orden]:
                    deps[orden].add(otro)
    return deps


def _ejecutar_con_cupo(orden, cupo):
    _CUPO_HILO.cupo = cupo
    try:
        return ejecutar(orden)
    finally:
        _CUPO_HILO.cupo = None


def _asignar_cupo(orden, libres, hay_otra_paralela_lista, usados):
    """Devuelve cuántos slots de CPU asignar a ``orden`` (0 si debe esperar)."""
    if not _es_paralelo(orden):
        return 1 if libres >= 1 else 0
    if hay_otra_paralela_lista and libres >= PRESUPUESTO_CPU:
        return PRESUPUESTO_CPU // 2
    if libres >= PRESUPUESTO_CPU // 2:
        return min(libres, PRESUPUESTO_CPU)
    if usados == 0 and libres >= 1:
        return libres
    return 0


def pendientes(grupo, estado, fallidos=()):
    """Cálculos del grupo que hay que repetir, con su motivo."""
    return {
        orden: por for orden in grupo if orden not in fallidos and (por := motivo(orden, estado))
    }


def main():
    """Repite lo pendiente siguiendo el DAG de dependencias con presupuesto global de CPU."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--listar", action="store_true", help="no ejecuta nada")
    listar = parser.parse_args().listar
    memoria = datos.database_path().parent / "regenerar.json"
    estado = json.loads(memoria.read_text(encoding="utf-8")) if memoria.exists() else {}
    if listar:
        for grupo in TAREAS:
            for orden, por in pendientes(grupo, estado).items():
                print(f"{orden}: {por}")
        return
    todas = [orden for grupo in TAREAS for orden in grupo]
    posicion = {orden: i for i, orden in enumerate(todas)}
    fallidos, veces = {}, Counter()
    activos = {}  # futuro -> (orden, cupo)
    en_curso = set()
    usados = 0

    with ThreadPoolExecutor(PRESUPUESTO_CPU) as hilos:
        while True:
            deps = construir_grafo(TAREAS, estado)
            por_hacer = {
                orden: por
                for orden in todas
                if orden not in fallidos
                and orden not in en_curso
                and (por := motivo(orden, estado))
            }
            if not por_hacer and not activos:
                break
            bloqueantes = set(por_hacer) | en_curso
            listas = [orden for orden in por_hacer if not (deps[orden] & bloqueantes)]
            # Prioridad: mayor duración estimada primero (camino crítico), luego orden en TAREAS.
            listas.sort(key=lambda o: (-estado.get(o, {}).get("segundos", 0.0), posicion[o]))
            lanzadas = False
            for idx, orden in enumerate(listas):
                libres = PRESUPUESTO_CPU - usados
                if libres <= 0:
                    break
                otra_par = any(_es_paralelo(o) for o in listas[idx + 1 :])
                cupo = _asignar_cupo(orden, libres, otra_par, usados)
                if cupo <= 0:
                    continue
                print(
                    f"{time.strftime('%H:%M')} [{cupo}c] {orden}: {por_hacer[orden]}",
                    flush=True,
                )
                futuro = hilos.submit(_ejecutar_con_cupo, orden, cupo)
                activos[futuro] = (orden, cupo)
                en_curso.add(orden)
                veces[orden] += 1
                usados += cupo
                lanzadas = True

            if not activos:
                # Si quedan tareas pendientes pero ninguna lista (p. ej. ciclo no roto), rompe por orden.
                siguiente = min(por_hacer, key=posicion.__getitem__)
                cupo = PRESUPUESTO_CPU if _es_paralelo(siguiente) else 1
                print(
                    f"{time.strftime('%H:%M')} [{cupo}c] {siguiente}: {por_hacer[siguiente]}",
                    flush=True,
                )
                futuro = hilos.submit(_ejecutar_con_cupo, siguiente, cupo)
                activos[futuro] = (siguiente, cupo)
                en_curso.add(siguiente)
                veces[siguiente] += 1
                usados += cupo
            elif not lanzadas or usados >= PRESUPUESTO_CPU:
                pass

            terminados, _ = wait(activos, return_when=FIRST_COMPLETED)
            for futuro in terminados:
                orden, cupo = activos.pop(futuro)
                en_curso.discard(orden)
                usados -= cupo
                if error := futuro.exception():
                    fallidos[orden] = str(error)
                else:
                    estado[orden] = futuro.result()
                    print(f"      {estado[orden]['segundos']:6.1f} s  {orden}", flush=True)
                    if veces[orden] == VECES_MAX:
                        fallidos[orden] = f"se ha repetido {VECES_MAX} veces"
                if orden in fallidos:
                    print(f"      FALLA {orden}\n{fallidos[orden]}", flush=True)
            memoria.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
    if fallidos:
        raise SystemExit(f"Sin regenerar: {', '.join(fallidos)}")


if __name__ == "__main__":
    main()
