# Costes de fabricación

## Función

Este documento fija el marco de partida para el estudio de costes de fabricación
del TFG. Define la frontera del estudio, las capas y bloques de coste, las reglas
para evitar duplicidades, los criterios de trazabilidad de datos y estimaciones,
y el orden en que se abordarán los entregables siguientes.

## Condiciones vigentes de partida

El estudio económico se apoya en decisiones ya cerradas en sus documentos dueños
y no las reabre:

- **Emplazamiento único:** parcela `I-12` de Tarancón (Cuenca), adoptada como
  emplazamiento vigente en la
  [definición del emplazamiento](definicion-emplazamiento.md#estado-de-la-decisión).
  La exclusión del proyecto de nave y de los costes de obra recogida en aquel
  documento pertenece a la fase de cribado de parcelas y no impide estimar aquí
  el bloque de emplazamiento y nave sin reabrir la elección de Tarancón.
- **Distribución y plantilla:** configuración interior comercial `U-45` en la
  [distribución en planta](distribucion-planta.md) y dotación simultánea en el
  [dimensionado de plantilla](dimensionado-plantilla.md). El análisis de costes
  no bloquea las relaciones funcionales ni el encaje de `U-45`.
- **Escenario único de producción:** `V300000` (`300.000` piezas buenas/año por
  familia; `303.461` entradas presupuestadas por familia con la hipótesis
  `η = 0,9906` y reserva binomial; `5.640 h/año` de apertura productiva; `304`
  muestras destructivas anuales en cigüeñal descontadas de las entregables sin
  alterar el programa presupuestado de `303.461`). El
  [cierre de capacidad](criterio-modelado-evaluacion.md#cierre-de-capacidad-de-u-45-com-para-v300000)
  muestra que sostener el criterio de riesgo binomial en cigüeñal con esas `304`
  muestras exigiría `303.768` entradas (`+307` preformas, `≈ +0,1 %` en esa
  familia); su efecto económico (`+40.391,80 €/año` en base, `+0,13 €/pieza buena`,
  manteniendo fijos los `304` certificados por lote) queda cuantificado como
  sensibilidad en la
  [consolidación final](#incertidumbres-críticas-que-pueden-cambiar-la-lectura-del-coste).
  El [coste de entrega en plazo](#coste-de-entrega-en-plazo-545-pzh-cov4-v300000)
  añade los cupos del corte anual. **El escenario de volumen queda cerrado en
  `V300000`.**
- **Piezas, preformas, rutas y equipos:** culata (`AlSi7MgCu0.5 T5`), tapa de
  culata (`EN 1706 AC-46000-D-F`) y cigüeñal (`42CrMo4 +QT`) según la
  [definición técnica de piezas](definicion-tecnica-piezas.md), el
  [diseño de fabricación](diseno-fabricacion-estudio.md), las
  [rutas de fabricación](rutas-fabricacion.md) y el
  [inventario de equipos comerciales](inventario-equipos-comerciales.md).

## Frontera, capas y bloques

Se retira la expresión «coste completo por familia», propia de estructuras que
absorben gastos comerciales y generales de empresa. El estudio adopta una
estructura aditiva en dos capas:

- **Coste de preforma (pieza bruta):** material directo comprado en estado de
  entrada a la ruta para cada familia, sin transporte externo. Si una referencia
  pública no permite desagregar el flete, se deja constancia explícita.
- **Coste de transformación en planta:** suma de los recursos internos de
  fabricación (laboral de fabricación, energía y fábrica).
- **Coste de fabricación en planta:** suma del coste de preforma y del coste de
  transformación en planta.

Cuando se cuantifique en bloques posteriores, el resultado se expresará en
`€/año` y en `€/pieza buena` por familia (tomando `300.000` piezas buenas/año
como referencia unitaria).

### Bloques de recurso y eje operativo

El coste de fabricación en planta se organiza en **cuatro bloques de recurso** y
**un eje operativo transversal**:

1. **Preformas / pieza bruta:** preforma comprada por familia sobre las entradas
   del programa (`303.461`), sin añadir merma externa de proveedor.
2. **Laboral de fabricación:** personal directo e indirecto de planta (operación,
   manutención interna, control de calidad y **mantenimiento propio**).
3. **Energía:** suministro eléctrico de los equipos de proceso y de los
   servicios generales de la nave.
4. **Fábrica:** suelo y nave en Tarancón, maquinaria y medios de manutención
   interna, mantenimiento externo, repuestos y consumibles de mecanizado y
   lavado.
5. **Eje operativo — Proceso (tiempos de ciclo, tiempos muertos y rendimiento):**
   no es un quinto bloque de gasto. Induce consumos, sirve para repartir los
   recursos compartidos y permite cuantificar la subactividad asociada a paradas
   y rechazos.

### Reglas de consistencia y anti-doble conteo

- **Reparto por uso:** los recursos compartidos se asignan según el uso medido
  o modelado por familia, nunca a partes iguales.
- **Sin tarifa horaria superpuesta:** no se añade una tarifa genérica de
  hora-máquina sobre partidas que ya contabilizan personal, energía o
  amortización de equipos.
- **Corte limpio de mantenimiento y consumibles:** el personal propio de
  mantenimiento se imputa exclusivamente en **Laboral**; las contratas externas,
  repuestos, herramientas, taladrina y consumibles de lavado se imputan
  exclusivamente en **Fábrica**. No se aplican ratios globales sobre inversión
  que incluyan mano de obra propia ya contabilizada.
- **Rechazos y muestras destructivas:** las `303.461` entradas presupuestadas
  por familia absorben los rechazos y las `304` muestras destructivas anuales
  del cigüeñal al referir el coste anual a las `300.000` buenas, sin crear un
  recargo separado de no calidad ni duplicar preformas. Como indica el
  [cierre de capacidad](criterio-modelado-evaluacion.md#cierre-de-capacidad-de-u-45-com-para-v300000),
  cubrir además la reserva binomial en cigüeñal requeriría `307` entradas
  adicionales (`303.768`), valoradas aparte en la
  [consolidación](#incertidumbres-críticas-que-pueden-cambiar-la-lectura-del-coste)
  (`+40.391,80 €/año` en base, `30.285,71–48.092,06 €/año` en el intervalo).
- **Viruta y chatarra recuperable:** se tratan como **crédito no modelado**
  (valor residual nulo por criterio conservador) y no se descuentan del coste de
  transformación.

## Qué queda fuera

Quedan fuera de la frontera del estudio de costes por corresponder a la
estructura comercial y corporativa ajena al coste de fabricación en planta:

- Logística externa de entrada y salida, incluidos los portes y la descarga de maquinaria. Se valora el trabajo en planta desde el posicionamiento y montaje hasta la puesta en marcha. Si un precio conjunto incluye entrega sin desglose, se identifica esa limitación y se conserva la referencia sin deducir un porte supuesto.
- Comercialización y distribución al cliente (entendida como entrega externa; la
  manutención interna forma parte de la planta).
- Precio de venta, margen comercial y gastos generales corporativos ajenos a
  fabricación.
- Proyecto de obra y de instalaciones industriales: acometidas, protección contra
  incendios, estudio geotécnico, tasas y honorarios técnicos de redacción y dirección.
  La nave solo se valora de forma agregada en el bloque 4.1.

Queda fuera de este documento cualquier edición en `TFG_Memoria/`.

## Trazabilidad de datos y estimaciones orientativas

Toda magnitud que se incorpore en los bloques posteriores deberá clasificarse en
uno de estos tres niveles:

1. **Dato interno del TFG:** enlaza el documento dueño o el registro del almacén
   e indica su naturaleza (decisión vigente, medición, derivación o hipótesis;
   por ejemplo, `η = 0,9906` es hipótesis del caso).
2. **Referencia pública directa:** recoge emisor, URL y localizador, fecha de
   publicación o vigencia, fecha de consulta, valor, unidad y condiciones. No se
   restringe a estadística oficial: sirven anuncios comerciales, tarifas
   publicadas, convenios o listas de precios con alcance explícito.
3. **Estimación orientativa documentada:** cuando no exista un precio local
   exacto en Tarancón o una tarifa publicada para un equipo o preforma concreta,
   se autoriza estimar a partir de referencias públicas orientativas de otros
   municipios o zonas de la provincia de Cuenca o de comparables industriales.
   Toda estimación deberá registrar: partida y objeto de destino, fuente y valor
   original del comparable, criterio de selección, diferencias relevantes,
   ajustes reproducibles, valor o intervalo adoptado y límites de validez.

Requisitos mínimos de documentación al estimar cada partida futura:

- **Suelo o nave:** municipio, superficie de referencia y régimen (compra o
  alquiler).
- **Máquinas y medios:** modelo comparable, estado (nuevo o usado),
  configuración y servicios incluidos.
- **Preformas / pieza bruta:** aleación, estado de suministro, proceso de
  conformado (fundición o forja), masa bruta, volumen de lote y si incluye
  utillaje. Una cotización de metal base respalda solo el componente de materia
  prima, no la preforma conformada completa.

Sin tarifa pública directa se puede estimar una partida en el Nivel 3 si
existe un comparable aplicable y se documentan la fuente, los ajustes y
el intervalo. Cuando falta esa referencia o no se conoce la cantidad que
se consumiría, la partida se identifica en su bloque y queda fuera de
la suma. Su exclusión no implica coste cero. Los totales son parciales
y las opciones condicionadas se presentan aparte.

## Bloque 1: Preformas / pieza bruta (`V300000`)

Cálculo reproducible en [`calcular_costes_preformas.py`](../scripts/fabricacion/calcular_costes_preformas.py) → `results/costes/costes-preformas-v300000.json` (metal de contraste del 06-12-2026 y estimación del 12-12-2026).

### Parámetros internos de partida (Nivel 1)

Identidades de escala: `€/año = €/preforma × 303.461` y `€/pieza buena = €/año ÷ 300.000`, sin merma externa de proveedor, con `304` muestras destructivas de cigüeñal ya incluidas, crédito nulo por viruta/chatarra y transporte externo fuera de frontera:

- **Culata (`PF-CUL-J`):** `AlSi7MgCu0.5`, fundición por gravedad en coquilla con machos (GDC), `T5`, certificado `EN 10204 3.1`, dimensional/HBW/LP/tracción/END por lote; **`15,4235 kg`** brutos, `303.461` entradas/año.
- **Tapa de culata:** `EN 1706 AC-46000-D-F` (`AlSi9Cu3(Fe)`), HPDC estado `F` (sin TT), `ISO 8062-3` asimétrica en junta y `PC-TAP-1`; **`5,7822 kg`** brutos, `303.461` entradas/año.
- **Cigüeñal:** `42CrMo4 (1.7225)`, forja en estampa en caliente (`UNE-EN 10243-1`), `+QT` en origen (inducción en planta), propiedades por sección, END y lote; **`30,413 kg`** brutos (`732,7 mm`), `303.461` entradas/año (incl. `304` destructivas).

### Precio de la preforma conformada a salida de fábrica (Nivel 3)

Para el estudio se adopta una referencia de Nivel 3 por familia. Se calcula cada componente antes de redondear. La columna anual incorpora las 303.461 entradas y la última columna reparte ese importe entre las 300.000 piezas buenas.

La estadística de barra no distingue el 42CrMo4 sin bonificar por diámetro y lote. Se presupuesta el +QT por separado, con riesgo de solapamiento si el precio agregado ya incluye tratamiento. En fundición, los comparables tampoco aíslan la conversión y los servicios de origen a la escala y con los controles del programa.

| Familia | €/preforma de referencia | €/año | €/pieza buena |
|---|---:|---:|---:|
| Culata | 151,43 | 45.953.319,93 | 153,18 |
| Tapa | 44,51 | 13.508.221,98 | 45,03 |
| Cigüeñal | 131,63 | 39.944.420,40 | 133,15 |

**Criterio de referencia.** Se usa la [Encuesta Industrial Anual de Productos del INE](https://ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736149053&menu=resultados&idp=1254735576715), producción propia nacional, sectores 53 y 51. El cociente entre miles de euros y toneladas da €/kg. La [metodología, p. 15](https://www.ine.es/metodologia/t05/t053004966.pdf#page=15) incluye envases y acabado propio y excluye IVA, descuentos y transporte facturado aparte. Es una aproximación a salida de fábrica. El transporte integrado y la mezcla de acabados no se pueden separar.

| Producto y código PRODCOM | Año | Miles de € | t | €/kg | Uso |
|---|---:|---:|---:|---:|---|
| Otras partes para motores y órganos mecánicos, fundición ligera, 2453104007 | 2025 | 2.592 | 264 | 9,8182 | Culata de referencia y contraste alto de tapa |
| Misma categoría | 2024 | 2.689 | 300 | 8,9633 | Contraste bajo de culata |
| Partes para vehículos terrestres, fundición ligera, 2453101003 | 2025 | 823.906 | 121.440 | 6,7845 | Contraste bajo de tapa |
| Otras barras laminadas en caliente de acero aleado no inoxidable, 2410665000 | 2025 | 493.112 | 471.678 | 1,0454 | Materia prima de forja |

La culata se aproxima por la clase de piezas de motor. Las 264 t declaradas son muy inferiores a las cerca de 4.680 t anuales de culata del estudio. El dato reúne geometrías y aleaciones distintas y no demuestra un descuento por gran serie. En la tapa se conserva la referencia específica de HPDC del sur de Europa por tratarse de una cubierta en estado F. Su importe cae entre las dos referencias españolas, que no distinguen HPDC de GDC. Se usan puntos medios para el aluminio, la distancia, las escorias, los tratamientos y los tiempos de END. En forja se aplica el rendimiento convencional de [IPH, cigüeñal bicilíndrico, 2014](https://www.iph-hannover.de/en/press/press-releases/?we_objectID=1421), 7 kg útiles por 10,8 kg de acero (64,81 %). Se traslada la proporción a una pieza de 30,413 kg, con otra geometría. La cuota de metal del 45 % y la vida de 22.500 piezas por matriz son hipótesis intermedias. Las cifras sirven para presupuestar y carecen de precisión contractual.

**Sensibilidad.** Una vez estimada la transformación con el metal de referencia, se mantiene su coste en euros al variar por separado precio y rendimiento. Así una subida de la materia prima no encarece por sí sola el molde, la prensa o la mano de obra. La conversión incluye utillaje; los servicios incluyen tratamiento, certificado y END. En esta tabla el certificado permanece fijo; más abajo se muestra la sensibilidad al número de lotes. La última columna combina las variaciones de esta tabla. Los intervalos son escenarios, sin probabilidades asignadas; el resultado reproducible ofrece también €/año y €/pieza buena para cada escenario.

| Familia | Solo precio del metal (€/preforma) | Solo rendimiento (€/preforma) | Solo conversión y utillaje (€/preforma) | Solo servicios de origen (€/preforma) | Extremos conjuntos (€/preforma) |
|---|---:|---:|---:|---:|---:|
| Culata | 150,13–152,73 | 150,21–152,71 | 138,25–180,45 | 150,03–152,83 | 134,35–184,46 |
| Tapa | 44,00–45,02 | 44,21–44,83 | 39,23–56,77 | 44,51 | 38,43–57,61 |
| Cigüeñal | 125,23–131,63 | 122,32–135,57 | 120,73–145,26 | 124,11–139,15 | 98,71–156,71 |

La mayor variación corresponde a la referencia de conversión en las tres familias. En forja también pesa el rendimiento. Los contrastes de fundición incluyen cambios de año o de mezcla de producto y no miden una variación pura de productividad. El resultado `/familias/<familia>/preforma_conformada` publica `base`, `sensibilidad` y los extremos conjuntos `min` y `max`, con las tres unidades económicas. Fuentes consultadas el 12-12-2026 salvo las referencias de metal y el cambio en `/fuentes` (BCE, 04-12-2026, 1,0801 USD/EUR). Se usan precios nominales sin actualización.

**Aluminio.** Para aproximar EXW se descuenta de los dos índices entregados de abajo el coste de un recorrido supuesto de 1.500 km en el extremo bajo y 500 km en el alto. El [Observatorio de Transportes, enero de 2026, §2.2](https://cdn.transportes.gob.es/portal-web-transportes/transporte-terrestre/actividades-servicios/observatorios-costes-transporte-mercancias/2026/Observatorio%20Costes%20Mercanc%C3%ADas_2026-01%20Enero.pdf) da 1,6824 €/km en carga y 25.000 kg útiles. Es una corrección de escenario, sin ruta conocida ni separación de CBAM o del cobre de la culata. Se divide la masa por 0,97–0,93 suponiendo retorno íntegro de canales y mazarotas y pérdida definitiva del 3–7 % comprado por escorias, según el [DOE, plantas de fundición, p. 63](https://www.energy.gov/sites/prod/files/2013/11/f4/energyuseinselectedmetalcasting_5_28_04.pdf#page=71). No se abona recuperación posterior.

[Roland Berger para PFA, p. 77, estructura de 2019](https://elucid.media/wp-content/uploads/2021/11/PFA-Etude-fonderie-automobile-Synthese-1.pdf?x79800=#page=77) permite comparar procesos de automoción en países de coste bajo y alto. Por cada 100 de venta se toman, en ese orden, las siguientes cuotas de metal, logística de salida, subcontratación y amortización.

| Proceso | Coste bajo | Coste alto |
|---|---|---|
| GDC | 38 / 4 / 9 / 9 | 31 / 0 / 8 / 6 |
| HPDC | 32 / 3 / 8 / 13 | 28 / 0 / 8 / 11 |

**Conversión y utillaje.** En la culata, el precio completo de 2025 por la masa bruta se descompone en 59,37 € de metal, 6,81 € de utillaje, 3,21 € de T5, 0,06 € de certificado, 0,98 € de END y 80,99 € de conversión por diferencia. Esta última incluye machos, gastos generales, margen y cualquier diferencia de alcance con la estadística. Se presupone que los servicios de origen tienen cabida en el importe observado. El dato de 2024 se descompone igual. Como contraste alto se divide el metal de referencia entre el 31 % de PFA, se descuentan ocho puntos de subcontratación y se suman los servicios estimados. Para la tapa se divide el metal por el 32 % y se descuentan tres puntos de logística, conservando la subcontratación. Los contrastes de tapa se obtienen directamente del INE. Se reserva al utillaje la mitad de la cuota de amortización sobre el precio de referencia de cada caso (9 % en GDC nacional, 6 % en el contraste alto GDC y 13 % en HPDC antes de dividir por dos). Las variaciones aisladas de metal y servicios mantienen ese reparto fijo.

**Forja.** La barra aleada española de 2025 sustituye como referencia a la combinación de barra comercial y recargo. Su precio ya incluye la aleación media. La clase no identifica la calidad 42CrMo4, el diámetro ni la prima por aptitud para forja. El extremo favorable conserva 909 €/t de [EUROMETAL, Italia, abril de 2026](https://eurometal.net/italian-merchant-bar-producers-push-up-prices/), barra comercial EXW con suplementos dimensionales de 750–775 €/t en total, más [HERSTA, abril de 2026, fila 42CrMo4](https://backend.hersta.de/wp-content/uploads/2026/03/Zuschlaege-Deutsch-04.2026.pdf), 159 €/t de aleación. Se toma el mínimo de la banda italiana. En el extremo desfavorable se conserva el precio español y se reduce el rendimiento, sin inventar una prima adicional. [REFORCH, CORDIS](https://cordis.europa.eu/project/id/315106/reporting) sitúa el aprovechamiento en 60–80 % y el material hasta en el 50 % del coste. Se supone que representa el 50–40 % del precio antes de tratamiento y control, con diez puntos de sensibilidad por complejidad. Del saldo de conversión se separan 45.000 USD por juego de matrices cada 30.000–15.000 piezas, tomando el [ejemplo DFMA, pasos 2 y 5](https://www.dfma.com/resources/forging-cost-estimating.asp) y reduciendo a la mitad la vida como sensibilidad a la geometría. El juego de ejemplo es más pequeño y solo orienta el reparto.

**Tratamiento y control en origen.** [HKX, tabla de tratamientos en China](https://hkxcast.com/heat-treatment-cost-per-kg-what-chinese-foundries-charge/) da 0,15–0,30 USD/kg para T5. DFMA da 0,20–0,40 USD/lb para temple y revenido (0,45359237 kg/lb). Se aplican a masa bruta sin ajuste geográfico. Como escenario se toman 304 lotes anuales por familia y un certificado por lote a [60 €/documento, NieRuf ZEU31APZ00](https://www.nieruf.de/Zertifikate). No se ha demostrado que las 304 muestras de cigüeñal determinen por sí solas el número de cargas o lotes de culata.

Se atribuye provisionalmente al origen la inspección superficial de cada pieza y el examen interno de una culata por lote o de cada cigüeñal en sus zonas críticas. La tarifa de 85 USD/h de máquina del ejemplo DFMA aproxima el tiempo de célula, sin tarifa de laboratorio ni ciclo validado. Los 1–2 min antes asignados a cada culata se reparten por igual entre penetrantes por pieza y examen interno por lote; para el cigüeñal se reparten 2–4 min por pieza entre MT y UT. No se suman dos tiempos completos por técnica. El examen de primera pieza adicional de culata, si no coincide con la muestra por lote, y la tracción, geometría y dureza no tienen tarifa separada: pueden estar en conversión, pero no se ha demostrado su cobertura. Son controles de origen supuestos para valorar los informes del proveedor; los [controles de recepción](diseno-fabricacion-estudio.md) son independientes y no se cobran de nuevo aquí.

| Origen, referencia | Tratamiento | Certificados | END superficial | END interno |
|---|---|---|---|---|
| Culata | 4.680.431 kg T5/año; 974.999 €/año | 304/año; 18.240 €/año | 303.461 LP; 0,75 min/pieza; 298.516 €/año | 304 exámenes; 0,75 min/examen; 299 €/año |
| Cigüeñal | 9.229.159 kg +QT/año; 5.651.369 €/año | 304/año; 18.240 €/año | 303.461 MT; 1,5 min/pieza; 597.032 €/año | 303.461 UT; 1,5 min/pieza; 597.032 €/año |

Con 152–608 lotes anuales, variación ilustrativa a mitad y doble de la hipótesis, el total de culata pasa de 45.944.050 a 45.971.859 €/año (151,40–151,49 €/preforma); el de cigüeñal pasa de 39.935.300 a 39.962.660 €/año (131,60–131,69 €/preforma). Solo cambian el certificado y, en culata, el examen interno por lote. No se asigna esta frecuencia a la tapa: su estado F no requiere T5 o +QT y el control ordinario está en conversión; no se ha valorado por separado un 3.1 o END específico.

**Contrastes adicionales no adoptados.** [Stena Stål](https://shop.stenastal.se/product/321583) publica barra 42CrMo4 negra laminada en caliente de Ø160 mm, longitud 6 m, 157,83 kg/m, a 62,20 SEK/kg sin IVA y con certificado 3.1. No identifica un lote industrial comparable ni confirma el estado sin +QT; no permite sustituir la barra agregada ni sumar su certificado al precio. Un estudio de [RWTH Aachen, capítulo 3](https://publications.rwth-aachen.de/record/816932/files/816932.pdf) describe una pieza HPDC de 4 kg y 1,32 millones de piezas, con vidas de 80.000, 100.000 y 130.000 disparos. Si cada disparo produjera una tapa aceptada, las 303.461 entradas requerirían respectivamente 3,79, 3,03 y 2,33 vidas de molde por año, sin contar rechazos ni cambio de cavidades; el ejemplo no establece el precio ni la vida de nuestro molde. El estudio de [bloques con machos de arena](https://www.mdpi.com/1996-1073/12/13/2557), §§3–4.2, trata LPDC: no se traslada su rendimiento a la culata GDC con machos.

**Contraste de metal nominal.** La culata combina [LME Cash, 04-12-2026](https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2026), 2.997,50 USD/t, con la [prima Si7 de Fastmarkets, mayo de 2026](https://www.fastmarkets.com/insights/correction-to-may-averages-for-aluminium-primary-foundry-alloy-premiums/), 975–1.075 USD/t DDP Alemania. La tapa parte de [DIN 226/A380, Fastmarkets, 23-01-2026](https://www.fastmarkets.com/insights/eu-secondary-aluminium-prices-firm-as-scrap-shortages-bite/), 2.430–2.530 €/t DAP Europa. Los valores originales por masa bruta son 56,73–58,15 y 14,05–14,63 €/preforma. La [barra minorista 42CrMo4 +QT de Dobrosteel](https://www.dobrosteel.eu/round-bar-rolled-diameter-100-mm-1-7225-qt-42crmo4-qt-15-142-qt/) a 2,10 €/kg da 63,87 €/preforma. Se conservan en `/familias/<familia>/metal_nominal_no_adoptable` sin sumarlos a la preforma conformada. [Comforsa](https://www.comforsa.com/en/product/raw-forging-crankshaft/) limita la referencia de 8.000 t a 600 mm frente a los 732,7 mm requeridos.

**Escala de compra de 42CrMo4.** Con el rendimiento de referencia de forja, cada preforma consume 46,9229 kg de barra y el programa requiere 14.239,274 t/año antes de forjar. El tratamiento +QT se aplica a los 30,413 kg de forjado. Una [adjudicación ferroviaria de EN19](https://tenderkart.in/tender/0c73e884-57fc-43dd-b117-70e7725427fa) por 53.689,43 INR para 506 kg de Ø70 y Ø130 mm carece de estado de suministro comparable y no permite inferir la tarifa de ese volumen.

La [tarifa ABS de noviembre de 2026, p. 7](https://www.absacciai.com/wp-content/uploads/2026/10/Listino-Extra-Lega-Novembre-2026.pdf#page=7) fija 182 €/t de recargo para 1.7225 en la columna de palanquillas, barras, rollos y barras forjadas. Se sustituye únicamente el recargo HERSTA de 159 €/t sobre la misma base comercial de 750 €/t. El contraste de 932 €/t mezcla fechas y proveedores y no identifica diámetro ni tratamiento. No se suma el recargo al precio del INE, que ya incluye aleación.

Con el resto de parámetros de referencia, pasar de 909 a 932 €/t aumenta el coste en **1,08 €/preforma, 327.503,31 €/año y 1,09 €/pieza buena**. La alternativa resulta en 126,31 €/preforma, 38.329.088,37 €/año y 127,76 €/pieza buena. La referencia de 131,63 €/preforma se mantiene. Véase `/familias/ciguenal/preforma_conformada/contraste_recargo_barra`. Consulta del 12-12-2026.

## Bloque 2: Laboral de fabricación (`V300000`)

Cálculo reproducible en [`calcular_costes_laboral.py`](../scripts/fabricacion/calcular_costes_laboral.py) → `results/costes/costes-laboral-v300000.json` (consulta `2026-12-06`, contrastado con INE ETCL `6044`/`6061`). Cifras en **coste empresa anual (`2026`)**, sin antigüedad ni complementos variables.

### Parámetros internos de partida y base salarial/TGSS (Nivel 1 y Nivel 2)

La base de comparación `cov3` valora `89` puestos por turno en `5.640 h/año` de apertura. Los `80` directos del [reparto adoptado](../scripts/plantilla/reparto_u45.py) se imputan a culata, tapa y cigüeñal como `47/17/16`, con cuatro puestos de `REC-AL` asignados inicialmente a cada familia de aluminio (`/parametros_internos_nivel_1/puestos_turno`). La consolidación redistribuye el coste de esa recepción según su carga. La bolsa de planta recoge manutención residual, mantenimiento de turno, calidad, utillaje y coordinación. El cuarto mantenedor de `cov4` se valora en el [cierre de entrega](#coste-de-entrega-en-plazo-545-pzh-cov4-v300000). Las `4.944 h/año` de preventivo externo quedan en el [bloque 4.4](#bloque-44-mantenimiento-externo-repuestos-y-consumibles-v300000).

La equivalencia de nómina parte de `P_eq = n × H / (J × (1 − a))`, exige turnos completos de `8 h` sin superar `1.774 h/año` por persona y redondea hacia arriba por rol. La base toma `a = 0 %`. El [cuadrante nominativo](dimensionado-plantilla.md#cuadrante-anual-por-rol) comprueba además la cobertura de los relevos presenciales y las reservas.

Se aplica el **Convenio del Metal de Cuenca (`2025–2028`)** (BOP Cuenca n.º 27, `2026-03-04`, `J = 1.774 h/año` en `2026`, `22` días vacaciones, `3` pagas extras, plus grupo `243,75 d/año`, turnicidad `10 % SB`, nocturnidad `25 %` sobre `(núcleo + PG)/J` en `650,0 h/año`) y **TGSS `2026`** de **`33,45 %`** (`30,65 %` ordinaria incl. MEI `0,75 %` + `2,80 %` AT/EP Div. 29 `29.32`; todos los grupos entre bases mínima y máxima, solidaridad `0,00 €`). Los unitarios de empresa van de **`27.466,77 €/año`** (`6 II`) a **`32.365,58 €/año`** (`3`; peón `7`: `26.933,81 €/año`) en `#/coste_unitario_por_grupo_2026`.

### Coste laboral estimado, sensibilidades y límites (`results/costes/costes-laboral-v300000.json`)

La base central de comparación suma **`8.376.777,18 €/año`** para `292`
personas (`/totales_base_a0/central/total_planta`). Los desgloses por familia,
la bolsa indirecta y los extremos salariales están en `/totales_base_a0`.
Las sensibilidades por ausencias, AT/EP, jornada, redondeo y tercer conductor se
consultan en `/sensibilidades`. La tasa de AT/EP depende del CNAE-2025 comunicado
a TGSS. El contraste regional usa INE ETCL `6061` para Castilla-La Mancha
(`4T 2025`, `/contraste_etcl_no_adoptado`).

En el antecedente histórico, con la misma base salarial y jornada (turnos completos), el paso de `19` a `2` puestos por turno
en manutención reduce en `54` las personas en nómina y en `1.583.857,80 €/año`
el coste laboral central estimado. El contraste con la flota tripulada queda
en `#/contraste_escenario_tripulado_anterior`. El importe corresponde al
Bloque 2. Para decidir entre retráctiles se usa la [comparación con transporte horizontal común](costes-manutencion.md).

## Bloque 3: Energía (`V300000`)

El [cálculo reproducible](../scripts/fabricacion/calcular_costes_energia.py) publica `results/costes/costes-energia-v300000.json` con una referencia parcial a plena potencia durante dos fases cronometradas, para las `303.461` entradas anuales por familia:

- **OP-80, calefacción:** `96 kW` durante `4.500 s` térmicos por cesta de `36` cigüeñales. El techo de entradas entre 36 da `8.430` cestas, incluida la última parcial como ciclo completo: **`1.011.600 kWh/año`**. Los `540 s` auxiliares son carga y descarga; las tres unidades ya se reparten las cestas. La regulación durante la meseta está pendiente y la conexión puede superar los 96 kW publicados de calefacción.
- **CUL-03, secado:** ventilador de `2,2 kW` y calentador de `24 kW` durante los `60 s/pieza` de secado de la [ruta de culata](rutas-fabricacion.md), con las potencias del censo de maquinaria especial: **`132.511,30 kWh/año`**. Se supone plena potencia durante la fase; no se aplican los `200 s` del ciclo ni los `230 s` de cámara, y no se multiplica por las cuatro cámaras.

El total cuantificado es **`1.144.111,30 kWh/año` (`1.144,111 MWh/año`)**. Se aplica la banda IC (`500` a menos de `2.000 MWh/año`) de [Eurostat nrg_pc_205](https://ec.europa.eu/eurostat/databrowser/view/nrg_pc_205/default/table?lang=en), España, `2026-S1`, columna `X_VAT`, sin IVA ni impuestos recuperables, consultada el `2026-12-12`: **`0,1631 €/kWh`** y **`186.604,55 €/año`** para estas dos cargas. Los precios `X_VAT` por banda son IA `0,1286`, IB `0,2417`, IC `0,1631`, ID `0,1336`, IE `0,1177`, IF `0,0917` e IG `0,0777 €/kWh`; límites superiores excluidos `20`, `500`, `2.000`, `20.000`, `70.000` y `150.000 MWh/año`, respectivamente. `0,1604 €/kWh` corresponde a `I_TAX` de ID y no se aplica. La banda se selecciona con el total parcial, no con el de la planta. La estimación del resto de cargas, con su propia banda, está en los [costes complementarios](#costes-complementarios-del-cierre).

La **acometida parcial identificada** es `1.800 kW`, correspondientes a `50` VMC con `36 kW` de acometida base cada una. No representa la demanda ni la conexión total de la planta ni se convierte en consumo. Los `288 kW` de calefacción de los tres hornos son potencia instalada, no la potencia que multiplica cada cesta. La hipótesis de `6 kW` por punto para `28` vehículos físicos da `168 kW`; no es demanda y no se multiplica por las `5.640 h/año`. El cálculo de cargas, simultaneidad, potencia total de conexión y redes corresponde al proyecto de instalaciones.

La cobertura excluida del consumo cuantificado comprende:

- **CNC:** las VMC y `OP-20-1`, extractores y transportadores de viruta, husillos opcionales de `12.000 rpm`, cuartos ejes y aire comprimido. `OP-20-RES` no trabaja a la vez que `OP-20-1` y no suma consumo. El aire de `OP-20-1` (`113 l/min` a `6,9 bar`) y la corriente disponible a `220/440 V` no proporcionan potencia eléctrica utilizable a `400 V`. La consulta del `2026-12-12` en AENORmas de `UNE-EN 60034-1:2011`, apartados `5.5.3`, `4.2.1` y `4.2.6`, toma la potencia asignada del motor como potencia mecánica en el eje. `S1` y `S6` describen el régimen y no dan un factor para pasar de esa placa y del tiempo de corte a `kWh`. `ISO 14955-2:2018`, apartado `7.2`, exige integrar potencia medida; no está adoptada como UNE para este cálculo.
- **Maquinaria especial y auxiliares:** salvo las dos fases anteriores, quedan fuera las bombas y calentadores de baño de `CUL-03`, `TAP-03` (`8 kW`), los husillos, incluidos los de `7,5 kW`, aunque existan segundos de corte y por la misma `UNE-EN 60034-1:2011`; `OP-70`, cortadora (`3 kW`), iluminación del microscopio, extracción (`2,6 kW`), rangos, opcionales y el resto de equipos sin base de energía.
- **Recarga de manutención:** los `28` vehículos físicos, incluida la célula sin valoración, carecen de demanda eléctrica o base de energía.
- **Servicios de `U-45` y `SUP-08`:** alumbrado, climatización, fuerza general y compresor carecen de potencia utilizable. El límite de `20 kW` del office es un tope de incendio, no una carga. La sala de compresores con reserva redundante (`N+1`), la separación en tres circuitos de `SUP-05-06` y los SAI/protecciones de corte eléctrico ([suministros comunes](inventario-equipos-comerciales.md#acometidas-y-corrientes-residuales)) quedan excluidos sin coste cero hasta el proyecto de instalaciones y las ofertas de máquina (solo consta el consumo de aire de `OP-20-1` en el censo).

Las `5.640 h/año` son apertura del programa, no horas que puedan aplicarse a las potencias disponibles. Los valores de `10` o `25 W/m²` del CTE DB-HE3 no se aplican al taller industrial. `cos φ` sigue en `null` y no escala los kW. El resultado es una cota para las fases modeladas, no para el consumo total de planta. Consulta: `buscar_contexto.py --leer results/costes/costes-energia-v300000.json`.

## Bloque 4.1: Fábrica — Emplazamiento y nave (`V300000`)

Cálculo reproducible en [`calcular_costes_emplazamiento_nave.py`](../scripts/fabricacion/calcular_costes_emplazamiento_nave.py) → `results/costes/costes-emplazamiento-nave-v300000.json` (consulta `2026-12-06`). Cifras **sin IVA**, **sin coste financiero**, a nivel **total planta** (compra de `I-12` y obra nueva a medida).

### Parámetros internos (Nivel 1), CAPEX, LIS y límites (`results/costes/costes-emplazamiento-nave-v300000.json`)

- **Nivel 1:** parcela **`I-12`** en Tarancón (`RC 2748501WK0224N`, `79.281 m²`, **`4.520.000,00 €`**, `57,01 €/m²` LoopNet `2026-10-21`); edificación **`U-45`** (`193,0 × 125,2 m`, huella PB `24.163,60 m²` = **`23.203,60 m²`** nave `10,0–10,5 m` libres + **`960,00 m²`** PB `SUP-08`, más `1.440,00 m²` en `P2+P3` → **`2.400,00 m²`** `SUP-08` y **`25.603,60 m²`** totales); implantación **Tipo A base** (`44.151,20 m²` → **`19.987,60 m²`** exterior urbanizado con `274` plazas y **`4` muelles** (`2 IN + 2 OUT` en frentes de `12 m`) y `2` plazas de espera de pesados; sensibilidad de aparcamiento con `21.915,60 m²` de exterior / `334` plazas de turismos; las `4` esperas de pesados se recomiendan para incidencias en el [DES de muelles](distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com); resto parcela `35.129,80 m²` incl. reserva `6.562 m²`); referencia agregada informativa `900.000` buenas/año sin reparto.
- **CAPEX y anualización LIS (`Ley 27/2014` art. 12.1.a, `#/totales_planta_base/central`):** **CAPEX total planta = `20.710.817,55 €`** (`18.229.469,43–23.192.165,68 €`), con **`16.190.817,55 €`** amortizables (suelo `4.520.000,00 €` no amortizable; nave `U-45` COACM 2026 `11.332.081,35 €` al `3,0 %`; `SUP-08` `1.875.363,84 €` al `2,0 %`; urbanización Quostra 2026 `2.497.450,62 €` en `Pavimentos` `6,0 %`; `4` muelles `90.000,00 €` al `10,0 %`; ICIO Tarancón `3,00 %` = `395.921,74 €` capitalizado según NRV 2.ª PGC). **Amortización anual = `549.610,45 €/año`** (`442.072,96–657.147,95 €/año`; ref. informativa agregada `0,61 €/pieza`). El **AJD CLM (`1,50 %` = `67.800,00 €`)** queda fuera de CAPEX (`#/nota_ajd_clm_no_incluido_eur`).
- **Sensibilidades y contraste (`#/sensibilidades`, `#/contraste_mercado_no_adoptado`):** `Tipo A` cerrada (`+246.976,80 €` / `+14.818,61 €/año`), `6` muelles parcial (`+291.976,80 €` / `+19.318,61 €/año`), COACM sin `C_gp = 0,90` (`+1.504.489,56 €` / `+42.998,42 €/año`), `SUP-08` al `3,0 %` (`+19.226,42 €/año`), urbanización `Obra civil` `2,0 %` (`−102.416,46 €/año`) y períodos máx. LIS (`−279.728,34 €/año`). Cinco naves de mercado local (`97,44–755,01 €/m²`) quedan como contexto no adoptado por falta de superficie/altura.
- **Exclusiones:** acometidas exteriores, PCI/RSCIEI (`RD 164/2025`), geotécnico/cimentaciones, tasas `OF-02`/`OF-27` sin texto consolidado, honorarios técnicos (Ley `25/2009`), fiscalidad/notaría del suelo, suelo remanente y bloques `4.2`..`4.4`. Consulta: `buscar_contexto.py --leer results/costes/costes-emplazamiento-nave-v300000.json --pointer /totales_planta_base/central` (y `/sensibilidades`, `/trazabilidad_niveles`).
- **Fuentes (consulta `2026-12-06`):**
  - Nave: módulos [COACM 2026](https://www.coacm.es/files/documentacion/documentos/nvprem-2026.pdf), con contraste de [Quostra, naves](https://quostra.com/es-es/blog/coste-construccion-m2/coste-naves-industriales) y [EY, coste logístico 2026](https://www.ey.com/es_es/newsroom/2026/09/la-escasez-de-suelo-y-activos-modernos-marca-el-pulso-del-mercado-logistico-vasco).
  - Oficinas, urbanización y muelles: [Quostra, oficinas](https://quostra.com/es-es/blog/coste-construccion-m2/coste-oficinas-m2) y [Quostra, plataformas logísticas](https://quostra.com/es-es/blog/coste-construccion-m2/coste-plataforma-logistica). Los muelles se contrastan con el [pliego](https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=DjEymR3xYic6VHsypKuTeJHei%2BUXeNBEWc3d4WjSgDg47CaE2OlquJxJLsWgDQl60IarNAy6xwPP29YrmVtoawmjw8bCzvcAJWxxJP5L8SzVTD3T98KC0nSgQFM0q%2B5s&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D) y las [prescripciones técnicas](https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=I8DgCAoIscPUdciFiIjWj8KVsLM5ZHAY3RBeTFuapwfC4B24CJ67Ep4Cey3QI6MgcoObGEfM5OvxwCTJIrulekxYlU73B50KeLVGIXeAl8dt/o8fNevwsujgRzaBbugn&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D) de TRAGSA TSA0080831 (solo suministro).
  - Exteriores, precios de CYPE: [firme flexible](https://generadordeprecios.info/espacios_urbanos/Firmes_y_pavimentos_urbanos/Secciones_de_firme/Flexible/Firme_flexible.html), [rodadura](https://www.generadordeprecios.info/espacios_urbanos/Firmes_y_pavimentos_urbanos/Pavimentos_urbanos/Bituminosos/MPB010_Pavimento_de_mezcla_bituminosa_cont.html), [solera](https://generadordeprecios.info/obra_nueva/Revestimientos_y_trasdosados/Pavimentos/RSI_Sistemas_de_pavimentos_industr/RSI003_Solera_de_hormigon_de_alta_resisten.html) y vallado [simple](https://www.generadordeprecios.info/obra_nueva/Urbanizacion_interior_de_la_parcela/Cerramientos_exteriores/Mallas_metalicas/UVT010_Vallado_de_parcela__de_malla_de_sim.html) y [electrosoldado](https://www.generadordeprecios.info/obra_nueva/Urbanizacion_interior_de_la_parcela/Cerramientos_exteriores/Mallas_metalicas/UVT030_Vallado_de_parcela__de_malla_electr.html).
  - Amortización y activación: [Ley 27/2014, art. 12.1.a](https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328); [RD 634/2015, art. 3.2](https://www.boe.es/buscar/act.php?id=BOE-A-2015-7771); [PGC, NRV 2.ª](https://www.boe.es/buscar/act.php?id=BOE-A-2007-19884); [resolución del ICAC de 2013](https://www.boe.es/buscar/act.php?id=BOE-A-2013-2557).
  - Contrata, ICIO, AJD e IVA: [RD 1098/2001, art. 131](https://www.boe.es/buscar/act.php?id=BOE-A-2001-19995); [ordenanza n.º 18 de Tarancón](https://nuevaweb.tarancon.es/wp-content/uploads/2022/08/7.pdf) y su [modificación provisional de 2026](https://oficius.es/informacion-oficial/cuenca/2026-11-20/aprobacion-inicial-ordenanza-fiscal-no-18-reguladora-impuesto-construcciones-instalaciones-obras-icio-5R378R), que no cambia el tipo; [RDL 2/2004, art. 102](https://www.boe.es/buscar/act.php?id=BOE-A-2004-4214); [Ley 8/2013 de Castilla-La Mancha, art. 21](https://www.boe.es/buscar/act.php?id=BOE-A-2014-1368); [Ley 37/1992](https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740).
  - Exclusiones: [OF-02](https://www.tarancon.es/wp-content/uploads/2015/08/OF-02-TASA-LICENCIAS-URBANISTICAS.pdf), [OF-27](https://www.tarancon.es/wp-content/uploads/2015/08/OF-27-ORDENANZA-TASA-ACTUACIONES-URBANISTICAS.pdf) y [Ley 25/2009](https://www.boe.es/buscar/act.php?id=BOE-A-2009-20725).
  - Naves de mercado no adoptadas: [San Juan, Tarancón, 649 m²](https://www.habitaclia.com/comprar/industrial/tarancon/9c8aea9d-0e49-44f4-9fc2-8fa8ea166b19/d), [Antonio Machado, Tarancón, 305 m²](https://www.fotocasa.es/de/kaufen/geschaftsraum/tarancon/tarancon/187199823/d), [La Mancha Alta, Tarancón, 6.144 m²](https://www.habitaclia.com/comprar/industrial/tarancon/ddc00c1a-8920-4b46-84e9-03116f527a74/d), [Villares del Saz, 771 m²](https://www.pisos.com/comprar/nave_industrial-villares_del_saz_centro_urbano-62530607410_100500/), [Villares del Saz, 2.771 m²](https://www.pisos.com/comprar/nave_industrial-villares_del_saz_centro_urbano-66758274717_106100/).

### Patio oeste y vial PCI de I-12

El [plano AutoTURN](../data/emplazamiento/resultados/tarancon-autoturn-piloto.dwg)
de I-12 mide el patio oeste de `49 m` y el anillo PCI perimetral.

| Superficie medida en CAD | Área (m²) |
| --- | ---: |
| Patio junto a fachada, longitud `125,2 m` | 6.134,80 |
| Vial PCI | 5.061,03 |
| Pavimento común a descontar | 4,13 |
| **Unión de patio y vial PCI** | **11.191,69** |

El vial se mide entre sus dos bordes cerrados en CAD, con `6,0 m` en
recta y `7,2 m` en curva. La unión descuenta el pavimento compartido con el patio en la
esquina suroeste. Las cuatro esperas mantienen `20 × 4 m` nominales por
plaza. El total se redondea una vez calculada la unión.

Aplicando los precios unitarios de urbanización de `4.1` (`60/105/150 €/m²`
PEM), el factor de contrata `1,19` y el ICIO sobre PEM `0,03`, la
**estimación central del patio y el vial es `1.433.655,49 €`**
(`819.231,71–2.048.079,26 €`). Con la tasa de pavimentos del
`6 %`, equivale a **`86.019,33 €/año`** de amortización central
(`49.153,90–122.884,76 €/año`). Es un desglose orientativo de los
`11.191,69 m²` medidos. El presupuesto base de `4.1` ya incluye
urbanización mediante la caja de cribado. Para incorporar la geometría
CAD al presupuesto habría que recalcular la unión del exterior completo,
incluidas esperas, accesos, aparcamiento y protecciones.
[Cotas y alcance de AutoTURN](distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com)

## Bloque 4.2a: Fábrica — Maquinaria CNC general (`V300000`)

Cálculo reproducible en [`calcular_costes_maquinaria_cnc.py`](../scripts/fabricacion/calcular_costes_maquinaria_cnc.py) → `results/costes/costes-maquinaria-cnc-v300000.json` y `results/costes/censo-electrico-v300000.json` (`2026-12-07`, `HTTP 200`). Tarifas EUR publicadas adoptadas como **base neta B2B sin IVA** para equipos nuevos con `0 %` descuento de flota.

### Parámetros internos, comparadores y aclaración en `TAP-01` (Nivel 1 / Nivel 3)

- **Flota y programa (`U-45`):** **`52` máquinas compradas** (`45 CUL-01` = `8` bruto + `19` A + `18` cierres; `5 TAP-01`; `OP-20-1` y su reserva `OP-20-RES`), con `51` en marcha. La reserva entra en la inversión y no en la suma eléctrica; `300.000` buenas/año por familia en `5.640 h/año`; `CUL-01.5G` no exige `TSC`; `Haas VF-4SS` retirada previamente por envolvente (`Y = 508 < 650 mm`).
- **Comparador geométrico VMC (`Lagun L2000`) vs comparable económico (`Haas VF-6/40`) y `TAP-01`:** `Lagun L2000` (`2.000 × 820 × 820 mm`, `BBT40`, `8.000 rpm` base / opción `12.000 rpm`, `18,5/26 kW` S1/S6, ATC `30`, `56,08 m² ≤ 64,00 m²` en `U-45`) es el comparador geométrico unificado de plataforma en [inventario de equipos comerciales](inventario-equipos-comerciales.md#equipos-de-producción-y-auxiliares) para `CUL-01` y `TAP-01`. Al carecer de tarifa pública EUR viva (`HTTP 200`), se valora el **`Haas VF-6/40`** de Landré NL (**`desde 143.995,00 €`**, `1.626 × 813 × 762 mm`, `8.100 rpm` base, `22,4 kW` máx., ATC `30+1`, `113 l/min @ 6,9 bar`) exclusivamente como **comparable económico Nivel 3** (junto con `Haas HRT310` `228,60 mm` como comparador geométrico de 4.º eje `≥ Ø450 mm`). En **`TAP-01`**, el requisito de proceso (`~9.095 rpm` en primer mandrinado, sin requerir `18.000 rpm`) **exige la opción de husillo `12.000 rpm`** fijada en `inventario-equipos-comerciales.md`. El precio base solo cubre la configuración de partida.
- **Tornos `OP-20-1` y `OP-20-RES` (`Haas ST-30L`):** Landré NL (**`desde 104.995,00 €`**, plato `254 mm` y contrapunto hidráulico; `22,4 kW` máx., `Z = 1.587 mm`, `113 l/min @ 6,9 bar`), fuera de base `SRP-2`, luneta hidráulica y extractor.

### Base valorada, LIS, sensibilidades y censo eléctrico (`results/costes/costes-maquinaria-cnc-v300000.json`)

Con LIS `12,0 %` (`8,33` años) sobre `52` máquinas compradas (`#/totales_base`): **Culata (`45`) = `6.479.775,00 €` CAPEX / `777.573,00 €/año` (`2,59 €/pz`)**; **Tapa (`5`) = `719.975,00 €` / `86.397,00 €/año` (`0,29 €/pz`)**; **Cigüeñal parcial (`OP-20-1` y `OP-20-RES`) = `209.990,00 €` / `25.198,80 €/año` (`0,08 €/pz`)** → **Total `4.2a` = `7.409.740,00 €` CAPEX y `889.168,80 €/año`** (sin cociente sobre `900.000` piezas por alcance parcial del cigüeñal). Quedan fuera de base `5` bloques de opcionales/instalación (`#/complementos_4_2a/partidas`), sondas `WIPS` y `TSC` excluidos, portaherramientas en **`4.4`** y utillajes/`SUP-05-06`/maquinaria especial en **`4.2b`** (contraste USD `ST-30L` `110.441,79 €` no adoptado).

### Complementos de las 52 máquinas (Nivel 3, 12-12-2026)

| Partida | CAPEX adicional (€) | Amortización al 12 % (€/año) |
|---|---:|---:|
| 37 cuartos ejes, sin puente | 1.429.769,90 | 171.572,39 |
| 13 VMC (CUL-01-BRUTO y TAP-01), husillo de 12.000 rpm | 122.043,26–143.580,30 | 14.645,19–17.229,64 |
| OP-20-1 y OP-20-RES, provisión, luneta y extractor | 55.919,52–57.760,29 | 6.710,34–6.931,24 |
| Montaje y arranque de 52 máquinas | 107.120,00–214.240,00 | 12.854,40–25.708,80 |
| **Complementos valorados (parcial)** | **1.714.852,68–1.845.350,49** | **205.782,32–221.442,06** |
| **Base más complementos valorados (parcial)** | **9.124.592,68–9.255.090,49** | **1.094.951,12–1.110.610,86** |

La reserva se compra con el mismo equipamiento que `OP-20-1`. Sin luneta ni extractor no podría sustituirlo en una avería.

Se mantienen las sensibilidades sobre la base. Se amortiza la suma del CAPEX de las filas, con posible diferencia de un céntimo frente a sumar cuotas redondeadas. Se usan precios de equipo nuevo antes de impuestos, sin actualización ni descuento de flota, al cambio del bloque de 1,0865 USD/EUR. Las referencias comerciales se consultaron el 12-12-2026. Los extremos expresan diferencias de fecha, modelo y alcance, sin acreditar compatibilidad ni oferta en España.

- **Cuarto eje.** La altura de 228,6 mm de la HRT310 sirve de contraste. Para el plato se toma la [HRT450](https://www.haascnc.com/machines/rotaries-indexers/rotary-tables/models/hrt450.html) de 450 mm y centro a 292,10 mm; cumple ambas cotas mínimas y desplaza el eje 63,50 mm respecto a la HRT310. La caja conceptual de [CUL-01.3](rutas-fabricacion.md#culata) mide 700 × 360 mm y Z = −60…100 mm en coordenadas de pieza. El montaje de estudio apoya la caja sobre A en Z = −60 mm. Con A centrado en el ancho a Z = 0, el radio sería de 205,91 mm y quedarían 86,19 mm hasta la mesa sin subplaca. Retirar verticalmente el frente 300 mm respecto a A exige situarlo a 592,10 mm sobre la mesa antes de contar la herramienta. La geometría del puente y la posible subplaca siguen pendientes. Se suman [3.195 USD de accionamiento y cableado](https://sales.haascnc.com/sites/default/files/baq-files/baq_100125_64a82cf3efec6.pdf#page=2), 1.895 USD de contrapunto de una [oferta de julio de 2023, Canadá en USD](https://sales.haascnc.com/sites/default/files/baq-files/baq_100286_64aed0c42deb3.pdf#page=2) y un único precio de mesa de 36.895 USD del [configurador Haas](https://www.haascnc.com/build-and-price.html/), el vigente. La conversión usa el cambio de contado de 1,0865 USD/EUR, como exige la [NRV 11.ª, apartado 1.1, del PGC](https://www.boe.es/buscar/act.php?id=BOE-A-2007-19884#a11) para las transacciones en moneda extranjera. La [guía VF-6/40](https://www.haascnc.com/pre-install-guide/vf-6-40) advierte de montaje alternativo. El puente y la posible subplaca se valoran aparte mientras no se confirme el montaje.
- **Carreras.** En el [montaje de CUL-01.3](rutas-fabricacion.md#culata) se recorren 463,5 mm en X y se separan 194,4 mm en Y los centros de las dos pasadas. Tras indexar a ±90°, el plano terminado de Y = ±90 mm queda a 382,10 mm sobre mesa. Los 50 mm de cuerpo, 60 de cuello y 60 de porta sitúan la nariz a 552,10 mm en corte y a 762,10 mm con el frente aparcado a 300 mm del eje, 59,17 mm por encima de los 240,83 mm que barre la caja. El desplazamiento es de 210 mm. El [plano Lagun L2000, pp. 14–15](https://www.lagunmachinery.com/datos/subfamilia/documento3/centros_3_ejes_3_axes_centres.pdf#page=15) permite 200–1.020 mm y deja **257,90 mm** para aumentos combinados de altura del montaje y vuelo. La [VF-6/40](https://www.haas.co.uk/machines/vf-6-40/) admite aproximadamente 102–864 mm y la [VF-6/50](https://www.haascnc.com/machines/vertical-mills/vf-series/models/large/vf-6-50.html) 127–889 mm. A igualdad de montaje les quedan 101,90 y 126,90 mm. El requisito anterior de 800 mm procedía del aparcamiento a 500 mm; con 300 mm la VF-6/40 de la base cubre el lateral sin suplemento de Z. En CUL-CIERRES se supone la misma caja invertida sobre el eje e inclinada ±8°. Su punto más alto queda a 183,50 mm del eje, dentro de los 240,83 mm del lateral, y el corte cae siempre por encima del eje, así que el límite inferior no actúa. Con el parque a 300 mm, la VF-6/40 admite herramientas de hasta 271,90 mm desde la nariz (864 − 292,10 − 300). El [perfilador de cajas](rutas-fabricacion.md#acabado-de-las-ocho-cajas-con-perfilador-especial) termina su portapinzas a 100 mm de la punta (40 de salida y 60 de portapinzas), y deja 171,90 mm para la unión a máquina, que el diseño sitúa detrás. La broca Ø5,8, el escariador y la fresa Ø20 solo tienen definida la salida, y su portaherramientas tendrá que quedar dentro de esa cota.
- **Puente con apoyo exterior.** El [plano del Stallion 12-48](https://www.trunniontable.com/_files/ugd/d314d4_77c3c39e2e4346f59244d3d5f833bd13.pdf) permite elegir longitud hasta 1.219,2 mm y sitúa la superficie de montaje sobre el eje de giro. El apoyo exterior se adapta a la altura de centro del divisor. Para 700 mm de longitud, los 304,8 mm de ancho dejan sobresalir 27,6 mm de caja por lado. Si la cara inferior del útil (Z = −60 mm) apoya en ese plano y el ancho se centra, la esquina extrema queda a 180 mm en horizontal y 160 mm en vertical del eje. El barrido de la caja alcanza 240,83 mm de radio, con 51,27 mm hasta la mesa sin subplaca y 59,17 mm hasta el frente retirado. Se requiere un diámetro libre de 481,66 mm para la caja. Con la HRT310 quedarían −12,23 mm respecto de la mesa. El diámetro del plato no determina el espacio libre. En el [montaje de estudio](rutas-fabricacion.md#culata), los apoyos y la preforma quedan dentro del ancho de la placa: el voladizo es solo de la caja conceptual y no requiere subplaca. Las bases disponen de 40 mm de altura y hasta Ø144,8 mm sin margen lateral. El [separador Würth 449858 40](https://eshop.wuerth.de/Steel-spacer-stud-STUD-SPCE-ST-I-E-WS13-A2K-M8X40-16-14/449858%2040.sku/en/US/EUR/) coincide en altura, pero el fabricante lo destina a fijaciones eléctricas y electrónicas. Se descarta para valorar el apoyo de mecanizado. El plano del puente tampoco especifica roscas en los tres centros. Con la HRT450 a la derecha, la envolvente del divisor deja 70,8 mm hasta las bridas y 110,8 mm hasta la herramienta. Faltan el perfil del apoyo exterior, las fijaciones, las masas y el par de indexado.
- **Inversión condicionada al montaje.** [Martin](https://www.trunniontable.com/trunniontables/stallion-12-48) publica 14.800 USD por puente y 3.000–3.425 USD para placas base opcionales, consulta del 12-12-2026. Se conserva el precio sin descuento por acortar la mesa. Si el apoyo dibujado viene incluido y sustituye al contrapunto, se descuentan 1.895 USD por unidad. Los 37 puentes netos añaden **439.470,78 € y 52.736,49 €/año**. Una opción de placa por máquina añadiría otros 102.162,91–116.635,99 € y 12.259,55–13.996,32 €/año. El catálogo no detalla la composición del suministro ni el número de placas por opción. Desde el extremo bajo sin placa hasta el alto con placa, el escenario de 4.2a suma **9.564.063,46–9.811.197,26 € y 1.147.687,62–1.177.343,67 €/año**. Se publica aparte en `/complementos_4_2a/sensibilidad_puente_no_incluido`, sin añadirlo a la tabla ni atribuirle el suplemento de Z o ATC.
- **VMC y ATC.** El configurador da 176.995 USD para VF-6SS frente a 164.995 para VF-6/40. Se traslada la diferencia de 12.000 USD, o 10.200 con la promoción del 15 % en ambos modelos. Incluye otras mejoras SS y puede sobrevalorar el husillo. El [sinfín figura de serie](https://sales.haascnc.com/sites/default/files/baq-files/baq_101605_64d24c7156708.pdf#page=1). La opción se imputa solo a CUL-01-BRUTO (CoroMill Dura a 12.000 rpm) y TAP-01 (~9.095 rpm); CUL-01-A llega a 6.366 rpm y CUL-01-CIERRES a 4.390, dentro de los 8.100 rpm de serie. Con el aparcamiento a 300 mm no hacen falta ni elevación de columna ni mayor carrera Z. La [ficha de la VF-6/40](https://www.haas.co.uk/machines/vf-6-40/) da 22,4 kW máximos y 122 Nm a 2.000 rpm. La [curva del husillo de serie](https://haascnc.com/content/dam/haascnc/productivity/spindles/torque-chart-jpg/torque-chart-machine-pdp-binder-/VF-40T%20Series%20Binder.pdf#page=1) da, al 200 % de carga, unos 121 Nm y 25 kW a 2.000 rpm; el valor continuo es la mitad (61 Nm). El desbaste Ø125 de CUL-01.2 pedía 76,5 Nm a 2.030 rpm y se redujo su avance para ajustarlo a ese par, de modo que el husillo de serie cubre CUL-01 sin una máquina mayor.
- **Envolvente de cambio de TAP-01.** El [BIG-PLUS BBT40-FMB38.1-60, A123](https://cdn1.npcdn.net/userfiles/26173/attachment/5736021/20250804023022_5bccae35bff279fdba1fb8ed9b66f154/Vol.14_big_general_catalog_en.pdf#page=176) ofrece doble contacto BBT40 y un piloto de Ø38,1 mm, del mismo diámetro nominal que el alojamiento de la [RA200-114R38-13M](rutas-fabricacion.md#tapa-de-culata). Con 60 mm de vuelo y 2,3 kg de portafresa, más 63 mm y 2,95 kg de fresa, resultan 123 mm y 5,25 kg sin plaquitas. Las diez [RCKT 13 04 00-WM H10F, ref. 5740406](https://toolcentre.co.za/rckt-13-04-00-wm-h10f) pesan 6,2 g cada una. Con ellas se alcanzan 5,312 kg. Frente a los límites de la [L2000](https://www.lagunmachinery.com/en/l-2000/ficha-producto) quedan 177 mm de longitud, 2,688 kg para los elementos restantes y 23 mm de diámetro con posiciones alternas (DCX 127 mm). Las 2.116 min⁻¹ de planeado quedan por debajo de las 14.000 de la fresa y las 8.000 de serie. Se mantiene el ATC de serie como hipótesis. Falta cotejar la zona de interferencia del brazo (K = 45 mm), el perno de retención y la fijación de la fresa (piloto de 26 mm, chavetas de 15,9 × 9 mm, tornillo MBA-M20 incluido con cabeza Ø50 × 14 mm según A121 y brida mínima Ø71 mm).
- **Paso junto al amarre.** En el [útil de estudio de TAP-01](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación), la fresa y su árbol, como prisma del DCX sobre el arco abierto de 80 mm, no solapan con brazos, guías ni apoyos, con 4,0 mm de holgura mínima en planeado. Los rápidos en z = 55,641 mm pasan a 2,36 mm del útil. Queda pendiente el barrido CAM con el conjunto real.
- **Torno.** El [SRP-2](https://haascnc.com/reference-container/Technical-Details/Options/product-options/srp-2.html) prepara el montaje hidráulico. Se toman 7.495 USD de la [lista histórica estadounidense Haas reproducida en 2017, SRP-2](https://anyflip.com/xmsn/sndi/basic/301-350), de otra configuración y con especial incertidumbre por antigüedad. Se suma el paquete de luneta [Samchully STA-2C para ST-30](https://samchullyworkholding.com/HA-STA2-002/) a 17.588,28 USD como referencia de catálogo sin disponibilidad garantizada. Haas incluye la plataforma y la alimentación hidráulica hasta la zona de trabajo. El paquete Samchully aporta luneta, soporte, bomba de lubricación, regulador y conexiones. Su precio estadounidense incorpora un recargo arancelario del 10 %, que se conserva al trasladar la tarifa. Falta acreditar el acoplamiento al puesto y el intervalo de diámetros de trabajo. La cinta toma 5.295–6.295 USD de las ofertas de 2023 para [ST-30](https://sales.haascnc.com/sites/default/files/baq-files/baq_102750_64f0fb9a37067.pdf#page=2) y [ST-35L](https://sales.haascnc.com/sites/default/files/baq-files/baq_98780_647a0ce6b030b.pdf#page=2) para cubrir la diferencia de bancada. El contrapunto ya está en la base.
- **Servicios.** Se imputa una jornada de posicionamiento y montaje, dos si se separan colocación y nivelación, y media jornada de arranque compartida entre dos equipos o una completa. [CEMTEC, tarifas europeas de 2024, §3.2](https://www.cemtec.at/wp-content/uploads/2024/08/General-Conditions-for-Technical-Services-CEMTEC_2024.pdf#page=4) cobra 1.330 y 1.460 €/día respectivamente. Es servicio industrial genérico. Quedan fuera los portes, la descarga, los permisos, el desplazamiento de técnicos y la obra civil. Las [condiciones generales de Landré, art. 3.1](https://landre.nl/wp-content/uploads/2021/11/FPT-VIMAG-algemene-verkoop-leverings-en-dienstverleningsvoorwaarden-2021.pdf) excluyen del precio embalaje, transporte, carga, descarga, seguro, colocación, instalación y montaje; no mencionan arranque ni formación. Se presupuestan montaje y arranque por separado mientras [HFO Spain](https://www.haascnc.com/HFO/HFO-Spain/about.html) no confirme su inclusión.


Sensibilidades (`#/sensibilidades`): `18` años (`1/18` → `411.652,22 €/año`), multi-turno `RD 634/2015` art. 4.2 (`56/225` → `1.844.201,96 €/año`, cota superior `24 h/día` frente a utilización `82,50 %` en `OP-20-1`, excluye uso continuado y sujeta a `LIS art. 11.3`). Se retiraron las CORMAK MILL1470 y MILL 1780: no alcanzan las rpm de `CUL-01-BRUTO` y `TAP-01` ni la potencia de `CUL-01-A`. `TSC`, `4.º eje CUL-BRUTO` y descuento de flota quedan sin evaluar por falta de tarifa pública EUR viva (`Haas VR-8` `364.995 €` solo contexto sobredimensionado).

El **censo eléctrico inicial** (`results/costes/censo-electrico-v300000.json#/resumen_parcial_bloque_4_2a`, excluyendo `OP-20-RES`) suma **`925,0 kW S1`** (`1.300,0 kW S6`) de husillo y **`1.800,0 kW`** de acometida base FANUC (`50` `Lagun L2000`), más **`22,4 kW máx.`** y **`113,0 l/min @ 6,9 bar`** en `OP-20-1`, con parámetros de Energía en `null` y periféricos pendientes (`50` extractores, `13` husillos `12.000 rpm`, `37` 4.º ejes, aire VMC y FLA `400 V` del torno). Consulta: `buscar_contexto.py --leer results/costes/costes-maquinaria-cnc-v300000.json --pointer /totales_base` (y `/sensibilidades`, `censo-electrico-v300000.json --pointer /resumen_parcial_bloque_4_2a`).

## Bloque 4.3: Estanterías y manutención interna (`V300000`)

La estimación de Nivel 3 es una **base parcial de equipos**. El [script de cálculo](../scripts/fabricacion/calcular_costes_estanterias_manutencion.py) publica las cifras en `results/costes/costes-estanterias-manutencion-v300000.json` y el censo en `results/costes/censo-electrico-manutencion-v300000.json` (consulta `2026-12-10`). Las fuentes y los límites de cada comparable están en este documento. Lo que no tiene tarifa pública, o no tiene un factor de catálogo estable, queda fuera del total.

La lectura de los equipos valorados es **`2.697.133,33 €`** sin IVA (`mín. 2.688.331,33` – `máx. 3.220.118,33`). La estantería reparte los `379,00 €` del módulo adicional BITO de `2,50 m` entre las `6` posiciones de la ficha (`ALM-ENT` `80.853,33 €`, `ALM-PT` `306.990,00 €`): incluye estructura, largueros y anclajes, y no acredita la configuración `5N` ni la coronación de `8,70 m`. Los montantes TOPREGAL PR9000 publicados a `2,5 / 3 / 3,5 m` suben `13 €` y luego `28 €` por cada `0,5 m`, con IVA; ese salto no es un coeficiente y el rango del catálogo acaba en `7,5 m`, así que no se extrapola hasta `8,70 m`. Un lote usado BITO P25 de `8,40 m` se anuncia a `3.920 €` sin IVA por `30,8 m` lineales (`127,27 €/m`); no se adopta porque es ocasión, no cubre `8,70 m` ni los huecos del diseño, y el montaje va aparte. Los vehículos valorados son la retráctil tripulada KPC a `34.228 €` para los `5` de almacén (batería de plomo y cargador incluidos; sin suplemento de automatización ni placa de la configuración ofertada), el MiR1200 a `137.025 €` para los `14` de taller y el MP2000 a `30.000 €` para los `2` del eje térmico. El MP2000 publica `2.000 kg`, por encima de la cesta de `1.500 kg`, y no acredita la cesta, el horno ni la integración. Para los seis vehículos de célula y su reserva se toma el [Pudu T300 de Esomos](https://tienda.esomos.com/producto/pudu-t300/) a 17.000 €/ud sin IVA (consulta del 12-12-2026), 119.000 € en total. Sus 300 kg nominales dejan 269,15 kg para soporte y accesorios tras descontar dos culatas de 15,4235 kg. Se usa el vehículo estándar como comparable de transporte. La tara real, la adaptación al soporte de 0,7 × 0,6 m, la elevación y la transferencia siguen sin validar y los accesorios no se valoran. El residual de lectura son `2` contrapesadas a `20.400 €` (la tercera, adoptada después, se suma en el [cierre P08](#cierre-conjunto-de-u-45-para-v300000) y eleva la inversión a `2.717.533,33 €`), entre `15.999 €` y `24.900 €`. La cota baja es la EP TVL151, con batería de litio y cargador integrado; la de `1.300 €` no se usa.

Las partidas del CAPEX se amortizan al `10 %`: **`269.713,33 €/año`**, incluidos `4.080,00 €/año` de los equipos residuales. La licencia AMS 2.0, suponiendo la misma tarifa por vehículo también en célula, suma **`83.760,88 €/año`** (`2.991,46 €` por cada uno de los `28` vehículos con tarifa) y no entra en el CAPEX ni cubre la puesta en marcha. Contenedores y bastidores no se compran a nombre de la planta. Quedan fuera del total, sin cifra: montaje, protecciones y señalización; estaciones `P&D`; integración y puesta en marcha `FMS/RCS`; batería o cargador que la tarifa del vehículo no incluya; y la sala de plomo-ácido, porque el layout no fija su superficie y no se multiplica por ella el €/m² de la nave del bloque 4.1. El *renting* financiero no forma parte de este total. La amortización de los `28` vehículos con tarifa (`226.849,00 €/año`), cinco de ellos al precio de una retráctil tripulada, y su licencia suman `310.609,88 €/año`. La comparación histórica con 19 puestos por turno queda en el cálculo de referencia. Para valorar el almacén se sustituye por el [contraste de flotas y relevos](costes-manutencion.md), que mantiene el transporte horizontal automático. El importe de las cinco retráctiles tripuladas debe sustituirse por el de las autónomas antes de reconocer ahorro. Estanterías y residual se tratan como comunes y quedan fuera del contraste. El censo no fija la potencia instalada; deja la hipótesis de un punto de `6 kW` por cada uno de los `28` vehículos físicos del diseño (`168 kW`, incluida la célula, sin estimar demanda). La energía en €/año queda en el bloque 3. Muelles, conductores, utillajes de proceso y mantenimiento siguen en sus bloques.

Como sensibilidad financiera, se toma exclusivamente el CAPEX valorado de `2.697.133,33 €`, en `10` cuotas anuales vencidas constantes, sin entrada ni valor residual. Se aplica el `3,25 %` anual del interés legal fijado por la [Ley 31/2022, disposición adicional 42](https://www.boe.es/eli/es/l/2022/12/23/31), de 23 de diciembre de 2022, para 2023: es una referencia histórica, no una oferta ni una afirmación del tipo vigente. La cuota orientativa es `320.233,53 €/año`: devuelve un principal medio de `269.713,33 €/año` y contiene `50.520,20 €/año` de intereses medios (`505.202,00 €` en total). La devolución del principal y la amortización contable no son costes adicionales que deban sumarse. La cuota no cubre mantenimiento, licencia, accesorios de célula, montaje, protecciones, señalización, P&D, FMS/RCS, sala de plomo-ácido ni batería o cargador no incluidos en la tarifa.

Las variaciones técnicas se valoran con las tarifas adoptadas. La carga de oportunidad del `15 %` y disponibilidad del `95 %`, sin cambio de flota; carga del `20 %`, `+1` MiR y `+137.025 €`; márgenes separados, `+2` y `+274.050 €`; estrés, también `+2` MiR y `+274.050 €`; sin reserva física, `−5` vehículos, incluida una unidad de célula (−355.278 € en conjunto). El pool de almacén reduce `1` retráctil (`−34.228 €`, con envolvente `−137.025` a `−34.228 €`); separar portacargas de taller añade `3` vehículos (`+411.075 €`); el refuerzo dedicado de célula añade `2` físicos (+34.000 €). La reserva compartida Fe/térmico reduce de `28` a `27` físicos y de `5` a `4` reservas; como el dato técnico no identifica el vehículo retirado, el delta es `−137.025 €` si es un MiR o `−30.000 €` si es un MP2000. Son sensibilidades independientes, no cambios simultáneos de la base.
**Referencias no adoptadas** (consulta `2026-12-10`): [TOPREGAL PR9000](https://www.topregal.com/en/pallet-racks/10-3-m-pallet-rack-pr9000-80-cm-deep-5-m-high-5-levels-for-66-euro-pallets.html) oferta `66` plazas por `2.979,90 €` sin IVA y montaje a consultar; sus bastidores de `5 m` no son la coronación de `8,70 m`. Los [montantes sueltos PR9000](https://www.topregal.es/es/estanterias-pales/tipo-pr9000/piezas-sueltas-y-accesorios/estanterias-de-paletizacion-pr9000-montantes/) no dan un €/m constante. El [lote usado BITO P25 de 8,40 m](https://www.werktuigen.nl/30%2C80+lfm+bito+p25+12+palettenregal-h+8%2C40+m+%7C+t+1%2C10+m+%7C+2.700+kg%2Ffach/wt-232-95471) queda fuera del total por las razones ya dichas. [Toyota RAE160-250](https://toyota-forklifts.eu/automated-solutions/automated-warehouse-trucks/) anuncia hasta `11 m` y `2,5 t` sin tarifa. Una KPC de `8 m` en [MagMag](https://magmag.pt/en/forklifts/kpc-fbr20-8-electric-retractable-stacker) figura a `38.319 €` con impuestos; no sustituye la tarifa neta de `34.228 €` ni aporta el suplemento de automatización. El [T150](https://www.rh-bots.com/robots/t150/) queda fuera del total por su menor margen de carga (150 kg nominales) y la falta de tarifa de elevación. Un transportador de rodillos no se adopta como estación `P&D`.

La [tabla de amortización de la AEAT](https://sede.agenciatributaria.gob.es/Sede/impuesto-sobre-sociedades/que-base-imponible-se-determina-sociedades/amortizaciones.html) y el artículo 12.1.a de la LIS clasifican aquí las estanterías como mobiliario de almacén (`10 %` máximo lineal; período máximo `20 años`) y los vehículos como transporte interno (`10 %`). Las baterías incluidas en KPC, Torkka y TVL151 forman parte del vehículo, sin activo separado; MiR y MP2000 no tienen partida propia de batería. La licencia anual es un gasto, no una adquisición de software amortizable. La [NTP 617 del INSST](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/18-serie-ntp-numeros-611-a-645-ano-2003/ntp-617-locales-de-carga-de-baterias-de-acumuladores-electricos-de-plomo-acido-sulfurico) describe el local de carga y no da superficie ni precio. La rentabilidad queda condicionada a acreditar servicio equivalente y valorar las partidas excluidas en P06.

## Bloque 4.2b: Maquinaria especial y auxiliares (`V300000`)

El [cálculo reproducible](../scripts/fabricacion/calcular_costes_maquinaria_especial.py) publica `results/costes/costes-maquinaria-especial-v300000.json` y el censo independiente `results/costes/censo-electrico-maquinaria-especial-v300000.json`. Se valoran las 28 máquinas del parque y cuatro auxiliares compartidos para 300.000 piezas buenas por familia y 5.640 h/año. Los precios de Nivel 3 consultados el 12-12-2026 aproximan la adquisición de maquinaria nueva. Las capacidades y exclusiones técnicas siguen en el [inventario de equipos](inventario-equipos-comerciales.md). El censo eléctrico del 11-12-2026 conserva sus referencias técnicas, independientes de los comparables económicos.

La estimación suma **9.913.687,50 € de CAPEX y 1.189.642,50 €/año de amortización** al 12 % del [artículo 12.1.a de la LIS](https://boe.es/buscar/pdf/2014/BOE-A-2014-12328-consolidado.pdf). Se redondea el unitario a céntimos antes de multiplicar. Las 26 máquinas incorporadas suman 9.681.593,50 € adicionales. Se suponen importes industriales netos donde la fuente no separa impuestos. Los importes no incluyen una provisión general de transporte, instalación o integración en España.

| Puesto | Uds. | €/ud | CAPEX (€) | €/año |
|---|---:|---:|---:|---:|
| CUL-03 | 4 | 173.580,98 | 694.323,92 | 83.318,87 |
| TAP-03 | 1 | 173.580,98 | 173.580,98 | 20.829,72 |
| OP-30–50 | 4 | 275.750,02 | 1.103.000,08 | 132.360,01 |
| OP-60/110 | 3 | 271.995,00 | 815.985,00 | 97.918,20 |
| OP-70 | 2 | 127.117,25 | 254.234,50 | 30.508,14 |
| OP-80 | 3 | 45.760,00 | 137.280,00 | 16.473,60 |
| OP-90 | 4 | 1.470.300,89 | 5.881.203,56 | 705.744,43 |
| OP-100 | 2 | 104.995,00 | 209.990,00 | 25.198,80 |
| OP-120 | 3 | 173.580,98 | 520.742,94 | 62.489,15 |
| OP-130 | 2 | 50.621,26 | 101.242,52 | 12.149,10 |
| Auxiliares compartidos | 4 | Según equipo | 22.104,00 | 2.652,48 |

Sin repartir los auxiliares, corresponden 0,28 €/pieza buena de culata, 0,07 de tapa y 3,61 de cigüeñal. Para los precios en rupias y libras se usa el [cambio del 11 de agosto de 2023, DOUE C 285/02](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ%3AC%3A2023%3A285%3AFULL), 91,097 INR y 0,86415 GBP por euro, último día hábil antes de la fecha de conversión de Happy Forgings. Se mantienen los importes nominales, sin atribuirles vigencia comercial en España.

- **Fresado, inducción y rectificado.** El [folleto de Happy Forgings de agosto de 2023, pp. 109–111](https://happyforgingsltd.com/wp-content/uploads/2023/09/Happy-Forgings-Limited-DRHP-Filing-August-14-2023.pdf#page=109) desglosa ofertas de cinco máquinas por modelo para líneas de cigüeñales. Se toma el unitario publicado de cada fila, con embalaje y expedición. La fila 10 corresponde a la fresadora CNC de muñequillas BFW (25,12 millones INR), la 11 al temple por inducción en cuba (11,58 millones) y la 18 a la Fives Landis LT2He de 1.400 mm y dos cabezales (133,94 millones). Las ofertas vencieron en 2024. La fresadora solo representa la operación dominante del centro combinado, con riesgo de infravalorar el torneado en amarre continuo. No se ha acreditado la inclusión del enfriador y la extracción de OP-70 ni el filtrado CBN de OP-90. El doble cabezal y la longitud de la rectificadora pueden elevar el precio frente a una configuración específica para 732,7 mm.
- **Taladrado.** El [UMC-1250 de Landré](https://www.landre.nl/en/verspaning/freesmachines/verticale-freesmachines/haas-umc-serie/) parte de 271.995 € con cinco ejes y recorridos de 1.270 × 762 × 711 mm. Se toma por la posibilidad de orientar la pieza, fresar asientos y taladrar en dos programas sobre los mismos tres equipos. No se garantiza el acceso, la presión de refrigeración ni la cuna. Se descarta el [XL-2000-NC adjudicado en Vietnam](https://dauthau.asia/en/result/awarded-contractor/package-no-01-buy-cnc-deep-hole-drilling-machine-01-spindle-921140.html), cuyo mínimo de 10 mm excede los 5 mm de OP-60.
- **Revenido.** El [LAC VKNC 2000/65, referencia 610742](https://eshop.lac.cz/forced-convection-bogie-hearth-furnace-vknc-up-to-650-c/?variantId=1782) se publica a 45.760 € sin IVA, con carro de 2.000 kg, 2.000 L y 74 kW. Se utiliza el escalón más próximo al horno de 2.200 L y 96 kW. El siguiente, 3.600 L a 58.870 €, añadiría 39.330 € en tres unidades. El precio no garantiza uniformidad a 150–180 °C ni el ciclo con cesta.
- **Lavado.** [Riley, MecWash Midi 400, p. 2](https://files.rileysurfaceworld.co.uk/live/machines2/32129.pdf#page=2) estima en al menos 150.000 GBP la reposición nueva de una máquina de ocasión, con 850 L de lavado, 650 L de aclarado, ultrasonidos y secado. Se usa ese umbral sin fecha de oferta como referencia común por cámara, sin multiplicar por los litros. Es una aproximación débil para el baño mayor de CUL-03 y el lavado dirigido a presión de OP-120. Puede sobrevalorar TAP-03. No incluye adaptación a las cunas ni prueba de limpieza.
- **Equilibrado.** [Shanghai Jianping, ficha de corrección automática de cigüeñales](https://jp-balance.goldsupplier.com/product.html) anuncia 10.000–100.000 USD por conjunto, sin fecha ni configuración contractual. Se toma el punto medio de 55.000 USD al cambio de 4.2a. Los límites desplazan el CAPEX de las dos máquinas en −82.834,78 y +82.834,80 €. El catálogo no prueba la repetibilidad ni el ciclo de corrección radial.

Las dos `OP-100` usan el [Haas ST-30L](https://www.landre.nl/verspaning/draaibanken/haas-st-serie/haas-st-30l/) como comparable económico Nivel 3: `209.990,00 €`, `25.198,80 €/año` y `0,08 €/pieza buena` de cigüeñal, con alcance parcial. No es otra `OP-20` ni una selección del proceso. El contrapunto hidráulico programable es equipo de serie. El puesto amarra con pinzas protegidas sobre apoyos rectificados de `Ø64 mm` y acaba `726,70 mm`; la tarifa «desde» no incluye esas pinzas ni la luneta.

En bolsa de planta, sin reparto ni coste por pieza, se incluyen un [rugosímetro Mitutoyo SJ-310](https://www.schut.com/NL/en/res/mitutoyo_eoy_promotion_brochure.pdf) a `3.999,00 €` netos, una estación de metalografía formada por la [cortadora INSIZE MLP-CM86](https://organametrisis.gr/en/products/mlp-cm86-mhxanhma-kophs-metallografias) (`4.357,00 €`) y el [microscopio KERN OLM 170](https://www.kern-sohn.com/shop/es/productos/instrumentos-opticos/microscopios-metalurgico/tolm-170-a/) (`3.000,00 €`, más envío no estimado), y un [presetter MCONTI LEADER plus](https://www.otelo.fr/banc-prereglage-connecte-tres-haute-precision-leader-plus/mconti-leader-plus-48374040/SF-ID-00114101/ref-1467895979375.html) (`10.748,00 €` sin IVA; la [ficha alemana](https://www.otelo-werkzeug.de/produkte/hochprazises-werkzeugvoreinstellgerat-leader-plus-mit-pcanbindung/mconti-1467895979323-skg.html) muestra el mismo neto). Los dos equipos de metalografía son una hipótesis para una estación, sin prensa, pulidora ni reactivos; el presetter es uno compartido, no uno por turno, y el personal sigue en el Bloque 2.

Las sensibilidades independientes usan los coeficientes ya importados del Bloque 4.2a. El período máximo LIS de `18` años da `550.760,42 €/año` (delta `−638.882,08 €/año`). La sensibilidad multi-turno del [RD 634/2015 art. 4.2](https://www.boe.es/buscar/pdf/2015/BOE-A-2015-7771-consolidado.pdf) aplica el coeficiente `56/225` como cota superior bajo la misma hipótesis de `24 h/día`, condicionada al uso habitual de cada activo adoptado en más de un turno y con exclusión de los activos de uso continuado por su naturaleza técnica: `2.467.406,68 €/año` (delta `+1.277.764,18 €/año`). No se aplica la clase de útiles y herramientas al tombstone no adoptado.

La reserva SUP-05-06 queda fuera de la inversión. OP-95 es condicional si PC-CIG-6 detecta Ra superior a 0,25 µm con diámetros en cota. El folleto de Happy Forgings, fila 16, incluye un sistema de microacabado de cigüeñales por 8,07 millones INR con instalación. Se excluye al no haber unidades de OP-95 en el parque base.

### Integración y útiles de las 28 máquinas

Sobre el subtotal con laboratorio del apartado siguiente, la provisión añade **141.082,63–235.992,63 €**. El total parcial de 4.2b alcanza **10.176.555,65–10.271.465,65 €** y **1.221.186,68–1.232.575,88 €/año** al 12 %. Las sensibilidades fiscales anteriores se aplican solo a la base. El desglose por puesto y servicio figura en `/con_integracion`.

Las [notas del folleto inicial, p. 111](https://happyforgingsltd.com/wp-content/uploads/2023/09/Happy-Forgings-Limited-DRHP-Filing-August-14-2023.pdf#page=111) distinguen embalaje y expedición del flete y el seguro. Algunas cotizaciones excluyen estos últimos sin identificar las filas. Las filas 10, 11 y 18 tampoco indican instalación y arranque incluidos. El [folleto definitivo, pp. 119–120](https://happyforgingsltd.com/wp-content/uploads/2024/08/Happy-Forgings-Limited-RHP.pdf#page=120) mantiene el unitario de la Landis en la fila 7 y retira de esa tabla la fresadora y la inducción. Se conservan como referencias históricas. El [informe anual de 2025, p. 67](https://happyforgingsltd.com/wp-content/uploads/2025/07/Annual-Report-2025.pdf#page=67) menciona lavado robotizado de cigüeñales sin precio individual.

Se aplican las tarifas de montaje y arranque de 4.2a a las 28 máquinas, sin añadir portes ni medios de descarga. Al arranque en vacío se añade por hipótesis media jornada a una jornada de técnico a 1.460 €/día para ajustar interfaces y probar cada programa con pieza. Se cuenta un programa por equipo, dos en OP-60/110, tres en OP-30–50 y cuatro etapas de rectificado en OP-90 según las [rutas](rutas-fabricacion.md). Es una provisión de asistencia en planta. No cubre desarrollar el control ni modificar la máquina.

- Las cuatro OP-90 añaden 19.920–39.840 € por montaje, arranque e integración. Si faltase la luneta, cuatro [AMC-SCHOU de 30–180 mm](https://pommee.nl/collections/crankshaft-grinding) a 3.200 € sumarían 12.800 € aparte, sin desglose de impuestos ni envío. La referencia admite el diámetro nominal, pero se desconoce el acoplamiento a la Landis y la dotación incluida. Siguen fuera la adaptación del arrastre y el circuito segregado de aceite CBN.
- Las cuatro OP-30–50 añaden 17.000–34.000 €. La oferta de fresado carece de desglose para torneado, luneta central y arrastre positivo. Tampoco se valora un medio de elevación para cambiar la fresa de la [GPM320](inventario-equipos-comerciales.md), pendiente de especificación. Añadir otro torno rompería el amarre continuo. En las dos OP-100 se incluyen 46.172,63 € de preparación y luneta al precio de OP-20, sin repetir extractor ni contrapunto. El ajuste a las pistas y las pinzas protegidas quedan fuera, al igual que cunas de taladrado, inductores y cestas de horno.
- En las ocho lavadoras se presupuestan por separado las pruebas de colector de guías en CUL-03, cesta de cuatro en TAP-03 y galerías en OP-120. Se conserva el precio común de adquisición. La [NOYEN Compact 800](https://www.noyen.com/machines/compact-800/) admite la cesta de 800 × 800 × 600 mm sin tarifa pública. Tres [XTON MC1000](https://xton24.eu/category/machines/cabin-parts-washers/) a 7.850 € netos supondrían 23.550 € solo para cabinas de [lanza manual](https://xton.co.uk/offer/master-cleaner-mc-1000/). No sustituyen la inyección automática, secado ni verificación de 1,5 mg en galerías. Faltan los útiles y colectores específicos.
- Para OP-130, [CEMB ZBK200-TA](https://cemb-usa.com/zbk200-ta/) incorpora perforación correctora sin tarifa pública. La [AWS-K, p. 5](https://www.kmc.se/wp-content/uploads/2025/05/CEMB_Crankshafts.pdf#page=5) sí especifica taladrado radial, sin acreditar el residual exigido en la pieza del estudio. Los 100.000–350.000 USD FOB de [JP A1WZQ](https://www.coowor.com/shop/product-detail/20180307154515R4AM.htm) para motocicleta tampoco acreditan los 15 g·mm por plano. El punto medio anterior sigue siendo una hipótesis de alta incertidumbre. Se excluyen utillaje, aspiración y validación de la corrección. Comparables consultados el 12-12-2026.

### Metrología y limpieza de SUP-03

La [carga de laboratorio](distribucion-planta.md#carga-de-laboratorio-para-el-estudio) deja 4.794 h/año efectivas por equipo. Medir una de cada 20 piezas ocupa 300 s en tapa y culata y 240 s en cigüeñal. Las 3.540,52 h/año consumen el 73,85 % de **una CMM**. Duplicar el muestreo exigiría dos y añadiría 55.407,05 € al mismo precio. El cálculo anual no resuelve las colas de muestras.

Se orienta el lado largo según Y. A las [cajas de culata y cigüeñal](definicion-tecnica-piezas.md) y la [caja conservadora de tapa](../scripts/fabricacion/calcular_balance_tapa.py) se añaden por hipótesis 50 mm por extremo en planta y 150 mm en altura para apoyo y acceso del palpador. El máximo de las tres piezas exige 370 × 826,7 × 310 mm en XYZ. La [PMT Prime 1086](https://www.cmm-solutions.co.uk/coordinate-measuring-machines/) ofrece 800 × 1.000 × 600 mm. Falta comprobar trayectorias, incertidumbre y climatización. El [folleto de Manchester Metrology, p. 4](https://f.machineryhost.com/2544d963fbd32a5e0649e7a244cc921b/edb4686f9c409a3faf04398dd9190f9f/PMT%20CMM%20BROCHURE.pdf#page=4) parte de 47.880 GBP antes de IVA con fijación, PC, entrega, instalación y calibración. La entrega no se desglosa y puede quedar incluida en el comparable. El precio no garantiza ese tamaño ni incluye software o formación.

| Medio adicional | Carga de referencia (h/año) | Inversión (€) |
|---|---:|---:|
| CMM | 3.540,52 | 55.407,05 |
| EXT-AL, enjuague y filtración de culata y tapa | 506,63 | 18.407,73 |
| EXT-FE, enjuague y filtración de cigüeñal | 337,33 | 18.407,73 |
| Estufa, balanza y análisis de membranas compartidos | ≤ 843,97 por equipo antes de las cargas de 4.4 | 29.563,01 |
| **Adición SUP-03** | | **121.785,52** |

Cada circuito conserva su depósito, boquillas, mangueras, filtración y material de recogida. Se ensaya una pieza por 300, con arranques de las cuatro cámaras de culata según el modelo de laboratorio y lotes de cigüeñal de 300 piezas sobre la producción conjunta. El blanco recorre enjuague sin pieza, filtración, secado, pesada y lectura. Debe quedar dentro del 10 % del límite correspondiente antes de aceptar la serie. Se comprueban recuperación y decaimiento por receta. Los tiempos de 900 s en Al y 1.200 s en Fe incluyen lectura y secado. Incluso cargando a cada medio compartido la duración completa de ambos ensayos, basta una unidad por medio para el muestreo regular. Blancos extraordinarios y repeticiones consumen margen.

La [DJ-CC767](https://m.madeinchina.com/mall/show-Vda19-1-ISO16232-Component-Cleanliness-Cabinet-for-Car-Parts-Cleanliness-Testing_1212678.html) de 20.000 USD incluye filtración de circulación y vacío para la membrana. Su recinto de 700 × 600 × 700 mm admite la caja de aluminio sin acreditar la maniobra. En recto faltan 26,7 mm para el cigüeñal. Si se inclina 45° en el plano de 700 × 700 mm, su caja de 726,7 × 152 × 160 mm proyecta 626,99 × 152 × 626,99 mm. Centrada, deja 36,50 mm por cara en el plano de giro. Para una entrada frontal recta según Y, la pieza inclinada requiere una abertura de al menos 626,99 × 626,99 mm. Otra posibilidad es girarla en planta 37,9325° antes de entrar, igualando el espacio sobrante en ancho y fondo. Su proyección frontal es entonces 666,614 × 160 mm y ocupa 566,614 mm de fondo. Centrada, deja 16,693 mm por lado en planta. Son dimensiones nominales de la pieza sola, sin margen de maniobra en la puerta (el refinamiento sobre el sólido real `Ciguenal.step` amplía esas holguras a `60,5` y `37,0 mm` en el [cierre de compatibilidad](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación)). Falta contrastar la abertura útil, los apoyos y el acceso de boquillas y conexiones a galerías. Se excluye el coste de los adaptadores y, si estos agotan el espacio, el suplemento de cámara mayor. Ambas necesitan electricidad, fluido limpio compatible, extracción de vapores y gestión separada del residuo. Se excluyen acometidas, ventilación, consumibles distintos de las membranas valoradas en 4.4 y cualificación del método.

Los filtros identificados se procesan por separado en una [Binder FD56](https://labman.be/laboratory-ovens/) de 60 L a 1.778,22 € en promoción sin IVA, previa comprobación de compatibilidad del fluido y secado a masa constante. Se consideran una [Aczet CY 205A](https://5.imimg.com/data5/SELLER/Doc/2024/1/377643794/HL/RV/AO/17461423/aczet-cg-602l-precision-balance.pdf#page=5) de resolución 0,01 mg, 435.000 INR antes de GST en 2021–22, y un [DJ-CA100](https://www.made-in-china.com/video-channel/jinyiboyiqi_uOXfvTaEvAWY_Technical-Cleanliness-Analysis-System-as-Per-ISO-16232.html) a 25.000 USD FOB para contar y clasificar partículas. La lectura óptica no acredita por sí sola el carácter ferromagnético. La [guía ZVEI de limpieza técnica, p. 10](https://www.zvei.org/fileadmin/user_upload/Presse_und_Medien/Publikationen/2021/Juli/Leitfaden_Technische_Sauberkeit/ZVEI_BR_Technical_Cleanliness_engl.pdf#page=10) advierte que el brillo metálico no distingue con fiabilidad y remite a EDX, Raman o LIBS para un resultado concluyente, con mayor coste. Para atribuir una partícula al acero haría falta ese análisis de material, que no se dota ni se valora. Como referencia de servicio externo, la [Unidad de Técnicas Geológicas de la UCM](https://cai.ucm.es/ciencias-tierra-arqueometria/servicios/analisis-mediante-microscopia-electronica-de-barrido-sem/144) cobra a empresas 90 €/h por el SEM-EDX con técnico y 50 €/h por el informe, sin indicar el IVA. No se convierte en coste anual porque no está fijado cuántas partículas exigirían análisis. La [ISO 16232:2018, muestra p. 2](https://www.normsplash.com/Samples/BSI/178997721/BS-ISO-16232-2018-en-2.pdf#page=2) descarta agitadores magnéticos porque retienen las partículas ferromagnéticas y falsean el resultado. Se conservan aparte la metalografía y el rugosímetro originales.

Con los cambios nominales de 4.2a para USD y 4.2b para GBP e INR, sin nacionalización ni actualización, la adición supone **14.614,26 €/año** al 12 %. El subtotal con laboratorio alcanza **10.035.473,02 € y 1.204.256,76 €/año** antes de integración. Véanse `/sup03` y `/con_laboratorio` en el resultado 4.2b. Consulta comercial del 12-12-2026.

El censo eléctrico distingue `288 kW` de calefacción en `OP-80`, `44,8 kW` de husillo máximo en `OP-100`, `22,5 kW` de husillo Mollart y `3 kW` de la cortadora. Esas magnitudes no se suman entre sí ni se presentan como acometida: `potencia_acometida_kw` queda en `null`. El censo no trae un indicador `incluir_en_suma`. La ficha Haas del ST-30L no publica caudal de aire, así que `OP-100` no lleva esa cifra. La iluminación del microscopio es `0,005 kW` separada. Los componentes de `CUL-03` salen de la [tabla MWX600, p. 4](https://www.mecwash.com/downloads/Mecwash-2025-MWX300-400-4pp-brochure-WEB.pdf?v=131125#page=4); el vacío de `7,5 kW` es opcional y no entra en el resumen. Los ultrasonidos de `TAP-03`, la salida MF de `OP-70`, la reserva de filtración y la referencia de extracción permanecen desglosados sin suma. `OP-70` toma el [ALFING FLEX 1.5](https://www.alfing-corp.com/uploads/content_block/translation/download/249/AC_FLEX1-5_Datasheet_2025.pdf), de `1.500 mm` y `250 kg`, porque es la ficha más pequeña que cubre a la vez los `732,7 mm` y `30,413 kg`. No hay escalón de automóvil intermedio: `BAZ-2` y `FAST-NG` llegan a `700 mm`, EloCrank a `650 mm`, y EloCrank L repite `1.500 mm` y `250 kg` en gama de camión. La salida de media frecuencia va de `1×120 kW` a `5×300 kW`; no es acometida ni precio, y el salto de máquina queda explícito. Una pasada por adjudicaciones y memorias de planta no separó un precio de máquina para el resto de clases. Los factores de carga y simultaneidad, cos φ, horas, consumo y tarifa quedan en `null`.


**Software y formación de la CMM.** Se presupuesta una [licencia MODUS A-5639-0001](https://qualityprecisiontools.com/product/modus/) por máquina para palpado por contacto, con interfaz I++ DME para el controlador UCC. Se excluye la licencia exclusivamente fuera de línea. La compra incluye [un año de actualizaciones y soporte](https://willrich.com/wp-content/uploads/2024/01/Renishaw-Catalog-Price-list-Issue-24.pdf#page=71). Para los tres técnicos, uno por turno, basta un [curso presencial en planta](https://qualityprecisiontools.com/product/onsite-modus-training/) de dos días y hasta cuatro asistentes. La cobertura de turnos durante la formación y el desplazamiento a España requieren confirmación.

| Desembolso inicial | Oferta de distribuidor | Lista |
|---|---:|---:|
| Licencia | 8.184 USD / 7.532,44 € | 8.800 USD / 8.099,40 € |
| Curso de grupo | 5.370,75 USD / 4.943,17 € | 5.775 USD / 5.315,23 € |
| **SUP-03 con equipos, licencia y curso** | **134.261,13 €** | **135.200,15 €** |

Precios estadounidenses consultados el 12-12-2026 a 1,0865 USD/EUR, sin impuestos ni ajuste geográfico. El desembolso de `/sup03/software_y_formacion` ya contiene los 121.785,52 € de equipos. Se mantiene la cuota del 12 % exclusivamente sobre la maquinaria. La duración contractual del software y el precio de renovación del soporte no están publicados. No se repiten la instalación y la calibración inicial incluidas con la CMM.

## Bloque 4.4. Mantenimiento externo, repuestos y consumibles (V300000)

El [cálculo anual](../scripts/fabricacion/calcular_costes_mantenimiento.py) publica `results/costes/costes-mantenimiento-v300000.json`. En `/escenarios/min` y `/escenarios/max` cada línea multiplica unidades por cantidad por intervención, frecuencia anual y precio unitario. Se redondea cada línea a céntimos. La estimación de Nivel 3 combina tarifas públicas consultadas el 12-12-2026 e hipótesis de reposición. Se usa el cambio del Bloque 4.2a de 1,0865 USD/EUR, sin actualizar listas ni añadir IVA, transporte o desplazamientos.

| Partida | Mínimo (€/año) | Máximo (€/año) |
|---|---:|---:|
| Preventivo externo | 247.200,00 | 370.800,00 |
| Repuestos, reconstrucción y lubricante | 30.187,69 | 78.873,82 |
| Portaherramientas | 16.092,58 | 34.088,93 |
| Taladrina concentrada | 16.599,48 | 49.798,42 |
| Detergente de lavado | 2.904,47 | 26.140,19 |
| Membranas de SUP-03, incluidos los blancos diarios | 6.000,00 | 6.000,00 |
| Calibración externa del rugosímetro | 334,62 | 334,62 |
| **Total parcial 4.4** | **319.318,84** | **566.035,98** |

**Conciliación con la inversión.** Los 109 activos del [plan de preventivo](dimensionado-plantilla.md) tienen una referencia de adquisición. Las 79 máquinas productivas se reparten entre 51 de 4.2a y las 28 de 4.2b. La reserva `OP-20-RES` no añade horas al plan, que carece de una estimación propia para ella. Los 30 vehículos incluyen 28 unidades del parque automatizado y dos contrapesadas residuales. El cálculo contrasta las ocho familias de `data/fabricacion/resultados/cobertura-turno-u45.json#/mantenimiento/plan_preventivo_estimado/familias` con las cantidades valoradas. Los cuatro auxiliares iniciales y los seis equipos adicionales de SUP-03 quedan identificados aparte en `/auxiliares_sin_horas_asignadas`. El plan carece de tiempos de mantenimiento y calibración para ellos. No se extrapolan horas de máquinas de producción. Para el rugosímetro SJ-310 se supone una calibración externa al año con la [tarifa de Hoffmann Group para ese modelo](https://www.hoffmann-group.com/ES/es/hoe/p/499207-SJ310), 334,62 € por pieza con patrones de rugosidad, sin envío ni acreditación declarada. La página indica a la vez «más IVA» e «incl. IVA», y un plazo de tres a cuatro semanas. La balanza y la estufa se valoran en los [costes complementarios](#costes-complementarios-del-cierre). Para la CMM y el banco de preajuste no se ha localizado una tarifa pública verificable. Las lunetas y demás accesorios se asocian a su máquina. La cobertura económica de las máquinas no implica que todos sus accesorios o repuestos estén valorados.

**Preventivo.** Las 4.944 h/año del [plan de cobertura](dimensionado-plantilla.md) comprenden 4.344 h de proceso y 600 de manutención sobre 109 activos. Se conservan completas, incluidas las campañas OEM y FEM, aunque solo parte del parque tenga precio de compra. Las 4.223,5 h en turno y los tres mantenedores propios por turno permanecen en el Bloque 2. [Industrial Laborum, tarifa de asistencia](https://www.industriallaborum.com/es/manutencao/) publica 50 €/h ordinaria y 75 €/h de sábado. Se aplican como extremos para parada programada y trabajo extraordinario sin conocer su mezcla. Se presupone tarifa neta de técnico industrial ibérico, sin suplemento específico del fabricante.

**Parque y reposición.** El cálculo lee las partidas de 4.2a, las líneas de base y el parque de 4.2b y los vehículos de 4.3. Son 50 VMC, 13 con husillo de 12.000 rpm, 37 ejes adicionales, tres centros de taladrado compartidos y tres tornos (OP-20-1 y dos OP-100). No se incluye OP-20-RES. Se anualizan consumos en régimen estable, sin comprar de nuevo la dotación inicial. A falta de historial se ensayan vidas de cinco y tres años para cuerpos de filtro y portaherramientas, y dos y un año para el par de ruedas de carga. Son hipótesis de desgaste a tres turnos, no intervalos del fabricante.

| Concepto | Cantidad y frecuencia | Precio de referencia |
|---|---|---|
| Cabezal y vaso del filtro estándar | 1 por cada uno de los 56 CNC de la cesta cada 5–3 años | [Haas 93-2356](https://www.haastooling.com/p/93-2356), 499,95 USD/kit |
| Aceite de cuarto eje | 37 × [4,16 L por HRT450](https://www.haascnc.com/service/online-manuals/rotary---service-manual/rotary---maintenance.html) cada dos años | [Haas 93-4578](https://www.haastooling.com/p/93-4578), 99,95 USD/3,78 L |
| Reconstrucción de husillo VMC | 50 husillos, una reconstrucción cada 10–5 años por hipótesis | [Midwest CNC, reconstrucción VF](https://midwestcncservices.com/insights/spindle-diagnostics/rebuild-vs-replace-spindle-economics/), 4.800–7.200 USD/ud, 27-05-2026; antes de instalación |
| Ruedas de las dos contrapesadas residuales | 2 por vehículo cada 2–1 años | [Forklift Tire, rueda maciza 6.00×9](https://www.forklifttire.com/6-00x9-black-rubber-forklift-resilient-solid-tire-and-wheel-9x4-6-hole-split-wheel-assembly/), 582,26 USD/ud, con porte estadounidense incorporado |
| Portaherramientas VMC y taladrado | 53 × 30 posiciones cada 5–3 años | [Unceta BT40 ER32](https://www.unceta.es/productos/portaherramientas-y-accesorios/portapinzas/portapinzas-er32-bt40-corto-zidC02001000032), oferta y lista de 43,00–55,88 €/ud |
| Portaherramientas de torno | 3 × 12 posiciones cada 5–3 años | [Haas BOT10 04-0082](https://www.haastooling.com/p/04-0082), oferta y lista de 364,97–404,95 USD/ud |

Se supone una posición ocupada por cada alojamiento del almacén o torreta. Se valora el cuerpo por un modelo representativo, sin duplicar posiciones por el cuarto eje ni contar filos, pinzas o la adaptación del ATC. Unceta declara G6,3 a 15.000 min⁻¹ para el portapinzas. Quedan sin acreditar el equilibrado del conjunto montado, la compatibilidad de cada mango y la medida de rueda. El [programa Haas VMC](https://www.haascnc.com/service/troubleshooting-and-how-to/reference-documents/vmc-maintenance-schedule.html) distingue cambio bienal de aceite y limpieza semestral del depósito y filtro. La limpieza no implica sustituir el conjunto. La reconstrucción de husillos aporta 22.089,28–66.267,83 €/año: es una provisión de reparación contratada, no un repuesto comprado anualmente ni una vida garantizada. El precio orientativo para VF no acredita compatibilidad del husillo Lagun ni incluye instalación; no se añaden horas al preventivo programado y faltan desmontaje, montaje y paradas asociadas. La cesta sigue siendo parcial y su diferencia con un gasto global de recambios se estima en los [costes complementarios](#costes-complementarios-del-cierre): faltan recambios específicos de lunetas, transportadores, centros combinados y rectificadoras, baterías de robots e instrumentación auxiliar. Tampoco se extrapolan los portaherramientas de VMC a los turn-mill de OP-30–50 ni la emulsión al aceite segregado de rectificado.

**Recambios sin tarifa aplicable.** El [listado de MiR](https://www.rg-group.com/store/images/document/MIR/MiR_spare_parts_listing.pdf#page=18) identifica batería y ruedas del MiR1350, sin demostrar compatibilidad con los nueve MiR1200 de referencia. Los [rodillos para lunetas de cigüeñal](https://basilegmbh.com/product/rollers-for-steady-rests/) carecen de tarifa. La luneta completa de 4.2b y el transportador inicial de 4.2a no sirven como precio de los rodillos o de la cadena. Faltan la configuración de los dos husillos del centro combinado y la especificación del medio filtrante para el aceite CBN.

**Taladrina.** Se toman los depósitos de [VF-6/40, 360 L](https://www.haascnc.com/machines/vertical-mills/vf-series/models/large/vf-6-40.html) y [ST-30L, 208 L](https://legacy-aem.haascnc.com/machines/lathes/st/models/standard/st-30l.html), más tres depósitos de 208 L del [UMC-1250, 30+1 posiciones](https://www.haascnc.com/content/haascnc/en/machines/compare-machines.UMC-1250.html) para OP-60/110, en total 19.248 L. Se suponen dos renovaciones anuales coincidentes con la limpieza, extrapoladas a los tornos, y hasta otro volumen equivalente por arrastre y reposiciones. [Lubricalia, COGELSA Ultrasol E55](https://www.lubricalia.com/en/2290-cogelsa-ultrasol-e55-20l-boron-free-coolant.html) indica 5–10 % para mecanizado de acero y aluminio y 172,48 €/20 L sin IVA. Resultan 1.924,8–5.774,4 L/año de concentrado.

**Lavado.** Se incluye solo el detergente de las ocho máquinas del [inventario de proceso](inventario-equipos-comerciales.md), con volúmenes del proceso independientes del precio común por cámara de 4.2b. Para cuatro CUL-03 se toman 1.480 L de baño por [MWX600, p. 4](https://www.mecwash.com/downloads/Mecwash-2025-MWX300-400-4pp-brochure-WEB.pdf?v=131125#page=4). Para una TAP-03 y tres OP-120 se aproximan los depósitos con [Sonixtek SPR-500 y SPR-780](https://sonixtek.com/es/productos/lavadora-piezas-aspersion/), 500 y 780 L respectivamente, reservando la cesta mayor para el cigüeñal largo. El volumen comparable no acredita limpieza de galerías. Se ensayan renovaciones trimestrales y mensuales por acumulación de contaminantes, sin datos de saturación. A los 8.760 L se aplica 2–6 % de [MET-KLEEN 140, aspersión y ultrasonidos](https://www.lubricalia.com/en/62-met-kleen-140-20l.html), 82,89 €/20 L sin IVA. Se consumen 700,8–6.307,2 L/año, sin agua, aclarado, gestión del baño agotado ni energía.

**Sensibilidad independiente.** Sobre el extremo mínimo, cambiando solo una hipótesis y manteniendo precios y las demás cantidades, acortar de cinco a tres años la vida de los cuerpos de filtro aumenta el coste en 3.435,77 €/año; para portaherramientas, en 10.728,39 €/año. Acortar de diez a cinco años el intervalo de reconstrucción de husillos añade 22.089,28 €/año. Elevar la concentración de taladrina del 5 al 10 % aumenta el coste en 16.599,48 €/año; elevar por separado de dos a tres los volúmenes anuales equivalentes añade 8.299,74 €/año. En lavado, pasar del 2 al 6 % añade 5.808,94 €/año y pasar de cuatro a doce renovaciones añade por separado la misma cantidad. Son variaciones aisladas sobre importes redondeados, no sumandos del extremo máximo, que combina hipótesis y precios. Los intervalos de vida y renovación son hipótesis para sensibilidad: requieren historial de desgaste, análisis de baños y condiciones reales de producción.

### Recambios de los vehículos de célula

En [CUL01_CELDA](intralogistica-automatizada.md) trabajan seis vehículos y uno queda de reserva. Para el comparable T300, FENKA publica la [rueda doble de 3 pulgadas 19999-001712](https://shop.fenka.de/en/shop/ersatzteile-pudu-t300-13/19999-001712-t300-lenkrolle-3-zoll-doppelreihig-3-inch-double-row-universal-wheel-3469) a 67,90 €, la [batería LK 19999-002333](https://shop.fenka.de/en/shop/ersatzteile-pudu-t300-13/19999-002333-t300-akku-lk-battery-lk-3295) a 731,90 € y la [MM 19999-001573](https://shop.fenka.de/products/t300-akku-mm) a 746,40 €. Son precios netos consultados el 12-12-2026 sin garantía de existencias. La versión de la batería debe corresponder al vehículo. Cambiar una rueda por activo costaría 407,40 € por intervención conjunta, sin frecuencia acreditada.

La [ficha de PUDU, p. 21](https://cdn.pudutech.com/CN_20260420_1f4410eb20.pdf#page=12) indica menos de 1.000 ciclos para la batería de 30 Ah y cita un estado de salud (SOH) del 70 %. La ficha no aporta un historial de ciclos en servicio. Se usa el umbral de 1.000 solo para estimar el coste que se superaría con una vida menor a igual uso. Un ciclo por día productivo y vehículo activo suma 1.410 ciclos/año en la flota, equivalentes en ese umbral a 1,41 baterías o 1.031,98 € con LK y 1.052,42 € con MM. Un ciclo por turno daría 4.230 ciclos y 3.095,94 o 3.157,27 €/año, respectivamente. Son hipótesis de uso alternativas. La recarga parcial de oportunidad no determina los ciclos equivalentes. Sin historial de descarga ni desgaste, `/t300_fuera_total` queda separado del total anual.

### Membranas de SUP-03 y carga de los blancos

Se ensaya una recogida independiente de galerías y otra del resto del cigüeñal. La primera permite contrastar los 1,5 mg de galerías y la suma se compara con los 5 mg de pieza completa. Se requiere comprobar que no haya arrastre entre fracciones. Para Al se emplea un único filtro por pieza. Al redondear al alza el muestreo anual de tapa se obtienen 1.012 tapas y 1.015 culatas, **2.027 filtros de Al**. Las 1.012 muestras de Fe consumirían **2.024 filtros**. El 10 % de blanco equivale a 0,30 mg para tapa y 0,50 mg para culata. En Fe el blanco de galerías debe respetar 0,15 mg y el conjunto de ambas fracciones 0,50 mg.

La [ficha de la DJ-CC767](https://www.drjscientific.com/Component-ISO-16232-VDA-19-Cleanliness-Testing-Solution-pd42249302.html) admite membranas de 47 mm y 5 µm, y [CleanControlling, art. 61000](https://www.cleancontrolling.com/fileadmin/user_upload/6002077_DE_CC_2018-04_Produktkatalog-Druckversion.pdf#page=80) identifica PET para análisis. Se toma su [membrana PET de 5 µm y Ø47 mm, art. 6002095](https://shop.cleancontrolling.com/en/Equipment/Analysis-accessories/Filter-membrane-and-accessories/Filter-membrane-PET-5-m.html), a 125 € por caja de 100 sin IVA ni envío. Se vende para el sistema de aspiración CPS² del mismo fabricante. Se compran cajas completas por circuito y se supone consumo estable sin descontar la primera dotación. Consulta del 12-12-2026. Siguen sin validar la compatibilidad con el líquido, el fondo óptico y la estabilidad de la pesada.

La [VDA 19.1 de 2025, §5.3.1, p. 87](https://vda-qmc.de/wp-content/uploads/2025/07/VDA-19.1_Yellow-Volume_2025_EN.pdf#page=90) no fija una frecuencia de blancos. Permite omitirlos tras una inspección comparable inmediatamente anterior. Los recomienda cuando el estado del equipo es dudoso o desconocido: tras inactividad, parada nocturna o fin de semana, o al pasar de una pieza con mucha contaminación a otra limpia.

Para presupuestar 4.4 se cuenta una serie de blancos antes de la primera muestra de cada día productivo. Se asigna un filtro al circuito de Al y dos al de Fe, uno por fracción. Así se cubren los rearranques sin añadir otra serie por cada cambio de turno. En los 235 días del programa se consumen 2.262 filtros de Al y 2.494 de Fe, incluidas las muestras. La compra de 48 cajas cuesta **6.000 €/año**.

La pauta presupuestaria mantiene el orden de llegada de las muestras. La frecuencia real depende del estado de los circuitos y del orden de las muestras. Quedan fuera las repeticiones y los blancos adicionales por contaminación, incluidos los que puedan requerirse al alternar culata y tapa en el circuito compartido. En `/membranas_sup03` se comparan dos alternativas con la pauta diaria. Los 55 rearranques proceden del [calendario nominal de Tarancón](definicion-emplazamiento.md) de 236 días y solo se usan para ese contraste.

| Frecuencia supuesta | Cajas Al + Fe | PET total (€/año) | Diferencia frente a la pauta diaria (€/año) | Atención adicional (h/año) |
|---|---:|---:|---:|---:|
| 55 rearranques | 21 + 22 | 5.375,00 | −625,00 | 232,65 |
| **235 días** | 23 + 25 | 6.000,00 | 0,00 | 331,65 |
| 705 turnos | 28 + 35 | 7.875,00 | +1.875,00 | 590,15 |

La segunda fracción de Fe consume por sí sola 337,33 h de equipo y 202,40 h de técnico al año si se le asigna un ciclo completo. La última columna incluye esa atención y la de los blancos, que añaden 30,25, 129,25 o 387,75 h respectivamente. Las 843,97 h/año de los circuitos aumentan en 387,75, 552,75 o 983,58 h. Aun sumadas, caben en las 4.794 h efectivas de un equipo compartido. Sobre las 2.432,96 h de atención periódica se dispone de 364,94 h para eventos. Por rearranque quedan 132,29 h y por día 33,29 h para arranques y calibraciones. La opción por turno excede esa reserva en 225,21 h, aunque la carga anual sigue por debajo de la capacidad de un técnico por turno. Este contraste no modifica la plantilla ni las horas de preventivo externo.

## Consolidación de planta, subactividad e incertidumbres críticas (`V300000`)

El [cálculo reproducible](../scripts/fabricacion/calcular_costes_consolidados.py)
consolida en SQLite (`results/costes/costes-consolidados-v300000.json`) los ocho
bloques de coste y los registros operativos de `U-45` comercial para
`300.000` piezas buenas/año por familia (`303.461` entradas y `5.640 h/año`),
con invarianza exacta al céntimo en todas las filas y sumas de bloque y sin
prorratear `comun_planta` ni dividirlo entre `900.000` piezas.

### Claves de reparto por uso aplicadas en la consolidación

- **`REC-AL` (Bloque 2).** Se separa la nómina de recepción por mayor resto en
  el conjunto de aluminio y se imputa según la carga cronometrada de `CUL-R`
  (`255,0 s`) y `TAP-R` (`90,6 s`). La imputación conserva el total directo.
  Los puestos indirectos permanecen en común. Véase `/claves_reparto_uso/rec_al`.
- **Bloque 3 (Energía):** `CUL-03` secado (`132,511 MWh/año`) se imputa a culata
  (`21.612,59 €/año`) y `OP-80` calefacción (`1.011,600 MWh/año`) a cigüeñal
  (`164.991,96 €/año`).
- **Bloque 4.1 (Emplazamiento y nave):** íntegro en `comun_planta`.
- **Bloque 4.2a (CNC general):** base por máquina; en complementos, cuarto eje a
  culata (`37`), `12.000 rpm` `8/13` culata y `5/13` tapa, `OP-20` a cigüeñal y
  montaje/arranque `45/5/2` sobre `52` máquinas.
- **Bloque 4.2b (Maquinaria especial y auxiliares):** integración por puesto a su
  familia; los `4` auxiliares iniciales (`2.652,48 €/año`) y `SUP-03`
  (`14.614,26 €/año`) permanecen en `comun_planta`. Sensibilidad paramétrica de
  `SUP-03` por horas de laboratorio (`CMM` `3.540,52 h`, `EXT-AL` `506,63 h`,
  `EXT-FE` `337,33 h`): `4.547,61 €/año` culata, `4.540,05 €/año` tapa y
  `5.526,60 €/año` cigüeñal (y en auxiliares: rugosímetro `299,92` culata /
  `179,96` cigüeñal, metalografía `882,84` cigüeñal y presetter `1.289,76` común).
- **Bloque 4.3 (Estanterías y manutención):** `CUL01_CELDA` (`7` uds) a culata y
  `TALLER_FE_HORIZ + TERMICO_OP80` (`7` uds) a cigüeñal con su licencia `AMS 2.0`
  (`2.991,46 €/veh`); estanterías, residual, `ALM_5N_RETRACTIL` y `TALLER_AL_HORIZ`
  permanecen en `comun_planta`.
- **Bloque 4.4 (Mantenimiento externo y consumibles):** preventivo repartido por
  horas censadas (`2.820 h` culata, `320 h` tapa, `1.524 h` cigüeñal y `280 h` en
  `comun_planta`: `ALM_5N_RETRACTIL`, `TALLER_AL_HORIZ` y residuales); filtros,
  husillos, taladrina, portaherramientas y lavado por parque censado; membranas
  `Fe` a cigüeñal; ruedas residuales, membranas `Al` y calibración de rugosímetro
  en `comun_planta`, con ajuste explícito por resto mayor al céntimo (`−0,01 €`
  frente al redondeo ingenuo en `min`). El corte anti-doble conteo mantiene las
  `4.223,5 h/año` de mantenimiento propio en turno exclusivamente en Bloque 2
  y las `4.944,0 h/año` fuera de turno y consumibles exclusivamente en Bloque 4.4.

### Estimación consolidada (`base_valorada` e intervalo `[mín., máx.]`)

La referencia de partida del coste de entrega es la `base_valorada`, con
**`111.305.572,82 €/año`** de fabricación en planta
(`/consolidacion/base_valorada/fabricacion_en_planta_total`). Combina los
escenarios centrales con el mínimo de las partidas valoradas por intervalo
(`4.2a` complementos, `4.2b` integración y `4.4`). El desglose está en
`/consolidacion/base_valorada`, la variante sin complementos ni integración
en `/consolidacion/base_estricto_equipos` y los extremos conjuntos en
`/consolidacion/intervalo_min_max`.

### Subactividad operativa (Eje operativo — Proceso)

- **Maquinaria de proceso (`80` máquinas: `52` de `4.2a` + `28` de `4.2b`; `73` VDI + `7` de reserva `N−1`):**
  descomposición aditiva exacta sin solapes por puesto sobre `2.076.158,82 €/año`
  base (`2.298.871,06–2.325.920,00 €/año` con complementos/integración).

| Capa / disponibilidad | Útil buenas (€/año) | C1. Rechazos y destr. (€/año) | C2. Averías `1−A_T` (€/año) | C3. Unidades > techo VDI (€/año) | C4. Holgura y redondeo (€/año) | Subactividad total (€/año) | % ocioso |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base estricto · VDI (`0,996`) | 1.645.784,17 | 18.986,88 | 7.247,73 | 264.227,66 | 139.912,38 | 430.374,65 | 20,73 % |
| Base estricto · ZF (`0,980`) | 1.645.784,17 | 18.986,88 | 36.238,62 | 264.227,66 | 110.921,49 | 430.374,65 | 20,73 % |
| Con compl./integr. mín. · VDI | 1.835.341,70 | 21.173,73 | 8.052,26 | 285.803,21 | 148.500,16 | 463.529,36 | 20,16 % |
| Con compl./integr. máx. · VDI | 1.857.204,61 | 21.425,95 | 8.150,79 | 288.223,44 | 150.915,21 | 468.715,39 | 20,15 % |

  Las unidades sobre el techo VDI agregado (`C3`, `7` máquinas: `4` VMC en
  `CUL-01` por redondeo por etapa `8+19+18` y reserva, `1` en `OP-20`,
  `1` en `OP-90` y `1` en `OP-130` como reserva `N−1`) explican el `61,39 %` de la subactividad base
  (`176.436,11 €/año` en `OP-90`, `69.117,60` en `CUL-01`, `12.599,40` en
  `OP-20` y `6.074,55` en `OP-130`; en los escenarios con complementos, `CUL-01` valora sus `4` unidades
  al coste medio ponderado de las `45` VMC). En el contraste DES largo
  (`contraste-disponibilidad-estocastica-largo.json`, ventana `9.000–18.000`),
  `A980_ZF` pasa de `87,08` a `301,75` fallos y de `0,05` a `24,16 h` de espera
  de mantenimiento (`10.197` fallos/año y `72,87 %` de ocupación del equipo propio
  en la cola anual frente al `34,60 %` de `A996_base`), absorbiendo holgura `C4` sin
  añadir máquinas y manteniendo exactamente invariantes `Útil`, `C1` y `C3`. En
  la flota `AGV/AMR` (`4.3`), `14,6768` equivalentes trabajan sobre `23` activos
  base (`63,81 %`) y `28` físicos (`52,42 %`); los `5` standby `N+1` suponen
  `50.485,10 €/año` (`35.527,80 €` amortización + `14.957,30 €` licencia `AMS`).
  Las unidades de `C3` no sobran. Al
  [retirar una máquina de cada etapa](criterio-modelado-evaluacion.md#una-máquina-menos-por-etapa)
  con el personal actual no se cumple el plazo, así que la inversión no cambia.
  Solo prescindir de la cuarta `OP-90` podría ahorrar, unos `90.000 €/año` netos
  con un puesto más por turno. Se conserva porque sin ella no se cubre en todos
  los casos un corte de suministro de `36 h`.
- **Laboral directo.** El redondeo a nómina entera pasa de `251,16` equivalentes
  a `253` personas (`/subactividad/laboral_directo`). Los relevos presenciales
  directos consumen `352,5 h` y dejan `2.909,5 h` de margen contratado antes
  de ausencias (`/subactividad/laboral_directo/relevo_fuera_de_puesto_abierto`).
  Estas horas ya están incluidas en la nómina. La imputación por rechazos y
  muestras destructivas es proporcional a las entradas y se consulta en
  `/subactividad/laboral_directo/fraccion_rechazos_y_destructivas`.

### Incertidumbres críticas que pueden cambiar la lectura del coste

- **Cobertura eléctrica (Bloque 3):** sobre el programa base de `303.461`
  entradas/familia, los `186.604,55 €/año` (`1.144,111 MWh/año`, banda `IC` a
  `0,1631 €/kWh`) solo pesan **`1,57 %`** sobre transformación (`0,17 %` sobre
  fabricación) porque excluyen `1.800,0 kW` de acometida VMC, husillos
  (`925/1.300 kW` VMC, `22,4 kW` `OP-20-1`, `44,8 kW` `OP-100`, `22,5 kW` `OP-60/110`),
  baños `CUL-03` (`288 kW`), `TAP-03` (`8 kW`), `OP-70` (`120–1.500 kW`), `OP-30-50`,
  `OP-90`, `OP-120`, `OP-130`, `SUP-03`, recarga de `28` AGV (`168 kW` puntos, no
  demanda) y servicios de `U-45`/`SUP-08` (los `288 kW` de calefacción de `OP-80`
  ya están incluidos en la base cuantificada). A `1.144,111 MWh/año` le faltan
  `855,889 MWh/año` para cruzar el umbral de banda de `IC` (`0,1631`) a `ID`
  (`2.000 MWh/año`, `0,1336 €/kWh`, `−18,09 %`) y luego a `IE` (`20.000 MWh/año`,
  `0,1177 €/kWh`, `−27,84 %`). El consumo de esas cargas se estima aparte en los
  [costes complementarios](#costes-complementarios-del-cierre).
- **Solapamientos en preformas (Bloque 1) y efecto del Hito 1 (`+307` preformas):**
  la capa de preformas supone el **`89,31 %`** del total consolidado de planta, el cociente de `capa_1_preformas` sobre `fabricacion_en_planta_total`. En
  cigüeñal, a partir del desglose conciliado de `calcular_costes_preformas.py`,
  el `+QT` presupuestado aparte representa **`5.650.443,82 €/año`**
  (`18,83 €/pieza buena`) y los servicios totales de origen (`+QT + 3.1 + MT/UT`)
  suman `6.861.253,21 €/año` (`22,87 €/pieza`, `17,18 %` de la preforma base),
  con riesgo de solapamiento si la barra aleada ya reflejara estado bonificado o
  parte del control; en culata, `T5/3.1/LP` e inspección interna suman
  `1.289.709,25 €/año` (`4,30 €/pieza`, `2,81 %`). Además, el cierre binomial
  con `304` muestras destructivas en cigüeñal (`303.768` entradas, `+307`
  preformas según `cierre-capacidad-u45.json`, recalculado con `estimar()` sin
  escalar los `304` certificados fijos por lote) añade **`+40.391,80 €/año`**
  en base (`30.285,71–48.092,06 €/año` en `[mín., máx.]`, `+0,13 €/pieza buena`,
  sin incluir el coste variable de transformación de esas `307` entradas).
  La compra se incorpora al
  [coste de entrega en plazo](#coste-de-entrega-en-plazo-545-pzh-cov4-v300000)
  en `/puente_desde_base_307/pasos_puente/1_hito1_307_preformas`.
- **Opciones condicionadas, fiscales y exclusiones sin coste cero:**
  el puente `4.2a` (`37` uds) añade `52.736,49 €/año` sin placa (`64.996,04–66.732,81 €/año`
  con placa); `OP-95` condicional añadiría `88.586,89 €` CAPEX / `10.630,43 €/año`
  (`8,07 M INR`); en fiscalidad de
  equipos base `4.2a + 4.2b` (`2.078.811,30 €/año` al `12 %`), pasar a `18` años
  LIS reduce en `1.116.398,66 €/año` (`962.412,64 €/año`) y el multi-turno
  `RD 634/2015` (`56/225`) elevaría `+2.232.797,34 €/año` (`4.311.608,64 €/año`,
  sujeto a uso habitual > 1 turno y exclusión de uso continuado). Para el
  coste de las reservas se usa el escenario `cov4` del cierre. Siguen
  excluidos los portes externos,
  comercialización, AJD/PCI/acometidas/honorarios de `4.1`, `MODUS` (`12.475,61–13.414,63 €`
  de desembolso inicial), montaje/P&D/FMS de `4.3` y los `10` auxiliares sin plan de `4.4`.

### Coste de entrega en plazo (`54,5 pz/h`, `cov4`, `V300000`)

[`calcular_costes_cierre_plazo.py`](../scripts/fabricacion/calcular_costes_cierre_plazo.py)
publica `results/costes/costes-cierre-plazo-v300000.json` para los cupos del
[corte anual](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
(`303.471 / 303.471 / 303.779` entradas,
`/criterio_entrega/cupos_entradas_corte_anual`) y el
[refuerzo adoptado](criterio-modelado-evaluacion.md#refuerzo-de-mantenimiento-adoptado).
[`comparar_refuerzo_mantenimiento.py`](../scripts/fabricacion/comparar_refuerzo_mantenimiento.py)
publica `results/costes/comparativa-refuerzo-mantenimiento-v300000.json`, de donde
el primero toma el coste incremental de `cov4` y el traslado de `cov3_vent`. Cada
resultado se [lee en el almacén](busqueda-contexto.md) con su JSON pointer; los
siguientes son del registro de cierre salvo que se indique otro.

**Puente desde `base_valorada`** (`/puente_desde_base_307`):

- Parte de `/puente_desde_base_307/base_valorada`.
- `+307` preformas de cigüeñal:
  `/puente_desde_base_307/pasos_puente/1_hito1_307_preformas`.
- Preformas de la reserva de plazo:
  `/puente_desde_base_307/pasos_puente/2_preformas_reserva_plazo`.
- Energía marginal y comprobación de membranas:
  `/puente_desde_base_307/pasos_puente/3_transformacion_adicional`.
- Refuerzo `cov4`, tres personas:
  `/puente_desde_base_307/pasos_puente/4_refuerzo_mantenimiento_cov4`.
- Obra y equipos, sin importe por aparcamiento ni vestuarios:
  `/puente_desde_base_307/pasos_puente/5_modificaciones_equipos_obra_cov4`.
- Llega a `cierre_cov4_base`: `/puente_desde_base_307/cierre_cov4_base`.

El intervalo de `cierre_cov4_base` está en
`/puente_desde_base_307/cierre_cov4_intervalo` (extremos de escenario sin
cobertura estadística ni probabilidad asignada). En las seis trayectorias sin
bajas del calendario de ocho oleadas el plazo se cumplía con al menos
`49,75 h` de margen. El
[contraste vigente](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
con cobertura continua deja al menos `51,58 h`. La
[cola de `CUL-02`](criterio-modelado-evaluacion.md#cola-de-cul-02-y-ocupación-del-personal-directo)
cabe con los buffers finitos previstos. Los soportes y cunas específicos de
culata quedan explícitamente excluidos sin coste cero por exigir cotización a
medida no consultada a proveedores
(`/modificaciones_y_condicionadas/atribuible_a_cov4_en_base/buffers_culata`).

**€ por pieza buena liberada en plazo.** `comun_planta` está incluido en el total
de planta y queda sin repartir únicamente en el coste por pieza (`€/pz`). El
denominador principal son `300.000` buenas por familia
(`eur_pieza_buena/principal_300000` dentro de cada caso); el informativo, las
esperadas con `η` (`eur_pieza_buena/informativo_esperadas_eta`, con las
cantidades en `/criterio_entrega/buenas_esperadas_eta_por_familia`). Importes
anuales y unitarios por caso:

- `cierre_cov4_base` estima **`111.642.705,70 €/año`** con `295` personas en
  nómina (`/tabla_comparativa_eur_pieza_buena/0`). El refuerzo de mantenimiento
  añade `90.844,98 €/año` respecto a la base de comparación
  (`/puente_desde_base_307/pasos_puente/4_refuerzo_mantenimiento_cov4`).
- Ausencias del `5,72 %`, `6,39 %` y `7,71 %`, sumadas a `cov4`:
  `/tabla_comparativa_eur_pieza_buena/2`,
  `/tabla_comparativa_eur_pieza_buena/3` y
  `/tabla_comparativa_eur_pieza_buena/4`; nómina en
  `/sustituciones_ausencias_cov4`. Los importes valoran la nómina por rol del
  [cuadrante nominativo](dimensionado-plantilla.md#cuadrante-anual-por-rol). La
  reserva del escenario ampliado, previa a los
  [relevistas de pausa](dimensionado-plantilla.md#relevistas-de-pausa),
  eleva la nómina a `316` personas y añade
  **`597.674,28 €/año`** al cierre base. En las seis trayectorias con bajas
  del calendario de oleadas se entregaban los cupos con entre `46,68` y
  `52,38 h` de margen (`/criterio_entrega/contraste_con_bajas` y
  `plazo-reparto-u45.json#/casos`). Con cobertura continua el margen con
  bajas queda entre `49,32` y `52,80 h`
  (`plazo-cobertura-continua-u45.json#/casos`).
  Los picos de espera de culata caben en `ALM-ENT` (`144` piezas como
  máximo frente a `300` con cobertura continua). La cola de cigüeñal se
  cubre con la
  [regla de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta),
  repetida con cobertura continua.
- El traslado de preventivo de `cov3_vent` a `50 €/h` cuesta
  **`120.330,02 €/año`** más que el refuerzo interno `cov4`, sobre la nómina
  del reparto actual.
  `/tabla_comparativa_eur_pieza_buena/1`, con sus extremos en
  `/tabla_comparativa_eur_pieza_buena/1/intervalo_min_max`. La tarifa alta del
  preventivo externo aplicada solo a las horas trasladadas está en
  `/tabla_comparativa_eur_pieza_buena/1/contraste_tarifa_75_eur_h_solo_traslado_sobre_base`,
  y aplicada al bloque externo completo, en
  `/tabla_comparativa_eur_pieza_buena/1/contraste_tarifa_75_eur_h_bloque_completo_sobre_base`.
  En el registro de la comparación, las simulaciones y las horas están en
  `/alternativas/cov3_vent`, `/alternativas/cov4` y `/preventivo_externo`.

La evidencia de plazo de `cov3_vent` procede del reparto anterior a
`54,1 pz/h`. Una trayectoria con el `100 %` de averías mecánicas dejó piezas
sin liberar (`/tabla_comparativa_eur_pieza_buena/1/deficit_100pct_mecanico_piezas`).
El coste del traslado se imputa a `comun_planta`. En el reparto adoptado,
`cov3_vent` solo se compara económicamente.

**Conciliaciones y límites.**

- **Energía:** el recálculo a los cupos de cierre está en
  `/conciliaciones/energia_riesgo_25/cuantificado_a_cupos_cierre`. La referencia
  sigue siendo parcial e incorporar las cargas excluidas puede cambiar la banda
  eléctrica. La acometida, las potencias mecánicas en eje, los calentadores de
  baño y los puntos de recarga excluidos tienen distinta naturaleza física y no
  se convierten en consumo
  (`/conciliaciones/energia_riesgo_25/potencias_excluidas_por_naturaleza_fisica`).
- **Consumibles:** lo cubierto es el
  [bloque 4.4](#bloque-44-mantenimiento-externo-repuestos-y-consumibles-v300000)
  (`/conciliaciones/consumibles_y_reposicion_riesgo_31/cubierto_en_bloque_4_4_eur_ano`).
  Filos y muelas, recambios específicos y retirada de baños se estiman en los
  [costes complementarios](#costes-complementarios-del-cierre). El preventivo de
  auxiliares queda excluido sin coste cero
  (`/conciliaciones/consumibles_y_reposicion_riesgo_31/excluido_sin_coste_cero`).
- **Alcance de proveedor:** el peso de las preformas y los servicios de origen,
  en la base y a los cupos de cierre, están en
  `/conciliaciones/alcance_proveedor_riesgos_24_y_32/preformas_origen_vs_recepcion_interna_riesgo_24`.
  Los servicios de origen no son un ahorro demostrado. Siguen las exclusiones de
  los bloques `4.2a`, `4.2b` y `4.3`
  (`/conciliaciones/alcance_proveedor_riesgos_24_y_32/equipamiento_4_2a_4_2b_4_3_riesgo_32`).
- **Partidas condicionadas, no sumadas**
  (`/modificaciones_y_condicionadas/partidas_condicionadas_aparte_no_sumadas`):
  puente `4.2a` (`puente_4_2a_37_uds`), `OP-95`
  (`op95_superacabado_condicional`), desembolso
  inicial de `MODUS` y curso (`software_y_curso_modus_sup03`) y patio oeste con
  vial según CAD (`patio_oeste_y_vial_pci_cad_orientativo`), que no se añade sin
  recalcular la unión con la urbanización de `4.1`.
- **Ocupación directa medida.** `/ocupacion_laboral_medida` reparte la nómina
  directa de la base `4+2` medida (`7.200.552,04 €`) entre trabajo manual, marchas, pausas y disponibilidad con los seis
  casos sin bajas de `cov4`, relevo de `CUL-03`, cuatro zonas de cigüeñal y
  buffers finitos. El tiempo manual incluye el reglaje automático cuando el
  DES lo modela como manual. La disponibilidad incluye espera de
  sincronización y variabilidad, por lo que su valoración no es un ahorro.

### Costes complementarios del cierre

[`calcular_costes_complementarios.py`](../scripts/fabricacion/calcular_costes_complementarios.py)
publica `results/costes/costes-complementarios-v300000.json`. Estima partidas que
`cierre_cov4_base` no valora o solo cubre en parte y las suma aparte, sin modificar
la base ni repartirlas por familia. Es una estimación de Nivel 3 con extremos de
escenario. Cuando no hay una estimación central propia, la base es el punto medio.

- Complemento: `/complemento_eur_ano`, y su peso en
  `/complemento_sobre_transformacion_pct`.
- Cierre ampliado: `/cierre_cov4_ampliado_eur_ano`. Se calcula a partir del cierre
  publicado, así que hay que repetir el cálculo cuando ese cierre cambie.
- Partidas: `/partidas`. Lo que sigue sin precio está en
  `/excluido_sin_coste_cero`.

Para el estudio se toma la base, como equilibrio entre ahorro y cobertura. El máximo
solo mide la incertidumbre de las fuentes: no es un gasto previsto ni una opción.

**Garita y recepción de camiones** (`/partidas/acceso_y_seguridad`). Se adopta un
puesto de garita las 24 h de todo el año que controle el acceso, registre los
camiones y ordene su entrada. Se mantiene en los cierres porque entonces trabajan las
contratas del preventivo externo. La descarga y la carga siguen a cargo de los dos
conductores por turno.

- *Rotación.* Es un puesto, no una persona. Hay un vigilante en cada uno de los tres
  turnos de 8 h y lo cubren cinco en rotación
  (`/partidas/acceso_y_seguridad/vigilantes_en_rotacion`), porque con cuatro se
  superaría la jornada anual del convenio. Una secuencia posible es de dos mañanas, dos
  tardes, dos noches y cuatro días libres. Durante unas vacaciones los otros cuatro
  cubren el puesto. Para no pasar de las `176 h` mensuales del cuadrante anual
  (art. 52), los 31 días de vacaciones se parten en dos. El cuadrante, las bajas y los
  relevos corresponden a la empresa contratada. La tarifa se paga por hora de
  servicio, así que el coste ya incluye a los cinco.
- *Dotación por turno.* Basta un vigilante a la vez, sin auxiliares propios. Se contrasta con el
  escenario combinado del [DES de muelles](distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com),
  el peor de los ensayados, con retrasos y camiones sin cita
  (`/partidas/acceso_y_seguridad/peor_escenario`). Se toman `10 min` por registro, el
  extremo alto de los `5–10 min` que da
  [Opendock](https://blog.opendock.com/logistics-gate-management-systems) para el
  control manual. Es un dato de un proveedor de software, no un estudio de tiempos.
  Con otro registro igual a la salida el puesto sigue por debajo de media ocupación.
- *Práctica.* La [guía sectorial de ASPAPEL, p. 18](https://www.aspapel.es/sites/default/files/publicaciones/doc_595_guia_sectorial_carga_y_descarga_camiones._revision_2019.pdf#page=19)
  pide que el transportista se identifique y quede registrado antes de entrar. No se ha
  localizado una norma ni una fuente que fije cuántas personas hacen falta.
- *Reparto de funciones.* Según la [Ley 5/2014](https://www.boe.es/buscar/act.php?id=BOE-A-2014-3649),
  un conserje o auxiliar puede informar y controlar accesos y tránsito (art. 6.2),
  pero vigilar e impedir el paso corresponde a un vigilante habilitado (art. 32.1).
  El mismo artículo 6.2 admite que el vigilante haga además las tareas de acceso con
  carácter complementario.
- *Precio.* Tarifas máximas de `2026` de vigilante sin arma del
  [acuerdo marco de Aragón HAP_SCC_2024_20, pp. 2–3](https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=IFXqQNa7jj2LG0l5Q12zNcQMnfJpDEWixhNTXemh9O95xrQCBLujxRHJP4gSPib725D5hg1XFnIQMOQIblAFCaSdu%2Bm9KUXcgGutprowh%2FbDdQD9RyhUmzT4jZ2In4zL&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D#page=2):
  `21,93` y `25,02 €/h` en laborable, de día y de noche, y `24,35` y `26,82 €/h` en
  festivo. Se aplican como comparable a Tarancón. La jornada de `1.782 h` es la del
  [convenio estatal, art. 52](https://boe.es/diario_boe/txt.php?id=BOE-A-2026-8569).
- *Caseta y barreras.* Se valoran una caseta y dos barreras de `6 m`, una de entrada y
  otra de salida. El mínimo son `4.395,36 €` por la garita de control de vehículos
  adjudicada por la Diputación de Sevilla en `2024`
  ([expediente 2024/000839-PCM](https://www.alicitar.es/licitacion/7488076/el-objeto-de-la-presente-contratacion-es-el-suministro-de-un-modulo-prefabricado),
  cuya ficha no da medidas ni equipamiento), más
  [`725 €`](https://www.elinstaladorelectricista.es/barreras-automaticas-para-control-de-parkings-e-instalaciones/2291-kit-barrera-berta-6-metros-uso-intensivo-con-cuadro-de-control.html)
  por barrera en tienda, sin montaje. El máximo sale del
  [presupuesto de `2018` de una nave logística de Correos en Barajas](https://contrataciondelestado.es/wps/wcm/connect/PLACE_es/Site/area/docAccCmpnt?DocumentIdParam=00f128bc-ea22-4bf1-bb2e-c7eedfa0a8c0&cmpntname=GetDocumentsById&source=library&srv=cmpnt#page=13):
  `10.180,18 €` por una caseta de `4 × 2,4 m` con climatización y `3.324,62 €` por
  barrera, ambas instaladas (pp. 12 y 13 del PDF). Todo se valora sin IVA, porque el
  soportado es deducible
  ([art. 92 de la Ley 37/1992](https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740)) y
  no llega a ser coste. La adjudicación y la tienda ya lo excluyen. El total de Correos
  (p. 407) es la mera suma de partidas, es decir, la ejecución material del
  [art. 131 del RD 1098/2001](https://www.boe.es/buscar/act.php?id=BOE-A-2001-19995). Se
  le añade el `19 %` de gastos generales y beneficio industrial ya usado en la nave. La caseta adjudicada y los precios de Correos se llevan a septiembre de
  `2026` con el índice de costes de edificación del Ministerio de Transportes
  ([Banco de España, serie BE_25_7.4](https://www.bde.es/webbe/es/estadisticas/compartido/datos/csv/be2507.csv)),
  cuyos últimos meses son provisionales. Se amortizan al mismo `10 %` anual que los
  muelles de `4.1`. No se ha encontrado un precio comprobable de garita con aseo.

**Plus de domingos y festivos** (`/partidas/plus_domingos_festivos`). La
[semana de domingo a viernes](dimensionado-plantilla.md#cuadrante-anual-por-rol)
trabaja 2 h dentro de cada domingo o festivo de apertura. El
[convenio del metal de Cuenca, art. 13](https://www.asprometal.es/convenios_colectivos/16/582-ConvenioCuenca2025-2028.pdf)
fija `50 €` al mes cuando el calendario a turnos incluye domingos o festivos. No
aclara si basta con dos horas, así que se paga a toda la plantilla a turnos, los
12 meses y con cotización. La nocturnidad de esas horas ya estaba en la nómina.
Aquí se valora la nómina de `cov4`. El resto de la plantilla a turnos se añade en
el cierre P08 (`ajuste_plus_domingos_festivos`). Las reservas opcionales de
relevistas y mandos no lo incluyen.

**Formación** (`/partidas/formacion`). El gasto anual toma los gastos en formación
profesional por trabajador del CNAE 29 en la
[EACL del INE](https://ine.es/dyngs/Prensa/EACL2025.htm) (tabla `49236`):
`103,55 €` en `2025` y `189,18 €` en `2024`. La formación inicial se paga una vez y
queda fuera del total anual (`/inicial_unica_fuera_del_total_anual`). Suma las
`20 h` de prevención por oficio del
[convenio estatal del metal, anexo II](https://boe.es/buscar/doc.php?id=BOE-A-2022-479)
para toda la nómina y la habilitación en `OP-20` y en cigüeñal. No hay horas
publicadas para esa habilitación. Se usa la media de `22,9 h` por trabajador formado
de [FUNDAE, 2024](https://www.fundae.es/docs/default-source/publicaciones-y-evaluaciones/publicaciones-estad%C3%ADstica/formaci%C3%B3n-en-las-empresas-2024_-total-nacional.pdf),
que no acredita el dominio del puesto. El precio va de `10,7 €/h` por participante
(coste medio bonificado presencial, misma fuente) al módulo de `13 €/h` de la
[Orden TAS/2307/2007](https://www.boe.es/buscar/act.php?id=BOE-A-2007-14591). Las
horas de quien aprende ya están en la nómina.

**Recambios** (`/partidas/recambios`). El mínimo aplica el reparto de la encuesta de
la [AEM](https://www.aem.es/agenda/como-mejorar-la-productividad-en-mantenimiento-1-1-1),
`30 %` de materiales y `70 %` de mano de obra propia y contratada, sobre el
mantenimiento propio y el externo ya valorados. El máximo es el `2,5 %` anual del
precio de compra que recogen
[Hu et al., p. 1](https://pure.port.ac.uk/ws/portalfiles/portal/7631702/OR_in_Spare_Parts_Management_post_print1.pdf),
aplicado a las máquinas de `4.2a` y `4.2b`. Ambos se refieren solo a materiales y no
repiten mano de obra. Se descuentan los repuestos del bloque `4.4`.

**Herramienta de corte** (`/partidas/herramienta_corte`). Sandvik sitúa la
herramienta en el `3 %` del coste de una pieza, con un `17 %` de material
([MMS](https://www.mmsonline.com/articles/cutting-costs-with-cutting-tools-instead-of-life-or-price-look-to-capability)),
y en el `3–5 %` del coste total de producción
([Machinery Market, 2026](https://www.machinery-market.co.uk/news/41556/Is-2026-the-time-to-rethink-tooling-costs)).
Como aquí la preforma pesa mucho más, el porcentaje se refiere al coste sin material
ni herramienta: `3/80` y `5/78` sobre la transformación del cierre. Cubre filos y
muelas en conjunto, sin separar la muela CBN. Las fuentes no aclaran si incluyen
portaherramientas, que ya están en `4.4` y no se descuentan.

**Retirada de baños** (`/partidas/retirada_banos`). Los volúmenes salen de las
renovaciones del bloque `4.4`, con densidad `1`. Se aplica a todos los baños el
precio de la emulsión agotada (LER `120109`) de un
[contrato de NILSA, OM 09/25](https://hacienda.navarra.es/sicpportal/mtoGeneraDocumento.aspx?DOA=250902080914F0918706&DOL=1),
`113,34 €/t`. Ese contrato es de muy poca cantidad y cobra las rutas de recogida
aparte. El volumen puede quedarse corto: el proveedor alemán que sirve de contraste en
energía declara entre `364` y `500 t` anuales de residuo de taladrina (p. 11).

**Calibración** (`/partidas/calibracion`). Una calibración anual por hipótesis de la
balanza analítica, `71,45 €`, y de la estufa, `113,60 €`, según la
[tarifa para empresas de la Universidad de Las Palmas, pp. 1 y 4](https://www.ulpgc.es/sites/default/files/ArchivosULPGC/boulpgc/2025/20250404/tarifas_servicios_cientificos.pdf).
La tarifa de estufa cubre de `5` a `80 °C`. No declara acreditación ni IVA, y no
incluye el envío. Para la CMM y el banco de preajuste no hay tarifa pública.

**Energía** (`/partidas/energia`). Completa la referencia del bloque 3 con medidas
de equipos comparables y recalcula la banda de precio con el consumo total:

- *Centros y tornos.* La base aplica a las 64 máquinas la demanda media medida en un
  [centro COMAU Urane 25 de una línea de automoción, UNAM 2024, p. 34 del PDF](https://tesiunamdocumentos.dgb.unam.mx/ptd2024/jul_sep/0860586/0860586.pdf#page=34):
  `11,196 kW` durante la ocupación y `4,754 kW` en reposo el resto de la apertura. El
  mínimo usa los `44.000 kWh/año` de un centro de cinco ejes según el
  [PTW de Darmstadt](https://interempresas.net/MetalMecanica/Articulos/32784-Posibilidades-de-ahorro-de-energia-en-las-maquinas-herramienta.html),
  y el máximo, la demanda en producción toda la apertura. Aplicarlo a tornos y
  rectificadoras es una extrapolación.
- *Lavadoras.* `5,5 kWh` por carga de 12 minutos,
  [LPW](https://www.lpw-reinigungssysteme.de/teilereinigung-basics/betriebskosten/?setlang=en),
  es decir `27,5 kW`. El mínimo es la mitad, por la reducción de hasta el `50 %` con
  [control según demanda](https://industrieanzeiger.industrie.de/technik/fertigung/spritzige-ideen-sparen-strom/).
  Se descuenta el secado de `CUL-03` ya valorado.
- *AGV.* Batería y autonomía del
  [MiR1200](https://www.konicaminolta.com.au/wp-content/uploads/2025/06/MiR1200-Pallet-Jack-Specifications-2.101.pdf#page=9)
  para los 18 vehículos activos, sin pérdidas de carga.
- *Servicios.* Refrigeración de proceso, aire comprimido, ventilación, climatización
  y alumbrado como el `37–68 %` del consumo de las máquinas. Es la lectura de la
  figura 11, con y sin medidas de ahorro, de
  [Weeber et al., 2018](https://publica-rest.fraunhofer.de/server/api/core/bitstreams/8221e8e3-a962-4f36-b417-1398ed87b057/content#page=6).

El consumo total está en `/partidas/energia/consumo_kwh_ano/total`. Como contraste,
[Schabmüller Automobiltechnik](https://www.emas.de/fileadmin/user_upload/ue/reg/DE-155-00141_Schabmueller-Automobiltechnik.pdf#page=7),
que mecaniza aluminio para motor a tres turnos, declara entre `6.914` y `9.951 MWh`
anuales de `2020` a `2023`. Su programa y su parque son distintos, así que solo sirve
para comprobar el orden de magnitud. El temple de `OP-70` sigue fuera por falta de un
consumo fiable.

### Estructura de planta y alcance de los proveedores

El cierre publicado sirve de referencia para comparar los
[mandos de sección](mandos-turno.md), la [ingeniería de proceso](ingenieria-planta.md)
y los [servicios generales](servicios-planta.md). La
[conciliación de plantilla](dimensionado-plantilla.md) distingue entre
la presencia en planta y la nómina de cada modalidad de limpieza.
El coordinador de turno sigue en la nómina de taller. La garita y el registro
de camiones permanecen juntos en `/partidas/acceso_y_seguridad`. Recibir a
una visita concertada en oficinas es una actividad distinta.

Como referencia del reparto de tareas, [USA Group](https://usagroup.es/jobs/process-engineers-mserrano/)
asigna a ingeniería de proceso la definición de herramientas y utillajes para
nuevas referencias. [CMZ](https://www.cmz.com/es/ingenieria/) ofrece apoyo en
procesos, programación CAD/CAM, automatización y formación. La disponibilidad
comercial de ese apoyo no demuestra que esté incluido en cada máquina.
En la [integración de las 28 máquinas](#integración-y-útiles-de-las-28-máquinas)
ya se presupuesta asistencia del proveedor para ajustar interfaces y probar
programas con pieza. La carga interna de arranque se limita al trabajo propio
de definición, coordinación y aceptación. Si el mismo personal lo ejecuta
dentro de su jornada, esas horas reducen su capacidad para mejoras y no
generan una segunda nómina.

Para estimar la prevención externa se toma como referencia histórica el
[pliego del Ayuntamiento de Fraga, p. 5](https://contrataciondelestado.es/wps/wcm/connect/PLACE_es/Site/area/docAccCmpnt?DocumentIdParam=22f521eb-8a1d-4207-8ba5-731466a91d7d&cmpntname=GetDocumentsById&source=library&srv=cmpnt#page=5).
El máximo mensual sin IVA por trabajador comprende 3,28 € de gestión y
servicio ajeno, 4,59 € de reconocimiento y 2,53 € de vigilancia colectiva.
Se aplica como sensibilidad a la plantilla propia, excluyendo contratas y
visitas. La persona interna organiza el acceso, coordina con los mandos y
sigue las acciones. La estimación externa corresponde al servicio
especializado. El pliego municipal de 2022–2024 no determina la modalidad
preventiva ni el precio de las evaluaciones específicas del taller.

### Implantación y soporte de AGV/AMR (P06)

Para comparar ofertas de [implantación](intralogistica-automatizada.md#implantación-y-aceptación-de-las-alternativas-de-p05)
se separan las siguientes referencias. Ninguna se suma al presupuesto de U-45.

| Concepto | Tarifa y límite de comparación |
| --- | --- |
| Ingeniería y arranque, una vez | [The Mobile Robot Company, J1600, tarifa 2026](https://info.mobilerobot.com/es-es/applications/planning/deployment-scope-examples/) ofrece por 10.000 € la preparación y cinco días de implantación. Incluye viabilidad, riesgos, hasta 25 puntos de depósito, validación, formación grupal y práctica individual hasta seis operadores, asistencia y aceptación. Integrar máquinas o software y configurar la flota son extras. |
| Equipamiento y software | El mismo catálogo ofrece Advanced por 14.500 € y Fleet Manager por 6.500 €/robot. No se presupone periodicidad ni equivalencia con AMS. El [cargador J1600](https://info.mobilerobot.com/documentation/installation/charger-installation/) cuesta 3.600 € manual u 8.400 € automático, aparte del vehículo. |
| Red y soporte | [IBITIC](https://ibitic.com/redes-corporativas-pymes/) anuncia red de nave desde 950 € y soporte básico de red desde 79 €/mes, más IVA. Falta medir cobertura, equipos, cableado e itinerancia industrial. El soporte de red no cubre la flota. |
| Formación específica | [J+K](https://jk.de/MiR-User-Training-bei-J-K/42090001) anuncia por 1.500 € sin IVA dos días de prácticas con MiR250, mapas, misiones, fallos y mantenimiento básico. No acredita formación de todos los turnos ni del MiR1200. |

Como contraste de lo que puede venir incluido, el precio inicial es de
`45.000 €` por Open Shuttle de KNAPP, con software incluido; no incluye una
desagregación pública de ingeniería, adaptación del edificio, integración,
formación o pruebas. KNAPP identifica esos conceptos como costes adicionales
del proyecto y describe los gastos recurrentes de mantenimiento, servicio,
actualizaciones, licencias, energía y desgaste, pero no publica tarifas para
ellos ([KNAPP](https://www.knapp.com/en/open-shuttle-autonomous-mobile-robot-amr/)).
Es un precio de partida de producto, no una cotización comparable para U-45.

SAFELOG publica un precio desde `20.000 €` para la versión básica S3; batería
auxiliar y navegación avanzada pueden elevarlo. Su gestor de flota IntelliAgent
está incluido. La empresa enumera implantación, integración, planificación y
servicios como componentes del coste de proyecto, pero declara que las
necesidades del caso impiden fijar un precio universal. Ofrece tres niveles de
mantenimiento (Basic, Standard y Premium), sin tarifas públicas. El dato sirve
solo como referencia de hardware ([SAFELOG](https://www.safelog.de/en/mobile-transport-robots-costs/)).

Para soporte, MiR indica que el primer año de SLA Standard está incluido en el
precio de cada robot nuevo: soporte por portal, respuesta a tickets en ocho
horas, prioridad para respuesta presencial, descuento del 10 % en repuestos,
horas de soporte y cursos, y lista de mantenimiento preventivo. Sus servicios
anuales adicionales y productos sueltos (inspección, evaluación Wi-Fi,
formación técnica y soporte de actualización) no tienen precio publicado
([catálogo MiR Service](https://www.cobots.ch/wp-content/uploads/2025/12/MiR-Main-Brochure-EN-web.pdf#page=13)).
No se debe volver a cargar el primer año de SLA ni la formación general ya
presupuestada; habría que cotizar las renovaciones posteriores si se eligiese
esta familia.

El cierre conserva los precios de KNAPP y SAFELOG como
referencias públicas de producto, sin extrapolarlos a los vehículos concretos
ni sumarlos al coste de implantación. Para U-45 quedan sin precio público y
dependen de oferta a medida el levantamiento y mapa, ingeniería de rutas y
tráfico, interfaces con máquinas/puertas/almacén, adecuación física y
señalización, infraestructura Wi-Fi si procede, puesta en marcha y aceptación,
formación específica, mantenimiento anual, repuestos y licencias renovables.
Separar inversión en obra, estaciones e integración de los gastos únicos de
arranque y del soporte anual. En ambas opciones descontar lo ya cubierto por
formación general, cargadores incluidos y licencia AMS de los equipos comunes.
Para ENT y PT comparar por separado las interfaces y recarga automáticas con
la adaptación para conductores y el local de plomo si procede. Sustituir la
licencia presupuestada si cambia el gestor. El [umbral de P05](costes-manutencion.md)
solo sigue siendo aplicable sin ajustes si los gastos omitidos se compensan.
El número de vehículos del escenario no define por sí solo el alcance de
integración ni las interfaces; sin ofertas homogéneas no es defendible un
total de implantación ni un coste anual comparativo. AGVE confirma que Wi-Fi,
servidor/controlador, MES/PLC, puertas y pavimento afectan al coste y recomienda
dos preventivos al año, pero tampoco publica precios
([AGVE Italia](https://www.agve.it/costo-di-un-carrello-agv/)).

### Equipamiento adicional de SUP-08

El [cálculo de dotación](../scripts/distribucion_planta/valorar_dotacion_p07.py)
aplica `TARIFAS` al exceso de cada elemento sobre la dotación de diseño de
[P07](distribucion-planta.md#encaje-de-la-plantilla-ampliada). Se supone que
la partida original de nave cubre esa dotación. Una oferta que ya incluyera
el incremento obligaría a retirarlo. En limpieza externa se reserva el mismo
número de taquillas que con personal propio hasta conocer la rotación real.

Precios unitarios de referencia sin IVA, consultados el 19 de diciembre de 2026.

| Elemento | €/ud | Alcance |
|---|---:|---|
| [Taquilla de ropa limpia y sucia](https://tustaquillas.com/taquillas-metalicas/taquilla-de-ropa-limpia-y-ropa-sucia) | 165,00 | Una puerta y división interior, 40 × 50 cm en planta. Transporte aparte. |
| [Plato de ducha](https://carm.generadordeprecios.info/rehabilitacion/Senalizacion_y_equipamiento/Aparatos_sanitarios/Duchas/Plato_de_ducha_de_porcelana_sanitaria_0_0_0_0_0_1_0_0_0.html) | 192,50 | Porcelana de 80 × 80 cm, desagüe, sifón, sellado y colocación. Referencia de rehabilitación en Murcia, sin grifería ni cabina. |
| [Inodoro](https://generadordeprecios.info/obra_nueva/Senalizacion_y_equipamiento/Aparatos_sanitarios/Inodoros/SAI005_Inodoro_con_tanque_bajo__de_porcela_0_0_0_1_0_0_0.html) | 438,42 | Tanque bajo, asiento, mecanismo y colocación. |
| [Urinario](https://generadordeprecios.info/obra_nueva/Senalizacion_y_equipamiento/Aparatos_sanitarios/Urinarios/Urinario_de_porcelana_sanitariac26_0.html) | 266,66 | Grifería temporizada, sifón y colocación. |
| [Lavabo](https://generadordeprecios.info/obra_nueva/Senalizacion_y_equipamiento/Aparatos_sanitarios/Lavabos/SAL045_Lavabo_con_pedestal__de_porcelana_sc17_0.html) | 155,86 | Pedestal, sifón, sellado y colocación. |

Las partidas de CYPE estiman costes directos. Quedan fuera las redes de
fontanería y ventilación, las divisiones, los acabados y las adaptaciones
accesibles. El importe de **`24.995,30 €`** en el caso tripulado con relevo
compartido de almacén (`134` taquillas `22.110,00 €` + aparatos sanitarios
`2.885,30 €`) corresponde al **escenario conservador condicionado al
criterio estático INSST** (`n = 144`: `21` duchas, `12` inodoros, `5` urinarios
y `19` lavabos), coherente con [distribución en planta](distribucion-planta.md#vestuarios-espera-y-superficie);
con la punta simultánea de ocho grupos sin solape (`paso 8`, `14 <= 16` duchas) el
déficit se limita a mobiliario (taquillas). Ambas lecturas dependen del
relevo en ocho grupos y del reparto interior. Se mantiene la envolvente
sin presupuestar una ampliación ni dar por resueltas las maniobras de almacén.

### Cierre conjunto de U-45 para V300000

El [cálculo de P08](../scripts/fabricacion/calcular_costes_cierre_p08.py)
publica `results/costes/costes-cierre-p08-v300000.json`. Para comparar
alternativas se mantienen los cupos de entrega, `cov4`, la ingeniería base
y diez mandos por turno. Cada clave de `/casos` combina una de las cuatro
dotaciones de manutención con limpieza propia o externa.

**Referencia presupuestaria cerrada.** Con transporte horizontal automatizado
común (`23` AGV/AMR físicos: `19` activos + `4` en reserva física `N+1`), retráctiles de almacén tripuladas (`4` activas + `1`
reserva física, relevo compartido), tres conductores residuales, reparto `4+3` en cigüeñal (`80` directos/turno) y limpieza externa, la estimación parcial
cerrada en P08 es de **121.261.167,81 €/año** para **530 personas propias**
(`/casos/tripulado_3_residuales_4_almacen_externa`, claves
`total_eur_ano` y `plantilla_propia`). El tercer conductor residual, necesario
por el [intercambio de vacíos en los muelles](dimensionado-plantilla.md#dos-frente-a-tres-conductores),
suma `+123.151,06 €/año` y `+4` personas frente al caso con dos: nómina,
amortización de la contrapesada (`20.400 €`), plus de domingos y festivos y
formación. Las cinco retráctiles autónomas
(`ALM_5N_RETRACTIL`) quedan como alternativa sin cotización por no haberse
consultado a fabricantes; el umbral de sobrecoste de P05 (`6.009.874 €`) se conserva como
criterio de viabilidad futura. En el caso tripulado el recorrido entre
almacenes cabe en el relevo, aunque un único relevista no cubre los cuatro
titulares. La limpieza externa presenta menor coste central en las cuatro
comparaciones, condicionado al alcance contractual real de la contrata (no
consultado a proveedores). El [ensayo de plazo](criterio-modelado-evaluacion.md#cobertura-continua-y-alcance-de-la-comparación)
evalúa el taller con suministro disponible: las doce trayectorias con
cobertura continua liberan los cupos. El [servicio de almacén](servicio-manutencion.md)
se ensaya aparte, por lo que esta referencia presupuestaria no sustituye la
comprobación integrada de toda la planta.

**Cómo reconstruir el total.** A `/base_cierre_eur_ano/total_planta` se
suman una vez las partidas de `pasos_eur_ano` del caso.

1. Se aplica la reserva de ausencias a la nómina de partida. Se sustituye
   el coste de sus conductores por el de los titulares y relevistas de P05.
   Los demás relevistas de P02 se incorporan por zonas. El coordinador,
   los cuatro técnicos de mantenimiento y las entregas entre turnos ya
   figuran en la base con sus ajustes de plantilla.
2. Se añaden mandos, ingeniería y servicios. `servicios_desglose_eur_ano`
   separa la nómina y la factura de limpieza dentro de esa partida.
   La garita sigue en complementos. La prevención especializada se muestra
   aparte en `prevencion_externa_sensibilidad_eur_ano`.
3. La flota tripulada conserva la amortización de las cinco retráctiles y
   retira sus licencias AMS. La automática conserva las licencias y elimina
   la amortización calculada con precio tripulado. La tercera contrapesada
   solo entra en la variante que la utiliza. La inversión de referencia
   de P05, incluidas las partidas comunes de estanterías y manutención,
   se consulta en `capex_flota_referencia_eur`. **Falta el precio de las cinco
   autónomas**. La diferencia entre totales parciales es el máximo coste anual
   adicional que admite la opción de menor importe antes de igualar a la otra,
   sumando amortización y diferencias recurrentes. El [umbral de P05](costes-manutencion.md)
   compara con relevo compartido y tiene otra base de cálculo.
4. Se suman los complementos y se ajustan la formación anual a la nómina propia y
   el plus de domingos y festivos a la plantilla a turnos.
   `sensibilidad_complementos_total_eur_ano` varía esas partidas manteniendo
   fijo el resto. La energía y los recambios conservan la referencia anterior.
   Los consumos por ciclo y recarga disponen de acotación pública informativa
   (Bloque E, no sumada al total), mientras que mantenimiento diferencial,
   renovaciones y licencias de integración requieren oferta no consultada a
   proveedores. El soporte incluido por el proveedor se descontaría antes de
   añadir otro contrato.

**Coste por pieza buena.** `familias_eur_ano_referencia` incorpora a cada
familia sus sustituciones y los relevistas exclusivos. Se divide entre
300.000 en `familias_eur_pieza_buena_sin_comunes`. Recepción compartida,
estructura y diferenciales sin reparto quedan junto con los comunes de
partida en `comun_y_diferenciales_no_asignados_eur_ano`. La media de planta
(`total_eur_pieza_buena_media`) divide el total entre 900.000 piezas buenas
de tres tipos distintos. No es el coste de una familia ni de un juego.

**Alcance explícito de costes (qué entra, qué es informativo y qué queda fuera sin coste cero).**

- *Incluido en el total P08 (`121.261.167,81 €/año`, `530` personas propias):*
  preformas con cupos de cierre, laboral de taller (`cov4`, con reparto `4+3` en
  cigüeñal y `80` directos/turno), relevistas de
  pausa, `10` mandos/turno, ingeniería base (`16`), servicios diurnos (`12`) y
  limpieza externa, energía parcial, fábrica/maquinaria/estanterías/flota
  común + `5` retráctiles tripuladas y la tercera contrapesada, mantenimiento externo/consumibles y
  complementos (garita 24 h, formación anual ajustada, plus de domingos y festivos, recambios, herramienta,
  retirada de baños, calibración y energía restante estimada; base de complementos `2.306.930,83 €/año`).
- *Referencias públicas informativas y sensibilidades (no sumadas al total):*
  energía por ciclo VDI 2198/Eurostat (`~0,22–0,23 €/h` autónoma frente a
  `~0,46–0,68 €/h` tripulada en banda IC `X_VAT`), catering de visitas
  (`5,00–7,50 €/persona`), prevención especializada
  (`prevencion_externa_sensibilidad_eur_ano`, `66.144,00 €/año`), equipamiento
  adicional de `SUP-08`/P07 sin amortizar (`24.995,30 €` en tripulado),
  **dos plumas giratorias de columna de `250 kg` con polipasto eléctrico para
  `OP-30/40/50`** (orden de magnitud Nivel 3: **`17.734,00 €`** sin IVA de
  inversión base, **`2.128,08 €/año`** al `12 %` LIS, a partir de
  [`8.867 €` sin IVA](https://www.jungheinrich-profishop.es/p/grua-giratoria-vetter-incl-polipasto-de-cadena-electrico-liftket-version-de-columna-290275-233200)
  por una pluma Vetter de `250 kg` y brazo de `3,895 m`; faltan el sobrecoste
  por mayor altura de columna y alcance de `5,0 m`, el montaje/anclaje en solera
  y la confirmación del peso de la fresa por el fabricante), **existencias
  adicionales de preformas en `ALM-ENT`** tras el traslado de vacíos a `ALM-PT`
  (`traslado-vacios-alm-pt-u45.json#/reposicion`, valor de inmovilizado sin
  bastidores metálicos ni gasto anual: **`649.103,64 €`** para el reparto
  **adoptado** de `184` bastidores adicionales de culata / `193` de tapa / `134`
  de cigüeñal que cubre dos cortes de `48 h` en cualquier fecha con cero pérdida;
  como contraste, `105` bastidores/familia costaban `412.738,20 €` solo para
  `j30`/`j200`; el carril de retorno en `OP-IN` y las `1+3` retráctiles no
  añaden más equipos ni nómina que el tercer conductor residual ya incluido),
  formación inicial única y carga temporal de arranque de ingeniería.
- *Excluidas sin coste cero (no consultadas a proveedores / fuera del alcance
  digital del TFG):* cinco retráctiles autónomas (`ALM_5N_RETRACTIL`), soportes
  y cunas específicas de culata, implantación/obra/integración específica P06,
  mantenimiento diferencial AGV frente a tripulada, preventivo y ruedas de la
  tercera contrapesada, señalización, defensas y acondicionamiento del carril de
  vacíos de `OP-IN` y bastidores metálicos adicionales (sin tarifa pública
  comparable), renovaciones e integración
  WMS/MES, salarios de mercado de ingeniería y dirección, alcance contractual
  real de la contrata de limpieza y evaluaciones/modalidad preventiva
  definitiva del taller.
- *Reservas de refuerzo fuera de nómina base:* las `+7` personas de reserva
  mixta de relevistas (`201.046 €/año`) y las `+4` personas de reserva de
  mandos (`129.462 €/año`) para bajar los huecos por debajo del `5 %` quedan
  documentadas como opciones de refuerzo/sensibilidad fuera de la nómina base
  cerrada de P08 (`530` personas propias; `509` en la alternativa automática no
  adoptada).

**Inversión y arranque.** `dotacion_p07_inversion_eur` recoge el equipamiento
adicional sin amortizar; `/formacion_inicial_eur` conserva la referencia
inicial de taller y `/ingenieria_arranque` separa la carga temporal. Las horas
cubiertas en jornada no generan otra nómina. Quedan fuera del total el refuerzo
externo, la capacitación específica adicional, las pruebas de aceptación y las
[interfaces y obras de P06](#implantación-y-soporte-de-agvamr-p06), no
consultadas a proveedores.

### Verificación de tarifas públicas (Bloque E)

Comprobación exhaustiva en fuentes públicas europeas y españolas (consulta:
20 de diciembre de 2026) sobre las seis partidas excluidas del cierre P08.
Solo se incorporan a presupuesto tarifas públicas comparables; las partidas sin
tarifa de mercado comparable permanecen fuera del total (sin coste cero):

- **Consumos energéticos por ciclo y recarga (referencia pública verificable):**
  las fichas oficiales VDI 2198 de retráctiles eléctricas tripuladas publican
  `3,3 kWh/h` ([Jungheinrich ETV 216i, 09/2024](https://media-live2.prod.scw.jungheinrichcloud.com/resource/blob/1693880/eacd2d4fba8da556cb7387de2e8220ff/etv-216i-2021-specsheet-en-2024-09-pdf-data.pdf)),
  `3,7–4,3 kWh/h` ([Linde R16/R20, 12/2024](https://www.linde-mh.com/media/Datasheets/EN_ds_r14_r25_hd_w_n_1120_en_d_1224_view.pdf)),
  `3,56–3,59 kWh/h` ([STILL FM-X 17/20](https://data.still.de/assets/products/Vehicles/Reach_Trucks/FM-X/pdfs/FM-X_EN_TD.pdf))
  y `3,7–4,7 kWh/h` ([Toyota RRE160H/200H, 03/2025](https://media.toyota-forklifts.eu/published/21844_Original%20document_toyota%20mh.pdf));
  la versión autónoma [Linde R-MATIC (06/2023)](https://www.linde-mh.se/media/Datasheets/EN_ds_r_matic_1120_en_b_0623_view.pdf)
  publica `1,59 kWh/h` a `15 ciclos/h` (`≈ 0,106 kWh/ciclo`). Los cargadores
  publican rendimientos del `92,4–95 %` ([SLH 700i Li-ion](https://media-live2.prod.scw.jungheinrichcloud.com/resource/blob/1966684/6399fc6d4e9dd732a4647fe71da9692e/technische-fiche-slh-700i-data.pdf)
  hasta `94 %`; [SLH 700 plomo](https://media-live2.prod.scw.jungheinrichcloud.com/resource/blob/1966682/bb6c53d828f643eefc1dc40d9f4f68b0/technische-fiche-slh-700-data.pdf)
  hasta `95 %`; [ELH 24/35](https://media-live2.prod.scw.jungheinrichcloud.com/resource/blob/1486738/311bb6071511a04a36640ac3183dadfa/elh-24-35-specsheet-en-elh-24-35-pdf-data.pdf)
  `92,6 %` Li-ion / `92,4 %` plomo). Con la tarifa industrial de España
  [Eurostat `nrg_pc_205` (`2026-S1`, `X_VAT`)](https://ec.europa.eu/eurostat/databrowser/view/nrg_pc_205/default/table?lang=en)
  (`0,1336 €/kWh` banda IC, `0,1177` ID, `0,1048` IE; `0,1604` IC / `0,1413` ID
  en `I_TAX`), el coste energético directo de red resulta de orden `~0,22–0,23 €/h`
  en autónoma (`15 ciclos/h`, `~0,27–0,28 €/h` en `I_TAX`) frente a
  `~0,46–0,68 €/h` en tripulada (`X_VAT` banda IC, `~0,56–0,82 €/h` en `I_TAX`,
  con rendimiento de cargador del `92,4–95 %`). Queda como acotación informativa
  sin modificar el bloque de energía de P08 al no haberse fijado un perfil
  medido de ciclos por turno.
- **Catering de visitas (tarifa pública española verificable):**
  [Madrid Catering Coffee Breaks 2025](https://eventosmadridcatering.com/wp-content/uploads/2025/03/MC-Coffee-Breaks-2025.pdf#page=2)
  publica `5,00 €/persona` (básico dulce) y `7,50 €/persona` (combinado/fruta,
  sin IVA, pedido mínimo `100 €`, transporte aparte); en contratación pública,
  [CNMC (2026)](https://www.cnmc.es/sites/default/files/6933924.pdf#page=1)
  fija `13,50 €/coffee break` y `48,00 €/brunch`. Para los `500` visitantes/año
  de hipótesis en [servicios de planta](servicios-planta.md#visitantes-y-garita),
  respalda la sensibilidad de `5–10 €/visitante` (`2.500–3.750 €/año` a tarifa
  unitaria, o `10.000 €/año` aplicando el pedido mínimo por grupo), sin sumar
  al total P08 hasta fijar frecuencia y logística.
- **Partidas confirmadas solo bajo oferta (sin tarifa pública comparable,
  excluidas del total):**
  1. *Cinco retráctiles autónomas (`ALM_5N_RETRACTIL`)*: Linde R-MATIC, Toyota
     RAE160 y STILL FM-X iGo no publican PVP; las referencias editoriales
     secundarias ([AGV Network](https://www.agvnetwork.com/agv-reach-truck),
     `~115.000–130.000 €/vehículo`) no son tarifas vinculantes ni comparables
     en capacidad e integración.
  2. *Soportes y cunas específicas de culata*: los útiles de powertrain se
     cotizan a medida ([Schneider Logistics](https://schneider-logistics.de/produkt/sonderladungstraeger-fuer-powertrain),
     sin precio); los contenedores genéricos con separador (`139,90–404,90 €/ud`
     en catálogos europeos) no acreditan protección ni geometría de culata.
  3. *Mantenimiento diferencial AGV frente a tripulada*: sin contratos públicos
     homogéneos de retráctiles autónomas; las licitaciones de AGV hospitalarios
     (`~18.144 €/AGV·año` en contratos integrales con operación y control) no
     son comparables 1:1 con contratos base de tripuladas (`250 €/ud·año` sin
     repuestos, VEIASA).
  4. *Renovaciones y licencias de integración WMS/MES*: las licencias AMS 2.0
     (`2.991,46 €/veh·año`) ya están incluidas en el Bloque 4.3 y `VDA 5050` es
     un estándar abierto sin licencia; las tarifas de integración WMS/MES y
     renovaciones del gestor de retráctiles autónomas requieren oferta.

## Orden de desarrollo posterior

Cada bloque indica qué cubre su estimación y qué queda fuera. Se emplean
fuentes públicas sin solicitar presupuestos. **El estudio de costes está cerrado**:
lo que no tiene precio público figura como exclusión sin coste cero y no queda abierto.

1. **Bloque 1 — Preformas:** estimación de Nivel 3 para las tres familias a salida de fábrica, sin flete externo. El desglose de materia prima, conversión y servicios de origen es orientativo.
2. **Bloque 4.1 — Fábrica: emplazamiento y nave (`V300000`):** **completado**
   (`2026-12-06`) con carácter orientativo para la parcela `I-12` de Tarancón y
   la nave `U-45` comercial, actualizada a `4` muelles según el DES de la jornada punta.
3. **Bloque 2 — Laboral de fabricación (`V300000`):** **completado**
   (`2026-12-06`) con coste empresa anual `2026` del Convenio del Metal de
   Cuenca (`2025–2028`) y cotización TGSS `2026` para la dotación operativa
   de comparación (`88` puestos/turno en `5.640 h/año`, `79` directos trazados
   por familia y `9` indirectos en bolsa de planta), cerrando el corte
   de mantenimiento propio frente a las `4.944,0 h/año` fuera de turno
   (valoradas en `4.4`).
4. **Bloque 4.2a — Maquinaria CNC general:** base de 52 máquinas, con la reserva `OP-20-RES`, y complementos de Nivel 3 conciliados. El puente queda fuera del total parcial.
5. **Bloque 4.3 — Estanterías y manutención interna:** **cerrado** (`2026-12-12`) como base parcial de Nivel 3. Lo que no tiene tarifa pública queda fuera del total y no sigue abierto. El parque tripulado físico no está dimensionado en el dato dueño, así que no se resta ni se deja pendiente. El saldo parcial no acredita la rentabilidad de la automatización.
6. **Bloque 4.2b — Maquinaria especial y auxiliares:** valoración parcial de 28 equipos, cuatro auxiliares iniciales, seis medios de SUP-03 y servicios de integración. Las exclusiones y sensibilidades figuran en el bloque.
7. **Bloque 3 — Energía:** referencia parcial cuantificada (`2026-12-12`) sobre
   el programa base de `303.461` entradas/familia:
   calefacción OP-80 y secado CUL-03 suman `1.144,111 MWh/año` y
   `186.604,55 €/año` con banda IC `X_VAT`. El resto de cargas se estima en
   los [costes complementarios](#costes-complementarios-del-cierre).
8. **Bloque 4.4 — Mantenimiento externo, repuestos y consumibles:** estimación anual de Nivel 3 para los 109 activos del plan preventivo, una cesta parcial de reposición y la calibración del rugosímetro. No se imputan horas de preventivo a los diez auxiliares sin tiempos asignados.
9. **Eje operativo — Proceso y consolidación (`V300000`):** **completado**
   en [`calcular_costes_consolidados.py`](../scripts/fabricacion/calcular_costes_consolidados.py)
   (`results/costes/costes-consolidados-v300000.json`). Los totales por bloque
   y la bolsa de planta figuran en `/consolidacion`, y la subactividad de
   equipos y personal en `/subactividad`.
10. **Cierre de entrega en plazo (`54,5 pz/h`, `cov4`, `V300000`):** **completado**
    en [`calcular_costes_cierre_plazo.py`](../scripts/fabricacion/calcular_costes_cierre_plazo.py)
    (`results/costes/costes-cierre-plazo-v300000.json`) y
    [`comparar_refuerzo_mantenimiento.py`](../scripts/fabricacion/comparar_refuerzo_mantenimiento.py)
    (`results/costes/comparativa-refuerzo-mantenimiento-v300000.json`).
    Cuantifica el puente desde `base_valorada` hasta `cierre_cov4_base`
    (`comun_planta` incluido y sin repartir en `€/pz`), compara el coste de
    `cov4` con el traslado de preventivo, integra la ocupación directa medida y concilia energía,
    consumibles, alcance de proveedor y partidas condicionadas (con los
    portapiezas de culata excluidos por falta de tarifa). Las claves de cada resultado están
    en el [coste de entrega en plazo](#coste-de-entrega-en-plazo-545-pzh-cov4-v300000).
11. **Costes complementarios:** **completado** (`2026-12-16`). Garita, formación, recambios, herramienta, retirada de
    baños, calibración y energía restante, estimados en Nivel 3 y sumados aparte en los
    [costes complementarios](#costes-complementarios-del-cierre).
