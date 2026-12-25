# Corregir los supuestos de la simulación anual

Antes de cambiar personal, suministro o cierres, el año simulado tiene que contar bien las
pérdidas. Se corrigen los supuestos dudosos, se repiten los años y solo entonces se decide si hace
falta tocar la operación. Todo se razona como lo haría la planta: el código solo recoge la regla.

Los puntos salen de una revisión de la operación con Gemini Neon, Claude Opus y GPT Astra y de otra
sobre la duración de las averías con Grok y DeepSeek (2026-12-25), contrastadas con el código, los
registros y las fuentes citadas. **Nada de esto está aplicado.**

## Qué se corrige

### 1. Duración de las averías

Que las averías se parezcan a las de una línea real: muchas cortas y unas pocas largas.

- **Qué falla hoy.** La reparación media de `30 min` es una hipótesis sin fuente. La ley
  exponencial casi no da averías de varias horas en ninguna máquina. Y la campaña del caso exigente
  (`bloque_d_caso_exigente`) baja la disponibilidad al `98 %` sin alargar la reparación, solo con más
  averías. Salen tantas al día que el caso no es creíble. Además no coincide con `A980_ZF`,
  que declara `45 min`.
- **Qué se quiere.** Reparación lognormal en todas las máquinas. El tiempo entre averías sigue
  siendo exponencial sobre las horas de trabajo y su media sale de la disponibilidad:
  `media entre averías = media de reparación · A_T / (1 − A_T)`.

| Caso | `A_T` | Reparación media | `σ` del logaritmo | Media entre averías | Para qué sirve |
| --- | --- | --- | --- | --- | --- |
| Base | `99,6 %` | `45 min` | `0,95` | `186,75 h` | Decide el plazo |
| Averías largas | `99,6 %` | `4 h` | `1,0` | `996 h` | Ver si la conclusión aguanta con las mismas horas perdidas en menos paradas |
| Planta peor | `98 %` | `4 h` | `1,0` | `196 h` | Sustituye al caso exigente actual |

