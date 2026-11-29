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

La campaña de sensibilidad al ciclo se reproduce con
[campana.py](../scripts/simulacion_estocastica/campana.py). Usa 540 entradas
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

<a id="revisión-metodológica-de-disponibilidad-vdi-3423-y-contraste-des"></a>

### Contraste Monte Carlo sobre reloj nominal con `LeyFallo` operativa

Para corregir la interpretación de `0,85` como disponibilidad de máquina sin
incurrir en doble descuento, [`MotorEstocastico`](../scripts/simulacion_estocastica/motor.py)
incorpora en [`LeyFallo`](../scripts/simulacion_estocastica/escenarios.py) el
**reloj operativo (`reloj="operativo"`, *busy-time*)** —la exposición a fallo
avanza solo mientras la unidad está `OCUPADA` y se congela en espera, bloqueo,
parada o reparación, conforme a Chwif, Banks y Vieira (2014) y Michaloski et al.
(2010, NIST), con política explícita `preempt-resume`— y leyes de fallo por
recurso (`leyes_por_recurso`, dejando sin avería mecánica CNC los **7 puestos
manuales/recepción/control** —incluida `metrologia_culata`— que conservan
`f = 0,85`).

El [contraste de disponibilidad estocástica](../scripts/contrastar_disponibilidad_estocastica.py)
ejecuta `12` réplicas Monte Carlo (`semilla = 20261116`, `CV = 0,05`, `3`
mantenedores) sobre el **takt nominal real de entradas (`66,908 s/entrada`**,
correspondiente a `303.461` entradas en `5.640 h`, sin aplicar `0,85` al reloj).
Además del antecedente `parque_base_F085` (`124`) frente al techo estático al
`99,6 %` (`parque_estatico_996`, `112`), valida el **parque comercial dedicado
`U45_COM` (`116` puestos base = `45 CUL-01` + `4 CUL-03` + `5 TAP-01 E1` +
`1 OP-20` + `3 OP-60/110` + `4 OP-90` + `2 OP-130` más `37` manuales)** frente
a `U50_historico` (`125`) y sensibilidades de recorte/refuerzo:

| Parque y escenario (`540` entradas/fam., reloj `66,908 s`) | Makespan medio / máx. (s) | Plazo $\le +5\,\%$ | Fallos medios | Cuello de botella (reloj) | Estancia media `CUL / TAP / CIG` (s) | `P95` `CIG` (s) |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `U45_COM` (116, aprobado) · `R0_nominal` | `44.060 / 44.060` | `1/1` | `0,0` | `centro_tapa` (`76,5 %`) | `4.250 / 1.126 / 8.685` | `10.392` |
| `U45_COM` (116, aprobado) · `A996_base` (`99,6 %`) | `44.929 / 50.046` | `10/12` | `3,8` | `centro_tapa` (`75,1 %`) | `4.281 / 1.129 / 8.819` | `10.788` |
| `U45_COM` (116, aprobado) · `A980_ZF` (`98,0 %`) | `45.618 / 50.375` | `9/12` | `16,8` | `centro_tapa` (`74,1 %`) | `4.349 / 1.492 / 9.559` | `12.311` |
| `U45_COM` (116, aprobado) · `A950_estres` (`95,0 %`) | `61.104 / 69.395` | `0/12` | `35,5` | `centro_tapa` (`56,0 %`) | `5.012 / 2.569 / 12.938` | `24.976` |
| `U50_historico` (125) · `A996_base` (`99,6 %`) | `44.094 / 44.369` | `12/12` | `4,1` | `metrologia_culata` (`68,9 %`) | `4.245 / 1.179 / 8.407` | `9.155` |
| `U44_COM_CULA_18` (115) · `A996_base` (`99,6 %`) | `44.195 / 45.219` | `12/12` | `3,9` | `CUL-01-A` (`77,1 %`) | `4.287 / 1.128 / 8.803` | `10.552` |
| `U42_compacto` (113) · `A996_base` (`99,6 %`) | `44.399 / 46.290` | `11/12` | `3,8` | `CUL-01-BRUTO` (`79,1 %`) | `4.320 / 1.135 / 8.745` | `10.367` |
| `parque_estatico_996` (112) · `A996_base` (`99,6 %`) | `46.446 / 47.896` | `12/12` | `4,1` | `equilibradora_OP130` (`76,4 %`) | `4.300 / 1.297 / 10.886` | `11.591` |

