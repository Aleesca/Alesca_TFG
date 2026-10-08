# Caso hipotético de emplazamiento: datos y escenarios preliminares

## Función y condición de uso

Este registro amplía la evidencia del
[dossier europeo](emplazamiento-planta-motorizacion.md) para preparar la
comparación de parques industriales. Se conserva el motor genérico y la
frontera de mecanizado y control de culata y cigüeñal, montaje, ensayo final y
auxiliares. Quedan fuera el mecanizado del bloque, la fundición, la pintura,
el embalaje y la fabricación de vehículos. El
[plan autorizado](../../plans/emplazamiento-planta-motorizacion.md) conserva las
decisiones y la secuencia de la etapa; este documento contiene evidencia y
supuestos académicos, sin asignar preferencias AHP.

**Fecha de consulta y elaboración: 2026-10-08.** «Publicado» identifica un dato
atribuido a su fuente; «derivado» indica una operación reproducible sobre esos
datos; «supuesto de escenario» identifica un valor construido para examinar el
caso; ND significa que no se dispone de una magnitud aplicable. Los escenarios
son candidatos revisables. Sus volúmenes no acreditan demanda ni contratos,
sus superficies no demuestran encaje y sus cálculos nominales no constituyen
resultados de simulación.

La investigación anterior ya separa parcelas, edificios y campus de los
referentes europeos. Se utiliza su cobertura sin repetir aquella campaña ni
convertir las relaciones entre superficie total y producción anual en
coeficientes de dimensionado. En particular, una superficie construida dividida
por motores al año combina un inventario espacial y un flujo temporal;
faltan condiciones equivalentes de proceso, calendario e integración para
transferir esa relación al caso.

## Repositorios abiertos examinados

La pertinencia se evaluó antes de utilizar cifras: el conjunto debía identificar
procedencia, licencia, producto, proceso, condiciones de medición y unidades.
También debía permitir distinguir el consumo de una máquina de la demanda de
conexión de toda la fábrica. No se descargaron ni incorporaron microdatos de
los conjuntos examinados.

| ID | Procedencia y versión consultadas | Licencia o condición publicada | Cobertura comprobada | Pertinencia y uso en esta etapa |
|---|---|---|---|---|
| CD-01 | [Mercedes-Benz Greener Manufacturing Dataset, Kaggle][CD01], publicación de M Yasser H, versión 1. La ficha remite genéricamente a Kaggle; no identifica en el pasaje consultado la cadena de autorización del conjunto original. | La ficha declara CC0. Esta declaración del republicador no resuelve por sí sola los derechos del origen. | Tiempo de pruebas de fabricación, unas 4.000 muestras y 378 características según la ficha. | No identifica operaciones de culata/cigüeñal, geometrías de equipos, superficie o servicios de una fábrica de motores. Se descarta para calibrar el caso. |
| CD-02 | [Manufacturing Production Data, Kaggle][CD02], publicación de Ziya; ficha y descripción del archivo `hybrid_manufacturing_categorical.csv`. | La ficha declara CC0. No se encontró en la descripción consultada un protocolo de adquisición ni una instalación industrial identificada. | Trabajos genéricos de sistemas híbridos aditivos y sustractivos, con tiempos, energía y categorías de eficiencia. | Las columnas pertinentes en apariencia no acreditan material, producto ni medición equivalentes. No se presupone que los registros sean observaciones industriales, y se descartan como parámetros del motor. |
| CD-03 | [Digital Twin for CNC Power Dataset, Mendeley Data][CD03], A. Pratap, Y. C. Kao, P.-A. Hsiung y N. Sardana; versión 1, 2024-10-07; DOI `10.17632/4m9n7zzvwk.1`. | CC BY 4.0, comprobada en «Licence». | Ensayos de mecanizado de una trayectoria Kakino modificada, con velocidad de husillo, avance y profundidad de corte variables; programas y resultados asociados. | Procedencia y condiciones explícitas; útil como ejemplo de qué metadatos requiere una medición energética. No mide una ruta de culata/cigüeñal ni permite fijar kW, kWh/motor o agua de esta planta. |
| CD-04 | [Production Data Set for Five-Axis CNC Milling with Multiple Changeovers, Zenodo][CD04], B. Engelmann, A.-M. Schmitt y M. Martinez, THWS/IDEE; versión 1.0.1, 2025-06-25; DOI `10.5281/zenodo.15735480`. | CC BY 4.0, comprobada en la API original de Zenodo, campo `metadata.license.id`. | Tres geometrías, 30 sesiones de fabricación y cambios de producto; fresadora Spinner U5-620 y control Siemens 840D-SL en laboratorio. | Puede apoyar investigación sobre preparación y registros de máquina. La cobertura no representa una planta de motores ni incluye su área, empleo o suministro territorial. No se transfiere su productividad. |

