# Criterio inicial de modelado y evaluación

**Estado:** confirmado por el usuario como orientación del
diseño de la planta. El emplazamiento de esta etapa ya tiene cálculo; el resto
de la cadena sigue abierto.

Los ejemplos numéricos del borrador inicial no se adoptan como parámetros.

## Alcance del estudio

La frontera general comprende mecanizado
y control de culata y cigüeñal, componentes comprados, montaje y ensayo del
motor genérico. El bloque motor queda fuera. «Planta de ensamblaje» no reduce
esa frontera. No se asigna marca ni modelo comercial, reales o inventados.

Para el emplazamiento, el usuario delimitó el 2026-10-13 el dimensionado a
culata, cigüeñal y auxiliares, excluyendo montaje y ensayo del motor completo.
La tapa se mecaniza como pieza independiente; su montaje queda fuera de esa
fase. Esta delimitación no cancela la frontera general del TFG. La demanda,
su significado V300000 y el calendario pertenecen a la
[definición del emplazamiento](definicion-emplazamiento.md#escenarios-de-producción).
La fabricación nominal se concreta en el [diseño](diseno-fabricacion-estudio.md)
y las [rutas](rutas-fabricacion.md), sin convertir el CAD en pieza certificada.

## Orientación general

La resiliencia ante averías y el dimensionamiento de buffers constituyen un
foco experimental provisional. Podrán ganar, compartir o perder centralidad a
medida que la evidencia permita formular la pregunta verificable definitiva;
no son todavía el único criterio de diseño ni una hipótesis cerrada.

El caso representará una planta hipotética para un motor genérico, sin asignarle
una marca ni un modelo comercial, reales o inventados. Las piezas, dimensiones,
procesos y parámetros serán representativos y deberán identificarse como
procedentes de una fuente, derivados o supuestos; no se presentarán como datos
de un fabricante concreto. La demanda de estudio del emplazamiento es el
escenario V300000 de la [definición del emplazamiento](definicion-emplazamiento.md).
Está previsto consultar JATO como referencia sobre fabricantes y contexto del
sector. Esa consulta no asignará una marca o modelo al motor genérico. El acceso,
las condiciones de uso y cualquier uso de datos JATO para sustituir ese escenario
siguen pendientes.

Si no se dispone de JATO o de datos industriales utilizables, se emplearán
fuentes públicas, derivaciones y supuestos explícitos. La procedencia y los
límites de cada entrada deben permitir reproducir el caso sin atribuir sus
conclusiones a una planta real. Este criterio no autoriza por sí solo otra recopilación o desarrollo.

La selección de emplazamiento mediante AHP será, si se conserva al concretar el
caso, un bloque previo y acotado. No tendrá la misma profundidad que el diseño y
la evaluación dinámica de la planta.

## Representación del sistema

El futuro modelo abarcará el flujo completo con detalle selectivo. Representará
de forma individual las entidades y reglas que condicionen decisiones de
capacidad, layout, averías, mantenimiento, buffers o transporte, y agregará los
procesos secundarios mediante supuestos explícitos.

El flujo se representará como una red con rutas parcialmente secuenciales,
ramas paralelas y sincronización de componentes en montaje. Los controles de
calidad admitirán rechazos y reprocesos configurables cuando exista evidencia;
si faltan datos, se declarará el supuesto adoptado y su limitación. La
intralogística se vinculará con distancias, tiempos y capacidades coherentes con
el layout, detallando colas, lotes y recursos solo cuando cambien las decisiones.

El número nominal de recursos paralelos se obtendrá primero mediante demanda,
calendarios, takt, cargas y tiempos. La simulación comprobará y
ajustará después esa referencia al incorporar variabilidad, bloqueos, averías y
transporte. Los layouts se tratarán como alternativas físicamente viables que
se comparan bajo métricas comunes; no se promete ahora una optimización global
ni una metaheurística concreta.

### Modelos CAD de culata, cigüeñal y tapa de culata

En el caso base se modelarán en Autodesk Fusion una preforma y una pieza final
representativas para la culata, la tapa de la culata y el cigüeñal del motor genérico. No se les
asignará marca ni modelo comercial ni se presentarán como geometría exacta de un
fabricante: cada dimensión tendrá fuente, derivación o supuesto identificado.
Los archivos editables se versionarán en el repositorio junto con las
exportaciones necesarias y los parámetros derivados, enlazados con la pieza y
revisión de origen.

La simulación de eventos discretos en Python consumirá los parámetros derivados
del CAD; no requerirá ejecutar geometría sólida durante la simulación. Los
tiempos por operación se establecerán con fuentes técnicas o supuestos
explícitos, ya que la geometría por sí sola no determina la duración del
mecanizado. Simio podrá utilizar los modelos para visualización o contraste si
hay licencia disponible y esa integración aporta valor. El trazador sintético
previo no depende de estos modelos.

La definición de operaciones, el uso de Fusion y CoroPlus y el alcance de las
comprobaciones mecánicas se concretan en el
[contexto de la fase de fabricación](diseno-fabricacion-estudio.md#método-de-definición-y-comprobación).

## Simulación, averías y buffers

La dinámica se estudiará mediante simulación de eventos discretos. Montecarlo
designa las réplicas con semillas controladas usadas para estimar incertidumbre,
no un segundo modelo independiente. Las distribuciones se elegirán por fenómeno
y evidencia para llegadas, procesos, transporte, fallos y reparación. Poisson
solo se empleará cuando su variable y sus supuestos sean adecuados.

### Variabilidad de los tiempos de fabricación

**Estado:** la ventana reproducible está en
[campana.py](../scripts/simulacion_estocastica/campana.py). Son 540 entradas
por familia, planta vacía y vaciado, con el parque condicionado y el intervalo
efectivo. No calibra una distribución. El año de 303461 entradas y el
contraste de 9000 quedan fuera del tope de 2000 piezas de esa capa. La
elección de una distribución de planta no bloquea el balance estático ni la
verificación determinista, y no depende de mediciones de taller que este TFG
no contempla obtener.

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

Sobre esa misma ventana y semilla, el contraste estocástico de perfiles de
personal ([`correr_perfiles`](../scripts/simulacion_estocastica/campana.py) y
[contrastar_personal_estocastico.py](../scripts/contrastar_personal_estocastico.py))
conserva intacta la campaña base de diez réplicas y amplía secuencialmente
`S2` desde un piloto de ocho hasta cerrar la semiamplitud marginal al 95 %
por debajo del 5 % en las doce combinaciones `(perfil, familia)`. El cierre se
alcanza en **13 réplicas comunes** (cuello `ilimitado`/`H-RES-01` en cigüeñal:
media `10365,720 s`, semiamplitud `485,170 s`, `4,68 %`). El resultado
verificado se publica en
`data/fabricacion/resultados/contraste-personal-estocastico.json` y se resume
en [dimensionado-plantilla.md](dimensionado-plantilla.md#contraste-estocástico-de-perfiles-candidatos).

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

Python será la plataforma principal del modelo reproducible. Simio queda como
ampliación opcional para contraste o visualización si está disponible y aporta
valor. En Python se usará un diseño híbrido: objetos para entidades con identidad
y estado, y contratos de datos y configuración para entradas, escenarios y
resultados. La biblioteca y las versiones concretas siguen pendientes.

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
decisión definitiva siguen pendientes.

La comparación dinámica usa la ventana ya publicada de 540 entradas por
familia, con planta vacía, vaciado, la semilla 20261116, las rutas y el parque
condicionado de la referencia y el intervalo efectivo. No estima la
probabilidad de alcanzar 300000 piezas buenas al año. Sin datos nuevos, el
modelo puede cambiar el número de unidades de un recurso, el tope de cola, el
coeficiente de ciclo, un fallo explícito y la dotación o agrupación del
personal directo. La campaña base publicada (`campana.correr()`) cambia solo el
coeficiente (0, 0,10 y 0,30) y el fallo explícito de la unidad 0 del centro de
culata, quedando en diez réplicas por encima del 5 % en cigüeñal (`595,864 s`);
el contraste de perfiles (`contraste-personal-estocastico.json`) incorpora
`ilimitado`, `124` (`H-RES-01`), `96` (dedicados) y `89` (polivalencia
intrafamilia) y cierra la semiamplitud marginal al 95 % dentro del 5 % en trece
réplicas comunes. Esa cota es un criterio operativo sobre cada estancia media,
no un umbral de cumplimiento ni la precisión garantizada para diferencias entre
alternativas (el flujo global `rng_ciclos` se desincroniza cuando aparecen
demoras de personal). La forma I o U, descrita en la
[distribución en planta](distribucion-planta.md), todavía no entra en esas
campañas: el transporte permanece nulo y, sin distancias, no se atribuye menor
recorrido ni ventaja económica.

Antes de usar réplicas estocásticas para decidir, el modelo deberá superar casos
deterministas y extremos que comprueben balance de materiales, precedencias,
unidades, ausencia de fallos, buffers nulo y amplio, fallo crítico y capacidad
insuficiente. Las series temporales y trazas de ocupación, estados, producción y
recuperación apoyarán esa verificación; una animación espacial será opcional.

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
la plantilla industrial definitiva y su nómina, las alternativas exactas de
capacidad y layout, la biblioteca y las versiones de simulación, los umbrales,
las réplicas necesarias para distinguir diferencias entre alternativas, la
función económica y la pregunta verificable final.
