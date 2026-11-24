# Criterio de modelado y evaluación

El usuario confirma este criterio como orientación del diseño de la planta.
La [definición del emplazamiento](definicion-emplazamiento.md) recoge el estado de
la comparación. Los [ensayos de simulación](#simulación-averías-y-buffers)
delimitan qué puede evaluarse con cada variante del modelo. El
[contraste de continuidad de las tres familias](#contraste-de-continuidad-de-las-tres-familias)
da la referencia para el [contraste con flota y plazas finitas](#capacidad-de-manutención-y-esperas-en-i-50).
La [comparación de parques de CUL-01](#comparación-de-parques-de-cul-01)
conserva el alcance del estudio dedicado de culata.

## Alcance del estudio

La frontera general comprende el mecanizado y control de culata, tapa de
culata y cigüeñal, los componentes comprados y el montaje y ensayo del motor
genérico. «Planta de ensamblaje» se refiere a esa frontera general. El bloque
motor queda fuera del estudio. El motor de referencia es genérico, sin marca
ni modelo comercial.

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
dimensión, proceso y parámetro debe identificar su fuente, derivación o supuesto.
Para diseñar la planta se pueden consultar catálogos y fichas técnicas,
comparar fabricantes y seleccionar modelos comerciales de máquinas, medios de
manutención y otros equipos. La selección se justifica con los requisitos del
caso y el alcance de la evidencia disponible.

La demanda de estudio es el escenario V300000 de la
[definición del emplazamiento](definicion-emplazamiento.md).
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

La campaña estocástica de referencia está en
[campana.py](../scripts/simulacion_estocastica/campana.py). Son 540 entradas
por familia, planta vacía y vaciado, con el parque condicionado y el intervalo
efectivo. Aísla la sensibilidad a la variación de ciclo y a un fallo explícito
del parque agregado. Las políticas de esa campaña dejan el valor por defecto
`transporte_s = 0`, de modo que la pieza pasa al siguiente puesto sin un tiempo
de viaje en el motor. Las maniobras incluidas en los ciclos de las estaciones
siguen computándose. La campaña tiene un tope de 2.000 entradas totales y
sus distribuciones son hipótesis de sensibilidad. El TFG no contempla obtener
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
la integración de la logística del layout en la campaña estocástica.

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

La comparación estocástica usa la ventana ya publicada de 540 entradas por
familia, con planta vacía, vaciado, la semilla 20261116, las rutas y el parque
condicionado de la referencia y el intervalo efectivo. No estima la
probabilidad de alcanzar 300000 piezas buenas al año. Sin datos nuevos, el
modelo puede cambiar el número de unidades de un recurso, el tope de cola, el
coeficiente de ciclo, un fallo explícito y la dotación o agrupación del
personal directo. La semiamplitud objetivo de los contrastes se aplica a cada
estancia media. Para medir diferencias entre perfiles hay que considerar que
el flujo global `rng_ciclos` se desincroniza cuando aparecen demoras de
personal. La [distribución en planta](distribucion-planta.md) queda fuera de
esa campaña de referencia. El contraste de continuidad usa recorridos de
`I-50` para examinar el efecto del tiempo de viaje.

Antes de usar réplicas estocásticas para decidir, el modelo deberá superar casos
deterministas y extremos que comprueben balance de materiales, precedencias,
unidades, ausencia de fallos, buffers nulo y amplio, fallo crítico y capacidad
insuficiente. Las series temporales y trazas de ocupación, estados, producción y
recuperación apoyarán esa verificación; una animación espacial será opcional.

## Contraste de continuidad de las tres familias

El [ensayo de continuidad](../scripts/contrastar_continuidad_fabricacion.py)
compara desde recepción hasta control final de culata, tapa y cigüeñal, con
los 50 centros dedicados de `CUL-01` (`9+21+20`), `TAP-01 E0` y el perfil
de atención `dedicado_96`. Los operarios del centro de culata atienden sus
tres grupos. El caso usa `I-50` como encaje de referencia para los recorridos.
La velocidad de estudio de `1,5 m/s` se toma del reparto local de culata.
Dividir cada distancia por esa velocidad da el tiempo de ida que se aplica
a cada pieza. Los enlaces interiores de `CUL-01` incluyen los tramos medios
entre máquinas y esperas y las idas entre esperas del contraste publicado.
El motor conserva los lotes de proceso, incluidas las cestas de 4 y 36.

Se ejecutan dos nominales, con y sin tiempo de viaje, y tres corridas con
viajes, una por cada parada. Estas últimas retiran una unidad de
`CUL-04`, `TAP-03` u `OP-20` durante `2.684,874 s`, la duración del
escenario S3 usada aquí como estímulo común, a partir de la entrada
`1.800` y sobre el reloj efectivo. Se ensaya la pérdida de una
unidad de control de culata con poco margen y de un puesto único en las
otras dos rutas. La magnitud permite comparar la respuesta a la misma
parada de equipo. Los recursos se eligen por el dimensionado del caso.

Se usan `9.000` entradas por familia separadas `56,871888 s`, serie
que cierra los lotes de 4 y 36 y las preparaciones por 20, 200 y 1.000.
Se mide en `[1.080, 9.000)`, con bloques de 180 intervalos que agrupan
las salidas en cestas. La vuelta al ritmo se registra tras dos bloques
completos posteriores a la reparación con al menos tantas salidas como
el nominal del mismo bloque. La absorción se registra en el primer corte
en el que el saldo acumulado alcanza al nominal y se mantiene en los
cortes restantes, con al menos uno posterior. Si el atraso no se observa
en los cortes, se informa del pico entre eventos y se dejan sin valor los
dos tiempos de recuperación. El vaciado verifica el balance de piezas.

| Familia y puesto averiado | Caudal nominal con viajes (piezas/h efectiva) | WIP nominal en cortes (mín.–máx.) | Déficit máximo (piezas) | Vuelta al ritmo (h) | Absorción del atraso (h) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Culata · `CUL-04` | 63,300 | 78–78 | 7 | 7,79 | 4,94 |
| Tapa · `TAP-03` | 63,396 | 21–37 | 48 | 7,79 | 13,47 |
| Cigüeñal · `OP-20` | 63,308 | 144–193 | 50 | 13,47 | 30,53 |

Los tiempos se miden desde la reparación. La vuelta al ritmo exige
confirmar dos bloques completos y puede registrarse después de que el
saldo haya igualado al nominal, como ocurre en culata. Las tres rutas
acaban la ventana con déficit cero frente al nominal. El cambio de WIP
nominal entre extremos es de 0, −12 y −1 piezas, respectivamente.
Las medias de los cortes de las dos mitades de la ventana difieren en
menos de una pieza por familia. Los viajes suman 214,27 s, 74,87 s y
253,13 s de ida por pieza en las tres rutas y elevan el WIP medio de los cortes
respecto de la variante de traspaso instantáneo. La respuesta de
`OP-20` concentra el mayor atraso y la recuperación más lenta en los
casos ensayados. Esta evidencia orienta la prioridad de revisar ese
puesto dentro de la comparación de continuidad.

El tiempo de ida representa la demora geométrica. La formación de cargas
de transporte, las colas de flota, los retornos de vacíos y el bloqueo por
plazas físicas quedan fuera de este cálculo. El enfriamiento de `OP-80`
carece de tiempo asignado en la ruta. Los resultados son respuestas
condicionadas a estas hipótesis y a una parada por corrida.

El resultado reproducible se guarda en SQLite con el identificador
`data/fabricacion/resultados/contraste-continuidad-fabricacion.json`.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_continuidad_fabricacion.py
```

`--comprobar` verifica la conservación y las asignaciones en cada evento.

## Capacidad de manutención y esperas en I-50

El [contraste de manutención](../scripts/contrastar_manutencion_fabricacion.py)
mantiene el parque, la atención directa, la serie, la ventana de medida y
las tres paradas del contraste de continuidad. Para cada combinación de
plazas y flota, el atraso de una avería se mide frente al nominal de esa
misma combinación. El pico se toma entre eventos y la vuelta al ritmo y la
absorción se miden desde el final efectivo de la reparación. El vaciado
comprueba el balance y queda fuera de los indicadores de recuperación.

Los recorridos se miden en el grafo de `I-50` con las unidades de carga de
la [matriz origen–destino](distribucion-planta.md#intralogística-unidades-de-transferencia-y-matriz-od-manhattan).
Se transportan bandejas o cunas de 4 piezas, bastidores de 12 y cestas de
36 en los tres tramos térmicos. El ciclo de cada par medio–conductor
incluye recogida y depósito de 15 s cada uno, ida cargada y vuelta vacía
al origen, a 1,5 m/s. Los pares se comparten entre culata y tapa para
aluminio, entre recorridos de cigüeñal para acero y entre los tres
recorridos de cesta de 36 para térmico. Se despacha la carga completa
elegible más antigua, con hueco reservado antes de ocupar el medio. El
medio se libera al acabar la vuelta. Cada misión empieza en su origen;
la recolocación entre orígenes y el circuito de portapiezas quedan fuera
del cálculo. Los 15 s se trasladan como hipótesis del ensayo local de
culata. Se aplican entre esperas y se conservan la carga, descarga y
demás fases propias de cada puesto.

| Reserva de estudio en `I-50` | Plazas ensayadas en el caso base | Piezas equivalentes | Pico comprometido nominal / con paradas (piezas) |
| --- | ---: | ---: | ---: |
| `WIP-CUL-1`, salida de `CUL-01` | 6 bandejas | 24 | 8 / 8 |
| `WIP-TAP-1`, antes de `TAP-03` | 6 posiciones de bandeja | 24 | 8 / 24 |
| `WIP-CIG-1`, antes de `OP-20` | 3 bastidores equivalentes | 36 | 24 / 36 |
| `WIP-CIG-2A`, formación para `OP-80` | 2 cestas equivalentes | 72 | 36 / 36 |
| `WIP-CIG-2B`, enfriamiento antes de `OP-90` | 2 cestas | 72 | 36 / 36 |
| `WIP-CIG-3`, antes de `OP-120` | 6 cunas | 24 | 8 / 8 |

El límite cuenta piezas depositadas y plazas comprometidas en viaje. En
un cambio de unidad de carga, las plazas equivalentes expresan capacidad
de inventario. La coexistencia de recipientes y sus maniobras requiere
dimensionado físico. En `WIP-TAP-1` se ensaya una bandeja por cada una
de las seis posiciones de `SUP-02`, sin convertir un bastidor de 12 en
tres posiciones de bandeja. Con la caja de estudio de 1,20 × 1,00 m, una
hilera de seis ocupa 7,20 × 1,00 m y una de tres, 3,60 × 1,00 m. La
comprobación de huella deja pendientes accesos, giros y huecos de maniobra.
La cesta térmica carece de envolvente documentada. Para propagar la falta
de espacio se limitan las esperas inmediatas en los extremos próximos a
las paradas y al horno. El resultado tabula sus topes en piezas. Los
demás extremos tienen espera abierta. Se conserva el retardo interior de
`CUL-01` del contraste anterior. El [reparto local de culata](distribucion-planta.md#reparto-local-de-culata-y-contraste-sin-averías-49-y-50-centros-en-i-50-y-u-50)
aporta el dimensionado de referencia para régimen sin averías, con cuatro
pares de reparto local y dos entre esperas. Esta flota interior queda fuera
de la dotación calculada aquí.

A 63,300 entradas por hora y familia, la carga media de misión equivale
a 2,167 pares ocupados continuamente en aluminio, 2,762 en acero y 0,122
en térmico. Redondear al entero superior da `3 + 3 + 1`. Dimensionar con
un 85 % de cobertura da `3 + 4 + 1`; la simulación se ejecuta sobre reloj
efectivo y con los pares continuamente disponibles. Se ensayan también
los lotes con capacidad abierta, solo flota finita, flota reforzada,
plazas reducidas y una ampliación conjunta en `WIP-CIG-1` y `OP-20:entrada`.
La sensibilidad térmica usa el intervalo de formación de una cesta
(`36 × 56,871888 s`, 34,12 min) como espera tras depósito. En las demás
corridas el enfriamiento queda sin tiempo asignado. Bajo esa sensibilidad,
una plaza se compromete al menos durante `39,83 s` de entrada, `2.047,39 s`
de enfriamiento y `15 s` de recogida para el siguiente tramo. Esto impone
un techo de `61,65 piezas/h` antes de contar la espera de medio.

El bloqueo se mide en horas-máquina de retención tras acabar el proceso.
La inactividad sin lote incluye el margen de capacidad del puesto y la
formación de cesta. También se separa el tiempo en que el puesto está
libre y hay una carga lista para su cadena con hueco de destino pero sin
medio. Las esperas de tramo son horas de reloj y distinguen agrupación,
falta de medio, falta de destino y concurrencia de las dos últimas.
El WIP de ruta se cuenta en los cortes y los máximos de ocupación y
reserva de cada nodo se observan en toda la serie.

### Caudal, bloqueo y recuperación

| Ruta y parada | Caudal nominal / con parada (piezas/h) | WIP nominal / con parada en cortes (mín.–máx.) | Déficit máximo (piezas) | Vuelta al ritmo (h) | Absorción (h) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Culata · `CUL-04` | 63,300 / 63,300 | 98–99 / 98–100 | 6 | 7,79 | 4,94 |
| Tapa · `TAP-03` | 63,444 / 63,444 | 33–54 / 33–70 | 48 | 7,79 | 73,19 |
| Cigüeñal · `OP-20` | 63,300 / 63,300 | 174–239 / 174–263 | 49 | 13,47 | 101,62 |

En el caso base salen `7.920 / 7.938 / 7.920` piezas tanto en nominal
como bajo la parada de cada ruta. Las 18 salidas adicionales de tapa
corresponden a la disminución de inventario entre cortes de la ventana.
El bloqueo de máquina en nominal es nulo. Durante la parada de `TAP-03`
se llenan las seis plazas de `WIP-TAP-1` y el desbarbado `TAP-02`
acumula 1,10 h-máquina de bloqueo. El efecto compartido en culata tiene
un pico transitorio de tres piezas de déficit. La parada de `OP-20`
llena `WIP-CIG-1` y la espera se propaga al almacén de entrada.

En nominal, `WIP-CIG-1 → OP-20` espera 26,65 h de ventana con carga
lista y destino lleno, y 4,05 h con destino disponible y todos los
pares ocupados. Las dos restricciones coinciden otras 11,45 h. `OP-20`
acumula 1,89 h-máquina libre mientras espera una carga lista que tiene
hueco, pero carece de medio. En el grupo compartido de aluminio la misma
coincidencia acumula 7,40 h-máquina en `TAP-02` y 6,58 h-máquina en
`CUL-02`. La ocupación nominal de la flota es del 72,26 % en aluminio,
69,15 % en acero y 12,25 % en térmico.

### Dotación y reservas que pasan a comprobación de encaje

- **Acero.** Con tres pares, el caudal nominal es de 63,292 piezas/h y la
  ocupación sube al 92,19 %. Tras la parada de `OP-20`, quedan dos piezas
  de déficit al cierre. Cuatro pares cierran ese déficit y reducen de
  3,07 a 1,89 h-máquina la inactividad nominal de `OP-20` con carga lista
  y sin medio. El tiempo desde el que el déficit deja de superar dos
  piezas baja de 78,87 a 30,53 h. Retener cuatro pares de acero en la
  dotación de estudio.
- **Recuperación.** `OP-20` sigue siendo la prioridad entre las tres
  paradas. Con `3 + 4 + 1`, el déficit deja de superar dos piezas desde
  las 30,53 h en `OP-20` y las 13,47 h en `TAP-03`. El criterio estricto
  de saldo cero sostenido se confirma más tarde porque reaparecen
  diferencias de una o dos piezas. Con `4 + 5 + 1` el criterio estricto
  se cumple a las 30,53 h y 13,47 h, respectivamente. El refuerzo adicional
  reduce esperas de transporte. Su justificación como dotación permanente
  depende del plazo y del déficit residual admisibles y de comprobar más
  fases de parada. El margen de dos piezas es una lectura de sensibilidad.
- **Plazas.** Duplicar `WIP-CIG-1` y la espera inmediata de `OP-20` reduce
  de 26,65 a 7,31 h la espera nominal de `G-02` por falta exclusiva de
  hueco. La absorción estricta sigue en 101,62 h y reaparecen diferencias
  de hasta ocho piezas después de la primera recuperación. Las paradas
  ocupan las 36 piezas equivalentes de `WIP-CIG-1` y las 24 de `WIP-TAP-1`.
  Conservar ambas reservas de estudio. Reducir todos los WIP a una
  posición por recinto da las mismas salidas nominales con enfriamiento
  sin tiempo asignado. Ese caso solo comprueba régimen sin paradas.

Con los 34,12 min de sensibilidad térmica, una plaza en `WIP-CIG-2B`
da 57,897 piezas/h y hace crecer el inventario de cigüeñal en 676 piezas
durante la ventana. La falta de hueco retiene `OP-80` durante 91,03
h-máquina y `OP-70` durante 79,54. Dos plazas dan 63,268 piezas/h, un
aumento de 4 piezas respecto al corte inicial y bloqueo nulo. La ocupación
comprometida alcanza 72 piezas. Reservar dos posiciones de cesta en el
encaje de `WIP-CIG-2B` para esta sensibilidad y comprobar su huella y el
tiempo de enfriamiento antes de cerrar el dimensionado físico.

El resultado reproducible se guarda en SQLite con el identificador
`data/fabricacion/resultados/contraste-manutencion-fabricacion.json`.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_manutencion_fabricacion.py
```

## Comparación de parques de CUL-01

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
  (`5` pares locales / `7` totales). El contraste de continuidad de las tres
  familias ya está hecho y precede a este ensayo. La siguiente unidad aplica,
  tras el llenado inicial, la misma parada en una máquina de `CUL-A` presente
  en los parques de 49 y de 50, en `I-50` y en `U-50`. Se miden por separado
  la vuelta al ritmo y la absorción del atraso, frente a la corrida comparable
  sin fallo. La dotación local de partida es la que ya estabiliza el ensayo
  largo: `(1, 1, 1, 1)` en `I-50` y `(1, 1, 1, 2)` en `U-50`. La duración se
  toma del estímulo común S3, `2.684,874 s`, ya usado sobre `CUL-04`, `TAP-03`
  y `OP-20`, y se declara aquí como hipótesis de estudio para una máquina de
  `CUL-A`: no es un tiempo de reparación medido de ese centro. No se apila el
  recargo de `+10 s` ni se abre una campaña de fallos recurrentes.
  El [contraste agregado de ciclos](distribucion-planta.md#capacidad-de-cul-01-con-49-y-50-centros)
  ya recoge la sensibilidad de `+10 s`. Se volverá a ensayar si se identifica
  una ocupación adicional de CNC independiente del reparto modelado.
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

La campaña estocástica de 540 entradas por familia sirve como referencia
del parque agregado. El contraste determinista de continuidad emplea la
serie común de 9.000 entradas por familia. La demanda de 300.000 buenas al
año por familia sigue siendo una referencia de diseño.

Si se omite el reparto local, el modelo sirve como referencia agregada; al
incorporarlo sin averías (`reparto-local-culata.json`) queda ya medida la
suficiencia de las esperas `ESP-*`, las diferencias de congestión local entre
`I-50` (`4` pares locales) y `U-50` (`5` pares locales con refuerzo en
`ESP-CUL-C-IN -> CUL-CIERRES` para ensayar ambos parques con la misma
dotación estable). La siguiente unidad mide el margen del centro adicional con la parada S3 de `2.684,874 s`
en una máquina de `CUL-A` común a 49 y 50. Quedan fuera de esta fase la elección global
entre I y U, la elección de parcela, la nómina oficial, la selección comercial
de equipos, el encaje físico, el tiempo de enfriamiento y la validación física.

## Decisiones todavía pendientes

Siguen pendientes la compatibilidad de las fuentes de mercado con la demanda
del caso genérico y sus condiciones de uso. La demanda de referencia y las
rutas de estudio están en la [definición del emplazamiento](definicion-emplazamiento.md)
y en las [rutas de fabricación](rutas-fabricacion.md). Las trece réplicas
comunes del contraste estocástico de personal cierran la semiamplitud marginal
del 5 % en `S2` sobre la ventana de referencia (mientras la campaña base sin
personal conserva diez réplicas). También siguen pendientes los datos y
parámetros de simulación que esa ventana no fija, las distribuciones concretas,
la plantilla industrial definitiva y su nómina, la ratificación documental u OEM
de las hipótesis de estudio del reparto local (soporte local de `2` piezas,
`15 s/pieza` en parada local, `4` pares locales base —o `5` con `(1, 1, 1, 2)` en
`U-50`— y puerto frontal fijo único por módulo `8×8 m`), la respuesta a un
fallo común de `CUL-A` para comparar los parques de 49 y 50, la precisión y las réplicas
necesarias para distinguir diferencias entre alternativas, los umbrales de
decisión industrial y la función económica.
