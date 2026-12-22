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
80 titulares directos y 30 relevistas de producción, incluidos aunque estén
cubriendo una pausa. Se excluyen del reparto de producción el personal de
servicios de taller (en la base automática de `comprobar_mandos_u45.py`:
`10` titulares indirectos, incluido el coordinador, y `5` relevistas —
mantenimiento `2`, conductores `1`, calidad `1`, utillaje y coordinación `1`—;
en la referencia presupuestaria cerrada de P08 con retráctiles de almacén
tripuladas se añaden `4` titulares y `2` relevistas de almacén) y los propios
mandos; su mando funcional se trata aparte. Los 110 subordinados se distribuyen sin duplicaciones:
58 en culata y lavado (43 titulares y 15 relevistas), 11 en recepción común,
18 en tapa y 23 en cigüeñal. La división interna de cada grupo de culata es
provisional: el reparto existente no asigna sus 41 titulares a bahías concretas.

| Opción | Culata y lavado | Recepción común | Tapa | Cigüeñal | Mandos nuevos |
| --- | --- | --- | --- | --- | --- |
| Por personas | 5 grupos de 11 y 12 | 1 grupo de 11 | 2 grupos de 9 | 2 grupos de 10 y 13 | 10 |
| Por zonas | 3 grupos de 20, 19 y 19 | 1 grupo de 11 | 1 grupo de 18 | 1 grupo de 23 | 6 |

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
recibe los avisos de las cuatro. A jefatura reportan los mandos y el personal de servicios de taller (incluidos
sus relevistas): en la base automática del cálculo son `14` personas de
servicios (`24` o `20` personas a cargo del coordinador con `10` o `6` mandos,
respectivamente); en la referencia cerrada de P08 con retráctiles de almacén
tripuladas se incorporan `4` titulares y `2` relevistas de almacén (`20`
personas de servicios, `30` o `26` a cargo del coordinador). El desglose de la
base automática se consulta en la salida del
[cálculo](../scripts/plantilla/comprobar_mandos_u45.py),
`/opciones/{10,6}/organigrama`.

