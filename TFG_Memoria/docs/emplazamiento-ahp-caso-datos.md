# Caso hipotético de emplazamiento: datos y escenarios preliminares

## Función y condición de uso

**Caso vigente desde la revisión del 2026-10-13:** procesamiento y control de
300.000 culatas y 300.000 cigüeñales anuales, con auxiliares; sin montaje ni
ensayo del motor completo. El usuario confirma tres turnos de ocho horas y,
durante esta ejecución, tres semanas de cierre en agosto como base y agosto
completo como sensibilidad. Los días efectivos y las pérdidas requieren
tratamiento explícito. La campaña vigente se desarrolla en
[predimensionado de componentes](#predimensionado-de-componentes-2026-10-13).
Los escenarios EC/AG y los calendarios anteriores se conservan como
antecedentes; no son entradas del caso revisado.

Este registro amplía la evidencia del
[dossier europeo](emplazamiento-planta-motorizacion.md) para preparar la
comparación de parques industriales. La campaña inicial conserva el motor genérico y la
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

## Contraste de 150.000 motores/año: campaña del 2026-10-13

El encargo del usuario es contrastar **150.000 motores/año como hipótesis**,
mediante fuentes industriales y bibliografía, y atender al mecanizado de
culata y cigüeñal para estudiar dimensiones. La investigación continúa este
registro y conserva los escenarios exploratorios anteriores como antecedente.
La cifra no se convierte en producción demostrada, demanda ni capacidad
efectiva de las líneas. El foco espacial de esta campaña son ambos componentes
y sus auxiliares; no se utilizan plantas de montaje integral como modelos
geométricos de esas líneas.

### Comparación industrial del volumen

Se comprobó en cada original si la cifra corresponde a producción comunicada,
capacidad nominal o ritmo condicionado. Las diferencias de producto,
integración, calendario y antigüedad impiden obtener una media sectorial de
esta selección dirigida.

| Referente y fecha del dato | Magnitud publicada | Ámbito y límite de comparación | Fuente |
|---|---|---|---|
| Toyota TMIP, Jelcz-Laskowice, 2005 | Capacidad nominal de 180.000 motores/año. | Planta de motores diésel de 2,2 L. Es una capacidad anunciada, no producción anual observada. | [CD09] |
| Toyota, Jelcz-Laskowice, 2025 | Producción de 344.000 motores durante el año natural. | Actividad de la planta actual, con producto y configuración distintos del anuncio de 2005. | [CD10] |
| BMW Hams Hall, 2025 | Producción de 404.887 motores. | La planta también mecaniza bloques, culatas y cigüeñales, y suministra componentes a otros centros. Sus totales de componentes no son flujos exclusivos de esos motores. | [CD11] |
| PSA, Douvrin, 2015 | Capacidad nominal de 320.000 motores/año para la familia Turbo PureTech de 1,2 L. | Cifra de esa familia, no capacidad total del sitio. Las cifras del artículo para Trémery corresponden a otra planta y versión. | [CD12] |
| Volkswagen Chemnitz, 2025 | Alrededor de 681.000 motores producidos/entregados, según la ficha de prensa. | Planta que también fabrica componentes y abastece otros centros. No es capacidad nominal de una línea de culatas o cigüeñales. | [CD13] |
| Porsche Zuffenhausen, 2016 | Unos 200 motores V8/día a plena utilización. | Ritmo diario condicionado; sin calendario comparable no se transforma en cifra anual. | [CD14] |

**Inferencia acotada:** 150.000 motores/año es una escala industrial plausible
para estudiar, pues hay una capacidad publicada relativamente próxima
(180.000) y otros referentes de mayor volumen. La evidencia no establece que
150.000 sea una cifra habitual, óptima o rentable, ni acredita que una nueva
configuración de culata/cigüeñal pueda alcanzarla. Tampoco demuestra demanda
para esos componentes. La comparación del volumen y la comprobación de
capacidad del caso son cuestiones diferentes.

Las áreas publicadas se mantienen con su frontera: Toyota declaró unos
300.000 m² de terreno y 42.000 m² de superficie de edificio en 2005 [CD09];
su ficha actual indica para Jelcz 300.000 m² de terreno y 51.000 m² de
superficie de edificio [CD10]. Porsche declaró un edificio de unos 10.000 m²
en dos niveles, con logística y montaje, y una parcela de 25.000 m² [CD14].
Estas cifras agregadas no dan superficie de mecanizado por componente.
No se calcula un coeficiente m²/motor ni se adopta ninguna de esas parcelas
como necesidad de nuestro caso.

### Evidencia específica de culata y cigüeñal

HELLER describe una línea para culatas de fundición de motores de 9 L de
Cummins en Rocky Mount, Estados Unidos. La ficha declara un volumen anual de
40.500 unidades y enumera nueve H 8000 DL, tres F 8000 DL, un H 8000 y un
FP 8000, además de automatización por pórtico y robot: catorce equipos
principales [CD15]. El dato se atribuye al proyecto del proveedor; no se
presenta como producción anual observada ni como referente europeo. No se
publican en ese apartado calendario, disponibilidad ni superficie completa.
El producto y la ruta difieren de una culata genérica de turismo, de modo que
no se escala proporcionalmente el número de máquinas a 150.000.

GROB documenta una instalación de culatas para motores de vehículos pesados
en Mannheim, con 27 módulos G700/G720, cinco máquinas especiales y dos líneas
de transferencia. Incluye operaciones de incorporación de asientos, guías y
otros componentes [CD16]. El artículo no aporta capacidad anual, ciclos ni
huella de la línea. El recuento muestra la importancia de definir qué
operaciones incluye el sistema, pero no determina nuestra dotación o área.

Para cigüeñales se conserva la evidencia académica de Wang et al. [CD05]:
21 operaciones y 28 máquinas, con ciclos y recursos paralelos detallados en
la tabla I del artículo. La lectura pertinente del PDF está registrada en la
campaña anterior; no se atribuye a esta campaña una nueva lectura íntegra.
Sus datos sirven para estudiar carga y paralelismo, sin transferir máquinas
o productividad de otra ruta. El folleto EMAG [CD06] aporta la huella del
cuerpo de una rectificadora concreta, excluyendo auxiliares; tampoco representa
una célula completa o el conjunto de la línea.

**Consecuencia para el dimensionado:** primero se requieren las rutas de
ambos componentes, sus ciclos y pérdidas, el número de recursos paralelos y
las envolventes de instalación de los equipos elegidos. Después se añaden,
sin duplicar áreas, automatización, carga y descarga, buffers, control,
lavado, herramientas, mantenimiento, suministros y circulación. El encaje en
una nave exige conocer su superficie útil y geometría, pilares, accesos y
restricciones. La parcela añade maniobra, accesos, aparcamiento, servicios
exteriores y reservas justificadas. Esta campaña no obtiene datos suficientes
para sustituir esos pasos por un área total validada. Las asignaciones AG-01
a AG-03 siguen siendo exploratorias y no se convierten en mínimos.

### Tres turnos y conversión a flujos de piezas

El usuario indica tres turnos. Conservando **solo para un cálculo condicional**
los 250 días/año y las 7 h/turno reservadas al recorrido del antecedente,
resultan 5.250 h/año. Para 150.000 motores/año, el ritmo equivalente sería
150.000 / 5.250 = **28,571 motores/h**, con un intervalo de
3.600 / 28,571… = **126 s/motor**. Días y horas no están confirmados para
el caso; averías, cambios, rechazos y otras pérdidas pendientes pueden reducir
la capacidad efectiva. El intervalo requerido no es el ciclo de cada máquina.

Si cada motor exige `k_culata` culatas y `k_cigüeñal` cigüeñales, los flujos
objetivo son `150.000 × k_culata` y `150.000 × k_cigüeñal` piezas/año. El
ritmo de cada familia se obtiene dividiendo su flujo por el calendario
disponible. La arquitectura y los coeficientes deben explicitarse antes de
dimensionar recursos; no se igualan automáticamente motores y piezas.
Este cálculo no modifica las entradas del libro ni sustituye los escenarios
anteriores de dos turnos.

### Qué aporta la información pública de JATO

La página oficial de **JATO Volumes** describe ventas y matriculaciones de
vehículos, con segmentación de producto y previsiones de corto plazo [CD17].
Puede apoyar contexto de mercado, pero las matriculaciones no identifican
directamente la producción de motores por fábrica ni su capacidad instalada.
En las búsquedas dirigidas no se encontró un informe público de JATO que
validase 150.000 motores/año para el alcance del caso. Esto limita el uso del
producto examinado; no prueba que JATO carezca de cualquier otro servicio.
No se accedió a informes comerciales ni se contactó con la empresa.

### Originales contrastados y extensión de lectura

Consulta de esta ampliación: **2026-10-13**. CD-09 a CD-17 son identificadores
locales de evidencia, sin incorporación a la bibliografía compilada. Se
reabrieron originales ya registrados en otros dossiers cuando permitían
comparar fecha, ámbito o tipo de magnitud.

| ID | Original y fecha editorial | Parte consultada y condición de uso |
|---|---|---|
| CD-09 | Toyota, *Toyota Holds Opening Ceremony for Engine Plant in Poland*, 2005-09-15 [CD09]. | Cuerpo y tabla «Outline of TMIP»: producto, capacidad, terreno y superficie de edificio. Capacidad histórica anunciada. |
| CD-10 | Toyota Motor Manufacturing Poland, *About us*, fecha editorial no indicada [CD10]. | Columna «Jelcz-Laskowice»: producción del año natural 2025 y superficies. La capacidad indicada en la misma ficha no se combina con esa producción para calcular utilización: faltan condiciones y periodo de vigencia comparables. |
| CD-11 | BMW Group Plant Hams Hall, página institucional, fecha editorial no indicada [CD11]. | «Facts and Figures» con datos de 2025 y «Machining»: motores y suministro de componentes. No se obtiene un factor piezas/motor del agregado de componentes. |
| CD-12 | PSA Archives, comunicado sobre el motor Turbo PureTech número 200.000, 2015-11-09 [CD12]. | Cuerpo sobre capacidades de Douvrin, Trémery y Xiangyang, y apartado de Française de Mécanique. Se separan plantas, familias, ritmo de arranque y capacidad anual. |
| CD-13 | Volkswagen Newsroom, ficha de Chemnitz, datos a diciembre de 2025 [CD13]. | «Information for the Press» y «Production»: cifras y actividad de la planta. El área agregada de planta no se usa para dimensionar mecanizado. |
| CD-14 | Porsche Newsroom, nueva planta de motores de ocho cilindros, 2016 [CD14]. | Cuerpo: plena utilización, descripción del montaje y estructura del edificio. Datos del anuncio histórico; sin equivalencia anual o espacial con nuestras líneas. |
| CD-15 | HELLER, reportaje de proyectos industriales, fecha editorial no recuperable [CD15]. | Cuerpo original, «USA – Cummins Rocky Mount Engine Plant», ficha «9-litre cylinder head»: volumen y configuración. Los valores inicialmente indexados se comprobaron en este bloque por el agente principal. La mención a 2022 en la URL no acredita por sí sola fecha de publicación. |
| CD-16 | GROB, inauguración de línea de culatas para plataformas HGV, 2017-08-30 [CD16]. | Cuerpo original sobre Mannheim: módulos, máquinas especiales, transferencias y operaciones adicionales. Fuente del integrador; sin volumen o área publicadas. |
| CD-17 | JATO, *Volumes*, fecha editorial no indicada [CD17]. | Descripción del producto y «Volumes with Nowcasting». Documentación pública de ventas/matriculaciones; sin lectura de informes comerciales. |

Las fichas Riko se excluyen del contraste cuantitativo: para la línea de cinco
centros solo se recuperó un extracto indexado; para una modernización, el
cuerpo no delimitaba suficientemente el alcance de la tasa declarada. El
artículo de Silva et al. localizado en SAGE se recuperó solo como resumen;
no se usa su objetivo simulado como producción industrial observada. Estos
hallazgos no amplían las magnitudes comprobadas del caso.

### Registro de la búsqueda delegada con Exa

La búsqueda se encargó, por petición del usuario, al subagente
`contraste_150k_luna`, modelo `gpt-6-luna`. El agente principal comprobó los
originales utilizados e integró la evidencia. Hubo **21 consultas**, todas
con `numResults = 10`: **210 resultados solicitados**, no 210 documentos
leídos. Se incluye un reintento exacto y varias reformulaciones realizadas
durante la recuperación de resultados. No hay deduplicación integral de la
campaña; las lecturas efectivas se declaran en la tabla anterior.

| N.º | Consulta exacta | `numResults` | Necesidad |
|---:|---|---:|---|
| 1 | `European engine plant annual capacity 150000 engines/year published production engine factory Europe capacity engine assembly line` | 10 | Escala industrial europea. |
| 2 | `BMW engine plant production engines per year Steyr plant annual production capacity official` | 10 | Producción de BMW. |
| 3 | `Ford Dagenham engine plant annual production engines capacity official UK` | 10 | Referente británico. |
| 4 | `cylinder head machining line cycle time machines footprint production automotive academic paper` | 10 | Operaciones y geometría de culata. |
| 5 | `crankshaft machining line cycle times machine count production academic paper Europe` | 10 | Operaciones y recursos de cigüeñal. |
| 6 | `JATO Data production (vehicle registrations) vs production official automotive intelligence` | 10 | Clase de información de JATO. |
| 7 | `European engine plant annual capacity 150000 engines/year published production engine factory Europe capacity engine assembly line` | 10 | Reintento exacto de la consulta 1. |
| 8 | `BMW engine plant production engines per year Steyr Hams Hall Chemnitz official` | 10 | Reformulación sobre BMW. |
| 9 | `European engine manufacturing plant annual production 200000 engines per day Porsche Stuttgart engine plant` | 10 | Referente Porsche. |
| 10 | `cylinder head machining line cycle time operation machines automotive paper` | 10 | Reformulación sobre culata. |
| 11 | `crankshaft machining line cycle time operations parallel machines automotive research` | 10 | Reformulación sobre cigüeñal. |
| 12 | `JATO official vehicle registrations sales volumes production data capacity` | 10 | Definición del producto JATO. |
| 13 | `site:sciencedirect.com cylinder head machining line cycle time production rate machining operations` | 10 | Artículos de mecanizado. |
| 14 | `cylinder head production line cycle time machining automotive factory research paper cycle seconds` | 10 | Estudios de líneas y ciclos. |
| 15 | `cylinder head machining line factory layout machine footprint technical case study` | 10 | Integradores y huellas. |
| 16 | `JATO registration data official production data plant output capacity` | 10 | Ventas frente a producción por planta. |
| 17 | `automotive cylinder head machining line cycle time seconds operation number machines empirical production line` | 10 | Datos explícitos de líneas de culata. |
| 18 | `"cylinder head production line" "cycle time" machining line` | 10 | Búsqueda textual de estudios. |
| 19 | `cylinder head machining line throughput 150 parts per hour Riko AvtoVAZ source` | 10 | Alcance de tasas de Riko. |
| 20 | `JATO engine production plant production capacity database output data official` | 10 | Producción de motores y aplicabilidad de JATO. |
| 21 | `HELLER 9-litre cylinder head line 40,500 units year nine H 8000 DL three F 8000 production 2022 primary article` | 10 | Localizar el bloque técnico de HELLER. |

[CD09]: https://global.toyota/en/detail/247816
[CD10]: https://www.toyotapl.com/about-us
[CD11]: https://www.bmwgroup-werke.com/hamshall/en.html
[CD12]: https://www.media.stellantis.com/em-en/psa-archive/press/psa-produces-200-000th-turbo-puretech-petrol-engine-at-the-fm
[CD13]: https://www.volkswagen-newsroom.com/en/volkswagen-sachsen-gmbh-chemnitz-plant-6882
[CD14]: https://newsroom.porsche.com/en/company/porsche-new-plant-eight-cylinder-engines-stuttgart-zuffenhausen-12689.html
[CD15]: https://www.heller.biz/magazin/en/artikel/heller-liefert-fertigungsperformance-2022/
[CD16]: https://www.grobgroup.com/en/news-media/detail/article/inauguration-of-the-new-grob-cylinder-head-machining-line-for-hgv-engine-platforms/
[CD17]: https://www.jato.com/our-solutions/volumes

## Predimensionado de componentes: 2026-10-13

La referencia anual confirmada equivale a **300.000 culatas y 300.000
cigüeñales**, con variantes exploratorias de 240.000 y 360.000 piezas de cada
familia. No se suma ambas familias para definir el ritmo de una línea ni se
supone una demanda contratada. Los escenarios nuevos no heredan las áreas,
servicios, admisibilidad ni costes de EC/AG.

### Equipos representativos y límites del dimensionado

La ruta candidata distingue mecanizado por familia, lavado y control, junto
con recepción, stocks, herramientas, mantenimiento, refrigeración, extracción,
residuos, expedición y circulación. ALFING documenta torneado, taladrado,
fresado y roscado de cigüeñales; su integración de forja, tratamientos y
montaje de accesorios no se incorpora por inferencia al caso [PC-01]. La
condición de entrada y el material de las piezas siguen por concretar.

| Referencia publicada | Magnitud verificable | Aplicación y límite |
|---|---|---|
| SERDI PROFILE [PC-02] | 2,8 × 1,4 m de cuerpo: 3,92 m²; conexión 6,3 kVA; aire a 6 bar, máximo 120 L/min. | Referencia de asientos de válvula para pequeños/medianos volúmenes. No se adopta como equipo de producción ni se convierte kVA a kW sin factor de potencia. |
| MAG SPECHT 450 DUO [PC-03] | Huella declarada: 11,2 m². | Familia configurable con aplicación a culata; no acredita la configuración concreta, sus auxiliares ni su demanda eléctrica. |
| Ecoclean EcoCflex 3M/3L [PC-04] | 7,0 × 3,2 m y 7,9 × 3,6 m: 22,4 y 28,44 m². | Lavado aplicable a componentes, hasta 500 × 400 × 300 mm y 45 kg según catálogo. Se deben comprobar pieza, útiles y servicios. |
| Mitutoyo MiSTAR 575 [PC-05] | Huella 1,49 m²; 142 W de unidad principal en la comparación del folleto. | Control en taller; el área de medida y los útiles deben corresponder a las piezas. No representa consumo ni superficie del departamento completo. |

Las huellas publicadas delimitan equipos aislados. No se suman máquinas
heterogéneas para aparentar una línea completa ni se multiplican por las 28
máquinas de CD-05. El dato de 75 kW de PC-04 corresponde a una opción de
desbarbado a alta presión, no a su conexión total. La cifra de energía del
proceso de referencia no explicita suficientemente la base temporal para
nuestro balance y se excluye. PC-05 presenta distintos alcances X según el
cambiador automático de palpadores; no se presupone compatibilidad dimensional.

| Magnitud del caso | Centro / rango vigente | Necesidad para resolverla |
|---|---|---|
| Mecanizado de cada componente | ND / ND | Ruta representativa completa, ciclos, paralelismo y envolventes instaladas. |
| Lavado, control y mantenimiento | ND / ND | Frecuencia de lavado/inspección, equipos compatibles y accesos. |
| Almacenamiento y expedición | ND / ND | Masas y geometrías, contenedores, lotes, cobertura de stock y retornos. |
| Servicios y circulación; edificio, parcela y exteriores | ND / ND | Suma disjunta de zonas, geometría de nave/parcela, muelles y maniobras. |
| Potencia activa de conexión | ND / ND | Cargas por configuración y auxiliares; simultaneidad explícita. |
| Agua, efluentes y residuos | ND / ND | Balance de refrigerantes/lavado, recirculación, purgas, materiales y destino. |
| Dotación de perfiles | ND / ND | Cobertura por turno, automatización, mantenimiento, calidad y logística. |
| Vehículos, frecuencias y maniobras | ND / ND | Embalajes, cargas, orígenes/destinos y rutas comunes. |

ND conserva una insuficiencia de evidencia; no es una estimación nula ni una
decisión de omitir la función. Se contemplan perfiles de operación/preparación,
herramientas, mantenimiento, metrología y logística sin crear un organigrama.
Los residuos candidatos comprenden virutas, finos/lodos, fluidos y baños
agotados: cantidades, clasificación y aceptación por gestores están pendientes.
No se reutilizan las cifras históricas de montaje y ensayo ni se extrae un
ratio de superficie por motor de los referentes integrados.

### Calendario recibido y vacaciones

**Decisión del usuario en este chat:** tres turnos nominales de ocho horas;
base con tres semanas de cierre en agosto y sensibilidad con agosto completo.
El año y el municipio del calendario, los festivos efectivos y las pérdidas
no se confunden con estas decisiones. El usuario propone partir de 365 días,
52 sábados, 52 domingos y 14 festivos; los cierres se deben contar mediante la
unión de fechas para no descontar una fecha más de una vez.

Como cálculo condicionado de un año de 365 días con 104 días de fin de semana,
si los **14 festivos fueran laborables y exteriores al cierre**, tres semanas
añadirían 15 días sin producción: 232 días y 5.568 horas nominales de línea.
En agosto de 2026 hay 21 días de lunes a viernes; bajo esa misma hipótesis,
el mes completo dejaría 226 días y 5.424 horas nominales. Son referencias
aritméticas, no calendarios municipales comprobados ni tiempos efectivos.
Los restantes días de vacaciones individuales pueden requerir relevos y no
se descuentan automáticamente como parada de toda la planta.

**Contraste solicitado por el usuario:** el art. 38 del Estatuto de los
Trabajadores [PC-10] fija un mínimo de **30 días naturales por persona** y
remite las fechas al acuerdo y al calendario de empresa. Esta es la referencia
legal común; no equivale a 30 días de cierre ni obliga a cerrar agosto.
La duración concreta debe respetar el convenio aplicable al centro. Como
contraste provincial, el metal de Zaragoza 2023–2026 [PC-11], art. 12,
establece 30 naturales que comprendan al menos 26 laborables, preferentemente
en verano; no se convierten aquí en 26 días de lunes a viernes. El metal de
Pontevedra 2026–2029 [PC-12], arts. 28–30, establece 24 laborales, calendario
de empresa y 24/31 de diciembre no laborables. Su jornada personal es de
1.760 horas efectivas en 2026 y 1.752 desde 2027, distintas de la apertura
de una línea con tres turnos. Ninguno proporciona un calendario común para
los seis espacios.

Se mantienen fijos los tres turnos de ocho horas y el cierre BASE de tres
semanas elegido por el usuario, con agosto completo como sensibilidad. Las
vacaciones individuales restantes, los descansos compensatorios y la jornada
convencional requieren cobertura de personal o paradas adicionales; esa
cobertura no está demostrada. El mínimo legal queda registrado, pero los
232/226 días no se fijan como resultado del convenio. El calendario definitivo
requiere año, fechas locales y distribución de relevos. La cuenta será la
unión de días sin apertura, seguida del tratamiento único de pérdidas dentro
de la ventana nominal. El calendario subsidiario de Pontevedra aprobado en
noviembre de 2025 para 2026 no se usa para cerrar esta entrada: precede al
nuevo convenio publicado en julio de 2026.

El convenio Renault 2026–2028 [PC-06], art. 16, distribuye 18 días laborables
de vacaciones en verano y otras fracciones en Navidad y calendario; para esa
cuenta excluye domingos y fiestas oficiales, por lo que no equivale a 18 días
de lunes a viernes. Stellantis Zaragoza [PC-07], arts. 39–41, establece
vacaciones anuales y colectivas mediante sus calendarios. Ambos son ejemplos
empresariales; no demuestran que todas las fábricas cierren el mes de agosto
ni proporcionan el calendario del caso. La definición de las pérdidas se
investiga a petición del usuario, antes de adoptar una disponibilidad.

### Pérdidas: tratamiento empresarial propuesto

Vorne define OEE como el producto de disponibilidad, rendimiento y calidad
[PC-08]. Permite distinguir averías/cambios, microparadas/ciclos lentos y
rechazos/retrabajos. Una hora de apertura no equivale a una hora plenamente
productiva. La base temporal debe declararse antes de usar un porcentaje y
cada pérdida se contabiliza una vez.

Para esta preparación se propone usar la ventana de apertura, excluidos ya
fines de semana, festivos y cierre colectivo, como denominador; pausas sin
relevo, cambios y mantenimiento dentro de ella se incluyen entre las pérdidas.
Así no se resta una pausa y se penaliza nuevamente mediante OEE. Una parada
fuera de esa ventana no vuelve a descontarse. El cálculo debe contrastar la
línea y su cuello de botella, sin multiplicar sin más los OEE de las máquinas.
Se trata de una convención candidata que se presentará en la revisión de
entradas; no incorpora pérdidas observadas de la planta.

PC-09 explica el origen histórico de la referencia del 85 % y la experiencia
de su proveedor alrededor del 60 %, advirtiendo que no existe un objetivo
universal. La consulta propuso explorar 60/75/85 %, con 75 % como supuesto
intermedio. **La respuesta del usuario no adopta esos porcentajes:** solicita
investigar prácticas que mantengan disponibilidad, rendimiento y calidad
equilibrados y un proceso eficiente que pueda sostenerse. Por tanto, se retira
esa propuesta de los parámetros de capacidad; los valores publicados quedan
solo como contexto. Ningún porcentaje se usa para dimensionar o admitir un
espacio.

### Prácticas para sostener disponibilidad, rendimiento y calidad

El equilibrio significa revisar conjuntamente las pérdidas y sus efectos;
no exige que los tres factores tengan el mismo porcentaje ni justifica
compensar piezas defectuosas con más velocidad. La síntesis siguiente deriva
de originales técnicos, sin describir una operación ya observada en esta
planta ni fijar objetivos numéricos universales.

| Aspecto | Práctica y evidencia | Comprobación necesaria en el caso |
|---|---|---|
| Disponibilidad | Planificar mantenimiento preventivo y, cuando haya datos útiles, por condición; ajustar la intervención al riesgo y coste. NIST AMS 100-34 [PC-13], secciones 2 y 7, relaciona estrategias menos reactivas con menos paradas y defectos en su muestra de manufactura estadounidense. | Averías por causa, tiempos de reparación, recurrencia y cumplimiento del mantenimiento; no transferir porcentajes de ahorro de esa muestra. El preventivo ocupa tiempo y se cuenta una vez. |
| Rendimiento | Preparar útiles/material fuera de la parada y separar tareas internas/externas del cambio mediante SMED [PC-15]. Revisar microparadas, ciclos lentos, alimentación y bloqueo del cuello de botella. | Ciclos con pieza y configuración definidos, duración del cambio y salida buena de la línea; no asumir que acelerar cada máquina aumenta la salida del sistema. |
| Calidad | Controlar características críticas y causas de rechazo/retrabajo. El manual NIST/SEMATECH [PC-14], apartado 6.1.6, evalúa capacidad frente a especificaciones sobre un proceso estable. | Primera pasada buena, rechazo y retrabajo por operación; estabilidad y supuestos estadísticos antes de interpretar Cp/Cpk. Conservar verificaciones críticas durante los cambios. |
| Resultado sostenido | Relacionar productividad, calidad y sostenibilidad, como propone NISTIR 8099 [PC-16], secciones 1 y 4. | Cumplimiento de demanda, producto en curso, coste y energía/agua/residuos por pieza buena, además de seguridad. Son medidas candidatas de apoyo al predimensionado, sin ampliar los diez indicadores territoriales. |

Para estimar capacidad se necesitan registros o supuestos justificados por
operación y familia: tiempo planificado, funcionamiento, ciclo ideal,
producción total y piezas buenas. Disponibilidad = funcionamiento/tiempo
planificado; rendimiento = ciclo ideal × producción total/funcionamiento;
calidad = piezas buenas/producción total. El producto OEE ayuda a explicar
pérdidas, pero se debe revisar cada factor y la salida de línea; dos productos
OEE iguales pueden ocultar problemas distintos. El ciclo ideal debe ser
alcanzable con calidad y condiciones de equipo definidas. No se multiplican
los OEE de máquinas individuales para obtener el de la línea.

La aplicación al caso empieza por clasificar las pérdidas y contrastar su
recurrencia, actuar sobre las causas dominantes y comprobar conjuntamente
salida buena, estabilidad, mantenimiento y recursos. Con esta evidencia aún
no puede fijarse un OEE de diseño ni una cantidad de equipos paralelos. Se
mantienen pendientes esos valores y el rango global de necesidades.

La investigación de pérdidas añade cuatro consultas y 40 resultados
solicitados a la campaña inicial: total delegado 19 consultas Exa, 175
resultados solicitados y 14 originales leídos. Incluye manuales Siemens y
Rockwell que muestran otras convenciones temporales, y una nueva lectura de
CD-05; no se trasladan sus parámetros a la planta. El coordinador comprobó
PC-08 y PC-09 directamente. Los restantes manuales sirven como contraste de
investigación, sin fundamentar cifras usadas en el libro.

La ampliación sobre operación sostenida y convenios eleva la investigación
delegada de componentes a **62 consultas Exa y 447 resultados solicitados**;
el informe enumera 24 originales leídos, sin equiparar resultados con fuentes
únicas verificadas. El coordinador contrastó PC-10 a PC-16 en los originales
enlazados. PC-12 reproduce el convenio publicado en BOP 128 de 8 de julio de
2026 mediante una copia de la organización sindical firmante. Los documentos
NIST y el artículo de SMED sustentan recomendaciones cualitativas; sus casos
y estimaciones no se incorporan como consumos, ahorros o rendimiento del TFG.

### Procedencia y extensión de lectura

Consulta: 2026-10-13. PC-01 a PC-05 son originales de fabricantes, con
condiciones de uso comerciales y sin licencia abierta comprobada. PC-06 y
PC-07 son originales publicados por BOE y por la empresa. Se extraen hechos
con atribución, sin reproducir planos ni contenido extenso. La investigación
delegada inicial hizo 15 consultas Exa y solicitó 135 resultados; leyó nueve
originales, incluidos dos documentos ambientales que no permiten cuantificar
las necesidades de esta frontera. El coordinador comprobó PC-01 a PC-07 en
sus originales; los contadores de búsquedas no representan documentos únicos.

[PC-01]: https://mafade.alfing.de/fileadmin/user_upload/pdf/imageprospekte/Imagebrochures_crankshafts_en.pdf
[PC-02]: https://www.serdimachines.com/uploads/6139c95b081ee/en-profile-037758-02.pdf
[PC-03]: https://ffg-ea.com/en/series/machining-centers-and-cnc-systems/cnc-system-machines/mag-specht-duo/
[PC-04]: https://ecoclean-group.es/fileadmin/pdf/ECOCLEAN/EcoCdry_EcoCflex3/EN/EcoCflex_EN_2024_06.pdf
[PC-05]: https://www.mitutoyo.com/webfoo/wp-content/uploads/MiSTAR_Series-B23213.pdf
[PC-06]: https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-17751
[PC-07]: https://www.stellantis.com/content/dam/stellantis-corporate/public-disclosures/es/saragoza/15_Convenio_Colectivo_2023-2027_VDEF_NUEVO_ART_45.pdf
[PC-08]: https://www.vorne.com/learn/tools/overall-equipment-effectiveness/
[PC-09]: https://www.oee.com/world-class-oee/
[PC-10]: https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430#a38
[PC-11]: https://www.boa.aragon.es/cgi-bin/EBOA/BRSCGI?CMD=VEROBJ&MLKOB=1309373420303
[PC-12]: https://ccoo.app/wp-content/uploads/ccoo-covenants/convenio-colectivo-industrias-del-metal-sin-convenio-propio-de-pontevedra.pdf
[PC-13]: https://nvlpubs.nist.gov/nistpubs/ams/NIST.AMS.100-34.pdf
[PC-14]: https://itl.nist.gov/div898/handbook/pmc/section1/pmc16.htm
[PC-15]: https://doi.org/10.35378/gujs.735969
[PC-16]: https://nvlpubs.nist.gov/nistpubs/ir/2015/NIST.IR.8099.pdf