En paradas puntuales de `2.684,874 s` (`ensayos_parada_puntual`), `U45_COM`
absorbe completamente `CUL-01-A` (`+0,0 %`, `wip_max = 2` pz) y en `OP-20`
(`1` torno) absorbe `30 min` (`+0,002 %`, `WIP-CIG-1 = 26` pz) y `45 min`
(`+0,106 %`, `WIP-CIG-1 = 41 <= 48` pz con `4` bastidores), reservando además
la plaza `OP-20-RES`. Se adopta **`U-45-COM` (`116` puestos base + `OP-95` +
`OP-20-RES`)** como configuración comercial vigente, evaluando el parque por
DES de flujo y conservando OEE/eficiencia técnica ISO 22400-2 como KPI
diagnóstico en `data/fabricacion/resultados/contraste-disponibilidad-estocastica.json`
y las `20` fuentes en `data/fabricacion/fuentes/metricas-disponibilidad-proceso.json`.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_disponibilidad_estocastica.py
```

### Campaña larga continua de 18.000 entradas por familia en `U-45-COM`

Para superar los límites de la ventana corta de `540` entradas (que conservan [`campana.py`](../scripts/simulacion_estocastica/campana.py) y el antecedente `data/fabricacion/resultados/contraste-disponibilidad-estocastica.json`) sin duplicar turnos ni calendarios, se amplía el contraste de `U-45-COM` (`116` puestos base) a **18.000 entradas por familia** (`54.000` piezas totales, `334,54 h` o `13,94` jornadas de `24 h` al takt nominal `66,908104 s/entrada`, tres mantenedores y `LeyFallo` en reloj operativo `preempt-resume`). Arranca en vacío una sola vez por réplica, conserva colas, contadores de preparación (cerrando dos ciclos completos de `9.000` intervalos para lotes de `4`, `36`, `20`, `200` y `1.000`), estados y relojes de fallo, mide series de **100 bloques de 180 intervalos**, comprueba el llenado en el corte `1.080` de continuidad y deja vaciar la planta al término de las llegadas. Los cortes por tiempo se toman justo antes de procesar los eventos de cada instante nominal, imputando la fracción exacta de ciclo, bloqueo, reparación, espera de mantenimiento y fases de personal que cruza un límite.

En `R0_nominal`, la capa estocástica coincide exactamente con [`simulacion_determinista`](../scripts/simulacion_determinista/simulacion_determinista.py) (`1.212.293,67 s` = `336,75 h`, `0,0 s` de diferencia), termina las `18.000` piezas por familia con inventario nulo al vaciado, concilia el inventario en cada corte (`WIP = entradas - salidas`) y verifica el llenado en `1.080` (`1.018 / 1.064 / 956` salidas acumuladas y `62 / 16 / 124` de WIP en `CUL / TAP / CIG`). El resumen del segundo ciclo `[9.000, 18.000)` y del vaciado en `data/fabricacion/resultados/contraste-disponibilidad-estocastica-largo.json` es:

| Escenario (`U-45-COM`, `3` mant.) | Répl. (`piloto = 8`) | Caudal `[9k,18k)` `CUL/TAP/CIG` (pz/h) | Estancia cohorte media `CUL/TAP/CIG` (s) | `P95` cohorte `CUL/TAP/CIG` (s) | `A_T` realizada `TAP-01 / OP-20` (%) | Espera mant. `[9k,18k)` (h) | Vaciado (h) | Régimen `[9k,18k)` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `R0_nominal` (`100 %`) | `1` | `53,805 / 53,805 / 53,805` | `4.250,3 / 1.100,8 / 8.553,0` | `4.966,5 / 1.214,0 / 10.274,8` | `100,00 / 100,00` | `0,00` | `2,21` | `regimen_estable` |
| `A996_base` (`99,6 %`) | `24` | `53,809 / 53,806 / 53,828` | `4.290,1 / 1.132,6 / 8.677,7` | `5.130,5 / 1.510,9 / 10.441,7` | `99,60 / 99,75` | `0,01` | `2,26` | `regimen_estable` |
| `A980_ZF` (`98,0 %`) | `24` | `53,788 / 53,823 / 53,797` | `4.481,4 / 1.681,0 / 9.986,8` | `5.683,1 / 4.641,7 / 14.642,5` | `97,78 / 97,27` | `26,43` | `2,79` | `regimen_estable` |
| `A950_estres` (`95,0 %`) | `12` | `46,246 / 45,779 / 46,170` | `160.874,1 / 175.948,9 / 196.916,8` | `200.920,8 / 226.972,5 / 245.307,0` | `78,94 / 75,23` | `2.137,40` | `69,20` | `estres_horizonte_finito_con_deriva` |

Lecturas verificadas y límites de precisión y cómputo:

- **Estabilidad y deriva en `A950_estres`:** `R0_nominal`, `A996_base` y `A980_ZF` mantienen estabilidad en `[9.000, 18.000)` con cuello de reloj en `centro_tapa` (`93,04–93,07 %`), salvo en `A950_estres`, donde el fallo del `5 %` con `MTTR = 60 min` y `3` mantenedores satura la capacidad y la atención de mantenimiento (`997,9` fallos en `[0, 18.000)`, `14,08 -> 10,17` unidades en espera de mantenimiento entre los cortes `9.000` y `18.000`, `2.712 / 2.965 / 3.188` piezas retenidas en el corte `18.000`, caída de caudal a `~46 pz/h` y `2.137,40 h` de espera de mantenimiento en el segundo ciclo). Por esa deriva, `A950_estres` se conserva en `12` réplicas como escenario de estrés de horizonte finito acompañado de la serie media por `100` bloques.
- **Precisión (`IC95` marginal entre réplicas):** partiendo de `12` réplicas (piloto inicial de `8`) con objetivo de semiamplitud relativa `<= 5 %` y ampliación acotada a `24` réplicas en escenarios estables, **`A996_base` cumple `<= 5 %` en los 10 indicadores principales** (`max = 4,52 %` en `P95` de `TAP`; caudales `<= 0,06 %`). **`A980_ZF` cumple `<= 5 %` en todos los caudales (`0,05–0,14 %`), duración total (`0,10 %`) y estancias medias de `CUL` (`0,96 %`) y `CIG` (`3,05 %`)**, mientras la estancia media de `TAP` (`8,90 %`) y los percentiles `P95` (`5,21–22,69 %`) superan el `5 %` al cierre de `24` réplicas por la alta varianza relativa que provocan reparaciones exponenciales largas sobre una ruta corta (`1.100,8 s` nominales) con `centro_tapa` al `93,07 %`.
- **OEE diagnóstico y calidad de diseño:** en `oee_diagnostico_calidad_diseno`, la disponibilidad técnica realizada `VDI 3423` se multiplica explícitamente por la calidad de diseño (`η = 0,990597`, `CALIDAD_ETA`), sin volver a descontarla de los ciclos ni del takt.
- **Límites de eventos, fallos y cómputo:** con resumen en streaming antes de liberar cada réplica (`conservar_intervalos=False`), las corridas sin personal procesan como máximo `458.772` eventos (`~38,4–38,8 MB` de pico Python, `~8,5–12,0 s/réplica`) bajo el límite por defecto `LIMITE_EVENTOS_DEFECTO = 2.000.000` y `max_fallos_por_unidad = 100` (máximo observado `28` fallos/unidad en `A950_estres`, sin censura). Al activar fases de atención de personal en [contraste-personal-estocastico-largo](dimensionado-plantilla.md#contraste-continuo-de-18000-entradas-por-familia-en-u-45-com), los eventos alcanzan `2,25M–2,51M`, por lo que `MAX_EVENTOS` se amplía a `5.000.000` para peticiones explícitas manteniendo `2.000.000` como tope por defecto. La ejecución permanece en el motor Python (`heapq` + NumPy), sin portar a SimPy ni salabim.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_disponibilidad_estocastica.py --modo largo --procesos 4
```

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
esa campaña de referencia. El contraste de continuidad usa recorridos internos
del modelo para examinar el efecto del tiempo de viaje.

