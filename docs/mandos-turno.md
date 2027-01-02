# Mandos por turno: comparación de estudio

Esta propuesta no modifica la plantilla adoptada ni acredita capacidad de mando,
recorridos o cobertura anual. Parte del [reparto](../scripts/plantilla/reparto.py)
y de la opción de zonas separadas de [relevistas](../scripts/plantilla/dimensionar_relevistas.py)
(`relevistas-pausa.json#/zonas_separadas`). Las
[referencias de automoción](dimensionado-plantilla.md#mando-durante-el-turno)
distinguen la jefatura productiva de la supervisión dedicada.
La proporción de diez personas por mando es una hipótesis de comparación, no
una exigencia normativa ni una capacidad demostrada.

## Recuento y alternativas

Se cuentan personas simultáneas bajo supervisión, no puestos ocupados: los
titulares directos y relevistas de producción, incluidos aunque estén
cubriendo una pausa. Se excluyen del reparto de producción el personal de
servicios de taller (mantenimiento, conductores, calidad, utillaje y
coordinación, más el de almacén en la planta completa de referencia con
retráctiles tripuladas) y los propios mandos; su mando funcional se trata aparte.
Los subordinados se distribuyen sin duplicaciones entre culata y lavado,
recepción común, tapa y cigüeñal. El reparto y los recuentos salen de
[`reparto.py`](../scripts/plantilla/reparto.py) y
[`comprobar_mandos.py`](../scripts/plantilla/comprobar_mandos.py). Los
operarios de culata trabajan en [cuatro cuadrillas](dimensionado-plantilla.md#recorridos-y-salida-al-aseo).
Los ámbitos de sus mandos son otra división, provisional, que no coincide con ellas.

| Opción | Culata y lavado | Recepción común | Tapa | Cigüeñal | Mandos nuevos |
| --- | --- | --- | --- | --- | --- |
| Por personas | 5 grupos | 1 grupo | 2 grupos | 2 grupos | 10 |
| Por zonas | 3 grupos | 1 grupo | 1 grupo | 1 grupo | 6 |

En el [plano](../scripts/distribucion_planta/calcular_encaje_espacial_iu.py)
se propone distribuir los avisos de culata por orden de proceso. Con cinco
responsables, uno atiende las dos bahías de bruto, otro A sur, otro A norte,
otro cierres sur y el último cierres norte y lavado. Con tres, se agrupan
bruto y A sur, A norte y cierres sur, y cierres norte y lavado. En tapa,
se asigna un responsable a cada frente de TAP-01 o uno común a ambos.
REC-AL mantiene un interlocutor para las dos familias. Son ámbitos para
atender avisos. Las fronteras deben ajustarse una vez asignadas las personas
a máquinas, pues los frentes tienen tamaños distintos.

Las cinco zonas de cigüeñal conservan sus
competencias, incluida la térmica; agrupar su supervisión no las fusiona como
puestos ni autoriza a cualquier persona a cubrirlas. La opción por zonas reduce
mandos pero concentra incidencias y desplazamientos, especialmente en cigüeñal
y culata. La opción por personas mejora la disponibilidad local, pero multiplica
interfaces. Por ejemplo, el [camino entre el torno y los centros](dimensionado-plantilla.md#recorridos-y-salida-al-aseo)
ya separa puestos dentro de una sola zona. No se asigna un tiempo de llegada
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
y M10 las zonas OP-20/60/110, OP-30–50, OP-90/100 y OP-70/80. En la de seis, M6
recibe los avisos de las cinco. A jefatura reportan los mandos y el personal de
servicios de taller, incluidos sus relevistas. El desglose se consulta en la
salida del [cálculo](../scripts/plantilla/comprobar_mandos.py),
`/opciones/{10,6}/organigrama`.

Las parejas M1–M2, M3–M4 y M5–M6 se amplían con M7–M8 y M9–M10 en la
opción de diez. Cada pareja toma tres rondas de pausa (10, 20 y 10 min)
repartidas dentro del turno, con los tiempos de entrega, marcha y descanso de
los [relevistas de pausa](dimensionado-plantilla.md#relevistas-de-pausa). El compañero asume ambos
grupos. Si hay una incidencia abierta se retrasa el relevo hasta confirmar la
entrega. Una baja requiere activar la reserva habilitada antes de aplicar estas
parejas. Sin sustituto disponible no se garantiza la pausa ni la atención
simultánea.

### Bajas, cesiones y atención entre zonas

[`comprobar_mandos.py`](../scripts/plantilla/comprobar_mandos.py) guarda
estas comprobaciones en `mandos-bajas.json`. Los mandos entran en el mismo
sorteo del 7,71 % que los relevistas de pausa y las cesiones entre grupos de
titulares de [ausencias por competencia](dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia),
con la nómina de 21 o 35 personas y las 100 réplicas de 705 turnos. La reserva
cubre primero un puesto de cada pareja con ambos mandos caídos, para no dejar
parejas enteras sin mando mientras se pueda, y después completa las parejas con uno solo.

- **Cuadrante con bajas** (`#/bajas/{6,10}`). Cuando un mando queda sin cubrir,
  su compañero asume ambos grupos y queda sin suplente en sus pausas. La nómina
  calculada solo para cubrir los puestos no cumplía el tope del 5 % de turnos con
  hueco, el mismo de
  [los relevistas](dimensionado-plantilla.md#relevistas-de-pausa); cumplirlo
  exige personas de refuerzo.
- **Cesiones con los relevistas.** Las cesiones entre grupos de titulares no
  cambian los huecos de relevista ni suben el número de personas de un grupo por
  encima de su dotación nominal.
- **Atención entre zonas** (`#/atencion`). Solo hay frecuencia para las
  averías de las leyes de fallo del modelo, con todas las máquinas ocupadas
  (cota alta). La división de bahías de culata es provisional y la duración de la
  atención es una hipótesis. No hay frecuencia para avisos de calidad,
  suministro o seguridad.
- **Coordinación común** (`#/atencion/coordinacion`). La cota alta supone todas
  las máquinas ocupadas y cada avería atendida sin cola de mantenimiento; con
  cola, las intervenciones abiertas serían más. Priorizar entre dos
  intervenciones resulta poco frecuente; si el
  coordinador puede hacerlo sin demora depende de un tiempo de decisión que no
  se conoce. Las bajas de calidad, manutención y coordinación se cuantifican en
  [ausencias fuera del sorteo independiente](dimensionado-plantilla.md#ausencias-fuera-del-sorteo-independiente).

En la planta completa de referencia se adoptan **diez mandos por turno** como criterio de
cobertura, porque con seis, la alternativa económica, cada mando recibe más
avisos cuando falta el compañero. El refuerzo de reserva de mandos para bajar los
huecos queda documentado como sensibilidad fuera de la nómina base.
Ninguna opción libera un puesto de relevista.

Las cesiones entre grupos por bajas siguen el
[ensayo de ausencias](dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia):
el mando receptor informa al de origen y verifica habilitación y dotación residual;
el traslado no crea una persona adicional. El ensayo conjunto con los relevistas
figura en [bajas, cesiones y atención](#bajas-cesiones-y-atención-entre-zonas).

## Coste incremental orientativo

Como sensibilidad, se emplea el coste empresarial de 2026 del grupo 3,
32.365,58 €/persona y año, de [costes laborales](costes-fabricacion.md#parámetros-internos-de-partida-y-base-salarialtgss-nivel-1-y-nivel-2),
sin afirmar que corresponda a esta función. Las personas necesarias salen de la
fórmula de equivalencia `techo(puestos × 5640 / (1774 × (1 − 0,0771)))`, con
5.640 h/año por puesto, 1.774 h/año por persona y 7,71 % de ausencia. El coste
resultante es un incremento frente a no añadir mandos, no un coste total de
taller (`comprobar_mandos.py`). La reserva se aplica una sola vez. Redondear
separadamente por función o grupo puede exigir más personas. No se incluye prima
de mando específica, formación ni eventual diferencia de encuadre.

El [contraste reproducible](../scripts/plantilla/comprobar_mandos.py),
ejecutable con `scripts/uv.ps1 run --locked python scripts/plantilla/comprobar_mandos.py`,
reutiliza el calendario de referencia de Tarancón **2025**, las entradas
laborales y el programador anual del proyecto. El cuadrante sin ausencias
simuladas no tuvo turnos incompletos ni personas fuera de los límites
comprobados. El cómputo de vacaciones considera disponibles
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
