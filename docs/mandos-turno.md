# Mandos por turno: comparación de estudio

Esta propuesta no modifica la plantilla adoptada ni acredita capacidad de mando,
recorridos o cobertura anual. Parte del [reparto U-45](../scripts/plantilla/reparto_u45.py)
y de la opción de zonas separadas de [relevistas](../scripts/plantilla/dimensionar_relevistas_u45.py)
(`relevistas-pausa-u45.json#/zonas_separadas`). Las
[referencias de automoción](dimensionado-plantilla.md#mando-durante-el-turno)
distinguen la jefatura productiva de la supervisión dedicada.
La proporción de diez personas por mando es una hipótesis de comparación, no
una exigencia normativa ni una capacidad demostrada.

## Recuento y alternativas

Se cuentan personas simultáneas bajo supervisión, no puestos ocupados: los
79 titulares directos y 30 relevistas de producción, incluidos aunque estén
cubriendo una pausa. Se excluyen del reparto los cinco relevistas de servicios
(mantenimiento 2, conductores 1, calidad 1, utillaje y coordinación 1), los diez
titulares indirectos (incluido el coordinador) y los propios mandos; su mando
funcional se trata aparte. Los 109 subordinados se distribuyen sin duplicaciones:
58 en culata y lavado (43 titulares y 15 relevistas), 11 en recepción común,
18 en tapa y 22 en cigüeñal. La división interna de cada grupo de culata es
provisional: el reparto existente no asigna sus 41 titulares a bahías concretas.

| Opción | Culata y lavado | Recepción común | Tapa | Cigüeñal | Mandos nuevos |
| --- | --- | --- | --- | --- | --- |
| Por personas | 5 grupos de 11 y 12 | 1 grupo de 11 | 2 grupos de 9 | 2 grupos de 10 y 12 | 10 |
| Por zonas | 3 grupos de 19, 19 y 20 | 1 grupo de 11 | 1 grupo de 18 | 1 grupo de 22 | 6 |

En el [plano U-45](../scripts/distribucion_planta/calcular_encaje_espacial_iu.py)
se propone distribuir los avisos de culata por orden de proceso. Con cinco
responsables, uno atiende las dos bahías de bruto, otro A sur, otro A norte,
otro cierres sur y el último cierres norte y lavado. Con tres, se agrupan
bruto y A sur, A norte y cierres sur, y cierres norte y lavado. En tapa,
se asigna un responsable a cada frente de TAP-01 o uno común a ambos.
REC-AL mantiene un interlocutor para las dos familias. Son ámbitos para
atender avisos. Los cupos de la tabla requieren ajustar las fronteras una
vez asignadas las personas a máquinas, pues los frentes tienen tamaños distintos.

Las cuatro zonas de cigüeñal conservan sus
competencias, incluida la térmica; agrupar su supervisión no las fusiona como
puestos ni autoriza a cualquier persona a cubrirlas. La opción por zonas reduce
mandos pero concentra incidencias y desplazamientos, especialmente en cigüeñal
y culata. La opción por personas mejora la disponibilidad local, pero multiplica
interfaces. Por ejemplo, los [31 m entre torno y centros](dimensionado-plantilla.md#zona-unida-de-op-20-y-op-60110)
ya separan puestos dentro de una sola zona. No se asigna un tiempo de llegada
uniforme al resto de la nave. Con avisos simultáneos en bruto y A sur, cinco
responsables de culata permiten iniciar dos intervenciones locales si ambos
están disponibles. Con tres, el mismo mando debe pedir apoyo a jefatura o
atenderlas en serie. Dos avisos dentro de A norte compiten por un solo mando
en ambas propuestas. La frecuencia y la duración de esa espera se desconocen.

## Responsabilidad y sustitución

El coordinador general existente prioriza incidencias entre secciones, recibe
el relevo y coordina logística, mantenimiento y calidad; no se añade otro jefe
general. Cada mando nuevo organiza su grupo, comunica riesgos y paradas,
comprueba entregas y habilitaciones, y escala al coordinador. La decisión técnica
de calidad y las intervenciones de mantenimiento corresponden al personal
competente; el mando no sustituye su criterio. Logística, mantenimiento y
calidad comparten coordinación general provisionalmente: no se acredita un
mando propio con los datos actuales. Debe revisarse si coinciden incidencias o
si la carga del coordinador impide responder.

Los mandos se consideran dedicados a supervisión durante el turno: no se les
asigna una máquina ni se descuentan relevistas. Si excepcionalmente cubrieran
un puesto productivo, debe nombrarse previamente otro mando disponible para
asumir su grupo y el coordinador debe aceptar el traspaso; no se ha demostrado
capacidad simultánea para hacerlo. Los relevistas existentes cubren las pausas
de titulares según su propia secuencia, sin reservarlos además para mando.

### Organigrama y pausas en mañana, tarde y noche

Los mandos se numeran de izquierda a derecha en la tabla y por orden de
grupo dentro de cada columna. En la opción de diez, M9 atiende OP-10/120/130/140
y M10 las zonas OP-20/60/110, OP-30/50/100 y OP-70/80/90. En la de seis, M6
recibe los avisos de las cuatro. A jefatura reportan los mandos y las 14
personas de servicios, incluidos sus relevistas, por lo que tiene 24 o 20
personas a cargo, respectivamente. El desglose se consulta en la salida del
[cálculo](../scripts/plantilla/comprobar_mandos_u45.py),
`/opciones/{10,6}/organigrama`.

Las parejas M1–M2, M3–M4 y M5–M6 se amplían con M7–M8 y M9–M10 en la
opción de diez. Cada pareja toma tres rondas de pausa (10, 20 y 10 min)
repartidas en la franja 40–440, en minutos desde el comienzo del turno, con los
tiempos de entrega, marcha y descanso de [P02](dimensionado-plantilla.md#relevistas-de-pausa).
M1 sale en 40–66, 166–202 y 312–338. M2 sale en 103–129, 239–275 y 375–401.
El máximo entre pausas de un mando es de 110 min. El compañero asume ambos
grupos. Con seis mandos, M5–M6 reúne hasta 40
personas entre tapa y cigüeñal. Con diez, el máximo baja a 24. Si hay una
incidencia abierta se retrasa el relevo hasta confirmar la entrega. Una baja
requiere activar la reserva habilitada antes de aplicar estas parejas.
Sin sustituto disponible no se garantiza la pausa ni la atención simultánea.

Se propone llevar diez mandos como hipótesis de cobertura a P04 y P07 por
su menor carga de sustitución y la separación de avisos de cigüeñal. Se
conservan seis como alternativa económica, condicionada a comprobar la atención
entre zonas. Ninguna opción libera un puesto de P02.

Las cesiones entre grupos por bajas siguen el
[ensayo de ausencias](dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia):
el mando receptor informa al de origen y verifica habilitación y dotación residual;
el traslado no crea una persona adicional. La factibilidad conjunta con P02
queda por simular.

## Coste incremental orientativo

Como sensibilidad, se emplea el coste empresarial de 2026 del grupo 3,
32.365,58 €/persona y año, de [costes laborales](costes-fabricacion.md#parámetros-internos-de-partida-y-base-salarialtgss-nivel-1-y-nivel-2),
sin afirmar que corresponda a esta función. Con 5.640 h/año por puesto,
1.774 h/año por persona y 7,71 % de ausencia, la fórmula de equivalencia
`techo(puestos × 5640 / (1774 × (1 − 0,0771)))` da 21 personas para seis
puestos y 35 para diez. El coste indicativo es respectivamente 679.677,18 y
1.132.795,30 €/año; la diferencia es 453.118,12 €/año. Son incrementos
frente a no añadir mandos, no costes totales de taller. La reserva se aplica
una sola vez. Redondear separadamente por función o grupo puede
exigir más personas. No se incluye prima de
mando específica, formación ni eventual diferencia de encuadre.

El [contraste reproducible](../scripts/plantilla/comprobar_mandos_u45.py),
ejecutable con `scripts/uv.ps1 run --locked python scripts/plantilla/comprobar_mandos_u45.py`,
reutiliza el calendario de referencia de Tarancón **2025**, las entradas
laborales y el programador anual del proyecto. Para ambas opciones obtiene cero
turnos incompletos y cero personas fuera de los límites comprobados en el
cuadrante sin ausencias simuladas. El cómputo de vacaciones considera disponibles
los días no trabajados y no acredita su concesión. El cálculo no comprueba
solapes de relevo, habilitaciones ni cobertura efectiva ante bajas; emplea costes
de 2026 con un calendario de otro año y no acredita el calendario vigente. Las
fuentes se recogen en [mando durante el turno](dimensionado-plantilla.md#mando-durante-el-turno).

Antes de adoptar una opción hay que asignar personas y límites por bahía,
comprobar distancias y coincidencias de incidencias, validar con bajas el cuadrante de
mandos y sustitutos y confirmar coste y responsabilidades. La propuesta no
asegura respuesta simultánea ni continuidad de producción.
