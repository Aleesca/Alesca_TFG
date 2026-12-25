# Plan técnico para corregir la coherencia de la simulación anual

Este plan concreta cómo ejecutar
[intenciones-coherencia-simulacion-anual.md](intenciones-coherencia-simulacion-anual.md).
Se ordena de menor a mayor coste de cómputo y separa las correcciones sin
simulación anual de las regeneraciones en SQLite que requieren visto bueno previo
y coordinación con [implementar-intralogistica-agv-motor.md](implementar-intralogistica-agv-motor.md).

## Bloque 1. Correcciones de código y pruebas (sin campaña anual)

### 1.1 Identificación exacta del preventivo aplazado

- **Problema verificado:** `Motor::empezar_preventivo` en
  [averias.cpp](../src/simulador/nucleo/averias.cpp) llama a
  `activar_parada(u, ahora)` en vez de conservar `p.pedido` y el tipo de parada.
  [piloto_integrado.py](../scripts/simulacion/piloto_integrado.py) (l. 455–463)
  filtra `res.paradas_hechas` comparando `(recurso, unidad, pedida)` contra las
  fechas originales pedidas. Toda intervención aplazada (~87 %, `3.291,6 h` de
  `3.773,5 h` en `s20263054`) pasa a `reparacion_correctiva_h` en
  [dimensionar_ajuste_minimo.py](../scripts/simulacion/dimensionar_ajuste_minimo.py),
  bajando la disponibilidad publicada de `99,58 %` a `98,69 %` en base.
- **Cambio concreto:**
  1. Conservar en `ParadaHecha` el indicador explícito `es_preventiva` (o
     separar el acumulado de tiempo preventivo de máquina en el núcleo) y
     guardar en `empezar_preventivo` la fecha solicitada `p.pedido` además del
     inicio real si se necesita diagnóstico de aplazamiento.
  2. Actualizar `motor.py`, `caso.cpp`/`medida.cpp` (subiendo `_VERSION_FORMATO`
     si cambia la serialización binaria, agrupado con el bloque AGV para no subir
     versión dos veces) y [piloto_integrado.py](../scripts/simulacion/piloto_integrado.py)
     para sumar `preventivo_fijado_por_recurso_h` directamente por tipo de parada.
  3. Añadir prueba de regresión en `tests/simulador/test_averias_personal.py` y
     `tests/simulacion/test_ajuste_minimo.py` con un preventivo que se aplaza por
     máquina ocupada o falta de técnico, comprobando que sus horas cuentan como
     preventivo fijado y no distorsionan `disponibilidad_correctiva_pct`.

### 1.2 Reserva `ALM-ENT` e inclusión de `20263055`

- **Problema verificado:** `traslado-vacios-alm-pt.json#/reposicion/reserva_adoptada_S4`
  calcula `90 / 115 / 119` bastidores adicionales (`329 / 331 / 335` totales),
  mientras [distribucion-planta.md](../docs/distribucion-planta.md) (l. 840–842)
  y [ensayar_fiabilidad_plazo_cobertura_continua.py](../scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py)
  (l. 169, 264 y 1217) conservan `88 / 109 / 123` (`327 / 325 / 339`). Además,
  [evaluar_traslado_vacios_alm_pt.py](../scripts/simulacion/evaluar_traslado_vacios_alm_pt.py)
  y [comprobar_salvaguardas_retractiles.py](../scripts/simulacion/comprobar_salvaguardas_retractiles.py)
  solo cargan las 3 semillas de menor margen de `prueba-conjunta`, omitiendo la
  semilla de cola máxima `20263055` (`57` bastidores). Al incluir `20263055`, el
  nivel documentado de tapa (`325`) sufre rotura (`−1` bastidor), mientras el
  calculado (`331`) aguanta con `+5` bastidores libres.
