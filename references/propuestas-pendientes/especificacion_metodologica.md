# Especificación metodológica del TFG de planta de motorización

Versión documental: 1.1 · Fecha: 2026-09-21 · Estado: preparación metodológica; modelos y resultados pendientes.

**Título de trabajo:** Diseño y optimización de la capacidad y la distribución en planta para el mecanizado y montaje de motores de combustión mediante simulación de eventos discretos.

Este documento es la fuente de verdad para el estudiante y los agentes que continúen el trabajo. La [propuesta vigente](propuesta_tfg_planta_motorizacion.md) presenta el proyecto al tutor, el [plan de ejecución](plan_ejecucion.md) organiza su desarrollo en ocho fases y dieciocho semanas, y la [nota del trabajo de referencia](antecedente_trabajo_procesos.md) conserva la trazabilidad del antecedente. Estos cuatro documentos forman el paquete vigente dentro de `tfg_planta_motorizacion`. Las reglas numéricas de verificación que aparecen aquí son criterios del proyecto; no son resultados experimentales ni características observadas de una fábrica.

## 1. Pregunta, sistema y alcance

La pregunta es qué combinación de estaciones, capacidad, recursos compartidos, buffers, layout y manutención permite satisfacer la demanda de un motor representativo con el menor coste total de propiedad anual relevante, considerando variabilidad de proceso, averías y transporte.

Se estudiará una fábrica independiente de nueva implantación (*greenfield*). El flujo detallado comprende recepción de preformas compradas, mecanizado de bloque, culata y cigüeñal, suministro de componentes adquiridos, montaje y ensayo final. La salida contabilizada será un motor aceptado tras ensayo. Las cantidades de cada componente por motor deberán quedar fijadas en la lista de materiales del motor seleccionado; no se presupondrán sin verificar su arquitectura.

La frontera *make-or-buy* identificará operaciones internas, componentes comprados, puntos de entrada y condiciones de suministro. Fundición y forja se consideran externas. Quedan fuera diseño CAD/termomecánico del motor, varias familias de motores, montaje del vehículo, ERP/MES, control de flota en tiempo real, certificación de seguridad, proyecto de una nave real y *ramp-up*. Los pasillos y separaciones serán restricciones de diseño del caso académico, sin atribuirles una certificación normativa.

El horizonte de medición será un año de operación estabilizada bajo un calendario explícito. El calentamiento de la simulación, si se requiere, será adicional y se excluirá de los indicadores y de la demanda anual medida.

## 2. Autoridad documental, antecedente y procedencia

La jerarquía vigente es esta especificación, la [propuesta para el tutor](propuesta_tfg_planta_motorizacion.md), el [plan de ejecución](plan_ejecucion.md) y la [nota del trabajo de referencia](antecedente_trabajo_procesos.md). Los documentos ubicados fuera de `tfg_planta_motorizacion` no definen el alcance, los métodos ni el calendario del TFG actual. Ante contradicciones dentro del paquete vigente, prevalece esta especificación. Cualquier cambio posterior de alcance, objetivo o método se registrará con fecha, motivo e impacto en las fases.

El [antecedente directo](antecedente_trabajo_procesos.md), *Planificación de procesos. Trabajo de campo* (junio de 2025), planificó una empresa de mecanizado por arranque de viruta. Comparó emplazamientos y desarrolló layout, recursos, rutas, transporte, tiempos y costes para un apoyo móvil y un soporte de rodamiento. En el apartado 3.2.3, páginas 37–38, propuso una taladradora y un torno centrales con asignación dinámica entre dos líneas. En el apartado 7.2, páginas 92–93, sustituyó ese esquema por líneas fijas porque no había incorporado los cambios de herramienta, sus reglajes ni los cambios de utillaje.

Ese antecedente justifica evaluar conjuntamente proceso, capacidad, flexibilidad, layout y manutención, pero no define el problema vigente. El TFG actual amplía la escala a una planta de motores con montaje, ensayo y simulación dinámica. La asignación y la secuenciación solo serán decisiones subordinadas cuando una alternativa comparta recursos; el proveedor multiproducto por pedidos, el retraso como objetivo principal, CP-SAT, GA+VNS y los benchmarks de taller flexible pertenecen a la reformulación histórica y no se transfieren.

La consulta del antecedente se realizó el 2026-09-21 mediante `nlm-skill` sobre el cuaderno `Trabajo_procesos`, cuya única fuente era `Trabajo_Planificacion_de_Procesos.pdf`. La [nota interna del antecedente](antecedente_trabajo_procesos.md) registra el cuaderno, la fuente y el mapa de integración. NotebookLM sirvió para localizar y contrastar pasajes del documento; no constituye una fuente industrial adicional.

