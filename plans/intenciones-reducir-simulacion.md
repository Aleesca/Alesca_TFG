# Intenciones para reducir la simulación y sus pruebas

Quiero que la simulación de eventos discretos haga exactamente lo mismo con bastante menos código.
La limpieza anterior ordenó el proyecto, pero apenas redujo la simulación: se siguen acumulando
abstracciones, scripts sueltos, comentarios y pruebas. Esta vez el resultado se mide por lo que
desaparece. Mover código de sitio o cambiar unas pruebas por otras no cuenta.

## Base y límites

- Parto de la rama `refactor/regression-ci-and-cleanup` (PR #68), en el commit `08abb456`.
- Alcance: `src/simulador/`, `scripts/simulacion/`, los scripts de `scripts/plantilla/` que simulan
  y sus pruebas. El resto solo se toca si comparte código con ellos.
- Los resultados no cambian: ni los del motor, ni los guardados en el almacén, ni el orden de los
  sorteos.
- No se lanzan campañas anuales sin preguntarme. No se tocan `data/` ni `TFG_Memoria/`.
- Antes de quitar una regla u opción del motor, miro qué representa en la planta. Que un script no
  la use hoy no basta si describe algo real del proceso.
- Retirar un estudio entero (script, documento y clave guardada) lo decido yo sobre una lista. Lo
  demás se hace sin consultarme.

## Punto de partida

| Medida | Antes | Después |
| --- | ---: | ---: |
| Líneas del motor y su puente (`src/simulador/`) | 7.100 | 6.757 |
| Líneas de `scripts/simulacion/` | 19.973 | 17.152 |
| Funciones de más de 100 líneas (`src/simulador`, `scripts/simulacion`, `scripts/plantilla`) | 59 | 49 |
| Líneas de pruebas, todo el proyecto | 8.995 | 7.454 |
| Líneas de pruebas de `simulador` y `simulacion` | 5.222 | 3.932 |
| Funciones de prueba, todo el proyecto | 449 | 360 |
| Casos de prueba, todo el proyecto | 577 | 459 |
| Duración de la suite en local, en serie | 70 s | 24 s |
| Trabajo de pruebas en GitHub | 2 min 56 s | |
| Trabajo de resultados guardados en GitHub | 5 min 8 s | |

Las líneas son totales, con comentarios y líneas en blanco, y con el formateador ya pasado. El
«después» se mide igual y en el mismo equipo:

```bash
git ls-files 'src/simulador/*' | xargs cat | wc -l
git ls-files 'scripts/simulacion/*.py' | xargs cat | wc -l
git ls-files 'tests/*.py' | xargs cat | wc -l
sh scripts/uv.sh run --locked --extra cad --group geometria pytest -q --durations=25
```

Ninguna fila puede subir. Las de líneas, pruebas y duración de la suite tienen que bajar de forma
clara. Si una idea añade más código del que quita, se descarta.

## Qué aprovechar de cada propuesta

Tres modelos hicieron la misma limpieza por separado. Me quedo con lo mejor de cada uno.

**Opus** (`t3/limpieza-ci-opus-5-6-high`, base de esta PR). Fue el que más redujo, y su método es
el que quiero seguir: convertir código repetido en tablas de datos y definir cada supuesto una vez.

- Ya está: comparación automática de los resultados guardados con su recálculo, supuestos anuales en
  `programa_anual.py`, lectura del almacén con caché y CI en tres trabajos.
- Falta aplicarlo a la simulación, sobre todo a sus funciones más largas.

**Gemini** (`t3/limpieza-ci-gemini-neon-high`). Fue el que más aceleró los cálculos.

- Ya está: memoria reutilizable y contador de huecos libres en el motor C++.
- Se puede aprovechar: sus bucles de tráfico y de relevos, más rápidos, solo si quedan más cortos o
  igual de claros. También un único cálculo del percentil 95.
- No quiero sus nombres con el código de un estudio (`*_sup08`): cambian una mala referencia por otra.

**GPT** (`t3/limpieza-ci-gpt-6-3-astra-high`). Fue el que mejor evitó repetir datos de entrada.

- Ninguna de sus partes está en la PR. Varias están adaptadas en la rama local
  `partes-gpt-en-local`, sin publicar y sin repetir en su último commit la comparación completa:
  consulta indexada del almacén, formato común al guardar JSON, tarifa y cambio de divisa únicos,
  variantes de AGV calculadas desde la flota, y zonas y cargas de laboratorio calculadas desde sus
  datos.
- Se incorporan una a una, y solo si reducen código o eliminan un dato repetido.
- Quiero también su prueba del orden de despacho al llegar al límite de espera, que protege una regla
  real.

Los revisores coincidieron en que casi no quedan copias literales. Para bajar mucho más hay que
simplificar la estructura y retirar estudios superados.

## Qué quiero recortar

### Motor y puente

- `motor.py` (1.932 líneas) dedica unas 390 a validar entradas, y `caso.cpp` vuelve a rechazar parte
  de ellas. Quiero cada comprobación en un solo lado, y fuera las de situaciones que ningún programa
  puede producir.
- Las opciones y resultados pasan por varias listas paralelas: definición, codificación, lectura en
  C++, escritura y lectura en Python. Quiero una descripción única, si eso reduce líneas.
- Revisar las opciones que no usa ningún cálculo. Por ahora aparecen `cv_preparacion` y
  `nodo_fisico_por_nodo`, a las que solo dan valor las pruebas.
- `planta.entradas()` tiene 23 parámetros. Que quede lo que de verdad varía entre ensayos.

### Scripts

- Empezar por los mayores: `dimensionar_intralogistica.py` (2.437 líneas),
  `simular_reparto_local_culata.py` (1.757), `ensayar_fiabilidad_plazo_cobertura_continua.py`
  (1.632), `dimensionar_muelles_des.py` (1.357) y `piloto_integrado.py` (1.175).
- Mirar si los simuladores propios de `dimensionar_intralogistica.py`,
  `simular_reparto_local_culata.py` y `simular_cobertura_turno.py` pueden usar el motor. Solo se hace
  si dan los mismos resultados; si no, se dejan y se explica la diferencia.
- Unos 24 scripts montan por su cuenta la ejecución en paralelo. Quiero una sola función, que también
  limite los núcleos usados.
- Los `ensayar_*` se importan entre sí. Lo compartido va a un módulo con nombre propio, y cada ensayo
  queda en sus casos y su llamada.
- Los scripts que nadie importa ni comprueba se revisan uno a uno. Los que respaldan una decisión
  vigente se quedan. Los demás van a la lista de retirada:
  `comprobar_contingencias_98_y_op20.py`, `comprobar_salvaguardas_retractiles.py`,
  `registrar_fuentes_metricas.py`, `contrastar_parada_cul_a.py`,
  `ensayar_respaldos_planta_peor.py`, `ensayar_cargadores_puestos_fijos.py`,
  `ensayar_ausencias.py` y `ensayar_plazo_ausencias.py`. A `ensayar_parque_minimo.py` y
  `ensayar_capacidad_cobertura_bajas.py` solo los importan las pruebas.

### Valores, nombres y comentarios

- Un valor fijo se calcula o se lee de su origen si ya existe en otro sitio. Si es un supuesto, se
  define una vez y con nombre.
- Los nombres dicen qué hace la función en la planta. Fuera los heredados de una fase, un bloque o un
  estudio: `_buscar_equilibrios_bloque_c`, `ensayar_riesgos_p2`, `_calcular_sup03`.
- Se borra todo comentario que cuente cómo era antes, qué se corrigió o qué arreglo local se hizo, y
  el que repite lo que ya dice el código. Queda el que explica un motivo que no se ve leyendo.
- Los comentarios y docstrings que queden se contrastan con lo que hace hoy el código. Una búsqueda
  de palabras no basta: hay que leerlos.

## Filtro de pruebas

Una prueba se queda solo si puedo decir qué fallo real de la simulación detectaría y ninguna otra lo
detecta ya. Fuera:

- comprobaciones de tipos, formas, claves o textos de error;
- lógica trivial y pruebas que repiten la fórmula que comprueban;
- pruebas con sustitutos que solo verifican que se llamó a algo;
- pruebas de que un script arranca o termina;
- casos duplicados o parámetros que recorren el mismo camino;
- cifras copiadas de resultados guardados, que ya vigila `comprobar_resultados.py`;
- pruebas que existen por cobertura o de código que se retire.

Se quedan las plantas pequeñas con resultado calculable a mano: colas, bloqueos, personal, averías,
mantenimiento, transporte, turnos, calidad, conservación de piezas y sorteos reproducibles.

Primeros sitios donde mirar:

- `test_fiabilidad_plazo_cobertura_continua.py`, `test_piloto_integrado.py` y
  `test_planta_elegida.py`, por el uso de sustitutos.
- `test_puente.py`, por comprobar datos corruptos que el programa no genera.
- Las que más tardan: `test_dimensionar_relevistas`, `test_huecos_y_mandos_bajas`,
  `test_colas_almacen` y `test_simular_trafico`. Si protegen algo real, se reducen a un caso pequeño.
- En `fabricacion`, las pruebas de que «el resultado publicado coincide», que repiten la comprobación
  del almacén.

Cada prueba se lee antes de borrarla: esta lista sale de una clasificación automática.

## Orden

1. Preparar la comparación con `08abb456` antes de borrar nada: entradas y salidas del motor
   capturadas con la suite completa actual, resultados de los scripts y una lista cerrada de fallos
   introducidos a propósito. Son herramientas temporales y no se guardan en el repositorio.
2. Filtrar las pruebas, sin tocar todavía el código que protegen.
3. Presentarme la lista de estudios que se pueden retirar, con lo que respalda cada uno. Mientras
   respondo, seguir con lo demás.
4. Reducir el motor y su puente.
5. Reducir los scripts, del mayor al menor, e incorporar aquí las ideas pendientes de cada modelo.
6. Repasar nombres y comentarios de lo que quede.
7. Rellenar la tabla.

Cada paso va en commits pequeños, con sus líneas de menos.

## Cómo sabré que está bien

- El motor da resultados idénticos en todos los casos capturados al principio (175 distintos en la
  comparación de esta PR), salvo los de opciones que se retiren, que se enumeran.
- `comprobar_resultados.py` pasa en sus 48 productores. Los scripts que lanzan campañas quedan fuera
  de esa comprobación: si se tocan, se comparan con un caso reducido y se dice cuáles son.
- La suite reducida y la comprobación del almacén detectan los mismos fallos introducidos que ahora.
  La lista tiene al menos uno por cada parte del motor: calendario, personal, máquinas, averías,
  transporte, laboratorio y medida. Se fija antes de filtrar para no elegirla a conveniencia.
- En la prueba de esta PR se detectaron 7 de 8 fallos. Se escapó cambiar `campana >= 0` por
  `campana > 0` en `caso.cpp`; si una prueba breve lo cubre, se añade.
- La CI pasa en GitHub y tarda menos que ahora.
- La tabla muestra una reducción neta. Lo que no se haya podido reducir se explica en una frase.

Al terminar, este archivo se retira y la tabla pasa a la descripción de la PR.

## Pendiente

- Las dos medidas de GitHub, que se toman al publicar la rama.
- La decisión sobre los estudios que se pueden retirar. Cada uno con su parte de los documentos:
  - enlaces de `CUL-01` y tráfico en ocho cruces de `dimensionar_intralogistica.py`;
  - `contrastar_personal_estocastico.py`, con `campana.correr()` e `informar()`; antes hay que mover
    la entrada `perfiles` que lee `simular_cobertura_turno.py`;
  - circuito abierto de `contrastar_flujo_culata.py`;
  - `registrar_fuentes_metricas.py`, conservando el catálogo que escribió;
  - ensayo de directos con ocho oleadas de pausa y simulaciones propias de mantenimiento de
    `simular_cobertura_turno.py`, conservando el plan preventivo y las conciliaciones;
  - batería de riesgos de ventana corta de `piloto_integrado.py`;
  - selección del refuerzo de `dimensionar_ajuste_minimo.py`;
  - variantes descartadas de `ensayar_intralogistica_agv_anual.py`.
