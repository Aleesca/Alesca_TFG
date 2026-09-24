# Propuesta de TFG

## Diseño y optimización de la capacidad y la distribución en planta para el mecanizado y montaje de motores de combustión mediante simulación de eventos discretos

**Propuesta para el tutor · 21 de septiembre de 2026 · Versión vigente**

Esta propuesta presenta el alcance académico del TFG. La [especificación metodológica](especificacion_metodologica.md) es la fuente de verdad técnica y el [plan de ejecución](plan_ejecucion.md) organiza el trabajo en ocho fases durante dieciocho semanas.

## Antecedente académico

El punto de partida es el trabajo académico *Planificación de procesos. Trabajo de campo*, realizado en junio de 2025 en el Grado en Ingeniería Mecánica. Aquel trabajo planificó una empresa siderometalúrgica dedicada al mecanizado por arranque de viruta. Incluyó la comparación de emplazamientos, el diseño funcional de una nave, la distribución de áreas y máquinas, la cuantificación de recursos, el análisis de los flujos internos y el cálculo de tiempos y costes de fabricación.

El caso se desarrolló para dos componentes mecánicos aislados —un apoyo móvil y un soporte de rodamiento—, con rutas de sierra, taladrado, centro de mecanizado vertical y torneado según la pieza. También consideró inspección, empaquetado, almacenes y movimientos internos mediante carretillas. Su alcance terminaba en la pieza mecanizada: no incluía una estructura de producto de motor, montaje de subconjuntos, ensayo final ni simulación de eventos discretos.

El apartado 3.2.3, en las páginas 37–38, planteó dos líneas principales y una taladradora de columna y un torno horizontal centrales con «asignación dinámica». Esos equipos debían apoyar a la línea afectada por fluctuaciones de demanda, mantenimiento o averías. Sin embargo, el apartado 7.2, en las páginas 92–93, sustituyó ese esquema por líneas fijas por producto. El propio trabajo explica que la propuesta inicial no había considerado los cambios de herramienta, sus reglajes y los cambios de utillaje, que incrementarían considerablemente el tiempo de producción.

Esta revisión no se interpreta como un problema pendiente de secuenciación que deba convertirse en el centro del nuevo TFG. Muestra una limitación más amplia: las decisiones de proceso, capacidad, flexibilidad, distribución y transporte deben evaluarse de forma conjunta y con sus efectos dinámicos. El nuevo trabajo parte de esa lección y amplía la escala desde dos piezas independientes hasta el diseño de una planta completa de mecanizado y montaje de motores.

Las piezas, demandas, máquinas, dimensiones, tiempos y costes del trabajo de 2025 describen únicamente aquel ejercicio. No se utilizarán automáticamente como datos de la nueva planta. La consulta del documento también confirma que sus cálculos eran analíticos y tabulares, que no se aplicó simulación dinámica ni un modelo de optimización matemática y que algunos valores, como un coste unitario y ciertos tiempos de ciclo, quedaron sujetos a dudas reconocidas por los autores. La [nota interna del antecedente](antecedente_trabajo_procesos.md) conserva el detalle de la consulta y el mapa de contenido transferible y descartado.

## Problema industrial propuesto

Se estudiará una fábrica independiente de nueva implantación (*greenfield*) que produce un motor de combustión representativo. La planta recibirá preformas compradas para mecanizar bloque, culata y cigüeñal; incorporará los componentes adquiridos necesarios; realizará el montaje del motor y concluirá con su ensayo final. La unidad producida será un motor aceptado después del ensayo.

El problema consiste en decidir una configuración coherente de procesos, estaciones, equipos dedicados o compartidos, capacidad paralela, buffers, distribución en planta y manutención interna. El diseño debe responder a una demanda anual explícita y mantener su comportamiento cuando varían los tiempos de proceso, la disponibilidad de los equipos y el transporte.

La pregunta principal será:

> ¿Qué configuración de capacidad, distribución en planta, buffers y manutención permite satisfacer la demanda de un motor representativo con el menor coste total de propiedad anual relevante, considerando la variabilidad de los procesos, las averías y el transporte interno?

La asignación y la secuenciación de operaciones solo se incorporarán cuando sean necesarias para representar una alternativa de recursos compartidos. Serán decisiones subordinadas al diseño global de la planta y deberán incluir las preparaciones, los reglajes y los cambios de utillaje que condicionen su viabilidad.