Cada parámetro deberá estar etiquetado como dato publicado, dato industrial autorizado, derivación, supuesto de escenario o dato sintético de verificación. Se conservarán fuente, localizador concreto, fecha de acceso cuando corresponda, unidad, transformación aplicada y rango de incertidumbre. Los datos sintéticos del prototipo no pasarán al caso de estudio sin una justificación independiente.

JATO es una dependencia futura para seleccionar el motor y orientar el volumen central. Se documentará cómo se transforma información de mercado en demanda asignada a esta fábrica; el volumen de mercado no equivale por sí solo a su producción. Si la fuente no aporta una banda, se usarán escenarios de demanda al 80 %, 100 % y 120 % del volumen central. Si tampoco se obtiene el volumen central, quedará como hipótesis explícita pendiente de revisión, nunca como cifra atribuida a JATO.

La consulta realizada de `Trabajo_procesos` solo respalda la descripción del antecedente. No autoriza a reutilizar las demandas, equipos, dimensiones, tiempos o costes del ejercicio de 2025. Costes, distribuciones y parámetros sin fuente industrial se presentarán como escenarios explícitos.

## 3. Emplazamiento mediante AHP

El emplazamiento será un bloque previo acotado, separado de la optimización de la planta. Se formará una shortlist de 3–5 ubicaciones con información comparable y restricciones de exclusión documentadas. Antes de puntuar se definirán criterios, sentido de preferencia, fuentes y tratamiento de valores ausentes, evitando contabilizar dos veces la misma ventaja.

Se conservarán las matrices de comparación por pares, el procedimiento de obtención de prioridades y la razón de consistencia, con referencia metodológica para el índice aleatorio utilizado. Como criterio interno de aceptación se propone CR ≤ 0,10; las matrices que lo incumplan deberán revisarse. No se forzarán juicios para obtener una ubicación prefijada.

Se variarán los pesos de los criterios principales, renormalizando el resto, y se registrarán los intervalos y cambios de ganador. Si el ranking es inestable, se informará la dependencia respecto de los pesos y la regla de selección. Los costes vinculados al emplazamiento se incorporarán después al escenario económico con su propia procedencia.

## 4. Ingeniería de procesos y recursos

Las fuentes técnicas definirán las operaciones, precedencias y alternativas compatibles para bloque, culata, cigüeñal, montaje y ensayo. Una operación incluirá pieza, entradas y salidas, requisito técnico, precedencias, tiempo y base de medida, preparación, lote admisible y evidencia de compatibilidad. Un equipo no será elegible solo por pertenecer a una categoría genérica.

Las rutas deberán formar grafos acíclicos y respetar la sincronización de componentes en montaje. Se verificará el balance de materiales desde las preformas hasta el motor aceptado. Inspección, rechazos o reprocesos se incluirán si cuentan con datos o hipótesis explícitas; en ausencia de ellos se declarará el supuesto de calidad adoptado y su limitación.

La política de recursos será mixta y dimensionable: equipos dedicados, recursos compartidos y unidades paralelas. Compartir exigirá compatibilidad, reglas de despacho y preparaciones definidas. Cuando condicionen una alternativa se modelarán de forma expresa los cambios de herramienta, los reglajes y los cambios de utillaje, además de su tiempo, coste y disponibilidad de personal. Se fijarán también calendarios y política de atención de fallos. Se evitará descontar disponibilidad por averías en los tiempos y simular las mismas averías otra vez.

## 5. Cadena de decisiones y métodos

| Bloque | Decisiones y método | Salida y comprobación |
| --- | --- | --- |
| Caso | AHP, producto, demanda y *make-or-buy* | Escenario trazable y frontera del sistema |
| Estaciones y capacidad | Método de dimensionamiento y asignación pendiente de concretar: operaciones elegibles, estaciones, unidades paralelas y redundancia | Diseños nominales factibles, procedimiento y límites conocidos |
| Layout de bloques | SLP para relaciones de proximidad y restricciones; metaheurística restringida para alternativas | Áreas, conexiones y recorridos viables |
| Detalle de áreas críticas | Ubicación de recursos y buffers dentro de los bloques seleccionados | Geometría compatible con el nivel superior |
| Buffers y manutención | Capacidades discretas en puntos candidatos; comparación de configuraciones híbridas | Diseño completo con reglas de movimiento |
| Criba | Python/SimPy con réplicas estocásticas | Servicio, TCO y shortlist de finalistas |
| Contraste detallado | Simio y animación 3D del ganador o de dos alternativas empatadas | Verificación dinámica y contraste con Python |

