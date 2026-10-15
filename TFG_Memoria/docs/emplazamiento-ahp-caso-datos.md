# Caso hipotético de emplazamiento: datos y escenarios preliminares

## Función y condición de uso

**Caso vigente desde la revisión del 2026-10-13:** procesamiento y control de
300.000 culatas y 300.000 cigüeñales anuales, con auxiliares; sin montaje ni
ensayo del motor completo. El calendario BASE vigente es 2025, de lunes a
viernes, con tres turnos nominales de ocho horas y cierre productivo del
1 al 21 de agosto. Agosto completo queda como antecedente de sensibilidad;
no se reabre esa elección. Los recuentos municipales conservan sus condiciones
de fuente y las pérdidas siguen pendientes. El desarrollo actual sigue las
[intenciones de selección](../../docs/intenciones-emplazamiento.md) y la
[base común de necesidades](#base-común-de-necesidades-para-comparar-espacios).
Los escenarios EC/AG y los calendarios anteriores se conservan como
antecedentes; no son entradas del caso revisado.

Este registro amplía la evidencia del
[dossier europeo](emplazamiento-planta-motorizacion.md) para preparar la
comparación de parques industriales. La campaña inicial conserva el motor genérico y la
frontera de mecanizado y control de culata y cigüeñal, montaje, ensayo final y
auxiliares. Quedan fuera el mecanizado del bloque, la fundición, la pintura,
el embalaje y la fabricación de vehículos. Este documento contiene evidencia y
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

## Base común de necesidades para comparar espacios

La selección requiere un predimensionado con rangos e hipótesis explícitas,
anterior al diseño detallado de fabricación. Las operaciones ya aceptadas
permiten organizar las necesidades sin esperar a planos completos de
preformas, sobrematerial por superficie, programas CAM o ciclos detallados.
Solo se profundizará en una operación cuando pueda cambiar la admisibilidad
o la comparación entre ubicaciones. Los apartados de proceso posteriores
aportan referencias parciales; sus datos pendientes no constituyen por sí
solos condiciones previas para continuar la selección.

| Familia | Esquema general vigente |
|---|---|
| Culata | Recepción de preforma AlSi7MgCu0.5 T5 por gravedad → referencias y mecanizado del cuerpo → desbarbado → lavado individual automatizado → control, identificación y bastidor de salida. Sin instalación de asientos/guías. |
| Cigüeñal | Recepción de forjado 42CrMo4 +QT → referencias, mecanizado previo y taladros → inducción localizada y controles → rectificado y equilibrado → lavado por lotes → control, identificación y bastidor de salida. |

El control en proceso acompaña a las etapas que lo requieran. El esquema
no convierte cada etapa en una máquina ni obliga a sumar mediciones
simultáneas como estaciones sucesivas. Recepción, existencias, transferencias,
laboratorio, no conformes, herramientas, mantenimiento, residuos, instalaciones,
servicios al personal y exteriores completan las necesidades de ambas líneas.

| Necesidad para comparar | Dato mínimo que falta y límite del predimensionado |
|---|---|
| Superficie interior y parcela, A-02 | Rangos de dotación y envolvente completa de células, incluidos auxiliares y accesos; posiciones de existencias y retornables; zonas de soporte y exteriores sin duplicar. Para preformas bastan inicialmente rangos de envolvente y masa de suministro justificados. La parcela se comprobará con geometría y condiciones propias de cada espacio. |
| Electricidad, A-03 | Rango de demanda simultánea de procesos y auxiliares, distinguiendo potencia activa, aparente y consumo anual. La potencia del husillo o una conexión comercial aislada no representan la planta. |
| Agua y efluentes, A-04/A-05 | Esquema de circuitos y balances de aportación, recirculación, pérdidas, purgas y vertidos; calidad y punta requeridas. Faltan cargas térmicas y prestaciones de las configuraciones consideradas. |
| Residuos, A-05 | Rangos de entradas, retirada de material, fluidos y residuos de tratamiento, con almacenamiento y destino separados. La masa final no determina la viruta sin una hipótesis de bruto. |
| Logística y acceso, A-06/L-01 | Coberturas de inventario, lotes, circuito de retornables y vehículos compatibles; ventanas y entregas durante la parada. La frecuencia diaria ya elegida no fija estas cantidades. |
| Personas y coste, P-01/P-02/E-01 | Funciones y puestos simultáneos por turno, atención y relevos; conceptos territoriales con cantidades y precios comparables. No se deduce plantilla de la superficie ni del número de máquinas. |

Cada rango debe conservar su origen: dato publicado, cálculo o hipótesis del
caso. No se aplica un multiplicador general de superficie para suplir las
zonas ausentes. Las necesidades se estiman con una misma regla para todos
los espacios y se contrastan después con sus capacidades atribuibles.
Los requisitos críticos sin evidencia suficiente permanecen inconclusos.

### Almacenamiento: conversión disponible sin elegir todavía el stock

Los patrones finales aceptados contienen doce piezas por bastidor de base
1,2 m². Con 300.000 piezas buenas por familia y las 235–237 jornadas
nominales BASE, una cantidad igual a una jornada media de producto bueno
requiere 106–107 bastidores enteros por familia, admitiendo una última carga
parcial. Si todos ocupasen posiciones individuales en suelo, ambas familias
sumarían **254,4–256,8 m² de huella de bastidores**. El cálculo es
`2 × 1,2 × ceil(300.000 / (jornadas × 12))`; utiliza los
[recuentos BASE](../../results/emplazamiento/cadencia-objetivo.json) y los
patrones ya aceptados, sin adoptar una política de stock.

Esta conversión excluye calles, manipulación, vacíos, entradas, trabajo en
curso y no conformes. Tampoco acredita apilado ni valida los bastidores.
Una cobertura de varias jornadas se calcula sobre su cantidad total antes
de redondear. La reserva que pudiera cubrir expediciones durante la parada
requiere el calendario de entregas; no se deduce de la media productiva.

### Auxiliares: magnitudes que deben mantenerse separadas

GS1 permite identificar activos retornables mediante GRAI [RP-01]. Para el
caso se distinguirán llenos, tránsito, estancia en destino, retorno vacío e
inspección, limpieza o reparación; el número de salidas diarias no dimensiona
por sí solo el parque. La fuente respalda la identificación de activos,
sin establecer plazos de circuito o días de cobertura.

La guía de agua de EPA [RP-02] distingue reposición, evaporación, purga y
arrastre en torres de refrigeración. Su balance ayuda a separar agua circulante
y aportación exterior, sin elegir una torre para esta planta. La descripción
de fluidos de mecanizado de EPA [RP-03] recoge recirculación y gestión de su
contaminación; no aporta consumos transferibles a estas piezas. Arquitectura,
reposición, tratamiento y rechazo térmico siguen pendientes de definición.
Estas referencias técnicas no sustituyen las condiciones del suministrador
ni los requisitos españoles de vertido.

### Inventario y reserva de agosto: comparación vigente

El criterio de inventario distingue existencias de ciclo, protección frente
a interrupciones, material en proceso, reserva programada del cierre y estados
de los retornables. Toyota explica la reposición según consumo mediante el
método supermercado [RP-04]. ZF exige acordar por referencia la cobertura de
ciertos esquemas de reposición y contempla entregas conforme a planificación
durante la parada del proveedor [RP-05], §§3.2 y 5.1. Son prácticas publicadas,
no requisitos contractuales de nuestro cliente hipotético. MIT [RP-06], p. 5,
relaciona el stock de ciclo con lote/frecuencia y el de seguridad con la
variabilidad durante el plazo de reposición y el periodo de revisión.
Ninguna de esas fuentes determina días óptimos de cobertura para el caso.

El autor adopta dos hipótesis de entrega con demanda anual constante de
300.000 piezas por familia: entregas continuadas durante la parada propia,
o suspendidas del 1 al 21 de agosto. En ambas se reparte uniformemente el
objetivo anual entre las jornadas de entrega de lunes a viernes, excluidos
los festivos oficiales de Valladolid de 2025. El BOE [RP-07] fija las fiestas
nacionales/autonómicas; el Ayuntamiento [RP-08] recoge el 13 de mayo y el
8 de septiembre como locales. Esta regla es una hipótesis académica aceptada,
sin atribuir a HORSE un calendario empresarial real.

El [cálculo de reserva](../../scripts/calcular_reserva_cierre.py) utiliza las
[entradas de entrega](../../data/emplazamiento/entregas-cliente-2025.json) y
conserva su [resultado trazable](../../results/emplazamiento/reserva-cierre.json).
El 15 de agosto se excluye una sola vez; quedan catorce jornadas de entrega
dentro del cierre en la hipótesis continuada.

| Hipótesis de entregas | Jornadas/año | Piezas/jornada media por familia | Reserva de cierre, piezas enteras por familia | Bastidores de reserva por familia | Huella de reserva, ambas familias, m² |
|---|---:|---:|---:|---:|---:|
| Continuadas durante el cierre. | 249 | 1.204,82 | 16.868 | 1.406 | 3.374,4 |
| Suspendidas durante el cierre. | 235 | 1.276,60 | 0 | 0 | 0 |

Los ceros corresponden únicamente a la reserva específica para esas entregas
de agosto. No significan almacén ni inventario total nulos. En la primera
hipótesis, la reserva de planificación equivale a `14 × 300.000 / 249 =
16.867,47` piezas por familia; se redondea la cantidad física al entero superior
y los bastidores sobre el total, sin sumar techos diarios. Falta demostrar
que el programa de producción y sus pérdidas permiten formar la reserva
antes del cierre; esta cuenta no acredita esa capacidad.

El autor acepta comparar protección equivalente a una y dos reposiciones
diarias perdidas. Son contingencias del estudio, sin frecuencia estadística
ni nivel de servicio demostrado. Para el producto final, el bloque aislado
de protección ocuparía 242,4–482,4 m² en entregas continuadas, o
256,8–511,2 m² en entregas interrumpidas. Si reserva de cierre y protección
coincidieran íntegramente, la primera hipótesis exigiría 3.616,8–3.856,8 m²
de huella conjunta. Se redondea la suma de cantidades antes de asignar
posiciones; no se suman automáticamente máximos de estados que no coincidan.

Todas las superficies anteriores son huellas de bastidores finales sin
apilado, no superficies útiles de almacén ni requisitos globales A-02.
Quedan fuera ciclo ordinario, calles, manipulación, vacíos, material en proceso,
no conformes y preformas. Para estas últimas, las mismas contingencias deben
aplicarse al consumo de entrada, con rendimiento, soporte y envolvente de
suministro propios todavía pendientes; no se trasladan los doce cuerpos
finales ni su huella como si describieran el bruto. La reserva programada de
agosto tampoco se presenta como stock de seguridad estadístico.

[RP-01]: https://www.gs1.org/standards/id-keys/grai
[RP-02]: https://www.epa.gov/sites/default/files/2021-01/documents/cii-users-guide.pdf
[RP-03]: https://www.epa.gov/sites/default/files/2015-11/documents/mp-m_dd_2003.pdf
[RP-04]: https://www.toyota-global.com/company/history_of_toyota/75years/text/taking_on_the_automotive_business/chapter2/section7/item4.html
[RP-05]: https://cdn.zf-lifetec.com/uploads/Global_Logistics_Directive_2022_20250319_bd52a76bbf.pdf
[RP-06]: https://ocw.mit.edu/courses/15-763j-manufacturing-system-and-supply-chain-design-spring-2005/e1800430fdccaf618b22bd551fc00fac_summary.pdf
[RP-07]: https://www.boe.es/diario_boe/txt.php?id=BOE-A-2024-21316
[RP-08]: https://sede.valladolid.es/opencms/system/modules/gsede/elements/contenido/calendario.jsp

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
| Mitutoyo MiSTAR 575 [PC-05] | Huella 1,49 m²; la gráfica de la serie MiSTAR atribuye 276 W a la unidad principal. | Control en taller; el área de medida y los útiles deben corresponder a las piezas. No representa consumo ni superficie del departamento completo. |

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
El año natural **2025** queda confirmado por el usuario el 2026-10-13;
el municipio del calendario, los festivos efectivos y las pérdidas
siguen pendientes. El usuario propone partir de 365 días,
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
requiere fechas locales y distribución de relevos para 2025. La cuenta será la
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

## Recogida de entradas: evidencia del 2026-10-13

La nueva campaña separa las opciones de producto de los datos utilizables.
Una tipología industrial respaldada permite preparar una ruta para revisión,
pero no determina la masa, los útiles ni el tiempo de cada operación. Estas
dependencias mantienen inconcluso el predimensionado por escenario. Las lagunas
por clave están en
[`data/emplazamiento/recogida-datos-emplazamiento-lagunas.csv`](../../data/emplazamiento/recogida-datos-emplazamiento-lagunas.csv).

### Fichas de producto y rutas para revisar

La ficha de General Motors *2.0L LTG Engine Features and Specifications*,
con copyright de 2016 [RC-01], describe una culata de aluminio fundido mediante
Rotocast y un cigüeñal de acero forjado con tratamiento de los radios de acuerdo por
inducción. Se consulta como ejemplo de materiales compatibles en un mismo
motor; no se escoge ese modelo comercial ni se traslada su geometría al caso.
La extracción del original permite comprobar los apartados de culata y
conjunto giratorio, pero no aporta masa, envolvente externa o ciclos.

| Ficha | Representación candidata | Ruta y operaciones por aclarar | Datos necesarios antes de cuantificar |
|---|---|---|---|
| RC-CUL | Culata genérica de aluminio recibida como preforma fundida; salida mecanizada, lavada y controlada. Material respaldado como opción por RC-01; estado de entrada/salida propuesto, sin adopción. | Preparación de referencias y amarres; mecanizado de caras, taladros, alojamientos y pasos; desbarbado, limpieza y comprobaciones. GROB [CD16] incluye instalación de asientos/guías: su inclusión en la ruta del caso requiere revisión expresa. | Aleación, preforma y sobrematerial, envolventes XYZ y masas de entrada/salida, útiles, tolerancias/características críticas, operaciones, frecuencia de limpieza y control. |
| RC-CIG | Cigüeñal genérico de acero recibido como preforma forjada; salida mecanizada, lavada y controlada. Material respaldado como opción por RC-01; estado metalúrgico de entrada pendiente. | Torneado/fresado/taladrado, acabado de muñequillas y limpieza/control, con secuencia y configuraciones por fijar. ALFING [PC-01] incluye tratamientos en su cadena empresarial: no se presume su realización en el recinto. | Material y tratamientos recibidos, sobrematerial, envolventes y masas, puntos de amarre, operaciones/acabados, útiles, ciclos y condiciones de calidad. |

Estas rutas son fichas abiertas y no acreditan una línea completa. Los
materiales alternativos conservan pendiente una ficha equivalente; no se
promedian piezas o ciclos incompatibles para construir un rango. La consulta
de Honda localizada en una copia ajena al fabricante solo ofrece geometría
funcional de un motor concreto y no se usa para fijar dimensiones o masas.
El artículo de Wang [CD05], tabla I, sigue siendo una referencia de estructura
de ruta con condiciones propias, sin escalar sus equipos a nuestro volumen.

### Calendario y cobertura de puestos

La representación posterior del producto queda ligada a los
[STEP aportados](../../data/cad/README.md): el usuario confirma que representan
las piezas finales y que se estudian solo los cuerpos «Culata» y cigüeñal.
Las fichas genéricas anteriores conservan su función de propuestas de material
y ruta, sin sustituir esas geometrías. La recepción de preformas de proveedores
no incluye fundición o forja dentro de la planta.

La resolución BOE-A-2025-21667 [RC-02], fundamento cuarto y anexo, permite
investigar el calendario nacional/autonómico de **2026** y exige completar las
fiestas locales publicadas. Su consulta no adoptó el año durante la campaña
inicial; la confirmación posterior de 2025 se registra abajo. Los seis espacios
requieren
comprobar Magaz de Pisuerga, Miranda de Ebro, Teruel, Zaragoza y Vigo, y
atribuir LE-3.6 al municipio pertinente dentro de Salvaterra–As Neves antes de
aplicar sus fiestas locales. No se confunde la ubicación de la oficina del
anunciante GTI en Cuarte de Huerva con la de la nave de PLAZA.

En la campaña inicial se prepararon tres semanas completas de lunes a
domingo dentro de agosto. Son intervalos para revisar, sin adopción del año ni
de las fechas y sin descontar todavía fiestas locales o autonómicas:

| Año candidato | Tres semanas propuestas | Lunes–viernes del intervalo | Lunes–viernes de agosto completo |
|---|---|---:|---:|
| 2026 | 3–23 de agosto | 15 | 21 |
| 2027 | 2–22 de agosto | 15 | 22 |

La cuenta de fechas se conserva en el
[código de comprobación de esta campaña](../../results/emplazamiento/2026-10-13-recogida-datos/verificar_adquisicion.py).
Estos recuentos son brutos: no fijan días anuales, horas disponibles ni
cobertura. La resolución RC-02 respalda únicamente 2026; un calendario de
2027 necesita sus propios originales nacional/autonómicos y locales.

Los convenios de empresa ya consultados no son aplicables por analogía a esta
planta hipotética. Para proponer cobertura se deben relacionar jornada personal,
descansos, pausas, vacaciones y ausencias con los puestos que han de permanecer
atendidos por turno. Sin perfiles, automatización y tiempos de atención, no se
puede calcular una plantilla de relevo ni horas efectivas de producción.
Continúan pendientes la unión de fechas sin apertura y las pérdidas dentro de
esa ventana; no se adoptan 232/226 días ni un OEE numérico.

### Año 2025 confirmado y contraste de la parada estival

El usuario confirma el **año natural 2025**, del 1 de enero al 31 de diciembre,
en respuesta a la propuesta de REC-02, y solicita investigar la práctica de
vacaciones antes de elegir su organización. La referencia monetaria sigue
siendo euros constantes de 2026. Los intervalos 2026/2027 de la campaña inicial
quedan como antecedentes sin adopción.

La resolución BOE-A-2024-21316 [RC-03], publicada el 2024-10-18, proporciona
el calendario nacional/autonómico de 2025 y exige completarlo con las fiestas
locales. El año confirmado no acredita las fechas municipales ni la cobertura
de los tres turnos.

Para distinguir vacaciones personales y parada productiva se consultan dos
referentes españoles de propulsión y componentes. Son ejemplos documentados,
no una muestra representativa que permita medir qué porcentaje del sector
adopta cada organización.

| Referente y original | Práctica documentada | Límite de transferencia |
|---|---|---|
| HORSE Powertrain Spain, convenio publicado el 2026-08-04, efectos 2025–2026 [RC-04]. | Arts. 13.4 y 15.A: vacaciones normalmente colectivas, con excepciones por grupos, turnos o líneas; vigilancia, mantenimiento y otros servicios tienen calendarios diferenciados. Distribuye 18 días laborables preferentemente en verano, contando sábados y excluyendo domingos y fiestas oficiales. | La publicación posterior a 2025 aporta una regla con efectos retroactivos, no el calendario observado de ese año. Sus 18 días no equivalen a 18 días de lunes a viernes ni a tres semanas naturales. |
| CIE Galfor, convenio 2025–2028 publicado en el BOP de Ourense del 2026-01-07 [RC-05]. | Art. 5, pp. 6–7: periodo de 30 días naturales consecutivos en agosto, también posible en julio con preaviso. Describe expresamente la parada de producción durante vacaciones para realizar mantenimiento; gran parte de ese personal disfruta sus vacaciones fuera del periodo general. | Referente de forja con mecanizado y montaje posibles según su ficha institucional [RC-06]. Se contrasta la organización del trabajo, sin incorporar forja al caso ni trasladar sus jornadas, costes o dotación. |

**Decisión posterior del usuario:** parada colectiva de producción de culatas
y cigüeñales del **1 al 21 de agosto de 2025**, ambos incluidos, manteniendo
mantenimiento y servicios necesarios. La organización tiene respaldo en los
referentes; las tres semanas proceden del caso acordado y el día 1 de la
preferencia del usuario. No se presentan como fecha o duración universales.
Las vacaciones del personal que atienda esos servicios se distribuirían fuera
del cierre, con cobertura aún por dimensionar. Agosto completo permanece
como sensibilidad. El usuario la acepta mediante «Vale me parece bien
continuemos hasta el final con las cuestiones que faltan»; la política queda
elegida, sin presumir resuelta su dotación.

La ventana propuesta contiene 15 fechas de lunes a viernes antes de descontar
festivos; el 15 de agosto ya está incluido y no debe restarse dos veces.
El mantenimiento efectuado durante la parada tampoco se vuelve a descontar
de la ventana de producción como pérdida interna. Continúan sin fijarse días
anuales, horas productivas ni factores de OEE.

### Contraste independiente de equipos y límites

La página impresa **5** de PC-05 compara la unidad principal CRT-AV574,
de 142 W, con la serie MiSTAR, de **276 W**. Los 640 W del compresor y
1.000 W de climatización pertenecen a la configuración de referencia de esa
comparación. El folleto termina con impresión de noviembre de 2024. El revisor
comprobó texto y gráfica; el coordinador revisó la página renderizada y corrigió
la atribución previa de 142 W a MiSTAR. Se mantiene la huella de 1,49 m² de
MiSTAR 575. Ninguna de estas cifras es el balance del departamento de control.

El contraste mantiene separados los kVA de SERDI, la opción de alta presión
de EcoCflex y las huellas de cuerpos aislados. No hay un inventario instalado
coherente que permita integrar áreas, potencia activa/simultaneidad, agua,
efluentes, residuos y perfiles. Se requieren también contenedores y tara,
unidades por soporte, retornos, stocks y nodos comunes para convertir flujos
de piezas en viajes; las fuentes examinadas no cierran esas magnitudes.

### Procedencia de la ampliación

| Fuente | Lectura y fecha | Suficiencia |
|---|---|---|
| RC-01, General Motors, ficha técnica LTG, ©2016, original conservado en expediente público de NHTSA [RC-01]. | Apartados del conjunto giratorio y culata, especificaciones y pie; extracción Exa del PDF comprobada por el coordinador el 2026-10-13. La descarga directa del revisor respondió 403. | Materiales ilustrativos; sin dimensiones/masa/ciclos del caso. El contraste independiente de esta nueva ficha no quedó completado. |
| RC-02, Resolución de 17 de octubre de 2025; BOE de 28 de octubre, pp. 140540–140544 [RC-02]. | Fundamento cuarto y anexo 2026; contraste directo del revisor. | Fuente nacional/autonómica condicionada a elección de año y fiestas locales. No cierra cobertura ni calendario de planta. |
| PC-05, Mitutoyo, *MiSTAR Series*, B23213, impresión noviembre de 2024 [PC-05]. | Página 5, gráfica de potencia, y página 10, comparación de huellas/rangos; PDF, texto y revisión visual independientes. | Corrige la asignación de potencia y el localizador previo de huella, sin transferir el consumo comparativo al área completa. |

La búsqueda técnica inicial realizó ocho consultas Exa y solicitó 65
resultados entre descubrimiento y contraste. Se reutilizaron CD-05/CD-15/CD-16
y PC-01–07/10–12 antes de preparar las fichas. Los resultados solicitados no
representan originales únicos leídos. Las ampliaciones posteriores de los
apoyos no terminaron y no se presentan como evidencia adquirida.

[RC-01]: https://downloads.regulations.gov/NHTSA-2023-0022-0039/attachment_4.pdf
[RC-02]: https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-21667
[RC-03]: https://www.boe.es/diario_boe/txt.php?id=BOE-A-2024-21316
[RC-04]: https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-16990
[RC-05]: https://bop.depourense.es/portalapi/api/boletin/descargar/87555/idioma/es
[RC-06]: https://www.cie-india.com/forg-spain-2.html

## CAD de referencia y contraste de materiales BMW/Toyota

El usuario identifica `data/cad/` como referencia exacta y confirma que los
STEP representan piezas finales: el procesamiento del caso se refiere al
cuerpo de la culata y al cigüeñal. El conjunto de culata también contiene
tapa, colector, junta, válvulas, platillos, muelles y levas; no se suman sus
geometrías o masas al cuerpo «Culata» ni se incorporan como nuevas familias
de fabricación. Sus unidades geométricas declaradas son milímetros.

| Archivo | Exportación y huella SHA-256 | Lectura y límite |
|---|---|---|
| [Culata.step](../../data/cad/Culata.step) | 2026-09-29T13:42:10+02:00; `c8c8e7d12add3f6806c8c93382f3358a73144ba7e21205482dfe0321d89757c0`. | AP214, exportador Autodesk; nueve tipos de producto bajo el conjunto raíz. Declara atributos «Acero» y densidad 7.850 kg/m³, sin validación metalúrgica. No se aplica ese atributo como decisión de material de la culata. |
| [Ciguenal.step](../../data/cad/Ciguenal.step) | 2026-09-29T13:20:46+02:00; `2bb67adc1265fb585e02bb4009f5fc1c2188bff1022a589fa2304e6762b8b2b1`. | Un sólido; representación de material #2961 «Acero» y densidad #2956 de 7.850 kg/m³. El estilo «Acero - Satinado» es visual: no acredita grado, tratamiento ni rugosidad funcional. |

La geometría proporcionada evita buscar otra pieza o motor comercial. Tras
la lectura inicial de metadatos se incorpora un lector BREP opcional,
`cadquery-ocp-novtk` 8.0.1.0.0, mediante uv. El
[medidor por nombre de producto](../../scripts/medir_cad_emplazamiento.py)
importa un único sólido, normaliza a milímetros y mide las superficies,
sin usar extremos de puntos STEP. Conserva las huellas de ambos originales.

| Cuerpo final seleccionado | Envolvente XYZ alineada a los ejes importados, mm | Comprobación estándar / exacta | Evidencia |
|---|---:|---|---|
| Culata | 566,90 × 270,00 × 80,56 | No conforme / no conforme. | [Medición](../../data/cad/envolventes-productos.json). |
| Ciguenal v1 | 726,70 × 152,00 × 160,00 | Conforme / no conforme. | [Medición](../../data/cad/envolventes-productos.json). |

Son envolventes del cuerpo acabado en su definición importada, no del bruto,
utillaje, embalaje ni una orientación óptima. La comprobación estándar de la
culata localiza dos caras cónicas, índices 755 y 762 del recorrido, con
contorno 2D no cerrado; el shell no presenta fallo de cierre u orientación.
No se concluye que exista una abertura física de tamaño conocido. El
[diagnóstico geométrico](../../results/emplazamiento/componentes/volumen-cad-diagnostico-revisado.json)
conserva las comprobaciones estándar y exacta. El modo exacto adicional del kernel falla
también en el cigüeñal; se registra separado del resultado estándar y no se
interpreta como una certificación funcional. Los volúmenes integrados se
conservan solo como diagnóstico: `volumen_mm3` y `masa_kg` permanecen vacíos.
No se reparan ni sustituyen los STEP. Bruto, sobrematerial, datums, sujeciones
y tolerancias de fabricación siguen sin especificar.

### Estimación nominal de masa del cigüeñal

El contraste adicional del 2026-10-15 conserva esos resultados históricos y
el fallo de comprobación exacta. Para el predimensionado se estudia por
separado la estabilidad del volumen, con
[código](../../results/emplazamiento/componentes/diagnosticar_volumen_cad.py)
y [diagnóstico](../../results/emplazamiento/componentes/volumen-cad-diagnostico-revisado.json).
El cigüeñal presenta un sólido con shell cerrado/orientado y clasificación
exterior del punto infinito. La integración adaptativa da 3.549.812,53 mm³.

Tres mallas cubren todas sus caras y pasan la auditoría numérica de bordes,
sin bordes abiertos o incoherentes a cuantización de 0,00001 mm. La suma
explícita de tetraedros, sin sustituir caras ausentes por integración
geométrica, difiere de la integración analítica en −0,0672 %, −0,0284 % y
−0,00764 %, con deflexiones lineales 0,4/0,15/0,05 mm y angulares
0,15/0,10/0,05 rad. Son métodos distintos sobre la misma importación OCP;
su acuerdo aporta evidencia de estabilidad, no una cota rigurosa del error.

Se adopta para esta estimación la densidad **típica de 7.800 kg/m³** de la
ficha 42CrMo4 de Ovako [RC-22], p. 2, revisada el 2026-02-03 y reconsultada
el 2026-10-15. La [derivación reproducible](../../results/emplazamiento/componentes/derivar_masa_ciguenal.py)
calcula `m = V_mm3 × rho_kg/m3 / 10^9`: **unos 27,7 kg por cuerpo final**.
El [resultado](../../results/emplazamiento/componentes/masa-ciguenal-nominal-revisada.json)
registra volumen, densidad, fuentes, huellas y condición de hipótesis nominal.
No es masa de preforma ni carga máxima; no valida por sí sola un bastidor,
robot o amarre. La densidad típica tampoco caracteriza la tolerancia de un lote.
Los campos históricos utilizables y el libro permanecen intactos.

Para la culata se adopta el volumen de Fusion registrado a continuación.
Su masa continúa sin estimación adoptada. Los nuevos resultados conservan
las huellas físicas Windows y
demuestran en memoria la equivalencia CRLF→LF con los STEP históricos,
sin modificar los archivos originales.

### Volumen de culata en Fusion

El usuario abre Fusion y pide comprobar sus herramientas. El servicio
responde; se importa el STEP a un documento nuevo sin guardar, dejando
intacto el documento previo. El [script de importación](../../results/emplazamiento/componentes/fusion_importar_culata.py)
comprueba la huella antes y después. La
[lectura posterior](../../results/emplazamiento/componentes/fusion_leer_volumen_culata.py)
es de solo lectura y selecciona exactamente el componente «Culata», con
un cuerpo sólido y 785 caras, sin sumar el ensamblaje ni usar su masa
asociada al material original «Acero».

Se adopta **5.338,60812 cm³**, calculado por Fusion 2705.1.30 con precisión
VeryHigh. La lectura y el inventario se conservan
en la [evidencia nativa](../../results/emplazamiento/componentes/culata-volumen-fusion.json).
La API describe VeryHigh como precisión de cálculo de ±0,01 %; no es una
cota de error de la geometría importada ni de masa.

### Masa preliminar de culata

El usuario acepta el 2026-10-15 una aproximación de masa para predimensionado
con la densidad de referencia de Raffmetal [RC-31]: **2.660 kg/m³**, publicada
para EN AB/AC-45500, AlSi7Cu0,5Mg. La ficha califica sus propiedades físicas
como aproximadas; no acredita la identidad exacta del grado BMW ni la
condición T5 elegida. Su uso se limita a esta estimación preliminar, sin
cambiar material o condición de suministro.

El [cálculo](../../results/emplazamiento/componentes/derivar_masa_culata.py)
multiplica el volumen de Fusion en mm³ por la densidad en kg/m³ y divide
entre 10⁹. El [resultado](../../results/emplazamiento/componentes/masa-culata-nominal.json)
es **14,20 kg por cuerpo final**, que equivale a unas **4.260 t/año** para
300.000 piezas buenas. La masa de preforma, los rechazos, los embalajes y
las cargas máximas requieren datos propios.

[RC-31]: https://www.raffmetal.com/wp-content/uploads/sites/4/EN-45500-AlSi7Cu05Mg-1.pdf

Las cotas permiten un cribado limitado: el PM2 citado admite longitud de
pieza hasta 500 mm y no cubre los 726,70 mm del cigüeñal. La caja de pieza
500 × 400 × 300 mm de EcoCflex tiene diagonal 707,11 mm, menor que esa
extensión: tampoco puede alojarlo mediante rotación. Esto descarta esas
configuraciones para ese cuerpo, sin seleccionar otra máquina ni decidir
admisibilidad de los inmuebles. La culata requiere comprobar orientación,
amarre y superficies accesibles; comparar solo tres longitudes no acredita
su procesabilidad.

**Materiales solicitados:** el usuario pide referencias actuales de BMW y
Toyota. La atribución se mantiene por componente y fuente:

| Original y localizador | Evidencia utilizable | Límite |
|---|---|---|
| Toyota Motor Manufacturing UK, *Deeside Engine Plant* [RC-07], apartados de fundición y mecanizado, página con producción de 2025. | Lingotes de aluminio se funden e inyectan para fabricar culatas y bloques; después pasan al mecanizado de precisión. Respalda la clase de culata de aluminio fundida. | No publica grado de aleación ni material del cigüeñal. Los 44 s de montaje del motor y el agregado de seis líneas no son ciclos o recursos transferibles al cuerpo de culata. |
| BMW M, *M3 and M4: Engine Details* [RC-08], 2021-02-04, respuestas sobre cigüeñal y procesos. | El S58 utiliza cigüeñal forjado; distingue las piezas internas forjadas de culata y bloque obtenidos por fundición. | No da aleación de culata ni demuestra que toda la gama BMW/Toyota tenga idénticos materiales. Su masa de cigüeñal no se asigna al STEP. |
| BMW Group Technical Training, *S58 Engine* [RC-09], estado de información febrero de 2019; §4.2.1, página impresa 23, copia del original OEM alojada por tercero. | Identifica acero 42CrMoS4Mod y nitrocarburizado gaseoso en aquella variante S58. Permite respaldar la clase de acero para el ejemplo BMW. | La especificación y tratamiento son de esa variante y fecha. No se adoptan como grado/tratamiento del CAD ni como operación dentro del recinto. |
| BMW Group, *The new 2025 BMW M4 CS* [RC-19], comunicado fechado 7 mayo 2024, portal 8 mayo; apartado del motor de seis cilindros. | Identifica el S58 y su cigüeñal forjado en el modelo 2025. Actualiza el respaldo del proceso de forja más allá del artículo de 2021. | No publica grado ni tratamiento. El núcleo de culata impreso 3D no equivale a fabricar el cuerpo metálico por impresión. |

**Material decidido para el cigüeñal:** el usuario elige explícitamente
acero forjado para dejar resuelta esa clase y mantener coherencia con la
pieza CAD. No selecciona grado, tratamiento o densidad de cálculo.
**Material decidido para la culata:** el usuario acepta aleación de aluminio
fundida para el cuerpo, conservando el atributo «Acero» del STEP como
metadato original. Las dos clases se eligieron inicialmente sin grado concreto;
las decisiones posteriores de 42CrMo4 +QT y AlSi7MgCu0.5 T5 se registran en
los apartados siguientes. La selección se mantiene separada
de los atributos de los STEP. No se afirma que la fuente
Toyota confirme acero forjado para su cigüeñal; el material de ese componente
no quedó documentado en los originales públicos examinados.

La delimitación de operaciones queda aceptada por el usuario: para culata,
solo el cuerpo, sin instalar válvulas, levas, tapa ni colector; para cigüeñal,
mecanizado, rectificado, equilibrado, lavado y control. Los tratamientos
térmicos y el rolado quedaron inicialmente por justificar antes de atribuirlos
al proveedor o a la planta. Esa aceptación inicial no especificaba grado,
tolerancias ni ciclos.
El 2026-10-15 el usuario concreta que tampoco se instalan asientos o guías:
se mecanizan sus alojamientos y se entrega el cuerpo lavado y controlado;
la instalación de esos elementos pertenece a una etapa posterior externa.

Las rutas revisables dentro de esa delimitación son: para culata, recepción de preforma, referencias y
amarres, mecanizado de caras/alojamientos/taladros, desbarbado, lavado y control;
para cigüeñal, recepción de preforma, centrado, torneado/fresado, taladrado de
aceite, rectificado, equilibrado, desbarbado, lavado y control. La instalación
de asientos/guías queda fuera de la planta por decisión explícita. Los
tratamientos superficiales del cigüeñal se concretan mediante la elección
posterior de inducción localizada dentro de la planta, descrita abajo.
Nitrocarburizado y rolado no forman parte del BASE elegido.

[RC-07]: https://www.toyotauk.com/deeside/
[RC-08]: https://www.bmw-m.com/en/topics/magazine-article-pool/bmw-m3-m4-motordetails.html
[RC-09]: https://www.billswebspace.com/ST1926%20S58%20Engine.pdf
[RC-19]: https://www.press.bmwgroup.com/usa/article/detail/T0441789EN_US/the-new-2025-bmw-m4-cs?language=en_US

### Condición del bruto y tratamientos de superficies

El contraste de ruta distingue el acondicionamiento metalúrgico del forjado
y las operaciones que afectan a superficies ya mecanizadas. ALFING [PC-01],
apartado de proceso general, separa tratamiento del bruto, mecanizado previo
e intermedio, tratamiento superficial y acabado. Su cadena empresarial
permite justificar esa distinción; no selecciona una combinación para el
CAD ni transfiere la secuencia de cigüeñales grandes a nuestra pieza.

BMW documenta nitrocarburizado gaseoso para una variante S58 de 2019
[RC-09]. El documento Toyota *ENGINE – 1KD-FTV AND 2KD-FTV ENGINES*,
§8, p. EG-119 [RC-20], describe radios de muñones y apoyos terminados por
rolado. Es un original técnico alojado por tercero, sin fecha editorial
recuperada; acredita esa variante, sin demostrar una práctica actual
universal o el orden relativo al rectificado. No se combinan automáticamente
ambas operaciones en la ruta del caso.

La compra de un forjado con material y condición de entrega especificados
no garantiza que estén realizados todos los tratamientos finales. Tampoco
puede darse por conservada una capa tratada si el mecanizado posterior la
elimina. El grado nominal del cigüeñal ya está fijado en 42CrMo4 +QT,
según la decisión registrada a continuación. El 2026-10-15 el usuario adopta
inducción localizada dentro de la planta, después del mecanizado previo y
antes del rectificado final, con controles. Es una hipótesis de proceso
respaldada por la aptitud del 42CrMo4 [RC-22] y el tratamiento de cigüeñales
automotrices descrito por ALFING [PC-01], pp. impresas 36–37. No se deduce
como exigencia funcional del STEP ni práctica universal BMW/Toyota.

La ruta BASE incorpora la célula de inducción y temple localizado, inspección
de dureza/capa, fisuras y deformación, y acabado posterior. Se especificarán
zonas, profundidad residual tras rectificado, receta de temple, refrigeración
y revenido posterior si procede. No se suma un horno genérico ni se adoptan
tiempos, durezas o potencias sin esa definición. Nitrocarburizado y rolado
quedan excluidos del BASE, sin afirmar que sean técnicamente innecesarios
para cualquier motor. La célula y sus auxiliares deberán incluirse en las
necesidades de REC-05; aún no tienen cantidad o consumo determinados.

Para culata, GROB [CD16] acredita montaje de asientos/guías en la línea
Daimler Mannheim de 2017. El caso adopta otra frontera: el usuario deja
esa instalación fuera de la planta y mantiene solo el mecanizado del cuerpo.
Se conserva también la exclusión de válvulas, levas, tapa y colector.

[RC-20]: https://www.jdmfsm.info/Auto/Japan/Toyota/Hilux%20Surf/Service%20Manual%20HTML/ncf/pdf/m_eg_0116.pdf

### Grado de acero BASE y condición de entrada

El usuario adopta **42CrMo4 (1.7225), forjado y recibido en condición +QT**,
templado y revenido por el proveedor antes del mecanizado, como hipótesis
nominal del caso BASE. La ficha original AUSA [RC-21] publica esa condición
de suministro, maquinabilidad en estado bonificado y cigüeñales entre sus
aplicaciones comunes. La ficha Ovako [RC-22], revisada el 2026-02-03,
documenta forja en caliente, bonificado y aptitud para endurecimiento por
inducción de su material. El coordinador lee ambas fichas el 2026-10-13;
AUSA no muestra fecha editorial.

La combinación constituye una propuesta industrial trazable para el estudio,
no una validación de resistencia/fatiga del cigüeñal CAD. Las fichas se
refieren a productos siderúrgicos y no certifican esa preforma concreta.
No se copia una propiedad de barra según su diámetro como si describiera
la sección del forjado, ni se prescribe inducción por la sola aptitud del
acero. +QT del bruto tampoco resuelve el acabado superficial o el rolado.

No se considera equivalente al 42CrMoS4Mod del BMW S58, cuya composición
modificada no consta en RC-09. Se conserva el metadato STEP sin alterarlo.
La respuesta explícita fija el grado nominal y condición de entrada;
no introduce otra sensibilidad ni sustituye los siete escenarios existentes.
Quedan por justificar zonas funcionales, tratamientos superficiales,
tolerancias, sobrematerial y parámetros de operación. La condición +QT
corresponde al proveedor del bruto; no se suma un horno para realizarla
en nuestra planta.

[RC-21]: https://www.ausasteel.com/fichas/Alloyed-Steel-42CrMo4-QUENCHED-TEMPERED-AUSA.pdf
[RC-22]: https://steelnavigator.ovako.com/steel-grades/42crmo4/pdf?variantIDs=50

### Aleación de culata BASE y condición de entrada

El usuario adopta **AlSi7MgCu0.5 T5, fundida por gravedad**, recibida del proveedor
en esa condición antes de mecanizar, como hipótesis nominal BASE. BMW Group
Technical Training, *B58TU Engine*, estado de información julio de 2018,
§2.1.1, p. impresa 5 [RC-23], identifica esa combinación en la culata del
B58TU y describe el molde de acero y arena. El original OEM está alojado
en una copia de Bimmerpost; el coordinador lee portada y apartado el
2026-10-13. Toyota Deeside RC-07 mantiene el respaldo de la clase de
aluminio fundido, sin revelar grado o condición térmica.

La fuente BMW no acredita la aleación vigente de toda la gama BMW/Toyota
en 2026. Se utiliza como referencia industrial identificable, conservando
el cuerpo CAD y sin seleccionar un motor comercial. La condición T5 a
la recepción es la frontera de suministro elegida para nuestro caso,
no un contrato encontrado ni un dato del STEP. Fundición y preparación
de esa condición permanecen en el proveedor, sin añadir hornos a
la planta de mecanizado.

La aceptación explícita del 2026-10-15 cierra la consulta de grado y condición
de entrada de la culata. No se fija T6 por defecto, una equivalencia
normalizada, densidad, resistencia o ciclo térmico a partir de la notación.
Las propiedades de la preforma y las zonas funcionales/tolerancias siguen
por definir. La referencia tampoco incorpora colector, válvulas o levas
ni transfiere la geometría del B58TU a la pieza del caso.

[RC-23]: https://f30.bimmerpost.com/forums/attachment.php?attachmentid=2120404&d=1565745080

## Calendarios municipales calculados de 2025

La [entrada versionada](../../data/emplazamiento/calendario-2025.json) reúne
los festivos nacionales/autonómicos de RC-03, las fechas municipales y sus
estados de verificación. El
[cálculo](../../scripts/calcular_calendario_emplazamiento.py) resta la unión
de fines de semana, festivos y cierre: 2025 tiene 261 días de lunes a viernes;
el cierre BASE ocupa 15 y agosto completo, 21. El 15 de agosto se descuenta
una sola vez. El festivo de Magaz del 7 de agosto y el de As Neves del 5 de
agosto también están absorbidos por el cierre.

| Espacio y municipio | Fiestas locales consideradas | BASE: días / horas nominales | Agosto completo: días / horas nominales | Estado |
|---|---|---:|---:|---|
| ESP-CYL-01, Magaz de Pisuerga | 7 agosto; 8 septiembre [RC-10]. | 236 / 5.664 | 230 / 5.520 | Resolución laboral leída. |
| ESP-CYL-02, Miranda de Ebro | 9 junio; 12 septiembre [RC-11], [RC-12]. | 235 / 5.640 | 229 / 5.496 | Provisional: falta resolución laboral de junio de 2025; el aviso de fiestas no la sustituye. |
| ESP-ARA-01, Teruel | 22 abril; 14 julio [RC-13]. | 235 / 5.640 | 229 / 5.496 | Resolución laboral, anexo, p. 33073. |
| ESP-ARA-02, Zaragoza | 29 enero; 5 marzo [RC-14]. | 235 / 5.640 | 229 / 5.496 | Propuesta plenaria de 25 julio 2024; acto laboral final de 2025 no recuperado. |
| ESP-GAL-01, LE-3.6 si Salvaterra de Miño | 13 mayo; 9 junio [RC-15], anexo IV, fila 50. | 236 / 5.664 | 230 / 5.520 | Fechas oficiales; atribución municipal de la parcela pendiente. |
| ESP-GAL-01, LE-3.6 si As Neves | 29 julio; 5 agosto [RC-15], anexo IV, fila 34. | 237 / 5.688 | 231 / 5.544 | Fechas oficiales; atribución municipal de la parcela pendiente. |
| ESP-GAL-02, Vigo | 4 marzo; 28 marzo [RC-15], anexo IV, fila 57. | 236 / 5.664 | 230 / 5.520 | Resolución laboral leída. |

La [entrada de calendario](../../data/emplazamiento/calendario-2025.json) y el
[programa](../../scripts/calcular_calendario_emplazamiento.py) permiten obtener
las fechas excluidas. Los [objetivos BASE](../../results/emplazamiento/cadencia-objetivo.json)
conservan las jornadas y horas nominales por atribución municipal; el detalle
de resultados anteriores se consulta en Git. A 300.000 piezas por familia,
BASE exige 52,74–53,19 piezas buenas
por hora nominal según el calendario considerado; son objetivos de salida,
sin acreditar ciclo, recursos o pérdidas. Agosto completo resta seis jornadas
y 144 horas nominales a cada variante. LE-3.6 tiene dos calendarios posibles,
con una jornada de diferencia: unir los festivos de ambos municipios no
representaría el calendario real de la parcela.

La etiqueta auxiliar `AGOSTO_COMPLETO` corresponde a la sensibilidad
`CAL_AGOSTO` del libro; no añade un octavo escenario ni hereda datos de BASE.

**Cobertura aceptada:** pausas escalonadas y relevos en los puestos que deban
permanecer atendidos durante los tres turnos de ocho horas. No se resta
automáticamente una hora por turno. Jornada personal, descansos y plantilla
se calcularán según actividad, convenio aplicable y tiempos de atención. El
art. 34.4 del Estatuto [RC-16] exige al menos 15 minutos para jornada
continuada superior a seis horas; su cómputo como trabajo efectivo depende
del convenio o contrato. La apertura nominal de una línea no equivale a
jornada individual ni a tiempo productivo. La política queda adoptada, no
la dotación de relevos.

`Parametros.dias_anuales` y `horas_productivas_turno` siguen vacíos: el contrato actual
contiene un calendario global, mientras estas observaciones son municipales
y condicionales. Se incorporan como hechos de soporte, sin atribuir un valor
global al caso ni cambiar el contrato de cálculo. El rango no se usa como
OEE o disponibilidad demostrada.

[RC-10]: https://www.diputaciondepalencia.es/system/files/bop/2024/20241218-bop-152-Ordinario.pdf
[RC-11]: https://www.mirandadeebro.es/restricciones-y-regulacion-trafico-y-autobus-urbano-fiestas-de-san-juan-del-monte-2025/
[RC-12]: https://www.mirandadeebro.es/las-piscinas-de-verano-comienzan-a-cerrarse-de-manera-progresiva/
[RC-13]: https://www.boa.aragon.es/cgi-bin/EBOA/BRSCGI?CMD=VEROBJ&MLKOB=1360631970707
[RC-14]: https://www.zaragoza.es/sede/portal/transparencia/servicio/fehaciente/113364
[RC-15]: https://www.xunta.gal/dog/Publicados/2024/20241114/AnuncioG0767-071124-0001_es.html
[RC-16]: https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430#a34

## Red y embalaje preparados para revisión

La investigación de REC-04 distingue actividad, producto y compra externa.
CIE Galfor, Ourense, acredita forja en caliente y tratamiento de aceros,
pero la atribución de cigüeñales se obtuvo a nivel de grupo, sin asignación
directa a esa planta [RL-01], [RL-02]. Fagor Ederlan acredita fundición de
aluminio automotriz en sus centros vascos, con bloques y carcasas en el
alcance examinado; no quedó documentada allí la culata [RL-03]. Toyota
Deeside respalda culatas de aluminio, pero es producción cautiva, sin oferta
externa de preformas acreditada [RC-07]. Ninguno acredita suministro
compatible para los STEP, capacidad libre o contrato.

HORSE Valladolid [RL-04] y BMW Steyr [RL-05] son destinos geográficos
hipotéticos español y europeo para revisar. Su fabricación de motores no
demuestra compra de estas piezas ni demanda del caso. Steyr declara además
fabricación propia de culatas y cigüeñales. El usuario adopta esos destinos
y las zonas de suministro en Ourense/País Vasco como **red geográfica
hipotética común** para comparar los seis espacios, con Valladolid en BASE
y Steyr en la sensibilidad europea. No acredita proveedores o clientes
compatibles, contratos o demanda real. Puntos precisos, reparto, embalajes,
lotes y retornos siguen por definir; todavía no se calculan viajes o costes
a partir de los nombres.

| Embalaje examinado | Resultado | Impedimento para cuantificar |
|---|---|---|
| Cowin, rack de cuatro motores, SKU 287075 [RL-06]. | Exterior 2.246 × 1.680 × 1.072 mm; tara 355 kg en texto y 385 kg en tabla. | Contradicción de 30 kg; capacidad vacía y cotas interiores ausentes. Motores completos, no piezas sueltas. |
| Morrison, rack de seis motores I4 [RL-07]. | Diseño retornable para contenedor marítimo. | Sin cotas, tara o carga admisible publicadas; seis motores no equivalen a seis cuerpos. |
| Lowe, soportes automotrices a medida [RL-08]. | Desarrollo y ensayo según especificación. | No ofrece ficha cuantitativa precalificada para nuestros cuerpos. |

Se prepara como opción un bastidor retornable por familia con apoyos
específicos, sujeto a geometría, masa, superficies de apoyo, protección,
acceso de horquilla y apilado. Sin tara/carga admisible y patrón de colocación
no hay piezas por soporte; sin lotes, cobertura, retornos y nodos elegidos no
hay racks, almacén o camiones por día. La pasada logística realizó seis
consultas Exa de cinco resultados: 30 solicitados, no 30 originales leídos.

[RL-01]: https://cieautomotive.com/documents/10182/147412/CIE+Galfor+ISO+TS+16949/34dccd7e-be24-4af6-9b64-72f5495c9cde
[RL-02]: https://cieautomotive.com/w/technology-forging
[RL-03]: https://aluminium-stewardship.org/wp-content/uploads/2026/04/ASI-Audit-Report-Fagor-Ederlan-S.Coop_.-Aluminium-Spain-Certificate-552-PS.pdf
[RL-04]: https://news.cision.com/horse-powertrain/r/horse-starts-plug-in-hybrid-engine-production-at-valladolid-facility,c4257141
[RL-05]: https://www.bmwgroup-werke.com/steyr/en.html
[RL-06]: https://cowinglobal.com/product/engine-rack-4-up/
[RL-07]: https://morrisonindustries.com/builds/four-cylinder-engine-rack-sea-container-spec/
[RL-08]: https://www.stillagesandcages.co.uk/industries/automotive

## Lavado: alternativas de configuración contrastadas

Los originales de MecWash [RC-17], p. 4, y BUPI [RC-18], p. 2, amplían el
cribado posterior al descarte de EcoCflex para el cigüeñal. Son opciones
mutuamente excluyentes por estudiar, sin sumarlas como equipos instalados.

| Configuración publicada | Envolvente del equipo y carga | Límite de uso en el caso |
|---|---|---|
| MecWash MWX300, folleto 2022. | 1.400 × 1.750 × 2.470 mm; huella 2,45 m²; cámara 300 × 300 × 400 mm; carga 50 kg. | La diagonal de cámara es 583,10 mm: no aloja el cigüeñal de 726,70 mm. No acredita ciclo ni acceso a galerías de culata. |
| MecWash MWX400, mismo folleto. | 2.500 × 2.100 × 2.230 mm; huella 5,25 m²; cámara 400 × 470 × 650–2.000 mm según configuración; carga 150 kg. | El intervalo longitudinal no significa que todo MWX400 admita 2.000 mm. Hace falta variante, cesta/útil, carga total y programa de limpieza. No se declara seleccionado. |
| BUPI POWERTEC PRO, tamaños 3/4/5/7, folleto 2023. | Carga estándar 700/900/1.200/1.500 kg; potencia instalada 25/37/46/75 kW; dos tanques, desde 250/250 hasta 800/800 litros. | La envolvente excluye accesorios; carro extendido y puerta abierta añaden espacio. Potencia instalada no es demanda activa simultánea; volumen de tanques no es consumo anual ni vertido. |

Los caudales de lavado/enjuague son recirculación, sin fijar aporte de agua,
purgas o efluentes. Ningún folleto da un ciclo validado con ambas piezas,
su útil y el criterio de limpieza del caso. Faltan especificación de
contaminación residual, tiempo de ciclo y cargas por lote para calcular
paralelismo; las huellas aisladas no permiten cerrar el área de lavado.

[RC-17]: https://www.mecwash.com/downloads/Mecwash-2022-MWX300-400-4pp-brochure-WEB.pdf
[RC-18]: https://www.bupicleaner.com/wp-content/uploads/2023/03/EN-BUPI-CLEANER-POWERTEC-PRO.pdf

## Propuesta de configuración y atención por operación

La reanudación prepara una arquitectura dentro de las operaciones aceptadas.
El usuario adopta **carga y transferencia automatizadas como configuración
BASE**, con operadores dedicados a preparación, herramientas, control y
resolución de incidencias. Se estudian células CNC por familia, útiles y
transferencias configurados al cuerpo. Esa elección no determina cantidad de equipos
u operadores: requiere tiempos de intervención y desplazamiento, solapes,
carga/descarga, cambio de herramienta y control. No se asigna un operador
a un número fijo de máquinas por analogía con otro taller.

| Secuencia por familia | Clase de recurso propuesta | Atención y dato que falta |
|---|---|---|
| Recepción de ambas preformas; identificación y preparación. | Soporte dedicado y transporte interno; comprobación de lote/material. | Logística y calidad; bruto, carga de soporte, lotes y retornos sin fijar. |
| Culata: referencias y amarres; caras, alojamientos, taladros y pasos. | Centros CNC horizontales/multieje, útiles y palés; transferencia con buffers por definir. | AlSi7MgCu0.5 T5 por gravedad elegido. Pendientes bruto, preparación, primera pieza, herramientas, tolerancias/datums y ciclos. |
| Cigüeñal: centrado, extremos, torneado/fresado y taladros de aceite. | Células CNC con amarre específico; carga automatizada por pórtico/robot según configuración por justificar. | Grado 42CrMo4 forjado y condición +QT de entrada elegidos. Pendientes bruto/sobrematerial, alimentación, ajuste, herramienta y control en proceso. |
| Cigüeñal: inducción localizada y controles antes del rectificado final. | Célula de inducción/temple dentro de planta, con refrigeración e inspección; revenido posterior si receta. | Ubicación y clase elegidas; faltan mapa de zonas, capa/dureza residual, distorsión, receta, ciclo y auxiliares. Sin nitrocarburizado ni rolado en BASE. |
| Cigüeñal: rectificado y equilibrado. | Rectificado CNC y equipo de equilibrado configurados a los límites del plano. | Tolerancias, sobrematerial, capa residual tras rectificado y criterio de equilibrado pendientes. |
| Ambas: desbarbado, lavado, inspección, identificación y soporte de salida. | Lavado por flujo/lote, metrología en proceso/final y bastidor por familia. | Validación de cargas, limpieza requerida, rechazo/retrabajo y útiles del soporte pendientes. |

GROB [CD16], HELLER [CD15] y FFG [PC-03] respaldan clases de mecanizado y
transferencia. Sus productos, cantidades o ritmos no dimensionan estas
células. Los alojamientos de asientos/guías pertenecen al mecanizado del
cuerpo; la instalación de los insertos queda fuera por decisión del usuario.

El [cálculo del objetivo de cadencia](../../scripts/calcular_cadencia_objetivo.py)
deriva siete observaciones BASE de las atribuciones municipales existentes,
con 300.000 piezas buenas por familia y año. Para volumen `V` y ventana nominal `H`, el intervalo
medio requerido entre piezas buenas a la salida es `3.600 × H / V` segundos
por familia. BASE exige **67,68–68,26 s**, según rama municipal. Los
[resultados](../../results/emplazamiento/cadencia-objetivo.json)
conservan las condiciones provisionales. Ese intervalo no es ciclo de
estación ni margen para pérdidas: un recurso con igual ciclo no garantiza
alcanzar el objetivo tras cambios, paradas o rechazo.

El folleto EcoCflex de junio de 2024 [PC-04] describe un proceso de referencia
de limpieza/desbarbado de culata con 60 s/ciclo y otros procesos hasta 30 s,
dependiendo de la configuración. No especifica en ese pasaje piezas por
ciclo ni valida esta culata con su orientación, útil, masa y criterio de
limpieza. La referencia sigue condicionada, sin convertirla en capacidad
del caso; no aplica al cigüeñal excluido por encaje. La cifra energética del
pasaje no define un denominador temporal suficiente para calcular energía
anual. No se traduce a potencia activa ni a demanda de conexión.

El contraste de los cinco originales reutilizados no obtiene un ciclo de
mecanizado que empareje estos cuerpos, preformas, datums, amarre y máquina.
La tabla de Wang [CD05] da OP y paralelismo de una línea ajena, sin justificar
una correspondencia a esta secuencia. La configuración automatizada está
elegida, pero su arquitectura detallada requiere configuración y contraste;
los ciclos, recursos, pérdidas y balances globales permanecen sin cuantificar.

## Competencias formativas de referencia

La configuración automatizada permite preparar una correspondencia documental
de tareas y competencias, todavía sin plantilla ni perfiles obligatorios.
TodoFP, portal oficial del Ministerio, publica las siguientes fichas; se leen
sus apartados de competencias y formación el 2026-10-13.

| Tarea por revisar en el caso | Referencia oficial | Correspondencia y límite |
|---|---|---|
| Preparación y operación CNC. | Técnico en Mecanizado [RP-01]. | Preparación/programación de equipos, mecanizado y verificación. No fija experiencia en nuestra máquina ni contratación local. |
| Programación y coordinación de producción mecanizada. | Técnico Superior en Programación de la Producción en Fabricación Mecánica [RP-02]. | Procesos, puesta a punto, programación de producción y aprovisionamiento. No determina cantidad de coordinadores o turnos. |
| Metrología y calidad. | RP-01 y RP-02. | Medición/verificación y gestión de calidad como competencias pertinentes. No especifica tolerancias, instrumentos, calibración o autoridad de liberación del caso. |
| Mantenimiento de equipos y líneas. | Técnico Superior en Mecatrónica Industrial [RP-03]. | Sistemas mecánicos, eléctricos y fluidos; diagnóstico y mantenimiento de líneas automatizadas. Sin guardias o dotación derivadas. |
| Integración/control de transferencias. | Técnico Superior en Automatización y Robótica Industrial [RP-04]. | Control, redes e integración de automatización. Correspondencia parcial para logística interna: no demuestra competencia específica de transporte, carretilla, AGV o almacén. |

Las páginas describen títulos nacionales de 2.000 horas y remiten al decreto
de cada título para el detalle; ese decreto no se extrajo en esta pasada.
Las fichas no muestran fecha editorial y su plan visible referencia el curso
2024–2025. No acreditan oferta local activa en 2026–2027 ni plazas disponibles,
personas contratables, ponderaciones o duración de la formación interna.
La necesidad formativa se fijará desde las tareas, competencias y cantidades
por turno; después se verificará oferta pertinente y ruta común para P-02.
Los títulos no completan P-01 o P-02 por su mera existencia.

[RP-01]: https://todofp.es/que-estudiar/familias-profesionales/fabricacion-mecanica/mecanizado.html
[RP-02]: https://todofp.es/que-estudiar/familias-profesionales/fabricacion-mecanica/programacion-produccion-fab-mecanica.html
[RP-03]: https://www.todofp.es/que-estudiar/familias-profesionales/instalacion-mantenimiento/mecatronica-industrial.html
[RP-04]: https://todofp.es/que-estudiar/familias-profesionales/electricidad-electronica/automatizacion-robotica-industrial.html

## Precisión de las anclas geográficas

La red elegida es hipotética; la identificación territorial no acredita un
servicio de suministro o compra. La reanudación reutiliza RL-01–05 y contrasta
el localizador corporativo de Fagor en el original [RL-09].

| Nodo | Localizador documentado | Precisión pendiente para rutas |
|---|---|---|
| SUM-OU, referencia Ourense. | CIE Galfor, polígono San Cibrao das Viñas, 32901, según certificado RL-01. | Calle/puerta y coordenada de acceso logístico. La forja del grupo no asigna cigüeñales a este sitio. |
| SUM-PV, referencia País Vasco. | Complejo principal Eskoriatza–Aretxabaleta, RL-03. La ficha de planta HPDC Aretxabaleta publica Apotzaga–Etxebarri Autzoa 7, 20550 [RL-14]. Torrebaso pasealekua 7, 20540, corresponde al domicilio corporativo RL-09. | La ficha permite localizar una instalación concreta, pero no elige esa planta como origen ni acredita su puerta de carga o compatibilidad con culatas. No se promedian otros sitios ni se añade una ruta multi-origen. |
| DST-ES, BASE. | Planta HORSE Valladolid, RL-04. | El comunicado identifica municipio/planta, sin puerta logística en el pasaje leído. No se usa sede corporativa o centro municipal como llegada acreditada. |
| DST-EU, sensibilidad europea prevista. | BMW Group Plant Steyr, Hinterbergerstraße 2, 4400 Steyr, según plano corporativo de acceso [RL-13]; indica puertas 1 y 7. | El plano distingue zonas de camiones, pero no asigna una puerta al flujo hipotético. Falta punto de recepción trazable antes de medir el último tramo. Su fabricación propia no demuestra demanda externa. |

Los activos mantienen sus referencias de parcela/nave. Cuando solo se pueda
localizar la entrada al parque, se separará el trayecto hasta ese punto del
acceso final al inmueble. Un centroide sirve para indexar un lote; su acceso
de camión requiere otra evidencia. PLAZA GTI 505503 aún carece de calle/lote
preciso; LE-3.6 mantiene municipio/puerta por identificar; Valladares publica
Rúa B y acceso ligero, sin acreditar puerta apta para los vehículos del caso.
No se atribuye la oficina del anunciante al inmueble.

Direcciones, coordenadas, perfil de vehículo, embalajes, repartos y viajes
siguen impidiendo L-01 completo. La aproximación hasta parque no se registra
como tiempo completo hasta el activo ni como acceso A-06 cumplido.

[RL-09]: https://www.fagorederlan.com/es/

El contraste adicional de accesos lee el plano BMW [RL-13] y la ficha Fagor
[RL-14], sin fecha editorial visible, el 2026-10-13. Acota sus localizaciones
sin convertir dirección de planta en muelle. HORSE y CIE Galfor conservan
la laguna de calle/puerta logística original; no se elevan domicilios sociales
o directorios a puntos de recepción. GTI 505503 sigue siendo una referencia
de anuncio sin parcela identificada; LE-3.6 requiere plano parcelario
georreferenciado que determine vial y municipio. Los anuncios y folletos ya
reunidos no resuelven esas dos precisiones físicas. No se repite la búsqueda
general de nodos ni se calcula una ruta completa con centros de parques.

[RL-13]: https://www.bmwgroup-werke.com/content/dam/grpw/websites/bmwgroup-werke_com/steyr/kontakt/MIT_xxxxxx_Anfahrt-Werk-Steyr-EN-Web.pdf
[RL-14]: https://www.fagorederlan.com/en/global/aretxabaleta-aluminium-high-pressure-diecasting

## Regla de calendario BASE cerrada

El usuario confirma que no debe seguir tratándose el calendario acordado
como una elección abierta: año natural **2025**, producción de lunes a
viernes, **tres turnos nominales de ocho horas** y parada productiva
**1–21 de agosto**, ambos incluidos, con mantenimiento/servicios necesarios
y cobertura mediante relevos ya aceptados. No se preparan nuevas variantes
vacacionales ni se vuelve a consultar su duración.

El art. 38 del Estatuto [PC-10] establece un mínimo de 30 días naturales
de vacaciones personales, con disfrute según convenio/contrato y acuerdo.
Los 21 días naturales del cierre colectivo no agotan ese periodo personal;
el resto se organiza mediante cobertura fuera del cierre. El personal que
atiende los servicios necesarios tiene distribución propia. No se transforman
30 días personales en un mes de parada productiva.

Las cifras municipales son recuentos bajo la misma regla de calendario,
condicionados a sus festivos y a la identificación del municipio de LE-3.6.
No son elecciones alternativas de días trabajados. La comprobación de esas
fuentes y la dotación de relevos siguen siendo tareas de datos, sin reabrir
las decisiones de año, semana laboral, turnos o vacaciones. Los resultados
de agosto completo ya preparados se conservan como antecedente; los próximos
cálculos necesarios se centrarán en BASE y no generarán variantes de duración
por mera exploración.

## Ficha de operaciones del cigüeñal para predimensionado

La ficha desarrolla la ruta acordada sin convertir cada fila en una máquina.
El bruto se recibe forjado en 42CrMo4 +QT; la inducción se realiza dentro
de planta y se conserva la carga/transferencia automatizada.

| Etapa | Entrada y salida | Definición necesaria para tiempos |
|---|---|---|
| Recepción y preparación. | Forjado identificado; sale disponible para amarre. | Envolvente/masa del bruto, sobrematerial, lote y comprobaciones de recepción. |
| Referencias y extremos. | Preforma; sale con referencias para las operaciones siguientes. | Datums, apoyos admisibles, centros, amarres y número de posicionados. |
| Desbaste y conformado CNC. | Pieza referenciada; salen apoyos, muñequillas, caras y extremos con reserva para acabado. | Diámetros/anchos, carrera, radios, sobrematerial, trayectorias, herramientas y avances. |
| Taladrado de aceite y desbarbado local. | Pieza mecanizada; salen pasos conectados y sin rebabas según criterio. | Diámetros, profundidades, intersecciones, accesos y método de desbarbado/verificación. |
| Inducción localizada, temple y controles. | Superficies preparadas; sale pieza tratada para acabado. | Zonas/transiciones, capa/dureza residual, receta, enfriamiento, deformación, fisuras y revenido si procede. |
| Rectificado final. | Pieza tratada; salen superficies acabadas y medidas. | Sobrematerial, tolerancias geométricas, rugosidad, pasadas, medición y conservación de capa. |
| Equilibrado. | Pieza acabada; sale conforme al requisito que se defina. | Configuración/velocidad de ensayo, planos, límite y corrección autorizada. |
| Lavado, control e identificación. | Pieza equilibrada; sale cuerpo liberado. | Limpieza residual, cobertura y método de inspección, rechazo/retrabajo y trazabilidad. |

Los tiempos se descompondrán en carga/descarga, amarre/indexado, corte o
tratamiento, herramientas/medición y transferencia, identificando solapes y
preparación externa. No se suman como tiempos secuenciales actividades que
ocurran a la vez ni se equipara el objetivo de salida de 67,68–68,26 s a
un ciclo por estación. Los parámetros de proceso son trabajo de ingeniería
del equipo; no se pide al usuario inventar tiempos, tolerancias o potencias.

### Preformas y cálculo de tiempos por operación

Para seleccionar el emplazamiento se necesitan rangos justificados de
envolvente y masa de suministro, y una secuencia general que incluya los
tratamientos y auxiliares ya acordados. Los planos completos de preformas,
reservas por superficie, trayectorias y ciclos detallados corresponden al
desarrollo posterior. Solo se anticipará el detalle que pueda cambiar el
encaje, los suministros o la comparación de ubicaciones. No se asigna un
sobrematerial uniforme al CAD para suplir la falta de datos del bruto.

La ficha oficial de ISO 8062-3:2023, segunda edición, febrero de 2023
[RC-32], limita su alcance a dimensiones indicadas y excluye el uso de modelos
CAD 3D sin ellas. La consulta de su resumen no permite seleccionar un
sobrematerial o tolerancia para la culata a partir del STEP acabado.

Para el desarrollo posterior, Sandvik [RC-33] relaciona tiempo de corte,
longitud mecanizada y avance; la longitud de la pieza no fija una trayectoria.
Fusion [RC-34] separa avances, rápidos y cambios de herramienta, y Autodesk
advierte que esa estimación no incorpora aceleraciones y deceleraciones
[RC-35]. Estas fuentes no proporcionan ciclos de estación transferibles al
predimensionado ni justifican exigir un programa CAM antes de comparar sitios.

[RC-32]: https://www.iso.org/standard/77952.html
[RC-33]: https://www.sandvik.coromant.com/en-us/knowledge/machining-formulas-definitions/milling-formulas-definitions
[RC-34]: https://help.autodesk.com/cloudhelp/ENU/Fusion-CAM/files/MFG-MACHINING-TIME-OVERVIEW.htm
[RC-35]: https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/Machining-time-in-Fusion-360-does-not-match-actual-machining-time.html

### Configuración de rectificado que supera el cribado longitudinal

JUNKER publica la siguiente variante JUCRANK 6S [RC-24], leída el 2026-10-15;
la página no muestra fecha editorial.

| Parámetro publicado | Valor |
|---|---:|
| Longitud de rectificado, un cabezal. | 1.000 mm |
| Longitud de amarre. | 1.200 mm |
| Masa de componente. | 150 kg |
| Diámetro de giro, según configuración. | 280/320 mm |
| Cuerpo sin periféricos, ancho × fondo × alto. | 4.100 × 3.750 × 2.450 mm |

Los 726,70 mm del cuerpo final no descartan esta variante por longitud.
La cota circular de su caja, respecto del eje X supuesto por Y=Z=0, es
`2 × sqrt(76² + 80²) = 220,69 mm`; no es diámetro de giro validado ni
comprobación de amarre. Faltan bruto, sujeción, muela y programa antes de
seleccionar equipo o ciclo. La huella del cuerpo, 15,375 m², excluye
periféricos, automatización, mantenimiento y circulación; no es área de célula.

[RC-24]: https://www.junker-group.com/grinding-machines/products/jucrank/

## Frecuencia logística BASE adoptada

El usuario delega la elección tras comprobar su adecuación a la industria.
El contraste respalda la cadencia diaria como modalidad documentada de
logística de componentes de automoción; no permite identificarla como la
frecuencia estadísticamente más habitual ni como el óptimo de esta red.
Se adopta **reposición de preformas y expedición de piezas buenas por cada
jornada abierta**, como hipótesis BASE del caso. Su aplicación contractual
requiere las ventanas y llamadas de proveedores y cliente, aún desconocidas.
La elección cierra la consulta de periodicidad sin crear otro calendario
de producción ni introducir la alternativa de entregas cada cinco días.

ZF Gotha, unidad de transmisiones de eje, publica en SL10, versión 1.5,
septiembre de 2024, apartado D.2, p. 11 [RL-10], frecuencias de recepción
acordadas entre planta y proveedor, entre ellas diaria y por turno. D.3
separa la frecuencia de la cantidad mínima por referencia. Es evidencia
primaria de una modalidad permitida en componentes de automoción, sin
acreditar su uso para nuestras piezas o para HORSE. Toyota describe la
sincronización según cantidades y momentos necesarios [RL-11]; ese
principio orienta la elección, pero no prescribe un intervalo diario.
Toyota Europa declara envíos diarios en su red [RL-12], agregando
componentes, accesorios y vehículos. Ese dato no identifica la frecuencia
de expedición de una planta de motores ni de una relación concreta.

La política elegida vincula entradas al consumo de preformas y salidas al
producto bueno solicitado. Una jornada puede requerir varios vehículos;
la periodicidad no determina número de camiones, consolidación entre
familias o carga por soporte. La entrada diaria de preformas depende del
rendimiento acumulado hasta producto bueno, que sigue sin cuantificar.
No se presupone rendimiento del 100 % ni se copia un stock de otra planta.

Se corrige la propuesta previa de suspender todos los envíos durante la
parada: **el cierre productivo del 1 al 21 de agosto no implica un cierre
logístico completo**. Durante él no se programa reposición ordinaria por
consumo fabril; las expediciones desde existencias, las recepciones para
preparar el reinicio y los servicios necesarios se programan según
necesidad. No se supone que HORSE o los proveedores compartan nuestra
parada. Sus calendarios y las cantidades de esas operaciones siguen
pendientes. ZF incluye los cierres de proveedor entre los factores de
circulación de embalajes, F.4.1 [RL-10], sin establecer una suspensión
automática de toda entrega.

Quedan por derivar cantidades/lotes, plazos, reservas, embalajes, retornos,
viajes y áreas. Se distinguen existencias físicas, material en tránsito y
posición de inventario; adoptar la frecuencia no completa REC-04 ni L-01.

[RL-10]: https://www.zf.com/apps/supplierboard/rest/filesv/download?id=940
[RL-11]: https://global.toyota/en/company/vision-and-philosophy/production-system/
[RL-12]: https://www.toyota-europe.com/about-us/toyota-in-europe/european-supply-chain

## Bastidores retornables por familia

El usuario acepta bastidores retornables separados para culata y cigüeñal,
con apoyos y protección específicos. La elección fija la arquitectura de
embalaje; no aprueba todavía dimensiones, masa, cantidad de piezas,
apilabilidad o carga admisible. ZF SL10 F.2.2/F.3 [RL-10] documenta embalajes
reutilizables y la definición específica de interiores según geometría.
Su aplicación al caso es una decisión de diseño, sin copiar las capacidades
o límites del cliente ZF.

| Dato de diseño del bastidor | Condición antes de cuantificar |
|---|---|
| Hueco y patrón de colocación. | Partir de la envolvente del cuerpo final y añadir espacio para apoyos, protección y manipulación. La preforma necesita su envolvente propia; no se le atribuye la del acabado. |
| Apoyos y retención. | Definir superficies admisibles de contacto, separación entre piezas y protección de superficies mecanizadas; comprobar acceso para carga automatizada y horquilla. |
| Piezas por bastidor. | Verificar conjuntamente geometría, masa de pieza, tara, carga admisible y estabilidad. Una caja que encaja no demuestra capacidad de carga. |
| Apilado y ocupación. | Justificar alturas y cargas de apilado lleno/vacío, así como circulación y manipulación; no asignar un número de niveles por analogía. |
| Circuito y limpieza. | Distinguir preformas, producto limpio y retornos; especificar limpieza/inspección del bastidor antes de reutilizarlo. La separación por familia no acredita intercambiabilidad entre bruto y acabado. |

Se conservan los STEP y sus incidencias. Las masas de pieza siguen sin
certificar; no se usa el rack de cuatro motores ni su tara contradictoria
como bastidor seleccionado. El parque de bastidores deberá cubrir llenos,
vacíos, tránsito, estancia en proveedor/cliente y operaciones de retorno.
La expedición diaria no implica recuperación de todos los vacíos ese día.

### Balances previos a stocks y transporte

Se prepara el cálculo por familia, separando recepción, consumo, liberación
y expedición. Las 300.000 piezas buenas anuales son el objetivo productivo;
no fijan automáticamente las compras o expediciones si varían las existencias.
La media por jornada ya calculada es una referencia de planificación. El
programa deberá asignar lotes enteros sin repetir el techo de esa media
todos los días, pues excedería el objetivo anual.

Para una cohorte completada, `y_r` es la fracción de preformas recibidas
que se aceptan y `y_p` la fracción de preformas aceptadas consumidas que
termina como piezas buenas liberadas, incluyendo recuperación por retrabajo
una sola vez. Si aceptación y consumo corresponden a esa misma cohorte,
la necesidad condicionada es `Q_rec = Q_buena / (y_r × y_p)`. Ambos factores
siguen sin valor. El rendimiento material no se sustituye por OEE ni por
calidad de primera pasada si existen recuperaciones posteriores.

En un periodo con cambios de stock, el balance de preformas aceptadas es
`A = C + I_f − I_i`, donde `A` son aceptadas recibidas, `C` consumidas e
`I_i/I_f` existencias iniciales/finales; la igualdad presupone ausencia de
otros movimientos. Transferencias, devoluciones y retiradas se incorporan
con su signo cuando existan, sin darles valor cero por omisión. Las cohortes
en proceso o retrabajo al cierre requieren conciliación propia. Para el
producto liberado se aplica también el balance entre producción, expedición
y cambio de existencias, separado del stock en tránsito.

Con capacidad validada `p` piezas por bastidor y lote realmente expedido
`q_d`, los bastidores cargados del lote son `ceil(q_d / p)` cuando se admite
una última carga parcial. Si un bastidor queda abierto entre jornadas,
se registra su remanente para no contarlo como un bastidor nuevo cada día.
La suma de cargas diarias no se obtiene redondeando una sola cantidad anual.
El parque total requiere estados disjuntos y tiempos de circuito completos,
incluidas estancias, vacíos, inspección, limpieza y reparación.

La huella exterior del bastidor por posiciones ocupadas en suelo mide solo
ocupación geométrica. El área de almacén añade zonas de manipulación,
circulación y separación de flujos con geometría propia; el apilado debe
justificarse antes de reducir posiciones. Los patrones finales de doce
piezas por bastidor están aceptados para predimensionado. Sus capacidades
admisibles, plazos, reservas, rendimientos y lotes de suministro/expedición
permanecen pendientes: estas relaciones ordenan el cálculo, sin introducir
un nivel de stock o tráfico arbitrario.

## Cribado de inducción y lavado: 2026-10-15

ALFING describe su máquina modular FLEX para cigüeñales de hasta 1,5 m
y 250 kg, carga por portal o manual y hasta tres piezas en máquina
[RC-25], pp. impresas 26–27. Los 726,70 mm del cuerpo final no la descartan
por longitud. Publica un ciclo aproximado de 60 s, sin precisar la unidad
de salida ni si incluye carga, descarga y módulos adicionales. No se asignan
60 s por cigüeñal ni tres piezas por ciclo. Material, zonas, receta y masa
en esa etapa requieren contraste con la configuración. Las variantes
Compact-S, FAST/FAST-FT y BAZ del folleto limitan la longitud a 0,6 m.

Los módulos previos/posteriores al endurecimiento, pp. 16–19, y los
circuitos de refrigeración/temple, extracción de vapor y enfriador opcional,
pp. 30–31, concretan servicios que deben aparecer en el balance de la célula.
No se les asigna consumo ni se suma un horno a partir de la opción de
revenido por calor residual.

Ecoclean 179W KVI [RC-26], junio de 2024, p. 3, publica una caja de pieza
de 1.200 × 550 × 550 mm y 500 kg, condicionada por altura sobre transportador
y relación ancho/alto. Ambas cajas finales caben en esas dimensiones sin
girarlas; faltan soportes, acceso a cavidades y validación de limpieza.
El cuerpo de 4.240 × 2.100 × 3.860 mm ocupa 8,904 m², sin accesos ni
auxiliares. La conexión de 140 kVA no equivale a potencia activa o energía.
Su rendimiento orientativo de unas seis piezas por hora queda por debajo
de la salida requerida por familia de BASE. El encaje dimensional no
justifica adoptar una sola unidad para la línea; tampoco se convierte ese
rendimiento en ciclo garantizado o cantidad de máquinas seleccionadas.

El [cálculo auxiliar](../../results/emplazamiento/componentes/cribar_equipos_auxiliares.py)
y su [resultado](../../results/emplazamiento/componentes/cribado-equipos-auxiliares.json)
conservan entradas, huellas y límites; reutilizan solo BASE de 300.000 piezas
y sus calendarios municipales existentes. También derivan **unas 8.307 t/año**
de cuerpos buenos de cigüeñal con la masa nominal unitaria sin redondear.
Es flujo material final: no incluye bruto, virutas, embalajes o cambios de
existencias, ni determina expediciones o camiones.

[RC-25]: https://mafade.alfing.de/fileadmin/user_upload/pdf/imageprospekte/Imagebrochures_Hardening_en.pdf
[RC-26]: https://ecoclean-group.net/fileadmin/pdf/ECOCLEAN/Ecoclean_KVI/EN/179W_KVI_EN_2024_06.pdf

## Compatibilidad de posibles fuentes de preformas

La consulta del 2026-10-15 contrasta familia, proceso, grado, condición y
planta con los materiales ya decididos. Acota candidatos sin contar todavía
proveedores compatibles para M-01. Las páginas no muestran fecha editorial.

| Referencia industrial | Correspondencia publicada | Dato necesario para el caso |
|---|---|---|
| AMC, Nules (Castellón), [RL-15], [RL-16]. | Culatas por gravedad en series bajas a medias; distintas aleaciones de aluminio a petición del cliente. | AlSi7MgCu0.5 T5, venta de preforma antes de mecanizar, capacidad y disponibilidad para el volumen. Su planta no corresponde al nodo vasco. |
| CIE Automotive / referencia Galfor en Ourense, [RL-17], [RL-01]. | El grupo publica cigüeñales forjados y piezas brutas, premecanizadas o acabadas. El certificado de Galfor acredita forja en caliente y tratamiento de aceros al carbono/aleados en esa planta. | Vínculo cigüeñal–planta, 42CrMo4 +QT y disponibilidad de preforma. La capacidad del grupo no se atribuye automáticamente a Galfor. |
| FORVASA, [RL-18], [RL-19]. | Forja en caliente de aceros aleados, series pequeñas/medias, piezas de 0,1–70 kg y aplicaciones de automoción. | No identifica cigüeñales ni 42CrMo4 +QT. El intervalo de masa no valida el bruto del caso. |

Fagor Ederlan aporta contexto vasco de fundición de aluminio, sin acreditar
la culata por gravedad elegida. AMC tampoco sustituye el nodo hipotético
del País Vasco por Castellón. La red geográfica acordada y la compatibilidad
efectiva de proveedores son datos distintos. Las fichas específicas ausentes
mantienen M-01 inconcluso; esta pasada no demuestra cero proveedores ni
autoriza contactos externos.

[RL-15]: https://www.amc.es/en/manufacturing/
[RL-16]: https://www.amc.es/en/
[RL-17]: https://cieautomotive.com/w/technology-forging
[RL-18]: https://forvasa.net/en/business/
[RL-19]: https://forvasa.net/en/manufacture-of-forgings/

## Lavado final por lotes del cigüeñal: hipótesis BASE preliminar

El usuario acepta el 2026-10-15 la hipótesis de predimensionado de
**una línea automática dedicada al lavado final del cigüeñal**,
con seis cuerpos por lote y una salida de lote lavado y seco cada cuatro
minutos, incluyendo manipulación. Se separa el prelavado que requiera la
inducción; esta estimación cubre una visita final por pieza.

LPW [RC-27], pp. impresas 18–19, describe un caso de engranajes y ejes de
transmisión con requisito de 3–4 min por pila de cestas de unos 250 kg.
La solución tiene tres cámaras, carga de 800 × 600 × 560 mm, lavado y dos
aclarados, ultrasonidos, tratamiento de baños, secado por aire caliente y
vacío externo y alimentación automática por pórtico. El pasaje no distingue
residencia e intervalo de salida ni acredita el rendimiento obtenido.
Los cuatro minutos entre lotes completos son, por tanto, una hipótesis del
estudio; no se atribuyen al folleto como capacidad garantizada. Tampoco se
traslada el requisito de limpieza del cliente LPW a nuestro cigüeñal.

El [cálculo reproducible](../../results/emplazamiento/componentes/estimar_lavado_lotes.py)
y su [resultado](../../results/emplazamiento/componentes/propuesta-lavado-lotes.json)
proponen una disposición geométrica de una pieza en longitud, tres en
anchura y dos niveles. Las cajas ocupan 726,7 × 456 × 320 mm y dejan
73,3 / 144 / 240 mm totales por eje para desarrollar separaciones, apoyos y
accesos. Esto permite estudiar la configuración, sin validar útiles,
retención, drenaje o exposición a la limpieza. Los seis cuerpos suman
166,13 kg nominales antes de cesta y útiles. Los 250 kg del caso LPW son
una masa aproximada, no la carga admisible de la máquina.

La hipótesis da 90 piezas/h ideales. Para el objetivo BASE, la salida
neta buena debe conservar al menos un 58,60–59,10 % de esa referencia,
según el calendario municipal existente. Es una condición necesaria de
producción, sin adoptar un OEE ni demostrar pérdidas reales. No se multiplica
la salida por tres cámaras. Las 300.000 piezas buenas equivalen a 50.000
lotes completos y 3.333,33 h de salidas al intervalo elegido, sin añadir
lavados de rechazo/retrabajo o arranque/vaciado de línea. No son horas de
residencia total de todos los lotes ni un horario de trabajo del personal.
Se fija una línea como dotación preliminar de esta operación; consumos,
huella completa y capacidad efectiva requieren contraste técnico. El lavado
de culata se dimensiona aparte.

[RC-27]: https://www.lpw-reinigungssysteme.de/data/uploads/downloads/LPW-More-than-Cleaning.en.pdf

## Referencia comercial para desarrollar el soporte retornable

CHEP publica el EuroBin FLC 121098 [RL-20], ficha sin fecha editorial
recuperada, destinado entre otras aplicaciones a piezas de motor y
transmisión. Ofrece una referencia con dimensiones y carga declaradas para
desarrollar un soporte específico del producto final, sin seleccionarlo
como embalaje del caso ni extenderlo a la preforma.

| Magnitud publicada | EuroBin FLC 121098 |
|---|---:|
| Dimensiones exteriores. | 1.200 × 1.000 × 980 mm |
| Dimensiones interiores. | 1.126 × 926 × 842 mm |
| Altura plegado. | 307,5 mm |
| Tara. | 47,7 kg |
| Carga máxima publicada. | 900 kg |
| Contenedores abiertos apilados en tránsito / almacenamiento. | 3 / 6 |

Esos límites corresponden al contenedor comercial; no validan el conjunto
con cigüeñales, útiles y retenciones. Antes de adoptar el soporte se deben
comprobar masa bruta, reparto de cargas, estabilidad, apoyos, protección de
superficies y acceso para manipulación. Tampoco se trasladan los niveles
de apilado al almacén o transporte del caso sin esa comprobación.
Las seis piezas del lote de lavado no fijan las piezas por bastidor de
expedición: cesta de proceso y soporte logístico tienen funciones distintas.

[RL-20]: https://www.chep.com/files/download/combinepdf%20%281%29_0.pdf

## Control en línea y laboratorio: organización BASE

El usuario acepta el 2026-10-15 medir automáticamente todas las piezas en
las características de liberación que puedan comprobarse en línea,
complementando el control con muestras y auditorías de laboratorio. El
equipo definirá características, medios y frecuencias según el proceso;
esta decisión no obliga a medir toda la geometría en una máquina
tridimensional ni convierte los ensayos destructivos en controles de cada
pieza. Se aplica al cuerpo de culata y al cigüeñal, con los accesorios
y la instalación de asientos/guías fuera de la frontera ya acordada.

Marposs M110 [RC-28], apartado *Description/Benefits*, acredita la posibilidad
de inspeccionar el 100 % de los cigüeñales producidos mediante comprobaciones
configuradas. Su página no proporciona un ciclo aplicable a nuestro cuerpo.
La referencia ZEISS–Schabmüller [RC-29], del 2021-05-18, combina medición
automática en producción y mediciones completas de piezas seleccionadas en
laboratorio. También selecciona piezas en línea: no demuestra inspección
de todas las piezas de ese caso. Se utiliza para separar funciones, sin
copiar sus 35 características, frecuencias o cantidades de equipos.

El plan de control distinguirá comprobaciones durante mecanizado,
liberación final y auditorías del proceso/material. Por familia, registrará
característica, etapa, método, cobertura, criterio, reacción y trazabilidad.
Dimensiones y geometría, tratamiento superficial, limpieza y otros requisitos
se asignarán a medios compatibles; los valores no se deducen del STEP ni
de una promesa comercial de inspección. La medición integrada no se suma
como una estación secuencial si ocurre simultáneamente con el proceso.

El predimensionado debe reservar medios de control y laboratorio, registro
y segregación de no conformes. Aún faltan programas, tiempos, muestras,
reensayos y atención para calcular equipos y personal. Las 300.000 piezas
buenas no equivalen automáticamente a 300.000 inspecciones: rechazos,
retrabajos y comprobaciones intermedias generan cargas propias. La cobertura
elegida tampoco acredita detectabilidad ni ausencia de defectos.

[RC-28]: https://www.marposs.com/eng/product/automatic-measuring-machine-for-inspection-of-shaft-like-components-crankshafts-camshafts-gear-shafts
[RC-29]: https://www.zeiss.com/metrology/en/industries/success-stories/inline-quality-assurance-guarantees-competitiveness.html

## Lavado final de culata: línea individual automatizada

El usuario acepta el 2026-10-15 una línea dedicada de lavado final
**pieza a pieza**, con carga y transferencia automáticas, limpieza de
galerías y alojamientos, aclarado y secado. Es una base preliminar que se
ajustará al cuerpo CAD y al objetivo productivo; no se adopta el ciclo del
lavado por lotes del cigüeñal.

Ecoclean describe EcoCtrans [RC-30], referencia ya recogida en la bibliografía,
como transferencia modular con proceso continuo combinado con lavado por
inundación/inyección y pulverización, filtración y secado al vacío. Cita
culatas y piezas de geometría compleja entre sus aplicaciones. Respalda la
arquitectura funcional; la página no publica dimensiones de pieza, carga,
ciclo, huella o servicios que permitan seleccionar una variante para este CAD.
La elección no constituye una compra o selección de marca.

Se contabiliza una línea preliminar para esta operación. Debe resolver
limpieza de viruta/residuos y líquido retenido, accesos y drenaje de
cavidades, fijación y protección frente a recontaminación antes de control
y embalaje. Los asientos y guías siguen sin instalarse en nuestra planta;
la limpieza de sus alojamientos pertenece al cuerpo mecanizado.

Con una pieza por salida, el intervalo ideal máximo para obtener las
300.000 culatas buenas es el objetivo ya calculado de 67,68–68,26 s, según
las atribuciones municipales existentes. No es un ciclo elegido o medido.
El intervalo de diseño debe permitir además las pérdidas y la carga que
se justifiquen; tiempos, capacidad efectiva, paralelismo interno, masa
admisible, huella y consumos permanecen por determinar. No se atribuyen
a esta línea los tiempos o superficies de EcoCflex, LPW o 179W KVI.

[RC-30]: https://ecoclean-group.net/products/ecoctrans/

## Embalaje del cigüeñal: propuesta para predimensionado

El usuario acepta el 2026-10-15 como hipótesis preliminar un bastidor
retornable de base 1.200 × 1.000 mm, con doce cuerpos finales en tres
niveles de cuatro y apoyos y protección específicos.
El [cálculo](../../results/emplazamiento/componentes/estimar_embalaje_ciguenal.py)
y su [resultado](../../results/emplazamiento/componentes/propuesta-embalaje-ciguenal.json)
permiten revisar la propuesta sin adoptar marca, altura o carga admisible
del conjunto.

La caja geométrica conjunta mide 726,7 × 608 × 480 mm antes de soportes.
Frente al interior comercial de RL-20 quedan reservas totales por eje de
399,3 / 318 / 362 mm; no se dan por resueltos retención, acceso, reparto
de cargas o extracción. Los doce cuerpos suman unos 332,26 kg nominales.
La tara de 47,7 kg y carga de 900 kg son de la caja CHEP de referencia;
no se asignan al bastidor propio ni prueban capacidad del conjunto.

Con el patrón aceptado, las 300.000 piezas buenas anuales equivalen a
25.000 cargas completas. Al dividirlas por las jornadas productivas del
calendario BASE se obtiene una referencia media para desarrollar la
expedición diaria. La masa se calcula con 27,6885 kg nominales por cuerpo.

| Municipio posible | Jornadas productivas | Piezas buenas/jornada media | Cargas equivalentes/jornada media | Masa neta/jornada media, t |
|---|---:|---:|---:|---:|
| Magaz de Pisuerga | 236 | 1.271,19 | 105,93 | 35,20 |
| Miranda de Ebro | 235 | 1.276,60 | 106,38 | 35,35 |
| Teruel | 235 | 1.276,60 | 106,38 | 35,35 |
| Zaragoza | 235 | 1.276,60 | 106,38 | 35,35 |
| Salvaterra de Miño | 236 | 1.271,19 | 105,93 | 35,20 |
| As Neves | 237 | 1.265,82 | 105,49 | 35,05 |
| Vigo | 236 | 1.271,19 | 105,93 | 35,20 |

Miranda y Zaragoza conservan la condición provisional de sus festivos
locales. Las dos filas de PLISAN son atribuciones municipales posibles de
un mismo espacio, todavía sin localización individual suficiente; no se
suman. Los cocientes son medias anuales sin redondear cada jornada a
bastidores completos. El programa real debe conservar el balance de piezas
y permitir expediciones desde existencias durante el cierre productivo
cuando sean necesarias.

Estas cantidades no fijan el parque de bastidores ni los camiones. El
circuito requiere plazos de ida, descarga y retorno, existencias de producto
y vacíos, inspección y reparación, además de la tara, altura y apilabilidad
del conjunto. El embalaje de culata se define a continuación; los de
preformas siguen pendientes. El lavado del cigüeñal conserva sus seis piezas
por lote.

## Embalaje de culata: hipótesis para predimensionado

El usuario acepta el 2026-10-15 un bastidor retornable de base exterior
**1.200 × 1.000 mm con doce culatas en cuatro niveles de tres**, como
hipótesis preliminar. Se orienta la longitud de la pieza sobre el lado de
1.000 mm del bastidor y se disponen tres anchuras sobre el de 1.200 mm.
El [cálculo](../../results/emplazamiento/componentes/estimar_embalaje_culata.py)
y su [resultado](../../results/emplazamiento/componentes/propuesta-embalaje-culata.json)
utilizan la envolvente final y la masa de referencia aceptada de 14,20 kg.

| Magnitud del patrón propuesto | Valor |
|---|---:|
| Caja conjunta de cuerpos, sin útiles. | 810 × 566,9 × 322,24 mm |
| Reserva total XYZ frente al interior comercial RL-20. | 316 × 359,1 × 519,76 mm |
| Masa neta por nivel. | 42,60 kg |
| Masa neta por bastidor. | 170,41 kg |
| Cargas completas equivalentes anuales. | 25.000 |

Las reservas son diferencias geométricas totales respecto de una caja
comercial; el bastidor propio necesita definir montantes, bandejas, apoyos,
separaciones y acceso. No se transfieren tara, altura, capacidad o apilado
de CHEP al conjunto. El patrón girado conserva espacio para desarrollar el
útil; dos longitudes de culata requerirían 1.133,8 mm, por encima de los
1.126 mm interiores de esa referencia.

Sohner [RL-21], folios 1.1.3 y 1.1.10, muestra separadores para bastidores
y una bandeja de culata con apoyos de uretano para reducir el desprendimiento
de material del embalaje. Los folios 1.2 y 1.4 describen ingeniería específica
del alojamiento y una muestra para comprobar ajuste e interferencias.
Respalda estudiar bandejas y protección de superficies, sin validar este
patrón, material, capacidad o acceso automático para nuestro cuerpo.

Las medias BASE son 105,49–106,38 cargas equivalentes y 17,98–18,13 t netas
por jornada productiva. Con los bastidores separados ya elegidos para ambas
familias, el objetivo anual suma 50.000 cargas equivalentes de producto
bueno y unas 12.567 t netas. Son referencias de flujo; el programa de
expedición, parque de retornables, existencias y viajes necesitan plazos,
retornos y capacidades del conjunto. Los embalajes de preformas siguen
pendientes y no se deducen de los cuerpos finales.

[RL-21]: https://sohnerplastics.com/wp-content/uploads/2017/02/Sohner_Plastics_080411_web-1.pdf
