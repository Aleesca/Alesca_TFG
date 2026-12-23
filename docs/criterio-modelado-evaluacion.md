# Criterio de modelado y evaluación

El usuario confirma este criterio como orientación del diseño de la planta.
La [definición del emplazamiento](definicion-emplazamiento.md) recoge el estado de
la comparación. Los [ensayos de simulación](#simulación-averías-y-buffers)
delimitan qué puede evaluarse con cada variante del modelo. El
[contraste de continuidad de las tres familias](#contraste-de-continuidad-de-las-tres-familias)
da la referencia para el [contraste con flota y plazas finitas](#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales).
El [cierre del parque de CUL-01](#cierre-del-parque-de-cul-01) fija la
referencia del estudio dedicado de culata.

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
[definición del emplazamiento](definicion-emplazamiento.md#programa-de-producción-vigente-v300000).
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

El escenario de demanda vigente (`V300000`) se detalla en la
[definición del emplazamiento](definicion-emplazamiento.md#programa-de-producción-vigente-v300000),
apoyado en fuentes públicas, derivaciones y supuestos explícitos. La procedencia
y los límites de cada entrada deben permitir reproducir el caso sin atribuir sus
conclusiones a una planta real. Este criterio no autoriza por sí solo otra
recopilación o desarrollo.

La [comparación de emplazamientos por notas ponderadas](definicion-emplazamiento.md#estado-de-la-decisión)
es un bloque acotado del estudio. El diseño y la evaluación dinámica de la
planta constituyen el desarrollo principal.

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
interno vinculado al layout ya está modelado y evaluado de forma determinista
para `I-45` y `U-45` comerciales en este mismo documento
([contraste simétrico `I-45` y `U-45`](#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)).
El [piloto por ventanas](#piloto-integrado-por-ventanas-y-capacidad-anual)
integra la manutención de `U-45` en el modelo estocástico; el tráfico en
pasillo se evalúa en [intralogística automatizada](intralogistica-automatizada.md#encaje-de-la-manutención-en-u-45),
quedando fuera del alcance digital el diseño de detalle de contenedores y la
certificación física en nave. El usuario ha fijado
`U-45` comercial como configuración de referencia para cerrar el estudio.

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

### Contraste Monte Carlo sobre reloj nominal con `LeyFallo` operativa

El modelo avanza el reloj de fallo solo durante la ocupación de la máquina
y reanuda la fase tras la reparación. La exposición se define por recurso.
Los puestos manuales conservan `f = 0,85`. El takt de entradas es
`66,908104 s`, con disponibilidad técnica y OEE diagnóstico tratados aparte.
Las hipótesis de disponibilidad están en
`data/fabricacion/fuentes/metricas-disponibilidad-proceso.json`.

El [contraste de disponibilidad](../scripts/simulacion/contrastar_disponibilidad_estocastica.py)
compara 540 entradas por familia sobre el parque comercial y sus sensibilidades.
Para `U-45-COM`, el plazo de referencia se cumplió en 10 de 12 réplicas a
`A_T = 99,6 %`, 10 de 12 a `98,0 %` y ninguna a `95,0 %`. En el ensayo puntual
de 45 min de `OP-20`, el buffer alcanzó 41 de sus 48 piezas. La decisión de
parque se desarrolla en [distribución](distribucion-planta.md#parque-de-partida-para-el-inventario-comercial).

Consulta comparativas, réplicas y paradas en
`data/fabricacion/resultados/contraste-disponibilidad-estocastica.json`, con
`/ensayos_parada_puntual` para este último caso.

### Campaña larga continua de 18.000 entradas por familia en `U-45-COM`

El [productor](../scripts/simulacion/contrastar_disponibilidad_estocastica.py) usa
`--modo largo` para simular dos ciclos de preparación de 9.000 entradas por
familia con un solo arranque. Conserva colas y estados y mide el segundo ciclo
antes del vaciado. Usa el reloj nominal y tres mantenedores.

- `R0` reproduce el determinista. A `99,6 %` y `98,0 %` el segundo ciclo
  llega a régimen estable, cerca de `53,8 pz/h` por familia.
- A `95,0 %` aparecen deriva, cola de mantenimiento y un caudal de unas
  `46 pz/h`. La campaña describe un horizonte finito con tres mantenedores.
- Con hasta 24 réplicas, el caso base alcanza la meta de semiamplitud del
  IC95 del 5 % para nueve de los diez indicadores principales; queda por
  encima el P95 de estancia de tapa. A `98,0 %` la cumplen los caudales, pero
  quedan por encima algunos indicadores de estancia, incluida la media de tapa
  y los P95 de cigüeñal y tapa.

La serie, cortes, métricas de precisión y vaciado están en
`data/fabricacion/resultados/contraste-disponibilidad-estocastica-largo.json`.
Para la contención de personal, consulta
[la campaña correspondiente](dimensionado-plantilla.md#contraste-continuo-de-18000-entradas-por-familia-en-u-45-com).

Para estudiar la repetibilidad de tiempos, el
[dataset de Martinez y colaboradores](https://pmc.ncbi.nlm.nih.gov/articles/PMC12185752/)
aporta repeticiones de laboratorio sujetas a comprobar su comparabilidad. La
[regresión de Armillotta](https://d-nb.info/1230382232/34) estudia tiempos de
piezas distintas.

### Implementación y comportamiento del modelo

El [dimensionado de plantilla](dimensionado-plantilla.md) reúne las cargas
manuales calculables, los bloques sin datos suficientes y el contrato de fases
de atención. El ensayo sintético comprueba la contención de operarios en un
prototipo separado. [MotorPersonal](../scripts/simulacion/simulacion_estocastica/personal_planta.py)
ejecuta fases ordenadas con grupos de operarios sobre el motor determinista, y
la cobertura continua `H-RES-01` reserva personal durante todo el ciclo. El
personal directo de producción (fases del catálogo, grupos dedicados o
polivalentes, interrupción y reanudación `preempt-resume` ante averías y
esperas separadas de `sobre_recurso`) ya está integrado en el
[motor estocástico](../scripts/simulacion/simulacion_estocastica/motor.py), en
[experimentos.py](../scripts/simulacion/simulacion_estocastica/experimentos.py) y en
[campana.py](../scripts/simulacion/simulacion_estocastica/campana.py), con resultados
publicados en `data/fabricacion/resultados/contraste-personal-estocastico.json`
y analizados en
[dimensionado-plantilla.md](dimensionado-plantilla.md#contraste-estocástico-de-perfiles-candidatos).
El [piloto integrado por ventanas](#piloto-integrado-por-ventanas-y-capacidad-anual)
incorpora la cobertura operativa por turno al flujo de las tres familias.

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

El [contraste de configuraciones](distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)
recoge los criterios de la decisión adoptada. Las demás configuraciones quedan
descartadas. El cumplimiento de la demanda y la continuidad de `U-45` comercial
se recogen en el [cierre de capacidad](#cierre-de-capacidad-de-u-45-com-para-v300000). Los costes tienen su
[documento](costes-fabricacion.md).

Antes de usar réplicas estocásticas para decidir, el modelo deberá superar casos
deterministas y extremos que comprueben balance de materiales, precedencias,
unidades, ausencia de fallos, buffers nulo y amplio, fallo crítico y capacidad
insuficiente. Las series temporales y trazas de ocupación, estados, producción y
recuperación apoyarán esa verificación; una animación espacial será opcional.

## Contraste de continuidad de las tres familias

El [ensayo](../scripts/simulacion/contrastar_continuidad_fabricacion.py) aplica el parque
de 116 puestos y el perfil `dedicado_86` con traslados fijos del encaje `I-45`.
Usa 9.000 entradas por familia y mide `[1.080, 9.000)`. Compara el nominal con
y sin viajes y la pérdida de una unidad en `CUL-04`, `TAP-03` u `OP-20`
durante `2.687,067 s`.

Las tres rutas alcanzan saldo cero frente al nominal en la ventana. En este
ensayo, `OP-20` tarda más en absorber el atraso. Los viajes representan
tiempo de ida, calculado a `1,5 m/s`, y el modelo conserva los lotes de
proceso. La flota, los retornos, el bloqueo por plazas y el tiempo de
enfriamiento se tratan en los contrastes posteriores.

Los resultados completos están en
`data/fabricacion/resultados/contraste-continuidad-fabricacion.json`.
Usa `--comprobar` para verificar el balance y las asignaciones en cada evento.

### Enfriamiento forzado en WIP-CIG-2B

Para `OP-80 → WIP-CIG-2B → OP-90` se adopta **enfriamiento forzado en aire de
60 min**. La estimación de orden de magnitud para 42CrMo4 (de 180 °C a
40 °C con ambiente a 22 °C) daba 39–55 min con ventilación forzada y 108–162 min
en aire en calma. El contraste comercial reserva **3 cestas (108 piezas)
en 40 m²**. El cálculo emplea una masa aproximada de 28,5 kg antes del
rectificado, `c_p ≈ 470 J/(kg·K)`, área efectiva de unos 0,25 m² y
`Bi ≈ 0,012`. Se estima `h ≈ 35–50 W/(m²·K)` con ventilación y 12–18 en
aire en calma. Tres cestas dejan margen sobre la ocupación media de 1,79
con un intervalo de 34,12 min. La comprobación espacial usa la envolvente
del horno comparador `Nabertherm W 2200` (1,00 × 2,25 m por cesta).
La validación térmica y de acceso con la cesta ofertada queda fuera del alcance
digital al no haberse consultado a fabricantes.

## Contraste simétrico de continuidad y manutención en `I-45` y `U-45` comerciales

El [contraste](../scripts/simulacion/contrastar_manutencion_comercial_iu.py) vigente
cubre solo `U-45`. La comparación con `I-45` es un registro cerrado. Ambos grafos
usaron el mismo parque, takt nominal, perfil `dedicado_86` y unidades de
transferencia de 4, 12 o 36 piezas, con `15 s` de recogida y otros `15 s` de
depósito por misión. El contraste vigente toma `40 s` y deposita en `30 s` con los
AGV de taller, los máximos de la ficha del MiR1200
([intralogística](intralogistica-automatizada.md#encaje-de-la-manutención-en-u-45)),
y conserva `15 s` en el eje térmico. La ida va cargada y el retorno a `1,5 m/s`.
El destino se reserva antes de ocupar el medio.

- En el registro cerrado, ambos layouts operaban sin bloqueo nominal con 13 pares
  totales en base o 12 en mínima, incluidos los seis locales de culata. Con los
  tiempos de ficha, `U-45` necesita `16` en base y en mínima
  (`#/layouts/U-45/flota_total_con_cul01_local`).
- `U-45` usa `4+5+1` pares de línea en base (`#/layouts/U-45/flota_base_85`). Las cuatro plazas de `WIP-CIG-1`
  acotan el atraso ante el paro de `OP-20`. Tres cestas en `WIP-CIG-2B`
  eliminan la espera por destino en `G-07` que aparece con dos.
- Las cinco paradas se ensayan por separado. El conflicto dinámico entre
  vehículos y el circuito de portapiezas se contrastan aparte en
  [intralogística automatizada](intralogistica-automatizada.md#encaje-de-la-manutención-en-u-45),
  quedando la simulación multi-vehículo continua con relevos y auxiliares fuera
  del alcance digital del TFG.

Flotas, cargas, buffers y paradas de ambas alternativas en
`data/fabricacion/resultados/contraste-manutencion-comercial-iu.json#/layouts`,
según la copia del almacén del commit `e183a78`.
La [decisión espacial](distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)
combina ese resultado con distancias, frentes y superficie exterior.

## Cierre del parque de CUL-01

Se adopta el [parque de 45 centros dedicados (`8+19+18`)](distribucion-planta.md#capacidad-de-cul-01-con-44-y-45-centros)
validado bajo **VDI 3423 y DES** como referencia de diseño y presupuesto para los
estudios de fabricación e implantación (conservando los antecedentes de `48/50`
centros para trazabilidad histórica). El [contraste de CUL-A](distribucion-planta.md#parada-puntual-en-cul-a)
reúne el margen de capacidad y la respuesta a la parada puntual. El flujo de las
tres familias desde recepción hasta control final se estudia en el
[contraste de continuidad](#contraste-de-continuidad-de-las-tres-familias)
y el [modelo de manutención](#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales).

## Configuración de referencia y límites de la simulación

Con los resultados de geometría comercial y manutención queda consolidada
**`U-45` comercial (`193,0 × 125,2 m`, `116` puestos base + `OP-95` +
`OP-20-RES`)** como
[configuración interior de referencia](distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)
para la fase siguiente de detalle conforme a `VDI 5200 Blatt 1`. Tanto
`U-45-COM` como el antecedente comparado `I-45-COM` (`204,6 × 116,2 m`) se
calcularon sobre el mismo parque y reloj nominal (`66,908104 s/entrada`).
El contraste de layouts empleó `13` pares de manutención en base. El parque
y la plantilla operativos se desarrollan en el [dimensionado de intralogística
automatizada](intralogistica-automatizada.md).
La demanda es una hipótesis del caso genérico. Su alcance y las rutas de
estudio están en la [definición del emplazamiento](definicion-emplazamiento.md)
y en las [rutas de fabricación](rutas-fabricacion.md). La campaña larga continua
de `18.000` entradas por familia sobre `U-45-COM` cierra la verificación en dos
ciclos de preparación (`contraste-disponibilidad-estocastica-largo.json` y
`contraste-personal-estocastico-largo.json`, conservando las corridas de `540`
entradas como antecedente identificado), dejando explícitas las cotas de
precisión en `A996_base` y `A980_ZF` y la deriva de horizonte finito de `A950_estres` con `3`
mantenedores (cuya sensibilidad con más mantenedores queda reservada para otro
contraste). El montaje y ensayo del motor, la validación industrial y la
calibración en taller quedan fuera del estudio. La [evaluación económica](costes-fabricacion.md)
se refiere a `U-45` comercial.

### Piloto integrado por ventanas y capacidad anual

El [piloto](../scripts/simulacion/piloto_integrado_u45.py) admite una pieza de cada
familia cada `66,908104 s` (`53,805 pz/h` por familia). Cuenta las salidas
liberadas, el material en curso y las retenciones por auditoría. Comprueba el
balance por familia en cada corte y concilia el vaciado, incluidos los
medios y las plazas de manutención. El vaciado queda fuera de la medida de
caudal sostenido y de la recuperación tras avería.

- **Producción y personal.** El piloto mantiene la posición y la tarea del
  puesto cuando cambia la persona. El sustituto habilitado debe llegar y
  recibir la tarea antes de la salida. Una intervención puede cruzar la
  pausa sin liberar antes el recurso ni repetir el viaje. Siguen contando
  carga, descarga, preparación, control y desplazamientos. Los dos puestos
  de lavado conservan su dotación sin retirar a nadie de producción de culata.
- **Manutención.** Flota comercial `4 Al + 5 Fe + 1 térmico`, lotes, retornos
  y plazas finitas del contraste comercial. Los seis enlaces de `CUL-01`
  operan en `pool` de seis vehículos con cunas `2 pz`/`4 pz`, tres plazas por
  extremo `ESP-*` y existencias finitas de soportes (`8/19/18`) verificadas en
  [intralogística automatizada](intralogistica-automatizada.md#verificación-des-de-seis-enlaces-con-soportes-y-tráfico-en-8-cruces-crn).
- **Averías.** Parada puntual de `OP-20` a la hora `32`, con `45 min` de
  reparación más el desplazamiento de mantenimiento del caso comercial.
  Las sensibilidades `A996_base` y `A980_ZF` conservan las leyes de la
  campaña larga y `CV = 0,05`. El modelo del cierre anual distingue además la
  cola común de tres polivalentes de la cobertura efectiva por especialidad
  (`mec`, `elec`, `poli`, reparto `70/30`) y el preventivo interno L–V
  (`4.223,5 h/año` en `cobertura-turno-u45.json`). La máquina reanuda la
  fase que se interrumpió y el desplazamiento de ida y vuelta consume tiempo
  de correctivo salvo en la lectura contractual equivalente.
- **Laboratorio.** Un técnico y un equipo por tipo, con extracción Al y Fe
  separada, tiempos y frecuencias de
  [SUP-03](distribucion-planta.md#carga-de-laboratorio-para-el-estudio).
  Se agrega la atención humana al inicio del ensayo con el margen del
  `15 %` y el equipo termina por su cuenta. Se lanza el muestreo con la
  primera pieza de la serie periódica y se retiene a la salida de línea
  cuando su resultado sigue pendiente. Se supone conformidad y espacio
  disponible para la retención. Para `CUL-03` se usa una serie común de
  `300` piezas y los muestreos con dos puntos de origen se imputan al
  último. La hipótesis no fija el tamaño del lote industrial ni modela
  no conformidades, retornos o consumo de muestras destructivas.

El ensayo inicial sin personal dedicado a lavado y con colas sin acotar
(ya no reproducible tras aplicar `COLA_MAX_ABIERTAS`) mostró deriva en `CUL-03`
y motivó el paso a la separación de los dos puestos de lavado.

### Cobertura continua y alcance de la comparación

Durante las ocho horas deben coincidir los 80 puestos del
[reparto](../scripts/plantilla/reparto_u45.py) (`DOTACION`). Son 41 en culata,
dos en lavado, ocho en recepción común de aluminio y trece en tapa. En cigüeñal
se necesitan cuatro en OP-20/60/110, siete en OP-10/120/130/140, tres en
OP-30–50/100 y dos en OP-70/80/90, incluido el puesto térmico. La cobertura
debe mantener también el laboratorio, la manutención y la capacidad de
intervención de un mecánico, un eléctrico y dos polivalentes de `cov4`.
El [cuadrante](dimensionado-plantilla.md#cuadrante-anual-por-rol) debe justificar
las competencias y las coincidencias, también en las entregas entre turnos.
Los relevistas cuentan en nómina sin añadir máquinas ni puestos productivos.

La ocupación se mide sobre horas de puesto abierto. La pausa personal cubierta
no reduce esas horas. La espera de una máquina por una persona ocupada,
la falta de alimentación y el bloqueo por falta de espacio son pérdidas de
flujo. Se distinguen del tiempo de reparación, de la espera de mantenimiento
y del cierre de calendario. Una baja sin sustitución reduce la dotación
efectiva del turno. Para atribuirle pérdida de producción se compara con el
mismo turno sin baja, sin sumar tiempos simultáneos de distintas máquinas.

El contraste histórico de pausas (`comparacion-cobertura-continua-u45.json#/casos`,
script retirado) queda como registro de trazabilidad frente a la cobertura
continua vigente. Para aislar la falta de material,
el [contraste de reposición](../scripts/simulacion/comprobar_reposicion_u45.py)
introduce cortes de suministro (`con_desabastecimiento`). El retraso de una
entrega puede absorberse con existencias. Ni ese retraso ni el tiempo
bloqueado se convierten directamente en piezas perdidas.

El [nivel 1 con cobertura continua](../scripts/simulacion/ensayar_capacidad_reparto_u45.py)
(`--continua`) queda en `data/fabricacion/resultados/capacidad-cobertura-continua-p08.json`.
Las bajas del mismo ensayo se publican con
[`ensayar_capacidad_cobertura_bajas_u45.py`](../scripts/simulacion/ensayar_capacidad_cobertura_bajas_u45.py).
Sostiene `54,5 pz/h` y alcanza la reserva en las tres familias. Tapa sigue
siendo la más ajustada, con media `55,798 pz/h` y mínimo `55,429 pz/h`
(`/resumen_por_familia`). El mismo ensayo con las bajas del escenario de
plazo (`capacidad-cobertura-continua-bajas-u45.json`) también sostiene la
admisión y la reserva; el mínimo de tapa baja a `55,286 pz/h`.

El [contraste anual vigente](../scripts/simulacion/validar_plazo_cobertura_continua_u45.py)
repite las doce trayectorias de referencia con cobertura continua
(`plazo-cobertura-continua-u45.json#/casos`). Las seis sin bajas liberan los
cupos con al menos `51,58 h` de margen. Las seis con bajas también cumplen,
con un mínimo de `49,32 h` (reparto 70 %, semilla `20261132`). En las doce
la cola de `CUL-02` no pasa de cuatro piezas y la espera de `ALM-ENT` cabe
en las 300 piezas netas. El máximo con bajas es `144` piezas
(`#/casos/c54.5_cov4_r100_s20261131_bajas`). El preventivo `cov4` ejecuta
`4.148,5 h`. En un caso sin bajas la ocupación directa deja la pausa en
cero y el disponible en `31,3 %` (`/ocupacion/total_directos`).

La comparación emparejada histórica (`comparacion-cobertura-plazo-u45.json`,
script retirado) se ejecutó con la semilla `20263001` y reparto mecánico del
100 %: con cobertura continua el margen subió de `50,77 h` a `53,03 h` sin bajas
y de `47,50 h` a `50,83 h` con bajas. Esa semilla solo sirve de trazabilidad
entre calendarios; el motor vigente ejecuta únicamente cobertura continua.

Con cobertura continua quedan vigentes: la comparativa de repartos en saturación
([`ensayar_capacidad_reparto_u45.py`](../scripts/simulacion/ensayar_capacidad_reparto_u45.py)
sin opciones, `ensayo-capacidad-reparto-continua-u45.json`), el nivel 1 del reparto adoptado
sin y con bajas (`capacidad-cobertura-continua-p08.json` y
`capacidad-cobertura-continua-bajas-u45.json`), el corte anual
(`plazo-cobertura-continua-u45.json`), las ausencias largas y de causa común
(`plazo-ausencias-u45.json`, que también corre con cobertura continua y toma
referencia de `plazo-cobertura-continua-u45.json`) y los cortes de suministro
(`reposicion-cobertura-continua-u45.json#/margen_por_corte`) y el balance de
reposición por consumo real (`reposicion-consumo-real-u45.json`).

Quedan únicamente como antecedentes históricos congelados (solo lectura; el
código actual opera exclusivamente en cobertura continua y protege esos
registros frente a sobrescritura, sin capacidad de regenerar el régimen antiguo
de ocho oleadas): `ensayo-capacidad-reparto-u45.json`, `plazo-reparto-u45.json`,
`reposicion-u45.json` y `cola-ocupacion-u45.json` (`54,1 pz/h`), los balances
de diseño `ajuste-minimo-u45.json` y `cierre-capacidad-u45.json`, los ensayos
exploratorios de `piloto_integrado_u45.py`, el estudio de una máquina menos
(`ensayo-parque-minimo-u45.json`, no repetido por coste de cómputo) y la
campaña de `299` años (`fiabilidad-plazo-u45.json`, no relanzada; fuera de
alcance). El ensayo anual
sin cortes sigue suponiendo preformas disponibles y no acredita por sí solo el
servicio de almacén ni las entregas intermedias al cliente.

### Cómo se contrasta el reparto

Antes de simular, las pruebas rápidas y un caso mínimo con escritura comprueban
el circuito completo (nivel 0). Los cambios de personal, zonas, admisión y
buffers se comparan juntos en saturación (nivel 1). Con el diseño elegido se
simula el calendario completo (nivel 2), también si cambian cupos, calendario
o plazo. Recalcular costes o el cuadrante con las mismas entradas del DES no
requiere repetir el año.

Los cupos del [cierre](../scripts/simulacion/dimensionar_ajuste_minimo_u45.py)
divididos por las horas abiertas dan un mínimo teórico por familia. No incluyen
el tiempo de vaciado. El objetivo es aumentar las horas disponibles tras
entregar los cupos y reservar el retraso de flujo. Las 48 h son una referencia
de mejora de seis turnos. El límite de espera depende de los huecos libres
en [ALM-ENT](distribucion-planta.md#ampliación-del-programa-de-emplazamiento-por-la-tapa)
y de las piezas por bastidor.

El [ensayo de capacidad](../scripts/simulacion/ensayar_capacidad_reparto_u45.py)
alimenta `36.000` piezas por familia a `62 pz/h` con los buffers finitos y
el mantenimiento `cov4` del cierre. Mide las salidas entre las horas 16 y 576
con tres semillas comunes. El mínimo por familia muestra si se sostiene la
admisión. El 1 % adicional sobre la cadencia se contrasta con la media y
sirve para comparar la reserva, sin determinar por sí solo la entrega.

En `data/fabricacion/resultados/ensayo-capacidad-reparto-continua-u45.json#/casos`
(cobertura continua, tres semillas comunes), `actual` (`39` en culata y `17` en
cigüeñal) sostiene `54,1 pz/h` y `propuesto` (`41` en culata y `15` en cuatro
zonas de cigüeñal) sostiene `54,5 pz/h` cumpliendo la reserva del `1 %` en las
tres familias. `propuesto` eleva cigüeñal de `56,333` a `57,988 pz/h` de media
(mínimo de `56,054` a `57,357`) y culata de `56,442` a `56,879` (`56,179` a
`56,573`), con tapa como familia más ajustada (`55,798 pz/h` de media y
`55,429` de mínimo, idéntico a `capacidad-cobertura-continua-p08.json`). El
registro superado de ocho oleadas permanece en
`ensayo-capacidad-reparto-u45.json`.

El motor libera a la persona al acabar cada fase y atiende antes la cola del
grupo. Al unir las fases manuales contiguas de cada suboperación, sin variar
su duración total (`#/casos/continuidad` del mismo ensayo continuo), culata
apenas gana `+0,05 pz/h` de media (`56,929` frente a `56,879`), tapa no varía
(`55,798`) y cigüeñal pasa de `57,988` a `57,917 pz/h`. Se conserva la regla
del motor.

Se descartan los dos traslados de un puesto por turno a tapa. En el
contraste con bajas, cinco minutos adicionales de pausa personal y averías
mecánicas (semillas 20261251 a 20261253), ceder el puesto desde culata
superó la reserva de [ALM-ENT](#cola-de-cul-02-y-ocupación-del-personal-directo)
incluso sin corte de suministro. Cederlo desde OP-20/60/110 impidió prestar
apoyo a otras zonas, aumentó la nómina y dejó cigüeñales pendientes en uno
de los tres casos con corte de 36 h. La pausa adicional solo se aplicó en
este contraste.

### Ajuste de operación de CUL-03

Cuatro cámaras a `200 + 30 s` por entrada admiten unas `62,6 pz/h`. El hueco
respecto de `53,805 pz/h` no es falta de cámara. Se compararon `3.600`
entradas por familia en nominal, al takt de estudio y con la espera de lavado
abierta. Los ensayos usaron un grupo de culata de `40` personas. El caudal de la tabla es la media entre las horas `16` y `64`.

| Ajuste ensayado | Caudal de culata (pz/h) | Pico antes de CUL-03 (pz) |
| --- | ---: | ---: |
| Cuatro lavadoras y 40 personas polivalentes de culata | 52,917 | 74 |
| Mismos medios y reglaje de 300 s manuales más 300 s automáticos | 53,333 | 57 |
| Cuatro lavadoras, con dos de las 40 personas dedicadas a lavado | 53,896 | 26 |
| Quinta lavadora y 40 personas polivalentes | 53,750 | 6 |

El candidato conserva cuatro lavadoras, el reglaje de `600 s` entero como
reserva manual y los puestos del perfil. Pasa dos personas del grupo de culata a
carga, descarga y reglaje. En esta ventana el WIP de culata pasa de `101` a
`99` y `97`. Partir el reglaje deja la cola en `57` piezas. La quinta cámara
deja el caudal en `53,750 pz/h` y el WIP termina en `104`. Ninguna de las dos
entra en este paso. La plantilla y el aparcamiento no cambian.

La ventana de `3.600` solo elige el candidato. El cierre es una trayectoria
nominal de dos ciclos de `9.000` entradas por familia, con un solo arranque,
cuatro lavadoras, la dotación `39+2` y el takt de estudio. El segundo ciclo
empieza a las `167,27 h`. Sus cortes de turno análogos a las horas `16`, `88`
y `160` caen en `184`, `256` y `328 h`.

| Familia | Caudal 184–256 h (pz/h) | Caudal 256–328 h (pz/h) | WIP a 184, 256 y 328 h (pz) |
| --- | ---: | ---: | ---: |
| Culata | 53,889 | 53,819 | 101 → 95 → 94 |
| Tapa | 53,736 | 53,875 | 30 → 35 → 30 |
| Cigüeñal | 53,806 | 53,806 | 215 → 215 → 215 |

En el segundo ciclo (`184 / 256 / 328 h`, al que queda alineado el bloque
`estabilidad` del piloto), las pendientes OLS de WIP son `+0,016 pz/h` en
culata, `+0,014 pz/h` en tapa y `+0,019 pz/h` en cigüeñal. Con las tres colas
antes abiertas (`CUL-03`, `TAP-02` y `OP-60/110`) acotadas físicamente a `12`
piezas (`3` cunas de `4`) con bloqueo propagado y sin bloqueo de cabeza de cola
antes de las pausas en `_despachar_personal`, los picos nominales de la
trayectoria de `18.000` entradas quedan en `12`, `4` y `12` piezas,
respectivamente, con balance cerrado y vaciado completo.

La trayectoria conserva la caja de cribado. Para reproducir el nominal, ejecutar
`bash scripts/uv.sh run --locked python scripts/simulacion/piloto_integrado_u45.py --lavado dedicado --piezas 18000 --nominal`.

#### Averías con lavado dedicado

El contraste mantiene las cuatro cámaras, la dotación `39+2` de culata, las
`23` plazas de manutención y el límite físico de `12` piezas (`3` cunas de `4`)
con bloqueo propagado en `CUL-03`, `TAP-02` y `OP-60/110`. Compara `9.000`
entradas por familia con la misma cadencia de `53,805 pz/h`. Las dos mitades
(`16–88 h` y `88–160 h`) excluyen el llenado inicial y el vaciado. La variación
del material en curso (WIP) se concilia con las entradas y liberaciones en cada
corte. Los escenarios con averías incluyen dispersión del ciclo (`CV = 0,05`),
tres mantenedores polivalentes con viaje ponderado (`192,5 s` ida y vuelta),
despacho de personal sin bloqueo de cabeza de cola antes de las pausas y flujos
aleatorios independientes por `(familia, recurso)` para ciclos y por
`(recurso, unidad)` para averías, de modo que `--lavado base` y
`--lavado dedicado` conservan números aleatorios comunes (CRN).

La producción alterna salidas individuales y por lotes, por lo que se separa el
caudal de régimen en la ventana completa (`16–160 h`, acompañado de la
pendiente OLS del WIP sobre los cortes de turno) de la pérdida de transición de
cierre y rearranque.

Cada escenario usa doce réplicas con semilla `20261130`. El intervalo t
al `95 %` corresponde a las medias por réplica en `16–160 h`.

| Caso | Familia | Caudal de régimen [IC t] (pz/h) | Pendiente OLS WIP [IC t] (pz/h) | WIP máximo (pz) |
| --- | --- | ---: | ---: | ---: |
| `A996_base` | Culata | 53,859 [53,820–53,898] | −0,014 [−0,029 a +0,001] | 168 |
| `A996_base` | Tapa | 53,815 [53,794–53,837] | −0,001 [−0,013 a +0,010] | 110 |
| `A996_base` | Cigüeñal | 53,773 [53,720–53,826] | −0,011 [−0,050 a +0,029] | 329 |
| `A980_ZF` | Culata | 53,797 [53,686–53,909] | −0,023 [−0,192 a +0,146] | 239 |
| `A980_ZF` | Tapa | 53,786 [53,708–53,863] | +0,014 [−0,044 a +0,071] | 169 |
| `A980_ZF` | Cigüeñal | 53,586 [53,273–53,899] | +0,192 [−0,089 a +0,472] | 462 |

Con colas acotadas, CRN y lavado dedicado, los intervalos de caudal incluyen
`53,805 pz/h` o quedan por encima (culata en `A996_base`) y las pendientes OLS
de WIP incluyen el cero tanto en `A996_base` como en `A980_ZF`. En `A980_ZF`
persiste mayor dispersión, la cola de mantenimiento llega a siete unidades (una
en base) y la de laboratorio a `14` muestras (`13` en base). Las tres colas
acotadas (`CUL-03`, `TAP-02` y `OP-60/110`) respetan el límite de `12` piezas
sin bloqueo circular en `OP-60/110`, y todos los balances cierran con `9.000`
salidas por familia tras el vaciado. La ventana no se extrapola al año
completo. Esta tabla de doce réplicas se reproduce con
`piloto_integrado_u45.py --lavado dedicado --piezas 9000 --replicas 12`.

#### Recuperación de paradas aisladas

Se para por separado una de las lavadoras de `CUL-03`, la de `TAP-03` y un
torno de `OP-20` a la hora `32`. La reparación de estudio dura `45 min`,
más `3,21 min` (`192,5 s`) de desplazamiento ponderado. Se compara cada parada
con el nominal de lavado dedicado hasta el fin de las llegadas, antes del
vaciado. Las horas de la tabla se cuentan desde el fin de la reparación. La
absorción mide el primer retorno sostenido (ventana consecutiva de `2 h`) a una
banda de `<= 4` piezas de desfase equivalente tras el pico, tanto sobre la
salida de proceso (antes de la retención de `SUP-03`) como sobre la salida
liberada en cortes alineados al lote de liberación (`20` piezas en culata y
cigüeñal, `4` en tapa), exigiendo además saldo final `<= 4` piezas al corte de
llegadas.

| Parada | Atraso máximo en su familia (pz) | Primer retorno del ritmo (h) | Absorción en proceso (h) | Absorción en liberación por lote (h) | Saldo final proceso / liberado (pz) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `CUL-03` | 20 | 1,02 | 113,72 | 45,66 | +2 / 0 |
| `TAP-03` | 48 | 0,54 | 2,87 | 2,93 | 0 / 0 |
| `OP-20` | 46 | 1,51 | 13,04 | 12,94 | 0 / 0 |

El retorno del ritmo exige dos intervalos consecutivos sin empeorar el
atraso. Un saldo negativo indica más salidas que el nominal en el corte de
llegadas. Las tres paradas cierran dentro de la banda al corte de llegadas.
`TAP-03` y `OP-20` se absorben en `2,87–13,04 h` en proceso. En `CUL-03` el
ritmo vuelve a `1,02 h`, pero la absorción cae en `113,72 h` en proceso y
`45,66 h` en liberación por desfases aislados de hasta `20` piezas, un lote de
liberación. Esos desfases también aparecen en culata al parar la lavadora de
`TAP-03`, con la misma absorción de `45,66 h` en liberación y `27,53 h` en
proceso. Miden el desfase discreto de lotes frente al nominal, no la
recuperación de la parada.
Estos tiempos describen tres fallos aislados con el resto del sistema en nominal.

Para reproducir las dos paradas de lavado, ejecutar
`bash scripts/uv.sh run --locked python scripts/simulacion/piloto_integrado_u45.py --lavado dedicado --piezas 9000 --procesos 2 --solo-paradas-lavado`.

#### Vaciado y rearranque con lavado dedicado

Este ensayo previo sirve para aislar el efecto del lavado. El
[balance vigente](#margen-anual-por-familia) incorpora también las retenciones,
los seis enlaces de culata y la agrupación de muestras.

El vaciado operativo de planta requiere `3,79 h` desde la última entrada
programada, pero cada familia completa su propio vaciado en `1,68 h` (culata),
`0,54 h` (tapa) y `3,79 h` (cigüeñal). Tras las `504 h` civiles de cierre, el
piloto arranca vacío y con preformas disponibles. Las `5.640 h/año` productivas
ya descuentan agosto. La pérdida de transición por familia compara su vaciado
propio (`vaciado_desde_corte_h`) más las primeras `24 h` de reapertura con la
operación continua al takt durante esas horas activas.

| Familia | Vaciado propio (h) | Salidas durante el vaciado | Primera salida desde la apertura (h) | Salidas en las primeras 24 h | Pérdida bruta de transición (pz) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Culata | 1,68 | 100 | 1,88 | 1.199 | 82,5 |
| Tapa | 0,54 | 30 | 1,01 | 1.260 | 30,3 |
| Cigüeñal | 3,79 | 216 | 4,98 | 1.020 | 259,0 |

**Lectura de transición y calidad sobre el calendario nominal.** Separando la
pérdida de transición del caudal estocástico semanal (sin extrapolar una
ventana semanal a `302.929` brutas ni `532` pendientes) y aplicando una única
regla entera (`floor`) a brutas y buenas sobre las `5.640 h` al takt nominal:

| Familia | Brutas calendario menos transición (`floor`) | Buenas esperadas con `η` (`floor`) | Muestras destructivas anuales | Entregables esperadas con `η` | Brutas pendientes sobre reserva `303.461` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Culata | 303.378 | 300.525 | 0 | 300.525 | 83 |
| Tapa | 303.430 | 300.576 | 0 | 300.576 | 31 |
| Cigüeñal | 303.202 | 300.350 | 304 | 300.046 | 259 |

Conviene separar las dos referencias de calidad del
[modelo de rendimiento](rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas):
`η = 1 − 164/17.441 = 0,9906` es el rendimiento puntual usado para estimar
buenas esperadas, mientras que la cota unilateral `1 − p_U = 0,9891`
(`p_U = 0,01095`) es la que sustenta la reserva binomial de `303.461` entradas
por familia. En cigüeñal hay que dejar constancia además de las **`304` muestras
destructivas anuales** de metalografía (`OP-70`/`OP-80`, `1/1.000`), que se
descuentan de las entregables sin alterar `η` ni `303.461`. La pérdida nominal
de cierre y rearranque deja a las tres familias entre `31` y `259` piezas
brutas por debajo de `303.461`; este cálculo acota el efecto de transición, sin
incorporar disponibilidad anual adicional. La probabilidad de cumplir
`300.000` entregables se calcula en el [cierre de capacidad](#cierre-de-capacidad-de-u-45-com-para-v300000).

Para reproducir el rearranque, ejecutar
`bash scripts/uv.sh run --locked python scripts/simulacion/piloto_integrado_u45.py --lavado dedicado --piezas 9000 --replicas 0`.

### Cierre de capacidad de `U-45-COM` para `V300000`

El [contraste anual vigente](../scripts/simulacion/validar_plazo_cobertura_continua_u45.py)
usa el [reparto por zonas](../scripts/plantilla/reparto_u45.py), `cov4`,
cobertura continua y buffers finitos. El resultado se consulta en
`data/fabricacion/resultados/plazo-cobertura-continua-u45.json#/casos`.
El registro `plazo-reparto-u45.json` conserva el mismo contraste con ocho
oleadas. El [balance nominal](../scripts/simulacion/cerrar_capacidad_u45.py) y el
[ajuste de mantenimiento](../scripts/simulacion/dimensionar_ajuste_minimo_u45.py)
se conservan en `cierre-capacidad-u45.json` y `ajuste-minimo-u45.json`
como antecedentes del diseño.

#### Margen anual por familia

En 5.640 horas al ritmo nominal, descontando la pérdida de transición del
modelo integrado completo (`88,8` culatas, `40,9` tapas y `255,0` cigüeñales en
`cierre-capacidad-u45.json`, frente a las `82,5 / 30,3 / 259,0` piezas del
ensayo previo aislado con solo lavado dedicado) y suponiendo que se completa
todo lo admitido, se obtiene el siguiente balance. Las últimas dos columnas
aplican la [cota de rechazo](rendimiento-produccion.md) y el objetivo del
99,17 % por familia. Se descuentan además 304 muestras de cigüeñal.

| Familia | Brutas disponibles | Entregables esperadas | Probabilidad con la cota | Brutas exigidas |
|---|---:|---:|---:|---:|
| Culata | 303.372 | 300.519 | 81,29 % | 303.461 |
| Tapa | 303.420 | 300.566 | 95,64 % | 303.461 |
| Cigüeñal | 303.206 | 300.050 | < 10⁻¹² | 303.768 |

Con la pérdida de transición nominal fija, el cigüeñal exige 53,904785
piezas/h en 5.640 h, o 5.650,445 h al ritmo nominal. Como el calendario no
admite horas añadidas, la cadencia de admisión tiene que subir.

#### Cota estática del parque

Cada cota reparte las horas de un recurso entre su carga por entrada, con la
misma cadencia en las tres familias, sin colas, lotes ni caminatas del personal
(la manutención sí incluye ida, retorno, recogida y depósito). En la cota histórica se aplicaron
`A_T` a las máquinas, `f = 0,85` a los puestos manuales y una pausa de
`20 min` por turno al personal. La cota cubierta elimina este último descuento. La holgura es sobre `53,805 pz/h`.

| Familia | Recurso más estrecho | `A_T = 99,6 %` (pz/h) | `A_T = 98,0 %` (pz/h) | Siguiente recurso en `99,6 %` |
| --- | --- | ---: | ---: | --- |
| Culata | `CUL-04`, metrología (`f = 0,85`) | 54,40 (+1,1 %) | 54,40 (+1,1 %) | `CUL-01-CIERRES`, 59,03 |
| Tapa | Centros de `TAP-01` | 57,08 (+6,1 %) | 56,17 (+4,4 %) | Recepción común, 61,98 |
| Cigüeñal | Centros `OP-60/110` | 62,04 (+15,3 %) | 61,04 (+13,4 %) | Control final `OP-140` (`f = 0,85`), 62,77 |

El grupo de personal más cargado es el de culata (`63,32 pz/h`), la flota de
manutención más exigida es la de `Fe` (`64,57 pz/h`, `+20,0 %`) y el
laboratorio queda en `85,71 pz/h` por el equipo CMM y `108,51 pz/h` por el
técnico. En `CUL-04`, los doce puestos y los
`630 s` de proceso más `900 s` de preparación cada veinte piezas dan
`64 pz/h` antes de pérdidas (véase la [ruta](rutas-fabricacion.md) y
`cierre-capacidad-u45.json#/capacidad_estatica`). Los `54,40 pz/h` resultan
de reservar el 15 % del tiempo, una sensibilidad para culata. A `54,5 pz/h`
la carga teórica es del 85,16 %. El DES cobra los tiempos de operación y
preparación y simula pausas, desplazamientos y espera de personal. No
descuenta además un 15 % fijo. Si la planta exigiera esa reserva íntegra,
la cadencia propuesta excedería la cota en `0,10 pz/h`.

#### Una máquina menos por etapa

**Se conservan las 79 máquinas productivas.** El
[ensayo](../scripts/simulacion/ensayar_parque_minimo_u45.py) retira una máquina
de cada etapa y guarda el resultado en
`data/fabricacion/resultados/ensayo-parque-minimo-u45.json`.

- **Criba estática** (`#/criba`). Diez etapas quedan descartadas: con una
  máquina menos no pasan de `51,2 pz/h`, por debajo de los `53,8 pz/h` que piden
  los cupos. Se simulan los tres amarres de `CUL-01`, `OP-90` y `OP-130`.
- **Con el personal actual** (`#/saturacion`, `atencion` vacía) ninguna de las
  cinco sostiene los `54,5 pz/h`, y todas incumplen los dos años más ajustados
  (`#/anual`). La cota no ve las esperas de personal ni las de los buffers.
  Como el modelo vacía la línea antes de agosto, el atraso de una familia
  también retrasa a las otras. El déficit anual sale mayor por ese motivo, pero
  el caudal en saturación no depende de él.
- **`CUL-01` y `OP-130` no compensan.** `CUL-01-A` es la más cercana. Para
  sostener la admisión necesita más personas, y un solo puesto en los tres
  turnos cuesta más que la máquina que se ahorra.
- **`OP-90` es la única con interés económico.** La cuarta rectificadora cuesta
  `1,47 M€`, `176.436 €/año`. Con tres hacen falta dos personas solo para el
  rectificado, que esperen ya junto a la máquina al terminar el ciclo, y otra
  para `OP-70/80`.
  - **Sin ampliar la plantilla**, quitando esa persona de `OP-20/60/110`, el
    año con bajas más ajustado deja piezas sin entregar.
  - **Con un puesto más por turno** se cumplen los doce años, con al menos
    `33,5 h` de margen frente a las `46,7 h` del parque actual. El ahorro neto
    sería de unos `90.000 €/año` tras pagar tres nóminas.

**La cuarta `OP-90` se mantiene por el suministro.** Con bajas y el
[corte de `36 h`](#decisión-sobre-una-campaña-de-fiabilidad) que el parque
actual supera en las seis combinaciones, la variante de tres incumple el
criterio en tres y en una deja `205` cigüeñales sin liberar
(`#/robustez_op90`). Si el preventivo en turno parase la rectificadora, también
incumpliría dos de los seis años con bajas, aun sin corte. Con cuatro, el peor
caso conserva su margen. Prescindir de ella solo tendría sentido si se acepta
no cubrir ese corte.

El ensayo retira una sola máquina cada vez, con la cadencia y el calendario
vigentes, y no incluye averías de varios días. No demuestra que el parque sea el
más barato posible con otra organización del trabajo. **Límite de vigencia:**
las corridas dinámicas de saturación, plazo y robustez de
`ensayo-parque-minimo-u45.json` corresponden al calendario anterior de ocho
oleadas (de ahí el margen de `46,7 h` citado arriba frente a `49,32 h` en
cobertura continua) y no se han relanzado (~`50 min` con `14` procesos).

#### Corte anual con cupos exactos

Cada trayectoria admite 303.471 culatas, 303.471 tapas y 303.779 cigüeñales, los
cupos del [reparto del riesgo](rendimiento-produccion.md#reparto-del-riesgo-entre-rechazo-y-plazo).
Incluye el cierre de agosto, las últimas cargas parciales, los seis enlaces de
culata, seis bastidores en Q-TAP, el traslado de muestras de cuatro en cuatro y
el lavado dedicado. Arranca en vacío, así que las existencias iniciales son cero
y en cada corte las entradas equivalen a las piezas liberadas más el trabajo en
curso. Las horas son de presencia: el vaciado previo a agosto se cuenta y el
resto del cierre no.

El criterio exige liberar los cupos antes de las 5.640 h y que, tras la última
entrada de cada familia, quede al menos el retraso de flujo que solo supera el
0,33 % de las piezas del año. El margen es lo que sobra de las 5.640 h con esa
reserva. Se mantienen `A_T = 98 %`, las tres semillas comunes
y los dos repartos de averías (70 % y 100 % mecánicas).

**Decisión.** Se adopta el reparto de `54,5 pz/h` con `cov4` y cobertura
continua. Las seis trayectorias sin bajas liberan los cupos y conservan al
menos `51,58 h` de margen. Los seis años con bajas también liberan los
cupos, con un margen mínimo de `49,32 h` (reparto 70 %, semilla `20261132`).
Las doce superan la referencia de seis turnos. Véanse `margen_h` y
`deficit_liberadas` en cada caso de
`plazo-cobertura-continua-u45.json#/casos`. Con ocho oleadas el mínimo sin
bajas era `49,75 h` y con bajas `46,68 h` (`plazo-reparto-u45.json#/casos`).
Las semillas no permiten atribuir una probabilidad anual al cumplimiento.

Los años guardados son anteriores a la
[semana de domingo a viernes](dimensionado-plantilla.md#cuadrante-anual-por-rol)
y siguen valiendo. El cambio solo adelanta el reloj 8 h: cada equipo conserva su
lugar en la secuencia, y las bajas de los 705 turnos salen idénticas en las tres
semillas con menos margen (`20263041`, `20263019` y `20263021`). El modelo solo
recibe ese orden, sin la hora ni el nombre del turno, así que el plazo no cambia
y no hace falta repetir el año.

Las [bajas largas y los episodios de causa común](dimensionado-plantilla.md#ausencias-fuera-del-sorteo-independiente)
se ejecutan también con cobertura continua, las mismas semillas y el 70 %
mecánico (`plazo-ausencias-u45.json#/casos`). Son sensibilidades sin dato y no
cambian esta decisión, que parte de bajas diarias independientes: las doce
trayectorias liberan todos los cupos (`deficit_liberadas == 0`) y cumplen el
criterio (`cumple`), pero con 90 días el margen baja a 16,7 h en una semilla y
con un episodio del 25 % a 6,2–30,2 h, y `ALM-ENT` no cabe. Liberar los cupos y
cumplir el margen son comprobaciones distintas: un caso puede liberarlos todos
y aun así incumplir por el retraso de flujo tras la última entrada
(`margen_h < 0`, `cumple == false`).

#### Decisión sobre una campaña de fiabilidad

La campaña histórica de fiabilidad (`fiabilidad-plazo-u45.json`, script
retirado) se ejecutó con el calendario antiguo de ocho oleadas (`299` años,
`0` incumplimientos) y **solo caracteriza aquel régimen**. Para acreditar el
calendario vigente de **cobertura continua** sin sobrescribir los registros
congelados ni repetir `299` réplicas, la campaña
[`ensayar_fiabilidad_plazo_cobertura_continua_u45.py`](../scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua_u45.py)
registra en `data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua-u45.json`
una validación estructurada en tres planos separados (`54,5 pz/h`, `cov4`,
reparto mecánico `100 %`, bajas `cov4_3_ausencias_ampliadas_neta_7_71pct` y
cupos exactos):

- **Plano 0 (`/plano_0_emparejamiento_rng`):** los flujos de entrada de ciclos
  y averías son comunes por clave y las bajas diarias coinciden en los
  `41.595` turnos de las `59` semillas, pero el reloj operativo y el despacho
  paralelo producen un acoplamiento de salida débil entre calendarios
  (`Pearson = 0,23`, `Spearman = 0,29`), por lo que no se aplica reducción de
  varianza.
- **Bloque A nominal (`/bloque_a_nominal_59`):** en las `59` semillas
  consecutivas predeclaradas (`20263001–20263059`) no hay incumplimientos
  (`0/59`, `deficit_liberadas == 0`). Esto fija una cota inferior unilateral
  exacta de Clopper-Pearson al `95 %` de **`95,05 %`** y un límite de
  tolerancia inferior no paramétrico de Wilks `95/95` de **`35,24 h`** en la
  semilla crítica `20263041` (`media = 48,27 h`, `mediana = 49,32 h`,
  `p05 = 41,92 h`). En `1/59` semilla (`20263036`) la espera de `ALM-ENT`
  alcanza `360` piezas (por encima de las `300` netas y `348` brutas; el
  modelo no bloquea la admisión por ese límite, análogo a los `18/299` años
  del histórico). Las `59` trayectorias archivadas se simularon con un redondeo
  de `4 ULP` en `media_ttf_s` (`132.299,99999999988 s` frente a `132.300,0 s`
  de la política canónica ya restituida en el script, `ΔA_T ≈ 1,7 × 10⁻¹⁷`),
  lo que explica la bifurcación discreta puntual de una semilla (`20263001`)
  sin alterar la validez estadística de la muestra.
- **Bloque B diagnóstico de cola (`/bloque_b_diagnostico_cola`, separado de
  las cotas de A):** las `8` peores trayectorias históricas fuera de A y el
  contraste con reparto mecánico `70 %` en las `5` peores semillas de A
  cumplen todas el criterio (`13/13`, sin interpretar las diferencias frente
  al extremo de selección como ganancia causal por regresión a la media).
- **Bloque C robustez estructural y equilibrios epistémicos
  (`/bloque_c_robustez_y_equilibrio`):** conserva aparte los escenarios de
  estrés ya evaluados (`plazo-ausencias-u45.json#/casos` y
  `reposicion-cobertura-continua-u45.json#/margen_por_corte`) y estima sobre
  la semilla crítica `20263041` (no al nivel del `95 %`) las bandas de cruce
  a margen cero de las hipótesis sin dato de planta: `A_T` cambia de signo
  entre `97,44 %` y `97,47 %` con no monotonía local y caída brusca a
  `−232,6 h` en `97,0 %` (`~0,5–0,6 pp` de holgura respecto a `98,0 %`),
  `CV` cruza en `0,95–0,97` (frente a `0,05`) y el rendimiento equivalente de
  cupo sin reserva estadística cruza en `η ≈ 0,9824` (frente a `0,9886`
  equivalente al cupo adoptado, o `p_U ≈ 1,70 %` frente a `1,095 %`).
- **Regla de decisión y alcance (`/decision_predeclarada` y `/meta`):**
  cierra en **`cierre_directo`** (`0/59` en A, mínimo `35,24 h >= 5 h`, `0`
  incumplimientos en B). Toda afirmación probabilística corresponde
  exclusivamente a **fiabilidad del modelo bajo operación nominal e hipótesis
  declaradas**, nunca a probabilidad física en planta; quedan fuera de alcance
  las bajas de relevistas, el rechazo/retrabajo diferenciado por puerta, las
  bajas de servicios indirectos en el caudal y la validación física.

**El suministro puede cambiar la conclusión.** El
[balance de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
distingue entre horas sin camiones y horas de admisión perdidas. Las
existencias de preformas absorben parte del retraso y las citas normales
permiten reponer entregas canceladas.

Con cobertura continua y bajas, los siete años con un corte de admisión
de 36 h cumplen el criterio y limita el cigüeñal
(`reposicion-cobertura-continua-u45.json#/margen_por_corte`). Con dos cortes
de 25 h en las jornadas 30 y 200 se entregan los cupos y queda cubierta la
reserva de flujo, con un margen de criterio de `0,58 h`
(`/trayectorias/desabastecimiento`, clave con `+`); con oleadas faltaban
`0,8 h`. Los 36 h y 25 h de admisión equivalen a unas 60 y 48 h sin camiones. Con las
puertas compartidas, la reposición por consumo real y las colas de la semilla crítica, el
balance da hasta `42,5` y `28,2 h`
(`reposicion-colas-criticas-u45.json#/recuperacion_dos_puertas`). El exceso de
`6,5 h` en el corte de 60 h cabe en su margen mínimo de `12,2 h`. El de `3,2 h` por
corte en los dos de 48 h **no cabe** en `0,58 h`, así que sin más existencias dos cortes de
48 h en el mismo año quedan sin cubrir. Los cubren las
[existencias adicionales adoptadas](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
si están separados al menos `15` jornadas. La cuenta suma la peor cola de una semilla y el menor margen de otra. El
caso de dos cortes se ensaya solo en la combinación con menor margen tras el corte de j30 (reparto mecánico del 100 %, semilla `20261132`). Usar el
retraso real por pieza en vez de emparejar entradas y salidas ordenadas no
cambia las conclusiones de esos ocho casos. Las
[entregas al cliente](#entregas-al-cliente) se comprueban aparte.

#### Entregas al cliente

Producir el total del año no asegura que haya piezas para cada camión.
[`comprobar_entregas_cliente_u45.py`](../scripts/simulacion/comprobar_entregas_cliente_u45.py)
cruza las liberadas buenas con cinco salidas diarias por familia en los 235 días
de fábrica, sin expedición en agosto (`entregas-cliente-u45.json`). Los años
guardados no conservan la hora de cada liberación, así que el saldo se acota con el
mayor retraso de flujo de la semilla `20263041`. Es una cota desfavorable, no un
saldo medido. Los 29 años de los
[ensayos de sensibilidad](#recorridos-averías-largas-preventivo-y-retrabajos) sí
guardan la serie horaria y fijan la reserva (`#/reserva_con_series_simuladas`).

**Manda el calendario del cliente.** Las entregas siguen los días laborables de
Valladolid, no los de la fábrica. Así funcionan los programas de entrega consultados:

- [Mercedes-Benz](https://docmaster.supplier.mercedes-benz.com/DMPublic/en/doc/ALD00002454.2025-04.EN.pdf)
  fija en su pedido las cantidades y los días de llegada, que el proveedor debe cumplir.
- [ZF](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=549) (§3.2) y
  [Autoneum](https://autoneum.com/content/content-images/Documents/Guidelines-and-Policies/BG-EU/Archive/BGEU-Supplier-Logistics-Manual-SLM-October-2019-EN.pdf)
  (§4.4) exigen servir también mientras el proveedor está cerrado.
- [Volkswagen](https://www.vwgroupsupply.com/one-kbp-pub/media/shared_media/documents_1/electronic_data_interchange/edi_guidelines/call_off/global_deljit___nlk_dispatch_call_off/12_GLOBAL_DELJIT_-_NLK_Dispatch_call-off_en.pdf)
  envía una orden vinculante, aunque al prepararla tiene en cuenta el calendario del
  proveedor.

- *Margen diario.* Se expiden unas 1.277 piezas por familia y día y se
  liberan unas 1.295 buenas. Con unas 19 de superávit, un atraso inicial tarda
  semanas en recuperarse.
- *Reserva mínima.* Con el calendario del cliente, 214 bastidores por familia
  evitan aplazar citas en los 29 años (`/cliente_valladolid_235/simulados`). La fija
  el cigüeñal y supera en uno la protección anterior de dos jornadas, 213.
- *Reserva con una avería temprana.* Si toda la producción del año saliera 24 h más
  tarde, sin recuperar nada, harían falta 320
  (`/cliente_valladolid_235/retraso_de_24h_desde_el_inicio`). Se toma como objetivo
  325 por familia, que también cubre la cota desfavorable de la semilla crítica con
  este calendario, 252 (`#/series/cota_inferior_semilla_critica`).
- *Sin existencias.* La cota obliga a aplazar de 464 a 536 de las 1.175 citas de
  cada familia, con un retraso máximo de `38,25 h`
  (`#/series/cota_inferior_semilla_critica`). La primera entrega no debe
  comprometerse hasta reunir esa reserva (`3.900` piezas por familia, unas `72 h`
  de producción) durante la [preserie inicial](rendimiento-produccion.md#preserie-inicial-y-separación-del-año-de-arranque),
  separada del año estable que representan estos cálculos.
- *Espacio.* Con 214 bastidores el pico simulado es de 700 por familia. Con 325 no
  pasaría de 811, la mitad de los 1.620 huecos de `ALM-PT`.
- *Condición de agosto.* Todo lo anterior supone la
  [parada conjunta](definicion-emplazamiento.md#almacenamiento) del 1 al 21 de agosto,
  que debe quedar firmada con el cliente porque las condiciones citadas no la dan por
  supuesta. Si el cliente recoge esos días, la reserva de cierre va a un almacén
  externo.

#### Parada de fin de semana y festivos

El año simulado une los 235 días productivos y solo para en agosto. Las otras
53 paradas del calendario se valoran aparte con
[`evaluar_parada_semanal_u45.py`](../scripts/simulacion/evaluar_parada_semanal_u45.py)
(`parada-semanal-u45.json`). El margen de la semilla crítica, repartido entre
ellas, admite perder `39,9 min` en cada una (`#/paradas`).

Ninguna norma localizada obliga a vaciar la línea ni a dejarla llena, y no se ha
encontrado una fuente que describa la práctica en líneas de culatas o
cigüeñales. Vaciarla cada vez no es viable: el cigüeñal perdería unas `4,7 h` por
parada (`cierre-capacidad-u45.json#/balance_anual/por_familia`). La regla
evaluada es esta:

| Zona | Al cerrar | Al abrir |
| --- | --- | --- |
| Mecanizado y buffers | Se acaba la operación en curso. Las piezas se quedan, identificadas y protegidas | Se sigue donde se dejó, con los husillos calientes |
| `OP-70 → OP-80` | `OP-70` para `20,5 min` antes. La última cesta, aunque sea parcial, entra en el horno antes de las 22 h y el revenido termina solo | Se descarga la cesta, con los otros hornos ya calientes |
| `OP-120` y resto de lavado | No queda acero mojado: se lava, se seca y se protege | Baños a temperatura |

- *Motivo de parar antes `OP-70`.* [Inductotherm](https://inductothermgroup.com/wp-content/uploads/Troubleshooting-and-Prevention-of-Cracking-in-Induction-Hardening-of-Steels_-Lessons-Learned-Part-2_.pdf)
  (2019, p. 36) pide revenir lo antes posible tras el temple por inducción,
  porque una demora larga puede causar grietas. No da un máximo para 42CrMo4.
- *Motivo de secar.* El [manual de Alconox](https://www.alconox.com/wp-content/uploads/2024/02/Aqueous-Cleaning-Handbook-5th-Edition-Online-Protected-20240223.pdf)
  (cap. 3) recomienda retirar pronto el agua para reducir la corrosión.
- *Antelación de `OP-70`* (`#/revenido/variantes`). Con uno de los tres hornos
  parado sube a `60,1 min`. Si se exige descargar la cesta antes de cerrar, son
  `100 min` y se dejan de templar 91 piezas, que no caben en las 76 plazas
  declaradas antes de `OP-70`. Si esas plazas ya estaban llenas, se incumple el
  límite. Por eso se prefiere que el horno termine solo.
- *Recuperación.* Las 19 piezas que faltan se recuperan en unas `3 h`, al ritmo de
  `OP-60/110`. En la simulación de dos paradas seguidas, el retraso vuelve a
  menos de un lote en `4–5 h` (`#/des`). Es una trayectoria sin averías.
- *Pérdida por familia* (`#/familias`). Acabar la operación en curso cuesta como
  mucho un ciclo: `18,2 min` en culata, `5,2` en tapa y `3,2` en cigüeñal. En
  cigüeñal se suman hasta `20,5 min` si las plazas previas a `OP-70` están llenas.
  Las tres familias quedan por debajo del límite. Son cotas analíticas: suponen
  que la pérdida no se acumula entre estaciones.
- *Calentamiento.* Con esas cotas, tras abrir solo quedan `21,7 min` sin producir
  en culata, `34,7` en tapa y `16,2` en cigüeñal, y usarlos agota el margen.
  Hornos, baños y husillos deben estar calientes a las 22 h.

**Quién calienta.** No hace falta añadir un puesto si los equipos arrancan solos.
[Benedikt et al. (2020, §1)](https://arxiv.org/html/2005.06270v1) describen en Škoda
Auto hornos de temple que se calientan al empezar la semana. El arranque
diferido existe en [hornos pequeños](https://www.manualslib.com/manual/1461584/Gilson-Hm-378.html?page=6),
pero no se ha comprobado en los equipos comparadores de la planta. Para los
husillos, [CNC Cookbook](https://www.cnccookbook.com/warm-cnc-machine-maximum-performance-reliability)
atribuye a Haas un programa de unos `200 s` por gama de velocidad, con seis gamas
de ejemplo, tras cuatro días parados. Son unos `20 min`: no caben en el peor caso
de cigüeñal. El calendario solo tiene una parada tan larga (`96 h`), pero no se
sabe qué exigirían las máquinas elegidas.

Quedan como requisitos de compra y condiciones de operación sin personal:

1. Hornos y baños con encendido por calendario, listos a las 22 h.
2. `OP-80` capaz de acabar el revenido y cortar el calor sin personal, sin que la
   espera hasta la apertura altere la dureza.
3. Calentamiento automático de husillos con la máquina cerrada. Si no se ofrece,
   un técnico debe entrar antes de cada apertura.
4. **Condiciones para la operación desatendida** (según las recomendaciones de
   [AWT, 2020-12-01](https://www.awt-online.org/awt-wAssets/docs/Fachausschuesse/Personnel_free_times_in_heat_treat_operations_2020-12-01.pdf)
   para tratamientos térmicos sin personal): evaluación de riesgos específica de
   cada equipo en régimen desatendido, sistema independiente de vigilancia y
   alarma con corte seguro ante desviación, y aviso automático a una persona
   designada de guardia (o a la garita 24 h con escalado inmediato al técnico
   de guardia).

#### Recorridos, averías largas, preventivo y retrabajos

[`ensayar_fase2_huecos_u45.py`](../scripts/simulacion/ensayar_fase2_huecos_u45.py)
simula 27 años que cambian un supuesto cada vez (`fase2-huecos-u45.json#/casos`) y,
con `--preagosto`, otros dos con una avería de 24 h junto al cierre de agosto
(`averias-preagosto-u45.json#/casos`). Usa las tres semillas con menos margen de la
campaña, así que sirve para buscar fallos y no da una probabilidad. Los 29 años
liberan los cupos. Solo incumplen el margen las dos averías de 48 h a mitad de año.

- *Base de comparación.* Los casos `referencia_*` repiten las tres semillas con el
  código actual: `35,40`, `40,32` y `44,18 h`, frente a `35,24`, `35,74` y `41,87 h`
  en la campaña. La campaña se simuló con el redondeo de 4 ULP descrito en la
  [decisión](#decisión-sobre-una-campaña-de-fiabilidad). Ese cambio mínimo mueve el
  margen de un año hasta `4,6 h`, así que diferencias de ese tamaño entre ensayos no
  se atribuyen a una causa. La cota de `35,24 h` de los 59 años sigue siendo la de la
  campaña.
- *Recorridos enteros.* Con toda la planta a distancia entera el margen baja hasta
  `12,94 h` (`recorridos_planta_s20263021`). Doblar solo el tramo entre `OP-20` y
  `OP-60/110` no lo reduce. La regla de trabajo, y la
  alternativa descartada, están en la [plantilla](dimensionado-plantilla.md#recorridos-y-salida-al-aseo).
- *Preventivo que para la máquina.* Con todas las horas de turno como parada de
  máquina quedan entre `31,20` y `39,60 h` (`preventivo_*`). No hace falta sacarlo del
  turno. Ver [correctivo y preventivo](dimensionado-plantilla.md#correctivo-y-preventivo).
- *Retrabajos.* Se cumple hasta el `2 %`, la mayor tasa ensayada, aplicada a la vez en
  las tres puertas (`retrabajo_0.02_s20263041`). El margen no baja, por lo que `2 %`
  es un valor comprobado y no el máximo admisible. Cada pieza espera 30 min y repite
  una pasada completa en `CUL-02`, `TAP-02` u `OP-90`. En culata la ruta no define ese
  lazo: se supone por analogía con tapa. `TAP-01` no recibe retrabajos porque
  `PC-TAP-2` solo rechaza la primera pieza tras un reajuste. En cigüeñal se añaden
  `40 s` por el ciclo orientativo de `OP-95`, que alargan la espera sin ocupar máquina
  ni operario.

Estos ensayos cambian un supuesto cada vez. Su combinación simultánea se
evalúa en la [prueba conjunta](#prueba-conjunta-22-años-simulados).

#### Prueba conjunta (22 años simulados)

[`ensayar_prueba_conjunta_u45.py`](../scripts/simulacion/ensayar_prueba_conjunta_u45.py)
registra en `data/fabricacion/resultados/prueba-conjunta-u45.json` (`#/casos`,
`#/eleccion`, `#/cota_semanal_h`) 22 años completos que combinan simultáneamente
recorridos enteros (`"planta"`), bajas del `7,71 %` con exigencia de competencia
térmica, preventivo que para la máquina y retrabajo del `2 %` en las tres
puertas, con un torno `OP-20` produciendo. El criterio de aceptación exige
liberar los tres cupos, caber en `ALM-ENT` (balance vigente, `673` posiciones) y
superar las `20,9 h` de cota semanal.

- **Bloque base (18 años: `4+2`, `3+3` y `4+3` × `99,6 %` y `98,0 %` × semillas `20263019`, `20263021`, `20263041`):**
  en los 18 años `ALM-ENT` alcanza como máximo `661/673` posiciones y en los seis
  años de `4+3` todas las existencias liberadas mínimas son positivas (`≥ 34`
  bastidores). Al `99,6 %` los tres repartos cumplen (`35,22–47,91 h`, resto de
  `14,32–27,01 h` sobre `20,9 h`). Al `98,0 %` (caso exigente), `4+2` incumple
  las tres semillas (`−129,32` a `−80,87 h`, `4.021–6.941` piezas sin liberar) y
  `3+3` no alcanza la cota semanal en ninguna semilla (`−13,68` a `4,09 h`, con
  `339` piezas sin liberar en `20263021`), en ambos casos limitado por la atención
  en cigüeñal (sobre todo `OP-30–50/100`). **`4+3` es el único reparto que cumple
  los seis años (`#/eleccion`):** deja `39,85–47,91 h` al `99,6 %` (`18,95–27,01 h`
  de resto para cambios de herramienta) y `22,01–42,43 h` al `98,0 %` (`1,11–21,53 h`
  de resto en las tres semillas, con solo **`1,11 h`** en la crítica `20263021`,
  por debajo de los `4,6 h` de variación discreta documentados entre ensayos, por
  lo que cumple la regla pero sin holgura distinguible del límite ni apenas margen
  para cambios de herramienta al `98,0 %`).
- **Emergencias (4 años sobre `4+3`, semilla `20263021` al `98,0 %`, base `22,01 h`):**
  - `OP-20` con cambio de torno en `8 h` (`OP20_cambio_8h_4+3_s20263021`): libera
    los cupos con `22,02 h` (`+1,12 h` sobre `20,9 h`, indistinguible de la base
    por variabilidad discreta; `ALM-ENT` `661/673`).
  - Corte eléctrico de `1 h` (`corte_electrico_1h_4+3_s20263021`, solo parque de
    proceso y sin tiempo de rearranque por falta de dato): libera los cupos pero
    **no cubre la cota semanal** (`17,65 h`, `−3,25 h` frente a `20,9 h`; caída
    de `4,4 h`, del orden de la variabilidad entre ensayos).
  - `TAP-03` parada `48 h` con apoyo de `CUL-03` (`TAP03_48h_con_CUL03_4+3_s20263021`,
    modelada como `23,0 h` equivalentes con `62 %` de respaldo): libera los
    cupos pero **no cumple ni margen ni almacén** (`−15,11 h`, `ALM-ENT`
    `663/673` con **rotura de `−73` bastidores de tapa** en `liberados_min_tapa`,
    por lo que `−15,11 h` es optimista al suponer material disponible; al `98 %`
    tapa no absorbe la cola antes de agosto y el vaciado previo sube de `19,7` a
    `42,5 h`).
  - Dos cortes de preformas de `48 h` (`preformas_2x48h_4+3_s20263021`, `25 h`
    sin admisión por corte): **no se cubren** (`129` cigüeñales sin liberar,
    margen `−16,56 h`; el `661/673` guardado en `alm_ent` evalúa entregas
    nominales sin los cortes, no el almacén durante el desabastecimiento).
- **Contraste emparejado CRN por rol (`prueba-conjunta-u45.json#/contraste_crn`, 12 años):**
  para eliminar el desajuste de sorteos entre `3+3` y `4+3` al variar la nómina
  de cigüeñal (`52 → 56`), se ejecutó `--contraste-crn` con flujos RNG
  independientes por rol (`crn_por_rol=True`, conforme a
  [Law, 2024](https://www.averill-law.com/simulation-book/) §11.2.3 y
  [Selmair, ECMS 2022](https://scs-europe.net/dlib/2022/ecms2022acceptedpapers/0181_simo_ecms2022_0064.pdf)),
  verificando bajas idénticas turno a turno en los `705` turnos para mantenimiento
  (`110`, `105` y `108` turnos con bajas en `20263019`, `20263021` y `20263041`) y
  el resto de roles ajenos a cigüeñal (`#/contraste_crn/emparejamiento`):
  - Al `99,6 %` cumplen ambos repartos (`3+3`: `30,73–40,69 h`; `4+3`:
    `42,27–47,50 h`), con ventaja emparejada `4+3 − 3+3` de **`+9,09 h`**
    (IC 95 % *paired-t* `[3,20; 14,97]`).
  - Al `98,0 %` **sigue cumpliendo solo `4+3`** (`3/3` aceptados: `27,08–36,54 h`,
    resto **`+6,18` a `+15,64 h`** sobre `20,9 h`, ya superior a las `4,6 h` de
    variación discreta; `ALM-ENT ≤ 661/673` y `liberados_min ≥ 31`), mientras
    `3+3` incumple `3/3` (`−15,63` a `12,33 h`, déficit de `40` cigüeñales y
    rotura `−20` en `20263021`), con ventaja emparejada de **`+30,49 h`**
    (IC 95 % *paired-t* `[4,20; 56,78]`; `#/contraste_crn/diferencia_4+3_menos_3+3`).
  - Aun suponiendo el tercer relevista de `3+3` siempre libre, solo resolvería
    `8–11` de los `49–59` turnos problemáticos de cigüeñal. Frente al coste de
    `+113.842,72 €/año` (`< 0,1 %` del coste de planta) y las penalizaciones OEM
    por parada de línea y *premium freight*
    ([Bosch, 2024](https://assets.bosch.com/media/global/bosch_group/purchasing_and_logistics/information_for_business_partners/downloads/logistics_docs/failure-catalogue.pdf);
    [ZF Hungária, 2020](https://www.zf.com/hungary/media/downloads/ZFH_Logistics_Guideline_EN_2020.pdf)),
    el contraste emparejado confirma causalmente la consolidación de **`4+3`**
    (ya incorporada a [`reparto_u45.py`](../scripts/plantilla/reparto_u45.py) y
    al [cierre presupuestario P08](costes-fabricacion.md#cierre-conjunto-de-u-45-para-v300000):
    `121.261.167,81 €/año` y `530` personas propias).
- **Límites del ensayo:** (1) en los 22 años iniciales sin `crn_por_rol`, los
  sorteos de otros roles no quedaban emparejados entre `3+3` y `4+3` (resuelto en
  `#/contraste_crn`, donde el peor resto de `4+3` sube de `1,11` a `6,18 h`); (2) en
  `3+3` no se modela la ayuda del tercer relevista, en `4+3` las bajas usan una
  cota conservadora y no se simulan bajas de relevistas; (3) en `TAP-03` el `62 %`
  de respaldo en `CUL-03` corresponde al `99,6 %` (al `98 %` sería `54,49 %` y
  `26,20 h`, más exigente); (4) el corte eléctrico solo detiene las máquinas de
  proceso (sin `SUP-03`, AGV ni tiempos de rearranque); y (5) en varios años al
  `98 %` se supera la cota antigua de `300` culatas de `ALM-ENT` y la autonomía
  de tapa baja hasta `34` bastidores (`~7,5 h`, `31` en CRN), aunque el balance
  conjunto de posiciones (`673`) cierre en todos los años base de `4+3`. El tiempo
  real admisible para cambios de herramienta gastada queda acotado por el resto
  sobre `20,9 h` (`21,37–26,60 h/año` al `99,6 %` y `6,18–15,64 h/año` al `98,0 %`
  en `#/contraste_crn`).

#### Averías largas en `OP-20` y `TAP-03`

Son las dos máquinas sin otra igual que siga produciendo. El ensayo para cada una
8, 24 y 48 h con la semilla crítica. Las 24 h junto a agosto empiezan a la hora que
menos margen dejaba al desplazar la respuesta medida a mitad de año. Es una
estimación del peor momento, no una búsqueda.

| Parada | `OP-20` | `TAP-03` |
| --- | ---: | ---: |
| 24 h junto a agosto | `12,10 h` | `15,85 h` |
| 48 h a mitad de año, sin respaldo | `−8,61 h` | `−18,97 h` |
| Cota de las 53 paradas semanales | `20,9 h` | `4,6 h` |

La última fila multiplica por 53 la pérdida máxima por parada de cada familia
(`parada-semanal-u45.json#/familias` y `/revenido`). Es desfavorable: en cigüeñal
supone llenas las plazas previas a `OP-70` en todas las paradas.

**No se exige al fabricante reparar en 24 h.** Lo que publican los servicios
consultados son plazos de respuesta, de envío o de disponibilidad del repuesto, no
de reparación terminada:

- [GROB](https://www.grobgroup.com/en/service-trainings/service-agreements/)
  garantiza en su contrato tiempos de respuesta y de salida de husillos y repuestos,
  y ofrece [reservar un husillo](https://www.grobgroup.com/en/service-trainings/motorized-spindle-service/).
  [Heller](https://www.heller.biz/en/services/spindle-service) anuncia husillos
  reparados de sustitución disponibles en `48 h`.
- El taller [HST](https://hstspindles.com/spindle-repair-turnaround) da de 5 a 10 días
  laborables para una reparación normal y de 2 a 4 para una urgente.
  [BMS](https://bmsspindleservice.com/spindle-removal-and-installation/) cuenta un día
  laborable solo para desmontar y montar.
- [Ecoclean](https://ecoclean-group.net/fileadmin/pdf/ECOCLEAN/Spare_Parts/IT/1902_Flyer_Ersatzteile_IT_final.pdf)
  envía en 24 h los repuestos que tiene en almacén. Su
  [plan de mantenimiento](https://ecoclean-group.us/fileadmin/pdf/ECOCLEAN/SEUS_Service_Training/EN/SEUS_Flyer_Service_Maintenance_EN_2025-04.pdf)
  exige tener el material en planta.

Son ejemplos de otras marcas: no describen el servicio de los equipos comparadores
de esta planta.

**`OP-20`: se adopta `OP-20-RES`.** Una avería de 24 h cumple, pero sus `12,10 h` no
cubren la cota de las paradas semanales. Y una rotura de husillo puede pasar de 48 h,
que a mitad de año ya incumple.

| Opción | Qué resuelve | Qué deja sin cubrir |
| --- | --- | --- |
| Segundo torno `OP-20-RES` | Cualquier avería del primero, sin depender de su plazo de reparación | Cuesta `104.995 €` más el equipamiento. Ya tiene reservados `54,53 m²` |
| Husillo y repuestos críticos propios, con contrato de respuesta rápida | La espera del repuesto | Solo las averías previstas en el stock. El cambio de husillo consume cerca de un día |

La segunda opción solo bastaría si toda reparación acabara con seguridad en 24 h y
las paradas semanales costaran bastante menos que su cota. Nada de eso está
demostrado. El coste del torno de reserva está en la
[inversión de maquinaria](costes-fabricacion.md#complementos-de-las-52-máquinas-nivel-3-12-12-2026).

Dos años con la semilla crítica confirman la decisión, con la avería junto a agosto
(`cierre-limitaciones-u45.json#/casos`):

- *Los dos tornos en servicio.* Una avería de 48 h en uno deja `48,88 h`
  (`averia_OP20_48h_con_reserva_preagosto_s20263041`). El caso usa la reserva todo el
  año, así que es el resultado favorable.
- *Reserva parada que tarda un turno en entrar.* Son 8 h sin ningún torno y quedan
  `29,03 h` (`averia_OP20_cambio_8h_preagosto_s20263041`), por encima de las `20,9 h` de
  la cota semanal. Es el resultado que se usa.

Por eso se exige que `OP-20-RES` produzca piezas buenas **antes de 8 h**. Tiene que estar
instalado, equipado y con el programa y los útiles preparados, y debe hacer piezas de
forma periódica. Para repartir el desgaste y comprobar que ambos funcionan se propone
**alternar los dos tornos por semanas** (uno produciendo y otro preparado, criterio `50:50`
de [Plant](https://www.plant.ca/features/155631) para equipos con reserva), compatible con
el reparto `4+3` seleccionado en cigüeñal ([recorridos y personal](dimensionado-plantilla.md#recorridos-y-salida-al-aseo)). La
[guía RCM de la NASA](https://nasa.gov/wp-content/uploads/2023/06/nasa-rcmguide.pdf)
(§3.3.1.1) recoge esas pruebas para descubrir fallos ocultos en equipos que casi no
trabajan. La frecuencia la fija el plan de mantenimiento.

**`TAP-03`: repuestos en planta, lavado en `CUL-03` y lavado externo.** Una avería de 24 h deja
`15,85 h`, por encima de las `4,6 h` de las paradas semanales. Se adoptan tres medidas, por orden:

1. **Repuestos críticos en planta**, para que mantenimiento los cambie en 24 h como
   máximo: bomba de lavado con su juego de cierres, una resistencia de cada tipo,
   válvulas, boquillas, filtros, un sensor de cada tipo y un módulo de cada tipo del PLC.
   Son las familias que venden los fabricantes de estos equipos
   ([Ecoclean](https://ecoclean-india.com/ecoclean-spare-parts-genuine-parts-for-industrial-cleaning/)).
   La lista final sale del manual de la máquina comprada. Tenerlos importa:
   [NOYEN](https://www.noyen.com/wp-content/uploads/2022/12/General-Service-Conditions_ENG.pdf)
   (§13), comparador de `TAP-03`, repara en 5 días laborables si el cliente guarda el juego
   de repuestos y en 14 si no lo guarda.
2. **Lavado alternativo en `CUL-03`**, listo antes de 8 h. A las cuatro lavadoras de culata
   les sobra capacidad para el 62 % de la tapa sin frenar la culata
   (`reposicion-colas-criticas-u45.json#/averia_con_respaldo`). Una avería de 24 h pasa a
   costar 14,0 h de producción, y una de 48 h, 23,0 h. Las cuatro preformas de un lote
   caben por medidas en la cámara, pero hay que cualificar antes la cuna, el ciclo y la
   limpieza con piezas.
3. **Lavado externo**, si la reparación va a pasar de unas 50 h, cuando ni con `CUL-03`
   se queda la pérdida en 24 h. El taller se homologa antes y debe medir la limpieza según
   ISO 16232 o VDA 19. Existen servicios para paradas imprevistas
   ([Silberhorn](https://www.maschinenbau-silberhorn.de/en/contract-cleaning)), con plazo
   habitual de dos días ([vapic](https://vapic.de/lohnreinigung/)) y con laboratorio en España
   ([Baster](https://baster.es/limpieza-de-particulas/)). No se ha encontrado una tarifa
   pública, así que su coste queda sin valorar.

La norma IATF 16949 pide planes de contingencia para el fallo de equipos clave y
probarlos periódicamente (§6.1.2.3, en las
[interpretaciones de noviembre de 2025](https://www.iatfglobaloversight.org/wp/wp-content/uploads/2025/11/IATF-16949-SIs-Nov-2025.pdf)).
No fija estas soluciones. Para `TAP-03` se mantienen las tres medidas anteriores
(repuestos críticos, lavado alternativo en `CUL-03` y lavado externo); una segunda
lavadora de tapas solo se reconsidera si la cualificación física demuestra que
`CUL-03` no puede dejar limpias las tapas (sin dato publicado para este uso,
declarado como limitación). El efecto de una avería en `ALM-ENT` está en la
[regla de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta).

#### Plan único de emergencias y contingencias (IATF 16949 §6.1.2.3)

Se consolidan en un único marco las respuestas ante fallos de equipos clave,
suministros comunes, falta de personal y cortes de preformas. Fuera del horario
diurno (`08:00–16:00`), el **coordinador de turno** ejerce la primera autoridad
de contención y activa el escalado a Dirección de planta, Mantenimiento,
Calidad o Planificación/Compras según el alcance. Los plazos internos de
diagnóstico y reacción (`≤ 15 min`, `≤ 30 min`, `≤ 1 h`) son objetivos
operativos propios del plan, sin fuente externa publicada.

| Incidencia | Quién decide y escala | Plazo de decisión / activación | Qué se protege primero y respuesta |
| --- | --- | --- | --- |
| Avería larga en `OP-20` | Coordinador de turno + Mantenimiento | Diagnóstico en `≤ 1 h`; `OP-20-RES` produciendo piezas buenas en **`< 8 h`** | Proteger el flujo de cigüeñal (`WIP-CIG-1`). Conmutar al torno de reserva `OP-20-RES` (alternado semanalmente con `OP-20-1`), verificar primera pieza buena y reparar el averiado sin parar la línea. |
| Avería larga en `TAP-03` | Coordinador de turno + Mantenimiento + Calidad (+ Compras si `> 24–50 h`) | Repuestos propios para reparar en `≤ 24 h`; respaldo en `CUL-03` listo en **`< 8 h`**; preaviso a lavado externo si supera `24 h` (y activación obligatoria si `> 50 h`) | Proteger las entregas de tapa y la limpieza `ISO 16232 / VDA 19.1`. Usar repuestos críticos en planta, desviar tapa a `CUL-03` (cualificado) y activar lavado externo homologado. Al `98 %`, una parada de `48 h` solo con `CUL-03` no queda cubierta (`−15,11 h` y rotura en `ALM-ENT`). Segunda lavadora solo si `CUL-03` no cumple limpieza. |
| Fallo de aire comprimido | Coordinador de turno + Mantenimiento | Conmutación automática/inmediata (`< 15 min`) al compresor de reserva | Proteger la continuidad conjunta de las tres familias y la `CMM` (`SUP-03`). Conmutar al compresor de reserva `N+1` ([aire comprimido](inventario-equipos-comerciales.md#aire-comprimido-y-reserva-de-compresores)); si cae la red completa, parada ordenada de CNC y `CMM` antes de bajar de `5,5 bar`. |
| Corte eléctrico | Coordinador de turno + Mantenimiento + Calidad | Respaldo SAI inmediato (`0 s`); evaluación de lotes térmicos antes de reanudar | Proteger primero controles CNC/PLC/servidores/`SUP-03`, refrigeración y descarga segura de `OP-70`, control/registro térmico de `OP-80` y seguridad/PCI (`OP-90` CBN). Retener piezas templadas sin revenir y cestas interrumpidas; recuperar en el orden fijado en [protección eléctrica](inventario-equipos-comerciales.md#protección-ante-corte-eléctrico-y-orden-de-recuperación). Al `98 %`, un corte de `1 h` libera cupos (`17,65 h`) pero no cubre además la cota semanal completa (`−3,25 h`). |
| Fallo de fluidos (`SUP-05-06`) | Coordinador de turno + Mantenimiento + Calidad | Aislamiento inmediato del circuito afectado (`≤ 30 min`) | Proteger las líneas no afectadas mediante los **tres circuitos separados** (taladrina Al, taladrina Fe, aceite CBN; con aislamiento por ramal entre `CUL-01` y `TAP-01` si se exige independencia en aluminio). Detener solo el circuito averiado, contener fugas/contaminación y verificar calidad/limpieza al reanudar. |
| Falta de personal (bajas puntuales o causa común) | Coordinador de turno + RR. HH. / Mandos | Reasignación al inicio del turno (`≤ 15 min`); escalado si persiste `> 1` turno | Proteger las estaciones cuello y seguridad térmica (`OP-20/60/110` nunca `< 3` presentes; `OP-70/80/90` solo personal habilitado). Aplicar reservas del rol, cesiones con **competencia verificada** y relevistas habilitados bajo el reparto `4+3` seleccionado ([plantilla](dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia)); si no se cubre la admisión, priorizar la familia más atrasada frente al cupo sin incumplir jornada. |
| Falta de preformas / corte de proveedores | Planificación + Compras + Coordinador de turno | Aviso inmediato al detectar retraso; distinguir avería propia con envíos firmes (`24–48 h`) de corte de suministro | Proteger el flujo continuo con `ALM-ENT` y la reserva de cliente (`325` bastidores/familia en `ALM-PT`). En averías propias cubiertas (`OP-20`, `TAP-03` con respaldo), lo firme de `24–48 h` se absorbe en patio/esperas y `ALM-ENT`. Las existencias adicionales adoptadas cubren dos cortes de suministro de `48 h` separados al menos `15` jornadas, con un máximo de `390` bastidores al día tras cada corte ([regla de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)). |

**Pruebas y revisión periódica (IATF 16949 §6.1.2.3):** el plan debe **probarse
periódicamente** (conmutación semanal de `OP-20-RES`, pruebas del compresor de
reserva y SAI, simulacro de desvío `TAP-03 → CUL-03` y verificación de matriz de
competencias) y **revisarse al menos una vez al año** (y tras cada incidencia
grave o cambio de equipo/proveedor) por Dirección de planta, Mantenimiento,
Calidad y Planificación.

#### Refuerzo de mantenimiento adoptado

Se mantiene `cov4` con un mecánico, un especialista eléctrico/CNC y dos
polivalentes por turno. El [contraste de mantenimiento](../scripts/fabricacion/comparar_refuerzo_mantenimiento.py)
justificó el refuerzo en el reparto anterior, donde trasladar el preventivo
a días sin producción no aseguró el plazo con averías solo mecánicas.
El [año con cobertura continua](#corte-anual-con-cupos-exactos) mantiene
`cov4` y ejecuta el preventivo previsto.

#### Cola de `CUL-02` y ocupación del personal directo

Se mantienen los límites físicos fijados en el estudio previo de colas
(`cola-ocupacion-u45.json`, antecedente de ocho oleadas a `54,1 pz/h` de
[`medir_cola_ocupacion_u45.py`](../scripts/simulacion/medir_cola_ocupacion_u45.py)),
sin detraer de `CUL` la cobertura de `CUL-03`. Los valores vigentes de colas,
`ALM-ENT`, `reserva_culata` y ocupación que siguen proceden de
`plazo-cobertura-continua-u45.json` y `reposicion-consumo-real-u45.json`.

| Buffer acotado | Plazas (pz) | Espacio |
|---|---:|---|
| Entrada de `CUL-01-BRUTO` | `16` | Un soporte de dos piezas por máquina, en su banda frontal |
| Salida de `CUL-01-CIERRES` | `36` | Un soporte de dos piezas por máquina, en su banda frontal |
| Cola de `CUL-02` | `4` | Una cuna en el bloque de `WIP-CUL-1` |
| Salida de `CUL-02` | `8` | Dos cunas en el bloque de `WIP-CUL-1` |

Son los mismos soportes que ya usan los demás extremos de `CUL-01`. Las tres
cunas nuevas y las seis de `WIP-CUL-1` (`24` piezas) ocupan `10,8 m²` netos de los
`48 m²` del bloque, contiguo a `CUL-02`, a razón de `1,2 m²` por
[cuna](distribucion-planta.md#circuito-de-portapiezas-de-cul-01).

La espera de preformas se compara con el espacio que queda en `ALM-ENT`.
De los 29 huecos por encima del mínimo, cuatro corresponden a recogida y
depósito según [intralogística](intralogistica-automatizada.md). A doce piezas
por bastidor quedan 300 piezas netas
(`plazo-cobertura-continua-u45.json#/alm_ent`).
Esa comparación (`cabe_alm_ent`) solo mira la culata y no acredita que quepan las
tres familias. El espacio conjunto lo comprueba el
[balance de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta).

Con cobertura continua, sin bajas el máximo de espera es de cuatro
bastidores. Con bajas se llega a doce
(`#/casos/c54.5_cov4_r100_s20261131_bajas`). En las doce trayectorias la
cola de `CUL-02` permanece en cuatro piezas. El inventario de ciclo de
culata queda en `120` bastidores (`/reserva_culata`).
El cigüeñal también espera en `ALM-ENT`, hasta 28 bastidores (336 piezas) con y
sin bajas en esas doce trayectorias, más que las 300 netas
(`reposicion-consumo-real-u45.json#/cola_max_bastidores`). En la semilla crítica
`20263041` llega a 94 bastidores (`1.128` piezas,
`reposicion-colas-criticas-u45.json#/cola_max_bastidores`).
El
[balance de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
cruza esas colas con las entregas.

La ocupación de cada caso sin bajas figura en `/ocupacion`. Con cobertura
continua la pausa no detrae horas de puesto. `Manual` sigue incluyendo los
reglajes automáticos modelados como manuales. El puesto abierto incluye las
horas finales tras liberar el cupo. Las esperas de sincronización no
equivalen a personal retirable.

#### Hipótesis y alcance de la evidencia

- Tres semillas y dos repartos son una sensibilidad, no una acreditación
  (véase la [decisión sobre la campaña](#decisión-sobre-una-campaña-de-fiabilidad)).
- Las leyes de avería y `CV = 0,05` son hipótesis. No se ha simulado el `95,0 %`
  en el que la
  [campaña larga](#campaña-larga-continua-de-18000-entradas-por-familia-en-u-45-com)
  muestra deriva.
- El año nominal no incluye averías de varias horas en una máquina única. Se
  [ensayan aparte](#averías-largas-en-op-20-y-tap-03): 48 h cerca del cierre del año
  cumplen, pero a mitad de año no.
- En el año nominal el preventivo ocupa técnicos pero no para máquinas. El efecto de
  pararlas se [ensaya aparte](#recorridos-averías-largas-preventivo-y-retrabajos). Se programa hasta 5.640 h
  sin contar la pausa de agosto, mientras que el vaciado previo cuenta como
  presencia, así que la parte que corresponde a esas horas cae después del
  corte. El sesgo es ligeramente favorable y pequeño frente al margen.
- `η = 0,9906` común a las tres familias, sin tasas de retrabajo ni rechazo por
  puerta. Los retrabajos se
  [ensayan aparte](#recorridos-averías-largas-preventivo-y-retrabajos) hasta el
  `2 %`. Con una tasa mayor el sesgo sería favorable al plazo. Las
  preformas están siempre disponibles, lo que exige cumplir las
  [condiciones de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta).
- Seis trayectorias adicionales usan las bajas netas de cada turno del
  [cuadrante](dimensionado-plantilla.md#cuadrante-anual-por-rol) con reservas
  para el 7,71 % de absentismo. Se descuentan las bajas de producción por
  grupo o zona y las de mantenimiento por especialidad. Las intervenciones
  iniciadas se terminan y la siguiente asignación depende de los presentes.
  El vaciado previo a agosto conserva el último equipo y el calendario de bajas
  se reanuda al abrir. Las bajas de calidad, manutención y coordinación
  se valoran en el cuadrante, fuera del caudal simulado.
- Los retornos, el laboratorio con incidencias y las interrupciones de
  suministro se mantienen como sensibilidades.

Para comprobar el circuito completo se ejecuta
`scripts/uv.ps1 run --locked python scripts/simulacion/validar_plazo_cobertura_continua_u45.py --nivel0`.
Se omite `--nivel0` solo para recalcular el año en cobertura continua; el
registro histórico de ocho oleadas (`plazo-reparto-u45.json`) se conserva solo
como archivo de trazabilidad. El balance de posiciones
de `/reserva_culata` se obtiene de los picos guardados y de la cadencia,
sin volver a simular.

## Comprobaciones exploratorias del piloto ampliado

El piloto actualizado contiene ensayos de cola de CUL-02, suministro,
laboratorio y seis enlaces, con 3.600 entradas por familia en la batería P2.
Son trayectorias exploratorias, no un cierre anual. En la sensibilidad al 104 %
de cadencia, acotar la cola de CUL-02 a 32 piezas da un pico de 32, frente a
59 sin límite, y 3.440 frente a 3.438 salidas de culata al corte en las dos
trayectorias ensayadas. No se puede atribuir esa diferencia al límite con
confianza estadística. La reserva manual estática del 15 % es una holgura de
diseño; no debe añadirse como pérdida al DES, que ya representa tiempos
manuales, desplazamientos y pausas.

Con cinco bastidores, Q-TAP alcanza el límite de 60 piezas y bloquea la
descarga siete veces en las cuatro réplicas de A996 y dos en las de A980.
Con seis, los máximos son 72 y 62 piezas, respectivamente, sin bloqueo.
En A996 se liberan de media 3.566 tapas con cinco y 3.566,5 con seis.
En A980 se liberan 3.559 con ambas configuraciones. El sexto bastidor
evita bloqueos en estos ensayos, pero la diferencia de entregas es pequeña.

El traslado sale al reunir cuatro muestras o antes si se bloquea una descarga
por retención o se alcanza el corte. La espera media de agrupación es 407,66 s
y el tiempo medio de liberación, 1.272,96 s. Con las incidencias supuestas
son 402,17 y 1.440,88 s. La trayectoria de averías próximas de OP-20 y CUL-03
(`proximas_op20_y_cul03` en `piloto-integrado-u45.json#/riesgos_p2/riesgo_10_paradas_multiples`)
alcanza un déficit máximo transitorio de 20 culatas, 20 tapas y 52 cigüeñales,
con saldo cero al corte de llegadas (solo la parada tardía de OP-20 a 8 h del
corte deja 6 cigüeñales pendientes de liberar y 10 en proceso en la ventana de
3.600 piezas; en el año completo, las 6/6 trayectorias del
[corte anual](#corte-anual-con-cupos-exactos) liberan todos los cupos antes de
las 5.640 h). Con una interrupción recuperable de
suministro de cuatro horas quedan 240 culatas, 64 tapas y 304 cigüeñales en
curso al corte. El vaciado posterior no cuenta como entrega en fecha.

El piloto guarda estos resultados en `riesgos_p2` con `--incluir-p2`.
Las horas de desplazamiento de la ventana de costes se estiman en proporción
a la duración de la corrida completa.
