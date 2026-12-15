# Cierre de lagunas pendientes de planta U-45 (`cov4`)

Cerrar de forma sencilla y verificable las lagunas que siguen abiertas sobre la
configuración adoptada (**`54,1 pz/h` con `cov4`**, `111.452.652,09 €/año`), sin
ampliar el alcance fuera del TFG ni editar `TFG_Memoria/`.

## Intenciones

1. **Cerrar `CUL-02` / `CUL-03` en el DES anual ([riesgo `09`](../docs/riesgos-estudio-planta.md)).**
   Medir la causa del pico (bloqueo de `CUL-02` por `CUL-03`, esperas de personal
   y averías de lavado), acotar los buffers físicos reales que faltan en el
   modelo (`CUL-01-CIERRES:salida`, `CUL-02:salida`, `CUL-01-BRUTO:entrada` y
   `CUL-02`) y ensayar como sensibilidad el relevo de pausas de `CUL-03` desde
   `CUL` ya previsto en el cuadrante. Comprobar en las seis trayectorias anuales
   si la contrapresión cumple `6/6` sin ampliar superficie ni obra; solo si el
   margen quedase comprometido, valorar pulmón interior en `U-45` o quinta
   cámara.
2. **Revalidar `SUP-08` para `89` puestos/turno (`cov4`).**
   Comprobar explícitamente duchas, aseos, vestuarios, relevo, comedor y
   taquillas para la plantilla reforzada (`292–312` personas) en
   [`validar_sup08.py`](../scripts/distribucion_planta/validar_sup08.py) y
   retirar la salvedad abierta en
   [distribución en planta](../docs/distribucion-planta.md).
3. **Generar y verificar el cuadrante nominativo anual de `cov4`.**
   Extender la programación día a día a `4` mantenedores por turno
   (`mant_polivalente = 2`, `89` puestos, `292–312` personas) y comprobar el
   cumplimiento legal y el margen bajo el `7,71 %` de absentismo en
   [dimensionado de plantilla](../docs/dimensionado-plantilla.md).
4. **Reconciliar costes de cierre y documentación dueña.**
   Reejecutar
   [`calcular_costes_cierre_plazo.py`](../scripts/fabricacion/calcular_costes_cierre_plazo.py)
   con los cierres de `CUL-02`, `SUP-08` y cuadrante `cov4`, alinear las
   referencias residuales en `docs/` (incluidos
   [rendimiento](../docs/rendimiento-produccion.md),
   [criterio de modelado](../docs/criterio-modelado-evaluacion.md),
   [costes](../docs/costes-fabricacion.md) y
   [riesgos](../docs/riesgos-estudio-planta.md)) y retirar este plan al terminar.