## Objetivos

El objetivo general es diseñar y evaluar una planta de motorización reproducible que integre ingeniería de procesos, dimensionamiento de recursos, layout, buffers, manutención y simulación de eventos discretos.

Los objetivos específicos son:

1. Seleccionar y justificar un motor representativo, una demanda central y una frontera *make-or-buy*.
2. Comparar de forma acotada varios emplazamientos mediante AHP y analizar la sensibilidad de sus pesos.
3. Definir rutas trazables para bloque, culata, cigüeñal, montaje y ensayo, con precedencias y compatibilidad operación–recurso.
4. Dimensionar estaciones, recursos paralelos, redundancia y puntos candidatos de buffer mediante un procedimiento documentado y verificable.
5. Diseñar un layout jerárquico y comparar alternativas de manutención interna.
6. Evaluar las configuraciones mediante simulación estocástica y análisis económico.
7. Justificar un diseño final o concluir formalmente que ninguna alternativa estudiada satisface los requisitos.

## Alcance y límites del sistema

La frontera interna comprenderá la recepción de preformas y componentes, el mecanizado de las tres piezas principales, su inspección, los buffers y movimientos intermedios, el montaje, el ensayo final y la expedición del motor aceptado. La fundición y la forja se considerarán externas. La lista de materiales fijará las cantidades de cada componente por motor y distinguirá las operaciones internas de los elementos comprados.

Quedan fuera el diseño CAD y termomecánico del motor, la fundición y la forja, varias familias de motores, el montaje del vehículo, la integración con ERP/MES, el control de flota en tiempo real, la certificación de seguridad, el proyecto constructivo de una nave real y el *ramp-up*. Los pasillos y separaciones se tratarán como restricciones del caso académico, sin atribuirles una certificación normativa.

El caso será hipotético y reproducible. Los costes, distribuciones o parámetros que no procedan de una fuente industrial se identificarán como supuestos o escenarios. No se presentarán como registros de una fábrica existente.

## Metodología

### Selección del caso y emplazamiento

JATO se utilizará, cuando se disponga de acceso y evidencia suficiente, para orientar la elección del motor y el volumen central. Se explicará cómo se transforma la información de mercado en demanda asignada a la planta. Si no existe una banda de demanda, se estudiarán escenarios del 80 %, 100 % y 120 % del caso central.

El emplazamiento se resolverá como un bloque previo mediante AHP sobre una lista corta de 3–5 ubicaciones. Se documentarán criterios, fuentes, matrices de comparación, consistencia y sensibilidad de pesos. Esta decisión no sustituirá el diseño posterior de la planta.

### Ingeniería de procesos y recursos

Las operaciones, precedencias y alternativas de máquina se definirán a partir de fuentes técnicas. Se elaborarán rutas para bloque, culata, cigüeñal, montaje y ensayo. Cada alternativa operación–recurso deberá justificar su compatibilidad, tiempo, preparación, utillaje y condiciones de uso.

La política de recursos podrá combinar equipos dedicados, compartidos y paralelos. Cuando se proponga compartir una máquina, se modelarán los cambios de herramienta, reglajes, utillajes y reglas de atención que afecten al tiempo y a la capacidad. La secuenciación no constituirá una línea de investigación independiente.

### Dimensionamiento y distribución en planta

Se calcularán takt, cargas y cotas de capacidad, y se generarán alternativas nominalmente factibles de estaciones, recursos paralelos, redundancia y buffers. El método concreto de dimensionamiento y asignación se seleccionará durante el TFG y se documentará antes de comparar resultados; esta propuesta no presupone CP-SAT ni otro solucionador específico.

El layout se desarrollará en dos niveles. Primero se establecerán relaciones y bloques mediante SLP; después se detallarán las áreas productivas críticas. Las alternativas respetarán superficies, ausencia de solapes, pasillos, accesos y recorridos transitables. Una metaheurística restringida podrá utilizarse para explorar configuraciones, sin afirmar optimalidad global salvo que exista una prueba.

### Buffers y manutención

Los buffers se ubicarán únicamente en puntos candidatos de desacoplamiento y tendrán capacidades discretas con superficie y coste asociados. Se compararán configuraciones híbridas de transportadores, AGV/AMR y trenes logísticos según los flujos y las restricciones del caso. La tecnología se elegirá a partir de resultados, no como una decisión previa.

