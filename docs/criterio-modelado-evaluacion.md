# Criterio de modelado y evaluación

El usuario confirma este criterio como orientación del diseño de la planta.
La [definición del emplazamiento](definicion-emplazamiento.md) recoge el estado de
la comparación. Los [ensayos de simulación](#simulación-averías-y-buffers)
delimitan qué puede evaluarse con cada variante del modelo. El
[contraste de continuidad de las tres familias](#contraste-de-continuidad-de-las-tres-familias)
da la referencia para el [contraste con flota y plazas finitas](#capacidad-de-manutención-y-esperas-en-i-50).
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
interno vinculado al layout ya está modelado y evaluado de forma determinista
para `I-45` y `U-45` comerciales en este mismo documento
([manutención y esperas históricas en `I`](#capacidad-de-manutención-y-esperas-en-i-50) y
[contraste simétrico `I-45` y `U-45`](#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)).
El [piloto por ventanas](#piloto-integrado-por-ventanas-y-capacidad-anual)
integra la manutención de `U-45` en el modelo estocástico. Queda pendiente el
diseño de detalle de contenedores y tráfico en pasillo. Las alternativas de layout se compararán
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

La campaña de sensibilidad usa 540 entradas por familia, arranque en vacío y
vaciado, parque agregado y reloj efectivo. Ensaya ciclos lognormales con
`CV = 0,10` y `0,30` y un fallo explícito en culata. Mantiene fija la preparación
y representa el transporte entre estaciones como instantáneo. El
[contraste de personal](dimensionado-plantilla.md#contraste-estocástico-de-perfiles-candidatos)
usa la misma ventana y semilla.

En el ensayo, el aumento del CV elevó las estancias y el paro dejó déficit
final nulo. La recuperación por salidas regularmente espaciadas solo se
detectó en culata, porque tapa y cigüeñal liberan cestas. Los escenarios sirven
para sensibilidad. Para calibrar la dispersión hacen falta observaciones
comparables de corte, atención manual, lotes y operaciones condicionales;
los rangos de ingeniería y las tasas de recuento de Poisson no la determinan.

Reproducción con `scripts/uv.ps1 run --locked python -m simulacion_estocastica.campana`.
La [implementación](../scripts/simulacion_estocastica/campana.py) enumera los
escenarios y las métricas.

### Contraste Monte Carlo sobre reloj nominal con `LeyFallo` operativa

El modelo avanza el reloj de fallo solo durante la ocupación de la máquina
y reanuda la fase tras la reparación. La exposición se define por recurso.
Los puestos manuales conservan `f = 0,85`. El takt de entradas es
`66,908104 s`, con disponibilidad técnica y OEE diagnóstico tratados aparte.
Las hipótesis de disponibilidad están en
`data/fabricacion/fuentes/metricas-disponibilidad-proceso.json`.

El [contraste de disponibilidad](../scripts/contrastar_disponibilidad_estocastica.py)
compara 540 entradas por familia sobre el parque comercial y sus sensibilidades.
Para `U-45-COM`, el plazo de referencia se cumplió en 10 de 12 réplicas a
`A_T = 99,6 %`, 9 de 12 a `98,0 %` y ninguna a `95,0 %`. En el ensayo puntual
de 45 min de `OP-20`, el buffer alcanzó 41 de sus 48 piezas. La decisión de
parque se desarrolla en [distribución](distribucion-planta.md#parque-de-partida-para-el-inventario-comercial).

Consulta comparativas, réplicas y paradas en
`data/fabricacion/resultados/contraste-disponibilidad-estocastica.json`, con
`/ensayos_parada_puntual` para este último caso.

### Campaña larga continua de 18.000 entradas por familia en `U-45-COM`

El [productor](../scripts/contrastar_disponibilidad_estocastica.py) usa
`--modo largo` para simular dos ciclos de preparación de 9.000 entradas por
familia con un solo arranque. Conserva colas y estados y mide el segundo ciclo
antes del vaciado. Usa el reloj nominal y tres mantenedores.

- `R0` reproduce el determinista. A `99,6 %` y `98,0 %` el segundo ciclo
  llega a régimen estable, cerca de `53,8 pz/h` por familia.
- A `95,0 %` aparecen deriva, cola de mantenimiento y un caudal de unas
  `46 pz/h`. La campaña describe un horizonte finito con tres mantenedores.
- Con hasta 24 réplicas, el caso base alcanza la meta de semiamplitud del
  IC95 del 5 % para los diez indicadores principales. A `98,0 %` la cumplen
  los caudales, pero quedan por encima algunos indicadores de estancia,
  incluida la media de tapa y los P95.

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
esa campaña de referencia. El contraste de continuidad usa recorridos internos
del modelo para examinar el efecto del tiempo de viaje.

Antes de usar réplicas estocásticas para decidir, el modelo deberá superar casos
deterministas y extremos que comprueben balance de materiales, precedencias,
unidades, ausencia de fallos, buffers nulo y amplio, fallo crítico y capacidad
insuficiente. Las series temporales y trazas de ocupación, estados, producción y
recuperación apoyarán esa verificación; una animación espacial será opcional.

## Contraste de continuidad de las tres familias

El [ensayo](../scripts/contrastar_continuidad_fabricacion.py) aplica el parque
de 116 puestos y el perfil `dedicado_86` con traslados fijos del encaje `I-45`.
Usa 9.000 entradas por familia y mide `[1.080, 9.000)`. Compara el nominal con
y sin viajes y la pérdida de una unidad en `CUL-04`, `TAP-03` u `OP-20`
durante `2.684,874 s`.

Las tres rutas alcanzan saldo cero frente al nominal en la ventana. En este
ensayo, `OP-20` tarda más en absorber el atraso. Los viajes representan
tiempo de ida, calculado a `1,5 m/s`, y el modelo conserva los lotes de
proceso. La flota, los retornos, el bloqueo por plazas y el tiempo de
enfriamiento se tratan en los contrastes posteriores.

Los resultados completos están en
`data/fabricacion/resultados/contraste-continuidad-fabricacion.json`.
Usa `--comprobar` para verificar el balance y las asignaciones en cada evento.

## Capacidad de manutención y esperas en I-50

El [ensayo histórico](../scripts/contrastar_manutencion_fabricacion.py)
compara flota y plazas finitas con el parque `I-50` y reloj efectivo.
Separa bloqueo de máquina, espera por hueco y espera por medio.
El resultado está en
`data/fabricacion/resultados/contraste-manutencion-fabricacion.json`.

### Caudal, bloqueo y recuperación

El caso base `3+4+1` de aluminio, acero y térmico cierra con saldo cero en
las tres rutas. El nominal no presenta bloqueo. Una parada de lavado llena
la espera de tapa, y una parada de torno llena `WIP-CIG-1` y propaga el atraso
hasta almacén. `OP-20` es la recuperación más lenta de ese contraste.

### Dotación y reservas que pasan a comprobación de encaje

En el antecedente, un cuarto par de acero elimina el déficit residual del
torno que quedaba con tres. La comparación comercial posterior recalcula
la dotación con otro parque y reloj nominal.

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
Queda por comprobar el enfriamiento y el acceso con la cesta ofertada.

## Contraste simétrico de continuidad y manutención en `I-45` y `U-45` comerciales

El [contraste](../scripts/contrastar_manutencion_comercial_iu.py) compara ambos
grafos con el mismo parque, takt nominal, perfil `dedicado_86` y unidades de
transferencia de 4, 12 o 36 piezas. Cada misión toma 15 s de recogida y otros
15 s de depósito, con ida cargada y retorno a `1,5 m/s`. El destino se reserva
antes de ocupar el medio.

- Ambos layouts operan sin bloqueo nominal con 13 pares totales en base
  o 12 en mínima, incluidos los seis locales de culata.
- `U-45` usa `3+3+1` pares de línea en base. Las cuatro plazas de `WIP-CIG-1`
  acotan el atraso ante el paro de `OP-20`. Tres cestas en `WIP-CIG-2B`
  eliminan la espera por destino en `G-07` que aparece con dos.
- Las cinco paradas se ensayan por separado. Siguen pendientes el conflicto
  dinámico entre vehículos, el circuito de portapiezas y la integración de
  relevos y auxiliares.

Flotas, cargas, buffers y paradas por alternativa en
`data/fabricacion/resultados/contraste-manutencion-comercial-iu.json#/layouts`.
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

## Decisiones todavía pendientes

Con los resultados de geometría comercial y manutención queda consolidada
**`U-45` comercial (`193,0 × 125,2 m`, `116` puestos base + `OP-95` +
`OP-20-RES`, `13` pares totales de manutención en `base`)** como
[configuración interior de referencia](distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)
para la fase siguiente de detalle conforme a `VDI 5200 Blatt 1`. Tanto
`U-45-COM` como el antecedente comparado `I-45-COM` (`204,6 × 116,2 m`) quedan
recalculados sobre el mismo parque y reloj nominal (`66,908104 s/entrada`).
Siguen pendientes la compatibilidad de las fuentes de mercado con la demanda del
caso genérico y sus condiciones de uso. La demanda de referencia y las rutas de
estudio están en la [definición del emplazamiento](definicion-emplazamiento.md)
y en las [rutas de fabricación](rutas-fabricacion.md). La campaña larga continua
de `18.000` entradas por familia sobre `U-45-COM` cierra la verificación en dos
ciclos de preparación (`contraste-disponibilidad-estocastica-largo.json` y
`contraste-personal-estocastico-largo.json`, conservando las corridas de `540`
entradas como antecedente identificado), dejando explícitas las cotas de
precisión en `A980_ZF` y la deriva de horizonte finito de `A950_estres` con `3`
mantenedores (cuya sensibilidad con más mantenedores queda reservada para otro
contraste). El montaje y ensayo del motor, la validación industrial y la
calibración en taller quedan fuera del estudio. Siguen abiertos los umbrales de
decisión industrial y la función económica.

### Piloto integrado por ventanas y capacidad anual

El [piloto](../scripts/piloto_integrado_u45.py) admite una pieza de cada
familia cada `66,908104 s` (`53,805 pz/h` por familia). Cuenta las salidas
liberadas, el material en curso y las retenciones por auditoría. Comprueba el
balance por familia en cada corte y concilia el vaciado, incluidos los
medios y las plazas de manutención. El vaciado queda fuera de la medida de
caudal sostenido y de la recuperación tras avería.

- **Producción y personal.** Rutas comerciales con `TAP-01` E1, culata
  `8+19+18` y [78 directos](dimensionado-plantilla.md#cobertura-real-por-turno-sobre-u-45-comercial)
  (`8` en recepción de aluminio, `40` en culata, `13` en tapa y `17` en
  cigüeñal, incluida su recepción). En cada turno de `8 h` se programan
  ocho oleadas de pausa de `20 min`. La persona debe poder llegar y concluir
  la fase manual antes de su pausa. En el solape de relevo de `10 min` se
  transfiere la posición de trabajo al equipo entrante. Las fases iniciadas
  conservan su atención hasta el fin de fase. Los `78` puestos se mantienen
  durante el relevo y los indirectos tienen cobertura continua.
- **Manutención.** Flota comercial `3 Al + 3 Fe + 1 térmico`, lotes, retornos
  y plazas finitas del contraste comercial. Los dos enlaces `ESP-CUL`
  agregan una cuna de cuatro piezas por viaje, un par por enlace y tres
  plazas en cada extremo. Usan los tiempos de ida y vuelta del reparto
  local. Los cuatro servicios dentro de bahía, el stock de cunas vacías y
  los conflictos dinámicos de tráfico precisan comprobación aparte.
- **Averías.** Parada puntual de `OP-20` a la hora `32`, con `45 min` de
  reparación más el desplazamiento de mantenimiento del caso comercial.
  Las sensibilidades `A996_base` y `A980_ZF` conservan las leyes de la
  campaña larga, el `CV = 0,05` y tres mantenedores polivalentes con cola
  común. La máquina reanuda la fase que se interrumpió. El desplazamiento
  de ida y vuelta consume tiempo de correctivo. La capacidad específica
  por especialidad y el preventivo quedan fuera del piloto.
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

**Balance nominal y estabilidad.** La ventana de `9.000` entradas por
familia dura `167,27 h` e incluye `20` relevos. Al cerrarla hay `8.740`,
`8.970` y `8.784` salidas de culata, tapa y cigüeñal, más `260`, `30` y
`216` piezas en curso. Tras el vaciado se liberan las `9.000` piezas de cada
familia y quedan vacíos los recintos modelados.

| Familia | Caudal 16–88 h (pz/h) | Caudal 88–160 h (pz/h) | WIP a 16, 88 y 160 h (pz) | WIP máximo (pz) |
| --- | ---: | ---: | ---: | ---: |
| Culata | 52,931 | 53,000 | 121 → 184 → 242 | 276 |
| Tapa | 53,736 | 53,875 | 30 → 35 → 30 | 81 |
| Cigüeñal | 53,778 | 53,778 | 213 → 215 → 217 | 279 |

La culata queda por debajo de `53,805 pz/h` en las dos mitades y su cola
antes de `CUL-03` pasa de `18` a `90` y `146` piezas en los mismos cortes.
Llega a `161` en una cola cuya capacidad física no está fijada en el modelo.
Tapa y cigüeñal oscilan cerca de la cadencia, con salidas por lotes y sin
una acumulación nominal comparable. `WIP-CIG-2B` alcanza `108/108` piezas
y `ESP-CUL-A-IN` reserva `12/12`, con `10` piezas presentes como máximo.
`SUP-03` llega a `11` muestras en espera (`7` para CMM) y a `51`, `51` y
`48` piezas retenidas por familia en sus respectivos picos. Son ocupaciones
del modelo, pendientes de conciliar con las plazas físicas de retención.

**Parada puntual.** `OP-20` se reincorpora a las `32,805 h`, tras `48,30 min`
incluido el viaje. `WIP-CIG-1` llega a `44/48` frente a `24/48` nominales
reservadas y el WIP de cigüeñal alcanza `285` piezas. El atraso máximo
frente al nominal es de `48` cigüeñales. Las diferencias entre salidas
por lotes reaparecen. La banda de hasta cuatro piezas de atraso se mantiene
desde unas `133 h` después de la reparación hasta el corte previo al
vaciado. En ese corte, el escenario con avería ha liberado dos cigüeñales
más que el nominal.

**Averías aleatorias.** Cuatro réplicas por caso con semilla `20261130` y
`9.000` entradas por familia. Todas cierran el balance y liberan las `9.000`
piezas tras el vaciado. Los intervalos t al `95 %` se calculan sobre el
caudal medio de cada réplica entre las horas `16` y `160`.

| Caso | Culata (pz/h) | Tapa (pz/h) | Cigüeñal (pz/h) |
| --- | ---: | ---: | ---: |
| `A996_base` | 52,938 [52,794–53,081] | 53,828 [53,763–53,893] | 53,830 [53,746–53,913] |
| `A980_ZF` | 52,484 [51,929–53,040] | 53,774 [53,643–53,905] | 53,813 [53,565–54,060] |

El WIP de culata aumenta en las dos mitades de todas las réplicas y la
cola de `CUL-03` alcanza `178` piezas en base y `304` a `98 %`. Los
intervalos de culata quedan por debajo de la cadencia objetivo y los de
tapa y cigüeñal la incluyen. En `A980_ZF`, el WIP de cigüeñal llega a `454`
piezas, `WIP-CIG-1` reserva `48/48`, la cola de mantenimiento llega a siete
unidades y la del laboratorio a `13` muestras. La dispersión de cigüeñal
en ese caso limita la precisión sobre su margen. La deriva de culata ya
descarta la cadencia conjunta solicitada dentro de estas hipótesis.

**Cierre y rearranque.** El ensayo termina las entradas `4,08 h` antes del
fin del vaciado nominal, reserva las `504 h` civiles del cierre base de agosto
y vuelve a arrancar vacío con la misma dotación y preformas disponibles.
Las primeras salidas llegan a las `1,88`, `1,01` y `4,98 h` de la reapertura.
En sus primeras `24 h` se liberan `1.174`, `1.260` y `1.035` piezas. El saldo
del vaciado más esa ventana queda `77`, `221` y `260` piezas por debajo de
una operación continua al takt durante esas horas activas. Las `5.640 h/año`
ya descuentan el cierre base. El saldo de transición se calcula con las
horas activas de vaciado y rearranque.

El nominal sin personal dedicado a lavado deja sin acreditar la capacidad
anual conjunta. Como
referencia, mantener el caudal medio medido de culata (`52,965 pz/h`) durante
todas las horas del calendario daría unas `298.724` salidas, incluso antes
del rearranque y de descontar rechazos. Es una extrapolación de la ventana
con atraso creciente. El [ajuste de lavado](#ajuste-de-operación-de-cul-03)
contrasta la asignación de personal. El programa anual sigue siendo la
hipótesis de `303.461` entradas, con su rendimiento, el cierre de agosto y
el saldo de rearranque.

Para reproducir los cortes, colas y máximos, ejecutar
`bash scripts/uv.sh run --locked python scripts/piloto_integrado_u45.py --piezas 9000 --replicas 4 --procesos 8`.
La salida del piloto se calcula desde las entradas del almacén y se emite
por consola.

### Ajuste de operación de CUL-03

Cuatro cámaras a `200 + 30 s` por entrada admiten unas `62,6 pz/h`. El hueco
respecto de `53,805 pz/h` no es falta de cámara. Se compararon `3.600`
entradas por familia en nominal, al takt de estudio y con la espera de lavado
abierta. El caudal de la tabla es la media entre las horas `16` y `64`.

| Ajuste ensayado | Caudal de culata (pz/h) | Pico antes de CUL-03 (pz) |
| --- | ---: | ---: |
| Cuatro lavadoras y 40 personas polivalentes de culata | 52,917 | 74 |
| Mismos medios y reglaje de 300 s manuales más 300 s automáticos | 53,333 | 57 |
| Cuatro lavadoras, con dos de las 40 personas dedicadas a lavado | 53,896 | 26 |
| Quinta lavadora y 40 personas polivalentes | 53,750 | 6 |

El candidato conserva cuatro lavadoras, el reglaje de `600 s` entero como
reserva manual y los `78` puestos. Pasa dos personas del grupo de culata a
carga, descarga y reglaje. En esta ventana el WIP de culata pasa de `101` a
`99` y `97`. Partir el reglaje deja la cola en `57` piezas. La quinta cámara
deja el caudal en `53,750 pz/h` y el WIP termina en `104`. Ninguna de las dos
entra en este paso. La plantilla y el aparcamiento no cambian.

La ventana de `3.600` solo elige el candidato. El cierre es una trayectoria
nominal de dos ciclos de `9.000` entradas por familia, con un solo arranque,
cuatro lavadoras, la dotación `38+2` y el takt de estudio. El segundo ciclo
empieza a las `167,27 h`. Sus cortes de turno análogos a las horas `16`, `88`
y `160` caen en `184`, `256` y `328 h`.

| Familia | Caudal 184–256 h (pz/h) | Caudal 256–328 h (pz/h) | WIP a 184, 256 y 328 h (pz) |
| --- | ---: | ---: | ---: |
| Culata | 53,875 | 53,819 | 101 → 96 → 95 |
| Tapa | 53,736 | 53,875 | 30 → 35 → 30 |
| Cigüeñal | 53,833 | 53,778 | 217 → 215 → 217 |

En esos tres cortes la cola anterior a `CUL-03` tiene `0`, `5` y `6` piezas.
Dentro del segundo ciclo, en los cortes de turno, queda entre `0` y `8`. El
máximo de toda la trayectoria es de `26` piezas, frente a `161` con las `40`
personas polivalentes. Entre las horas `184` y `328` el WIP de culata baja de
`101` a `95` (pendiente OLS `+0,006 pz/h`; `+0,005 pz/h` en tapa y `+0,023 pz/h`
en cigüeñal), y el bloque `estabilidad` del piloto queda alineado a esos mismos
cortes (`184 / 256 / 328 h`). En el corte de `9.000` entradas hay `100` culatas en curso y,
al completar las `18.000`, `106`. Tapa y cigüeñal siguen el mismo orden que
en el piloto de una semana. En los cortes de turno, la cola de las dos
personas de lavado queda en cero salvo apuntes de `1` y `2` peticiones. No aparece
otra deriva en `CUL-02` ni en `CUL-04`: sus picos son `16` y `10` piezas.

La trayectoria conserva la caja de cribado. Para reproducir el nominal, ejecutar
`bash scripts/uv.sh run --locked python scripts/piloto_integrado_u45.py --lavado dedicado --piezas 18000 --nominal`.

#### Averías con lavado dedicado

El contraste mantiene las cuatro cámaras, la dotación `38+2` de culata y las
plazas del piloto. Compara `9.000` entradas por familia con la misma cadencia
de `53,805 pz/h`. Las dos mitades (`16–88 h` y `88–160 h`) excluyen el llenado
inicial y el vaciado. La variación del material en curso (WIP) se concilia
con las entradas y liberaciones en cada corte. Los escenarios con averías
incluyen dispersión del ciclo (`CV = 0,05`) y tres mantenedores polivalentes.
En esta variante del piloto, `--lavado base` y `--lavado dedicado` comparten
semilla global pero **no** comparten números aleatorios por familia ni por
recurso (al alterarse el orden de eventos de lavado se desincronizan los flujos
aleatorios compartidos).

En nominal, el WIP pasa de `101 → 95 → 95` culatas, `30 → 35 → 30`
tapas y `213 → 215 → 217` cigüeñales. Los máximos entre eventos son
`153`, `85` y `279` piezas, respectivamente. La producción alterna salidas
individuales y por lotes, por lo que se separa el caudal de régimen en la
ventana completa (`16–160 h`, acompañado de la pendiente OLS del WIP sobre los
cortes de turno) de la pérdida de transición de cierre y rearranque.

Cada escenario usa cuatro réplicas con semilla `20261130`. El intervalo t
al `95 %` corresponde a las medias por réplica en `16–160 h`.

| Caso | Familia | Caudal de régimen [IC t] (pz/h) | Pendiente OLS WIP [IC t] (pz/h) | WIP máximo (pz) |
| --- | --- | ---: | ---: | ---: |
| `A996_base` | Culata | 53,813 [53,753–53,872] | −0,008 [−0,029 a +0,012] | 163 |
| `A996_base` | Tapa | 53,821 [53,771–53,871] | +0,001 [−0,029 a +0,031] | 145 |
| `A996_base` | Cigüeñal | 53,757 [53,735–53,779] | −0,022 [−0,083 a +0,039] | 290 |
| `A980_ZF` | Culata | 53,740 [53,365–54,114] | +0,132 [−0,217 a +0,482] | 251 |
| `A980_ZF` | Tapa | 53,863 [53,802–53,924] | −0,016 [−0,138 a +0,105] | 182 |
| `A980_ZF` | Cigüeñal | 53,601 [53,154–54,047] | +0,170 [−0,064 a +0,403] | 407 |

El lavado dedicado acerca culata a la cadencia en `A996_base`. Aunque el caudal
de cigüeñal en la ventana fija `16–160 h` queda en `53,757 pz/h`, su pendiente
OLS de WIP es ligeramente negativa (`−0,022 pz/h`, con `0` dentro del IC95) y
la segunda mitad alcanza `53,813 pz/h`: la diferencia respecto a `53,805 pz/h`
responde a la fase de los lotes en los extremos de la ventana y **no** a que el
cigüeñal limite el escenario `A996_base`. Por el mismo motivo no se extrapola
ese caudal semanal de una ventana no conmensurable al año completo. En
`A980_ZF`, culata y cigüeñal presentan mayor dispersión y pendientes medias
positivas con intervalos amplios que incluyen el cero. La cola previa a
`CUL-03` llega a `110` piezas (`33` en `A996_base`) y la de mantenimiento a
cinco unidades (una en base). Todos los balances cierran con `9.000` salidas
por familia tras el vaciado.

#### Recuperación de paradas aisladas

Se para por separado una de las lavadoras de `CUL-03`, la de `TAP-03` y un
torno de `OP-20` a la hora `32`. La reparación de estudio dura `45 min`,
más `3,30 min` de desplazamiento. Se compara cada parada con el nominal
de lavado dedicado hasta el fin de las llegadas, antes del vaciado. Las
horas de la tabla se cuentan desde el fin de la reparación. La absorción mide
el primer retorno sostenido (ventana consecutiva de `2 h`) a una banda de
`<= 4` piezas de desfase equivalente tras el pico, tanto sobre la salida de
proceso (antes de la retención de `SUP-03`) como sobre la salida liberada en
cortes alineados al lote de liberación (`20` piezas en culata y cigüeñal, `4`
en tapa), exigiendo además saldo final `<= 4` piezas al corte de llegadas.

| Parada | Atraso máximo en su familia (pz) | Primer retorno del ritmo (h) | Absorción en proceso (h) | Absorción en liberación por lote (h) | Saldo final proceso / liberado (pz) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `CUL-03` | 20 | 3,20 | 8,62 | 9,45 | 0 / 0 |
| `TAP-03` | 48 | 0,54 | 2,99 | 2,99 | −1 / −1 |
| `OP-20` | 44 | 2,23 | 12,21 | 12,24 | −2 / −2 |

El retorno del ritmo exige dos intervalos consecutivos sin empeorar el
atraso. Un saldo negativo indica más salidas que el nominal en el corte de
llegadas. Las tres paradas se absorben en proceso y en liberación por lote en
`3,0–12,2 h` (frente al artefacto previo de `132–133 h` causado por el desfase
discreto de lotes de auditoría al evaluar el último reingreso hasta el cierre).
Estos tiempos describen tres fallos aislados con el resto del sistema en nominal.

Para reproducir las dos paradas de lavado, ejecutar
`bash scripts/uv.sh run --locked python scripts/piloto_integrado_u45.py --lavado dedicado --piezas 9000 --procesos 2 --solo-paradas-lavado`.

#### Vaciado y rearranque con lavado dedicado

El vaciado operativo de planta requiere `3,79 h` desde la última entrada
programada, pero cada familia completa su propio vaciado en `1,67 h` (culata),
`0,54 h` (tapa) y `3,79 h` (cigüeñal). Tras las `504 h` civiles de cierre, el
piloto arranca vacío y con preformas disponibles. Las `5.640 h/año` productivas
ya descuentan agosto. La pérdida de transición por familia compara su vaciado
propio (`vaciado_desde_corte_h`) más las primeras `24 h` de reapertura con la
operación continua al takt durante esas horas activas.

| Familia | Vaciado propio (h) | Salidas durante el vaciado | Primera salida desde la apertura (h) | Salidas en las primeras 24 h | Pérdida bruta de transición (pz) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Culata | 1,67 | 100 | 1,88 | 1.194 | 87,4 |
| Tapa | 0,54 | 30 | 1,01 | 1.260 | 30,5 |
| Cigüeñal | 3,79 | 216 | 4,98 | 1.020 | 259,4 |

**Lectura de transición y calidad sobre el calendario nominal.** Separando la
pérdida de transición del caudal estocástico semanal (sin extrapolar una
ventana semanal a `302.929` brutas ni `532` pendientes) y aplicando una única
regla entera (`floor`) a brutas y buenas sobre las `5.640 h` al takt nominal:

| Familia | Brutas calendario menos transición (`floor`) | Buenas esperadas con `η` (`floor`) | Muestras destructivas anuales | Entregables esperadas con `η` | Brutas pendientes sobre reserva `303.461` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Culata | 303.373 | 300.520 | 0 | 300.520 | 88 |
| Tapa | 303.430 | 300.576 | 0 | 300.576 | 31 |
| Cigüeñal | 303.201 | 300.349 | 304 | 300.045 | 260 |

Conviene separar las dos referencias de calidad del
[modelo de rendimiento](rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas):
`η = 1 − 164/17.441 = 0,9906` es el rendimiento puntual usado para estimar
buenas esperadas, mientras que la cota unilateral `1 − p_U = 0,9891`
(`p_U = 0,01095`) es la que sustenta la reserva binomial de `303.461` entradas
por familia. En cigüeñal hay que dejar constancia además de las **`304` muestras
destructivas anuales** de metalografía (`OP-70`/`OP-80`, `1/1.000`), que se
descuentan de las entregables sin alterar `η` ni `303.461`. La pérdida nominal
de cierre y rearranque deja a las tres familias entre `31` y `260` piezas
brutas por debajo de `303.461`; este cálculo acota el efecto de transición, sin
incorporar aún disponibilidad anual adicional ni acreditar por sí solo la
probabilidad de cumplir `300.000` entregables.

Para reproducir los casos con averías y el rearranque, ejecutar
`bash scripts/uv.sh run --locked python scripts/piloto_integrado_u45.py --lavado dedicado --piezas 9000 --replicas 4 --procesos 8`.