La búsqueda localizó otros resultados sobre salud de motores, producción de
vehículos y mantenimiento. Su objeto difiere del dimensionado de la fábrica.
La conclusión se limita a esta campaña: **no se obtuvo un conjunto abierto
directamente pertinente para cuantificar conjuntamente producción, superficie,
potencia, agua y plantilla del caso**. Esto no demuestra que tal conjunto no
exista.

## Evidencia técnica adicional y límites de transferencia

Wang et al. estudian una línea coreana de cigüeñales. Su tabla I contiene 21
operaciones y **28 máquinas** en la configuración inicial, con recursos
paralelos en varias operaciones. Por ejemplo, OP-90 dispone de tres máquinas
y un ciclo de 198 s; OP-150, de dos y un ciclo de 160 s. Son datos de aquella
línea, con identificadores que no describen una ruta completa de nuestro motor.
El estudio también considera averías, herramientas y piezas defectuosas.
Sirve para explicar por qué hay que relacionar ciclo, paralelismo y pérdidas
antes de deducir capacidad. No publica áreas en m² en la tabla de operaciones;
los «espacios adicionales» se expresan como posiciones de máquinas [CD05].

El folleto original de EMAG PM 2, con código de impresión 09/2007, describe
rectificado de cigüeñales de hasta 500 mm y 30 kg. Ofrece dimensiones del cuerpo
de **2,900 × 2,550 × 2,490 m**, excluyendo auxiliares y accesorios. La huella
rectangular derivada es 7,395 m²; no incluye refrigeración, filtros,
automatización, operario ni acceso de mantenimiento. Los 30 kW del husillo
describen ese accionamiento y no la demanda de conexión de una célula o una
planta [CD06]. El ejemplo permite contrastar una envolvente geométrica,
sin adoptar el modelo de máquina ni suponer que todas las operaciones del
cigüeñal necesitan ese equipo.

JW Froehlich explica que el ensayo en frío arrastra el motor mediante un
accionamiento eléctrico sin combustión [CD07]. Un caso publicado para motores
diésel de camión de cuatro y seis cilindros distingue **230 s de ciclo global**
de 160 o 180 s de ensayo, con tres estaciones de preparación [CD08]. Esa
distinción respalda contabilizar conexión y manipulación junto al ensayo.
El ciclo y el número de estaciones pertenecen a esa aplicación; no se adoptan
como prestaciones del motor genérico. Tampoco se traslada una declaración
ambiental del proveedor a un balance de agua o energía del caso.

## Escenarios candidatos de volumen y calendario

Se propone un calendario común para separar el efecto del volumen del de los
turnos: 250 días/año, dos turnos/día y 7 h/turno reservadas al recorrido
productivo, después de una hora de pausas y tareas programadas dentro de un
turno de 8 h. Son elecciones del caso hipotético, sin atribución a un fabricante
ni al calendario laboral de una futura parcela. El tiempo disponible resultante
es **3.500 h/año**. Averías, cambios no incluidos en esa reserva, rechazos y
otras pérdidas no se han cuantificado.

Las tres metas son cifras redondas con relación 1:2:3. Se emplean para comprobar
cómo varía el ritmo requerido y para preparar la sensibilidad espacial. No son
una previsión de ventas. Para este cálculo se supone un cigüeñal y una culata
por motor; la arquitectura de una sola culata es una variante hipotética del
motor genérico, pendiente de aceptación. Una arquitectura con dos culatas
cambiaría el flujo de esa pieza y se trataría como otra variante.

Se calcula `r = Q/H`, donde `Q` es la meta de motores/año y `H` el tiempo
reservado en h/año. El intervalo requerido es `t = 3.600 H/Q`, en s/motor.
Este intervalo expresa el ritmo que habría que alcanzar; no es un tiempo de
operación observado.