- **Cambio concreto:**
  1. Hacer que `trayectorias()` en
     [evaluar_traslado_vacios_alm_pt.py](../scripts/simulacion/evaluar_traslado_vacios_alm_pt.py)
     y [comprobar_salvaguardas_retractiles.py](../scripts/simulacion/comprobar_salvaguardas_retractiles.py)
     incorpore también la semilla de mayor cola simultánea de
     `cierre-limitaciones.json` (`20263055`, leída dinámicamente por criterio).
  2. Leer los niveles de `ALM-ENT` desde SQLite (en vez de literales `327/325/339`)
     en [ensayar_fiabilidad_plazo_cobertura_continua.py](../scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py).
  3. Retirar las comprobaciones heredadas contra `673` huecos en
     `ensayar_prueba_conjunta.py` y `comprobar_reposicion.py`, y retirar el
     indicador obsoleto `cabe_culata_alm_ent` en `ensayar_plazo_ausencias.py`.

### 1.3 Trazabilidad en campañas y limpieza de deuda menor

- Guardar `huella_planta` y una versión explícita de métricas en `meta` y por
  trayectoria de `fiabilidad-plazo-cobertura-continua.json` y
  `fiabilidad-plazo-cov3.json`, y en `respuesta-averias.json#/cov3` con la
  configuración real de `cov3` (no la huella de `cov4`).
- En [simular_cobertura_turno.py](../scripts/plantilla/simular_cobertura_turno.py):
  eliminar el `import` duplicado (l. 1027/1030), eliminar el alias redundante
  `sin_desp = con_desp` (l. 896) y renombrar o aclarar las claves `mttr_45m_*`
  que ya evalúan `A980_ZF` a `240 min`.

## Bloque 2. Alineación documental en `docs/`

Actualizar sin incrustar resultados de cálculo (enlazando claves SQLite):

1. [docs/criterio-modelado-evaluacion.md](../docs/criterio-modelado-evaluacion.md):
   - **Averías de `48 h` (l. 907):** sustituir «ninguna cumple el plazo» a mitad
     de año por el hecho real (`OP-20` incumple al cierre y `TAP-03` no cubre la
     reserva semanal ni a mitad ni al cierre), que sigue justificando `OP-20-RES`
     y el lavado externo.
   - **Doble avería de `OP-20` (l. 997):** alinear con
     `respuesta-averias.json#/doble_op20/respuesta` (`24 h` con paradas semanales
     incluso antes de agosto; `96 h` como máximo ensayado solo plazo, no cota
     exacta).
   - **Regla de decisión y umbral de `8 h`:** explicar que las `8 h` netas son un
     colchón operativo propio de un turno fijado para la base, no un estándar
     industrial; precisar que en `A996_largas` se cumplen los cupos y la reserva
     semanal sin acreditar el colchón de un turno ni todavía `ALM-ENT` dinámico.
   - **`cov4` frente a `cov3` y ruido de semilla única:** justificar `cov4` por
     reducción de espera de mantenimiento y contención de daños ante degradación,
     no por plazo ni por dominancia en `respuesta-averias`; declarar el ruido de
     bifurcación discreta (~`8 h`) en trayectorias aisladas y aclarar que los
     colapsos `cov3` en `A980_ZF` están condicionados por la congelación del
     último turno fuera de plazo en `calendario.cpp`.
   - **Primera pieza tras avería mecánica:** dejar constancia de que absorberla
     en `u.reparacion_prevista` evita doble cómputo `VDI 3423` con sesgo
     despreciable en MTTR (`+0,36–0,54 %`) y efecto marginal (`< 0,03 %`) sobre
     la carga del personal directo.
   - **Paradas semanales (`parada-semanal.json`):** aclarar las `119,4 h` de la
     primera recuperación DES frente a la hipótesis analítica no acumulativa y
     explicitar que la cota de `16,1 h` depende de la operación desatendida de
     `OP-80` (`b2`; sin ella, `b1` exigiría ~`80 h/año`).
   - **Entregas al cliente (`325` bastidores):** fundamentar la suficiencia en la
     medida directa de las 59 réplicas y la parada conjunta de agosto, acotando
     que la cota analítica de Valladolid excede `325` en una réplica aislada de
     culata (`335`).
