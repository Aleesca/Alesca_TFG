# Intenciones de ampliación y sensibilidades del motor DES

Plan independiente derivado de la revisión de buenas prácticas de simulación de eventos discretos (Robinson, Law, Banks et al., VDI 3633 Blatt 1) sobre `src/simulador/planta.py`, `src/simulador/motor.py` y `src/simulador/nucleo/`. Se retirará al incorporar el trabajo en el motor, sus campañas y la documentación dueña (`docs/criterio-modelado-evaluacion.md`).

## Frontera que se mantiene fuera del DES (limitaciones declaradas)

No se incorporan al motor de eventos discretos de planta, por ser servicios *offline* o subsistemas desacoplados del camino crítico de mecanizado:

- **Sala de utillaje y preajuste (`SUP-04`):** trabajo externo (SMED) en paralelo al husillo; el efecto acoplado es la parada en máquina (cambio de útil y reglaje), no la cola interna de la sala.
- **Rutinas de fluidos de corte y compresores (`SUP-05-06`):** análisis de taladrina/aceite, revisión de bombas, lodos y lecturas rutinarias. Su único acoplamiento real es el fallo de causa común, tratado abajo como escenario puntual.
- **Viajes rutinarios de viruta y residuos (`W-01`, `W-02`, `W-03A`):** atendidos por conductores residuales que no comparten las subflotas AGV de producción; solo acoplarían si un contenedor lleno detuviera una máquina o saturara a los conductores de muelles.
- **Rutinas del verificador de calidad, coordinador de mantenimiento y distribución interior de las tres salas:** representación visual/organizativa del visor sin retención directa del flujo productivo.

## Qué debe cubrir el motor a continuación (por prioridad)

### 1. Alinear el lote de reglaje en culata (`LOTE_REGLAJE` vs. rutas y recuento)
- **Problema:** `src/simulador/planta.py` fija `LOTE_REGLAJE = 1000` en todas las suboperaciones, mientras que las rutas y el recuento estático de culata (`CUL-01-A`, `CUL-03`) mantienen lotes de `20` piezas.
- **Intención:** decidir qué regla de lote rige en operación para culata, alinear `planta.py`, rutas y recuento, y evaluar el impacto en `CUL-01-A` y `CUL-03` si el lote corto sigue vigente.
- **Criterio de cierre:** coherencia entre `docs/rutas-fabricacion.md`, `docs/criterio-modelado-evaluacion.md` y `src/simulador/planta.py`, con campaña de contraste registrada en SQLite si cambia la regla.

### 2. Reposición de herramienta gastada en cuellos (`OP-60/110` y resto de mecanizado)
- **Problema:** las rutas declaran la reposición de herramienta fuera del ciclo ATC (con requisito en `OP-60/110`) y el DES solo cobra reglaje cada `1000` piezas.
- **Intención:** añadir una sensibilidad en el motor (ocupación de máquina y, si aplica, verificación de primera pieza) para comprobar el margen de plazo y utilización en `OP-60/110` y los demás cuellos sin modelar el banco de preajuste.
- **Criterio de cierre:** sensibilidad ejecutada y documentada en `docs/criterio-modelado-evaluacion.md` con su impacto en plazo anual y colas.

### 3. Verificación de primera pieza tras reglaje
- **Problema:** `verificacion_s` se dispara en aperturas y paradas no preventivas, pero no tras un reglaje periódico en máquina.
- **Intención:** evaluar en el núcleo (`src/simulador/nucleo/maquinas.cpp`) la activación de `por_verificar` tras reglaje reutilizando `verificacion_s` y medir si desplaza el cuello o el plazo.
- **Criterio de cierre:** regla decidida (activada en base o acotada como sensibilidad) y cubierta por prueba de regresión en `tests/simulacion/`.

### 4. Política de desempate en bancos paralelos (`elegir_unidad`) y contador de reglaje por unidad
- **Problema:** `elegir_unidad` en `src/simulador/nucleo/maquinas.cpp` elige siempre el menor índice libre y el contador de reglaje es global por recurso, lo que concentra carga, desgaste operativo y caminatas en las primeras unidades de bancos grandes (p. ej. `CUL-01-A`).
- **Intención:** implementar una variante o parámetro de desempate (*round-robin* / menor uso) y evaluar contador por unidad frente a la regla actual para comprobar si altera disponibilidad, caminatas, WIP o el cuello `TAP-01`.
- **Criterio de cierre:** contraste numérico registrado en SQLite y decisión documentada (mantener la regla actual como conservadora o adoptar reparto equilibrado).

### 5. Respaldo `CUL-03 → TAP-03` y escenario de fallo de causa común en `SUP-05-06`
- **Respaldo `CUL-03 → TAP-03`:** `vuelta_con_respaldo` en `src/simulador/nucleo/averias.cpp` reduce analíticamente la parada de `TAP-03` sin detraer capacidad ni operarios de `CUL-03`. Decidir si se acota declarativamente en la memoria o se modela la merma temporal de capacidad en `CUL-03` durante el desvío.
- **Fallo de causa común en servicios (`SUP-05-06`):** añadir un escenario discreto de contingencia con `paradas_fijadas` (caída de un circuito de taladrina/aceite o de aire comprimido, análogo al corte eléctrico existente) para cuantificar el impacto conjunto sobre las tres familias sin modelar la sala.
- **Criterio de cierre:** escenario de servicios comunes ensayado y criterio de respaldo cerrado en `docs/criterio-modelado-evaluacion.md`.
