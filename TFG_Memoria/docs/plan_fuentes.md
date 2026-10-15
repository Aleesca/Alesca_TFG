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

### Enfoques actuales y posicionamiento (2.4–2.5)

- estudios comparables de capacidad, layout e intralogística evaluados de forma
  conjunta o por separado;
- evidencia sobre datos requeridos, validación, límites y madurez de los métodos
  contemporáneos que resulten pertinentes;
- trabajos suficientes para comparar los enfoques y sostener el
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
| EA-04 | Capacidad, colas, layout, buffers y disponibilidad. | Trabajos fundacionales y estudios de producción. | 2.3 | Definir variables y condiciones de cada relación; distinguir cálculo nominal y dinámica. | Cubierta para fundamento inicial: Koren, Miller, Harchol-Balter y Papa; balances nominales, cinemáticos y de disponibilidad explicitados como derivaciones con supuestos. |
| EA-05 | Simulación de eventos discretos, verificación, validación y análisis de salidas. | Artículos metodológicos de simulación y actas revisadas. | 2.3 | Sustentar representación, comprobaciones y tratamiento de incertidumbre. | Cubierta con White–Ingalls, Sargent y Law. El protocolo del caso sigue pendiente. |
| EA-06 | Comparación de simulación, optimización, buffers y modelos conectados a datos. | Estudios industriales y revisiones publicadas, con consulta de texto completo cuando esté disponible. | 2.4–2.5 | Registrar escala, decisiones, datos, validación, límites y madurez; no inferir vacíos universales. | Comparación inicial cubierta con cinco estudios completos. Choi y Kritzinger se utilizan solo para afirmaciones de sus resúmenes; ampliar su examen requiere acceso al texto completo. |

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
| `harchol2023probability` | *Introduction to Probability for Computing*, capítulo 27, PDF de la autora fechado en 2024; metadatos editoriales de Cambridge (2023). | Secciones 27.7–27.10, pp. 521–527; teoremas 27.3–27.4 y demostración por áreas: ley de Little, promedios a largo plazo, balance de tasas y tiempos parciales en observaciones finitas. | Se consultaron estas secciones, no el libro completo. La frontera y la población deben coincidir; no aporta parámetros de fabricación. |
| `white2009simulation` | Actas WSC/IEEE, texto completo, pp. 12–23. | Secciones 4–5: entidades, recursos, calendario y estadísticas. | El ejemplo es un centro de llamadas; su lógica general se aplica al modelado, no sus parámetros. |
| `sargent2013verification` | Actas WSC/IEEE, texto completo, pp. 321–327. | Secciones 1, 3 y 4: propósito, dominio, tipos de validez y procedimiento. | No acredita validación empírica del futuro caso. |
| `law2023experiments` | Actas WSC/IEEE, texto completo, pp. 1487–1500. | Secciones 2–6: réplicas, intervalos, inicialización y comparación. | Incertidumbre de salida condicionada al modelo; no usar observaciones correlacionadas como réplicas. |
| `mohanavelu2025layout` | Artículo publicado de acceso abierto, texto completo del editor. | Secciones 3–7: línea de válvulas, recursos, espacio, revisión industrial e implantación pendiente. | La sección 5 declara excluir incertidumbre, aunque la 6 también ensaya patrones de demanda; 5.1 precisa la exclusión de perturbaciones operativas. La recuperación ante averías no se evalúa y la implantación sigue pendiente (6.2). Sus réplicas y calentamiento no se adoptan. |
| `elahmadi2022flow` | Artículo publicado, PDF completo de la revista, pp. 99–106. | «Case study», algoritmo y resultados: cinco estaciones y perfiles de buffers. | No se asume demostración general ni se trasladan sus ecuaciones particulares al TFG. |
| `urnauer2019buffers` | Actas WSC/IEEE, texto completo, pp. 1602–1611. | Secciones 3–4: Montecarlo de secuencias, heurística y experimentos. | Evaluación dentro del modelo; resecuenciación no equivale a desacoplamiento ante averías. |
| `choi2025buffers` | Resumen del editor y metadatos; edición 36(8), 2025, publicada en línea en 2024. | Propuesta de simulación y aprendizaje por refuerzo con restricciones espaciales y de coste. | Texto completo restringido; no se evalúan validación, ventajas cuantitativas ni convergencia. |
| `papa2026logistics` | Artículo publicado de acceso abierto, texto completo del editor. | Secciones 2.2–2.3 y 4.1–4.6: cargas, datos, AGV, comprobación y límites. | Tiempos y demanda deterministas; sin fallos ni mantenimiento; no se adopta su umbral de saturación ni sus estimaciones económicas. |
| `pekarcikova2025rtls` | Artículo publicado de acceso abierto, texto completo del editor. | Secciones 2–4: RTLS, rutas, comparación y conexión futura. | Un contraste de normalidad no demuestra equivalencia; comparación de configuraciones y despliegue deben distinguirse. |
| `kritzinger2018twin` | Resumen y metadatos en TU Wien y Fraunhofer, contrastados por DOI. | Distinción de modelo, sombra y gemelo según integración, expresada en el resumen. | ScienceDirect no devolvió texto completo; no se desarrolla la taxonomía más allá del resumen ni se extrapola su conclusión temporal a 2026. |

### Contraste durante el refinamiento del 2026-10-01

Se reconsultaron las fuentes técnicas de la tabla 2.1 y las secciones 5.1 y 6
(incluida 6.2) de Mohanavelu. La tabla separa limpieza y control para distinguir
recursos y transferencias; su última columna recoge inferencias de ingeniería,
no rendimientos publicados ni una ruta universal.

| Fila de la tabla | Evidencia reconsultada | Correspondencia con el texto |
|---|---|---|
| Preformas | Sandvik: introducción y M5Q90; thyssenkrupp: «Forged crankshafts» y «Finished crankshafts». | 2.2.1–2.2.2: entrada fundida o forjada en las soluciones descritas; suministro distinto del mecanizado posterior. |
| Culata | Sandvik: introducción, soluciones de fresado, CoroDrill y CoroTap. | 2.2.1: plano, asientos y guías; fresado, taladrado y roscado. Las implicaciones de puestas y agrupación se explican con Koren. |
| Cigüeñal | Sandvik, folleto de 2014, pp. 4–7: apoyos, muñequillas y conductos; Marposs FENAR L, «Description». | 2.2.2: mecanizado y medición integrada durante el rectificado; amarre y manipulación tratados como efectos de ocupación. |
| Limpieza | Ecoclean EcoCtrans: descripción y aplicaciones a culatas. | 2.2.3: lavado, filtración y secado en un sistema con posiciones y ciclos propios. |
| Control de calidad | Marposs M110, «Description»; Sciemetric: controles de estanqueidad, firmas de proceso y gestor de reparación. | 2.2.2–2.2.3: inspección independiente y destinos de piezas no conformes. |
| Montaje | Sciemetric: submontajes de pistón y culata, inserción y giro del cigüeñal. | 2.2.4: unión de componentes y subconjuntos; la sincronización es una implicación del flujo. |
| Ensayo final | Sciemetric: «Cold Test», «Hot Test» y gestor de reparación. | 2.2.4: objetivos y señales distintos; carga de ensayo y tratamiento de no conformidades. |