Antes de usar réplicas estocásticas para decidir, el modelo deberá superar casos
deterministas y extremos que comprueben balance de materiales, precedencias,
unidades, ausencia de fallos, buffers nulo y amplio, fallo crítico y capacidad
insuficiente. Las series temporales y trazas de ocupación, estados, producción y
recuperación apoyarán esa verificación; una animación espacial será opcional.

## Contraste de continuidad de las tres familias

El [ensayo de continuidad](../scripts/contrastar_continuidad_fabricacion.py)
compara desde recepción hasta control final de culata, tapa y cigüeñal, con
los **`45` centros dedicados de `CUL-01` (`8+19+18`)**, **`TAP-01 E1`** (`5`
centros), **`1` torno `OP-20`**, **`4` `CUL-03`**, **`3` `OP-60/110`** y el perfil
de atención **`dedicado_86`** al takt nominal **`66,908104 s/entrada`**. Los operarios del centro de culata atienden sus
tres grupos. El caso usa `I-45` como encaje de comparación para los recorridos.
La velocidad de estudio de `1,5 m/s` se toma del reparto local de culata.
Dividir cada distancia por esa velocidad da el tiempo de ida que se aplica
a cada pieza. Los enlaces interiores de `CUL-01` incluyen los tramos medios
entre máquinas y esperas y las idas entre esperas del contraste publicado.
El motor conserva los lotes de proceso, incluidas las cestas de 4 y 36.