| Escenario candidato | Meta `Q` (motores/año) | Motores/día | Ritmo requerido (motores/h) | Intervalo requerido (s/motor) | Flujo supuesto de culatas y cigüeñales (piezas/año, por familia) |
|---|---:|---:|---:|---:|---:|
| EC-01, escala menor | 50.000 | 200 | 14,286 | 252 | 50.000 |
| EC-02, referencia intermedia | 100.000 | 400 | 28,571 | 126 | 100.000 |
| EC-03, escala mayor | 150.000 | 600 | 42,857 | 84 | 150.000 |

La referencia intermedia no se convierte en escenario base definitivo por
aparecer en el centro de la tabla. La evidencia industrial previa aporta
contexto de escalas, pero no prueba la demanda o la capacidad de estos casos.

### Recursos: cálculo condicional y necesidades abiertas

Para una operación visitada una vez por pieza, con máquinas idénticas,
sin pérdidas y ciclo `c` en s/pieza, el mínimo nominal sería
`n = techo(c/t)`. Este cálculo solo examina una condición necesaria de capacidad
y no incorpora bloqueo, falta de material, rechazo o indisponibilidad.

| Ciclo externo usado para ilustrar la cuenta | EC-01 (`t=252 s`) | EC-02 (`t=126 s`) | EC-03 (`t=84 s`) | Condición que impide adoptarlo como dotación |
|---|---:|---:|---:|---|
| OP-90 de la línea publicada: 198 s [CD05] | 1 recurso | 2 recursos | 3 recursos | La geometría, operación y ruta del caso siguen sin definirse. Son resultados condicionales, no compras propuestas. |
| OP-150 de la línea publicada: 160 s [CD05] | 1 recurso | 2 recursos | 2 recursos | El paralelismo nominal no garantiza el flujo anual con pérdidas ni identifica equipos adecuados. |
| Ciclo global del banco para camiones: 230 s [CD08] | 1 recurso | 2 recursos | 3 recursos | Cambia el producto y cada recurso incluye una configuración de preparación específica. No equivale a un número confirmado de bancos del caso. |

La plantilla no se obtiene sumando máquinas: la carga manual, la automatización
y la atención compartida requieren información propia. Se mantienen ND las
personas por turno y los totales; los perfiles que deberá atender el caso son
mecanizado, montaje, metrología, mantenimiento, logística interna y funciones
auxiliares. Del mismo modo, potencia de conexión, consumo anual, caudal y
consumo de agua quedan ND hasta disponer de inventario de equipos y balances.
Esas lagunas impedirán declarar que un parque cumple un mínimo de servicios
todavía sin definir.

## Asignaciones espaciales construidas para explorar el encaje

Se construyen tres asignaciones geométricas, en lugar de derivar superficie de
motores/año. Cada celda muestra largo × ancho, en m, y su área, en m². Los
rectángulos reservan espacio a todas las funciones NE-01 a NE-15 del dossier;
sus dimensiones son **supuestos del caso**, sin calibración industrial. La
asignación crece para examinar sensibilidad ante más recursos, inventario o
separación de flujos; no se supone una relación causal única con el volumen.
Pueden cruzarse cualquiera de las metas EC-01 a EC-03 con cualquiera de estas
asignaciones. El emparejamiento menor/intermedio/mayor es solo una variante
inicial de presentación.

