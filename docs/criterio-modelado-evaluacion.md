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
[contraste simétrico `I-45` y `U-45`](#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)),
permaneciendo pendientes su integración en la campaña estocástica y el diseño
de detalle de contenedores y tráfico en pasillo. Las alternativas de layout se compararán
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
La cobertura operativa por turno se ha ensayado por separado. Queda por
comprobarla con el [piloto integrado por ventanas](#piloto-integrado-por-ventanas-y-capacidad-anual).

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

La siguiente comprobación de `U-45-COM` usa ventanas de varios turnos y un
ensayo de parada y rearranque. Parte de la
[dotación operativa de 78 directos](dimensionado-plantilla.md#cobertura-real-por-turno-sobre-u-45-comercial)
y usa los grupos de centros de culata dedicados (`8+19+18`). Integra el
relevo como evento, las pausas, los desplazamientos, las averías con atención
de mantenimiento, la manutención con plazas finitas y la cola del laboratorio
`SUP-03`. Comprobar el balance de piezas, el caudal por familia frente a
`53,805 pz/h`, las colas, el material en curso y la recuperación del atraso.
Ampliar la ventana si hace falta distinguir el transitorio de una deriva
sostenida o si una mayor precisión puede cambiar la decisión.

La capacidad anual se estima a partir del caudal sostenido y el calendario de
`5.640 h/año`, con los efectos de cierres y rearranques calculados por separado.
El calendario anual se aplica mediante un cálculo agregado y el DES se limita
a las ventanas de contraste. El caudal y la capacidad obtenidos quedan
condicionados por los supuestos de operación, el estado del material en curso
y la estabilidad observada.