### Simulación y evaluación

Python/SimPy se utilizará para una criba estocástica de alternativas. El diseño ganador —o las dos alternativas que permanezcan empatadas— se desarrollará con mayor detalle en Simio, incluyendo la representación 3D. Ambos modelos compartirán rutas, calendarios, unidades y reglas de buffers y averías. Se contrastarán primero mediante un caso determinista reducido.

La incertidumbre incluirá tiempos de proceso, MTBF/MTTR y transporte. Se emplearán semillas comunes para comparar diseños, un mínimo de 30 réplicas durante la criba y 100 para el modelo final. Las réplicas se ampliarán hasta alcanzar una semianchura relativa del 5 % en los indicadores principales o hasta agotar el presupuesto de cálculo previamente fijado.

## Indicadores y regla de decisión

El requisito principal será alcanzar la demanda anual en al menos el 95 % de las réplicas del escenario obligatorio. Entre los diseños que cumplan, se minimizará el TCO anual relevante esperado. El coste incluirá únicamente partidas trazables y comparables: inversión anualizada, equipos, buffers, manutención, superficie cuando diferencie alternativas, personal relevante, energía, mantenimiento, transporte e inventario.

También se informarán producción aceptada, utilización, WIP medio y máximo, tiempo de flujo, colas, bloqueo, falta de alimentación, carga del transporte y cuello de botella observado. Se distinguirá el porcentaje empírico de cumplimiento de la incertidumbre estadística sobre su probabilidad real.

## Aportación académica y entregables

La aportación consistirá en una metodología reproducible para pasar de las rutas de fabricación a una configuración completa de planta y comprobar su comportamiento dinámico. Frente al trabajo de referencia, el nuevo TFG incorporará una estructura de producto de motor, montaje y ensayo final, alternativas de buffers y manutención, incertidumbre operacional, simulación de eventos discretos y una comparación económica común.

Los entregables principales serán:

- caso de estudio y registro de procedencia de datos;
- rutas, precedencias y compatibilidades técnicas;
- alternativas de capacidad, layout, buffers y manutención;
- paquetes de intercambio CSV/JSON versionados;
- modelo agregado en Python/SimPy y modelo detallado en Simio;
- experimentos, intervalos de confianza y análisis de sensibilidad;
- diseño final justificado, o declaración razonada de incumplimiento;
- memoria y guía de reproducción.

## Calendario de dieciocho semanas

| Fase | Semanas | Resultado principal |
| --- | --- | --- |
| 1. Prototipo trazador | 1–2 | Ruta mínima desde datos hasta un KPI simulado |
| 2. Caso de estudio | 3–4 | Motor, demanda, emplazamiento y frontera *make-or-buy* |
| 3. Ingeniería de procesos | 5–7 | Rutas revisadas para mecanizado, montaje y ensayo |
| 4. Estaciones y capacidad | 8–9 | Alternativas nominalmente factibles y verificadas |
| 5. Layout y manutención | 10–11 | Diseños físicos y logísticos comparables |
| 6. Criba estocástica en Python | 12–13 | Finalista o dos alternativas empatadas |
| 7. Modelo avanzado en Simio | 14–16 | Modelo detallado y contraste con Python |
| 8. Experimentos y cierre | 17–18 | Sensibilidad, conclusión y paquete reproducible |

## Riesgos, procedencia y límites

La disponibilidad de datos constituye el principal riesgo. Si JATO no permite derivar una demanda central defendible, se utilizará un escenario explícito y se limitarán las conclusiones. Si faltan tiempos, costes o distribuciones, se trabajará con rangos declarados. Las alternativas de máquina sin evidencia técnica se excluirán. La disponibilidad de Simio se comprobará al comienzo del semestre.

El antecedente se ha contrastado el 21 de septiembre de 2026 mediante el cuaderno `Trabajo_procesos` de NotebookLM, cuya única fuente era `Trabajo_Planificacion_de_Procesos.pdf`. Esta consulta se utilizó para localizar y resumir el contenido del documento original, especialmente los apartados 3.2.3 y 7.2; no convierte las respuestas generadas por la herramienta en una fuente industrial independiente.

Los resultados describirán el caso y los supuestos efectivamente modelados. No se afirmará que la configuración representa una fábrica real, que una metaheurística ha encontrado el óptimo global ni que una animación 3D constituye por sí sola validación técnica.