| Necesidad del dossier | AG-01 (m y m²) | AG-02 (m y m²) | AG-03 (m y m²) |
|---|---:|---:|---:|
| NE-01 Recepción | 12×15 = 180 | 12×20 = 240 | 18×20 = 360 |
| NE-02 Almacenamiento de entradas | 15×20 = 300 | 20×20 = 400 | 20×30 = 600 |
| NE-03 Mecanizado de culata | 20×20 = 400 | 20×30 = 600 | 20×40 = 800 |
| NE-04 Mecanizado de cigüeñal | 20×20 = 400 | 20×30 = 600 | 20×40 = 800 |
| NE-05 Limpieza y lavado | 8×10 = 80 | 10×12 = 120 | 12×15 = 180 |
| NE-06 Control | 8×10 = 80 | 10×12 = 120 | 12×15 = 180 |
| NE-07 Transferencias y trabajo en curso | 10×15 = 150 | 15×15 = 225 | 15×20 = 300 |
| NE-08 Montaje | 20×30 = 600 | 20×40 = 800 | 25×40 = 1.000 |
| NE-09 Ensayo final | 10×15 = 150 | 15×15 = 225 | 15×20 = 300 |
| NE-10 No conformidades e intervención | 8×10 = 80 | 10×10 = 100 | 10×15 = 150 |
| NE-11 Expedición | 12×15 = 180 | 15×20 = 300 | 20×20 = 400 |
| NE-12 Mantenimiento y herramientas | 10×12 = 120 | 12×15 = 180 | 15×20 = 300 |
| NE-13 Servicios técnicos | 8×10 = 80 | 10×12 = 120 | 12×15 = 180 |
| NE-14 Residuos | 6×10 = 60 | 8×10 = 80 | 10×12 = 120 |
| NE-15 Personal y administración interiores | 10×15 = 150 | 15×15 = 225 | 15×20 = 300 |
| **Suma de zonas funcionales** | **3.010** | **4.335** | **5.970** |
| Circulación común adicional, dos rectángulos disjuntos | 4×50 + 4×60 = 440 | 4×70 + 4×80 = 600 | 5×80 + 5×100 = 900 |
| **Asignación interior total de prueba** | **3.450** | **4.935** | **6.870** |

El cálculo suma las áreas disjuntas. Dentro de cada zona se reservarían acceso
local, atención y pequeños inventarios; la circulación común se contabiliza
aparte y una sola vez. Sus anchos son variables geométricas candidatas, sin
interpretación de mínimos legales, maniobra verificada o evacuación calculada.
Un área compartida entre procesos requerirá redefinir sus límites sin contarla
dos veces.

Como comprobación ilustrativa de escala geométrica, una envolvente elegida de
6×6 m puede contener el cuerpo de la EMAG PM 2 publicada. El área restante es
28,605 m², pero su mera disponibilidad no prueba que admita los auxiliares o
el mantenimiento de esa máquina. No se multiplica esta envolvente por las 28
máquinas de la línea de Wang et al.: los equipos y operaciones difieren y
falta información por recurso. Esta comprobación explica el procedimiento
para una futura ficha; no valida NE-04 ni la suma de la tabla.

Las asignaciones son **variables exploratorias de superficie**, no necesidades
mínimas demostradas. No hay plano de encaje, inventario de equipos ni
dimensionado de stocks que cierre esos valores. Tampoco equivalen a superficie
construida o de parcela: quedan fuera estructura, cerramientos y exteriores,
incluidos patios, maniobras, aparcamiento y reserva de expansión. No se fija
un porcentaje de ocupación del suelo ni se obtiene una parcela multiplicando
la superficie interior por un coeficiente genérico. El indicador de encaje de
los parques deberá mantener esta condición preliminar.

## Supuestos, lagunas y consecuencias para la comparación

