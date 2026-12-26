# Rendimiento de fabricación para el programa de producción

La demanda vigente es de **300.000 piezas buenas al año de cada familia**:
culata, tapa de culata y cigüeñal. Se presupuestan 303.461 entradas por
familia, incluida la reserva estadística descrita más abajo.
Los escenarios de 240.000 y 360.000 eran demandas alternativas de salida,
no cantidades de entrada obtenidas de un rendimiento. Se retiran del
programa activo por decisión del alumno.

El rendimiento que necesita el cálculo es la fracción de preformas
admitidas a la ruta interna que acaba como piezas buenas liberadas.
Hay que distinguirlo del rechazo del proveedor, del rendimiento a primera
pasada, del retrabajo y de disponibilidad o rendimiento de velocidad del
OEE. Si existen retrabajos, su carga debe contabilizarse además de la
fracción final de piezas buenas. Se adopta η = 0,9906 como hipótesis propia
por autorización del alumno; no es una media industrial.

La investigación no permite todavía fijar una media transferible a estas
tres rutas. El registro canónico de fuentes y límites es
`data/fabricacion/fuentes/rendimiento-produccion.json`.

Se contrastaron, entre otros, estos dos casos primarios:

- El [caso de culata LPDC publicado en Integrasi, vol. 9 n.º 1 (2024)](https://jurnal.um-palembang.ac.id/integrasi/article/view/7816)
  presenta rechazo por un defecto de llenado de 0,98 % antes y 0,64 %
  después de la mejora. Es un defecto particular de fundición; no son
  tasas totales de rechazo del mecanizado interno ni dos observaciones
  independientes de una población industrial comparable.
- El [estudio industrial HPDC publicado el 22 de julio de 2025](https://link.springer.com/article/10.1007/s40962-025-01702-8)
  incluye colada y operaciones posteriores. Publica scrap medio de cadena
  del 11,2 % y un conjunto de 124.128 registros de calidad posteriores,
  condicionado por los controles y la selección del proceso. La frontera
  y la población no equivalen a preformas admitidas a nuestra ruta interna.

Promediar esos porcentajes mezclaría un defecto específico, el suministro
y la cadena completa. Tampoco se considera media industrial una cifra de
objetivo de mejora, una aceptación de experimento sin denominador claro
o una media entre un periodo anterior y otro posterior a una intervención.

La ampliación de la búsqueda aportó dos candidatos que se contrastaron
en sus originales:

- [Renishaw, H-2000-3804-01-B, septiembre de 2015](https://www.renishaw.com/resourcecentre/download/case-brief-motorcycle-cylinder-head-machining-reduce-scrap-and-increase-machine-productivity--81070?userLanguage=en)
  trata mecanizado de culatas de motocicleta. Sus resultados típicos de
  scrap por rotura de herramienta se calculan con una rotura semanal por
  máquina, 42 semanas anuales y tres piezas perdidas sin detección. Es un
  ejemplo basado en supuestos, no una muestra del rendimiento total.
- [Sirisopha y Srithorn, WCSE 2022](https://www.wcse.org/WCSE%202022%20Spring/115.pdf)
  sí define PPM como defectos entre cantidad producida y distingue los
  semestres de 2021 anterior y posterior a la mejora. El contexto incluye
  componentes de compresor de aire acondicionado; no acredita equivalencia
  con el cigüeñal de motor de 42CrMo4. Tampoco concilia preformas admitidas,
  buenas finales y retrabajo. El indicador de defectos no se adopta como
  rendimiento final de nuestra ruta.

Las fuentes disponibles son insuficientes para calcular una media industrial
común. Los originales PDF se registran en C7 del almacén de fuentes sin
sincronizarlos con NotebookLM.

Para adoptar un rendimiento hacen falta datos comparables de entradas,
salidas buenas, rechazo y retrabajo de la ruta o un proxy cuya transferencia
se justifique. Cuando se disponga de varias observaciones comparables, la
media se calculará como total de buenas dividido por total de entradas si
se conocen las poblaciones, conservando periodos y condiciones. Hasta
entonces la media industrial permanece vacía; el rendimiento de diseño
adoptado se registra por separado.

Los ciclos y módulos unitarios del estudio siguen disponibles. Los
nominales sin pérdidas son límites inferiores de carga, no una estimación
de éxito 100 %. La dotación, la cobertura de preformas y las superficies
que dependan del rechazo usan la hipótesis explícita de calidad.

La hipótesis de diseño adoptada por autorización del alumno
(`data/fabricacion/fuentes/rendimiento-produccion.json`) toma η = 0,9906
como rendimiento propio extrapolado del caso Toyota, aplicado al [balance
condicionado de la tapa](distribucion-planta.md#balance-condicionado-de-la-tapa)
y a las tres familias del programa. No sustituye una media industrial ni
mezcla el rechazo con contingencias de tiempo.

## Consulta sobre Toyota, BMW y OEE

El [texto completo de Arifianty y Rumita sobre la línea de culatas de PT
Toyota Motor Manufacturing Indonesia](https://media.neliti.com/media/publications/183970-ID-none.pdf)
desglosa A = 94,92 %, P = 100 %, Q = 99,06 % y OEE = 94,03 %.
Estudia veinte jornadas de enero de 2014 y publica 17.441 unidades y 164
rechazos: `(17.441 − 164) / 17.441` reproduce Q redondeada. Las páginas
5–6 contienen el cálculo; hay una errata de unidad («ton») al describir el
rechazo. No documenta suficientemente el retrabajo ni demuestra rendimiento
final de nuestras rutas. Es un estudio académico de una línea y un periodo.
Su mención de un OEE de referencia no constituye una
exigencia normativa ni se adopta como estándar del TFG.

La nota de proveedor sobre BMW queda pendiente de contraste con el original.
El dimensionado usa fuentes con calidad y denominador identificados. Un OEE
aislado es insuficiente para deducir Q.

OEE = A × P × Q requiere definiciones y fronteras compatibles. Para entradas
se necesita η = buenas finales/preformas admitidas; buenas a la primera es
otra métrica si existe retrabajo. Un 4 % de rechazo no es un 4 % de paradas
ni una reserva de tiempo. La calidad alta por sí sola tampoco permite
concluir que el coste sea anticompetitivo.

Tras revisar las métricas de proceso y los estudios de líneas de mecanizado
de tren motriz (`data/fabricacion/fuentes/metricas-disponibilidad-proceso.json`),
se mantiene **η = 0,9906 (`303.461` entradas/familia)** como hipótesis de calidad
y se retira la interpretación del **`0,85` como disponibilidad técnica de máquina**
(el 85 % corresponde al benchmark convencional de OEE global, no a fiabilidad de
centros CNC). En el dimensionado preliminar previo, ese `0,85` se reinterpreta
como **factor combinado de capacidad efectiva preliminar (`F_cap = 0,85`)**,
conservando la fracción manual utilizable `f = 0,85` para operarios. Para el modelado dinámico de equipos se adopta **disponibilidad técnica VDI 3423** con
reparación **lognormal** y tiempo entre averías exponencial sobre horas ocupadas,
definidos una sola vez en `ESCENARIOS_DISPONIBILIDAD`
([`contrastar_disponibilidad_estocastica.py`](../scripts/simulacion/contrastar_disponibilidad_estocastica.py)):
hipótesis base **`A_T = 99,6 %`** (`45 min`, `σ = 0,95`, rango de
[Mahajan, Gargama y Sonawane, 2024](https://doi.org/10.21203/rs.3.rs-4928099/v1)),
sensibilidad de **averías largas** (`99,6 %`, `4 h`, `σ = 1,0`) y prueba de estrés de
**planta peor** **`98,0 %`** (`4 h`, `σ = 1,0`; disponibilidad contractual de
[ZF Friedrichshafen AG, 2022, §1.5.3](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=203)
y duraciones en el rango de
[Todmal et al., 2022](https://ieomsociety.org/proceedings/2022india/484.pdf) y
[Shen et al., 2017](http://dx.doi.org/10.17531/ein.2017.4.15)), complementados por la escala
homogénea de [averías por tipo](criterio-modelado-evaluacion.md#averías-por-tipo)
(`99,6 %`, `99,0 %` y `98,0 %` con conjuntos críticos en planta). Conforme a **ISO 22400-2:2014**, el cambio
automático de herramienta (ATC), el indexado y los auxiliares previstos permanecen
en el ciclo estándar y los reglajes se computan una sola vez, sin multiplicar por
un factor `P` plano que genere doble cómputo. El OEE se reserva como KPI
diagnóstico por estación obtenido como salida de la simulación, nunca como
multiplicador único de diseño de planta.

## Extrapolación estadística al programa de 900.000 buenas

Se usa el recuento documentado de 164 rechazos sobre 17.441, no 664.
La proporción estimada de rechazo es `p = 164/17.441 = 0,00940313`;
la calidad estimada es `1 − p = 0,99059687`. Los cálculos conservan el
cociente sin redondear: el 99,06 % publicado es solo su presentación.

Se propone el modelo `rechazos ~ Binomial(N, p)`, con tasa estable común
y piezas independientes. Es la hipótesis que permite transferir el caso
Toyota a las tres familias del TFG; no se ha medido en nuestra planta.
No se confunden defectos con minutos perdidos ni se modela retrabajo.

La mera extrapolación puntual no fija una probabilidad de cumplir la demanda.
Para añadir un margen explícito se adopta un criterio conjunto de riesgo máximo
del 5 % bajo el modelo:

1. Calcular un límite superior unilateral exacto para p con confianza del
   97,5 %, invirtiendo la distribución binomial.
   El procedimiento de intervalo está descrito en el
   [manual estadístico del NIST](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm).
2. Con p_U, buscar el menor N por familia tal que
   `P(Binomial(N, p_U) ≤ N − 300.000) ≥ 1 − 0,025/3`.
   El segundo presupuesto de riesgo del 2,5 % se reparte entre las tres
   familias. La unión del riesgo de estimación y el de producción queda
   acotada por el 5 % bajo las hipótesis declaradas.

El programa adoptado es de **303.461 entradas por familia** para entregar 300.000
buenas de cada componente. La reserva sobre la extrapolación puntual está en el
registro y no se añade otro porcentaje arbitrario de defectos sobre esa cantidad.

`scripts/fabricacion/modelo_rechazo_produccion.py` calcula y muestra el resultado. El
registro canónico de rendimiento lo conserva en `/modelo_estadistico`.
`scripts/fabricacion/fijar_programa_produccion.py` aplica la decisión de `V300000`: reescribe
en SQLite `calendario-2025.json`, `results/emplazamiento/escenarios-produccion.json`,
`operaciones-estudio.json` y `data/fabricacion/fuentes/rendimiento-produccion.json`.
El identificador `calendario-2025.json` corresponde al **año base de calendario
2025** congelado para el caso.
Para comprobar el cálculo sin publicar cambios, usa `modelo_rechazo_produccion.py`.
La planificación de recursos y cobertura de entradas usa N con reserva;
la estimación de calidad se conserva aparte. No se interpreta el cociente
300.000/N como una nueva tasa observada de rechazo.

Se mantienen η = 0,9906 y las 303.461 entradas por familia, con la reserva
binomial incluida, sin volver a dividir por η ni repartir el rechazo
final por puerta. Los retornos dibujados en las
[rutas de fabricación](rutas-fabricacion.md#esperas-calidad-y-retornos-comunes)
(`OP-95` desde `PC-CIG-6`, `OP-120` desde `PC-CIG-7`, `TAP-01` tras el reajuste
de `PC-TAP-2`, `TAP-02` desde `PC-TAP-3` y `TAP-03` desde `PC-TAP-4`) vuelven
a ocupar la operación cuando ocurren. Al no constar frecuencias en el registro,
no se suman a las 303.461 entradas ni añaden una tasa o un bucle de rechazo
a la simulación.

La reserva tampoco incluye las `304` muestras destructivas de metalografía del
cigüeñal ni la pérdida de rearranque. El
[cierre de capacidad](criterio-modelado-evaluacion.md#cierre-de-capacidad-para-v300000)
contrasta ambas con el calendario.

El nivel de riesgo es una decisión de proyecto. El modelo no cubre cambios
sistemáticos entre materiales, familias, lotes, herramientas o épocas,
ni defectos agrupados por averías; requerirían datos propios y otro modelo.

## Reparto del riesgo entre rechazo y plazo

La probabilidad binomial anterior supone que se termina todo el cupo. Terminarlo
a tiempo es otra incertidumbre, de averías y caudal. Para no consumir dos veces
el 5 %, el [ajuste mínimo](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
lo reparte así:

| Parte del riesgo | Presupuesto |
|---|---:|
| Estimación de `p_U` | 2,5 % |
| Rechazo, 0,5 % por familia | 1,5 % |
| Liberar los cupos a tiempo, las tres familias | 1,0 % |

Con 0,5 % por familia los cupos pasan a **303.471 culatas, 303.471 tapas y
303.779 cigüeñales**, este último con 304 muestras.

**Qué cubre cada parte.** Los cupos cubren la estimación de `p_U` y el rechazo,
siempre que se liberen enteros. El 1 % restante es un límite asignado al plazo,
no un riesgo medido. Por eso el objetivo conjunto es de diseño y la memoria no
debe presentarlo como probabilidad obtenida.

**Objetivo y evidencia del plazo.** El objetivo de diseño es liberar los cupos a
tiempo en el `99 %` de los años. La campaña de `59` semillas
(`fiabilidad-plazo-cobertura-continua.json#/bloque_a_nominal_59`) no acredita
ese `99 %`: su tamaño acredita el `95 %` con `95 %` de confianza (`95/95`),
dentro del modelo y bajo el
[caso base](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos).
Ampliar la campaña a `299` semillas solo cierra el error de muestreo Monte Carlo
dentro del modelo (`99/95` si `k = 0`), sin eliminar el error de especificación
(hipótesis de averías, tasa de rechazo o ausencias sin dato de planta).

**Año satisfactorio.** Es el que libera los tres cupos antes de las 5.640 h y
del que salen al menos 300.000 piezas buenas de cada familia. El plazo se
incumple una vez por año, para las tres familias a la vez. El criterio del
[ajuste mínimo](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
mide otra cosa: el retraso que supera el 0,33 % de las piezas dentro de un año.
Sirve como margen de diseño y no da la frecuencia de años incumplidos.

La [decisión sobre la campaña](criterio-modelado-evaluacion.md#decisión-sobre-una-campaña-de-fiabilidad)
recoge la campaña vigente, con cobertura continua. La base de partida presupuesta
`303.461` entradas por familia y la valoración económica de entrega en plazo
([`costes-cierre-plazo-v300000.json`](costes-fabricacion.md#coste-de-entrega-en-plazo-545-pzh-cov4-v300000))
ya incorpora las entradas adicionales de los cupos.

### Preserie inicial y separación del año de arranque

Los cupos anuales (`303.471 / 303.471 / 303.779` entradas), el calendario de
`5.640 h/año`, las simulaciones y los costes de `V300000` representan el **año
en régimen estable**, separado del **año de arranque**.

- **Preserie previa a la primera entrega:** la reserva de `325` bastidores por
  familia exigida en [entregas al cliente](criterio-modelado-evaluacion.md#entregas-al-cliente)
  (`3.900` piezas buenas por familia, equivalentes a unas `72 h` de producción a
  cadencia nominal) no está incluida en los cupos anuales. Se fabrica en una
  **preserie previa** antes de comprometer la primera expedición en serie, que
  sirve a la vez para llenar el pulmón inicial de `ALM-PT` y para ejecutar la
  aceptación de máquinas, útiles, programas y capacidad inicial de proceso
  (`Ppk > 1,33` en [calidad del proceso](rutas-fabricacion.md#capacidad-de-proceso-primera-pieza-buena-y-contención)).
  En ella se prueban también los respaldos:
  [tapas lavadas en `CUL-03` y pistas torneadas en una `OP-100`](criterio-modelado-evaluacion.md#averías-largas-en-op-20-y-tap-03).
- **Limitación declarada:** la curva de subida (*ramp-up*) del primer año y su
  coste diferencial quedan declarados como limitación, porque no existe una curva
  publicada transferible a una planta de estas características.

## Sensibilidad exploratoria a retornos y cuarentena

El piloto incorpora una sensibilidad con retornos de tapa y cigüeñal, cuarentena
de 30 minutos y una segunda pasada por las operaciones indicadas en el modelo,
con 3.600 entradas por familia. Las frecuencias son hipótesis, no tasas medidas
de planta. Los retornos, la cuarentena y las piezas conformes al corte están en
`piloto-integrado.json#/riesgos_p2/riesgo_12_calidad_retornos`. Este ensayo
no descuenta muestras destructivas ni se acumula al rechazo de la reserva
estadística de `p_U`.
