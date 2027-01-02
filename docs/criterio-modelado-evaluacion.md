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
integra la manutención en el modelo estocástico; el tráfico en
pasillo se evalúa en [intralogística automatizada](intralogistica-automatizada.md#encaje-de-la-manutención-en-planta),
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
siguen como opciones sujetas a licencia y utilidad para el estudio.

La definición de operaciones, el uso de Fusion y CoroPlus y el alcance de las
comprobaciones mecánicas se concretan en el
[contexto de la fase de fabricación](diseno-fabricacion-estudio.md#método-de-definición-y-comprobación).

## Simulación, averías y buffers

El estudio usa simulación de eventos discretos. Las réplicas de Montecarlo
estiman incertidumbre con semillas controladas en el mismo modelo. La elección
de distribuciones para llegadas, procesos, transporte, fallos y reparación
depende del fenómeno y de la evidencia. Poisson solo se empleará cuando su
variable y sus supuestos sean adecuados.

### Dónde se consultan los resultados

Este documento recoge el método, los supuestos y las decisiones. Los resultados
están en `data/fabricacion/resultados/`, dentro del
[almacén SQLite](almacen-datos.md), y cambian al repetir cada ensayo.

| Ensayo | Script | Registro |
| --- | --- | --- |
| Disponibilidad y averías | [`contrastar_disponibilidad_estocastica.py`](../scripts/simulacion/contrastar_disponibilidad_estocastica.py) | `contraste-disponibilidad-estocastica.json` y `contraste-disponibilidad-estocastica-largo.json` |
| Continuidad de las tres familias | [`contrastar_continuidad_fabricacion.py`](../scripts/simulacion/contrastar_continuidad_fabricacion.py) | `contraste-continuidad-fabricacion.json` |
| Manutención comercial | [`contrastar_manutencion_comercial_iu.py`](../scripts/simulacion/contrastar_manutencion_comercial_iu.py) | `contraste-manutencion-comercial-iu.json` |
| Piloto por ventanas | [`piloto_integrado.py`](../scripts/simulacion/piloto_integrado.py) | `piloto-integrado.json` |
| Capacidad en saturación | [`ensayar_capacidad_reparto.py`](../scripts/simulacion/ensayar_capacidad_reparto.py) | `capacidad-cobertura-continua-p08.json` |
| Capacidad en saturación con bajas | El mismo ensayo con `--con-bajas` | `capacidad-cobertura-continua-bajas.json` |
| Corte anual | [`validar_plazo_cobertura_continua.py`](../scripts/simulacion/validar_plazo_cobertura_continua.py) | `plazo-cobertura-continua.json` |
| Fiabilidad del plazo | [`ensayar_fiabilidad_plazo_cobertura_continua.py`](../scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py) | `fiabilidad-plazo-cobertura-continua.json` |
| Averías por tipo | [`ensayar_averias_por_tipo.py`](../scripts/simulacion/ensayar_averias_por_tipo.py) | `averias-por-tipo.json` |
| Ausencias largas y de causa común | [Plantilla](dimensionado-plantilla.md#ausencias-fuera-del-sorteo-independiente) | `plazo-ausencias.json` |
| Cortes de suministro | [`comprobar_reposicion.py`](../scripts/simulacion/comprobar_reposicion.py) | `reposicion-consumo-real.json` y `reposicion-colas-criticas.json` |
| Una máquina menos por etapa | [`ensayar_parque_minimo.py`](../scripts/simulacion/ensayar_parque_minimo.py) | `ensayo-parque-minimo.json` |
| Entregas al cliente | [`comprobar_entregas_cliente.py`](../scripts/simulacion/comprobar_entregas_cliente.py) | `entregas-cliente.json` |
| Fines de semana y festivos | [`evaluar_parada_semanal.py`](../scripts/simulacion/evaluar_parada_semanal.py) | `parada-semanal.json` |
| Averías largas, preventivo y retrabajos | [`ensayar_averias_y_preventivo.py`](../scripts/simulacion/ensayar_averias_y_preventivo.py) | `fase2-huecos.json`, `averias-preagosto.json` y `cierre-limitaciones.json` |
| Tiempos límite ante una avería larga | [`planificar_respuesta_averias.py`](../scripts/simulacion/planificar_respuesta_averias.py) | `respuesta-averias.json` |
| Prueba conjunta | [`ensayar_prueba_conjunta.py`](../scripts/simulacion/ensayar_prueba_conjunta.py) | `prueba-conjunta.json` |

### Contraste Monte Carlo sobre reloj nominal con `LeyFallo` operativa

El modelo avanza el reloj de fallo solo durante la ocupación de la máquina
y reanuda la fase tras la reparación. La exposición se define por recurso.
Los puestos manuales conservan `f = 0,85`. El takt de entradas es
`66,908104 s`, con disponibilidad técnica y OEE diagnóstico tratados aparte.
Las hipótesis de disponibilidad están en
`data/fabricacion/fuentes/metricas-disponibilidad-proceso.json`.

El [contraste de disponibilidad](../scripts/simulacion/contrastar_disponibilidad_estocastica.py)
define una sola vez en `ESCENARIOS_DISPONIBILIDAD` los escenarios de las 79 máquinas
(`R0_nominal`, `A996_base`, `A996_largas` y `A980_ZF`) y ensaya aparte una parada de 45 min de `OP-20`
(`contraste-disponibilidad-estocastica.json#/ensayos_parada_puntual`). La
decisión de parque se desarrolla en
[distribución](distribucion-planta.md#parque-de-partida-para-el-inventario-comercial).

### Campaña larga continua de 18.000 entradas por familia

El mismo script usa `--modo largo` para simular dos ciclos de preparación de
9.000 entradas por familia con un solo arranque. Conserva colas y estados y mide
el segundo ciclo antes del vaciado, para no confundir el régimen estable con el
llenado inicial. Usa el reloj nominal y tres mantenedores. La precisión buscada
es una semiamplitud del IC95 del 5 % en los indicadores principales.

La campaña describe un horizonte finito: no acredita el año ni otra dotación de
mantenimiento. La precisión alcanzada y el vaciado están en
`data/fabricacion/resultados/contraste-disponibilidad-estocastica-largo.json`.

Para estudiar la repetibilidad de tiempos, el
[dataset de Martinez y colaboradores](https://pmc.ncbi.nlm.nih.gov/articles/PMC12185752/)
aporta repeticiones de laboratorio sujetas a comprobar su comparabilidad. La
[regresión de Armillotta](https://d-nb.info/1230382232/34) estudia tiempos de
piezas distintas.

### Implementación y comportamiento del modelo

El [dimensionado de plantilla](dimensionado-plantilla.md) reúne las cargas
manuales calculables, los bloques sin datos suficientes y el contrato de fases
de atención. El ensayo sintético comprueba la contención de operarios en un
prototipo separado. Todas las corridas de planta usan un único
[motor en C++](../src/simulador/motor.py); la determinista es el mismo motor sin
azar. La cobertura continua `H-RES-01`
([personal_planta.py](../scripts/simulacion/simulacion_estocastica/personal_planta.py))
reserva personal durante todo el ciclo. El personal directo de producción (fases
del catálogo, grupos dedicados o polivalentes, interrupción y reanudación
`preempt-resume` ante averías y esperas separadas de `sobre_recurso`) está en el
motor.
El [piloto integrado por ventanas](#piloto-integrado-por-ventanas-y-capacidad-anual)
incorpora la cobertura operativa por turno al flujo de las tres familias.

El motor de eventos está en C++ y el resto del modelo reproducible, en Python.
Simio queda como ampliación opcional para contraste o visualización si está
disponible y aporta valor. El estado de piezas, máquinas y personas vive en el
motor; Python describe las entradas y los escenarios y analiza los resultados.
El motor solo usa la biblioteca estándar de C++ y toma de NumPy los
números aleatorios; las versiones del entorno reproducible están en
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
descartadas. La capacidad y la continuidad de la planta se tratan en el
[cierre de capacidad](#cierre-de-capacidad-para-v300000). Los costes tienen su
[documento](costes-fabricacion.md).

Antes de usar réplicas estocásticas para decidir, el modelo deberá superar casos
deterministas y extremos que comprueben balance de materiales, precedencias,
unidades, ausencia de fallos, buffers nulo y amplio, fallo crítico y capacidad
insuficiente. Las series temporales y trazas de ocupación, estados, producción y
recuperación apoyarán esa verificación; una animación espacial será opcional.

## Contraste de continuidad de las tres familias

El [ensayo](../scripts/simulacion/contrastar_continuidad_fabricacion.py) usa el
perfil `dedicado` con los traslados fijos del encaje `I-45`. Compara el nominal
con y sin viajes y la pérdida de una unidad en `CUL-04`, `TAP-03` u `OP-20`, y mide
el atraso frente al nominal en una ventana posterior al llenado.

Los viajes representan tiempo de ida, calculado a `1,5 m/s`, y el modelo conserva
los lotes de proceso. La flota, los retornos, el bloqueo por plazas y el tiempo de
enfriamiento se tratan en los contrastes posteriores.

Los resultados están en
`data/fabricacion/resultados/contraste-continuidad-fabricacion.json`.
Usa `--comprobar` para verificar el balance y las asignaciones en cada evento.

### Enfriamiento forzado en WIP-CIG-2B

Para `OP-80 → WIP-CIG-2B → OP-90` se adopta **enfriamiento forzado en aire de
60 min**, con **3 cestas (108 piezas) en 40 m²**. Es una estimación de orden de
magnitud para 42CrMo4, de 180 °C a 40 °C con ambiente a 22 °C: con ventilación
forzada cabe en ese tiempo y en aire en calma no. El cálculo emplea una masa
aproximada de 28,5 kg antes del rectificado, `c_p ≈ 470 J/(kg·K)`, área efectiva
de unos 0,25 m², `h ≈ 35–50 W/(m²·K)` con ventilación y 12–18 en aire en calma.
La comprobación espacial usa la envolvente del horno comparador
`Nabertherm W 2200` (1,00 × 2,25 m por cesta).
La validación térmica y de acceso con la cesta ofertada queda fuera del alcance
digital al no haberse consultado a fabricantes.

## Contraste simétrico de continuidad y manutención en `I-45` y `U-45` comerciales

El [contraste](../scripts/simulacion/contrastar_manutencion_comercial_iu.py) vigente
cubre solo `U-45`. La comparación con `I-45` es un registro cerrado, que se
recupera en la copia del almacén del commit `e183a78`. Ambos grafos
usaron el mismo parque, takt nominal, perfil `dedicado` y unidades de
transferencia de 4, 12 o 36 piezas, con `15 s` de recogida y otros `15 s` de
depósito por misión. El contraste vigente toma `40 s` y deposita en `30 s` con los
AGV de taller, los máximos de la ficha del MiR1200
([intralogística](intralogistica-automatizada.md#encaje-de-la-manutención-en-planta)),
y conserva `15 s` en el eje térmico. La ida va cargada y el retorno a `1,5 m/s`.
El destino se reserva antes de ocupar el medio.

- Las flotas de cada caso se leen en `#/layouts/U-45/flota_base_85` y
  `#/layouts/U-45/flota_total_con_cul01_local`. La flota adoptada está en
  [intralogística automatizada](intralogistica-automatizada.md).
- `WIP-CIG-1` tiene cuatro plazas para acotar el atraso ante el paro de `OP-20`.
  `WIP-CIG-2B` tiene tres cestas porque con dos aparecía espera por destino en `G-07`.
- Las cinco paradas se ensayan por separado. El conflicto dinámico entre
  vehículos y el circuito de portapiezas se contrastan aparte en
  [intralogística automatizada](intralogistica-automatizada.md#encaje-de-la-manutención-en-planta),
  quedando la simulación multi-vehículo continua con relevos y auxiliares fuera
  del alcance digital del TFG.

Flotas, cargas, buffers y paradas están en
`data/fabricacion/resultados/contraste-manutencion-comercial-iu.json#/layouts`.
La [decisión espacial](distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)
combina ese resultado con distancias, frentes y superficie exterior.

## Cierre del parque de CUL-01

Se adopta el [parque de 45 centros dedicados (`8+19+18`)](distribucion-planta.md#capacidad-de-cul-01-con-44-y-45-centros)
como referencia de diseño y presupuesto para los
estudios de fabricación e implantación. El [contraste de CUL-A](distribucion-planta.md#parada-puntual-en-cul-a)
trata el margen de capacidad y la respuesta a la parada puntual. El flujo de las
tres familias desde recepción hasta control final se estudia en el
[contraste de continuidad](#contraste-de-continuidad-de-las-tres-familias)
y el [modelo de manutención](#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales).

## Configuración de referencia y límites de la simulación

**`U-45` comercial** es la
[configuración interior de referencia](distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)
para la fase siguiente de detalle conforme a `VDI 5200 Blatt 1`. Se comparó con
`I-45-COM` sobre el mismo parque y reloj nominal (`66,908104 s/entrada`). El parque
y la plantilla operativos se desarrollan en el [dimensionado de intralogística
automatizada](intralogistica-automatizada.md).

La demanda es una hipótesis del caso genérico. Su alcance y las rutas de
estudio están en la [definición del emplazamiento](definicion-emplazamiento.md)
y en las [rutas de fabricación](rutas-fabricacion.md). El montaje y ensayo del
motor, la validación industrial y la calibración en taller quedan fuera del
estudio. La [evaluación económica](costes-fabricacion.md) se refiere a la configuración elegida.

### Piloto integrado por ventanas y capacidad anual

El [piloto](../scripts/simulacion/piloto_integrado.py) admite por defecto una
pieza de cada familia cada `66,908104 s`. Cuenta las salidas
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
- **Manutención.** Usa la flota adoptada (`TALLER_AL_HORIZ` `7` activos,
  `TALLER_FE_HORIZ` `7` activos, `TERMICO_OP80` `1`, `CUL01_CELDA` `6`), los
  lotes, las devoluciones obligatorias de portapiezas (`CIRCUITOS`,
  `PILA_VACIOS`) y las plazas finitas del contraste comercial, e incluye las
  misiones de frontera `OP-IN -> ALM-ENT` (`L-01` y `L-03A`). En las subflotas
  de nave (`Al` y `Fe`) el motor modela posición individual por vehículo,
  aproximación vacía `O-D` previa a la recogida, despacho por carga más cercana
  con tope anti-inanición de `1.800 s` y recarga individual escalonada del
  `10 %` (`600 s` cada `5.400 s` de trabajo); la sensibilidad de tráfico
  desacoplado y averías AGV se registra en
  `data/fabricacion/resultados/cribado-agv-anual.json` y se resume en
  [intralogística automatizada](intralogistica-automatizada.md). Los seis
  enlaces de `CUL-01` operan con vehículos compartidos, cunas de `2 pz` y
  `4 pz`, plazas `ESP-*` y existencias finitas de soportes.
- **Máquina que recibe la pieza.** Entre varias máquinas iguales libres, la de menor número. Es un
  supuesto: es el desempate habitual al programar máquinas paralelas
  ([Schutten, 1996](https://ris.utwente.nl/ws/files/6852374/Schutten96list.pdf), apdo. 2) y no se ha
  encontrado cómo se elige en planta. Carga más las primeras máquinas de cada recurso y, donde están
  alejadas, influye en lo que se anda. Se conserva por reproducibilidad mientras falte
  una regla de despacho observada. En la base operativa por intervención no hay
  contadores periódicos de reglaje; el contraste corto conserva `rotativo` frente a
  `referencia` (`data/fabricacion/resultados/sensibilidades-motor-des.json#/casos`). La rotación empieza
  tras la última unidad asignada, respeta los amarres y omite las ocupadas.
- **Averías.** Parada puntual de `OP-20` con `45 min` de
  reparación. Los escenarios `A996_base`, `A996_largas` y `A980_ZF` leen sus
  parámetros de `ESCENARIOS_DISPONIBILIDAD` con `CV = 0,05`. El modelo anual
  distingue además la cola común de los polivalentes de la cobertura efectiva
  por especialidad (`mec`, `elec`, `poli`, reparto `70/30`) y el preventivo
  interno L–V (`cobertura-turno.json`). El desplazamiento del técnico y la
  primera pieza tras avería mecánica actúan como suelo mínimo dentro de la
  reparación sorteada ([vuelta a producción](#reglas-de-operación-de-la-planta-simulada)).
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

El piloto ensaya también, en ventanas cortas y no en un año, la retención de tapa con un
bastidor menos y el laboratorio (`piloto-integrado.json#/retencion_y_laboratorio`). De ahí
sale el sexto bastidor de `Q-TAP`, porque con cinco la descarga pasa más horas bloqueada. El
traslado de muestras sale al reunir cuatro, o antes si se bloquea una descarga por retención o
se alcanza el corte; se compara con llevarlas de una en una y con calibraciones, una avería y
repeticiones en la CMM.

### Reglas de operación de la planta simulada

Todos los ensayos parten de la misma planta, la que devuelve sin argumentos
[`planta.entradas()`](../src/simulador/planta.py), y cada uno cambia solo lo que declara. Su
huella (`planta.huella()`) identifica con qué planta se calculó un registro. Reglas y supuestos:

- **Averías y disponibilidad.** Todas las máquinas comparten reparación **lognormal** sin truncar
  por arriba y tiempo entre averías exponencial sobre horas ocupadas con
  `media entre averías = media de reparación · A_T / (1 − A_T)`, definidos una sola vez en
  `ESCENARIOS_DISPONIBILIDAD` ([`contrastar_disponibilidad_estocastica.py`](../scripts/simulacion/contrastar_disponibilidad_estocastica.py)):
  - *Base (`A996_base`):* `A_T = 99,6 %`, reparación media `45 min`, `σ = 0,95` (`186,75 h` entre
    averías), dentro del rango de [Mahajan, Gargama y Sonawane (2024)](https://doi.org/10.21203/rs.3.rs-4928099/v1)
    (14 máquinas de una línea de motores; lognormal en todas las reparaciones, `σ` entre `0,59` y
    `1,15`, medias calculadas entre `30` y `67 min` deducidas del texto en minutos).
  - *Averías largas (`A996_largas`):* `A_T = 99,6 %`, reparación media `4 h`, `σ = 1,0` (`996 h`
    entre averías), y *Planta peor (`A980_ZF`):* `A_T = 98,0 %`, reparación media `4 h`, `σ = 1,0`
    (`196 h` entre averías), dentro del rango de
    [Todmal et al. (2022)](https://ieomsociety.org/proceedings/2022india/484.pdf) (`3,4–4,3 h`) y
    [Shen et al. (2017)](http://dx.doi.org/10.17531/ein.2017.4.15) (`5,6 h` en cinco CNC).
  - *Relación con el preventivo.* `A_T` es la disponibilidad correctiva de una planta que cumple su
    [plan de preventivo](dimensionado-plantilla.md#correctivo-y-preventivo), exigido por
    `IATF 16949` §8.5.1.5, y no la de una planta sin mantenimiento. La tasa de fallos por hora
    ocupada es una entrada: el motor no la cambia al mover o quitar preventivo.
  - *Viaje, primera pieza y espera.* Según las definiciones de `VDI 3423` que reproducen
    [un despacho técnico](https://maschinenkanzlei.de/maschinenverfuegbarkeit-vdi-3423-sachmangel/)
    y [4ming](https://4ming.de/de/forming-handbuch/nutzungsgrad-und-verfuegbarkeit/) (cap. 26.6),
    la espera al servicio y las pruebas tras reparar ya cuentan en la indisponibilidad técnica, y el
    preventivo va en un tiempo propio. Por ello, en las averías el tiempo sorteado incluye viaje del
    técnico y primera pieza buena tras avería mecánica; si el sorteo sale menor, la parada dura ese
    mínimo (`max(sorteo, viaje + primera pieza)`). Absorber la primera pieza tras avería mecánica
    dentro de `u.reparacion_prevista` evita el doble cómputo `VDI 3423` con sesgo despreciable en
    el `MTTR` medio y efecto marginal sobre la carga del personal directo. La espera a un técnico
    libre se cuenta aparte (supuesto desfavorable declarado).
  - *Limitaciones declaradas.* En estos tres escenarios todas las máquinas comparten la misma ley y
    los vehículos no se averían; los de [averías por tipo](#averías-por-tipo) sí los distinguen. Las
    fuentes no detallan qué paradas registran como avería, el `99,6 %` sigue siendo hipótesis sin dato propio y no se ha
    podido leer `VDI 3423` íntegra. El reloj operativo del motor avanza durante toda la ocupación
    de máquina (proceso, preparación y espera de operario en máquina ocupada).
- **Vuelta a producción.** Tras un cambio de amarre, una reposición manual por desgaste, cada apertura y las paradas fijadas no preventivas (corte eléctrico
  o avería mayor fijada), las máquinas con husillo, la inducción y la equilibradora sacan una
  primera pieza buena comprobada en el puesto durante el tiempo de ensayo de su familia en la CMM
  (`VDA 6.3` P6.2.2/6.2.6 e `IATF 16949` §8.5.1.3/§8.5.1.4; [FAQ 23](https://www.iatfglobaloversight.org/wp/wp-content/uploads/2021/04/IATF-16949-FAQs_April-2021.pdf#page=20)
  limita la validación a cuando proceda y no fija frecuencias; el tiempo no está publicado en
  [rutas](rutas-fabricacion.md#reposición-de-herramienta-gastada-y-cambio-de-fresa) y no ocupa la
  CMM). En averías mecánicas sorteadas esa primera pieza queda absorbida como suelo dentro de la
  propia reparación para no doblar la pérdida. Si coinciden varios motivos en el mismo
  paso, el operario verifica una sola vez antes de liberar la pieza. El caso `sin_verificar_reglaje` aísla
  el efecto de la comprobación tras cambio de amarre (y, en los contrastes históricos con lote,
  tras reglaje de lote). En cada apertura las máquinas con husillo se
  calientan `20 min` antes; el reloj salta el cierre, así que el ciclo en curso acaba antes de
  cerrar y el calentamiento precede al siguiente.
- **Respaldos.** Tras una avería sorteada en `OP-20` o en `TAP-03`, el puesto recupera el flujo al
  cabo de `1 h` si la reparación no ha acabado: entero con `OP-20-RES` y, con `CUL-03`, la parte
  de tapa que le cabe con la disponibilidad mínima del `98 %` (`planta.respaldos` y
  `planta.lavado_tapa_en_cul03`). El técnico sigue con
  la máquina averiada, y si falla también el respaldo no hay relevo hasta que se repara la primera. El
  modelo no ralentiza la culata mientras `CUL-03` lava tapa. Se conserva esta
  aproximación como cota optimista del servicio conjunto. Al operar sin reglaje periódico en
  `CUL-03`, la fracción usa los ciclos operativos sin prorrateo estático y distingue la primera
  entrada a la cuna de tapa —ya incluida en la activación del respaldo de `1 h`, sin duplicarla—
  de las alternancias sucesivas, en las que cada ciclo de desvío y retorno paga ambos cambios de
  cuna (`2 × CAMBIO_CUNA_H`) sin descontar ningún reglaje periódico inexistente. El DES no reserva la
  cámara ni a quien la atiende durante el desvío, por lo que no demuestra que
  ambas familias puedan cumplir simultáneamente durante la avería y se mantiene el contrato de lavado
  externo. Las paradas fijadas de los ensayos de
  avería larga no usan el respaldo, porque miden cuánto se puede perder sin él.
- **Servicios comunes.** El piloto corta durante una hora a partir de la quinta
  hora cada uno de los [tres circuitos independientes](inventario-equipos-comerciales.md#circuitos-de-fluidos-de-corte-y-rectificado)
  por separado (`taladrina_al`, `taladrina_fe`, `aceite_cbn`). En `aire` se supone
  perdida la red incluso con la reserva. Se paran los husillos de las tres familias
  y se suspenden los nuevos ensayos y calibraciones de CMM hasta recuperar el aire.
  Se supone que el ensayo en curso termina y el técnico puede trasladar muestras. Los demás
  consumidores quedan fuera. Es una duración de contraste común con el corte
  eléctrico, sin estimar frecuencia ni tiempo real de recuperación. Las unidades
  afectadas comparten el fin del corte sin esperar un técnico por máquina.
  Una avería o bloqueo previo puede retrasar la vuelta individual.
- **Frontera operativa.** Quedan fuera las colas internas de preajuste, las rutinas
  de fluidos y compresores, los recorridos de residuos y la organización interior
  de las salas de apoyo. Solo se carga su efecto explícito en producción. Si los
  residuos bloquean una máquina o compiten por un conductor de muelles, habrá
  que revisar esta separación.
- **Ciclos interrumpidos.** En inducción, revenido y lavado, la carga cortada se retiene
  `30 min`, el mismo supuesto que el retrabajo, y repite el ciclo entera. En las demás máquinas
  sigue donde se quedó. [CQI-9](https://uploads-ssl.webflow.com/5ce60004d355ee060ae09de8/6070634bea45a1f34b572c55_CQI-9%204th%20Ed%20AMP%20041021.pdf)
  (2.8 y 1.14) pide apartar la carga hasta decidir qué se hace con ella, y no dice cuándo puede
  seguir. Un corte breve sin salir de la tolerancia del revenido solo alargaría la permanencia,
  pero se repite siempre, que es lo desfavorable.
- **Bajas.** Cada turno trabaja con quien queda tras las reservas, las cesiones y los
  [relevistas que ocupan un puesto](dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia).
- **Preventivo.** Para la máquina al acabar un ciclo y con técnico disponible. Si tiene trabajo en
  cola se aplaza hasta un turno, para que en los cuellos caiga en un hueco si lo hay.
- **Reglaje por intervención.** Ni `20` ni `1.000` piezas tienen respaldo como intervalo
  periódico de reglaje en operación (`20` procedía de un prorrateo estático de estudio y `1.000`
  de una hipótesis de campaña). En el DES (`planta.entradas()`), las estaciones dedicadas
  monorreferencia parten ya montadas en régimen estable (`lote_preparacion = 0`), separando el
  montaje inicial de puesta en servicio y el recuento estático de estudio de la operación diaria.
  Solo se cobra reglaje cuando existe una intervención real: el cambio de amarre del tercer centro
  compartido de `OP-60/110` (campaña supuesta de `48` piezas, tiempo de preparación del amarre
  entrante y primera pieza única), la reposición escalonada por desgaste, el
  calentamiento y primera pieza tras apertura y el MTTR mecánico (sin duplicar inspección). La
  compensación en proceso, el palpado, el soplado y el relevo de bridas ya forman parte del ciclo,
  y el preajuste externo pertenece a `SUP-04`; referencias industriales de control en proceso y
  gestión de vida ([Renishaw IPC](https://www.renishaw.com/en/ipc-intelligent-process-control--32497),
  [Haas Advanced Tool Management](https://www.haas.co.uk/resources/better-techniques/milling-tips/advanced-tool-management/))
  no fijan intervalos ni vidas para esta planta. En recepción, bancos, lavado, metrología y
  tratamiento térmico se separan del reglaje la logística, el muestreo, la calibración, los baños,
  el mantenimiento y las reaperturas, sin suprimir ciclos ni controles existentes.
  El [contraste corto](../scripts/simulacion/sensibilidades_motor_des.py) compara la nueva base
  por intervención (`referencia` y `sin_verificar_reglaje`) con los lotes históricos `20` y
  `1.000` (`culata_20` y `culata_1000`) a igual semilla y admisión
  (`data/fabricacion/resultados/sensibilidades-motor-des.json#/casos`). El plazo anual se evalúa en la campaña de fiabilidad.
  La utilización suma proceso y preparación hasta el final de la admisión y divide
  por el tiempo abierto de todas las unidades del banco en esa ventana. La reparación,
  el WIP y las salidas al corte usan la misma instantánea. Las caminatas, los máximos
  de cola y la última salida incluyen el vaciado. Solo se programan preventivos de la
  ventana de admisión. Solo en el ensayo uniforme se garantiza al menos una
  reposición por operación. Para las vidas largas se usa el diagnóstico anual.
- **Desgaste de herramienta.** En el mismo registro, `taladrado` conserva como control
  la misma intervención manual en OP-60 y OP-110. En los dos ensayos uniformes
  cada unidad empieza con herramienta nueva. Sus variantes con sufijo `_escalonado`
  arrancan con ⌊iL/N⌋ usos por operación para la unidad i (desde cero), vida L y
  N máquinas. Solo cambia el primer intervalo. Se comparan también las esperas
  acumuladas de personal y las colas máximas por recurso.
  Antes de superar 100 usos, su operario ocupa el centro 300 s y después verifica la
  primera pieza en el puesto. Ese tiempo solo cubre la sustitución.
  Los contadores sobreviven al cambio de amarre. En `mecanizado` se añade un minuto
  por cada 100 usos en los demás husillos, una vez por paso, para comparar la misma
  carga adicional entre bancos. Es una perturbación de ensayo. Ni la frecuencia ni
  el reparto representan vidas medidas. El ATC sigue dentro del ciclo y el preajuste
  de SUP-04 queda fuera. El control `sin_desgaste` omite únicamente la reposición.
  La referencia usa la banda corta con gemelas, recarga de aluminio de 300 s
  y escalonamiento, según [la configuración de planta](../src/simulador/planta.py)
  (`herramientas`). En la reproducción se distinguen la recarga, la sustitución
  manual y la verificación. Si además hay ajuste, la traza conserva el intervalo
  conjunto que ocupa al operario.
  Los ensayos escalonados `brocas` y `parque` aíslan el taladrado y añaden el resto
  de los husillos, respectivamente. Cruzan cambio manual o ATC en OP-60/110 con
  las dos [bandas de vida](rutas-fabricacion.md#bandas-de-reposición).
  Solo la recarga de gemelas cualificadas con preajuste externo y control en máquina
  queda exenta de verificación adicional por desgaste. La sustitución manual de
  broca, disco o muela la exige. Si coincide otra causa, se mantiene una única
  comprobación de primera pieza.
- **Centros compartidos y tratamiento térmico.** Las reglas de
  [`OP-60/110`](rutas-fabricacion.md#centros-compartidos-de-op-60-y-op-110) y del plazo entre
  temple y revenido están en las rutas.
- **Cierre de agosto.** La línea debe quedar sin piezas al cerrar, como en
  [Škoda](https://www.skoda-media.de/press/detail/1967/), que vacía sus líneas de montaje al empezar las
  vacaciones, o en la [lista de parada](https://supplier.methode.com/wp-content/uploads/2022/05/G-MW-01-Shutdown_Startup-Checklist.xlt)
  que Methode pide a sus proveedores. Se detiene la admisión medio día antes del cierre
  (`ANTELACION_CIERRE_S`) para dejar margen al vaciado de cigüeñal con reposiciones
  y bajas. Es una decisión de calendario de esta planta. El [diagnóstico anual](../scripts/simulacion/sensibilidades_motor_des.py)
  permite comparar el corte anterior (`diagnostico-reglaje-anual.json#/control_admision_anterior`)
  con la misma semilla de `/campanas/aluminio_atc`. En la referencia se exige la línea vacía al cierre. Con averías largas
  (`A996_largas`) o en planta peor (`A980_ZF`), el vaciado puede prolongarse ya dentro del cierre
  (lo que requiere personal presente), y esas horas cuentan en el plazo una sola vez. Las piezas
  que dejan de entrar se admiten al final del año.
  El vaciado previo al cierre también se documenta en [Figueruelas](https://www.heraldo.es/noticias/economia/2021/04/10/opel-psa-ajusta-el-calendario-de-vacaciones-este-ano-al-cambio-del-sistema-de-gestion-en-la-fabrica-1483859.html)
  con motivo de un cambio de sistema de gestión. Para el rearranque se propone
  conciliar las existencias físicas de preformas, piezas en curso y producto
  terminado con el registro de planta, siguiendo la [lista de QAD y Quistem](https://connect.qad.com/documents/checklists/operational-restart-readiness-checklist-and-case-study.pdf#page=6).
  El plan de control identificará la última pieza conforme y la primera
  comprobada al reabrir, según la estrategia de inspección de [Bosch](https://assets.bosch.com/media/global/bosch_group/purchasing_and_logistics/information_for_business_partners/downloads/quality_docs/specific_regulations/supplier-quality-requirements.pdf#page=14).
  Estas prácticas orientan el cierre y la liberación del proceso. La antelación
  se contrasta en el DES y la comprobación al reabrir ya figura en el ciclo.
- **Laboratorio.** El técnico lleva las muestras y no ensaya mientras tanto.
- **Cuello de tapa.** `TAP-01` marca el caudal de tapa. Con la línea saturada supera la admisión
  (`personal-ciguenal.json#/caudales/matriz`), pero con poca holgura. Ni otra persona ni otro banco o
  lavadora lo suben, y otro centro sí. No se amplía el parque: lo que no entra a tiempo espera en
  `ALM-ENT` y consume margen del plazo. En los años completos con la base ese margen basta y
  limita antes el cigüeñal (`prueba-conjunta.json#/casos/*/margen_por_familia_h`).

### Averías por tipo

Otros escenarios distinguen en cada máquina una avería *rutinaria*, que resuelve el técnico de
turno, y otra *mayor*, que la para más de un turno (`8 h`) y exige cambiar un conjunto. Siguen la
práctica habitual al proyectar una planta nueva sin historial propio: estimar a partir de referencias
comparables y compromisos contractuales
([Skoogh y Johansson, 2008](https://www.informs-sim.org/wsc08papers/212.pdf), §4.4;
[Delphi, 2008](https://www.informs-sim.org/wsc08papers/055.pdf), §4.2 y p. 472), aplicar un perfil
común variando la disponibilidad objetivo
([Ford, 2001](https://www.informs-sim.org/wsc01papers/113.PDF), §4.2; con datos de planta en marcha
se ajusta por máquina sin descartar paradas de más de `10 h`,
[Ford, 2018](https://www.informs-sim.org/wsc18papers/includes/files/293.pdf), §2.3.1), cubrir la
incertidumbre con un caso bueno, uno medio y uno malo
([Dürr](https://www.durr-consulting.com/en/market-insights/case-studies/virtual-factory-planning)) y
alinear las réplicas y la calibración con el objetivo del ensayo
([VDA 4811](https://www.vda.de/dam/jcr:c667e5ea-115b-4aa9-b2c0-e35ceb69c4ef/1395759260_en_358330402.pdf),
pp. 12 y 17;
[VDI 3633 Blatt 1](https://www.vdi.de/mitgliedschaft/vdi-richtlinien/details/vdi-3633-blatt-1-simulation-von-logistik-materialfluss-und-produktionssystemen-grundlagen)).
La base de los demás ensayos y de la decisión sobre el plazo sigue siendo `A996_base`, porque los de
[averías largas](#averías-largas-en-op-20-y-tap-03) añaden las suyas y no deben contarse dos veces.

Las leyes las calcula [`calcular_leyes_averia.py`](../scripts/simulacion/calcular_leyes_averia.py)
(`leyes-averia.json`) y las prueba
[`ensayar_averias_por_tipo.py`](../scripts/simulacion/ensayar_averias_por_tipo.py)
(`averias-por-tipo.json#/escenarios`) en los mismos `59` años de la
[campaña de fiabilidad](#decisión-sobre-una-campaña-de-fiabilidad), con la misma flota de
vehículos, el arbitraje conjunto de la reserva de aluminio y las diez ventanas móviles trimestrales
por año (`#/escenarios/*/ventanas_trimestrales`, criterio mensual de tres meses de
[ZF](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=203), §1.5.3.2). Siguiendo el
criterio de comparabilidad y variación controlada de parámetros
([VDI 3633 Blatt 3](https://www.vdi.de/richtlinien/details/vdi-3633-blatt-3-simulation-von-logistik-materialfluss-und-produktionssystemen-experimentplanung-und-auswertung);
[VDA 4811](https://www.vda.de/dam/jcr:c667e5ea-115b-4aa9-b2c0-e35ceb69c4ef/1395759260_en_358330402.pdf)),
la escala mantiene exactamente las mismas reglas de taller y repuestos en los tres niveles. El efecto de
alargar las reparaciones se mide aparte, en la [planta peor](#corte-anual-con-cupos-exactos):

- *Planta adoptada (`A996_medidas`):* ley común al `99,6 %` con los conjuntos críticos en planta y
  entrega contratada en `24 h` en el resto. Se le aplica la
  [regla de decisión](#decisión-sobre-una-campaña-de-fiabilidad) de la campaña
  (`averias-por-tipo.json#/planta_adoptada/decision`). Su balance dinámico de `ALM-ENT` se comprueba en
  `traslado-vacios-alm-pt.json#/reposicion/sensibilidad_a996_medidas`.
- *Caso medio (`A990_medidas`):* la misma planta adoptada calibrada para que su disponibilidad
  correctiva ponderada por parque sea efectivamente del `99,0 %` (en línea con `VDI 3423` y
  `VDA 4811`, evitando desajustar el modelo frente al KPI medido), subiendo la frecuencia común sin
  alargar la duración de cada avería. Evalúa el disparo del aviso mensual del `99 %` en ventanas
  móviles trimestrales y el margen disponible para reaccionar, y su balance dinámico de `ALM-ENT`
  figura en `traslado-vacios-alm-pt.json#/reposicion/sensibilidad_a990_medidas`.
- *Caso bajo homogéneo (`A980_medidas` y `A980_medidas_preventivo`):* exactamente la misma planta
  adoptada, con las mismas reglas de taller y repuestos en planta, calibrada al `98,0 %` efectivo
  (el mínimo contractual de
  [ZF](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=590), §1.5.3) para medir el
  efecto puro de la disponibilidad sin alterar la duración de las reparaciones. Se evalúa en dos
  variantes sobre la misma ley: con el preventivo dentro del turno
  (`averias-por-tipo.json#/escenarios/A980_medidas`, `cov4`), como diagnóstico previo a la palanca
  donde el cuello de `TAP-01` suma paradas preventivas y espera organizativa a técnico (que
  `VDI 3423` separa de la disponibilidad técnica), y con la primera palanca activada
  (`averias-por-tipo.json#/escenarios/A980_medidas_preventivo`, `cov4_vent`, que traslada el
  preventivo a días sin producción conservando el cuadrante y las bajas de los cuatro mantenedores por turno), cuyo balance
  dinámico de `ALM-ENT` figura en
  `traslado-vacios-alm-pt.json#/reposicion/sensibilidad_a980_medidas_preventivo`.

**Ruta con la que se calculó cada ensayo.** Las campañas guardan en `huella_planta` la planta que
simularon. Un registro con una huella distinta de la vigente es de una ruta anterior.

**Ley común de las máquinas.** Todas las máquinas de proceso (más `OP-140`, sin mayores) siguen la
misma ley; `CUL-04` no se avería por ser doce puestos iguales sin dato de campo de su equipo de
medida:

- *Rutinaria:* la misma que `A996_base` (`45 min` y `σ = 0,95`).
- *Mayor:* duración fija (no sorteada) compuesta por lo que se hace en planta: desmontar, esperar el
  conjunto y montar. La espera es la entrega contratada (`24 h`, como exige
  [ZF](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=590), §1.6.2, en días
  laborables durante `15` años) o el tiempo supuesto de traerlo del almacén (`30 min`) si está en
  planta.
- *Parte de mayores:* supuesto común a todas las máquinas a partir de los centros de mecanizado de
  automoción seguidos cinco años por
  [Yang et al. (2013)](https://web.archive.org/web/2020id_/http://www.ein.org.pl/sites/default/files/2013-02-10.pdf)
  (tablas 1, 8 y 9; `12` centros, `144` fallos hidráulicos en `44.728 h`, que son el `18 %` del
  total; fracción que pasa de `8 h` en `leyes-averia.json#/centros_publicados/parte_mayores`), por
  falta de datos equivalentes del resto de equipos. La frecuencia publicada de Yang
  (`leyes-averia.json#/centros_publicados/averias_al_ano`) queda como contraste que respalda el
  orden de magnitud del `99,6 %` en los centros de culata y tapa, sin importar sus tasas al modelo.
- *Frecuencia:* en `A996_medidas` se fija con la entrega contratada de `24 h` en todas las máquinas,
  de modo que tener el conjunto en planta acorta la avería mayor sin hacerla más frecuente. En
  `A990_medidas` y `A980_medidas` la frecuencia sigue siendo única para las `79` máquinas con
  mayores, pero se calibra con la reparación media ponderada por unidades de la planta ya equipada
  para que la disponibilidad resultante coincida con el `99,0 %` y el `98,0 %` sin penalizar la
  frecuencia de los equipos con repuesto.
- *Oficio:* sigue el reparto `70/30` de la planta.
- *Solo cambia lo propio de cada máquina:* el horno (`OP-80`) se enfría y se recalienta, la avería
  mayor de inducción (`OP-70`, el generador) la repara un eléctrico y `OP-140` no tiene mayores.

**Trabajo del técnico.** En una rutinaria está todo el tiempo con la máquina. En una mayor trabaja `3 h`
en localizar y desmontar, queda libre hasta que llega el conjunto y vuelve `5 h` para montar y ajustar.
El reparto es un supuesto; las `8 h` salen de los fabricantes y talleres que publican
[una jornada](https://bmsspindleservice.com/spindle-removal-and-installation/) para quitar y montar un
husillo y
[de `6` a `8 h`](https://trakmtsupport.dozuki.com/Guide/2OP+M10+&+M11+Replace+Y+Axis+Ball+Screw/68)
para uno de bolas. En el horno trabaja `0,5 h`, se suma `1 h` de enfriado a la espera del conjunto
(supuesto conservador en duración; al fijar la frecuencia con entrega en `24 h` la reduce ligeramente
frente a enfriar en paralelo), monta en `5 h` y lo recalienta `1,5 h`, que es lo que tarda un
[horno de circulación de aire](https://nabertherm.com/en/products/industrie/thermprozesstechnik/prozesse-unter-luft/forced-convection-furnaces/forced-0)
de `500 l`.

**Reglas de planta adoptadas.** El motor, por sí solo, dejaba la pieza dentro de la máquina toda la
reparación y paraba el cigüeñal entero si fallaba un centro de `OP-60/110`. En planta lo evita el mando de
turno. La primera vale en todos los escenarios con averías aleatorias, también cuando la avería no se
clasifica por tipo (`A996_base`, `A996_largas` y `A980_ZF`) y en las paradas largas que fija un ensayo:
si la reparación pasa de las `8 h` que trabaja el técnico, se reparte igual que una mayor y el técnico
queda libre en medio. Se supone que una parada tan larga espera un repuesto y que se sabe desde el
diagnóstico. Las rutinarias de los escenarios por tipo no la usan, por prudencia. Sin ella, una sola
pieza dentro de un centro averiado al cerrar en agosto retenía a toda la plantilla. La segunda solo la
usan los escenarios de este apartado:

- *La pieza de una avería mayor sale* cuando el técnico acaba de desmontar. Es dudosa, como la de un ciclo
  cortado: pasa apartada los mismos `30 min` y repite la operación en otra máquina igual. En `OP-20` y
  `TAP-03`, que no la tienen, la repite cuando entra el
  [respaldo](#averías-largas-en-op-20-y-tap-03) o vuelve la máquina.
- *Junto al tercer centro de [`OP-60/110`](rutas-fabricacion.md#centros-compartidos-de-op-60-y-op-110)
  hay una cuna libre.* Si falla el centro fijo de la otra operación, la línea se llena hasta él y el
  tercero no puede descargar. Deja ahí su pieza, paga el cambio y pasa a cubrirlo. Hace lo mismo si se
  bloquea sin avería, y la cuna es una sola para las dos operaciones. Cabe en superficie en
  `RES-OP-60` junto a las de [la cola](distribucion-planta.md#plazas-de-espera-con-lavado-dedicado), con
  la misma maniobra sin comprobar.

**Repuestos por criticidad y medidas de mantenimiento.** `IATF 16949` §8.5.1.5 exige recambios para
los equipos clave y [ZF](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=590)
(§1.6.2.1) los selecciona por análisis de riesgo (consecuencia del fallo, frecuencia y facilidad de
detección), sin extraerlos de una simulación. La tabla aplica ese criterio sobre las cargas
estáticas de [las rutas](rutas-fabricacion.md) (`recuento-puestos.json#/puestos` y `planta.py`, sin
contar restricciones de personal) para fijar `CONJUNTOS_EN_PLANTA` en
[`contrastar_disponibilidad_estocastica.py`](../scripts/simulacion/contrastar_disponibilidad_estocastica.py):

| Máquina | Uds | Consecuencia estática con `N−1` | Frecuencia en estación | ¿Se ve venir? | Respaldo | Decisión |
|---|---:|---|---|---|---|---|
| `CUL-01` (`BRUTO`/`A`/`CIERRES`) | `8/19/18` | Sostiene el ritmo; misma [plataforma](inventario-equipos-comerciales.md#equipos-de-producción-y-auxiliares) que `TAP-01` | Muy alta (`45` centros) | Parcial | Juego común con `TAP-01` | En planta |
| `CUL-03` (`lavadora_culata`) | `4` | Pierde ritmo en culata y respalda `TAP-03` | Media | Parcial | Ninguno | En planta |
| `TAP-01` (`centro_tapa`) | `5` | Marca el ritmo de tapa (cuello) | Media-alta | Parcial | Ninguno (juego común `CUL-01`) | En planta |
| `TAP-03` (`lavadora_tapa`) | `1` | Única; para el lavado de tapa | Baja | Parcial | `CUL-03` condicionado + externo `24 h` | En planta |
| `OP-20` (`torno_pistas_OP20`) | `1` | Única, cubierta al `100 %` por `OP-20-RES` | Baja | Parcial | `OP-20-RES` + `OP-100` | Entrega `24 h` |
| `OP-30–50` (`turn_mill_OP30_40_50`) | `4` | Pierde ritmo en cigüeñal | Media | Parcial | Ninguno | En planta |
| `OP-60/110` (`centro_taladrado_OP60_110`) | `3` | Compartida entre dos operaciones; mayor déficit estático con `N−1` entre las que tienen mayores | Media | Parcial | Ninguno | En planta |
| `OP-70` (`celda_induccion_OP70`) | `2` | Pierde ritmo de temple; fallo súbito de generador | Baja-media | Baja | Ninguno | En planta |
| `OP-80` (`horno_revenido_OP80`) | `3` | Pierde ritmo y arriesga piezas templadas sin revenir ([plazo](rutas-fabricacion.md)) | Media | Parcial | Ninguno | En planta |
| `OP-90` (`rectificadora_cbn_OP90`) | `4` | Sostiene el ritmo estático con `N−1` | Media | Parcial | Ninguno | Entrega `24 h` |
| `OP-100` (`torno_extremos_OP100`) | `2` | Déficit estático marginal y baja ocupación; misma plataforma que `OP-20` | Baja | Parcial | Plataforma `OP-20` (`24 h`) | Entrega `24 h` |
| `OP-120` (`desbarbado_lavado_OP120`) | `3` | Pierde ritmo en cigüeñal | Media | Parcial | Ninguno | En planta |
| `OP-130` (`equilibradora_OP130`) | `2` | Sostiene el ritmo estático con `N−1` | Baja | Parcial | Ninguno | Entrega `24 h` |
| `OP-140` (`control_final_OP140`) | `2` | Sin averías mayores | — | — | — | Sin mayores |

- *Conjuntos guardados en planta, desde el arranque:* en los centros de culata y tapa son el
  husillo, la bomba de refrigerante, el grupo hidráulico, el cambiador de herramientas y un husillo
  de bolas, los conjuntos que concentran casi todas las mayores de Yang
  (`leyes-averia.json#/centros_publicados/mayores_por_conjunto`). En `OP-60/110` se adopta por
  supuesto el mismo criterio de centro CNC (husillo, bomba de refrigerante, grupo hidráulico y
  cambiador de herramientas de su plataforma). `TAP-03` conserva el juego de lavado
  [ya definido](#averías-largas-en-op-20-y-tap-03), y `CUL-03` (máquina distinta, comparador
  `MWX600`) guarda un juego propio equivalente (supuesto: bomba, válvulas, resistencias y cierres).
  En el resto son supuestos: cartucho de husillo y actuador hidráulico en `OP-30–50`, módulo de
  potencia del generador en `OP-70`, ventilador y resistencias en `OP-80` y bomba de alta presión en
  `OP-120`.
- *Entrega contratada en `24 h` en las demás, desde el arranque:* es el plazo ya exigido para el
  [husillo de los tornos](#averías-largas-en-op-20-y-tap-03) y en el pliego de ZF (§1.6.2).
- *Preventivo de turno a días sin producción, solo si hace falta:* sigue en turno por defecto (caso
  desfavorable) y es la primera palanca si la
  [revisión mensual](#refuerzo-de-mantenimiento-adoptado) baja del `99 %`, según la práctica del
  sector ([GM Toluca, 1995](https://informs-sim.org/wsc95papers/1995_0133.pdf), pp. 882 y 883;
  [correctivo y preventivo](dimensionado-plantilla.md#correctivo-y-preventivo)). Además del ensayo
  sobre la base (`fase2-huecos.json#/casos`, `sin_preventivo_*`), su efecto en el suelo contractual
  del `98 %` se comprueba en `averias-por-tipo.json#/escenarios/A980_medidas_preventivo`
  (`cov4_vent`) y `traslado-vacios-alm-pt.json#/reposicion/sensibilidad_a980_medidas_preventivo`.
  Esta palanca (junto con eventuales turnos de recuperación en sábado como contingencia) permite
  mantener `5` centros `TAP-01`
  ([rutas](rutas-fabricacion.md#resumen-reproducible-de-recursos-residencia-sensibilidad-y-escenarios-de-tap-01))
  con carga nominal superior al rango habitual de planificación de máquinas herramienta
  (`75–90 %`, Grundig, *Fabrikplanung*; efecto no lineal de colas en Hopp y Spearman, *Factory
  Physics*) en lugar de invertir en un sexto centro, separando las pérdidas preventivas y
  organizativas de la disponibilidad técnica (`VDI 3423`).

**Vehículos.** Cada subflota se avería según sus horas en misión con una frecuencia fijada a la
disponibilidad contratada del **`95 %`** que exige
[ZF para AGV](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=905) (§2, desviación de
§§1.5.2.2 y 1.5.3.2, §§3.15 y 3.16, medida según
[VDI 2710 Blatt 5](https://www.vdi.de/mitgliedschaft/vdi-richtlinien/details/vdi-2710-blatt-5-abnahmeregeln-fuer-fahrerlose-transportsysteme-fts))
suponiendo entrega en `24 h` —el plazo que ofrece
[Jungheinrich](https://www.jungheinrich.co.uk/services/service-for-automated-components-107986) para
repuestos comunes en Europa—. Como en las máquinas, la planta guarda desde el arranque un **paquete
de repuestos críticos de AGV** (módulos de tracción, dirección y freno), práctica habitual en flotas
industriales bajo `IATF 16949` §8.5.1.5, el análisis ABC del propio pliego de ZF (§3.24.2) y los
contratos europeos de servicio
([DS Automotion](https://www.ds-automotion.com/en/service/),
[KUKA](https://www.kuka.com/en-de/services/spare-parts),
[Jungheinrich](https://www.jungheinrich.ie/services/original-spare-parts-accessories)). Ese paquete
acorta la espera de las averías mayores a `30 min` sin variar la frecuencia fijada al `95 %`. El
reparto entre rutinarias y mayores y el oficio mantienen los pesos relativos de
[Yan, Jackson y Dunnett (2017)](https://d-nb.info/1130291227/34) (tabla 3, procedentes de bases de
fiabilidad y expertos, no de una flota medida). Las rutinarias (software, batería, navegación,
seguridad y accesorios) duran lo que indica [otro estudio](https://arxiv.org/pdf/2612.16578)
(tabla II). Las mayores (tracción, dirección y freno) suponen `1 h` de desmontaje, `30 min` de
almacén y `3 h` de montaje. Al fallar un vehículo entra la
[reserva `N+1`](intralogistica-automatizada.md) de su subflota en `30 min`. El motor arbitra
conjuntamente la reserva de aluminio (`Al`) entre las averías de esa subflota y el respaldo
`TAP-03 → CUL-03`: si uno ocupa ese vehículo, el otro no puede disponer de él hasta que queda
libre. El reparto de horas y ese cambio son supuestos. Cada avería dura la media de su tipo, porque
no se publica su dispersión. Las máquinas paradas se atienden antes que los vehículos.

**Limitaciones.** La fracción de averías mayores de Yang se extiende por supuesto a todas las
máquinas, y Yang no publica los turnos de sus líneas, lo que condiciona el contraste de frecuencia
anual. El reloj del motor salta los cierres, así que un repuesto esperado en fin de semana retrasa
más que en la planta; además, alguna rutinaria sorteada puede pasar de `8 h`. En vehículos,
`VDI 2710` Parte 5 mide tiempo planificado mientras el motor cuenta horas en misión; si dos
vehículos de una subflota coinciden averiados y el técnico tarda, el segundo puede quedarse sin la
reserva cuando vuelve a estar libre.

Quedan fuera del alcance digital el envejecimiento de los equipos, la gestión de existencias del almacén de repuestos
(dos averías seguidas del mismo conjunto encontrarían el almacén vacío) y la valoración del primer
juego de conjuntos (máquinas y AGV), que depende de ofertas de proveedores sin tarifa publicada;
los [recambios](costes-fabricacion.md#costes-complementarios-del-cierre) cubren solo la reposición
anual.

### Cobertura continua y alcance de la comparación

Durante las ocho horas deben coincidir todos los puestos del
[reparto](../scripts/plantilla/reparto.py) (`DOTACION`), incluido el puesto
térmico. La cobertura debe mantener también el laboratorio, la manutención y la
capacidad de intervención de un mecánico, un eléctrico y dos polivalentes por turno.
El [cuadrante](dimensionado-plantilla.md#cuadrante-anual-por-rol) debe justificar
las competencias y las coincidencias, también en las entregas entre turnos.
Los relevistas cuentan en nómina sin añadir máquinas ni puestos productivos.

Se supone un rendimiento operativo homogéneo en los turnos de mañana, tarde
y noche. A igualdad de tarea y condiciones, el modelo aplica los mismos
tiempos y distribuciones en los tres turnos. La producción de cada turno
puede variar por las bajas, las averías o el trabajo en curso que recibe
del turno anterior. Queda fuera del alcance estimar y comparar el efecto
propio de cada turno sobre la productividad. Por tanto, el estudio no
cuantifica una posible pérdida de rendimiento durante la noche.

La ocupación se mide sobre horas de puesto abierto. La pausa personal cubierta
no reduce esas horas. La espera de una máquina por una persona ocupada,
la falta de alimentación y el bloqueo por falta de espacio son pérdidas de
flujo. Se distinguen del tiempo de reparación, de la espera de mantenimiento
y del cierre de calendario. Una baja sin sustitución reduce la dotación
efectiva del turno. Para atribuirle pérdida de producción se compara con el
mismo turno sin baja, sin sumar tiempos simultáneos de distintas máquinas.

Para aislar la falta de material,
el [contraste de reposición](../scripts/simulacion/comprobar_reposicion.py)
introduce cortes de suministro (`con_desabastecimiento`). El retraso de una
entrega puede absorberse con existencias. Ni ese retraso ni el tiempo
bloqueado se convierten directamente en piezas perdidas. El ensayo anual
sin cortes supone preformas disponibles y no acredita por sí solo el
servicio de almacén ni las entregas intermedias al cliente.

### Cómo se contrasta el reparto

Antes de simular, las pruebas rápidas y un caso mínimo con escritura comprueban
el circuito completo (nivel 0). Los cambios de personal, zonas, admisión y
buffers se comparan juntos en saturación (nivel 1). Con el diseño elegido se
simula el calendario completo (nivel 2), también si cambian cupos, calendario
o plazo. Recalcular costes o el cuadrante con las mismas entradas del DES no
requiere repetir el año.

Los cupos del [cierre](../scripts/simulacion/corte_anual.py)
divididos por las horas abiertas dan un mínimo teórico por familia. No incluyen
el tiempo de vaciado. El objetivo es aumentar las horas disponibles tras
entregar los cupos y reservar el retraso de flujo. Las 48 h son una referencia
de mejora de seis turnos. El límite de espera depende de los huecos libres
en [ALM-ENT](distribucion-planta.md#ampliación-del-programa-de-emplazamiento-por-la-tapa)
y de las piezas por bastidor.

El [ensayo de capacidad](../scripts/simulacion/ensayar_capacidad_reparto.py)
alimenta `36.000` piezas por familia a `62 pz/h` desde `ALM-ENT` (omitiendo la
frontera `OP-IN -> ALM-ENT` para no inyectar descargas sintéticas de camiones a
`62 pz/h` sobre la flota, mientras los ensayos anuales a cadencia nominal sí
incluyen `L-01` y `L-03A`), con los buffers finitos y cuatro mantenedores por turno.
Mide las salidas entre las horas 16 y 576 con veinte semillas comunes. La
admisión se sostiene si el límite inferior del intervalo de confianza del 95 %
de la media llega a la cadencia en las tres familias. El 1 % adicional sobre la
cadencia se contrasta con la media y sirve para comparar la reserva, sin
determinar por sí solo la entrega.

El reparto por zonas y sus motivos están en la
[plantilla](dimensionado-plantilla.md#cobertura-real-por-turno).

Se descartan los dos traslados de un puesto por turno a tapa. Ceder el puesto
desde culata superaba la reserva de
[ALM-ENT](#cola-de-cul-02-y-ocupación-del-personal-directo)
incluso sin corte de suministro. Cederlo desde OP-20/60/110 impedía prestar
apoyo a otras zonas, aumentaba la nómina y dejaba cigüeñales pendientes en
alguno de los casos con corte.

### Ajuste de operación de CUL-03

Se mantienen cuatro lavadoras y se dedican dos personas del grupo de culata a
carga, descarga y reglaje. El reglaje de `600 s` se conserva entero como reserva
manual. La cámara no es el límite: cada una emplea `200 + 30 s` por entrada, así
que lo que faltaba era atención. Se descartaron la quinta lavadora y partir el
reglaje en una parte manual y otra automática, porque no mejoraban el caudal
frente a dedicar a las dos personas. La plantilla y el aparcamiento no cambian.

Las colas antes de `CUL-03` y `TAP-02` se acotan físicamente a `12`
piezas (`3` cunas de `4`), con bloqueo propagado. `_despachar_personal` evita que
una tarea en espera bloquee a las demás antes de las pausas.

La comprobación usa dos ciclos de `9.000` entradas por familia con un solo
arranque y mide el segundo. La trayectoria conserva la caja de cribado. Para
reproducir el nominal, ejecutar
`bash scripts/uv.sh run --locked python scripts/simulacion/piloto_integrado.py --piezas 18000 --nominal`.

#### Averías con lavado dedicado

El contraste mantiene las cuatro cámaras, los dos puestos de lavado, las plazas de
manutención y las tres colas acotadas. Las dos mitades de la ventana excluyen el
llenado inicial y el vaciado. La variación del material en curso (WIP) se concilia
con las entradas y liberaciones en cada corte. Los escenarios con averías incluyen
dispersión del ciclo (`CV = 0,05`), tres mantenedores polivalentes con viaje
ponderado y flujos aleatorios independientes por `(familia, recurso)` para ciclos
y por `(recurso, unidad)` para averías.

La producción alterna salidas individuales y por lotes, por lo que se separa el
caudal de régimen en la ventana completa (acompañado de la
pendiente OLS del WIP sobre los cortes de turno) de la pérdida de transición de
cierre y rearranque. Cada escenario usa doce réplicas y un intervalo t al `95 %`
sobre las medias por réplica. La ventana no se extrapola al año completo. Se
reproduce con
`piloto_integrado.py --piezas 9000 --replicas 12`.

#### Recuperación de paradas aisladas

Se para por separado una de las lavadoras de `CUL-03`, la de `TAP-03` y un
torno de `OP-20`. La reparación de estudio dura `45 min`,
más el desplazamiento ponderado de mantenimiento. Se compara cada parada
con el nominal de lavado dedicado hasta el fin de las llegadas, antes del
vaciado. La absorción mide el primer retorno sostenido (ventana consecutiva de
`2 h`) a una banda de `<= 4` piezas de desfase equivalente tras el pico, tanto
sobre la salida de proceso (antes de la retención de `SUP-03`) como sobre la salida
liberada en cortes alineados al lote de liberación (`20` piezas en culata y
cigüeñal, `4` en tapa), exigiendo además saldo final `<= 4` piezas al corte de
llegadas. El retorno del ritmo exige dos intervalos consecutivos sin empeorar el
atraso.

En culata, un desfase aislado de hasta un lote de liberación mide el escalón
discreto de lotes frente al nominal, no la recuperación de la parada. Estos
tiempos describen fallos aislados con el resto del sistema en nominal.

Para reproducir las dos paradas de lavado, ejecutar
`bash scripts/uv.sh run --locked python scripts/simulacion/piloto_integrado.py --piezas 9000 --solo-paradas-lavado`.

#### Vaciado y rearranque con lavado dedicado

Tras las `504 h` civiles de cierre de agosto, el piloto arranca vacío y con
preformas disponibles. Las `5.640 h/año` productivas ya descuentan agosto. La
pérdida de transición por familia compara su vaciado propio
(`vaciado_desde_corte_h`) más las primeras `24 h` de reapertura con la
operación continua al takt durante esas horas activas.

El rendimiento `η` y la cota de rechazo que se aplican a las piezas brutas están en
el [modelo de rendimiento](rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas).
En cigüeñal se descuentan además las muestras destructivas de metalografía
(`OP-70`/`OP-80`, `1/1.000`), sin alterar `η` ni la reserva de entradas.

Este ensayo aísla el efecto del lavado. El
[balance anual](#margen-anual-por-familia) incorpora también las retenciones,
los seis enlaces de culata y la agrupación de muestras. Para reproducirlo, ejecutar
`bash scripts/uv.sh run --locked python scripts/simulacion/piloto_integrado.py --piezas 9000 --replicas 0`.

### Cierre de capacidad para `V300000`

El [contraste anual](../scripts/simulacion/validar_plazo_cobertura_continua.py)
usa el [reparto por zonas](../scripts/plantilla/reparto.py), cuatro mantenedores por turno,
cobertura continua y buffers finitos. El resultado se consulta en
`data/fabricacion/resultados/plazo-cobertura-continua.json#/casos`.

#### Margen anual por familia

El balance anual parte de las 5.640 horas productivas, descuenta la pérdida de
transición de agosto y supone que se completa todo lo admitido. Aplica la
[cota de rechazo](rendimiento-produccion.md), el objetivo de probabilidad por
familia y, en cigüeñal, las muestras destructivas. Lo calcula
[`cerrar_capacidad.py`](../scripts/simulacion/cerrar_capacidad.py)
(`cierre-capacidad.json#/balance_anual`).

Al takt nominal no queda margen para reponer esa pérdida, sobre todo en cigüeñal.
Como el calendario no admite horas añadidas, se decidió subir la cadencia de
admisión.

#### Cota estática del parque

Cada cota reparte las horas de un recurso entre su carga por entrada, con la
misma cadencia en las tres familias, sin colas, lotes ni caminatas del personal
(la manutención sí incluye ida, retorno, recogida y depósito). Aplica `A_T` a las
máquinas y `f = 0,85` a los puestos manuales. Se consulta en
`cierre-capacidad.json#/capacidad_estatica`.

El recurso más estrecho es el centro de tapa. Le siguen `CUL-A` y la metrología `CUL-04`, esta
por la reserva del 15 % del tiempo manual. Esa reserva es una sensibilidad de diseño. El DES ya cobra los
tiempos de operación y preparación y simula pausas, desplazamientos y espera de
personal, así que no descuenta además un 15 % fijo.

#### Una máquina menos por etapa

**Se conserva el parque productivo completo.** El
[ensayo](../scripts/simulacion/ensayar_parque_minimo.py) retira una máquina
de cada etapa. Primero descarta con la cota estática las etapas que no llegan a la
cadencia de los cupos (`ensayo-parque-minimo.json#/criba`) y después simula las
restantes: los tres amarres de `CUL-01`, `OP-90` y `OP-130`.

- **CUL-A y OP-130.** Se mantienen todas las unidades con la dotación elegida.
  La alternativa de retirar una equilibradora y reforzar su zona con dos personas
  solo se examina en saturación. Para adoptarla haría falta contrastar el plazo y
  las contingencias con esa dotación.
- **CUL-BRUTO y CUL-CIERRES.** Se reserva un centro de cada amarre. La retirada
  individual y conjunta se contrasta con la plantilla actual.
- **OP-90.** Se conserva la cuarta rectificadora para cubrir averías prolongadas.
  La alternativa con tres separa la atención de OP-100 y anticipa el desplazamiento
  hacia OP-90. Distingue entre añadir un puesto y trasladarlo desde OP-20/60/110.
  Esta última variante solo tiene un contraste anual reducido, por lo que no se
  extrapola a ella la robustez de la alternativa con refuerzo.

Las averías duran `24`, `48` y `96 h`, a mitad de año, antes de agosto y al final, en el año más
ajustado con bajas (`#/robustez/averias`; los cortes, en `#/robustez/cortes`). El corte de `36 h` deja un margen que no
cubre además las paradas semanales, también con el parque completo.

El parque se mantiene completo, con esas máquinas como reserva. El ensayo usa la disponibilidad
base y no valora el ahorro ni los cambios de distribución, así que no demuestra que el parque sea
el más barato posible.

#### Corte anual con cupos exactos

Cada trayectoria admite los cupos por familia del
[reparto del riesgo](rendimiento-produccion.md#reparto-del-riesgo-entre-rechazo-y-plazo).
Incluye el cierre de agosto, las últimas cargas parciales, los seis enlaces de
culata, seis bastidores en Q-TAP, el traslado de muestras de cuatro en cuatro y
el lavado dedicado. Arranca en vacío, así que las existencias iniciales son cero
y en cada corte las entradas equivalen a las piezas liberadas más el trabajo en
curso. La [admisión para antes de agosto](#reglas-de-operación-de-la-planta-simulada) y el
cierre no cuenta como horas de planta.

El criterio mide el plazo directamente por la entrega real: la hora de presencia en que se
libera el cupo anual de las tres familias (`h_liberacion_cupo` antes de las `5.640 h`), sin
restar a la última entrada un retraso de flujo calculado con las piezas de todo el año. El margen
(`margen_h`) es lo que sobra de las `5.640 h` tras liberar los tres cupos, y se contrasta con la
reserva de [paradas semanales](#parada-de-fin-de-semana-y-festivos). El atraso intranual durante
el año se comprueba aparte en cada réplica: debe caber en los `325` bastidores por familia de
`ALM-PT`, y la espera de preformas en `ALM-ENT` se valida mediante el
[balance dinámico de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta).

**Base, averías largas y planta peor.** El plazo se decide con la hipótesis base (`A996_base`:
`A_T = 99,6 %`, `45 min`, `σ = 0,95`, reparto `70/30`). Se contrastan además `A996_largas`
(`99,6 %`, `4 h`, `σ = 1,0`) para comprobar si la conclusión aguanta con las mismas horas perdidas
en menos paradas y `A980_ZF` (`98,0 %`, `4 h`, `σ = 1,0`, planta peor). Los tres casos se definen
una sola vez en `ESCENARIOS_DISPONIBILIDAD` de
[`contrastar_disponibilidad_estocastica.py`](../scripts/simulacion/contrastar_disponibilidad_estocastica.py).

**Decisión.** Se mantiene la admisión de `54,5 pz/h` con cuatro mantenedores por turno, cobertura continua, reparto `5+2`
(`OP-15/20/60/110` y `OP-90/100`, con `2` puestos en `OP-30–50`) y calendario sin abrir fines de semana ni el 31 de diciembre. La decisión de plazo se apoya en
`plazo-cobertura-continua.json`, la [campaña](#decisión-sobre-una-campaña-de-fiabilidad) y el
balance dinámico de `traslado-vacios-alm-pt.json` (incluida la semilla de cola máxima de
`cierre-limitaciones.json`), y se contrasta con [averías por tipo](#averías-por-tipo) en la planta
adoptada (`averias-por-tipo.json#/planta_adoptada/decision` y
`traslado-vacios-alm-pt.json#/reposicion/sensibilidad_a996_medidas`). El motivo de esa dotación está en
[su apartado](#refuerzo-de-mantenimiento-adoptado). Con
averías largas (`A996_largas`) todas las semillas liberan los cupos, caben en `ALM-PT` y cubren la
reserva semanal y el colchón de un turno (`8 h` netas), porque la pieza sale de la máquina averiada
y repite la operación en otra igual, y el técnico queda libre mientras llega el repuesto. Es una
sensibilidad: no entra en las cotas de la base. El balance dinámico de `ALM-ENT` con esas averías
(`traslado-vacios-alm-pt.json#/reposicion/sensibilidad_a996_largas`) cabe sin cortes de suministro.
Con las existencias adicionales, dos cortes de `48 h` en el peor momento del año sí quitan algo de
admisión, menos de lo que sobra tras la reserva semanal. En planta peor (`A980_ZF`) la planta no
sostiene el plazo, tampoco con los
[respaldos](#averías-largas-en-op-20-y-tap-03) de `OP-20` y `TAP-03`, que todos estos casos activan.

La [semana de domingo a viernes](dimensionado-plantilla.md#cuadrante-anual-por-rol)
adelanta el reloj 8 h sin cambiar el orden de los equipos. El modelo solo
recibe ese orden, sin la hora ni el nombre del turno, así que ese cambio no obliga
a repetir el año.

Las [bajas largas y los episodios de causa común](dimensionado-plantilla.md#ausencias-fuera-del-sorteo-independiente)
son sensibilidades sin dato (`plazo-ausencias.json#/casos`). No
cambian esta decisión, que parte de bajas diarias independientes.

#### Decisión sobre una campaña de fiabilidad

**Alcance de la decisión.** La evaluación nominal adopta el reglaje por intervención,
la primera pieza tras cambio de amarre y el reparto por menor índice. La aceptación
del plazo y de la reserva de producto terminado se consulta en `/decision_predeclarada`
del estudio de fiabilidad y en `averias-por-tipo.json#/planta_adoptada/decision`.
La decisión de conservar las existencias adicionales de entrada se apoya en el
[balance de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
(`traslado-vacios-alm-pt.json#/reposicion/reserva_adoptada_S4`). La referencia
incluye las [condiciones de reposición](rutas-fabricacion.md#bandas-de-reposición)
como hipótesis de diseño. Antes de aceptar una oferta hay que repetir la comprobación
del margen neto y del vaciado de agosto con sus vidas y tiempos efectivos.

El [diagnóstico anual](../scripts/simulacion/sensibilidades_motor_des.py)
con `--anual` compara la primera semilla nominal con las mismas bajas y el mismo reparto
(`data/fabricacion/resultados/diagnostico-reglaje-anual.json#/casos`). Cruza los lotes
históricos de culata de 20 y 1.000 piezas con la verificación tras reglaje activada o
desactivada. La base por intervención conserva la primera pieza y el despacho por
menor índice. El caso `rotativo` permite comprobar el efecto del despacho de forma
aislada. Una semilla no basta para justificar el cambio de política.

Los casos `taladrado` y `mecanizado` aplican las mismas hipótesis de desgaste que el
piloto. Se revisan conjuntamente la utilización de TAP-01 y OP-60/110, los máximos de
cola y de trabajo en curso, las caminatas y el vaciado de agosto. La utilización anual
divide proceso y preparación por las horas de presencia de todas las unidades del
banco hasta la última salida, incluido el vaciado y descontado el cierre sin actividad.
El margen de fin de año no compensa un vaciado tardío en agosto. Estas sensibilidades
no acreditan vidas de herramienta ni sustituyen la campaña de fiabilidad.

Para la compra se conserva el calendario nominal, incluido el corte anticipado de
admisión. El diagnóstico guarda las entradas por operación en `/desgaste` y los
ensayos de un solo factor y conjuntos en `/casos`. En banda corta se amplía por
separado el cambio de brocas a 450 s manual o 300 s con ATC, el disco a 1.800 s
y la recarga de aluminio a 300 s. Los ensayos conjuntos combinan disco y aluminio
con 300 s de taladrado por intervención en ambas arquitecturas. El contraste
`/contraste_cierre` aísla los factores en la réplica con mayor prolongación
del vaciado de agosto entre las dos ofertas conjuntas, si la hay.

En `diagnostico-reglaje-anual.json#/campanas` se exige en cada semilla nominal
el cupo en plazo, al menos 8 h tras descontar la reserva semanal, capacidad en
ALM-PT y planta vacía al empezar el cierre, sin redondear el instante. La
[oferta de referencia](rutas-fabricacion.md#bandas-de-reposición) corresponde a
`aluminio_atc`, que amplía solo la recarga de aluminio frente a `parque_atc_corta`.
La selección reutiliza la muestra de contraste. No constituye una estimación
independiente de fiabilidad ni acredita una frontera continua de tiempos admisibles.

La campaña
[`ensayar_fiabilidad_plazo_cobertura_continua.py`](../scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py)
estima la fiabilidad del plazo del modelo con una muestra de semillas fijada de
antemano y el caso base (`fiabilidad-plazo-cobertura-continua.json`). Separa:

- **Bloque A nominal (`/bloque_a_nominal_59`):** 59 semillas consecutivas, el
  tamaño mínimo para acreditar un 95 % de cumplimiento con un 95 % de confianza si no
  hay ningún incumplimiento. Usa la cota de Clopper-Pearson y el límite de
  tolerancia de Wilks `95/95`. La semilla con menos margen es la **semilla crítica**
  de los ensayos posteriores, que la leen del registro.
- **Bloque B diagnóstico de cola (`/bloque_b_diagnostico_cola`):** repite las cinco
  peores semillas de A con el otro reparto de averías. No entra en las cotas.
- **Bloque C robustez (`/bloque_c_robustez_y_equilibrio`):** busca en qué banda de
  `A_T`, `CV` y rendimiento cambia de signo el margen de la semilla crítica (sin interpolar raíz
  puntual cuando la curva no es monótona; no es una cota al 95 %). Solo se busca con el refuerzo de
  mantenimiento adoptado. Remite por enlace a los
  ensayos independientes de ausencias y cortes de suministro sin incrustar copias previas.
- **Bloque de averías largas (`/bloque_averias_largas_59`):** repite las 59 semillas con
  `A996_largas` (`99,6 %`, `4 h`, `σ = 1,0`). No entra en las cotas de A.
- **Bloque D planta peor (`/bloque_d_caso_exigente`):** cinco semillas con `A980_ZF`
  (`98,0 %`, `4 h`, `σ = 1,0`). Es una sensibilidad y no entra en las cotas de A. Bastan cinco porque
  un solo año que falle ya muestra que no se garantiza el plazo; lo mismo se hace con `A980_medidas`.
- **Regla de decisión (`/decision_predeclarada` y `/meta`).** Evalúa el margen neto descontada la
  reserva semanal y el límite de `ALM-PT`, dejando la verificación formal de `ALM-ENT` al balance
  dinámico de reposición (`traslado-vacios-alm-pt.json`). El umbral de `8 h` netas es un colchón
  operativo propio equivalente a un turno fijado como regla interna para la base, no un estándar
  industrial. La disponibilidad técnica se informa separando reparación correctiva, preventivo
  fijado y espera sobre la exposición ocupada real.

Toda afirmación probabilística corresponde exclusivamente a **fiabilidad del modelo
bajo operación nominal e hipótesis declaradas**, nunca a probabilidad física en
planta. Quedan fuera de alcance los huecos de relevista en turnos sin bajas, el rechazo o retrabajo
diferenciado por puerta, las bajas de servicios indirectos en el caudal y la
validación física.

Los huecos de relevista son una limitación declarada del plazo. En los turnos en que falta un
relevista sin que falte nadie más (`huecos-relevistas.json#/base`), el coordinador escalona las
pausas del grupo y las cubren los propios compañeros: nadie pierde su descanso, pero la atención de
las máquinas baja durante esos ratos y el año simulado no lo descuenta. No se contrata la
[reserva que los evitaría](dimensionado-plantilla.md#relevistas-de-pausa), que sigue como refuerzo
fuera de la nómina.

Un redondeo mínimo o un cambio puntual de secuencia produce bifurcaciones discretas en el orden de
eventos que mueven el margen de una trayectoria aislada del orden de un turno (`~8 h`). Las
diferencias de ese tamaño sobre una única semilla no se atribuyen a una causa determinista.

**El suministro puede cambiar la conclusión.** El
[balance de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
distingue entre horas sin camiones y horas de admisión perdidas. Las
existencias de preformas absorben parte del retraso y las citas normales
permiten reponer entregas canceladas. Los cortes de admisión se simulan en
`reposicion-consumo-real.json#/margen_por_corte` y su equivalencia en
horas sin camiones, con las puertas compartidas, en
`reposicion-colas-criticas.json#/recuperacion_dos_puertas`. Dos cortes largos en
el mismo año agotaban el margen, y por eso se adoptaron
[existencias adicionales](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta).
La cuenta suma la peor cola de una semilla y el menor margen de otra, así que es
desfavorable. Las [entregas al cliente](#entregas-al-cliente) se comprueban aparte.

#### Entregas al cliente

Producir el total del año no asegura que haya piezas para cada camión.
[`comprobar_entregas_cliente.py`](../scripts/simulacion/comprobar_entregas_cliente.py)
cruza las liberadas buenas con cinco salidas diarias por familia en los 235 días
de fábrica, sin expedición en agosto (`entregas-cliente.json`). Los años
que no guardan la hora de cada liberación se acotan con el
mayor retraso de flujo de la semilla crítica. Es una cota desfavorable, no un
saldo medido. Los
[ensayos de sensibilidad](#averías-largas-preventivo-y-retrabajos) sí
guardan la serie horaria (`#/reserva_con_series_simuladas`).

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

- *Reserva.* Se adoptan **325 bastidores por familia** en `ALM-PT`. Su suficiencia se fundamenta
  en la medida directa de las 59 réplicas de la campaña
  (`fiabilidad-plazo-cobertura-continua.json#/bloque_a_nominal_59/verificacion_capacidad_interna`
  y `entregas-cliente.json#/reserva_con_series_simuladas/cliente_valladolid_235/simulados`) bajo
  la parada conjunta de agosto, y cubre además que toda la producción del año salga `24 h` más
  tarde sin recuperar nada (`/cliente_valladolid_235/retraso_de_24h_desde_el_inicio`). Como cota
  analítica desfavorable sin series horarias, la aproximación de Valladolid
  (`#/series/cota_inferior_semilla_critica`) tampoco pide más de `325` bastidores de reserva en
  ninguna familia.
- *Arranque.* La producción diaria supera por poco a la expedida, así que un atraso
  inicial tarda semanas en recuperarse. La primera entrega no debe
  comprometerse hasta reunir la reserva durante la
  [preserie inicial](rendimiento-produccion.md#preserie-inicial-y-separación-del-año-de-arranque),
  separada del año estable que representan estos cálculos.
- *Citas con la fábrica cerrada.* Tres de los 235 días del cliente (28 de enero, 19 de junio
  y 31 de diciembre) caen en días cerrados de Tarancón. Son 15 camiones, cinco por familia, y no
  caben en el último turno abierto: con los tiempos de puerta de
  [`dimensionar_muelles_des.py`](../scripts/simulacion/dimensionar_muelles_des.py) piden
  más minutos que los que dan las dos puertas de salida en `8 h`. Se adelantan repartidos entre los
  seis turnos de los dos días abiertos anteriores, además de sus citas normales, y las citas se
  acuerdan con el cliente al fijar el calendario anual. El adelanto exige tener ya esas piezas en
  `ALM-PT`. Si no están o el cliente no admite recibir antes, hay que pactar otra fecha.
  El reparto es una regla de planificación comprobada solo por minutos de puerta; la cola de
  camiones y el trabajo de los conductores en esos días no se han simulado.
- *Condición de agosto.* Todo lo anterior supone la
  [parada conjunta](definicion-emplazamiento.md#almacenamiento) del 1 al 21 de agosto,
  que debe quedar firmada con el cliente porque las condiciones citadas no la dan por
  supuesta. Si el cliente recoge esos días, la reserva de cierre va a un almacén
  externo.

#### Parada de fin de semana y festivos

El año simulado une los 235 días productivos y solo para en agosto. Las otras
paradas del calendario se valoran aparte con
[`evaluar_parada_semanal.py`](../scripts/simulacion/evaluar_parada_semanal.py)
(`parada-semanal.json`), que reparte entre ellas el margen de la semilla crítica
(`#/paradas`).

Ninguna norma localizada obliga a vaciar la línea ni a dejarla llena, y no se ha
encontrado una fuente que describa la práctica en líneas de culatas o
cigüeñales. Vaciarla cada vez no es viable, porque el cigüeñal pierde varias horas
en cada parada (`cierre-capacidad.json#/balance_anual/por_familia`). Solo se vacía antes de
agosto. La regla adoptada para las demás es esta:

| Zona | Al cerrar | Al abrir |
| --- | --- | --- |
| Mecanizado y buffers | Se acaba la operación en curso. Las piezas se quedan, identificadas y protegidas | Cada máquina con husillo se calienta y saca una primera pieza buena; después se sigue donde se dejó |
| `OP-70 → OP-80` | `OP-70` para antes, con la antelación de `#/revenido`. La última cesta, aunque sea parcial, entra en el horno antes de las 22 h y el revenido termina solo | Se descarga la cesta, con los otros hornos ya calientes |
| `OP-120` y resto de lavado | No queda acero mojado: se lava, se seca y se protege | Baños a temperatura |

- *Motivo de parar antes `OP-70`.* [Inductotherm](https://inductothermgroup.com/wp-content/uploads/Troubleshooting-and-Prevention-of-Cracking-in-Induction-Hardening-of-Steels_-Lessons-Learned-Part-2_.pdf)
  (2019, p. 36) pide revenir lo antes posible tras el temple por inducción,
  porque una demora larga puede causar grietas. No da un máximo para 42CrMo4.
- *Motivo de secar.* El [manual de Alconox](https://www.alconox.com/wp-content/uploads/2024/02/Aqueous-Cleaning-Handbook-5th-Edition-Online-Protected-20240223.pdf)
  (cap. 3) recomienda retirar pronto el agua para reducir la corrosión.
- *Motivo de que el horno termine solo y exclusión de `preparacion_s`.* La cota anual de reserva
  de paradas semanales (`#/paradas` y `#/familias`) depende de la operación desatendida de `OP-80`
  (variante `b2` en `#/revenido/variantes`): si se exige descargar la cesta antes de cerrar
  (variante `b1`), las piezas que se dejan de templar no caben en las plazas previas a `OP-70` y
  la pérdida anual se multiplica varias veces. La antelación de `OP-70` que forma la reserva anual
  excluye la preparación de cambio de lote de `OP-80` (`preparacion_s`), porque esa coincidencia no
  ocurre todas las semanas y el año simulado ya la cobra cuando toca; el turno conserva aparte la
  antelación con cambio de lote (`antelacion_con_cambio_lote_min`) como consigna operativa si ese
  día coincide cambio.
- *Límite del cálculo.* Las pérdidas por familia (`#/familias`) son cotas analíticas bajo la
  hipótesis de no acumulación entre estaciones. En contraste, el ensayo DES sin averías tras dos
  paradas seguidas (`#/des`) muestra una recuperación prolongada de la primera parada frente a esa
  hipótesis analítica no acumulativa; por ello la cota analítica se usa como reserva mínima de
  calendario y no como modelo dinámico completo de cada arranque semanal.
- *Calentamiento.* Los hornos y los baños deben estar calientes a las 22 h. Los husillos
  pueden calentarse después de abrir: el año simulado cuenta `20 min` y la primera pieza por
  máquina en cada apertura, así que esa parte ya no se suma aparte.

**Quién calienta.** No hace falta añadir un puesto si los equipos arrancan solos.
[Benedikt et al. (2020, §1)](https://arxiv.org/html/2005.06270v1) describen en Škoda
Auto hornos de temple que se calientan al empezar la semana. El arranque
diferido existe en [hornos pequeños](https://www.manualslib.com/manual/1461584/Gilson-Hm-378.html?page=6),
pero no se ha comprobado en los equipos comparadores de la planta. Para los
husillos, [CNC Cookbook](https://www.cnccookbook.com/warm-cnc-machine-maximum-performance-reliability)
atribuye a Haas un programa de unos `200 s` por gama de velocidad, con seis gamas
de ejemplo, tras cuatro días parados. Son unos `20 min`, lo mismo que pide
[Haas](https://www.haas.co.uk/resources/better-techniques/turning-tips/looking-after-your-spindle/)
tras el fin de semana. [TRAK](https://www.manuallib.com/download/2023-10-28/TRAK%20TMC%20ProtoTRAK%20RMX%20CNC%20Safety%2C%20Installation%2C%20Maintenance%2C%20Service%20and%20Parts%20List.pdf)
pide `30 min` tras más de 48 h. Rige el procedimiento del modelo instalado.

Quedan como requisitos de compra y condiciones de operación sin personal:

1. Hornos y baños con encendido por calendario, listos a las 22 h.
2. `OP-80` capaz de acabar el revenido y cortar el calor sin personal, sin que la
   espera hasta la apertura altere la dureza.
3. Calentamiento automático de husillos con la máquina cerrada, preferible. Lo ofrecen
   [Mazak](https://ezseries.mazakusa.com/wp-content/uploads/2023/09/QT-Ez-Series-Brochure.pdf) y
   [Okuma](https://www.okuma.com/blog/the-benefits-of-a-proper-spindle-warm-up-routine). Si el
   modelo comprado no lo trae, se calientan al abrir, como en la simulación, que apenas pierde margen.
4. **Condiciones para la operación desatendida** (según las recomendaciones de
   [AWT, 2020-12-01](https://www.awt-online.org/awt-wAssets/docs/Fachausschuesse/Personnel_free_times_in_heat_treat_operations_2020-12-01.pdf)
   para tratamientos térmicos sin personal): evaluación de riesgos específica de
   cada equipo en régimen desatendido, sistema independiente de vigilancia y
   alarma con corte seguro ante desviación, y aviso automático a una persona
   designada de guardia (o a la garita 24 h con escalado inmediato al técnico
   de guardia).

#### Averías largas, preventivo y retrabajos

[`ensayar_averias_y_preventivo.py`](../scripts/simulacion/ensayar_averias_y_preventivo.py)
simula años que cambian un supuesto cada vez (`fase2-huecos.json#/casos`) y,
con `--preagosto`, otros con una avería de 24 h junto al cierre de agosto
(`averias-preagosto.json#/casos`). Usa las tres semillas con menos margen de la
campaña, así que sirve para buscar fallos y no da una probabilidad. Los casos
`referencia_*` repiten esas semillas sin cambios y son la base de comparación.

- *Preventivo que para la máquina* (`sin_preventivo_*`). La planta de partida toma como
  parada todas las horas de turno de las máquinas de proceso. Estos casos quitan la parada y
  conservan las horas de técnico, repartidas en bloques generales de última prioridad, y la ley de
  averías. Miden lo que cuesta inmovilizar la máquina en turno, no el efecto de prescindir del
  preventivo. Con la base apenas cambia el margen, así que se mantiene el horario. La diferencia
  de una semilla incluye también la [reordenación de eventos](#decisión-sobre-una-campaña-de-fiabilidad). Ver
  [correctivo y preventivo](dimensionado-plantilla.md#correctivo-y-preventivo).
- *Retrabajos* (`retrabajo_*`). La planta de partida devuelve el `2 %` en cada puerta por
  [su ruta](rutas-fabricacion.md#esperas-calidad-y-retornos-comunes); los casos prueban tasas
  menores. Es un valor supuesto y no el máximo admisible: no se ha encontrado una tasa publicada
  para líneas de culata, cigüeñal o bloque. Cada pieza espera 30 min, tanto si es una rebaba como si
  es dudosa, porque `IATF 16949` (8.7.1.3 y 8.7.1.4) trata la dudosa como no conforme y pide confirmar
  el retrabajo. Quitar rebabas dentro del plan de control no cuenta como retrabajo. `TAP-01` no
  recibe retrabajos porque `PC-TAP-2` solo rechaza la primera pieza tras un reajuste.

La combinación simultánea de estos supuestos se evalúa en la
[prueba conjunta](#prueba-conjunta).

#### Prueba conjunta

[`ensayar_prueba_conjunta.py`](../scripts/simulacion/ensayar_prueba_conjunta.py)
combina en años completos los recorridos a pie, las bajas del `7,71 %`
con exigencia de competencia térmica, el preventivo que para la máquina y el
retrabajo del `2 %` en cada puerta, con un solo torno `OP-20` produciendo
(`prueba-conjunta.json`). El criterio de aceptación exige liberar los tres cupos,
caber en `ALM-ENT` y superar la cota de las paradas semanales (`#/cota_semanal_h`).

- **Reparto de cigüeñal.** Se elige con el caso base, y el exigente solo mide la
  sensibilidad. Compara el
  [elegido](dimensionado-plantilla.md#recorridos-y-salida-al-aseo) (`5+2`, personas en
  `OP-15/20/60/110` y `OP-90/100`), el mismo número de personas repartidas `4+3` y una más
  (`5+3`), con `A_T` del `99,6 %` y del `98,0 %` y tres semillas (`#/casos`).
- **Emergencias.** Sobre el reparto elegido y la semilla crítica se ensayan el cambio al torno de reserva en
  `8 h`, un corte eléctrico de `1 h`, `TAP-03` parada `48 h` con apoyo de `CUL-03` y dos cortes
  de preformas de `48 h`. Las respuestas están en el
  [plan de emergencias](#plan-único-de-emergencias-y-contingencias-iatf-16949-6123).
  La planta base absorbe las tres primeras. Los dos cortes de preformas no caben en el margen
  sin las [existencias adicionales](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta),
  que por eso se adoptan.
- **Límites del ensayo.** Las bajas de relevistas solo cuentan cuando tendrían que ocupar un puesto. El corte eléctrico solo detiene las máquinas de proceso, sin `SUP-03` ni AGV. Con
  cortes de preformas, `alm_ent` evalúa las entregas
  nominales y no el almacén durante el desabastecimiento. Para aceptar tiempos de cambio de herramienta se exige conservar el turno de seguridad sobre la reserva semanal y vaciar antes del cierre de agosto.

Con la base se aceptan `5+2` y `5+3`, y `4+3` no cumple el plazo, así que se elige `5+2`
(`#/eleccion`): cumple en todas las semillas sin contratar un puesto más por turno. En planta peor
(`A980_ZF`, `98 %`, `4 h`) ningún reparto cumple el plazo en las tres semillas.

#### Averías largas en `OP-20`, `TAP-03` y respaldo de `OP-15`

`OP-20` y `TAP-03` son las dos máquinas sin otra igual cuyos respaldos físicos (`OP-20-RES` y lavado en `CUL-03`/externo) se ensayan explícitamente. `OP-15` (`Schenck 400 TBTZ`) también es máquina única: ante una avería, el respaldo operativo consiste en volver en `OP-20` al amarre sobre apoyos brutos (modelado en `planta.py` como respaldo tras `1 h`, sin modelar la parada de conmutación en `OP-20` ni el riesgo adicional de rechazo en `OP-130`, alcance declarado). Los ensayos de paradas fijadas de
8, 24 y 48 h se ejecutan **solo sobre la base (`A996_base`)**, para no contar dos veces las
averías largas. Se lanzan con la semilla crítica a mitad de año, al cierre y, en el caso de 24 h,
también junto a agosto. Esa parada empieza a la hora que
menos margen dejaba al desplazar la respuesta medida a mitad de año. Es una
estimación del peor momento, no una búsqueda. El margen se compara con la cota de
las paradas semanales (`parada-semanal.json#/familias` y `/revenido`), que
supone la pérdida máxima en todas ellas.

La planta base absorbe una parada de 8 h en cualquiera de las dos. Con 24 h al cierre del año
también se cubre la reserva semanal en ambas. Con 48 h sin respaldo al cierre
del año, `OP-20` incumple el plazo y `TAP-03` no cubre la reserva semanal
(`fase2-huecos.json#/casos`, `respuesta-averias.json#/respuesta`), así que una avería larga
no se espera: se activa el respaldo (`OP-20-RES` o el lavado alternativo/externo).

**Estrategia adoptada.** Lo que cuenta no es lo que dura la avería, sino la producción que se
pierde. El [ensayo de respuesta](../scripts/simulacion/planificar_respuesta_averias.py) alarga la
parada con las tres semillas críticas, a mitad de año, antes de agosto y al final, y da la mayor
pérdida que conserva el margen de las paradas semanales (`respuesta-averias.json#/respuesta`). De
ahí salen los límites, en `con_paradas_semanales/OP20` y `con_paradas_semanales/TAP03`
(`perdida_admisible_h`). Los plazos de la tabla son consignas de planta fijadas por debajo
de ellos. Se trabaja para que el respaldo produzca **en `1 h`**, y las `8 h` son el límite si algo
sale mal:

| | `OP-20` | `TAP-03` |
| --- | --- | --- |
| En 1 h | Diagnosticar y tener `OP-20-RES` dando piezas buenas | Diagnosticar, empezar la reparación con los repuestos propios y montar la cuna en `CUL-03`, que empieza a lavar su parte |
| A las 4 h | Si `OP-20-RES` no ha dado una pieza buena, avisar al servicio técnico e **iniciar en paralelo la preparación de la `OP-100` designada** (`4 h` de cambio) mientras se intenta arrancar la reserva | Si no es seguro reparar en 24 h, pedir ya el lavado externo |
| Límite, 8 h | `OP-20-RES` produciendo o `OP-100` ya preparada entrando a tornear pistas (`contingencias-98-y-op20.json#/punto_10_doble_averia_op20`, frente a `respuesta-averias.json#/respuesta/con_paradas_semanales/OP20/perdida_admisible_h`) | `CUL-03` lavando su parte |
| Si falla el respaldo | Si `OP-20-RES` falla tras arrancar, la `OP-100` entra de inmediato si ya estaba preparada o en `4 h` si requiere cambio; como criterio operativo en las `24 h` previas a agosto o cierre, `OP-100` vuelve a extremos al finalizar las entradas admitidas (modelado por horario de corte de admisión en [ensayo de contingencias](../scripts/simulacion/comprobar_contingencias_98_y_op20.py)) | El lavado externo entrega a las 28 h, sin contar con `CUL-03` |

- **El lavado externo se pide en el primer turno.** Con el plazo de entrega de 24 h que se exige
  en el contrato, pedirlo a las 4 h cumple el límite aunque `CUL-03` no lave ninguna tapa. La hora
  a partir de la cual llegaría tarde está en
  `con_paradas_semanales/TAP03/pedir_lavado_contratado_sin_cul03_antes_de_h`; se mantiene la
  consigna de 4 h para no gastar ese margen. Se anula si la reparación termina antes.
- **El torno averiado se repara con urgencia aunque la línea produzca.** Mientras tanto
  `OP-20-RES` trabaja sin otro torno detrás, y la `OP-100` se deja preparada.
- **El fin de semana cuenta a favor.** La reparación sigue con la fábrica cerrada, con
  el fabricante o la contrata, y esas horas no se pierden de producción.
- **Antes de agosto hay menos holgura.** La semana anterior al cierre se comprueban `OP-20-RES`,
  los repuestos de `TAP-03` y la cuna de `CUL-03`, y las intervenciones grandes se dejan para el cierre.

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

**`OP-20`: se adopta `OP-20-RES`.** Una rotura de husillo puede pasar de 48 h.

| Opción | Qué resuelve | Qué deja sin cubrir |
| --- | --- | --- |
| Segundo torno `OP-20-RES` | Cualquier avería del primero, sin depender de su plazo de reparación | Cuesta el torno y su equipamiento ([inversión de maquinaria](costes-fabricacion.md#complementos-de-la-maquinaria-cnc-nivel-3)). Ya tiene espacio reservado |
| Husillo y repuestos críticos propios, con contrato de respuesta rápida | La espera del repuesto | Solo las averías previstas en el stock. El cambio de husillo consume cerca de un día |

La segunda opción solo bastaría si toda reparación acabara con seguridad en 24 h y
las paradas semanales costaran bastante menos que su cota. Nada de eso está
demostrado.

La decisión se comprobó con la avería junto a agosto
(`cierre-limitaciones.json#/casos`) y la producción parada un turno mientras entra la reserva
(`averia_OP20_cambio_8h_preagosto_*`): el margen apenas cambia.

Por eso se exige que `OP-20-RES` produzca piezas buenas **antes de 8 h**, con `1 h` como consigna.
No se ha encontrado un plazo publicado para una máquina de reserva. La hora se calcula con los tiempos
de [vuelta a producción](#reglas-de-operación-de-la-planta-simulada): el calentamiento, un ciclo y la
primera pieza ocupan menos de la mitad y el resto queda para diagnosticar y decidir. Solo vale si el
torno está preparado. [Freiheit et al. (2004)](https://doi.org/10.1081/00207540310001647596) describen el
mismo sistema: una máquina idéntica entra con sus útiles y programas mientras se repara la averiada, y
vuelve a la espera cuando acaba la reparación. `OP-20-RES` tiene que estar
instalado, equipado y con el programa y los útiles preparados, y debe hacer piezas de
forma periódica. Para repartir el desgaste y comprobar que ambos funcionan se propone
**alternar los dos tornos por semanas** (uno produciendo y otro preparado, criterio `50:50`
de [Plant](https://www.plant.ca/features/155631) para equipos con reserva), compatible con
el reparto de personal de cigüeñal ([recorridos y personal](dimensionado-plantilla.md#recorridos-y-salida-al-aseo)). La
[guía RCM de la NASA](https://nasa.gov/wp-content/uploads/2023/06/nasa-rcmguide.pdf)
(§3.3.1.1) recoge esas pruebas para descubrir fallos ocultos en equipos que casi no
trabajan. La frecuencia la fija el plan de mantenimiento.

**Si también falla `OP-20-RES`, una `OP-100` hace las pistas.** Cada una de las dos `OP-100`
trabaja a media carga aproximadamente, y su sobrante basta casi para todo `OP-20`
(`ruta-tiempos-ciguenal.json#/operaciones`). Por eso se exige comprarlas de la misma plataforma que
`OP-20` ([inventario](inventario-equipos-comerciales.md#equipos-de-producción-y-auxiliares)):

- **Al fallar el primer torno** se pasan a la `OP-100` más cercana a `OP-60/110` su extractor, sus
  garras, sus herramientas y el programa probado. Si falla el segundo, tiene que dar pistas buenas
  **en 4 h**. Su manipulador debe admitir el peso de la forja, no solo el de la pieza acabada.
- **Recorrido.** Los bastidores van de `WIP-CIG-1` a la `OP-100`, y las piezas torneadas cruzan
  la troncal hasta `OP-30–50`, que está enfrente. Mientras dure, entra en servicio el vehículo de reserva de
  esa flota. La atiende la zona `OP-20/60/110`, que trabaja al lado.
- **Limpieza.** La forja y la pieza rectificada no comparten sitio: cada torno trabaja con su puerta
  cerrada y con cunas propias, y la forja no pasa por las esperas de `OP-90` ni de `OP-100`.
- **La otra `OP-100` sigue con los extremos.** Queda algo por debajo del ritmo de la línea, así que
  la solución es temporal. El [ensayo](../scripts/simulacion/planificar_respuesta_averias.py) suma los
  dos cambios seguidos, ese déficit y otras 4 h para devolver la máquina a su trabajo, en los mismos
  tres momentos del año (`respuesta-averias.json#/doble_op20`).
- **Plazo de retorno en doble avería (`respuesta-averias.json#/doble_op20/respuesta`).** El
  objetivo es que uno de los dos tornos vuelva **en 24 h**, que conserva lo reservado a las paradas
  semanales en los tres momentos ensayados (incluido antes de agosto). El registro guarda la
  parada más larga ensayada que se absorbe, que no es una cota exacta de rotura. Como los dos
  tornos son iguales, se reparan como uno solo: las piezas sanas de uno sirven para el otro.
- **El husillo es la excepción**, porque puede romperse en los dos. Se contrata uno reservado con
  entrega en 24 h, que deja otras 24 h para montarlo. El distribuidor de Haas en España publica
  [recambios en 24 h](https://web.archive.org/web/20241006104003/https://www.haascnc.com/es/HFO/HFO-Spain/service.html)
  desde almacenes de Barcelona, Madrid y Vitoria, sin concretar el husillo ni garantizar un plazo de
  reparación.
- **Al devolver la `OP-100` a su trabajo** se limpia la zona de corte, se montan sus pinzas y se
  aprueba otra vez la primera pieza, porque acaba sobre apoyos ya rectificados.

No se compra un tercer torno de pistas: solo trabajaría si coinciden dos averías largas. El ensayo no
incluye esos recorridos, ni a pie ni de vehículos; todo el personal de cigüeñal está
[habilitado en `OP-20`](dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia).

**`TAP-03`: repuestos en planta, lavado en `CUL-03` y lavado externo.** Se adoptan tres
medidas. La primera basta si la reparación acaba en 24 h. Si no, cada una de las otras dos cubre la
avería por su cuenta, `CUL-03` hasta la duración de
`respuesta-averias.json#/respuesta/con_paradas_semanales/TAP03/averia_cubierta_con_cul03_h` y el
lavado externo sin ese límite:

1. **Repuestos críticos en planta**, para que mantenimiento los cambie en 24 h como
   máximo: bomba de lavado con su juego de cierres, una resistencia de cada tipo,
   válvulas, boquillas, filtros, un sensor de cada tipo y un módulo de cada tipo del PLC.
   Son las familias que venden los fabricantes de estos equipos
   ([Ecoclean](https://ecoclean-india.com/ecoclean-spare-parts-genuine-parts-for-industrial-cleaning/)).
   La lista final sale del manual de la máquina comprada. Tenerlos importa:
   [NOYEN](https://www.noyen.com/wp-content/uploads/2022/12/General-Service-Conditions_ENG.pdf)
   (§13), comparador de `TAP-03`, repara en 5 días laborables si el cliente guarda el juego
   de repuestos y en 14 si no lo guarda.
2. **Lavado alternativo en `CUL-03`**, listo antes de 8 h. A las lavadoras de culata
   les sobra capacidad para una parte de la tapa sin frenar la culata
   (`reposicion-colas-criticas.json#/averia_con_respaldo`). Usa una cuna propia para cuatro tapas,
   de canto e inclinadas para que escurran, que cabe en la cámara de referencia
   (`balance-tapa.json#/respaldo_cul03_hipotesis`). Una sola cámara alterna las dos
   cunas: lava tapas hasta que se llena la cola de culatas y vuelve. La primera entrada a tapa va
   incluida en la activación del respaldo (`1 h`); en las alternancias sucesivas la fracción
   descuenta ida y vuelta de cuna (`2 × CAMBIO_CUNA_H`) y la aspersión más larga de `CUL-03` sobre
   los ciclos operativos sin reglaje periódico. La cámara se compra con lavado sin giro de cesta, que
   ofrece el [fabricante de referencia](https://www.mecwash.com/downloads/Mecwash-2025-MWX300-400-4pp-brochure-WEB.pdf),
   y con el colector de guías desmontable. El vehículo de reserva de aluminio hace el traslado,
   porque las dos lavadoras están lejos.
3. **Lavado externo**, si a las 4 h no es seguro que la reparación acabe en 24 h. El contrato exige
   **entregar en 24 h**, seguir el ritmo de la línea y medir la limpieza según ISO 16232 o VDA 19.
   El taller se homologa antes de arrancar. Hay talleres que anuncian ese plazo
   ([GMM](https://www.gmm-lavaggioindustriale.com/lavaggio-conto-terzi/)), aunque lo habitual son dos
   días ([vapic](https://vapic.de/lohnreinigung/)); otros atienden paradas imprevistas
   ([Silberhorn](https://www.maschinenbau-silberhorn.de/en/contract-cleaning)) o tienen laboratorio
   en España ([Baster](https://baster.es/limpieza-de-particulas/)). No se ha encontrado uno que
   publique las tres condiciones. Tampoco hay tarifas aplicables
   ([coste del lavado externo](costes-fabricacion.md#lavado-externo-de-contingencia)). 
   - *Las tapas sucias salen en los bastidores de preforma* que `TAP-01` va vaciando: uno vacío por
     cada uno que se llena, así que no hacen falta bastidores nuevos. Los primeros esperan en
     `ALM-ENT` hasta el primer camión. La devolución de esos vacíos al proveedor se retrasa un día.
   - *Las tapas lavadas vuelven en envases limpios del taller*, nunca en esos bastidores, y entran
     por `TAP-04`.
   - *Camiones.* Hacen falta unas cinco visitas más al día, y cada una deja tapas limpias y recoge
     sucias. Se reparten entre las citas normales. Los muelles no se han simulado con ellas.

**`CUL-03` se prueba con tapas antes de la primera entrega.** Sobre el papel es apta: cada fase
de lavado, aclarado, drenaje y secado dura lo mismo o más que en `TAP-03`
([rutas](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata)), las dos piezas son de aluminio y
el límite de tamaño de partícula es el mismo. No demuestra que los chorros lleguen a toda la
tapa, así que se decide con esta prueba:

- **Cuándo.** En la [preserie](rendimiento-produccion.md#preserie-inicial-y-separación-del-año-de-arranque),
  con la cuna definitiva y al menos un lote de cuatro tapas por cámara, justo después de lavar culatas.
- **Qué se exige.** Lo mismo que a la salida de `TAP-03`: `≤ 3,0 mg/tapa` y los
  [límites de partícula, blanco y decaimiento](diseno-fabricacion-estudio.md#objetivos-de-aceptación-y-controles)
  ya fijados. Se comprueba también que las culatas lavadas después siguen cumpliendo.
- **Si no cumple**, se alargan las fases y se repite. Si sigue sin cumplir, `CUL-03` no se usa con
  tapas y queda el lavado externo, que cubre la avería solo.
- **Segunda lavadora de tapas.** Se compra únicamente si `CUL-03` no cumple y ningún taller firma las
  24 h. Su precio de referencia es el de las demás
  [lavadoras](costes-fabricacion.md#bloque-42b-maquinaria-especial-y-auxiliares-v300000), y habría
  que buscarle sitio, porque la planta no lo tiene reservado.

La prueba con piezas reales queda fuera del trabajo. El plazo no depende de su resultado,
pero sí de tener firmado el contrato de lavado.

La norma IATF 16949 pide planes de contingencia para el fallo de equipos clave y
probarlos periódicamente (§6.1.2.3, en las
[interpretaciones de noviembre de 2025](https://www.iatfglobaloversight.org/wp/wp-content/uploads/2025/11/IATF-16949-SIs-Nov-2025.pdf)).
No fija estas soluciones. El efecto de una avería en `ALM-ENT` está en la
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
| Avería larga en `OP-20` | Coordinador de turno + Mantenimiento | `OP-20-RES` produciendo piezas buenas en **`1 h`**; a las **`4 h`** si no arranca, aviso al servicio técnico y **preparación en paralelo de la `OP-100`** (`4 h` de cambio) para entrar a más tardar a las **`8 h`** (`contingencias-98-y-op20.json#/punto_10_doble_averia_op20`, `respuesta-averias.json#/respuesta/con_paradas_semanales/OP20`) | Proteger el flujo de cigüeñal (`WIP-CIG-1`). Conmutar al torno de reserva `OP-20-RES` (alternado semanalmente con `OP-20-1`), verificar primera pieza buena y reparar el averiado sin parar la línea. Con los dos averiados, uno vuelve en `24 h` (`48 h` si falla el husillo) y, antes de agosto o cierre, la `OP-100` retorna a extremos en cuanto acaban las entradas para no retrasar el vaciado. |
| Avería larga en `TAP-03` | Coordinador de turno + Mantenimiento + Calidad + Compras | Repuestos propios para reparar en `≤ 24 h`; `CUL-03` lavando su parte en **`1 h`** (límite, `8 h`); lavado externo pedido a las **`4 h`** si no es seguro reparar en `24 h`, con entrega contratada en otras `24 h` | Proteger las entregas de tapa y la limpieza `ISO 16232 / VDA 19.1`. Usar repuestos críticos en planta, desviar tapa a `CUL-03` (cualificado) y activar lavado externo homologado. Con `CUL-03`, la planta base absorbe una parada de `48 h`. Segunda lavadora solo si `CUL-03` no limpia y ningún taller firma las `24 h`. |
| Fallo de aire comprimido | Coordinador de turno + Mantenimiento | Conmutación automática/inmediata (`< 15 min`) al compresor de reserva | Proteger la continuidad conjunta de las tres familias y la `CMM` (`SUP-03`). Conmutar al compresor de reserva `N+1` ([aire comprimido](inventario-equipos-comerciales.md#aire-comprimido-y-reserva-de-compresores)); si cae la red completa, parada ordenada de CNC y `CMM` antes de bajar de `5,5 bar`. |
| Corte eléctrico | Coordinador de turno + Mantenimiento + Calidad | Respaldo SAI inmediato (`0 s`); evaluación de lotes térmicos antes de reanudar | Proteger primero controles CNC/PLC/servidores/`SUP-03`, refrigeración y descarga segura de `OP-70`, control/registro térmico de `OP-80` y seguridad/PCI (`OP-90` CBN). Retener piezas templadas sin revenir y cestas interrumpidas; recuperar en el orden fijado en [protección eléctrica](inventario-equipos-comerciales.md#protección-ante-corte-eléctrico-y-orden-de-recuperación). La planta base absorbe un corte de `1 h`, sin contar la retención de piezas térmicas. |
| Fallo de fluidos (`SUP-05-06`) | Coordinador de turno + Mantenimiento + Calidad | Aislamiento inmediato del circuito afectado (`≤ 30 min`) | Proteger las líneas no afectadas mediante los **tres circuitos separados** (taladrina Al, taladrina Fe, aceite CBN; con aislamiento por ramal entre `CUL-01` y `TAP-01` si se exige independencia en aluminio). Detener solo el circuito averiado, contener fugas/contaminación y verificar calidad/limpieza al reanudar. |
| Falta de personal (bajas puntuales o causa común) | Coordinador de turno + RR. HH. / Mandos | Reasignación al inicio del turno (`≤ 15 min`); escalado si persiste `> 1` turno | Proteger las estaciones cuello y seguridad térmica (`OP-20/60/110` nunca `< 3` presentes, `OP-30–50` nunca vacía; `OP-70/80` solo personal habilitado). Aplicar reservas del rol, cesiones con **competencia verificada** y relevistas habilitados ([plantilla](dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia)); si no se cubre la admisión, priorizar la familia más atrasada frente al cupo sin incumplir jornada. |
| `OP-70/80` sin personal habilitado | Coordinador de turno + Mandos | Inmediato al detectar vacante antes del relevo | Prolongar el turno saliente o adelantar el entrante con personal habilitado. Si no es posible, parar el temple (`OP-70`) con la antelación necesaria para que ninguna pieza templada quede sin revenir en `OP-80`. |
| Falta de preformas / corte de proveedores | Planificación + Compras + Coordinador de turno | Aviso inmediato al detectar retraso; distinguir avería propia con envíos firmes (`24–48 h`) de corte de suministro | Proteger el flujo continuo con `ALM-ENT` y la reserva de cliente (`325` bastidores/familia en `ALM-PT`). En averías propias cubiertas (`OP-20`, `TAP-03` con respaldo), lo firme de `24–48 h` se absorbe en patio/esperas y `ALM-ENT`. Las existencias adicionales adoptadas cubren dos cortes de suministro de `48 h` separados al menos `15` jornadas, con un máximo de `390` bastidores al día tras cada corte ([regla de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)). |

**Pruebas y revisión periódica (IATF 16949 §6.1.2.3):** el plan debe **probarse
periódicamente** (conmutación semanal de `OP-20-RES`, pruebas del compresor de
reserva y SAI, simulacro de desvío `TAP-03 → CUL-03`, prueba anual de pistas en una `OP-100`, pedido
de prueba al taller de lavado y verificación de matriz de
competencias) y **revisarse al menos una vez al año** (y tras cada incidencia
grave o cambio de equipo/proveedor) por Dirección de planta, Mantenimiento,
Calidad y Planificación.

#### Refuerzo de mantenimiento adoptado

Se mantienen cuatro mantenedores por turno: un mecánico, un especialista eléctrico/CNC y dos
polivalentes. La [comparación de costes](costes-fabricacion.md#coste-de-entrega-en-plazo-545-pzh-v300000)
da más caro externalizar el preventivo en turno.

La comparación con tres técnicos se resolvió antes y no se repite; su registro está en el
commit `0407454e` (`fiabilidad-plazo-cov3.json`). Con la planta adoptada tres técnicos también cumplen
el plazo: el cuarto reduce la espera a mantenimiento y el atraso si la planta sale peor de lo previsto.

**Reglas para no llegar a la planta peor.** `A980_ZF` usa la misma planta que la base y tiene casi las
mismas averías al año. Lo que cambia es que cada una dura mucho más, así que lo que se controla es el
tiempo de reparación:

- **Reparación media de `2 h` como máximo y objetivo de `1 h`.** Lo que publican cinco plantas en sus
  expedientes del premio TPM (JIPM; páginas del PDF) va de menos de `1 h` a más de `11 h`, y las
  cinco se fijan un objetivo menor de `2 h`: [Sigma Electric](https://jipmglobal.com/tpm/wp-content/uploads/7d91004b6fff1ccfe845364098e9ed9f-33.pdf)
  (p. 17: de `64` a `46 min`, objetivo `40 min`),
  [Advik](https://jipmglobal.com/tpm/wp-content/uploads/aa1cb2b648695af02dba9e5d69d5e299-1.pdf)
  (p. 9: de `1,3` a `1,07 h`, objetivo `1 h`),
  [Kalyani Technoforge](https://jipmglobal.com/tpm/wp-content/uploads/7d91004b6fff1ccfe845364098e9ed9f-26.pdf)
  (p. 15: de `2,21` a `1,7 h`, objetivo `1,6 h`),
  [Komatsu Undercarriage](https://jipmglobal.com/tpm/wp-content/uploads/7d91004b6fff1ccfe845364098e9ed9f-45.pdf)
  (p. 8: de `2,1` a `3,3 h`, objetivo `1,6 h`) y
  [RSB Transmissions](https://jipmglobal.com/tpm/wp-content/uploads/7d91004b6fff1ccfe845364098e9ed9f-31.pdf)
  (p. 9: de `11,59` a `11,25 h`, objetivo `1,89 h`). Dos de las cinco no lo cumplen, así que no se
  da por hecho. No se ha encontrado un pliego de compra que lo exija.
- **Cambiar el conjunto averiado y repararlo fuera de la línea**, con repuestos en planta. La media no
  cubre cada avería: un cambio de husillo puede llevar
  [`24 h` desde el diagnóstico](https://uk.dmgmori.com/service-and-training/customer-service/spindle-service)
  y a un fabricante de automoción le costaba más de `31 h` hasta que lo bajó a
  [menos de `10 h`](https://gearsolutions.com/features/five-ways-to-extend-cnc-spindle-life-for-gear-manufacturing).
  Esas se cubren con los respaldos y con los [límites de avería larga](#averías-largas-en-op-20-y-tap-03).
- **Revisión mensual y plan escalonado hasta el `98 %` contractual.** Se mira la media de los tres
  últimos meses, como hace
  [ZF](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=203) (§1.5.3.2) con la
  disponibilidad de sus máquinas. Se analiza si la reparación media pasa de `1 h` y se actúa con un plan
  si pasa de `2 h` o si la disponibilidad baja del `99 %`. Se fija el siguiente plan escalonado para
  asegurar el plazo y la reserva semanal en todos los años hasta el mínimo contractual del `98,0 %`
  manteniendo reparaciones cortas con los conjuntos críticos en planta:
  1. *Régimen normal (`A_T ≥ 99,0 %`):* operación estándar (`A996_medidas` y `A990_medidas` en
     `averias-por-tipo.json#/escenarios`), sin sacar el preventivo del turno ni abrir fines de semana.
  2. *Escalón 1 (aviso trimestral `A_T < 99,0 %`):* [sacar el preventivo de máquinas fuera de turno](#averías-por-tipo)
     (`averias-por-tipo.json#/escenarios/A980_medidas_preventivo`, `cov4_vent`, y
     `traslado-vacios-alm-pt.json#/reposicion/sensibilidad_a980_medidas_preventivo`), manteniendo los cuatro mantenedores
     y los conjuntos críticos en planta. La comprobación dirigida sobre las semillas críticas con el
     cuadrante revisado sobre `20` semillas se guarda en
     [`comprobar_contingencias_98_y_op20.py`](../scripts/simulacion/comprobar_contingencias_98_y_op20.py)
     (`contingencias-98-y-op20.json#/punto_9_disponibilidad_98`).
  3. *Escalón 2 (disponibilidad próxima al suelo del `98,0 %` o atraso acumulado tras agosto que
     amenace la reserva semanal):* activar turnos de recuperación en sábado (dimensionados por
     **estimación de balance estático** en
     `contingencias-98-y-op20.json#/punto_9_disponibilidad_98/balance_estatico_registro_59_anos`, sin
     simular el calendario de sábados), en paralelo con el plan de acciones correctoras para recuperar
     disponibilidad por encima del `99 %`. Dos cortes de preformas en el peor momento al `98 %` siguen
     fuera de cobertura.
  Todas las campañas anuales y de respuesta almacenadas comparten la `huella_config` vigente tras la
  revisión del cuadrante sobre `20` semillas. Se mira también la avería más larga, que la media esconde.
  Los umbrales son propios: `IATF 16949` §8.5.1.5 pide objetivos de mantenimiento y un plan si no se
  cumplen, pero no da valores.

El [ensayo de la planta peor](../scripts/simulacion/ensayar_respaldos_planta_peor.py)
(`respaldos-planta-peor.json#/resumen`) mantiene la frecuencia de averías y cambia la duración media.
Se mantiene el objetivo de reparación media de `1 h`. La alternativa de `2 h` se
evalúa contra el turno de seguridad tras descontar la reserva semanal, además del
cumplimiento del cupo. Al acortar la reparación a frecuencia constante aumenta la
disponibilidad, de modo que esas variantes dejan de representar la planta al `98 %`.

El cuarto técnico se mantiene como seguro operativo de arranque (reducción de daño ante
degradación, sin asegurar el plazo al `98 %` con averías de `4 h`): el `99,6 %` es una hipótesis y
la planta arranca sin historial propio. Su coste anual está en
`costes-cierre-plazo-v300000.json#/puente_desde_base_307/pasos_puente/4_refuerzo_mantenimiento_cov4`.
Se revisa con un año de datos medidos de `A_T` y `MTTR`: si la disponibilidad y la espera se
mantienen cerca de la base, puede pasar a tres.
El [año con cobertura continua](#corte-anual-con-cupos-exactos) mantiene
los cuatro mantenedores por turno y ejecuta el preventivo previsto.

#### Cola de `CUL-02` y ocupación del personal directo

Se mantienen estos límites físicos, sin detraer de `CUL` la cobertura de `CUL-03`:

| Buffer acotado | Plazas (pz) | Espacio |
|---|---:|---|
| Entrada de `CUL-01-BRUTO` | `16` | Un soporte de dos piezas por máquina, en su banda frontal |
| Salida de `CUL-01-CIERRES` | `36` | Un soporte de dos piezas por máquina, en su banda frontal |
| Cola de `CUL-02` | `4` | Una cuna en el bloque de `WIP-CUL-1` |
| Salida de `CUL-02` | `8` | Dos cunas en el bloque de `WIP-CUL-1` |

Son los mismos soportes que ya usan los demás extremos de `CUL-01`. Las tres
cunas nuevas caben con las de `WIP-CUL-1` en su bloque, contiguo a `CUL-02`, a razón
de `1,2 m²` por [cuna](distribucion-planta.md#circuito-de-portapiezas-de-cul-01).

El espacio conjunto en `ALM-ENT` para la configuración adoptada (tras el traslado de vacíos a
`ALM-PT`) lo comprueba el
[balance dinámico de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
(`traslado-vacios-alm-pt.json#/reposicion`, `reposicion-consumo-real.json#/cola_max_bastidores` y
`reposicion-colas-criticas.json#/cola_max_bastidores`, que incluye la semilla de mayor cola
simultánea en `ALM-ENT`), y no el sobrante estático previo (`cabe_culata_alm_ent`). El inventario
de ciclo de culata está en `plazo-cobertura-continua.json#/reserva_culata`.

La ocupación de cada caso sin bajas figura en `/ocupacion`. Con cobertura
continua la pausa no detrae horas de puesto. `Manual` sigue incluyendo los
reglajes automáticos modelados como manuales. El puesto abierto incluye las
horas finales tras liberar el cupo. Las esperas de sincronización no
equivalen a personal retirable.

#### Hipótesis y alcance de la evidencia

- Tres semillas y dos repartos son una sensibilidad, no una acreditación
  (véase la [decisión sobre la campaña](#decisión-sobre-una-campaña-de-fiabilidad)).
- La reparación lognormal, el tiempo entre averías exponencial y `CV = 0,05` son hipótesis comunes
  a las 79 máquinas, salvo en los escenarios de [averías por tipo](#averías-por-tipo).
- El tiempo entre averías no depende del preventivo, así que el modelo no sirve para elegir la
  periodicidad ni el contenido del plan. No hay datos de planta para la forma `β` de una ley de
  desgaste ni para la eficacia de cada intervención, y los publicados no se pueden trasladar: en la
  tabla 2 de [Mahajan, Gargama y Sonawane (2024)](https://doi.org/10.21203/rs.3.rs-4928099/v1), 9 de
  las 14 máquinas ajustan `β < 1` (ocho Weibull y un NHPP), y con esa forma rejuvenecer la máquina
  aumentaría su tasa de averías. Además, `planta.py` trocea las horas de máquina en turno en
  bloques de duración parecida y lo que se hace fuera de turno no genera eventos en el motor: una
  mejora aplicada a cada bloque haría depender las averías de ese troceado.
- *Ampliación opcional, no ejecutada.* Para acotar cuánto puede empeorar la tasa de averías basta
  la banda de `A_T` en la que cambia de signo el margen de la semilla crítica
  (`fiabilidad-plazo-cobertura-continua.json#/bloque_c_robustez_y_equilibrio/valores_equilibrio_semilla_critica/A_T`),
  que mantiene fija la reparación media y da aparte el corte neto de la reserva semanal. Es una
  sensibilidad local de esa semilla, con tasa de avería independiente de la edad del equipo. Si con datos de planta se
  estudiaran políticas de preventivo, el mínimo sería una ley Weibull (`β ≥ 1`, que con `β = 1` es
  la exponencial actual) sobre horas ocupadas, con edad virtual por máquina, reparación mínima tras
  avería y restauración proporcional en cada preventivo (Kijima II o ARA∞), sin volver a sortear la
  avería pendiente. La restauración dependería de la duración `d` de cada intervención
  (`v⁺ = e^(−k·d) · v⁻`), también fuera de turno, para que cuenten las horas y no el número de
  bloques. Con `β` y `k` estimados de los datos, la escala Weibull se calibraría una sola vez por
  recurso para dar los fallos esperados con el plan nominal y quedaría fija al comparar
  alternativas, de modo que `A_T` pasaría a ser una salida.
- Las averías extremas de 24 y 48 h en `OP-20` y `TAP-03` se
  [ensayan aparte](#averías-largas-en-op-20-y-tap-03) solo sobre la base (`A996_base`).
- `η` es común a las tres familias, sin rechazo por puerta. Con una tasa de retrabajo
  mayor del `2 %` supuesto el sesgo sería favorable al plazo. Las
  preformas están siempre disponibles, lo que exige cumplir las
  [condiciones de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta).
- Los casos con bajas usan las bajas netas de cada turno del
  [cuadrante](dimensionado-plantilla.md#cuadrante-anual-por-rol) con reservas
  para el 7,71 % de absentismo. Se descuentan las bajas de producción por
  grupo o zona y las de mantenimiento por especialidad. Las intervenciones
  iniciadas se terminan y la siguiente asignación depende de los presentes.
  El calendario de bajas se reanuda al abrir tras agosto. El laboratorio, la manutención y la
  coordinación trabajan sin pausas ni bajas: sus ausencias se valoran en el cuadrante, fuera del
  caudal simulado, y es una limitación.
- El laboratorio con incidencias y las interrupciones de suministro se mantienen como
  sensibilidades.

Para comprobar el circuito completo se ejecuta
`scripts/uv.ps1 run --locked python scripts/simulacion/validar_plazo_cobertura_continua.py --nivel0`.
Se omite `--nivel0` solo para recalcular el año. El balance de posiciones
de `/reserva_culata` se obtiene de los picos guardados y de la cadencia,
sin volver a simular.
