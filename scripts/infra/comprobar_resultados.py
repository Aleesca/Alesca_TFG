"""Recalcula resultados guardados y falla si el código ya no los reproduce.

Ejecuta cada productor completo, pero compara lo que iba a guardar y no escribe nada. De las
campañas anuales, que no repite, comprueba que se corrieron con la planta y los parámetros
actuales. Un cambio intencionado se resuelve ejecutando el productor o la campaña y guardando
el almacén en el mismo cambio. Con argumentos comprueba solo esos productores:

    bash scripts/uv.sh run --locked python scripts/infra/comprobar_resultados.py
"""

import contextlib
import io
import math
import os
import runpy
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import islice
from pathlib import Path

import almacen_datos as datos

# Productores rápidos; los del motor ejecutan sus propios casos.
PRODUCTORES = (
    "definicion_piezas/derivar_definicion_piezas.py",
    "definicion_piezas/registrar_cobertura_requisitos_tapa.py",
    "distribucion_planta/calcular_aparcamiento_operativo.py",
    "distribucion_planta/calcular_encaje_comercial.py",
    "distribucion_planta/comprobar_reservas.py",
    "distribucion_planta/dimensionar_servicios_personal.py",
    "distribucion_planta/medir_giros_pci.py",
    "distribucion_planta/replantear_op_in.py",
    "distribucion_planta/simular_trafico.py",
    "distribucion_planta/validar_sup08.py",
    "emplazamiento/calcular_sensibilidad_ahp.py",
    "fabricacion/amarres/calcular_amarres_tapa_culata.py",
    "fabricacion/amarres/calcular_mecanica_tapa.py",
    "fabricacion/calcular_balance_tapa.py",
    "fabricacion/calcular_costes_cierre_conjunto.py",
    "fabricacion/calcular_costes_cierre_plazo.py",
    "fabricacion/calcular_costes_complementarios.py",
    "fabricacion/calcular_costes_consolidados.py",
    "fabricacion/calcular_costes_emplazamiento_nave.py",
    "fabricacion/calcular_costes_estanterias_manutencion.py",
    "fabricacion/calcular_costes_mantenimiento.py",
    "fabricacion/calcular_costes_maquinaria_cnc.py",
    "fabricacion/calcular_costes_maquinaria_especial.py",
    "fabricacion/calcular_costes_preformas.py",
    "fabricacion/calcular_escenarios_produccion.py",
    "fabricacion/calcular_produccion_preliminar.py",
    "fabricacion/calcular_recuento_puestos.py",
    "fabricacion/calcular_reservas_tapa.py",
    "fabricacion/calcular_ruta_ciguenal.py",
    "fabricacion/calcular_ruta_completa.py",
    "fabricacion/comparar_refuerzo_mantenimiento.py",
    "fabricacion/validar_fabricacion_tapa.py",
    "fabricacion/verificar_suministro_preformas.py",
    "plantilla/analizar_metodo_humano_sup03.py",
    "plantilla/catalogar_fases_atencion.py",
    "plantilla/contrastar_fases_atencion.py",
    "plantilla/dimensionar_cobertura.py",
    "plantilla/dimensionar_relevistas.py",
    "plantilla/simular_cobertura_turno.py",
    "simulacion/calcular_leyes_averia.py",
    "simulacion/comprobar_entregas_cliente.py",
    "simulacion/contrastar_continuidad_fabricacion.py",
    "simulacion/contrastar_disponibilidad_estocastica.py",
    "simulacion/contrastar_manutencion_comercial_iu.py",
    "simulacion/contrastar_tornos_op20.py",
    "simulacion/dimensionar_intralogistica.py",
    "simulacion/piloto_integrado.py --publicar",
    "simulacion/planificar_respuesta_averias.py",
)
# Margen para la última cifra de exp o log, que cambia entre bibliotecas de C.
TOLERANCIA = 1e-9
# Cuenta las esperas mayores que cero exacto: ese mismo redondeo mueve alguna misión.
TOLERANCIA_CAMPO = {"misiones_retenidas_pct": 0.1}
DIFERENCIAS_MOSTRADAS = 5
# Ensayos que solo añade ``piloto_integrado.py --incluir-p2``; el almacén guarda una versión anterior.
NO_RECALCULADO = ("results/fabricacion/piloto-integrado.json/riesgos_p2: falta",)