La optimización seleccionará únicamente alternativas técnicas válidas. No inventará operaciones ni eliminará precedencias para reducir costes. El takt se calculará como tiempo productivo disponible dividido por demanda de motores aceptados en el mismo periodo; los requerimientos de las ramas de mecanizado se derivarán de la lista de materiales y del supuesto de rendimiento.

El método de dimensionamiento y asignación deberá incluir asignación única según la definición de cada operación, compatibilidad, precedencias, capacidad, calendarios, preparaciones relevantes y límites de recursos. La secuenciación se modelará solo cuando sea necesaria para calcular el efecto de recursos compartidos, sin convertirse en un objetivo independiente del TFG. Se documentarán formulación, parámetros, criterio de parada y comprobación posterior en unidades originales. Una solución nominal no acredita cumplimiento estocástico. Solo se declarará optimalidad o infactibilidad cuando el método elegido permita demostrarlas; agotar el tiempo de cálculo no demuestra ninguna de las dos.

El layout será jerárquico: primero bloques de planta y después áreas productivas críticas. Se impondrán límites de área, ausencia de solapes, pasillos, accesos, puntos de carga y descarga y conexiones permitidas. La función de flujo-distancia utilizará recorridos transitables, no distancias rectas que atraviesen obstáculos. Si el detalle invalida un bloque, se volverá al nivel superior y se versionará el diseño.

Los buffers solo podrán situarse en puntos candidatos de desacoplamiento justificados. Su capacidad tomará valores discretos, con superficie y coste asociados. Se fijará si la capacidad excluye las piezas en máquina y qué ocurre al llenarse: por defecto documental, bloqueo después de servicio hasta poder transferir, sujeto a confirmación técnica por operación.

Se compararán configuraciones híbridas de transportadores, AGV/AMR y trenes logísticos. Se describirán capacidad de carga, lotes, frecuencias o despacho, velocidades, carga/descarga, disponibilidad y congestión al nivel de detalle de cada modelo. No se seleccionará la tecnología por intuición ni se modelará el control de flota en tiempo real.

## 6. Objetivo, costes e indicadores

Para un diseño d y un escenario s, Q(d,s,r) será el número de motores aceptados en el año medido de la réplica r y D(s) la demanda anual. El indicador de cumplimiento es I(d,s,r) = 1 si Q(d,s,r) ≥ D(s), y 0 en otro caso. El servicio empírico será la media de I en las réplicas; el objetivo es cumplir la demanda en al menos el 95 % de ellas.

La selección será lexicográfica: primero se filtrarán diseños por cumplimiento y después se minimizará el TCO anual relevante esperado. Se declarará antes de experimentar qué escenarios son obligatorios: inicialmente el central; bajo y alto servirán para sensibilidad, salvo ampliación explícita del requisito. La aprobación del caso central no implica robustez al 120 %.

El TCO incluirá inversión anualizada de equipos, buffers y manutención; implantación o superficie cuando diferencie alternativas; operación, personal relevante, energía, mantenimiento, transporte y tenencia de inventario. Cada partida tendrá unidad, base de cálculo y frontera para evitar duplicidades. Costes comunes podrán excluirse del ranking, identificándolos; el total resultante se denominará TCO anual relevante, no coste completo de una fábrica real.

La anualización utilizará una vida útil, tasa y valor residual declarados. Si se emplea recuperación de capital, el factor será i(1+i)^n/((1+i)^n−1), con 1/n para i = 0, y se tratará el residual de forma consistente. No se elegirá el horizonte de amortización por coincidir con el año simulado. El CAPEX anualizado aparecerá una vez por año; las partidas variables se estimarán con la operación anual simulada.

Además de producción aceptada, servicio y TCO, se informarán WIP medio y máximo, tiempo de flujo, utilización con denominador explícito, bloqueo, falta de alimentación, colas, carga de transporte y cuello de botella observado. Menor TCO de un diseño incumplidor no lo convierte en ganador. Si no hay alternativa que cumpla, se emitirá esa conclusión y se indicará el alcance de la búsqueda.

## 7. Simulación e inferencia estadística