Sandvik requiere carga dinámica: el contenido de culatas se verificó en el
navegador tras la redirección de `/industry-solutions/` a `/industries/`; se
actualizó el localizador en `refs.bib`. Los PDF de Sandvik y Sciemetric se
consultaron directamente desde sus URL oficiales, pese al fallo de extracción
del buscador. No se usaron copias de revendedores como respaldo.

El posicionamiento 2.5 se apoya en Koren, Miller y Papa para la relación entre
recursos y manutención, El Ahmadi y Urnauer para los distintos objetivos de
buffers, y Mohanavelu y Sargent para delimitar la evidencia. No requiere ampliar
las afirmaciones de los resúmenes de Choi o Kritzinger.

La referencia `little1961queue`, *A Proof for the Queuing Formula*,
*Operations Research*, 9(3), pp. 383–387, 1961, DOI
[10.1287/opre.9.3.383](https://pubsonline.informs.org/doi/abs/10.1287/opre.9.3.383),
respaldaba inicialmente la relación mediante su resumen; no se consultó su
prueba completa. Se sustituyó por Harchol-Balter para disponer de una exposición
y demostración accesibles, no por invalidar una fuente fundacional por su edad.
La entrada de Little se retiró de `refs.bib` al perder su única cita; este
registro y Git conservan su trazabilidad.

La [autora](https://www.cs.cmu.edu/~harchol/Probability/book.html) y el encabezado
del [PDF consultado](https://www.cs.cmu.edu/~harchol/Probability/chapters/chpt27.pdf)
indican 2024. El [registro de Cambridge](https://doi.org/10.1017/9781009309097)
fecha la edición impresa el 2023-09-28 y la digital el 2023-09-12. La entrada
bibliográfica usa 2023 y registra la fecha 2024 del PDF; no presupone una segunda
edición. Se eliminaron las condiciones heredadas del resumen original para
ajustar la exposición a la formulación consultada.

### Consulta para proponer figuras — 2026-10-01

El [plan de figuras](plan_figuras_diagramas.md) registra ocho candidatos con
ubicaciones concretas en el capítulo refinado. La consulta inicial buscó material
explicativo en la bibliografía ya incorporada, sin añadir entradas a `refs.bib`.
La ejecución posterior incorpora dos fuentes visuales verificadas, según el
registro siguiente; mantiene los límites de los resúmenes de Choi y Kritzinger.

| Clave | Localización comprobada para el apoyo visual | Alcance de la comprobación |
|---|---|---|
| `koren2010reconfigurable` | Figuras 8–9, página 6 del manuscrito de autor. | Localizadores y explicación de las configuraciones contrastados textualmente. Redibujado previsto como adaptación atribuida. |
| `sandvikCylinderHead` | Imagen principal de la página técnica, sin número. | Vista del componente comprobada en navegador; original sin extraer y anotaciones pendientes. La guía interior necesita un detalle que realmente la muestre. |
| `sandvik2014crankshaft` | «Main and pin journals», p. 4; «Oil hole drilling», pp. 6–7. | Páginas y contenido contrastados mediante extracción textual del PDF oficial. La apertura posterior en navegador no fue autorizada; selección y comprobación visual de recortes pendientes. |
| `marpossFenar` | Imagen principal y descripción del contacto durante rectificado. | Página y fundamento técnico reconsultados; legibilidad del contacto en el recorte pendiente. |
| `sargent2013verification` | Figura 1, p. 323, tercera página del PDF. | Localizador y relaciones contrastados textualmente. Adaptación al español pendiente. |
| `miller2000manufacturing` | Apartados de recursos, manutención, buffers y lógica de estaciones. | Fundamento reconsultado para esquemas propios; no se extrae una figura original. |
| `papa2026logistics` | Figura 1, escenario de intralogística, y texto sobre recorridos. | Localizador consultado para una alternativa externa y fundamento del esquema general; recorte sin seleccionar. |
| `mohanavelu2025layout` | Figura 2, marco de trabajo. | Localizador consultado como alternativa al esquema general de búsqueda; no se trasladan cifras o condiciones al caso. |

Para White–Ingalls, El Ahmadi–El Abbadi y Urnauer se conserva el respaldo y
alcance de los textos completos del registro anterior. La extracción web de
esas tres URL no devolvió contenido en esta consulta; no se afirma una nueva
inspección completa. Sus figuras propuestas son ejemplos o síntesis propias
de los conceptos ya expuestos, con contraste pendiente al producirlas.

Las fichas separan original, adaptación y anotación propia. En esta consulta
inicial se reservó la comprobación visual para los archivos seleccionados y
su inclusión en la memoria; esa comprobación se ha completado en la ejecución
registrada a continuación.

### Fuentes seleccionadas e integración de figuras — 2026-10-01

Las ocho figuras se han producido e incorporado por petición del autor. Este
registro completa la consulta inicial, conservada arriba como trazabilidad de
los candidatos. La primera integración dejó 24 referencias citadas; la sustitución posterior de FIG-002 añade una referencia visual, por lo que el capítulo contiene ahora 25.

| Clave | Consulta y material utilizado | Límites |
|---|---|---|
| `koren2010reconfigurable` | Inspección visual de figs. 8–9, p. 6 del manuscrito de autor. | FIG-001 adapta tres etapas con dos máquinas; omite fallos y porcentajes. |
| `sandvikCylinderHead` | Página oficial e imagen principal consultada, 848 × 363 píxeles. | Imagen inicialmente integrada en FIG-002, sustituida después por la comparación de dos caras. La selección y procedencia se conservan en la ficha por URL; no se requiere una copia local. La página mantiene el fundamento de mecanizado en el texto. |
| `sandvikCrankshafts` (nueva) | [Página oficial «Crankshafts»](https://www.sandvik.coromant.com/en-us/industries/automotive/engine/crankshafts), imagen principal y descripción; entidad Sandvik Coromant, sin fecha de publicación indicada, consulta 2026-10-01. | FIG-003(a): vista completa con apoyos, muñequillas y orificios. Imagen ilustrativa, sin geometría o parámetros del caso. Entrada IEEE de página web. |
| `sandvik2014crankshaft` | Inspección visual de portada y pp. 3–4 del folleto oficial para comparar candidatos. | La portada contiene más píxeles pero corta el componente; p. 4 enfatiza herramientas. No son las imágenes de FIG-003. Conserva su función bibliográfica para mecanizado. |
| `marpossFenar` | Página oficial, descripción e imagen del medidor aislado. | La imagen no muestra pieza en contacto y se descarta. La descripción mantiene el fundamento del control integrado. |
| `marposs2005fenar` (nueva) | [Folleto FENAR L en español](https://www.marposs.com/media/2933/d-1/t-file/D6I01602E0.pdf), p. 1 y descripción del sistema en p. 2. Edición 10/2005, D6I01602E0; Marposs S.p.A.; consulta 2026-10-01. | FIG-003(b): fotografía superior extraída a resolución nativa, 492 × 404 píxeles. No se trasladan especificaciones comerciales al caso. Entrada IEEE de manual/folleto. |
| `sargent2013verification` | Inspección visual de figura 1, p. 323, y explicación del modelo simplificado. | FIG-007 traduce y adapta relaciones; propósito y dominio como marco. No acredita validación propia. |

Para FIG-004–FIG-006 y FIG-008 se conserva el fundamento de los textos
completos ya consultados y registrados. Sus ejemplos se contrastan con la prosa
vigente: recorrido factible, bloqueo después de servicio, calendario y cola de
dos entidades, y funciones de búsqueda y evaluación. No se extraen algoritmos
del resumen de Choi ni categorías gráficas adicionales de Kritzinger.

Las fichas [FIG-002](../Figuras/diagramas/FIG-002.md) y
[FIG-003](../Figuras/diagramas/FIG-003.md) contienen URLs de archivo, tamaños,
SHA-256, transformaciones y condiciones de reutilización consultadas. Los
materiales de proveedores tienen derechos reservados y no se presupone permiso
ni licencia abierta. El PDF final se compila sin citas pendientes de resolución
y se inspeccionan los paneles y sus atribuciones.

### Sustitución de la imagen de culata — 2026-10-01

Por petición del autor, FIG-002 muestra ahora dos caras completas de una misma
culata en paralelo. La fotografía Enginetech EHF121 distribuida por CARiD se
consulta y descarga desde [el archivo JPEG](https://images.carid.com/enginetech/items/ehf121.jpg):
600 × 600 píxeles, 93 800 bytes, sin fecha de publicación ni nombre de fotógrafo
identificados. La clave `enginetechEHF121Image` cita el recurso visual con título
descriptivo y fecha de consulta. La página comercial no permitió acceso; no se
registran sus especificaciones como comprobadas. La fotografía se inspecciona
directamente: cara superior con alojamientos e inferior con plano y asientos.
No se extraen datos del caso, cotas ni una ruta de mecanizado. La página de
Sandvik sigue respaldando las operaciones y las anotaciones son propias.

El JPEG de inclusión de Enginetech se versiona y las dos ventanas se definen en
la fuente TikZ, sin remuestreo. La selección anterior de Sandvik queda
documentada por su URL, sin requerir una copia local. La ficha registra la
comparación de candidatos, SHA-256, resolución de inclusión y ausencia de
licencia abierta identificada. La atribución distingue producto Enginetech y
distribución CARiD.

### Fotografía histórica del departamento de motores — 2026-10-01

Necesidad registrada antes de la integración en [FIG-009](../Figuras/diagramas/FIG-009.md),
R1–R7: ilustrar en 2.1.1 la organización temprana de la fabricación de motores,
con una fotografía histórica institucional del interior y sin instalación de
motores en coches. La selección inicial de Mack Avenue queda descartada por
mostrar solo el edificio de una fábrica de automóviles; su localizador y huella
se conservan en la ficha, sin entrada bibliográfica ni inclusión en la memoria.

| Clave | Fuente consultada y evidencia | Alcance y límites |
|---|---|---|
| `henryFord1913EngineDepartment` (nueva) | [Publicación institucional de The Henry Ford en Flickr](https://www.flickr.com/photos/thehenryford/4974226017/): título, THF32079, id. 4974226017, licencia y tamaños de imagen; [JPEG publicado](https://live.staticflickr.com/4087/4974226017_39b8c8e07f_o.jpg), 750 × 500 px según metadatos. Consulta: 2026-10-01. El archivo versionado para inclusión mide 724 × 454 px; su transformación es desconocida y la copia publicada no está conservada localmente. | Departamento de montaje de motores de Highland Park, 1913: motores y piezas sobre bancos, sin vehículos ni chasis. La fecha histórica procede del título; subida digital 2010-09-09. Fotógrafo no identificado; marca de *American Machinist* visible. No respalda movimiento continuo, ritmos productivos, primacía mundial ni una planta independiente dedicada exclusivamente a motores. |

La página y sus metadatos `ImageObject.license` indican
[CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/), consultada:
atribución, enlace, uso no comercial y misma licencia para adaptaciones. La
ficha registra la URL publicada y la huella del archivo de inclusión
versionado; sus dimensiones difieren y la transformación es desconocida. El
pie atribuye la fuente y la licencia. La biblioteca
contará con 26 referencias citadas tras esta incorporación; los límites de las
fuentes técnicas anteriores se mantienen. No se extraen parámetros del caso.

### Contraste de la revisión estilística — 2026-10-02

La revisión de 2.1–2.5 conserva las 26 entradas de `refs.bib` y su alcance de
consulta. Se reconsultan las fuentes necesarias para reformular las relaciones
técnicas, sin añadir parámetros ni resultados del caso:

| Pasajes | Contraste realizado | Resultado editorial |
|---|---|---|
| 2.1 y agrupación de operaciones en 2.2.1 | Manuscrito de Koren y Shpitalni, apartados de evolución, configuraciones, puestas y dimensionamiento ideal. Descarga desde University of Michigan y extracción del PDF tras fallar la apertura web. | Se conservan la diferencia entre flexibilidad y ampliación de capacidad, la dependencia de las conexiones y las condiciones del cálculo nominal. |
| 2.2 y tabla 2.1 | Páginas oficiales de Sandvik (culatas), thyssenkrupp, HELLER, Marposs FENAR L y M110, y Ecoclean; lámina Sciemetric descargada desde su URL oficial. | Las operaciones siguen siendo posibilidades documentadas; capacidad, esperas y retornos se explican como implicaciones de ingeniería. La medición integrada y la independiente mantienen sus funciones distintas. |
| 2.3 | Miller–Pegden y White–Ingalls, PDF oficiales WSC; Harchol-Balter, 27.7–27.10; Sargent, secciones 1 y 3; Law, secciones 2–6. | Las siete ecuaciones se conservan. Se explican carga y visitas, tiempos parciales en Little, alcance de verificación y validación y cobertura del intervalo entre réplicas. |
| 2.4.1 y 2.4.3 | Texto del editor de Mohanavelu (5.1 y 6.2) y Papa–Panico (supuestos, 4.1 y límites). | La operación normal, la exclusión de perturbaciones, la revisión industrial y la implantación pendiente permanecen vinculadas a cada estudio. |
| 2.4.2 | PDF de la revista de El Ahmadi–El Abbadi y actas WSC de Urnauer, descargados desde las URL registradas; caso y procedimiento, y secciones 3–4, respectivamente. | Se distinguen asignación de almacenamiento, resecuenciación y recuperación ante fallos; la preferencia entre candidatos evaluados no se amplía a una garantía de optimalidad. |
| 2.4.4 | PDF oficial de Pekarčíková, apartados 3.3–4, desde [MDPI](https://mdpi-res.com/d_attachment/applsci/applsci-15-09102/article_deploy/applsci-15-09102.pdf), tras fallar la extracción de la página. | El contraste de normalidad y la comparación de configuraciones mantienen sus límites; la integración futura sigue siendo una perspectiva. |

Choi y Kritzinger mantienen la consulta limitada a sus resúmenes: se reformula
su exposición sin ampliar la valoración ni dar por consultados los textos
completos. Las notas de FIG-002, FIG-007 y FIG-008 y el pie de FIG-006 se
contrastan con los conceptos y las simplificaciones de sus fichas. La edición
concentra las cautelas donde explican la interpretación y conserva procedencia,
créditos y licencia de los recursos visuales.

### Contraste de las correcciones autorales del 2026-10-03

La revisión de 2.2.2 y 2.4.2 corrige dos afirmaciones que excedían el respaldo
utilizado, sin añadir referencias ni ampliar el alcance de consulta:

| Pasaje | Fuente contrastada | Alcance conservado |
|---|---|---|
| 2.2.2: medición durante el rectificado. | `marpossFenar`, «Description» y «Automatic measurement cycle». | La medición proporciona información en tiempo real durante el mecanizado, sin interrumpirlo. Se retira la afirmación de que integrar la medición incrementa el tiempo de ocupación, no respaldada por la fuente. |
| 2.4.2: síntesis de búsqueda y simulación. | `elahmadi2022flow`, procedimiento y caso; `urnauer2019buffers`, secciones 3–4. | Se describe la comparación de asignaciones dentro de ambos modelos. La dificultad analítica del problema de Urnauer no se convierte en una inexistencia general de soluciones cerradas para líneas con paradas estocásticas; comparar candidatos tampoco se presenta como demostración de optimalidad global. |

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

## Apoyo al emplazamiento: campaña del 2026-10-08

Esta campaña ejecuta el [plan de preparación del emplazamiento](../../plans/emplazamiento-planta-motorizacion.md).
Sus fuentes sirven al dossier de apoyo, sin incorporarse por ahora a `refs.bib`
ni a la memoria compilada. El registro de esta campaña no modifica los acuerdos
de redacción anteriores.

| ID | Necesidad de respaldo | Fuente esperada y uso | Criterio de cobertura | Estado |
|---|---|---|---|---|
| EM-01 | Ámbito, superficies, producción y auxiliares de Hams Hall, Wolverhampton y Jelcz-Laskowice. | Fichas y comunicados originales; comparación europea de apoyo al emplazamiento. | Dato atribuible a la planta, con año y tipo de superficie; lagunas explícitas. | Cubierta para la comparación preparatoria con F01, F05, F34, F35, F41 y F42; superficies por operación y suministros pendientes. |
| EM-02 | Atribución de los datos de Valladolid a su fábrica de motores. | Fabricante y registros institucionales; incorporación condicionada a la comparación. | Separar fábrica, I+D, país y proyectos parciales; no adoptar fundición como dimensión del caso. | Parcial: F29 identifica actividad y F40 un proyecto de fundición; agregados españoles y superficie parcial excluidos del dimensionado. Datos del alcance pertinente pendientes. |
| EM-03 | Necesidades espaciales asociadas a los procesos y sus auxiliares. | Evidencia industrial consultada y frontera confirmada; ficha del caso. | Cada necesidad enlaza con su operación y distingue evidencia, inferencia, supuesto y pendiente. | Ficha NE-01 a NE-15 preparada; cuantificación posterior. F01, F04 y F34 respaldan analogías funcionales, sin dotaciones transferibles. |

El historial internacional de Exa se conserva en el dossier antecedente. Las
consultas adicionales y los localizadores usados en la comparación europea se
registran en el dossier activo, sin contar resultados de búsqueda como documentos
leídos.

- [Dossier antecedente internacional](plantas-motorizacion-2026-10-08.md):
  matrices, fuentes F01–F39 e historial original de Exa.
- [Dossier activo de preparación](emplazamiento-planta-motorizacion.md):
  comparación europea, ficha espacial, criterios candidatos CA-01 a CA-08,
  fuentes adicionales F40–F42 y consultas dirigidas.
- [Seguimiento de ejecución](../../plans/ejecucion/emplazamiento-planta-motorizacion.md):
  autorización, integridad del plan y verificaciones.

## Apoyo a la selección AHP: ejecución del 2026-10-08

La nueva etapa continúa la campaña industrial anterior conforme al mismo
[plan autorizado](../../plans/emplazamiento-planta-motorizacion.md#plan-de-implementación-de-la-selección-mediante-ahp).
Las fuentes territoriales y los parámetros construidos para el caso se mantienen
separados. Los originales se comprobarán después del descubrimiento con Exa;
la aparición en los resultados no acredita una afirmación.

| ID | Afirmación o necesidad | Fuente esperada y uso | Criterio de cobertura | Estado |
|---|---|---|---|---|
| AHP-01 | Pertinencia industrial y cobertura documental de regiones españolas. | Fabricantes, organismos regionales y gestores de suelo; lista corta para elección del usuario. | Actividad y territorio atribuibles, fecha identificada y enlaces originales; no inferir demanda contratada. | Lista corta cubierta en el [informe territorial](emplazamiento-ahp-regiones.md); el usuario elige Castilla y León, Aragón y Galicia. Comparabilidad y admisibilidad de parques todavía inconclusas. |
| AHP-02 | Condicionantes españoles para futura admisibilidad y comparación. | Normativa y organismos oficiales de suelo, suministros, fiscalidad y medioambiente. | Distinguir regla general, aplicabilidad territorial y dato concreto pendiente; no certificar parques. | [Informe español](emplazamiento-ahp-marco-espana.md): 17 fuentes oficiales acotadas; aplicabilidad y capacidades concretas pendientes. Sin geotecnia y con incendios de detalle mínimo. |
| AHP-03 | Escenarios preliminares de producción, superficie y recursos. | Referentes ya registrados, bibliografía y repositorios abiertos, incluido Kaggle. | Separar valores observados de supuestos construidos; explicar unidades, justificación, licencia y pertinencia. | [Registro del caso](emplazamiento-ahp-caso-datos.md): escenarios construidos y cuatro repositorios examinados; sin dataset pertinente para calibrar toda la planta. Recursos y servicios permanecen ND. |
| AHP-04 | Fundamento de pesos mediante autovector principal, reciprocidad y consistencia. | Publicaciones originales del método AHP; metodología y comprobación del cálculo. | Localizar ecuaciones y condiciones consultadas; separar el método AHP de la puntuación de parques mediante indicadores. | Sección 2 de Saaty, EJPAM 1(1), 2008, pp. 124–131, y tabla 5, en el [dossier activo](emplazamiento-planta-motorizacion.md#fuente-metodológica-para-el-cálculo-posterior). Serie RI identificada en el programa y fundamento incorporado a la memoria; sin juicios ni clasificación territorial. |

Los avances y las verificaciones de esta ejecución se mantienen en su
[seguimiento](../../plans/ejecucion/emplazamiento-planta-motorizacion.md#nueva-ejecución-del-2026-10-08-selección-mediante-ahp).
La evidencia extensa quedará en los informes académicos de cada ámbito.

El contraste complementario del 2026-10-08 incorpora a `refs.bib` y al texto
compilado únicamente Saaty, el anuncio de adjudicación directa de PLISAN y su
documentación de servicios. La metodología explica el método híbrido y el
resultado conserva la inconclusión de la comparación. Las fichas territoriales
mantienen los localizadores y límites de R01–R47; los cuatro últimos corresponden
a documentos dentro del ZIP original, no a cuatro búsquedas adicionales.
Los precios de suelo, las referencias hidráulicas y la demanda eléctrica
atribuida no se presentan como presupuesto, suministro firme ni dotación
demostrada de la planta.

## Contraste de volumen y líneas de componentes: 2026-10-13

El usuario solicita comprobar la plausibilidad de 150.000 motores/año con
fuentes contrastadas, explorar la utilidad de JATO y atender a culata y
cigüeñal al estudiar dimensiones. La campaña amplía la necesidad AHP-03;
sus resultados se incorporan al [registro del caso](emplazamiento-ahp-caso-datos.md#contraste-de-150000-motoresaño-campaña-del-2026-10-13).
La cifra sigue siendo una hipótesis. No se trasladan superficies de plantas
integradas al mecanizado propio ni se incorporan referencias a `refs.bib` o
al texto compilado en esta actuación.

| Necesidad | Fuente esperada y uso | Criterio de cobertura | Resultado y límite |
|---|---|---|---|
| Contrastar el orden de magnitud de 150.000 motores/año. | Fabricantes: capacidad o producción por planta/familia con fecha y unidad; comparación industrial dirigida. | Separar capacidad nominal, producción comunicada y ritmo diario; no atribuir equivalencia de procesos o calendario. | CD-09 a CD-14 permiten considerarla una hipótesis industrial plausible. No prueban demanda, rentabilidad, frecuencia sectorial ni capacidad efectiva de nuestras líneas. |
| Obtener evidencia específica de mecanizado de culata y cigüeñal para dimensionar equipos y superficie. | Artículos originales e integradores; rutas, ciclos, paralelismo y envolventes completas. | Identificar producto y operaciones; distinguir cuerpo de máquina, célula, nave y parcela. | CD-15 y CD-16 documentan configuraciones de culatas; CD-05 y CD-06 conservan evidencia de cigüeñales. Cobertura parcial: inventario y layout propios, ciclos aplicables, auxiliares y exteriores siguen pendientes. |
| Comprobar si la información pública de JATO valida producción/capacidad de motores. | Documentación oficial del producto e informes públicos accesibles; clasificación de la magnitud. | Identificar producción de motores por fábrica y periodo, frente a ventas/matriculaciones de vehículos. | CD-17 documenta JATO Volumes como información de ventas/matriculaciones. No se obtuvo un informe público aplicable a la capacidad del caso; sin acceso comercial. |

El registro del caso conserva nueve originales comprobados, límites de lectura
y las 21 consultas delegadas con Exa al subagente GPT-6 Luna. Los 210 resultados
solicitados son un contador de descubrimiento, no de documentos leídos. El
cálculo de tres turnos se presenta condicionado a días y horas disponibles,
sin asignar piezas por motor o reemplazar las entradas del cálculo territorial.
La autorización y el cierre de este contraste se registran en el
[seguimiento de ejecución](../../plans/ejecucion/emplazamiento-planta-motorizacion.md#encargo-de-contraste-documental-del-2026-10-13).

## Predimensionado y pérdidas del caso revisado: 2026-10-13

El [registro propietario del caso](emplazamiento-ahp-caso-datos.md#predimensionado-de-componentes-2026-10-13)
conserva las fichas PC-01 a PC-16, el alcance de lectura y las consultas.
Fabricantes originales respaldan envolventes de equipos aislados; los
convenios respaldan ejemplos de calendario, y Vorne la definición y límites
del OEE. No se ha obtenido una dotación equivalente que justifique superficie,
potencia, agua, plantilla y logística totales. Estas magnitudes conservan ND.
La elección de tres turnos de ocho horas y tres semanas de cierre base procede
del usuario. La respuesta posterior pide operación sostenida: no adopta un
OEE numérico. NIST y el estudio original de SMED respaldan mantenimiento,
preparación de cambios y calidad estadística como prácticas conjuntas, sin
transferir sus mejoras cuantificadas. El Estatuto y los convenios contrastados
distinguen vacaciones personales de cierre colectivo; no fijan un calendario
único para los seis centros.

El [registro de espacios](emplazamiento-ahp-regiones.md#espacios-físicos-preliminares-2026-10-13)
separa los seis candidatos actuales, antecedentes, reemplazos y límites. Las
ofertas de Magaz, Ircio, PLATEA y PLISAN se contrastan en originales oficiales;
PLAZA GTI 505503 y Valladares VN21-003 proceden de anuncios comerciales. Los
datos parciales de precio y superficie no acreditan disponibilidad, uso ni
conexiones. La cobertura de fuentes no permite cerrar comparabilidad o
admisibilidad. Se conservan los recuentos de investigación sin equiparar
resultados solicitados, fetches y documentos únicos verificados.

## Recogida de entradas del emplazamiento: 2026-10-13

Esta ampliación conserva evidencia en sus propietarios: las fichas de producto,
calendario y contraste de equipos están en el
[registro del caso](emplazamiento-ahp-caso-datos.md#recogida-de-entradas-evidencia-del-2026-10-13);
las observaciones inmobiliarias, tarifa y ayuda candidata, en el
[registro territorial](emplazamiento-ahp-regiones.md#contraste-de-la-recogida-de-datos-2026-10-13).
Las decisiones, lagunas y verificaciones de la ejecución permanecen en el
[seguimiento](../../plans/ejecucion/recogida-datos-emplazamiento.md).

| Necesidad de evidencia | Resultado y límite de lectura |
|---|---|
| Representar material/preforma de culata y cigüeñal sin escoger marca. | RC-01, ficha GM ©2016 conservada en NHTSA, respalda una pareja de materiales como opción. No publica masas, envolventes ni ciclos del caso. El coordinador comprobó extracción original; descarga independiente bloqueada por 403. Sin adopción del producto. |
| Obtener un calendario comprobable y cobertura de puestos. | RC-02 respalda calendario nacional/autonómico 2026 y necesidad de fiestas locales. Año, fechas, atribución municipal de LE-3.6 y relevos no están resueltos. Convenios empresariales no aplicables por analogía. |
| Contrastar magnitudes críticas de equipos. | PC-05, páginas 5 y 10, revisado en PDF/texto/imagen: MiSTAR Series tiene unidad principal de 276 W; 142 W pertenece a CRT-AV574. La continuación corrige el localizador de la huella, conservando límites de transferencia. PC-04 y CD-05 mantienen sus condiciones de configuración y caso. |
| Precisar prestación individual de inmuebles. | EF-03/04 y R42 aportan áreas/medidas y parámetros de ficha. Se registran como hechos; sin disponibilidad contractual, área útil ni encaje. No se revalidan EF-01/02 después de fallar dos fetches. |
| Tarifas y ayudas atribuibles. | RT-01, Zaragoza 2026, arts. 8/11/12, contiene cuotas por calibre/consumo; póliza y cantidades siguen pendientes. RT-02, convocatoria CYL 2026, permite estudiar elegibilidad de pymes; no acredita concesión ni descuento en BASE. Aragón/Galicia y cobertura patrimonial siguen pendientes de originales suficientes. |

La campaña inicial pidió **129 resultados** mediante 16 consultas Exa,
repartidas en dos apoyos, y reutilizó originales ya registrados. Esa cifra
es la suma de resultados solicitados, no de documentos únicos verificados.
El coordinador efectuó seis lecturas adicionales por Exa de originales,
incluida la relectura tarifaria. Las ampliaciones posteriores de los tres
apoyos se interrumpieron por límite de uso y no cuentan como evidencia
terminada. La adquisición es parcial; no se añaden citas al texto compilado
ni entradas bibliográficas sin necesidad narrativa.

### Continuación: calendario 2025 y organización de vacaciones

El año natural 2025 queda confirmado por el usuario. Los originales RC-03–06,
sus localizadores y límites se conservan en el
[registro del caso](emplazamiento-ahp-caso-datos.md#año-2025-confirmado-y-contraste-de-la-parada-estival).
La resolución nacional/autonómica permite continuar la investigación de
festivos locales; los convenios de HORSE y CIE Galfor respaldan una propuesta
de parada productiva con servicios que permanecen activos. No acreditan una
frecuencia sectorial ni una fecha o duración universal, y no se aplican por
analogía como convenio de la planta hipotética.

La búsqueda dirigida de prácticas estivales usó diez consultas Exa y solicitó
65 resultados, incluyendo contrastes de motores, transmisiones y componentes.
Se contrastaron los originales de HORSE, Renault y su prórroga de 2025; el
convenio de CIE Galfor se descargó del BOP y se leyó su texto, arts. 1–6,
pp. 2–7. Se comprobó además la ficha institucional de actividad de CIE Galfor.
Renault y HORSE comparten antecedentes organizativos y no se cuentan como
dos observaciones independientes para inferir predominio. Los resultados de
prensa, convenios antiguos y recuperaciones fallidas no fijan el calendario
del caso. La resolución de fiestas de 2025 se releyó en el BOE.

### Continuación: cuerpos CAD, calendario municipal y logística

El usuario confirma los cuerpos CAD como piezas finales y acepta la
delimitación de operaciones y la cobertura con pausas escalonadas/relevos.
El [registro del caso](emplazamiento-ahp-caso-datos.md#cad-de-referencia-y-contraste-de-materiales-bmwtoyota)
conserva las fuentes OEM RC-07–09 y RC-19: Toyota Deeside respalda aluminio para
culata; BMW respalda la clase de acero forjado del cigüeñal, sin atribuir esa
clase a Toyota por falta de pasaje público localizado. Grados y tratamientos
no se extrapolan de manuales de variantes anteriores. El usuario decide
acero forjado para el cigüeñal y, posteriormente, aluminio fundido para el
cuerpo de la culata. Grados y tratamientos quedan por justificar. RC-19
confirma forja en el S58 del M4 CS modelo 2025,
sin publicar grado o tratamiento; se localizó mediante una consulta dirigida
adicional del coordinador, de cinco resultados solicitados, y lectura del
comunicado original.

La lectura geométrica posterior usa OCP 8.0.1.0.0 y conserva los STEP
originales: medidas de cuerpos individuales, validación estándar y modo
exacto separados. La culata falla ambas comprobaciones; el cigüeñal pasa la
estándar y falla la exacta. Volúmenes diagnósticos no se convierten en masas.
El diagnóstico independiente identifica dos caras de la culata sin contorno
2D cerrado, sin inferir abertura física ni reparar la geometría.

Los originales municipales RC-10–15 permiten calcular ventanas nominales
con la unión de fechas y sus condiciones. Magaz, Teruel y Vigo tienen
resoluciones laborales leídas; Miranda y Zaragoza mantienen las lagunas
precisas del acto laboral final, y LE-3.6 la atribución municipal. Los
resultados preservan esas condiciones y no acreditan cobertura personal o
capacidad. El art. 34.4 del Estatuto respalda el mínimo de pausa, sin decidir
su cómputo convencional ni número de relevistas.

El [contraste territorial adicional](emplazamiento-ahp-regiones.md#continuación-territorial-tarifas-ayudas-y-servicios)
incluye RT-01 art. 21 y programas RT-03–05. Los plazos Aragón/Galicia de
2026 ya están cerrados; elegibilidad y cuantía individual siguen sin
resolver. La pasada logística conserva RL-01–08: actividad de potenciales
proveedores sin compatibilidad/suministro acreditados, destinos hipotéticos
y embalajes sin ficha completa. No fija contratos, demanda o viajes.

Los apoyos registran 150 resultados solicitados acumulados en 19 consultas
técnicas, 365 territoriales y 30 logísticos. Se distingue recuperación de
originales y verificación independiente de ese recuento; ninguna cifra se
presenta como cantidad de documentos únicos leídos. Se mantienen los
antecedentes de búsquedas y sus correcciones en el seguimiento, sin añadir
citas al texto compilado de la memoria por mera incorporación al dossier.

### Reanudación: configuración y reglas de medición

Los apoyos reutilizan originales y registros; no realizan nuevas búsquedas
Exa. El técnico relee cinco originales (Wang, GROB, HELLER, FFG y Ecoclean)
para preparar la arquitectura de células y atención. No obtiene un ciclo de
mecanizado compatible con estos cuerpos/preformas. PC-04, página 3, respalda
60 s/ciclo para un proceso de referencia de lavado/desbarbado de culata;
el revisor contrasta texto y página, sin inferir piezas por ciclo ni una base
temporal para los 30 kWh publicados. El coordinador también lee el original.
La [propuesta del caso](emplazamiento-ahp-caso-datos.md#propuesta-de-configuración-y-atención-por-operación)
separa esa referencia del objetivo nominal de salida y de una capacidad
demostrada. Sus 42 observaciones de cadencia derivan de las ventanas y
volúmenes existentes, con código y contraste independiente.

El apoyo territorial no abre búsquedas o recuperaciones nuevas: las lagunas
de fechas, exposición e indicadores laborales requieren registros del activo,
gestor u operador y necesidades del caso. Las
[reglas propuestas](emplazamiento-ahp-criterios.md#reglas-de-periodo-y-denominador-preparadas-en-la-reanudación)
mantienen las definiciones vigentes de E-02, I-02 y P-01/P-02. El contraste
independiente evita presuponer atención 24/7, cambiar la ponderación literal
de perfiles/turnos, exigir un organigrama o tratar demanda histórica como
capacidad disponible. Esas propuestas no completan datos territoriales.

Las pasadas siguientes del apoyo territorial obtienen RP-01–04 (competencias
oficiales TodoFP) y RL-09 (localizador corporativo Fagor). Añaden 20 y cinco
resultados solicitados al acumulado anterior de 365; el total territorial
queda en 390, sin tratarlo como número de originales únicos. El coordinador
relee las cuatro fichas TodoFP. Describen competencias nacionales con plan
visible 2024–2025; no prueban oferta local 2026–2027 o contratación. La
dirección corporativa tampoco demuestra puerta de carga o suministro.

La revisión de las propuestas de inventario separa existencias físicas y
material pedido/en tránsito. El coordinador consulta originales MIT OCW:
[Chris Caplice, *Inventory Management: Probabilistic Demand*](https://ocw.mit.edu/courses/esd-260j-logistics-systems-fall-2006/8b53c45fd26ffff706d815131e8d177e_lect11.pdf),
curso de octubre de 2006, apartado de notación de posición de inventario, e
[*Inventory Management, Part II*](https://ocw.mit.edu/courses/15-772j-d-lab-supply-chains-fall-2014/0d50c5c77382852102ee30b98f1d4657_MIT15_772JF14_Lec14.pdf),
D-Lab de octubre de 2014, política periódica con plazo.
La portada del PDF de Caplice prevalece sobre el título/autor erróneos del
resultado de búsqueda. Una consulta dirigida pidió cinco resultados; las
lecturas no se cuentan como búsquedas. Son referencias de método, sin
transferir reservas, niveles de servicio o ejemplos de demanda al caso.
La frecuencia logística no se fija con esas referencias.

La aclaración posterior del usuario da por cerrada la
[regla de calendario BASE](emplazamiento-ahp-caso-datos.md#regla-de-calendario-base-cerrada).
Se reconsulta el Estatuto, art. 38, en BOE: mínimo personal de 30 días
naturales, separado de las tres semanas de parada colectiva. No se producen
nuevas variantes de vacaciones. Las fuentes municipales aplican al mismo
calendario y los resultados anteriores conservan sus huellas históricas.

### REC-04: contraste de periodicidad logística

La autorización condicional del usuario permite elegir una frecuencia tras
comprobar su adecuación. Los apoyos realizan una pasada dirigida de entrada
y otra de salida: dos consultas de cinco resultados y dos de diez,
respectivamente, **30 resultados solicitados**, sin equipararlos a fuentes
únicas verificadas. Son incrementos de 10 técnicos y 20 territoriales sobre
los acumulados previos de 150 y 390: 160 y 410. No se repite el calendario.

El coordinador lee los originales ZF SL10, versión 1.5 de septiembre de 2024,
D.2/D.3/F.4.1; Toyota Production System; y Toyota European Supply Chain.
La [frecuencia adoptada](emplazamiento-ahp-caso-datos.md#frecuencia-logística-base-adoptada)
conserva sus localizadores RL-10–12 y límites: modalidad diaria acordable,
sincronización por necesidad y actividad diaria de una red agregada,
respectivamente. Ninguno demuestra una cadencia contractual de HORSE.
Las páginas Toyota no muestran fecha editorial; consulta del 2026-10-13.
No se considera SL10 una prueba de frecuencia predominante en la industria.

El apoyo técnico también localiza una entrevista a personal de BMW
Spartanburg publicada por Automotive Logistics y un original EDI de BMW
Steyr alojado en un espejo. La entrevista es evidencia secundaria; el EDI
describe señal diaria y parámetros de entrega, sin versión verificable.
No fundamentan una afirmación de entregas físicas diarias de nuestros
componentes. Las páginas oficiales Deeside documentan despachos y cantidades
anuales, sin frecuencia por planta. No se confunde producción por día con
expediciones por día. El contraste tampoco respalda suspender toda logística
por la parada productiva: el caso conserva operaciones necesarias según
calendarios y existencias aún pendientes.

### Continuación: embalaje, condición del bruto y accesos

El usuario acepta bastidores retornables por familia. ZF SL10 F.2.2/F.3
respalda la arquitectura reutilizable y los interiores específicos; no
selecciona las dimensiones/capacidades de nuestros bastidores. La revisión
independiente de los [balances](emplazamiento-ahp-caso-datos.md#balances-previos-a-stocks-y-transporte)
exige cohortes compatibles, conciliación de existencias/retrabajo y lotes
realmente expedidos, separando retorno diario del parque en circuito.
No se generan stocks o viajes sin sus entradas.

El apoyo técnico realiza dos consultas de cinco resultados para rutas y
otras dos de cinco para grado: 20 resultados solicitados. El contraste
de accesos del territorial añade dos consultas de diez: 20 solicitados.
Los acumulados técnicos y territoriales pasan de 160/410 a **180/430**,
sin equivaler a originales únicos o evidencia suficiente. La búsqueda
de tratamientos reutiliza BMW/ALFING/GROB y localiza RC-20, manual Toyota
1KD/2KD alojado por tercero, sin fecha editorial recuperada. El coordinador
lee el pasaje de rolado EG-119 y GROB, además del proceso general ALFING.
La consulta web dirigida del coordinador sobre secuencia EMAG no aporta
una ruta transferible al cigüeñal; no se usan ciclos de rotores o piñones.

El [grado BASE y condición de entrada](emplazamiento-ahp-caso-datos.md#grado-de-acero-base-y-condición-de-entrada)
usa AUSA RC-21 y Ovako RC-22, ambos originales leídos por el coordinador.
La aptitud para inducción no se convierte en requisito y la designación
BMW modificada no se sustituye por equivalencia. Salzgitter se refiere
a acero plano y Reintjes a rotores; no se usan sus propiedades como datos
de nuestra preforma. Se descarta la propuesta del apoyo de crear una
sensibilidad adicional: la consulta se refiere al grado nominal del caso.
El usuario acepta posteriormente 42CrMo4 forjado y bonificado a la entrada.
El revisor contrasta AUSA y Ovako de forma independiente y confirma que
permiten esa hipótesis académica, con propiedades y tratamientos finales
todavía abiertos.

El coordinador lee también el plano corporativo BMW de Steyr RL-13 y la
ficha de planta Fagor Aretxabaleta RL-14. Sus direcciones acotan la
[localización](emplazamiento-ahp-caso-datos.md#precisión-de-las-anclas-geográficas),
sin acreditar puerta asignada al envío, cliente o proveedor compatible.
Los originales del anuncio GTI 505503 y PLISAN LE-3.6 no resuelven sus
precisiones parcelarias. La ausencia queda asociada al documento necesario,
sin prolongar búsquedas equivalentes ni convertirla en cumplimiento.

La pasada siguiente del técnico se limita al grado/condición de la culata:
dos consultas de cinco resultados, 10 solicitados, que elevan el acumulado
técnico a 190. El coordinador lee BMW *B58TU Engine*, portada y §2.1.1,
p. 5: AlSi7MgCu0.5 T5 y colada por gravedad, con estado julio de 2018.
Se prepara la [consulta de aleación](emplazamiento-ahp-caso-datos.md#aleación-de-culata-base-y-condición-de-entrada),
sin afirmar vigencia de grado OEM en 2026. El contraste Ford muestra otras
condiciones y el trabajo ORNL/Nemak/FCA corresponde a desarrollo; no se
transfieren como especificaciones del cuerpo. La condición de recepción
propuesta es una elección de frontera del caso, no un suministro acreditado.

### Continuación del 2026-10-15: rutas y contraste geométrico

El usuario acepta AlSi7MgCu0.5 T5 por gravedad para la culata y sitúa fuera
de planta la instalación de asientos/guías. Adopta para el cigüeñal la
inducción localizada dentro de planta antes del rectificado final, sin
nitrocarburizado o rolado en BASE. La elección utiliza la aptitud del acero
de RC-22, la sección automotriz de ALFING PC-01, pp. 36–37, y el proceso
de rectificado JUNKER RC-24. No convierte esos antecedentes en requisitos
funcionales del STEP ni transfiere una receta térmica.

El coordinador lee la página original JUNKER y conserva la variante de un
cabezal JUCRANK 6S como opción de cribado, sin seleccionar máquina o ciclo.
El apoyo declara tres consultas y 14 resultados devueltos para esa búsqueda;
el total solicitado no queda acreditado y no se suma al acumulado anterior
de 190 solicitados técnicos. Para densidad de culata declara una consulta
con cinco resultados solicitados y 18 devueltos por el servicio, más lectura
de RC-23: no encuentra densidad específica aplicable. Se conserva esa
diferencia de contadores, sin equiparar recuperación con originales leídos.
No se amplían búsquedas equivalentes ni se asigna densidad de otra aleación.

La [estimación nominal del cigüeñal](emplazamiento-ahp-caso-datos.md#estimación-nominal-de-masa-del-cigüeñal)
utiliza diagnóstico reproducible y densidad típica RC-22 de 7.800 kg/m³,
releída por el coordinador en p. 2. El revisor compara integración adaptativa
y tres mallas completas con suma tetraédrica directa, sin fallback geométrico.
Los resultados históricos, campos del contrato y libro no se alteran.

El primer acceso a Fusion falla por conexión local. Tras el aviso del usuario
de que ha abierto el programa, se consultan documentos y documentación API;
la importación a documento nuevo sin guardar y la lectura posterior aislada
del cuerpo «Culata» quedan en scripts y JSON. El revisor contrasta esa
[evidencia nativa](emplazamiento-ahp-caso-datos.md#volumen-de-culata-en-fusion)
sin repetir llamadas Fusion. Se adopta el volumen nativo para la culata;
no se traslada precisión de integración a error físico de pieza.

El contraste territorial de vigencia de LE-3.6 conserva R43 y añade RT-06,
inventario Xestur consultado el 2026-10-15. Ambos originales se leen también
por el coordinador. El precio de marzo no queda confirmado como oferta
actual; la omisión en el listado no demuestra adjudicación o retirada.
El apoyo declara dos llamadas web con cuatro consultas y ocho resultados
devueltos, sin control del número solicitado; abre los dos originales y
la página oficial del procedimiento. Ese recuento no se mezcla con los
430 resultados solicitados territoriales de campañas Exa anteriores.

### Equipos auxiliares y compatibilidad de suministro: 2026-10-15

La continuación «continúe con las tareas» reutiliza los tres puestos.
El técnico realiza una consulta Exa de cinco resultados solicitados y
recuperados; contrasta ALFING RC-25 en dos lecturas. El coordinador lee
FLEX y servicios: los 60 s aproximados no identifican salida por pieza ni
alcance de carga/descarga. No se transfiere un ciclo de línea de una
referencia secundaria a la culata del caso.

El coordinador realiza una consulta Exa de lavado de cinco resultados
solicitados/devueltos. Lee RC-26 y el [folleto LPW](https://www.lpw-reinigungssysteme.de/data/uploads/downloads/LPW-More-than-Cleaning.en.pdf).
El caso LPW de engranajes/ejes no identifica cuántos de nuestros cuerpos
admitiría cada cesta: no se adopta su ciclo de 3–4 min. RC-26 aporta tabla
de dimensiones, conexión y rendimiento orientativo; el revisor relee el
original independientemente. El [cribado](emplazamiento-ahp-caso-datos.md#cribado-de-inducción-y-lavado-2026-10-15)
separa encaje dimensional y capacidad productiva.

El territorial realiza dos consultas Exa, descubrimiento y contraste, de
cinco resultados cada una; declara diez devueltos y ocho páginas originales
leídas. El coordinador lee AMC fabricación/ubicación, CIE forja y FORVASA
actividad/productos. La lectura CIE mediante web falla por tiempo de espera
y se recupera mediante fetch Exa. El [contraste](emplazamiento-ahp-caso-datos.md#compatibilidad-de-posibles-fuentes-de-preformas)
separa producto del grupo, proceso de planta y entrega específica. No se
cuentan empresas como suministro verificado ni se altera la red. Estos
recuentos corresponden a esta pasada y no son originales únicos.

### Lavado final por lotes y referencia de embalaje

La orden «continue» retoma REC-03/04/05. Técnico, coordinador y revisor
releen LPW RC-27 sin nueva búsqueda: pp. impresas 18–19, página 10 del PDF.
El intervalo de 3–4 min figura como requisito del cliente por pila, sin
desglose temporal; los aproximadamente 250 kg no son carga admisible.
Se prepara una hipótesis propia de seis cuerpos finales por lote y salida
lavada/seca cada cuatro minutos, con manejo incluido. El usuario responde
«Sí, como hipótesis preliminar»; se incorpora al
[predimensionado](emplazamiento-ahp-caso-datos.md#lavado-final-por-lotes-del-cigüeñal-hipótesis-base-preliminar)
sin presentarla como resultado de ensayo, adoptar OEE o cubrir el prelavado.

El territorial realiza una consulta Exa dirigida de cinco resultados
solicitados/devueltos y lee cuatro originales CHEP/ORBIS, además de releer
ZF SL10. El coordinador contrasta mediante fetch Exa la ficha CHEP EuroBin
FLC 121098 RL-20; el acceso web no recupera el PDF. Se conservan dimensiones,
tara, carga y apilado como referencia de catálogo, sin aprobar embalaje o
capacidad del conjunto. No se mezclan las fichas 121097/121098 ni los
límites contractuales de ZF con una homologación del soporte propio.

### Control, lavado de culata y patrón logístico para revisar

Ante «vale continuemos, vete lanzando las preguntas y avancemos» se
reutilizan los tres puestos. El usuario confirma control automático en
línea y laboratorio, y una línea dedicada de lavado individual automático
de culata. Las decisiones están en el
[caso](emplazamiento-ahp-caso-datos.md#control-en-línea-y-laboratorio-organización-base)
y no equivalen a un plan de control detallado o ciclos validados.

El revisor realiza una consulta Exa, cinco resultados solicitados/devueltos,
y tres fetch con seis originales: cinco reutilizados y ZEISS RC-29 nuevo.
M110 RC-28 respalda cobertura de cigüeñales; el caso ZEISS selecciona piezas
en producción y laboratorio, sin demostrar cobertura total. El coordinador
relee M110 y localiza el caso ZEISS en una consulta web dirigida, sin fijar
número de resultados; no suma ese recuento al de Exa ni adopta la frecuencia
de laboratorio de la referencia.

El técnico reutiliza LPW/MecWash/BUPI/Ecoclean sin nuevas búsquedas.
El coordinador lee el original EcoCtrans RC-30, ya citado, y el técnico contrasta la arquitectura
individual que acepta el usuario, sin transferir tiempos de otros equipos.

El territorial reutiliza RL-20 para preparar el patrón de doce cigüeñales
por unidad logística. No hace búsquedas ni selecciona contenedor. El cálculo
propietario utiliza todos los calendarios BASE existentes, conserva la rama
municipal no atribuida y separa cargas equivalentes de envíos y parque.
La consulta de patrón logístico permanece pendiente.

La lectura de las bibliotecas de materiales de Fusion, de solo lectura,
no encuentra la denominación AlSi7MgCu0.5 entre los 356 materiales disponibles
en tres bibliotecas con contenido. No se cambia el material del diseño ni se
obtiene de esta consulta una densidad aplicable; masa de culata sigue ND.