def diferencias(guardado, nuevo, ruta=""):
    """Rutas en las que dos documentos difieren, con sus dos valores."""
    if isinstance(guardado, dict) and isinstance(nuevo, dict):
        for clave in dict.fromkeys((*guardado, *nuevo)):
            if clave in guardado and clave in nuevo:
                yield from diferencias(guardado[clave], nuevo[clave], f"{ruta}/{clave}")
            else:
                yield f"{ruta}/{clave}: {'falta' if clave in guardado else 'sobra'}"
    elif isinstance(guardado, list) and isinstance(nuevo, list):
        if len(guardado) != len(nuevo):
            yield f"{ruta}: {len(guardado)} elementos -> {len(nuevo)}"
        for i, pareja in enumerate(zip(guardado, nuevo, strict=False)):
            yield from diferencias(*pareja, f"{ruta}/{i}")
    elif isinstance(guardado, float) and isinstance(nuevo, float):
        margen = TOLERANCIA_CAMPO.get(ruta.rpartition("/")[2], TOLERANCIA)
        if not math.isclose(guardado, nuevo, rel_tol=TOLERANCIA, abs_tol=margen):
            yield f"{ruta}: {guardado!r} -> {nuevo!r}"
    elif type(guardado) is not type(nuevo) or guardado != nuevo:
        yield f"{ruta}: {guardado!r:.80} -> {nuevo!r:.80}"


def comprobar(orden):
    """Ejecuta un productor y devuelve su tiempo y las diferencias de lo que guardaría."""
    guion, *argumentos = orden.split()
    vistos, fallos = set(), []

    def comparar(ruta, valor, *, suffix="\n", **opciones):
        nombre = datos.logical_name(ruta)
        texto = datos.json.dumps(
            valor,
            **{k: v for k, v in opciones.items() if k not in ("encoding", "newline")},
        )
        cambios = (
            f"{nombre}{cambio}" for cambio in diferencias(datos.load(ruta), datos.json.loads(texto))
        )
        nuevos = (c for c in cambios if c not in NO_RECALCULADO)
        fallos.extend(islice(nuevos, DIFERENCIAS_MOSTRADAS))
        vistos.add(nombre)
        return len(texto + suffix)

    def comparar_texto(ruta, texto, **opciones):
        # El almacén anota fuera del repositorio que ha restaurado su base.
        if not ruta.resolve().is_relative_to(datos.ROOT):
            return escribir(ruta, texto, **opciones)
        if ruta.read_text(encoding="utf-8") != texto:
            fallos.append(f"{ruta.name}: cambia el archivo generado")
        return len(texto)

    escribir = Path.write_text
    datos.save = comparar
    Path.write_text = comparar_texto
    sys.argv = [guion, *argumentos]
    inicio = time.perf_counter()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(datos.ROOT / "scripts" / guion), run_name="__main__")
    except SystemExit as salida:
        if salida.code:
            fallos.append(f"terminó con {salida.code!r}")
    except Exception as error:  # noqa: BLE001 - un productor roto no oculta los demás
        fallos.append(f"{type(error).__name__}: {error}")
    if not vistos:
        fallos.append("no guardó ningún documento")
    return time.perf_counter() - inicio, len(vistos), fallos


def campanas_desfasadas():
    """Campañas guardadas con una planta o unos parámetros distintos de los actuales."""
    import ensayar_fiabilidad_plazo_cobertura_continua as fiabilidad
    import ensayar_prueba_conjunta as conjunta
    import ensayar_recorridos_y_preventivo as recorridos
    from simulador import planta

    resultados = "data/fabricacion/resultados"
    comprobaciones = [
        ("averias-por-tipo", "/escenarios/A980_ZF/casos", "huella_planta", planta.huella()),
        ("respuesta-averias", "/doble_op20/casos", "huella_config", recorridos.huella_ensayo()),
        ("prueba-conjunta", "/casos", "huella_config", conjunta.huella()),
    ]
    for nombre, puntero, campo, actual in comprobaciones:
        casos = datos.load(f"{resultados}/{nombre}.json", pointer=puntero)
        if any(caso[campo] != actual for caso in casos.values()):
            yield f"{nombre}: {campo}"
    for nombre, mantenimiento in (("cobertura-continua", "cov4"), ("cov3", "cov3")):
        documento = f"{resultados}/fiabilidad-plazo-{nombre}.json"
        guardada = datos.load(documento, pointer="/meta/huella_config")
        if guardada != fiabilidad.huella_configuracion(mantenimiento):
            yield f"fiabilidad-plazo-{nombre}: huella_config"


def main():
    """Comprueba los productores en paralelo y termina con error si alguno cambia."""
    ordenes = sys.argv[1:] or PRODUCTORES
    # Un proceso nuevo por productor: ninguno hereda el estado de otro.
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1), max_tasks_per_child=1) as procesos:
        resultados = procesos.map(comprobar, ordenes)
        malos = 0
        for orden, (segundos, documentos, fallos) in zip(ordenes, resultados, strict=True):
            malos += bool(fallos)
            estado = "DISTINTO" if fallos else "igual"
            print(f"{estado:8} {segundos:6.1f} s  {documentos} doc.  {orden}")
            for fallo in fallos:
                print(f"         {fallo}")
    print(f"{len(ordenes) - malos} de {len(ordenes)} productores reproducen lo guardado")
    desfasadas = [] if sys.argv[1:] else list(campanas_desfasadas())
    for campana in desfasadas:
        print(f"DISTINTO campaña guardada con otra configuración: {campana}")
    return bool(malos or desfasadas)


if __name__ == "__main__":
    raise SystemExit(main())
