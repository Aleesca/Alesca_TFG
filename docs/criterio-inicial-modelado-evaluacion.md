# Criterio inicial de modelado y evaluación

**Estado:** confirmado por el usuario el 2026-09-24 como orientación del
diseño de la planta. El emplazamiento de esta etapa ya tiene cálculo; el resto
de la cadena sigue abierto.

Los ejemplos numéricos del borrador inicial no se adoptan como parámetros.
El trabajo de campo de procesos de 2025 no transfiere al caso el apoyo móvil,
el soporte de rodamiento, sus máquinas, tiempos ni costes, ni continúa su
modelo de secuenciación. Si se cita, se contrasta el PDF original.

## Alcance del estudio

La frontera general, confirmada en septiembre de 2026, comprende mecanizado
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
conclusiones a una planta real. Este criterio fue confirmado el 2026-09-24
y precisado el 2026-10-01; no autoriza por sí solo otra recopilación o desarrollo.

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

### Modelos CAD de culata y cigüeñal

En el caso base se modelarán en Autodesk Fusion una preforma y una pieza final
representativas para la culata y el cigüeñal del motor genérico. No se les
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
y en las [rutas de fabricación](rutas-fabricacion.md). También siguen pendientes
los datos y parámetros de simulación, las distribuciones concretas, las
alternativas exactas de capacidad y layout, la biblioteca y las versiones de
simulación, los umbrales, las réplicas, la función económica y la pregunta
verificable final.