Python/SimPy cribará alternativas con un modelo agregado. Simio detallará el ganador o las dos alternativas que no puedan distinguirse con precisión suficiente. Ambos compartirán rutas, calendario, semántica de buffers, reglas de avería y unidades. La animación 3D apoyará la inspección; no sustituirá la verificación numérica.

Se representará incertidumbre en tiempos de proceso, MTBF/MTTR y transporte. Las distribuciones y sus parámetros tendrán fuente o etiqueta de escenario, soporte físicamente admisible y tratamiento de dependencias. Se definirá si el reloj de fallo avanza en tiempo operativo o de calendario y si un proceso interrumpido continúa, reinicia o genera rechazo. La inicialización, el calentamiento y el cierre de la ventana anual se fijarán antes de comparar diseños.

Se usarán semillas comunes entre alternativas y flujos aleatorios separados por fenómeno y entidad, de modo que cambiar el número de máquinas no desplace arbitrariamente todos los sorteos. Réplicas distintas tendrán flujos independientes. La correspondencia entre generadores de Python y Simio no se presumirá por compartir un entero como semilla.

La criba partirá de al menos 30 réplicas por diseño y escenario; el modelo final, de al menos 100. Se añadirán lotes de réplicas hasta obtener una semianchura relativa máxima del 5 % en los intervalos de confianza principales, con nivel del 95 %. Se declararán como principales producción anual media, TCO anual medio y proporción de cumplimiento. Para medias se documentará el método y sus supuestos; para servicio se empleará un intervalo binomial, por ejemplo Wilson. Las comparaciones con semillas comunes utilizarán diferencias emparejadas cuando corresponda.

Si una estimación es cero o próxima a cero, la precisión relativa no es adecuada: se fijará antes de ejecutar una tolerancia absoluta en la unidad correspondiente y se registrará la excepción. Se predefinirán tamaños de lote y un presupuesto máximo; si se agota sin alcanzar precisión, el resultado quedará inconcluso. La regla de parada y las inspecciones sucesivas se documentarán para no presentar cobertura nominal como garantía secuencial.

Se distinguirá «cumple empíricamente el 95 % de réplicas» de «la probabilidad de cumplimiento está respaldada por un límite inferior unilateral del 95 % ≥ 0,95». Se informarán ambos resultados; el primero implementa el objetivo del plan y el segundo expresa la fuerza de la evidencia. Un porcentaje observado del 95 % no garantiza por sí solo una probabilidad real del 95 %.

El diseño seleccionado se evaluará con semillas finales reservadas, diferentes de las utilizadas para buscarlo. Si dos alternativas no se separan en TCO mediante la comparación emparejada y ambas cumplen, se mantendrán como empatadas para Simio y se declarará la regla final de desempate antes de la evaluación final.

## 8. Contrato de intercambio de datos

Se utilizarán CSV UTF-8 con cabecera, separador coma, punto decimal y campos de texto entrecomillados cuando lo requieran. Las unidades canónicas serán segundos, metros, unidades físicas y EUR del año base declarado. Los valores ausentes no equivaldrán a cero; los campos obligatorios ausentes impedirán ejecutar. Los identificadores serán cadenas estables, únicas en su tabla y sin dependencia del orden de las filas.

La siguiente estructura es un contrato para la implementación futura, no un conjunto de ficheros ya generado:

| Tabla CSV | Clave y contenido mínimo |
| --- | --- |
| `sources.csv` | `source_id`, tipo de procedencia, referencia/localizador, fecha, limitaciones |
| `parameters.csv` | `parameter_id`, entidad/campo, valor, unidad, `source_id`, transformación, rango |
| `products.csv` y `bom.csv` | Producto/componente, relación padre–componente y cantidad por unidad |
| `operations.csv` | `operation_id`, componente, ruta, entradas/salidas y requisitos |
| `precedences.csv` | Par predecesor–sucesor, ruta y condición de transferencia |
| `resources.csv` | `resource_type_id`, capacidades técnicas, superficie, calendario y costes referenciados |
| `compatibility.csv` | Par operación–tipo de recurso, tiempo, preparación y evidencia técnica |
| `calendars.csv` | `calendar_id`, ventanas disponibles y base temporal |
| `scenarios.csv` | `scenario_id`, demanda anual, calendario y conjunto de parámetros |
| `assignments.csv` | `design_id`, operación, estación, tipo de recurso y unidades instaladas |
| `layout.csv` | `design_id`, bloque/recurso, nivel, posición, dimensiones y orientación |
| `transport.csv` | Diseño, arco origen–destino, recorrido, tecnología, capacidad y regla operativa |
| `buffers.csv` | Diseño, punto candidato, capacidad, superficie y política de bloqueo |
| `distributions.csv` | Escenario, entidad, fenómeno, distribución, parámetros, unidad y `source_id` |
| `costs.csv` | Diseño/escenario, partida, cantidad, tarifa, unidad, vida útil/tasa cuando proceda y fuente |
| `runs.csv` | `run_id`, diseño, escenario, motor de simulación, réplica, semilla y estado |
| `kpis.csv` | `run_id`, nombre del indicador, valor y unidad |

