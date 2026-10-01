# Plan de fuentes

## Criterio

Las fuentes se seleccionarán por la afirmación que deben sostener, no para
acumular bibliografía. Se priorizarán artículos revisados por pares, libros de
referencia, normas, documentación oficial y fuentes primarias de herramientas.
Toda referencia incorporada a `refs.bib` debe haberse consultado y ser
pertinente para el texto que la cita.

## Necesidades iniciales

### Evolución de la fabricación de motores (2.1)

- fuentes históricas o estudios técnicos que documenten cambios relevantes en
  fabricación, mecanizado, montaje, control de calidad y organización de planta;
- evidencia de cómo cada cambio respondió a una limitación productiva y alteró
  capacidad, flujo, especialización o flexibilidad.

### Fabricación y montaje actuales de motores (2.2)

- referencias técnicas para la fabricación y el control de calidad de culata y
  cigüeñal, junto con los componentes comprados, el montaje y el ensayo final;
- procesos, recursos, controles de calidad, tecnologías y restricciones de flujo
  aplicables a la frontera confirmada;
- fuentes que permitan distinguir prácticas industriales documentadas de
  tecnologías emergentes, sin trasladar parámetros ajenos al caso hipotético.
- informes JATO para contextualizar fabricantes y el sector; esta consulta será
  de referencia y no asignará marca ni modelo comercial al motor genérico.
  Su posible uso para justificar demanda se decidirá por separado.

### Diseño y evaluación de la planta (2.3)

- métodos de planificación de capacidad;
- diseño y evaluación de layouts;
- relaciones entre recursos, transporte, buffers, variabilidad, averías,
  mantenimiento y comportamiento del flujo;
- fundamentos de simulación de eventos discretos, modelado conceptual,
  verificación, validación y análisis de salidas;
- indicadores de producción, utilización, tiempo de flujo, trabajo en curso,
  distancias y recuperación que se usen realmente.

### Enfoques actuales, síntesis y posicionamiento (2.4–2.6)

- estudios comparables de capacidad, layout e intralogística evaluados de forma
  conjunta o por separado;
- evidencia sobre datos requeridos, validación, límites y madurez de los métodos
  contemporáneos que resulten pertinentes;
- trabajos suficientes para construir una matriz comparativa y sostener el
  posicionamiento sin afirmar un vacío bibliográfico no demostrado;
- optimización basada en simulación u otras técnicas emergentes únicamente si
  pasan a formar parte de la pregunta o de la comparación justificada.

### Diseño experimental

- selección de factores, niveles y respuestas;
- control de aleatoriedad e incertidumbre;
- comparación estadística y análisis de sensibilidad.

### Herramientas

- documentación oficial de la herramienta de simulación y bibliotecas que se
  utilicen realmente;
- versiones y funciones concretas relevantes para la reproducibilidad.

## Registro previo a la búsqueda

### Campaña del estado del arte iniciada el 2026-10-01

| ID | Afirmación o necesidad | Tipo de fuente esperado | Apartado | Criterio de cobertura | Estado |
|---|---|---|---|---|---|
| EA-01 | Producción en serie y reorganización del montaje de motores; transición hacia flexibilidad. | Archivo histórico institucional y estudio técnico industrial. | 2.1 | Hito, cambio de organización y límite respaldados por contenido consultado. | Cubierta para el relato selectivo: Christian y Koren–Shpitalni. |
| EA-02 | Operaciones y controles de culata y cigüeñal. | Documentación técnica primaria de fabricantes y artículos. | 2.2 | Identificar transformaciones, recursos y controles sin generalizar parámetros de proveedor. | Cubierta para descripción de posibilidades: Sandvik, thyssenkrupp, HELLER, Marposs y Ecoclean. Rutas y tiempos del caso pendientes. |
| EA-03 | Montaje, trazabilidad y pruebas de fin de línea. | Documentación industrial primaria. | 2.2 | Distinguir controles de proceso, ensayo en frío y ensayo con combustión y sus límites. | Cubierta con Sciemetric; cobertura de pruebas y tasas de defectos del caso pendientes. |
| EA-04 | Capacidad, colas, layout, buffers y disponibilidad. | Trabajos fundacionales y estudios de producción. | 2.3 | Definir variables y condiciones de cada relación; distinguir cálculo nominal y dinámica. | Cubierta para fundamento inicial: Koren, Miller, Little y Papa; balances nominales, cinemáticos y de disponibilidad explicitados como derivaciones con supuestos. |
| EA-05 | Simulación de eventos discretos, verificación, validación y análisis de salidas. | Artículos metodológicos de simulación y actas revisadas. | 2.3 | Sustentar representación, comprobaciones y tratamiento de incertidumbre. | Cubierta con White–Ingalls, Sargent y Law. El protocolo del caso sigue pendiente. |
| EA-06 | Comparación de simulación, optimización, buffers y modelos conectados a datos. | Estudios industriales y revisiones publicadas, con consulta de texto completo cuando esté disponible. | 2.4–2.6 | Registrar escala, decisiones, datos, validación, límites y madurez; no inferir vacíos universales. | Comparación inicial cubierta con cinco estudios completos. Choi y Kritzinger se utilizan solo para afirmaciones de sus resúmenes; ampliar su examen requiere acceso al texto completo. |