- **De dónde salen.**
  - *Base.* [Mahajan, Gargama y Sonawane (2024)](https://doi.org/10.21203/rs.3.rs-4928099/v1), 14
    máquinas de una línea de motores durante un año. La lognormal es la que mejor ajusta todas las
    reparaciones, con `σ` entre `0,59` y `1,15`. Las medias, calculadas con sus parámetros, van de 30
    a 67 min. La unidad no figura en la tabla: se deduce del texto, que habla en minutos.
  - *Casos de 4 h.* [Todmal et al. (2022)](https://ieomsociety.org/proceedings/2022india/484.pdf), tres
    centros de una línea de bloque, con medias de 3,4 a 4,3 h; y
    [Shen et al. (2017)](http://dx.doi.org/10.17531/ein.2017.4.15), cinco máquinas CNC, con 5,6 h de
    media calculada sobre sus 28 averías.
  - Los valores exactos de `45 min`, `4 h` y las `σ` son una elección dentro de esos rangos.
- **Las averías largas no se cuentan dos veces.** Los ensayos de paradas de 24 y 48 h en `OP-20` y
  `TAP-03` se hacen solo sobre la base.
- **Se deja como limitación.** Todas las máquinas comparten la ley: no se han encontrado datos de
  rectificadoras, inducción, hornos ni equilibradoras. Las fuentes no detallan qué paradas
  registran como avería. El `99,6 %` no se cambia.

### 2. Viaje del técnico y primera pieza, dentro de la reparación

Que una avería no pierda más de lo que dice su disponibilidad.

- **Qué falla hoy.** El motor suma a la reparación el viaje del técnico y, en las averías mecánicas,
  la primera pieza buena. `VDI 3423`, según las fuentes secundarias consultadas, ya cuenta en la
  indisponibilidad la espera y las pruebas tras reparar
  ([reglas](../docs/criterio-modelado-evaluacion.md#reglas-de-operación-de-la-planta-simulada)).
- **Qué se quiere.** El tiempo sorteado incluye viaje, reparación y primera pieza. Si sale más corto
  que el viaje y la pieza, la parada dura ese mínimo.
- **La espera a un técnico libre sigue aparte.** Depende de cuántos técnicos hay, que es justo lo que
  se quiere comparar. Es algo desfavorable y así se declara.
- La primera pieza de cada apertura no cambia, porque no viene de una avería.

### 3. El plazo se mide con la entrega real

Que cumplir el plazo signifique que las piezas están hechas a tiempo.

- **Qué falla hoy.** `margen_h` resta a la última entrada un retraso de flujo calculado con las
  piezas de todo el año. Una parada larga ya recuperada penaliza igual que un retraso al final.
- **Qué se quiere.** El plazo se mide con la hora en que se libera el cupo (`h_liberacion_cupo`).
- **El atraso durante el año se comprueba aparte.** Tiene que caber en los `325` bastidores por
  familia de `ALM-PT`, y las preformas que esperan, en `ALM-ENT`.

### 4. Reserva para las paradas semanales

Que la reserva cuente lo que de verdad se pierde al cerrar.

- **Qué falla hoy.** `evaluar_parada_semanal.py` supone en cada parada un cambio de lote de
  `OP-80` (`preparacion_s`). Es una coincidencia que no se da todas las semanas y que el año
  simulado ya cobra cuando toca.
- **Qué se quiere.** Quitar esa preparación de la antelación de `OP-70` que forma la reserva y
  recalcularla con las paradas del calendario. La regla de operación puede conservarla: el turno
  puede parar antes si ese día coincide el cambio.

## Reglas de planta que se añaden

No cambian la simulación, solo la documentación:

- **Cambio de herramienta en `OP-60/110`.** Requisito para el equipo: como máximo `10 min` de centro
  por cada 100 cigüeñales. Es la condición para sostener la admisión. Va en las
  [rutas](../docs/rutas-fabricacion.md).
- **`OP-70/80` sin nadie.** Se prolonga un turno o se adelanta el siguiente. Si no se puede, se para
  el temple para no dejar piezas sin revenir. Va en el
  [plan de contingencias](../docs/criterio-modelado-evaluacion.md#plan-único-de-emergencias-y-contingencias-iatf-16949-6123).

## Qué no se toca

Preventivo en turno, `20 min` de calentamiento en cada apertura, retrabajo del `2 %`, 16 h de
antelación en agosto, `54,5 pz/h`, cupos, reparto `4+2`, existencias adicionales de preformas, las
79 máquinas y `OP-20-RES`. La revisión no encontró un cambio que mejore el proceso. No se abre en
fin de semana ni el 31 de diciembre.

## Orden de trabajo

1. Aplicar los puntos 1 a 4, un commit por decisión. Comprobar en ensayos cortos que la media y la
   `σ` sorteadas son las declaradas, que las horas de avería dan la `A_T` del caso sin la espera al
   técnico, y que viaje y primera pieza no se suman dos veces.
2. Definir los tres casos una sola vez, en `ESCENARIOS_DISPONIBILIDAD`, y hacer que la campaña
   los lea de ahí. El `95 %` solo se usa en la campaña larga: adaptarlo a la misma ley o retirarlo.
3. **Pedir visto bueno** y lanzar las 59 semillas de los tres casos con cuatro y con tres técnicos
   (`cov4` y `cov3`), solo en los núcleos de rendimiento. Los años nuevos no se comparan semilla
   a semilla con los guardados, porque cambia el sorteo.
4. Decidir con los criterios de abajo.
5. Repetir una vez los ensayos que dependen de la campaña: paradas semanales, prueba conjunta,
   averías largas, reposición, entregas al cliente, ausencias y costes.
6. Actualizar la documentación afectada (criterio de modelado, rendimiento, plantilla y rutas),
   sin cifras de resultados, y retirar este archivo.

## Criterios fijados antes de simular

- **Plazo.** Con la base y `cov4`, los 59 años liberan los tres cupos y, descontada la reserva
  semanal, sobran al menos `8 h`. El atraso cabe en `325` bastidores por familia y las preformas, en
  `ALM-ENT`. Si se cumple, no se cambia nada de personal, suministro ni cierres.
- **Averías largas.** Si la base cumple y este caso no, la conclusión depende de una duración que no
  se conoce bien. Se explica y decide el usuario antes de tocar la operación.
- **Cuarto técnico.** Hoy se justifica con el caso exigente que se retira. Si la planta peor
  libera los cupos a tiempo en los 59 años con `cov3`, pierde ese motivo y decide el usuario. Si no,
  se queda.
