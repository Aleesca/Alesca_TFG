"""Regenera los resultados guardados y se salta los que no han cambiado.

Recorre ``TAREAS`` en orden. Un cálculo se repite si ha cambiado su código, el de los módulos que
importa o el motor, algún valor que leyó del almacén o lo que dejó guardado. Da vueltas hasta que
no queda nada pendiente, porque algunos registros se leen entre sí. Si se interrumpe, la siguiente
llamada sigue donde estaba. Lo que recuerda de cada cálculo queda junto a la base local, así que la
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
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path

import almacen_datos as datos

VUELTAS_MAX = 6
SIMULTANEAS = 4
NUCLEO = datos.ROOT / "src/simulador/nucleo"
# Guardan valores o reparten trabajo: cambiarlos no cambia ningún resultado.
SIN_EFECTO = ("almacen_datos.py", "paralelo.py")
# Lo de una misma línea va a la vez; los que reparten su trabajo entre procesos van solos.
TAREAS = tuple(
    tuple(orden.strip() for orden in linea.split("|"))
    for linea in """
definicion_piezas/derivar_definicion_piezas.py | fabricacion/calcular_balance_tapa.py | fabricacion/calcular_reservas_tapa.py | fabricacion/calcular_reservas_ciguenal.py
fabricacion/calcular_ruta_ciguenal.py | fabricacion/validar_fabricacion_tapa.py | definicion_piezas/registrar_cobertura_requisitos_tapa.py | fabricacion/amarres/calcular_mecanica_tapa.py
fabricacion/amarres/calcular_amarres_tapa_culata.py | fabricacion/calcular_produccion_preliminar.py | fabricacion/calcular_escenarios_produccion.py | fabricacion/calcular_recuento_puestos.py
fabricacion/calcular_ruta_completa.py | plantilla/catalogar_fases_atencion.py | plantilla/analizar_metodo_humano_sup03.py | plantilla/contrastar_fases_atencion.py
fabricacion/verificar_suministro_preformas.py | distribucion_planta/calcular_encaje_comercial.py | distribucion_planta/comprobar_reservas.py | distribucion_planta/simular_trafico.py
distribucion_planta/calcular_aparcamiento_operativo.py | distribucion_planta/medir_giros_pci.py | distribucion_planta/replantear_op_in.py | distribucion_planta/validar_sup08.py
plantilla/dimensionar_cobertura.py | plantilla/dimensionar_relevistas.py | simulacion/calcular_leyes_averia.py | emplazamiento/calcular_sensibilidad_ahp.py
simulacion/dimensionar_intralogistica.py | plantilla/cobertura_turno.py | plantilla/cuadrante_anual.py | simulacion/contrastar_continuidad_fabricacion.py
simulacion/contrastar_tornos_op20.py | simulacion/contrastar_parada_cul_a.py | simulacion/simular_reparto_local_culata.py | distribucion_planta/dimensionar_servicios_personal.py
simulacion/cerrar_capacidad.py
simulacion/contrastar_manutencion_comercial_iu.py
simulacion/piloto_integrado.py --publicar
simulacion/contrastar_disponibilidad_estocastica.py
simulacion/contrastar_disponibilidad_estocastica.py --modo largo
simulacion/dimensionar_muelles_des.py
plantilla/colas_almacen.py | plantilla/contrastar_conductores_residuales.py
simulacion/ensayar_personal_ciguenal.py
simulacion/ensayar_capacidad_reparto.py
simulacion/ensayar_capacidad_reparto.py --con-bajas
simulacion/ensayar_ausencias.py
simulacion/validar_plazo_cobertura_continua.py
simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py
simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py --mantenimiento cov3
plantilla/cubrir_huecos_relevistas.py
simulacion/ensayar_plazo_ausencias.py
simulacion/evaluar_parada_semanal.py
simulacion/ensayar_averias_por_tipo.py
simulacion/ensayar_recorridos_y_preventivo.py --lanzar
simulacion/ensayar_recorridos_y_preventivo.py --lanzar --preagosto
simulacion/ensayar_recorridos_y_preventivo.py --lanzar --cierre
simulacion/comprobar_reposicion.py --rehacer
simulacion/comprobar_reposicion.py --criticas
simulacion/ensayar_prueba_conjunta.py --lanzar && simulacion/ensayar_prueba_conjunta.py --contraste-crn
simulacion/evaluar_traslado_vacios_alm_pt.py
simulacion/comprobar_salvaguardas_retractiles.py
simulacion/ensayar_intralogistica_agv_anual.py
simulacion/ensayar_cargadores_puestos_fijos.py
simulacion/ensayar_respaldos_planta_peor.py
simulacion/ensayar_parque_minimo.py
simulacion/planificar_respuesta_averias.py
simulacion/comprobar_contingencias_98_y_op20.py
simulacion/comprobar_entregas_cliente.py
plantilla/comprobar_mandos.py
plantilla/dimensionar_plantilla.py
fabricacion/calcular_costes_maquinaria_cnc.py | fabricacion/calcular_costes_maquinaria_especial.py | fabricacion/calcular_costes_mantenimiento.py | fabricacion/comparar_refuerzo_mantenimiento.py
fabricacion/calcular_costes_energia.py | fabricacion/calcular_costes_laboral.py | fabricacion/calcular_costes_complementarios.py | fabricacion/calcular_costes_emplazamiento_nave.py
fabricacion/calcular_costes_estanterias_manutencion.py | fabricacion/calcular_costes_preformas.py
fabricacion/calcular_costes_cierre_conjunto.py | fabricacion/calcular_costes_cierre_plazo.py
fabricacion/calcular_costes_consolidados.py
""".strip().splitlines()
)
# Estos solo simulan los años que falten en su registro: para repetirlos hay que retirarlo antes.
RESULTADOS = "results/fabricacion"
REANUDAN = {
    "simulacion/ensayar_recorridos_y_preventivo.py --lanzar": f"{RESULTADOS}/fase2-huecos.json",
    "simulacion/ensayar_recorridos_y_preventivo.py --lanzar --preagosto": (
        f"{RESULTADOS}/averias-preagosto.json"
    ),
    "simulacion/ensayar_recorridos_y_preventivo.py --lanzar --cierre": (
        f"{RESULTADOS}/cierre-limitaciones.json"
    ),
    "simulacion/ensayar_prueba_conjunta.py --lanzar": f"{RESULTADOS}/prueba-conjunta.json",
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
    importados = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            importados.update(alias.name for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.module and not nodo.level:
            importados.update(
                (nodo.module, *(f"{nodo.module}.{alias.name}" for alias in nodo.names))
            )
        elif (
            isinstance(nodo, (ast.Module, ast.FunctionDef, ast.ClassDef))
            and ast.get_docstring(nodo, clean=False) is not None
        ):
            nodo.body[0].value.value = ""
    huella = hashlib.sha256(ast.dump(arbol).encode()).hexdigest()
    return huella, {archivo for nombre in importados if (archivo := _modulo(nombre))}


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


def ejecutar(orden):
    """Ejecuta un cálculo y devuelve lo que hay que recordar de él; falla si termina con error."""
    inicio = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="regenerar-") as carpeta:
        for parte in orden.split(" && "):
            if parte in REANUDAN:
                datos.unlink(REANUDAN[parte], missing_ok=True)
            guion, *argumentos = parte.split()
            proceso = subprocess.run(
                [sys.executable, str(datos.ROOT / "scripts" / guion), *argumentos],
                check=False,
                env={**os.environ, datos.REGISTRO: carpeta, "PYTHONUTF8": "1"},
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if proceso.returncode:
                raise RuntimeError(proceso.stderr[-2000:])
        accesos = leer_accesos(carpeta)
    segundos = round(time.perf_counter() - inicio, 1)
    return {"codigo": huella_codigo(orden), **accesos, "segundos": segundos}


def main():
    """Repite lo pendiente hasta que todo queda al día; termina con error si algo falla."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--listar", action="store_true", help="no ejecuta nada")
    listar = parser.parse_args().listar
    memoria = datos.database_path().parent / "regenerar.json"
    estado = json.loads(memoria.read_text(encoding="utf-8")) if memoria.exists() else {}
    fallidos = {}
    for vuelta in range(1, VUELTAS_MAX + 1):
        repetidos = 0
        for grupo in TAREAS:
            pendientes = {
                orden: por
                for orden in grupo
                if orden not in fallidos and (por := motivo(orden, estado))
            }
            repetidos += len(pendientes)
            for orden, por in pendientes.items():
                print(f"{time.strftime('%H:%M')} {orden}: {por}", flush=True)
            if listar or not pendientes:
                continue
            with ThreadPoolExecutor(SIMULTANEAS) as hilos:
                futuros = {orden: hilos.submit(ejecutar, orden) for orden in pendientes}
            for orden, futuro in futuros.items():
                if error := futuro.exception():
                    fallidos[orden] = str(error)
                    print(f"      FALLA {orden}\n{error}", flush=True)
                else:
                    estado[orden] = futuro.result()
                    print(f"      {estado[orden]['segundos']:6.1f} s  {orden}", flush=True)
            memoria.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
        print(f"Vuelta {vuelta}: {repetidos} cálculos", flush=True)
        if listar or not repetidos:
            break
    else:
        fallidos["convergencia"] = f"siguen cambiando registros tras {VUELTAS_MAX} vueltas"
    if fallidos:
        raise SystemExit(f"Sin regenerar: {', '.join(fallidos)}")


if __name__ == "__main__":
    main()