Las fuentes comerciales solo podrán documentar procesos o capacidades descritas
por su proveedor; no se usarán para demostrar superioridad, representatividad
sectorial o rendimientos transferibles al caso. La búsqueda es dirigida y no se
presentará como revisión sistemática exhaustiva.

### Búsqueda, selección y consulta

Fecha de consulta: **2026-10-01**. La búsqueda dirigida mediante Exa cubrió
historia productiva, procesos y controles, fundamentos metodológicos y estudios
de configuración, buffers e intralogística. Se emplearon consultas en español
e inglés, por tema y por trabajos identificados, sin imponer una ventana
temporal a los fundamentos. Para enfoques contemporáneos se buscaron también
publicaciones de 2023–2026. Se priorizaron originales y páginas de proveedores;
se descartaron revendedores, agregadores como evidencia técnica y trabajos
fuera de escala. Las URL repetidas se trataron como una sola fuente.

Las consultas incluyeron Elsevier/ScienceDirect, actas WSC publicadas por IEEE,
repositorios universitarios, Springer, MDPI y arXiv. El acceso al contenido
completo de IEEE se realizó mediante el archivo oficial WSC, sin afirmar acceso
directo a IEEE Xplore. La consulta de arXiv localizó el preprint
`2506.07332`, sobre reconfiguración de una línea de baterías; no se incorporó
a la bibliografía ni se utilizó como evidencia de una versión revisada.

La selección no emplea un protocolo de revisión sistemática ni cuenta resultados
de búsqueda como fuentes leídas. Los documentos completos se examinaron en las
partes necesarias para cada afirmación y, en los estudios comparados, también
en método, comprobación, discusión y límites. Los metadatos se contrastaron
con originales, registros institucionales y resolución DOI. La consulta limitada
a un resumen se declara abajo y en las citas de los enfoques afectados.

### Registro de fuentes incorporadas

Las claves remiten a `../refs.bib`, donde están título, autoría, localizador y
metadatos. No se copian aquí los textos de las publicaciones.