| ID | Magnitud o condición | Estado y justificación | Consecuencia práctica |
|---|---|---|---|
| SC-01 | Calendario: 250 días, 2 turnos y 7 h reservadas por turno | Supuesto hipotético común, 2026-10-08; permite comparar volúmenes con la misma base temporal. | Revisar con el calendario del caso antes de llamar capacidad a la meta. |
| SC-02 | Volumen: 50.000 / 100.000 / 150.000 motores/año | Supuestos en relación 1:2:3, diseñados para sensibilidad; sin demanda contratada. | No puntuar demanda o mercado como si estos motores tuviesen compradores. |
| SC-03 | Un cigüeñal y una culata por motor | Variante de arquitectura genérica de una culata, pendiente de aceptación. | Determina los flujos de piezas; una arquitectura distinta requiere otra variante explícita. |
| SC-04 | Entradas preparadas para las operaciones de la frontera y bloque comprado preparado para montaje | Supuesto candidato heredado de la ficha; material y estado metalúrgico pendientes. | Proveedores y residuos dependen de la condición de entrada, sin añadir fundición al caso. |
| SC-05 | Ensayo en frío | Variante de escenario apoyada como técnica por CD-07; modalidad, cobertura y banco del caso pendientes. | No fijar combustible, ventilación, potencia o caudales sin balance propio. |
| SC-06 | AG-01 / AG-02 / AG-03 | Asignaciones geométricas auditables de 3.450 / 4.935 / 6.870 m² interiores; dimensiones construidas. | Pueden explorar diferencias de espacio, pero no decidir cumplimiento físico por sí solas. |
| LG-01 | Equipos, rutas y ciclos del motor genérico | ND; CD-05 y CD-06 aportan ejemplos con producto y fecha distintos. | Sin dotación productiva confirmada ni verificación de las metas anuales. |
| LG-02 | Potencia, simultaneidad y energía anual | ND; potencia de husillo y experimentos CNC no representan conexión de planta. | No hay umbral de admisibilidad eléctrica ni coste energético defendible. |
| LG-03 | Agua, recirculación, calidad y efluentes | ND; faltan equipos, pérdidas, limpieza y destinos. | No hay demanda de suministro ni vertido cuantificados. |
| LG-04 | Personas por perfil y turno | ND; faltan carga manual, atención compartida y organización. | La disponibilidad formativa se puede describir; coste laboral total y suficiencia de personal quedan inconclusos. |
| LG-05 | Stocks, soportes, frecuencia y vehículos | ND; recepción/expedición se reservan como funciones, sin embalaje. | Sin flujos de transporte ni patios de maniobra cuantificados. |
| LG-06 | Edificio y parcela compatibles | ND; las asignaciones interiores carecen de plano comprobado y de exteriores. | No convertir superficie bruta disponible en cumplimiento del caso. |

El registro permite revisar un caso académico sin atribuirle calibración
industrial inexistente. Para una clasificación posterior, se deberán conservar
como escenarios las variables construidas y como inconclusas las condiciones
críticas que no se puedan contrastar. La información descriptiva de los parques
no resuelve por sí sola las necesidades de la fábrica.

## Fuentes consultadas y extensión de lectura

Los identificadores CD pertenecen a este registro y no son números de la
bibliografía compilada. Consulta de todos los originales: **2026-10-08**.

| ID | Original y fecha | Parte consultada y condición de uso |
|---|---|---|
| CD-01 | Kaggle, M Yasser H, versión 1, sin fecha absoluta visible en la extracción [CD01]. | Ficha: contexto, reconocimiento, licencia, archivos y descripción. Republicación; no se examinaron microdatos ni condiciones originales de la competición. |
| CD-02 | Kaggle, Ziya, fecha absoluta ND [CD02]. | Ficha, licencia y descripción de archivo. La extracción de Exa termina dentro de tablas del explorador; no se presenta como lectura integral de todos los registros. |
| CD-03 | Mendeley Data, 2024-10-07, versión 1 [CD03]. | Página original completa: autores, descripción, instituciones, DOI y licencia. Sin lectura de archivos de ensayos. |
| CD-04 | Zenodo, 2025-06-25, versión 1.0.1 [CD04]. | Descripción, autores, versión y metadatos de la API original para licencia. No se inspeccionó el CSV ni el cuaderno complementario. |
| CD-05 | G. Wang, D. R. Lee, Y. W. Shin y D. H. Moon, *A Simulation Study on Improving Throughput in a Crankshaft Line Considering Minimizing Investment Cost under Throughput Target*, IJMMM, vol. 5, n.º 1, pp. 32–36, 2017; DOI `10.18178/ijmmm.2017.5.1.284` [CD05]. | PDF de la revista: §IV.A, tabla I y contexto de la configuración. Se comprobaron procesos paralelos y cifras de operaciones; sin trasplantar el modelo, resultados de simulación ni costes. No se identificó licencia abierta en el PDF; se citan hechos con atribución y se conserva el enlace. |
| CD-06 | EMAG, *Crankshaft grinder PM 2*, código `205-1/09.2007`, © EMAG [CD06]. | Folleto original alojado en `emagromania.ro`, pp. 2, 4 y 6–7; dimensiones y exclusión explícita de auxiliares, con fecha de impresión comprobada al final. No se comprobó vigencia comercial ni se reprodujeron planos. |
| CD-07 | JW Froehlich, *Cold testing*, fecha editorial ND [CD07]. | Cuerpo de la explicación del método. © del proveedor; descripción de funcionamiento, sin aceptación de prestaciones universales. |
| CD-08 | JW Froehlich, *Cold test stand for truck engines*, fecha editorial ND [CD08]. | Descripción de la aplicación, ciclo global y tiempos de ensayo. Sin vídeo ni planos de instalación; cifras limitadas a ese caso. © del proveedor. |