Los resultados describen la línea base vigente (`U-45-COM`, `116` puestos)
aplicando `TAP-01 E1` y traslados fijos de `I-45`. La corrida con traslado nulo
permite aislar el efecto de los recorridos en el escenario publicado.

Se ejecutan dos nominales, con y sin tiempo de viaje, y tres corridas con
viajes, una por cada parada. Estas últimas retiran una unidad de
`CUL-04`, `TAP-03` u `OP-20` durante `2.684,874 s`, la duración del
escenario S3 usada aquí como estímulo común, a partir de la entrada
`1.800` sobre el reloj nominal (`66,908104 s`). Se ensaya la pérdida de una
unidad de control de culata con poco margen y de un puesto único en las
otras dos rutas. La magnitud permite comparar la respuesta a la misma
parada de equipo. Los recursos se eligen por el dimensionado del caso.

Se usan `9.000` entradas por familia separadas `66,908104 s` nominales, serie
que cierra los lotes de 4 y 36 y las preparaciones por 20, 200 y 1.000.
Se mide en `[1.080, 9.000)`, con bloques de 180 intervalos (`7.920` entradas
nominales = `53,805 piezas/h`). Los resultados publicados tras el cambio a
VDI 3423 / `45` centros en `data/fabricacion/resultados/contraste-continuidad-fabricacion.json` son:

- **`CUL` (`CUL-04`):** salidas nominal/fallo `7.920 / 7.920` (`ΔWIP = 0 / 0`), déficit máximo `2` piezas y saldo al cierre `0`.
- **`TAP` (`TAP-03`):** salidas nominal/fallo `7.920 / 7.920` (`ΔWIP = 0 / 0`), déficit máximo `43` piezas, saldo al cierre `0`, retorno al ritmo `33.445,502 s` y absorción `21.402,043 s`.
- **`CIG` (`OP-20`):** salidas nominal/fallo `7.921 / 7.921` (`ΔWIP = -1 / -1`), déficit máximo `40` piezas, saldo al cierre `0`, retorno al ritmo `33.445,502 s` y absorción `153.880,088 s`.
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

