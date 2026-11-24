# Criterio de modelado y evaluación

El usuario confirma este criterio como orientación del diseño de la planta.
La [definición del emplazamiento](definicion-emplazamiento.md) recoge el estado de
la comparación. Los [ensayos de simulación](#simulación-averías-y-buffers)
delimitan qué puede evaluarse con el modelo disponible. El
[alcance de la próxima simulación](#alcance-de-la-próxima-simulación)
fija la pregunta y los contrastes de la siguiente fase.

## Alcance del estudio

La frontera general comprende el mecanizado y control de culata, tapa de
culata y cigüeñal, los componentes comprados y el montaje y ensayo del motor
genérico. «Planta de ensamblaje» se refiere a esa frontera general. El bloque
motor queda fuera del estudio. El caso prescinde de marca y modelo comercial.

El programa de emplazamiento abarca las tres familias y sus auxiliares. La
tapa se mecaniza como pieza independiente. Su montaje, el ensamblaje del
motor y su ensayo quedan fuera de esta fase. La demanda V300000, el
calendario y el estado de los encajes se consultan en la
[definición del emplazamiento](definicion-emplazamiento.md#escenarios-de-producción).
La fabricación nominal se concreta en el [diseño](diseno-fabricacion-estudio.md)
y las [rutas](rutas-fabricacion.md), sin convertir el CAD en pieza certificada.

## Orientación general

La resiliencia ante averías y el dimensionamiento de buffers constituyen un
foco experimental provisional. Podrán ganar, compartir o perder centralidad a
medida que la evidencia permita formular la pregunta verificable definitiva;
no son todavía el único criterio de diseño ni una hipótesis cerrada.

El caso representa una planta hipotética para un motor genérico. Cada pieza,
dimensión, proceso y parámetro debe identificar su fuente, derivación o supuesto
sin atribuirlos a un fabricante concreto. La demanda de estudio es el escenario
V300000 de la [definición del emplazamiento](definicion-emplazamiento.md).
Está previsto consultar JATO como referencia sobre fabricantes y contexto del
sector. Esa consulta no asignará una marca o modelo al motor genérico. El acceso,
las condiciones de uso y cualquier uso de datos JATO para sustituir ese escenario
siguen pendientes.

Si no se dispone de JATO o de datos industriales utilizables, se emplearán
fuentes públicas, derivaciones y supuestos explícitos. La procedencia y los
límites de cada entrada deben permitir reproducir el caso sin atribuir sus
conclusiones a una planta real. Este criterio no autoriza por sí solo otra recopilación o desarrollo.

La comparación de emplazamientos mediante AHP es un bloque previo y acotado
del estudio. El diseño y la evaluación dinámica de la planta constituyen el
desarrollo principal.

## Representación del sistema

El modelo disponible representa las tres rutas de fabricación. Para ampliar
su alcance al flujo completo, se detallan las entidades y reglas que condicionan
la capacidad, el layout, las averías, el mantenimiento, los buffers o el transporte.
Los procesos secundarios se pueden agregar con supuestos explícitos.

La representación del flujo completo prevé rutas parcialmente secuenciales,
ramas paralelas y sincronización de componentes en montaje. Las extensiones de
calidad deben permitir configurar rechazos y reprocesos a partir de evidencia
por ruta o supuestos explícitos. La intralogística requiere distancias, tiempos y capacidades
coherentes con el layout. El detalle de colas, lotes y recursos depende de su
efecto en las decisiones.

El [recuento nominal de puestos](distribucion-planta.md#recuento-nominal-de-puestos)
parte de la demanda, el calendario, el takt y las cargas. La simulación permite
contrastar esa referencia con variabilidad, bloqueos y averías. El transporte
vinculado al layout queda pendiente. Las alternativas de layout se compararán
con métricas comunes una vez comprobada su viabilidad física. La optimización
global y la elección de una metaheurística quedan abiertas.

### Modelos CAD de culata, cigüeñal y tapa de culata

La [base CAD](../data/cad/README.md#base-para-las-operaciones-de-mecanizado)
identifica las preformas y la geometría de referencia de culata, tapa y
cigüeñal. Las dimensiones del caso remiten a fuentes, derivaciones o supuestos.
El repositorio conserva las exportaciones necesarias y los archivos editables
disponibles, vinculados a la pieza y a la revisión de origen.

La simulación en Python utiliza los parámetros y tiempos de las rutas, sin
ejecutar geometría sólida. Los tiempos por operación proceden de fuentes
técnicas y supuestos explícitos. La visualización o el contraste en Simio
siguen como opciones sujetas a licencia y utilidad para el estudio. El trazador
sintético funciona con entradas propias.

La definición de operaciones, el uso de Fusion y CoroPlus y el alcance de las
comprobaciones mecánicas se concretan en el
[contexto de la fase de fabricación](diseno-fabricacion-estudio.md#método-de-definición-y-comprobación).

## Simulación, averías y buffers

El estudio usa simulación de eventos discretos. Las réplicas de Montecarlo
estiman incertidumbre con semillas controladas en el mismo modelo. La elección
de distribuciones para llegadas, procesos, transporte, fallos y reparación
depende del fenómeno y de la evidencia. Poisson solo se empleará cuando su
variable y sus supuestos sean adecuados.

### Variabilidad de los tiempos de fabricación

**Estado:** la ventana reproducible está en
[campana.py](../scripts/simulacion_estocastica/campana.py). Son 540 entradas
por familia, planta vacía y vaciado, con el parque condicionado y el intervalo
efectivo. No calibra una distribución. El año de 303.461 entradas por familia y
el contraste de 9.000 por familia superan el tope de 2.000 entradas totales de
esa capa. El balance estático y la verificación determinista pueden avanzar
mientras se elige la distribución de planta. El TFG no contempla obtener
mediciones de taller.

Los tiempos nominales de las [rutas de fabricación](rutas-fabricacion.md)
combinan cálculos, recomendaciones técnicas y supuestos; no constituyen series
de ciclos medidos. Antes del balance corresponde comprobar qué incluye cada
tiempo y corregir inconsistencias relevantes. Adoptar después un nominal como
media de una distribución exigirá declarar esa hipótesis.

Al preparar la fase estocástica se distinguirán la incertidumbre de la media
estimada y la variación entre repeticiones de una misma operación. Se separarán
corte automático, atención manual, procesos por lote y operaciones condicionales,
sin imponer una dispersión común. Averías, preparación, rechazos y formación de
lotes se tratarán sin duplicar efectos incluidos en otras entradas. Las bandas
de sensibilidad del dimensionado no son desviaciones estándar ni intervalos
de confianza.

La distribución de Poisson para recuentos no determina una lognormal de tiempos.
No se ha elegido una distribución ni un coeficiente de variación para la planta.
La ventana aplica, como hipótesis, la lognormal de ciclo ya implementada con
coeficientes 0,10 y 0,30, el mismo coeficiente en todos los tramos, y un fallo
explícito de la unidad 0 del centro de culata desde la residencia en serie de
la culata y durante la carga de modelo de ese puesto. La preparación no varía.
Esos escenarios no separan corte, atención manual, lote y operación
condicional, y no repiten la disponibilidad ni la calidad ya contenidas en el
parque y en el intervalo. Si se encuentran datos externos de operaciones
repetidas, habrá que comprobar su comparabilidad y qué componentes temporales
contienen. Si no son transferibles, el efecto se estudia con escenarios
explícitos, sin presentarlos como calibración de esta planta ni como
variabilidad media de la industria.

Con la semilla 20261116 el caso sin variación termina las 540 piezas de cada
familia a los 38643,838 s. La estancia media es 4269,877 s en culata, 1346,394 s
en tapa y 9144,001 s en cigüeñal. El trabajo en curso medio, con el llenado y
el vaciado, es 59,666, 18,814 y 127,776 piezas. La utilización de reloj del
centro de culata es 0,781621; la del banco, 0,721978; la de la lavadora,
0,642793, y la de metrología, 0,786024. Ese reloj incluye el arranque en vacío
y el vaciado. La campaña alcanza su tope de diez réplicas con una
semiamplitud de 595,864 s para la estancia del cigüeñal con coeficiente 0,30,
por encima del objetivo del 5 %. La estancia media con coeficiente 0,10 es
4351,810 s, 1366,687 s y 9501,056 s. Con 0,30 es 4469,023 s, 1540,545 s y
10418,130 s. La proporción de réplicas cuya estancia no supera la de referencia
es nula en las tres familias con 0,10. Con 0,30 es 1/10 en cigüeñal y nula en
culata y tapa. El fallo ocupa el intervalo
[3854,874, 6539,748) s y la reparación acumulada es 2684,874 s. La absorción
del atraso queda en 26513,787 s, 6594,682 s y 10744,762 s, con déficit final
nulo. El retorno de ritmo por huecos iguales al takt se observa en culata a
los 8008,966 s. En tapa y cigüeñal no se observa: el indicador exige
separaciones idénticas al intervalo y esas salidas van en cestas. El detalle
se reproduce con
`scripts/uv.ps1 run --locked python -m simulacion_estocastica.campana`.
Esta ventana no estima la probabilidad de alcanzar 300000 piezas buenas al año.

El [contraste estocástico de perfiles de personal](dimensionado-plantilla.md#contraste-estocástico-de-perfiles-candidatos)
usa la misma ventana y semilla. Su diseño de réplicas y sus resultados se
describen en el dimensionado de plantilla.

Se conservan dos referencias para orientar esa revisión posterior:

- [Armillotta, *On the role of complexity in machining time estimation*](https://d-nb.info/1230382232/34):
  la regresión se construye sobre tiempos estimados de piezas diferentes. Su
  dispersión y su error de predicción no proporcionan la desviación entre ciclos
  repetidos de una misma operación. Sirve como antecedente sobre estimación de
  tiempos, no como fuente directa de esa desviación.
- [Martinez y colaboradores, *Production Data Set for five-Axis CNC Milling with multiple Changeovers*](https://pmc.ncbi.nlm.nih.gov/articles/PMC12185752/):
  contiene repeticiones y registros de mecanizado y cambios de preparación en
  laboratorio para tres productos. Es un candidato para examinar, separando
  fases comparables; no aporta parámetros ya adoptados para culata, tapa o
  cigüeñal.

### Implementación y comportamiento del modelo

El [dimensionado de plantilla](dimensionado-plantilla.md) reúne las cargas
manuales calculables, los bloques sin datos suficientes y el contrato de fases
de atención. El ensayo sintético comprueba la contención de operarios en un
prototipo separado. [MotorPersonal](../scripts/simulacion_estocastica/personal_planta.py)
ejecuta fases ordenadas con grupos de operarios sobre el motor determinista, y
la cobertura continua `H-RES-01` reserva personal durante todo el ciclo. El
personal directo de producción (fases del catálogo, grupos dedicados o
polivalentes, interrupción y reanudación `preempt-resume` ante averías y
esperas separadas de `sobre_recurso`) ya está integrado en el
[motor estocástico](../scripts/simulacion_estocastica/motor.py), en
[experimentos.py](../scripts/simulacion_estocastica/experimentos.py) y en
[campana.py](../scripts/simulacion_estocastica/campana.py), con resultados
publicados en `data/fabricacion/resultados/contraste-personal-estocastico.json`
y analizados en
[dimensionado-plantilla.md](dimensionado-plantilla.md#contraste-estocástico-de-perfiles-candidatos).
Siguen pendientes la elección de plantilla industrial y su conversión a nómina,
los relevos y turnos (`paradas`), los desplazamientos físicos en polivalencia,
la cola del laboratorio compartido, las leyes generales de fallo (`LeyFallo`) y
la logística asociada al layout.

Python es la plataforma principal del modelo reproducible. Simio queda como
ampliación opcional para contraste o visualización si está disponible y aporta
valor. El diseño en Python combina objetos para entidades con identidad
y estado y contratos de datos para entradas, escenarios y
resultados. Los motores actuales usan `heapq` de la biblioteca estándar y el
muestreo usa NumPy; las versiones del entorno reproducible están en
[uv.lock](../uv.lock). La elección de herramientas para ampliar el modelo sigue
abierta.

Las averías se expresarán mediante tiempos hasta fallo y tiempos de reparación,
con fuentes o escenarios identificados. La espera para recibir mantenimiento se
medirá como KPI y se tratará como restricción que debe minimizarse, sin prometer
que nunca existirán demoras ni convertir la plantilla de mantenimiento en el
problema principal.

Los buffers se evaluarán en puntos candidatos de desacoplamiento. Su capacidad
será discreta y deberá ser compatible con el espacio, la geometría y la
manutención; un cociente simple entre longitud disponible y separación física
solo será una estimación preliminar. Se observarán tanto el bloqueo aguas arriba
como la falta de material aguas abajo. La recuperación tras una avería se medirá
por separado mediante el retorno sostenido del ritmo de producción y la
absorción del atraso o vuelta de la ocupación a una banda de referencia.

## Comparación y evidencia

Las alternativas se filtrarán primero por cumplimiento de demanda, continuidad,
atención de mantenimiento y viabilidad física. Entre las alternativas que
cumplan se harán explícitos los compromisos entre coste, superficie, trabajo en
curso y robustez antes de elegir una configuración. Los umbrales y la regla de
decisión industrial siguen pendientes.

La comparación dinámica usa la ventana ya publicada de 540 entradas por
familia, con planta vacía, vaciado, la semilla 20261116, las rutas y el parque
condicionado de la referencia y el intervalo efectivo. No estima la
probabilidad de alcanzar 300000 piezas buenas al año. Sin datos nuevos, el
modelo puede cambiar el número de unidades de un recurso, el tope de cola, el
coeficiente de ciclo, un fallo explícito y la dotación o agrupación del
personal directo. La semiamplitud objetivo de los contrastes se aplica a cada
estancia media. Para medir diferencias entre perfiles hay que considerar que
el flujo global `rng_ciclos` se desincroniza cuando aparecen demoras de
personal. La forma I o U, descrita en la
[distribución en planta](distribucion-planta.md), todavía no entra en esas
campañas: el transporte permanece nulo y, sin distancias, no se atribuye menor
recorrido ni ventaja económica.

Antes de usar réplicas estocásticas para decidir, el modelo deberá superar casos
deterministas y extremos que comprueben balance de materiales, precedencias,
unidades, ausencia de fallos, buffers nulo y amplio, fallo crítico y capacidad
insuficiente. Las series temporales y trazas de ocupación, estados, producción y
recuperación apoyarán esa verificación; una animación espacial será opcional.

## Alcance de la próxima simulación

**Pregunta verificable.** ¿En qué condiciones sostiene `CUL-01` el ritmo de
63,300 piezas por hora efectiva con 49 centros (`9+20+20`) o con 50
(`9+21+20`), y cuánto cambian el déficit y el tiempo de recuperación al
añadir un centro en `CUL-A` ante demoras y averías? El
[contraste determinista publicado](distribucion-planta.md#capacidad-de-cul-01-con-49-y-50-centros)
ya muestra que ambos parques alcanzan el ritmo con las condiciones nominales
de cunas cerradas. El margen estático de `CUL-A` sube de 1,712 a 58,584 s
de ocupación por entrada. Con 50, el menor margen pasa a `CUL-CIERRES`
(43,998 s por entrada).

### Casos y recursos

- Cruzar ambos parques con los encajes
  [`I-50` y `U-50`](distribucion-planta.md#resolución-del-encaje-dedicado-de-50-centros-i-50-y-u-50).
  Tomar 50 como referencia y usar el subconjunto documentado para 49 sin
  cambiar los pasillos ni las esperas de cada encaje. En los enlaces entre
  amarres, mantener las condiciones comunes del barrido publicado: dos pares
  medio–conductor dedicados, ocho cunas por enlace, 3+1 plazas por extremo
  y 1,5 m/s. El par compartido de `I-50` se contrasta aparte como
  política de servicio. Así se puede atribuir a la geometría el efecto
  medido con la misma dotación.
- Medir el efecto del centro adicional desde la llegada a `CUL-BRUTO` hasta
  la salida de `CUL-CIERRES` con descarga libre. El caso de planta conserva
  la fabricación, el control y la expedición de culatas, tapas y cigüeñales
  desde recepción hasta `ALM-PT` y la salida de expedición. Usar las tres
  rutas para comprobar si las precedencias, lotes, capacidades o recursos
  compartidos afectan a la alimentación o propagan el bloqueo por
  `WIP-CUL-1`, en particular desde el control final `CUL-04`. Agregar los
  demás procesos con supuestos trazables y distinguir las salidas de
  `CUL-CIERRES`, la liberación tras control y la expedición. El transporte
  del resto de la planta queda fuera de este contraste.
- Distinguir las máquinas de cada amarre y sus estados de operación, reglaje,
  espera, bloqueo y parada por el fallo puntual. Representar las fases de
  atención simultánea con el mismo
  [perfil candidato de personal directo](dimensionado-plantilla.md#contraste-estocástico-de-perfiles-candidatos)
  en cada par de corridas. Representar los enlaces `ESP-* ↔ ESP-*`
  y los traslados `módulo ↔ ESP-*`, los soportes locales, las plazas finitas,
  la base y el retorno de cunas vacías. Usar recorridos del grafo para los
  módulos presentes en cada parque y medios finitos en el reparto local.
  Declarar las maniobras, la capacidad de cada soporte local, la dotación
  y las reglas de despacho, con el mismo criterio en ambos parques.
  Se pueden agrupar recorridos por bahía cuando se conserven la
  competencia por medios, los tiempos relevantes, las diferencias entre
  parques y la ocupación de las esperas.
- Quedan ya verificados sobre el encaje espacial tanto el modelo determinista
  entre esperas `ESP-*` (`encaje-espacial-iu.json`) como el contraste ampliado
  sin averías con reparto local sobre el grafo real de pasillos (con un único
  puerto frontal fijo por módulo `8×8 m`), soportes locales finitos, retorno
  cerrado de cunas vacías y `26` operarios en común en `49` y `50` centros de
  `I-50` y `U-50` (`reparto-local-culata.json`, documentado en
  [distribucion-planta.md](distribucion-planta.md)): `I-50` es estable en ambos
  parques con `4` pares locales `(1, 1, 1, 1)` (`6` pares totales), mientras que
  `U-50` satura `ESP-CUL-C-IN -> CUL-CIERRES` con `1` par local (divergiendo a
  `36.000` entradas en `U-50_49`) y se estabiliza al dotar `(1, 1, 1, 2)`
  (`5` pares locales / `7` totales). Queda pendiente como fase inmediata sobre
  esta base de referencia la sensibilidad de `+10 s` en `CUL-A` y la comparación
  con y sin fallo en una máquina de `CUL-A` común a ambos parques, aplicándolo
  tras el llenado inicial y conservando el mismo inicio y duración en cada par
  para medir recuperación de ritmo y absorción de atraso.
  Usar la variación de ciclo como sensibilidad y declarar la magnitud y
  procedencia de las perturbaciones. En el reloj efectivo, el fallo puntual
  representa estrés adicional a la disponibilidad de 0,85 ya incorporada
  en el intervalo de 56,871888 s. Una campaña de fallos
  recurrentes deberá reconciliar calendario, cadencia y disponibilidad para
  contabilizar una sola vez las pérdidas. La alimentación de referencia ya
  se deriva del programa con reserva de calidad.

### Comparación y límites

En el ensayo aislado, alimentar 9.000 piezas y medir en el tramo de
intervalos `[1.000, 8.000)`. El objetivo determinista es alcanzar 7.000
salidas de `CUL-CIERRES` con `Δ WIP = 0`, incluida la cola de entrada. En
las corridas con perturbaciones, medir el caudal por bloques, la evolución
del inventario y el déficit máximo y al cierre. Registrar saturación de
esperas, bloqueo, falta de piezas, demoras por personal o manutención y
retornos de vacías. Ante un fallo, medir por separado la vuelta sostenida al
ritmo y la absorción del atraso respecto a la corrida comparable sin fallo.
Usar bloques compatibles con los lotes e indicar si la recuperación sigue
pendiente al cierre. El vaciado sirve para verificar el balance de piezas
y cunas.

Comparar 50 frente a 49 mediante diferencias por réplica en caudal, déficit,
inventario y recuperación. Alinear las entradas aleatorias por pieza,
operación o recurso según el mecanismo, ya que el orden de eventos puede
cambiar con el parque. Fijar la precisión sobre las diferencias y dimensionar
las réplicas con un piloto. Presentar las condiciones ensayadas en las que
cada parque alcanza el caudal objetivo sin acumulación sostenida, junto con
la incertidumbre de la comparación. Para reconsiderar la referencia de 50,
el parque de 49 debe sostener ese objetivo y recuperar el atraso con
recorridos, atención y perturbaciones justificados. Una decisión industrial
requiere fijar previamente el déficit tolerable y el plazo de recuperación.
[Kim y Nelson, comparación con números aleatorios comunes](https://www.informs-sim.org/wsc03papers/013.pdf).

Usar la ventana de 540 entradas por familia para verificar las interfaces.
Medir la continuidad de las tres rutas en un tramo comparable al ensayo
de 9.000 entradas exige superar el tope actual de 2.000 entradas
totales y comprobar la estabilidad al variar la ventana de medida. Las
conclusiones se limitan al ritmo, al atraso y a la recuperación bajo los
supuestos ensayados. La demanda de 300.000 buenas al año por familia sigue
siendo una referencia de diseño.

Si se omite el reparto local, el modelo sirve como referencia agregada; al
incorporarlo sin averías (`reparto-local-culata.json`) queda ya medida la
suficiencia de las esperas `ESP-*`, las diferencias de congestión local entre
`I-50` (`4` pares locales) y `U-50` (que exige `(1, 1, 1, 2)` = `5` pares locales
para estabilizar `ESP-CUL-C-IN -> CUL-CIERRES` a largo plazo en `49` y `50`
centros), quedando pendiente sobre esa línea base el contraste frente a
perturbaciones (`+10 s` y fallo común en `CUL-A`) para medir el margen real del
centro adicional frente a demoras. Quedan fuera de esta fase la elección global
entre I y U, la elección de parcela, la nómina oficial, la selección comercial
de equipos y la validación física.

## Decisiones todavía pendientes

Siguen pendientes la compatibilidad de cualquier fuente de mercado con el caso
genérico y las condiciones de uso de esas fuentes; no se seleccionará fabricante
ni modelo comercial. La demanda de referencia del emplazamiento y las rutas de
estudio están en la [definición del emplazamiento](definicion-emplazamiento.md)
y en las [rutas de fabricación](rutas-fabricacion.md). Las trece réplicas
comunes del contraste estocástico de personal cierran la semiamplitud marginal
del 5 % en `S2` sobre la ventana de referencia (mientras la campaña base sin
personal conserva diez réplicas). También siguen pendientes los datos y
parámetros de simulación que esa ventana no fija, las distribuciones concretas,
la plantilla industrial definitiva y su nómina, la ratificación documental u OEM
de las hipótesis de estudio del reparto local (soporte local de `2` piezas,
`15 s/pieza` en parada local, `4` pares locales base —o `5` con `(1, 1, 1, 2)` en
`U-50`— y puerto frontal fijo único por módulo `8×8 m`), la campaña con
perturbaciones y fallo común sobre la línea base sin averías, las herramientas para ampliar la simulación, la precisión y las réplicas
necesarias para distinguir diferencias entre alternativas, los umbrales de
decisión industrial y la función económica.
