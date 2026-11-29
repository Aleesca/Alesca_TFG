# Intenciones para medir el pool de la campaña Monte Carlo

Quiero medir, en este equipo, cuántos procesos del pool ya escrito acortan el reloj de pared de la campaña larga de personal sin cambiar ningún resultado de réplica. El equipo es el Intel Core Ultra 9 275HX, con 8 núcleos de rendimiento y 16 de eficiencia, 32 GB de RAM y una RTX 5080 Laptop. Esta unidad no porta el motor a la GPU, no parte una réplica y no cambia el muestreo. [Campaña de 18.000 entradas](../docs/dimensionado-plantilla.md#contraste-continuo-de-18000-entradas-por-familia-en-u-45-com)

## Medición

Quiero repetir `scripts/contrastar_personal_estocastico.py` en modo largo, con la semilla `20261116`, sin `tracemalloc`, y con `registrar_traza=False` y `conservar_intervalos=False`. El lanzamiento documentado de esa campaña es `--modo largo --procesos 4`. Quiero el mismo lote a 1, 4, 8 y 12 procesos.

En la misma pasada quiero comparar dos despachos. El primero es el pool que hoy se abre y se cierra en cada perfil. El segundo es un solo `ProcessPoolExecutor` para todos los pares escenario-perfil. Cada réplica sigue pidiendo su flujo con `flujos_rango` por su índice.

Quiero anotar el reloj de pared de cada lote y comprobar que cada réplica repite el resultado ya publicado. Ocho y doce quedan como candidatos: ocho por los núcleos de rendimiento y doce por las réplicas de cada perfil. Ninguno queda elegido hasta ver esa medición. El pico de 46 MB de `tracemalloc` en `R0_nominal` no mide el RSS del proceso.

## Después de la medición

Si el reloj de pared lo justifica, quiero dejar de encolar el fallo operativo cuando el tiempo hasta el fallo no cabe en el tramo conocido. Durante `ESPERANDO_PERSONAL` la unidad sigue `OCUPADA` y ese intervalo tiene que seguir descontando el reloj de fallo. El cambio solo entra si `A996_base` y `A980_ZF` repiten, réplica a réplica, la campaña publicada. El factor único de `_muestrear_suboperacion` no se toca.

## Fuera de esta unidad

No quiero hilos, ni fundir fases, ni llevar la cola de eventos a la RTX 5080. La utilización, la ley de fallo y el ciclo E1 de TAP-01 quedan como están.