Este antecedente usa el parque `I-50`. El
[contraste comercial simétrico](#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)
aplica el mismo método de transferencia al parque posterior.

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
demás extremos tienen espera abierta. El ensayo conserva el retardo interior
de `CUL-01` del reparto histórico de `I-50`, con cuatro pares locales y
dos entre esperas. Esta flota interior queda fuera de la dotación calculada
aquí. El [reparto local de 44 y 45 centros](distribucion-planta.md#reparto-local-de-culata-y-contraste-sin-averías-44-y-45-centros-en-i-45-y-u-45)
documenta el contraste posterior.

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
comprometida alcanza 72 piezas.

Como comprobación física de orden de magnitud para `OP-80 → WIP-CIG-2B → OP-90`,
un cigüeñal de acero `42CrMo4` (`~28,5 kg` antes de rectificado CBN,
`c_p ≈ 470 J/(kg·K)`, área efectiva en cesta `~0,25 m²`, `Bi ≈ 0,012 ≪ 0,1`)
enfriándose desde `180 °C` hasta `≤ 40 °C` (estabilización previa a rectificado
CBN de tolerancia `±0,0125 mm` en `OP-90`, con ambiente a `22 °C`) requiere
`~108–162 min` en aire natural en calma (`h_eq ≈ 12–18 W/(m²·K)`, `4–5` cestas)
y `~39–55 min` en playa interior con ventilación forzada (`h ≈ 35–50 W/(m²·K)`).
Aplicando el escalón conservador inmediato superior para el contraste simétrico
de `I-45` y `U-45` comerciales se adopta como hipótesis de diseño de estudio
**enfriamiento forzado en aire de `60 min` (`3.600 s`)**, que con el takt de
cesta de `34,12 min` (`2.047,39 s`) da una ocupación media de `~1,79` cestas y
fija el escalón entero siguiente de **`3` posiciones de cesta (`108` piezas)**
en `WIP-CIG-2B`. Tomando la cámara del horno comparador `Nabertherm W 2200`
(`1,00 × 2,25 m` en planta, `2,25 m²` de envolvente máxima de cesta), las tres
posiciones con conductos y acceso caben dentro de los `40 m²` (`5 × 8 m`) ya
reservados; la comprobación térmica real con la cesta ofertada queda para fase
de detalle.

El [resultado de I-50 base histórico](#capacidad-de-manutención-y-esperas-en-i-50) se guarda en SQLite con el identificador
`data/fabricacion/resultados/contraste-manutencion-fabricacion.json`.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_manutencion_fabricacion.py
```

## Contraste simétrico de continuidad y manutención en `I-45` y `U-45` comerciales

Para contrastar `I-45-COM` (`204,6 × 116,2 m`) y `U-45-COM` (`193,0 × 125,2 m`) en
igualdad de condiciones se ejecuta [`MotorManutencion`](../scripts/motor_manutencion.py)
sobre ambos grafos comerciales compactados (`5N/5N · 3,60 m`) con el parque
comercial aprobado (**VDI 3423 + DES**, reloj nominal `66,908104 s/entrada`):
**`45` centros dedicados en `CUL-01` (`8+19+18`**, con `6` pares locales), **`5`
centros `TAP-01 E1` (`310,072 s`/pieza)**, **`1` torno `OP-20`** (+ reserva
`OP-20-RES`), **`4` lavadoras `CUL-03`**, **`4` centros `OP-30–50`** y **`3`
`OP-60/110`**. Al recalcular `pico_reserva` con
[`MotorPersonal`](../scripts/simulacion_estocastica/personal_planta.py) sobre
`540` entradas sin demora (`0,0 s` sin manutención), la dotación directa es de
**`86` puestos (`dedicado_86`)**; al simular con lotes y traslados sobre `9.000`
piezas aparecen colas locales de atención compartida (`127,55 h` en `I-45` y
`126,17 h` en `U-45` en `base`) sin pérdida de ritmo objetivo de salida. Los
recursos estáticos limitantes por familia son **`centro_culata` (`89,17 %`)**,
**`centro_tapa` (`93,04 %`)** y **`centro_taladrado_OP60_110` (`86,38 %`)**
(`OP-20` en `82,50 %`).

En ambos encajes se aplican las mismas unidades de carga (`4/12/36`), velocidad
(`1,5 m/s`), maniobras (`15 + 15 s`), **`4` plazas (`48` piezas) en `WIP-CIG-1`**,
y enfriamiento forzado en aire de **`60 min` (`3.600 s`) con `3` posiciones de
cesta (`108` piezas) en `WIP-CIG-2B`**:

| Magnitud simétrica (`MotorManutencion` · ventana `7.920` entradas nominales) | `I-45` comercial | `U-45` comercial |
| --- | ---: | ---: |
| Carga media de flota `Al / Fe / térmico` (pares) | `1,684 / 2,614 / 0,108` (`4,407`) | `1,856 / 2,500 / 0,063` (`4,419`) |
| Flota mínima / base `85 %` (`+ 6` locales `CUL-01`) | `2+3+1 = 6` (`12`) / `2+4+1 = 7` (`13`) | `2+3+1 = 6` (`12`) / `3+3+1 = 7` (`13`) |
| Caudal nominal `base` `CUL / TAP / CIG` (pz/h nominales) | `53,805 / 53,846 / 53,805` | `53,805 / 53,846 / 53,832` |
| Salidas nominales `base` (entradas en corte `7.920`) | `7.920 / 7.926 / 7.920` | `7.920 / 7.926 / 7.924` |
| Ocupación flota `base` `Al / Fe / térmico` (%) | `84,22 / 65,40 / 10,84` | `61,88 / 83,42 / 6,33` |
| Espera nominal `G-02` sin medio / sin destino (h) | `6,60 / 5,72` | `10,83 / 3,49` |
| Espera `G-07` con `3` plazas vs `2` plazas (`3.600 s`, sin destino / simult., h) | **`0,00`** vs `2,11` (`0,11`) | **`0,00`** vs `1,76` (`0,06`) |
| Bloqueo nominal `base` / con `flota_minima` (h-máq.) | **`0,00` / `0,00`** (`Fe 87,21 %`, `7.922` CIG) | **`0,00` / `0,00`** (`Al 92,83 %`, `Fe 83,42 %`, `7.924` CIG) |

Al evaluar cinco paradas equivalentes en la configuración `base` (`13` pares totales en ambas):

| Parada equivalente (`base`) | Déficit máx. `I` / `U` (pz) | Vuelta al ritmo `I` / `U` (h) | Banda `<= 4 pz` `I` / `U` (h) | Absorción estricta `I` / `U` (h) | Bloqueo `I` / `U` (h-máq.) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Culata · `CUL_metrologia` | `2 / 2` | `— / —` | `0,00 / 0,00` | `— / —` | `0,00 / 0,00` |
| Tapa · `TAP_lavadora` | `40 / 43` | `9,29 / 9,29` | `0,00 / 0,00` | `102,96 / 72,85` | `0,35 / 0,17` |
| Cigüeñal · `CIG_OP30_50` | `10 / 10` | `9,29 / 26,02` | `0,00 / 0,00` | `116,34 / 129,73` | `0,00 / 0,00` |
| Cigüeñal · `CIG_OP20` (`1` torno + `48` pz `WIP-CIG-1`) | `37 / 37` | `12,64 / 12,64` | `9,29 / 9,29` | `116,34 / — (saldo 2)` | `0,00 / 0,00` |
| Cigüeñal · `CIG_OP90` (post-`WIP-CIG-2B`) | `8 / 10` | `15,98 / 15,98` | `0,00 / 0,00` | `116,34 / — (saldo 2)` | `0,00 / 0,00` |

Las lecturas principales del contraste simétrico sobre el parque `U-45-COM` / `I-45-COM` son:
- **Reducción de flota y holgura en aluminio y acero.** Ambos grafos bajan de
  `14` a **`13` pares totales** en `base` (`7` de nave + `6` locales `CUL-01`:
  `2+4+1` en `I-45` y `3+3+1` en `U-45`) con **`0,00 h` de bloqueo nominal**, e
  incluso la flota mínima (`2+3+1+6 = 12` pares) alcanza `7.920 / 7.926 / 7.922`
  en `I-45` y `7.924 / 7.926 / 7.924` en `U-45` con `0,00 h` de bloqueo. `I-45`
  conserva menor carga media en aluminio (`1,684` frente a `1,856`), mientras
  `U-45` queda en `Al 61,88 %` y `Fe 83,42 %` bajo `base` (`3+3+1`).
- **Absorción de `OP-20` con `WIP-CIG-1 = 48 pz` y de `WIP-CIG-2B`.** La parada
  completa de `OP-20` (`2.684,874 s`) se acota en `37` piezas de déficit máximo
  en `I-45` y `U-45` (vuelta al ritmo en `12,64 h`, banda `<= 4` piezas en
  `9,29 h`) gracias a las `4` plazas (`48` piezas) de `WIP-CIG-1`, mientras las
  `3` plazas de `WIP-CIG-2B` (`108` pz) mantienen `0,00 h` de espera por destino
  en `G-07` (frente a `2,11` / `1,76 h` con `2` plazas).
- **Alcance del modelo.** Simulación determinista de fallo único por corrida con
  retardos locales fijos de `CUL-01`, sin interferencias dinámicas de tráfico en
  pasillo, retorno de portapiezas, relevos ni servicios auxiliares. Registro en
  SQLite bajo `data/fabricacion/resultados/contraste-manutencion-comercial-iu.json`.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_manutencion_comercial_iu.py --procesos 4
```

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
contraste). El [ensayo de cobertura por turno](dimensionado-plantilla.md#cobertura-real-por-turno-sobre-u-45-comercial)
modela por separado las pausas, los relevos y los desplazamientos peatonales.
Quedan pendientes de integración anual esas reglas, los cierres de calendario
(`paradas`), la cola del laboratorio compartido y la manutención física. El
montaje y ensayo del motor, la validación industrial y la calibración en taller
quedan fuera del estudio. Siguen abiertos los umbrales de decisión industrial
y la función económica.
