# Intenciones para consolidar las entradas y revisar el balance de fabricación

Respecto a la fabricación de culata, tapa de culata y cigüeñal, quiero preparar
la base común que permita estudiar después el funcionamiento de la planta.
La intención es aprovechar las rutas y los recuentos existentes, comprobar que
sus cifras se pueden utilizar juntas y dejar claras sus condiciones y límites.

Las vistas comunes y la hipótesis de preparación de culata ya están incorporadas
en los documentos dueños. Permanecen pendientes las comprobaciones indicadas a
continuación; el balance todavía no está cerrado.

## 1. Consolidar las entradas existentes

La [vista común](../docs/rutas-fabricacion.md#consulta-común-de-tiempos) consulta
los registros dueños sin mantener otra copia. Falta completar sus relaciones y
desgloses cuando existan datos suficientes, especialmente atención manual,
recursos auxiliares, controles compartidos y condiciones de liberación.

Para cada operación y recurso interesa identificar:

- Familia, revisión de la ruta, operación y precedencias.
- Recurso que la ejecuta y recursos compartidos que necesita.
- Duración física, tiempo de ocupación de máquina y tiempo de atención manual,
  indicando posibles solapes y cuántas piezas se procesan simultáneamente.
- Tamaño de lote, preparación y criterio con el que se amortiza.
- Controles incluidos, auditorías adicionales y punto de liberación o retención.
- Unidad, fuente o cálculo de origen, supuesto adoptado, estado y exclusiones.

Hay que distinguir el tiempo físico de un ciclo por lotes de la carga equivalente
por pieza. La espera para formar un lote puede aumentar la residencia de la pieza
sin ocupar la máquina. Tampoco se debe sumar una segunda vez un control, una
manipulación o una preparación que ya esté incluido en otra cifra.

Revisar las diferencias de criterio entre las familias, especialmente el
tratamiento de la preparación de culata y el ciclo preliminar de la tapa.
Una entrada condicionada puede conservarse como escenario; no debe pasar a
presentarse como tiempo medido o proceso industrial liberado. Los datos que
falten se dejarán identificados, indicando qué cálculo impiden o condicionan.

**Pendiente de este paso:** completar las relaciones y límites de la vista sin
inventar datos. Cada tiempo debe tener un significado identificable y cada
operación debe poder situarse en su ruta. No se exige disponer ya de una
distribución estadística ni de ensayos físicos.

### Impedimentos concretos para cerrarlo

- **Atención manual de culata:** no está desglosada por operación. Identificar
  qué tareas consumen atención y sus posibles solapes, o dejar expresamente sin
  cuantificar las que no puedan estimarse. Sin ello no se obtiene su carga manual.
- **Atención de cigüeñal:** los `429 s/entrada` agregados no establecen el
  reparto por tarea ni los solapes. Conciliar ese total con las operaciones y
  señalar los intervalos que necesiten atención simultánea; no convertirlo por
  sí solo en número de operarios.
- **Preparaciones:** los grupos y el lote de 20 piezas de culata son una
  hipótesis, no eventos acreditados. Contrastar qué cambios de referencia y
  reglajes ocupan cada recurso y evitar duplicarlos con los auxiliares. Si no
  se pueden verificar aún, mantener la agrupación como escenario condicionado
  y dejar identificados los reglajes o solapes sin resolver.
- **Controles y recursos auxiliares:** desglosar, cuando sea posible, qué parte
  de CUL-04 y OP-140 ocupa CMM, extracción u otros apoyos; identificar sus
  frecuencias y liberación o retención. La auditoría adicional de tapa ya está
  cuantificada aparte y no debe volver a sumarse como parte de esos ciclos.
- **Relación entre las filas y las rutas:** completar las relaciones de
  precedencia, recurso y lote que falten, enlazando los registros dueños y
  dejando explícitas las ausencias. Un guion en la vista no representa cero.

El ciclo de tapa puede mantenerse como preliminar condicionado. El cierre de
esta consolidación exige que los vacíos anteriores estén identificados y que
sus consecuencias sean visibles; no exige presentar estimaciones sin respaldo
como mediciones ni esperar su validación industrial.

## 2. Revisar el balance estático conjunto

La [vista del balance](../docs/distribucion-planta.md#recuento-nominal-de-puestos)
reproduce cargas y márgenes condicionados de las tres familias. Con las entradas
anteriores, queda por comprobar si el dimensionado nominal de las
tres familias es coherente bajo una misma base de producción. No se trata de
volver a definir todo el mecanizado, sino de revisar las cargas ya calculadas y
sus efectos al compartir servicios.

1. Confirmar la demanda de piezas buenas por familia, el calendario y las horas
   disponibles del escenario. Distinguir piezas que entran de piezas conformes
   y documentar el tratamiento del rendimiento de calidad y la disponibilidad.
2. Reproducir las cargas y los recuentos existentes, respetando simultaneidad,
   lotes, preparación y agrupación de operaciones en un mismo recurso. Explicar
   cualquier diferencia antes de sustituir un resultado vigente.
3. Separar capacidad de máquinas y carga de trabajo manual. Un puesto equivalente
   o una máquina no determina por sí solo el número de operarios; la dotación
   depende de las tareas, los solapes y las necesidades de atención simultánea.
4. Cruzar las necesidades de recepción, laboratorio, metrología, limpieza y otros
   apoyos que realmente se compartan. Distinguir las cargas adicionales de una
   familia de la carga total del servicio y comprobar su capacidad por recurso
   compatible. Compartir una función no demuestra que exista capacidad libre.
5. Identificar recursos limitantes, márgenes y carencias de información. Separar
   el caso nominal de los escenarios condicionados y de sensibilidad, sin activar
   automáticamente alternativas de automatización o cambios de ruta.

La disponibilidad y los rechazos deben contabilizarse una sola vez en cada
escenario. Dejar escrito su tratamiento para que la futura simulación no añada
de nuevo pérdidas ya descontadas. Una banda de sensibilidad de tiempos no es una
distribución de probabilidad.

**Resultado de este paso:** un balance conjunto reproducible, con cargas,
capacidad y margen por recurso, necesidades de atención manual y apoyos
compartidos, hipótesis y limitaciones. Debe permitir explicar qué recursos
condicionan la producción objetivo y qué queda pendiente. El resultado es de
estudio: no acredita por sí solo la producción dinámica ni la viabilidad final
de la implantación.

### Impedimentos concretos para cerrarlo

- **Carga manual conjunta:** faltan el desglose de culata y la conciliación de
  tareas y solapes de cigüeñal indicados en el paso 1. Sin ellos no puede
  calcularse una necesidad conjunta de atención ni comprobar concurrencias;
  la carga de tapa no resuelve la de las otras familias.
- **Capacidad de apoyos compartidos:** falta sumar las cargas compatibles de
  las tres familias por equipo y disponer de una capacidad de estudio por CMM,
  extracción y demás apoyo aplicable. Los `1.264,4 h/año` de CMM y
  `252,9 h/año` de extracción de tapa son cargas adicionales, no capacidad
  disponible ni carga total. Sin los desgloses de CUL-04 y OP-140 no puede
  cerrarse el margen de esos apoyos.
- **Recepción de cigüeñal:** sigue separada de la recepción común de culata y
  tapa. Antes de agregarla hay que justificar compatibilidad y reparto de
  recursos; hasta entonces mantener recursos separados, sin presumir capacidad
  libre ni sumar las recepciones como si compartieran el mismo puesto.
- **Preparaciones y ocupaciones:** comprobar la hipótesis de agrupación de
  culata y la equivalencia de criterios de carga entre familias, incluido el
  lavado por lote. Si persisten incertidumbres, dar el balance como condicionado
  y mostrar qué márgenes o recuentos cambian; no considerarlo validado.

La base nominal ya utilizada es de 300.000 piezas buenas por familia,
303.461 entradas bajo la hipótesis de calidad, 5.640 h/año y disponibilidad
0,85. Reproducirla y comprobar su aplicación una sola vez; no tratar su
confirmación como un dato todavía ausente. La variabilidad estocástica y la
validación industrial quedan fuera de estos dos pasos.

## Base documental y límites de estos encargos

Usar como referencia el [alcance y criterio de modelado](../docs/criterio-inicial-modelado-evaluacion.md),
las [rutas de fabricación](../docs/rutas-fabricacion.md), el
[diseño de fabricación](../docs/diseno-fabricacion-estudio.md) y los
[recuentos y apoyos de distribución](../docs/distribucion-planta.md).
Consultar selectivamente los registros canónicos siguiendo la
[guía de búsqueda](../docs/busqueda-contexto.md). Los identificadores `.json`
citados en esos documentos pertenecen al almacén SQLite; no se deben recrear
como archivos sueltos.

El [criterio de variabilidad de tiempos](../docs/criterio-inicial-modelado-evaluacion.md#variabilidad-de-los-tiempos-de-fabricación)
sitúa su estudio en la fase estocástica posterior a la verificación determinista,
sin bloquear estos dos pasos ni exigir esperar mediciones de taller. Estos
encargos no seleccionan distribuciones, no ejecutan Montecarlo ni desarrollan la
simulación. Tampoco cierran buffers, transporte o layout, seleccionan equipos,
abren montaje y ensayo del motor ni encargan redacción de la memoria.

Si una carencia exige adoptar una nueva decisión operativa, consultar al alumno
si quiere buscar fuentes que la ratifiquen. No sustituir datos ausentes por
valores inventados ni ampliar el encargo a resolver toda la fase siguiente.

Al ejecutar cada paso, incorporar sus resultados en los registros y documentos
dueños, con las comprobaciones correspondientes. Retirar del plan lo ya
integrado y eliminar este archivo cuando ambos pasos estén completados, sin
dejar una bitácora de ejecución.