2. [docs/distribucion-planta.md](../docs/distribucion-planta.md): sustituir los
   niveles literales `88/109/123` (`327/325/339`) por referencia a
   `traslado-vacios-alm-pt.json#/reposicion/reserva_adoptada_S4` y reflejar la
   inclusión de la semilla de cola máxima.
3. [docs/rendimiento-produccion.md](../docs/rendimiento-produccion.md): mantener
   la distinción entre objetivo del `99 %` y acreditación Monte Carlo `95/95`
   (`59` semillas), aclarando que ampliar a `299` semillas solo cierra el error
   de muestreo dentro del modelo y no el error de especificación.

## Bloque 3. Regeneración ordenada de SQLite y nuevas sensibilidades (con visto bueno)

Ejecutar en este orden estricto, **coordinando el paso 4 con el cierre del plan
de intralogística AGV/AMR** para no duplicar campañas pesadas:

1. **Dependencias del cuadrante (primero):** regenerar `ensayo-ausencias.json`,
   `personal-ciguenal.json`, `ensayo-capacidad-reparto-continua.json`,
   `capacidad-cobertura-continua-p08.json`, `capacidad-cobertura-continua-bajas.json`
   y `piloto-integrado.json`. Comprobar si cambia alguna tolerancia o cesión en
   [programacion_turnos.py](../scripts/plantilla/programacion_turnos.py); si no
   cambia, las tablas de bajas siguen siendo válidas; si cambia, regenerar el
   cuadrante antes de la campaña.
2. **Contrastes de disponibilidad y costes:** regenerar
   `contraste-disponibilidad-estocastica.json`,
   `contraste-disponibilidad-estocastica-largo.json` (retirando `A950_estres` e
   incorporando `A996_largas` y lognormal), `comparativa-refuerzo-mantenimiento-v300000.json`,
   `cobertura-turno.json` (tras la limpieza del Bloque 1.3) y la cadena de costes
   (`calcular_costes_consolidados.py` y `costes-cierre-plazo-v300000.json`).
3. **Nuevas sensibilidades acotadas:**
   - barrido con `MTTR = 4 h` (`σ = 1,0`) en `A_T ∈ {99,0 %, 98,5 %}` (y corte
     neto sobre `16,1 h` también informado en Bloque C);
   - balance dinámico de `ALM-ENT` alimentado con la peor cola de `A996_largas`
     (`210` bastidores);
   - `prueba-conjunta --contraste-crn` ampliado de `3` a `15–30` parejas para
     obtener un IC95 con potencia real.
4. **Cierre final único de campañas y dependientes:** tras aplicar también el
   plan de intralogística AGV/AMR, repetir una sola vez las campañas de `59`
   semillas (`cov4` y `cov3`) —y, si se aprueba como cierre opcional de `~12 min`,
   `299` semillas en Bloque A `cov4`— y todos los ensayos dependientes
   (`parada-semanal`, `plazo-cobertura-continua`, `plazo-ausencias`,
   `fase2-huecos`, `averias-preagosto`, `cierre-limitaciones`, `prueba-conjunta`,
   `respuesta-averias`, `reposicion-consumo-real`, `reposicion-colas-criticas`,
   `entregas-cliente`, `traslado-vacios-alm-pt`, `salvaguardas-retractiles` y
   costes finales).

## Verificación de cierre

- `scripts/uv.ps1 run --locked python scripts/infra/gestionar_datos.py verificar`
  con integridad y huellas `ok`.
- Batería de `pytest` sobre `tests/simulador/`, `tests/simulacion/` y
  `tests/plantilla/` en verde, incluyendo la regresión de preventivos aplazados.
- Comprobar que en todos los registros regenerados
  `disponibilidad_correctiva_pct` en base reproduce `~99,58 %`, `preventivo_fijado_h`
  concilia con `3.773,5 h`, ningún registro activo conserva `A950_estres` ni
  `MTTR` exponencial antiguo y `traslado-vacios-alm-pt` cierra con `0` roturas
  incluyendo `20263055`.
