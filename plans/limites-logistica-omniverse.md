# Límites de la jornada logística en Omniverse

La [jornada](../visor/README.md#jornada) ya sigue cada bastidor, carretilla y camión durante un día. Este plan recoge lo que quedó sin resolver al integrarla en la PR #80. Cada fase se cierra con sus comprobaciones y su commit. Al terminar, lo que siga siendo cierto pasa al [README del visor](../visor/README.md) o al documento dueño, y este archivo se retira.

## Orden de trabajo

### 1. Encontrar las dos misiones sin material

En la jornada de referencia, dos viajes de preforma de los días anteriores al que se muestra no encuentran bastidor y quedan en `avisos`. La exportación solo guarda los avisos de su ventana, así que hay que leerlos en `Jornada.avisos`, en [`jornada_logistica.py`](../scripts/simulacion/jornada_logistica.py).

- Seguir hacia atrás el bastidor que debía estar: recepción en `LLENOS`, subida a `ALM-ENT`, bajada a la transferencia y llegada a la línea.
- Distinguir si falta existencia, si llega tarde o si la reconstrucción lo asigna mal. Corregir solo la causa encontrada.
- Si el material de verdad no llega a tiempo, mantener el aviso y explicarlo. No cambiar la hora de la misión ni añadir existencias para ocultarlo.

**Cierre:** cada aviso tiene causa conocida y, si era un error, una prueba que lo reproduce.

### 2. Revisar la familia que sale de recepción

Cada viaje del motor es de una familia. Hoy se lleva el bastidor más antiguo de la suya que esté accesible y, si no hay, el más antiguo de cualquiera. En ese segundo caso el AGV transporta una familia distinta de la de su misión.

- Averiguar por qué no hay accesible uno de su familia: calles mezcladas, orden de llegada o falta de existencias.
- Probar calles por familia en `LLENOS`, como ya se hace en `VACIOS`, y comprobar que caben las descargas y se respeta la antigüedad dentro de cada familia.
- Adoptarlas solo si bajan los cambios de familia sin dejar camiones esperando sitio. Si no, dejar la regla actual con su motivo.

**Cierre:** el movimiento, la ficha y la misión dicen la misma familia, o la excepción se ve en la ficha.

### 3. Tratar la falta de huecos de transferencia

Cada almacén reserva dos huecos por interfaz (`transferencias` en [`geometria_logistica.py`](../scripts/distribucion_planta/geometria_logistica.py)). A menudo no bastan y la simulación usa los seis contiguos, que no forman parte del diseño. Es un problema del proceso, no del visor.

- Medir cuándo se llenan, en qué interfaz y con qué: llenos por guardar, vacíos que esperan AGV o pedidos.
- Comparar las soluciones que usaría una planta: reservar más huecos, cambiar el orden de trabajo de las retráctiles o acercar los vacíos más tarde.
- Es una decisión de operación. Antes de adoptar una, preguntar al alumno si quiere buscar fuentes de respaldo. Si cambia la capacidad de los almacenes o la implantación, actualizar sus documentos y cálculos en un cambio propio.

**Cierre:** los huecos que se usan son los del diseño, o el diseño explica por qué se recurre a otros.

### 4. Hacer que los vehículos se cedan el paso

Cada vehículo sigue su camino sin mirar a los demás. Por eso [Revisar contactos](../visor/README.md#contactos) señala cruces y, a veces, dos carretillas paradas en el mismo sitio.

1. **Estacionamiento.** Dar a cada contrapesada y retráctil un sitio de espera propio en [`carretillas.mjs`](../visor/carretillas.mjs). La [intralogística](../docs/intralogistica-automatizada.md) ya señala que las contrapesadas necesitan una posición de estacionamiento sin asignar.
2. **Almacenes y muelles.** Evitar que dos carretillas ocupen a la vez el mismo tramo de pasillo. Si la espera no cabe entre la toma y la entrega, el conflicto es de la jornada y no se arregla en el dibujo.
3. **AGV.** Las horas vienen del motor. Contrastar los cruces con las reglas y los tiempos de la [simulación de tráfico](../scripts/distribucion_planta/simular_trafico.py) antes de mover nada. Retener un AGV en el visor sin cambiar su misión falsearía la entrega.

Si ceder el paso exige cambiar el motor, explicar el alcance y las consecuencias y no abordarlo aquí. Pedir permiso antes de lanzar simulaciones anuales.

**Cierre:** no hay carretillas paradas unas dentro de otras y cada cruce que quede tiene su causa explicada.

### 5. Completar los movimientos simplificados

- **Vuelta de los vacíos.** Dibujar el bastidor vacío sobre el AGV que ya se ve volver. El movimiento `agv` guarda el número de la misión y sus horas. El camino de vuelta está en [`vehiculos.mjs`](../visor/vehiculos.mjs) y hoy el bastidor aparece en su destino a la hora de llegada. Mantener en `procedencia` que el motor no registra esa carga.
- **Remolques de 26 plazas.** Los bastidores girados dan el cuarto de vuelta de golpe sobre la horquilla. Buscar cómo se cargan en la práctica y tomarlos por el lado que corresponda, sin giro sobre la horquilla.
- **Enlaces del patio.** Los tramos que el [plano de maniobras](../data/emplazamiento/resultados/tarancon-implantacion-maniobras.dwg) no dibuja son ilustrativos. Comprobar su barrido con [`recorridos_camion.py`](../scripts/distribucion_planta/recorridos_camion.py) frente a fachada, plazas y otros camiones. Las maniobras del plano no cambian.
- **Aparcamiento.** Los coches siguen siendo ambientación, porque no hay registros de llegada. No inventar más detalle.

**Cierre:** el bastidor no salta en ningún traslado y el README distingue lo calculado de lo ilustrativo.

## Lo que se mantiene

- **Modelos de vehículos.** Los de tractora, semirremolque y turismos son solo para uso local. Git los ignora y no se nombra su origen en commits, PR ni archivos del repositorio. Una copia limpia no los incluye.
- **Contactos.** La revisión no acredita seguridad, estabilidad de la carga ni holguras reales, y no cambia ningún horario.
- **Horas del motor.** No se retocan para que el dibujo quede mejor.

## Comprobaciones

- `tests/simulacion/test_jornada_logistica.py` y `tests/distribucion_planta/test_geometria_logistica.py`, también con averías y pedidos aplazados.
- Pruebas del visor con `pnpm --dir visor test`.
- Tras cambiar la jornada, volver a exportarla con `exportar_turno.py --jornada` y pasar `./visor/omniverse.ps1 -Comprobar`.
- Repetir **Revisar contactos** en las mismas horas antes y después de la fase 4.
- Mirar capturas nuevas de recepción, expedición, pasillo y patio.