La página de Rottler SG100XY se abrió y se verificó que se refiere a mecanizado
de asientos y guías, con ejemplos de reacondicionamiento y grandes culatas. No
se usó su huella para dimensionar la línea del caso. El catálogo Okuma
MA-8000H devolvió 403 en la herramienta web; los resultados indexados no se
tratan como dimensiones comprobadas. El artículo de planificación depositado
en HAL permitió leer mediante Exa título, resumen e inicio de introducción,
pero la apertura directa quedó protegida por Anubis; no se usan sus cifras.
Los artículos localizados en PMC y *Scientific Data* no se utilizaron para
calibrar el caso: la apertura directa de PMC pidió verificación del navegador
y la de Nature falló por redirección de acceso; sus resúmenes indexados no
amplían la evidencia de los conjuntos examinados.

## Registro de búsquedas Exa

Se realizaron cinco búsquedas iniciales y una ampliación dirigida para localizar
el original del estudio de cigüeñales. La ampliación resolvía una necesidad
material: verificar las operaciones y recursos que solo aparecían inicialmente
en el índice. `sources_reviewed = 55` es la suma de `numResults` solicitados;
hubo 55 entradas y 54 URL distintas. Ese contador mide cobertura nominal de
descubrimiento, no 55 originales leídos. Las lecturas efectivas y sus límites
son las descritas arriba.

| Consulta exacta | `numResults` | Necesidad y destino |
|---|---:|---|
| `Kaggle open dataset automotive engine manufacturing plant production cycle times floor area workforce resource consumption` | 10 | Procedencia y utilidad de datos abiertos de fabricación; fichas CD-01 y CD-02. |
| `Open research repository dataset CNC machining energy power cycle time cylinder head crankshaft manufacturing license` | 10 | Datos experimentales con contexto y licencia; CD-03 y CD-04. |
| `category:research paper automotive internal combustion engine factory facility layout cylinder head crankshaft assembly space production capacity resource consumption` | 10 | Estudios primarios sobre procesos y recursos; antecedente de CD-05 y HAL. |
| `Manufacturer machine technical dimensions cylinder head machining center crankshaft turning milling cold engine test stand installation footprint` | 10 | Dimensiones originales por equipo; verificación y descarte de resultados ajenos al alcance. |
| `Original manufacturer EMAG PMD 2 crankshaft grinding machine footprint dimensions and JW Froehlich combustion engine cold test stand cycle time` | 10 | Folleto PM 2 devuelto por el índice, distinguido de PMD 2; CD-06, CD-07 y CD-08. |
| `A Simulation Based Study on Increasing Production Capacity in a Crankshaft Line Considering Limited Budget and Space 2014 Wang Song Shin Moon journal original DOI full paper` | 5 | Localización del DOI de 2014 y del artículo original ampliado de 2017. El DOI de 2014 no fue accesible; se verificó CD-05, sin atribuirle la lectura de 2014. |

Los originales se contrastaron mediante Exa Fetch y la herramienta web. La
licencia de CD-04 se contrastó además con la API original de Zenodo. No se
conservan como hechos del caso los resultados no verificados, las fichas de
revendedores ni las similitudes semánticas del buscador.

[CD01]: https://www.kaggle.com/datasets/yasserh/mercedesbenz-greener-manufacturing-dataset
[CD02]: https://www.kaggle.com/datasets/ziya07/manufacturing-production-data/data
[CD03]: https://data.mendeley.com/datasets/4m9n7zzvwk/1
[CD04]: https://zenodo.org/records/15735480
[CD05]: https://www.ijmmm.org/vol5/284-M3021.pdf
[CD06]: https://emagromania.ro/sites/default/files/pdf/EMAG_NAXOS-UNION_PM2_en.pdf
[CD07]: https://www.jwf.com/en/competencies/test-methods/cold-testing/
[CD08]: https://www.jwf.com/en/solutions/combustion-engines/cold-test-stand-for-truck-engines/