Las claves foráneas deberán resolver; las precedencias serán acíclicas; las cantidades y dimensiones respetarán su dominio; las asignaciones pertenecerán a la compatibilidad aprobada. Para instancias individuales de máquinas se añadirá `resource_id`, conservando su vínculo con tipo y diseño. Los esquemas se versionarán antes de ampliar columnas o cambiar semántica.

Un manifiesto JSON por paquete contendrá `schema_version`, `dataset_version`, `design_ids`, `scenario_ids`, `units`, `currency_base_year`, `calendar_basis`, `measurement_horizon`, `warmup_policy`, `seed_policy`, `runs`, `files`, `software_versions` y `model_version`. Cada elemento de `runs` identificará diseño, escenario, réplica y semillas por flujo; cada archivo indicará ruta relativa y hash SHA-256. Las versiones de Python, SimPy, el método de optimización implementado y Simio se registrarán al usarlas, sin inventar ahora versiones instaladas.

El importador de Simio y el lector de Python deberán rechazar incompatibilidades de esquema o unidades. La exportación conservará identificadores y producirá un informe de filas aceptadas/rechazadas. No se permitirán correcciones manuales silenciosas en Simio que dejen de corresponder al paquete de datos.

## 9. Verificación y aceptación

| Comprobación | Evidencia exigida |
| --- | --- |
| AHP | Caso manual, pesos normalizados, consistencia y sensibilidad reproducibles |
| Procesos | Grafos sin ciclos, balances y compatibilidad revisados; validación del tutor registrada |
| Capacidad y costes | Casos manuales pequeños, unidades coherentes y partidas sin doble cómputo |
| Geometría | No solapes; pasillos, accesos y recorridos permitidos verificados |
| Conservación dinámica | Entradas = salidas + variación de WIP + bajas justificadas |
| Extremos | Sin fallos, buffer nulo, buffer amplio, fallo de estación crítica, transporte degradado y capacidad insuficiente |
| Contraste Python–Simio | Caso reducido determinista idéntico: misma producción y desviación ≤ 1 % en cada tiempo agregado acordado |
| Reproducibilidad | Mismo paquete, versiones y semillas reproducen los KPI dentro de la tolerancia numérica declarada |

Para el contraste determinista se fijarán las mismas condiciones iniciales, calendario, horizonte, rutas y reglas de desempate de eventos. Los tiempos agregados comparados incluirán tiempo de flujo medio y tiempo ocupado por recurso. La desviación se medirá respecto al valor de Python; si este es cero, se exigirá cero en ambos dentro de la resolución temporal declarada. El contraste estocástico posterior utilizará intervalos y diferencias estadísticas, sin exigir igualdad de trayectorias de generadores distintos.

La sensibilidad incluirá demanda 80/100/120 %, MTBF y MTTR a 0,5/1/1,5 del valor base y capacidades discretas de buffers. Se fijará la matriz experimental antes de ejecutarla, identificando cambios aislados e interacciones seleccionadas. No se confundirá sensibilidad de un parámetro con recalibrar todos los demás para compensarlo.

## 10. Decisiones pendientes y entrega final

Quedan por resolver en fases posteriores: ubicaciones y criterios AHP, motor concreto, demanda central, lista de materiales, fuentes de operaciones y tiempos, calendarios, distribuciones y dependencias, costes y año monetario, restricciones geométricas, valores candidatos de buffers, método de dimensionamiento y asignación, metaheurística concreta para el layout, presupuesto de cómputo y disponibilidad de Simio. El [plan de ejecución](plan_ejecucion.md) asigna estas decisiones a hitos.

La entrega final deberá contener el caso y su procedencia, formulaciones, paquetes CSV/JSON, modelos ejecutables, experimentos, resultados con incertidumbre, comparación con una referencia factible de reglas documentadas, límites y guía de reproducción. Si ninguna alternativa cumple, esa será una conclusión válida, distinguiendo incumplimiento medido, búsqueda incompleta e infactibilidad demostrada.