Las parejas M1–M2, M3–M4 y M5–M6 se amplían con M7–M8 y M9–M10 en la
opción de diez. Cada pareja toma tres rondas de pausa (10, 20 y 10 min)
repartidas en la franja 40–440, en minutos desde el comienzo del turno, con los
tiempos de entrega, marcha y descanso de [P02](dimensionado-plantilla.md#relevistas-de-pausa).
M1 sale en 40–66, 166–202 y 312–338. M2 sale en 103–129, 239–275 y 375–401.
El máximo entre pausas de un mando es de 110 min. El compañero asume ambos
grupos. Con seis mandos, M5–M6 reúne hasta 41
personas entre tapa y cigüeñal. Con diez, el máximo baja a 24. Si hay una
incidencia abierta se retrasa el relevo hasta confirmar la entrega. Una baja
requiere activar la reserva habilitada antes de aplicar estas parejas.
Sin sustituto disponible no se garantiza la pausa ni la atención simultánea.

### Bajas, cesiones y atención entre zonas

[`comprobar_mandos_u45.py`](../scripts/plantilla/comprobar_mandos_u45.py) guarda
estas comprobaciones en `mandos-bajas-u45.json`. Los mandos entran en el mismo
sorteo del 7,71 % que los relevistas de P02 y las cesiones entre grupos de
titulares de [ausencias por competencia](dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia),
con la nómina de 21 o 35 personas y las 100 réplicas de 705 turnos. La reserva
cubre primero un puesto de cada pareja con ambos mandos caídos, para no dejar
parejas enteras sin mando mientras se pueda, y después completa las parejas con uno solo.

- **Cuadrante con bajas** (`#/bajas/{6,10}`). Con esa nómina (21 y 35 personas),
  el 19,4 % de los turnos con seis mandos y el 22,6 % con diez tienen algún mando
  sin cubrir. En esos turnos su compañero asume ambos grupos y queda sin
  suplente en sus tres pausas. Una pareja completa sin mando ocurre en el
  0,64 % (seis) y el 0,55 % (diez). Con
  el tope del 5 % de turnos con hueco, el mismo de
  [los relevistas](dimensionado-plantilla.md#relevistas-de-pausa), hacen
  falta 3 personas más con seis mandos (97.097 €/año) y 4 con diez (129.462 €/año).
  Con ellas las pausas de mando sin suplente bajan de 453 a 104 al año (seis)
  y de 586 a 96 (diez). La nómina de 21 y 35 personas no cumple ese tope por sí sola.
- **Cesiones con los relevistas.** En el 44,5 % de los turnos hay alguna cesión
  entre grupos de titulares y el 8,5 % no sostiene la admisión bajo recorridos
  enteros y competencia térmica, igual que sin
  mandos. Los mandos no cambian los huecos de relevista (culata y lavado,
  25,9 % de los turnos con la nómina actual). Una cesión no sube el número de
  personas de un grupo por encima de su dotación nominal: el máximo a cargo
  de un mando con su pareja caída sigue siendo 41 con seis y 24 con diez.
- **Atención entre zonas** (`#/atencion`). Solo hay frecuencia para las
  averías de las leyes de fallo del modelo, con todas las máquinas ocupadas
  (cota alta). Un mando de seis recibe hasta 0,65 avisos por hora, y 0,98 si
  cubre a su compañero; con diez, 0,52 y 0,65. Si cada aviso ocupa al mando 10,
  20 o 30 minutos, la probabilidad de que otro llegue a su ámbito mientras lo
  atiende es del 15, 28 y 39 % con seis, y del 10, 20 y 28 % con diez, cuando
  falta el compañero. La división de bahías de culata es provisional y la
  duración de la atención es una hipótesis. No hay frecuencia para avisos de
  calidad, suministro o seguridad.
- **Coordinación común** (`#/atencion/coordinacion`). Las mismas averías abren
  de media 1,6 intervenciones a la vez: en el 48 % del tiempo hay dos o más y
  en el 2,4 % cinco o más. Es una cota alta que supone todas las máquinas
  ocupadas y cada avería atendida sin cola de mantenimiento; con cola, las
  intervenciones abiertas serían más. Que haya que priorizar entre dos
  intervenciones es lo habitual, no una coincidencia rara; si el coordinador
  puede hacerlo sin demora depende de un tiempo de decisión que no se conoce.
  Las bajas de calidad, manutención y coordinación se cuantifican en
  [ausencias fuera del sorteo independiente](dimensionado-plantilla.md#ausencias-fuera-del-sorteo-independiente).

En el cierre de P08 se adopta **diez mandos por turno** como referencia de
cobertura (con seis como alternativa económica: hasta un 50 % más de avisos por
mando cuando falta el compañero). Las `+4` personas de reserva de mandos
(`129.462 €/año`) para bajar los huecos por debajo del `5 %` quedan
documentadas como opción de refuerzo/sensibilidad fuera de la nómina base
cerrada de P08 (`530` personas propias; `505` en la alternativa automática no
adoptada). Ninguna opción libera un puesto de P02.

Las cesiones entre grupos por bajas siguen el
[ensayo de ausencias](dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia):
el mando receptor informa al de origen y verifica habilitación y dotación residual;
el traslado no crea una persona adicional. El ensayo conjunto con P02
figura en [bajas, cesiones y atención](#bajas-cesiones-y-atención-entre-zonas).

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
los días no trabajados y no acredita su concesión. El cuadrante anterior no
comprueba solapes de relevo ni habilitaciones; la cobertura ante bajas
se ensaya [aparte](#bajas-cesiones-y-atención-entre-zonas). Emplea costes
de 2026 con un calendario de otro año y no acredita el calendario vigente. Las
fuentes se recogen en [mando durante el turno](dimensionado-plantilla.md#mando-durante-el-turno).

**Cierre de alcance.** Los tiempos reales de atención de avisos, la asignación
nominal de personas a bahías y la validación del calendario laboral vigente
quedan fuera del alcance digital del TFG al no existir planta operativa ni
medición física. La propuesta no asegura respuesta simultánea ni continuidad
de producción.