| Clave | Documento y versión consultada | Respaldo utilizado y localización | Límite |
|---|---|---|---|
| `christian1977highland` | Expediente NPS de Highland Park, PDF completo. | Descripción y significación, ítems 7–8: reorganización, línea móvil en 1913 y manutención. | Relato institucional de un caso; no historia exhaustiva de todos los fabricantes. |
| `koren2010reconfigurable` | Manuscrito de autor alojado en University of Michigan, con DOI de la publicación. | Secciones 1, 3, 6, 7 y 9: evolución, flexibilidad, conexiones y fallos, inspección y dimensionamiento. | Ejemplos y supuestos del artículo. El volumen 29(4), pp. 130–141, está fechado en 2010 aunque el manuscrito fue aceptado en 2011; se cita el año de la edición confirmado por DOI. |
| `sandvikCylinderHead` | Página técnica vigente, sin fecha de publicación indicada. | Introducción y soluciones ISO K/N: zonas críticas, fresado, taladrado, roscado y entrada fundida. | Posibilidades de proveedor; no ruta ni rendimiento adoptados. |
| `thyssenkruppComponents` | Página técnica vigente, sin fecha de publicación indicada. | «Forged crankshafts» y «Finished crankshafts»: preformas y piezas terminadas. | No universalizar materiales o tratamientos. |
| `sandvik2014crankshaft` | Folleto C-2940:152 ENG/01, copyright 2014. | «Main and pin journals», «Milling and broaching», «Oil hole drilling». | Sin trasladar el caso comercial ni sus cifras al motor genérico. |
| `hellerCrankshaft` | Página técnica de RFK/DRZ/RFN. | Fresado interior/exterior, sujeción e interpolación para apoyos y muñequillas. | Catálogo de soluciones; no selección de equipo del TFG. |
| `marpossFenar` | Página técnica FENAR L. | «Description»: medición durante rectificado y realimentación del ciclo. | No adoptar precisión, ciclo o fiabilidad comerciales. |
| `marpossM110` | Página técnica M110. | «Description»: inspección dimensional, geométrica y no destructiva intermedia/final. | No se supone una inspección universal del 100 %. |
| `ecocleanEcoCtrans` | Página técnica EcoCtrans. | Descripción y aplicaciones: lavado, filtración, secado y culatas. | No se adopta equipo, ciclo o calidad de limpieza. |
| `sciemetric2018engine` | Lámina técnica completa BPT-engine-rev5-June18. | Submontajes, ensayos, reparación y recopilación por número de serie. | El diagrama también contiene bloque motor; esas operaciones no se incluyen en la frontera del TFG. |
| `miller2000manufacturing` | Actas WSC/IEEE, texto completo, pp. 63–66. | Secciones 2.1 y 2.2: aplicaciones, recursos, manutención, buffers y rutas. | Fuente fundacional; su lista de software no es una recomendación actual. |
| `little1961queue` | Resumen original de INFORMS y metadatos DOI. | Relación y condiciones explícitas del resumen. | No se consultó la demostración completa ni se le atribuye validez automática para horizontes finitos. |
| `white2009simulation` | Actas WSC/IEEE, texto completo, pp. 12–23. | Secciones 4–5: entidades, recursos, calendario y estadísticas. | El ejemplo es un centro de llamadas; su lógica general se aplica al modelado, no sus parámetros. |
| `sargent2013verification` | Actas WSC/IEEE, texto completo, pp. 321–327. | Secciones 1, 3 y 4: propósito, dominio, tipos de validez y procedimiento. | No acredita validación empírica del futuro caso. |
| `law2023experiments` | Actas WSC/IEEE, texto completo, pp. 1487–1500. | Secciones 2–6: réplicas, intervalos, inicialización y comparación. | Incertidumbre de salida condicionada al modelo; no usar observaciones correlacionadas como réplicas. |
| `mohanavelu2025layout` | Artículo publicado de acceso abierto, texto completo del editor. | Secciones 3–7: línea de válvulas, recursos, espacio, revisión industrial e implantación pendiente. | La sección 5 excluye incertidumbre; la 5.1 confirma que no incorpora perturbaciones. Sus diez réplicas y calentamiento no se adoptan. |
| `elahmadi2022flow` | Artículo publicado, PDF completo de la revista, pp. 99–106. | «Case study», algoritmo y resultados: cinco estaciones y perfiles de buffers. | No se asume demostración general ni se trasladan sus ecuaciones particulares al TFG. |
| `urnauer2019buffers` | Actas WSC/IEEE, texto completo, pp. 1602–1611. | Secciones 3–4: Montecarlo de secuencias, heurística y experimentos. | Evaluación dentro del modelo; resecuenciación no equivale a desacoplamiento ante averías. |
| `choi2025buffers` | Resumen del editor y metadatos; edición 36(8), 2025, publicada en línea en 2024. | Propuesta de simulación y aprendizaje por refuerzo con restricciones espaciales y de coste. | Texto completo restringido; no se evalúan validación, ventajas cuantitativas ni convergencia. |
| `papa2026logistics` | Artículo publicado de acceso abierto, texto completo del editor. | Secciones 2.2–2.3 y 4.1–4.6: cargas, datos, AGV, comprobación y límites. | Tiempos y demanda deterministas; sin fallos ni mantenimiento; no se adopta su umbral de saturación ni sus estimaciones económicas. |
| `pekarcikova2025rtls` | Artículo publicado de acceso abierto, texto completo del editor. | Secciones 2–4: RTLS, rutas, comparación y conexión futura. | Un contraste de normalidad no demuestra equivalencia; comparación de configuraciones y despliegue deben distinguirse. |
| `kritzinger2018twin` | Resumen y metadatos en TU Wien y Fraunhofer, contrastados por DOI. | Distinción de modelo, sombra y gemelo según integración, expresada en el resumen. | ScienceDirect no devolvió texto completo; no se desarrolla la taxonomía más allá del resumen ni se extrapola su conclusión temporal a 2026. |

### Necesidades abiertas tras esta redacción

- Consultar los textos completos de Choi y Kritzinger antes de ampliar sus
  valoraciones o adoptar sus procedimientos; seguimiento en
  [citas pendientes](citas_pendientes_redaccion.md).
- Ajustar bibliografía, detalle y dimensiones de comparación cuando se confirme
  la pregunta verificable; la selección actual no acredita exhaustividad.
- Establecer fuentes de rutas, tiempos, geometría, demanda, fallos, reparación,
  calidad y costes para el caso cuando se autorice su desarrollo. La bibliografía
  de este capítulo no constituye la recopilación de esos datos.
- Mantener abiertas las necesidades de diseño experimental y herramientas
  hasta definir y utilizar el protocolo y la biblioteca reales.

Antes de buscar una fuente se anotará:

1. afirmación o decisión que necesita respaldo;
2. tipo de fuente esperado;
3. apartado donde se usará;
4. criterio para considerar cubierta la necesidad.

Las afirmaciones todavía no cubiertas se registrarán en
`citas_pendientes_redaccion.md`.
