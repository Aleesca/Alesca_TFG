# Definición del emplazamiento

Este documento define el programa común de la revisión preliminar.
La [ficha de requisitos de parcela](../specs/especificacion-parcela.md) fija el
cribado para la planta de tres familias con los encajes vigentes en I y U.
El estado de admisibilidad y de la comparación está en la memoria
([balance](../TFG_Memoria/sections/emplazamiento/balance_decision.tex))
y en
balance-criterios.json (`data/emplazamiento/resultados/balance-criterios.json`).
Los encajes conceptuales de candidaturas activas se registran en
encajes-finalistas.json (`data/emplazamiento/encajes-finalistas.json`),
actualmente vacío tras retirar las candidaturas previas.
Las hipótesis de estudio no son prestaciones verificadas.

## Alcance

La planta procesa y controla culata, tapa de culata y cigüeñal, con sus
auxiliares. La única demanda vigente es de 300.000 piezas buenas/año por familia,
presupuestada en 303.461 preformas/familia bajo la hipótesis propia autorizada
`η = 0,9906` y su reserva binomial
([rendimiento de fabricación](rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas)).
El montaje y el ensayo del
motor quedan fuera del dimensionado y de la comparación, conforme a la
[frontera de trabajo](criterio-modelado-evaluacion.md#alcance-del-estudio).

Quedan excluidos el proyecto de nave y el estudio de costes de construcción,
edificación o adecuación y de plazos de obra. Se admiten parcelas sin nave
existente. El predimensionado usa rangos e hipótesis comunes; no exige
completar preformas, CAM ni ciclos detallados. Sirve para comprobar si el
programa cabe, sin añadir criterios de obra.

Los pesos se obtienen por AHP jerárquico a partir de
juicios-ahp.json (`data/emplazamiento/juicios-ahp.json`). Sus 33 juicios
proceden de una propuesta técnica que el autor ratificó junto con las rúbricas.
La ratificación documenta su conformidad con la propuesta. Sus prioridades
directas se conservan en [mis_valoraciones.md](../data/emplazamiento/mis_valoraciones.md).
La demanda local tiene menor prioridad relativa en el AHP que en esa ponderación.
Las unidades y las rúbricas de 0–100 están en
criterios-usuario.json (`data/emplazamiento/criterios-usuario.json`):
son convenciones de cálculo ratificadas, no preferencias adicionales ni
umbrales de aptitud industrial.

## Red hipotética

La red logística conserva sus nodos y destinos en los datos comparables. Las
series territoriales de clima, calendario y seguridad se actualizan para las
identidades activas; no se mantienen ámbitos fijos heredados de las
candidaturas anteriores. El calendario de producción y el cierre del 1 al 21
de agosto toman como referencia el **año base de calendario 2025**
(`data/emplazamiento/calendario-2025.json`) y son hipótesis de la fábrica del
caso, no un calendario laboral provincial ni de HORSE. La proximidad a una
planta no basta para elegir.

## Criterios con interpretación confirmada

- **Demanda local:** posibles compradores cercanos, sin suponer compras ni
  contratos. El destino de la red no acredita por sí solo un comprador.
- **Acceso a distribuidores:** materias primas, repuestos, herramientas y
  otros materiales esenciales, con continuidad y respuesta urgente. No se
  limita a las preformas ni vuelve a sumar los tiempos de la integración
  logística.
- **Competencia:** ecosistema de empresas afines con capacidad de cooperación.
  Más competidores no implican por sí solos una nota mejor. Personal, ayudas
  y suministros siguen en sus propios criterios.

La evidencia y las notas de los quince criterios están en
comparacion-criterios.json (`data/emplazamiento/comparacion-criterios.json`).

## Escenarios de producción

El programa de tres familias usa la demanda autorizada en
[rendimiento de producción](rendimiento-produccion.md). Las sensibilidades
cambian recursos y almacenamiento con la misma demanda. La cadencia y las
reservas previas quedan en
`data/emplazamiento/resultados/escenarios-produccion.json`.

El cribado toma la [configuración interior U-45](distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial).
Para comprobar el terreno usa la
[ficha de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial),
que contiene cajas exteriores, sensibilidades y requisitos simultáneos.

## Almacenamiento

El cierre BASE del 1 al 21 de agosto del calendario de estudio afecta a
producción, preformas y expedición de forma distinta. Se adopta para el
estudio suspender recepción y expedición durante el cierre, sujeto a que
proveedores y cliente acuerden ese calendario. La expedición continua se
mantiene como sensibilidad; el dimensionado vigente de `ALM-PT` (`1.607`
bastidores por familia, `1.620` huecos dibujados) y la caja de `44.151,20 m²`
de `U-45` comercial responden a esa sensibilidad de expedición continua en
agosto como reserva robusta de espacio, mientras la regla adoptada para el
estudio sigue siendo suspender recepción y expedición. La
[jornada punta](distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com)
dimensiona los viajes y los intercambios de vacíos. El balance de cierre usa
`data/emplazamiento/resultados/reserva-cierre.json#/escenarios` para
terminado y `data/distribucion-planta/resultados/encaje-comercial.json#/programa_comercial`
para los huecos.

| Corriente | Condición de acopio y rearranque |
|---|---|
| Terminado con expedición durante el cierre | En 249 jornadas de expedición, 14 coinciden con el cierre. Preparar 16.868 piezas por familia (1.406 bastidores) antes de parar. Con dos entregas de protección, el máximo conjunto es 1.607 bastidores por familia, frente a 1.620 huecos dibujados en `ALM-PT`. Quedan 13 huecos por familia. Sostener los turnos de expedición y coordinar la recogida de sus retornables aunque producción esté cerrada. |
| Terminado con expedición suspendida | En 235 jornadas, el pico medio redondeado es 107 bastidores por familia en las citas ordinarias. El cierre no genera reserva de expedición. Mantener 213 bastidores por familia como protección de dos jornadas en la sensibilidad y confirmar la primera carga contra saldo liberado. |
| Preformas | Suspender las entregas durante el cierre y terminar con una jornada liberada para el rearranque (108 bastidores de culata). Programar la siguiente liberación dentro de las primeras 24 h productivas y mantener el máximo de 216 de ciclo más reserva. Si en cambio llegan 108 bastidores diarios durante las 14 fechas de la sensibilidad, se acumulan 1.512 adicionales por familia sin consumo. Ya culata sola rebasa los 1.280 huecos de `ALM-ENT` antes de sumar el saldo inicial, otras familias o vacíos. Acordar pausa o retención en origen con el proveedor y reponer por consumo, sin concentrar las entregas omitidas al abrir. |
| Retornables | Coordinar la última recogida de vacíos de preforma antes del cierre y la primera al abrir. Los de terminado siguen el calendario de expedición. Si retornan 101 bastidores/día durante 14 días sin consumo ni retirada, se acumulan 1.414 por familia aun partiendo de cero, frente a los 201 huecos previstos. Con expedición durante el cierre, aplazar la devolución al cliente o pactar un circuito de recogida que sostenga el saldo. |

Antes de parar, programar la última recogida de vacíos de entrada, vaciar
la línea y comprobar una jornada de preformas liberadas para la apertura.
Durante el cierre, dejar en origen las entregas suspendidas y coordinar con
el cliente el aplazamiento de retornables de terminado. Al reabrir, separar
las citas de ambos flujos, confirmar la siguiente liberación de preformas
dentro de las primeras 24 h productivas y autorizar cada salida contra
producto liberado y hueco para los vacíos previstos. Reponer las citas al
ritmo de consumo y expedición. Llevar saldos por familia y tipo de bastidor.

El margen de terminado es geométrico y depende del embalaje, los huecos
utilizables y la disponibilidad de producto liberado al parar. En la
sensibilidad con expedición continua, la reserva de 1.607 bastidores cubre
el cierre más la protección prevista. Prepararla requiere
programar el excedente de producción antes de agosto y vigilar el saldo en
cada expedición. Con producción y expedición uniformes de 300.000 buenas,
hasta el 31 de julio hay 144 de 235 días productivos en los calendarios
de estudio de Teruel y Zaragoza y 145 de 249 días de expedición en el
calendario hipotético del cliente. El saldo teórico por familia partiendo
de cero es `300.000 × (144/235 − 145/249) ≈ 9.131` piezas. Faltan
7.737 piezas para la reserva de cierre, o 10.147 con dos entregas de
protección, redondeando la necesidad desde el cálculo sin redondeos
intermedios. El saldo inicial o la secuencia de producción y expedición
deben cerrar ese déficit antes de comprometer el calendario. La [simulación
integrada](criterio-modelado-evaluacion.md#piloto-integrado-por-ventanas-y-capacidad-anual)
contrasta si la producción que alimenta este balance es sostenible.

La [ampliación por la tapa](distribucion-planta.md#ampliación-del-programa-de-emplazamiento-por-la-tapa)
identifica la transición desde dos familias. El
[inventario de estanterías](inventario-equipos-comerciales.md#estanterías-y-manutención)
recoge el paso a `5N/5N · 3,60 m` y las comprobaciones pendientes de altura
y capacidad residual.

## Programa y encaje conceptual

El encaje preliminar de dos familias está en
`data/emplazamiento/envolvente-planta-preliminar.json`. En las candidaturas,
la ampliación se mide conservando nave, exteriores y recorridos. Se informa
en proporción a la parcela y a la nave inicial. La incertidumbre de las
reservas iniciales queda fuera de la superficie de ampliación.

El autor pidió contrastar tráiler convencional, EMS y dúo-tráiler. El
[diagnóstico preliminar](#accesos-preliminares) recoge los límites del ensayo.
Para una finca nueva, medir la unión de muelles, circulación, espera,
aparcamiento y auxiliares, incluidos los usos permitidos en retranqueos.
Comprueba simultáneamente forma, ocupación, edificabilidad y exteriores
según la [ficha de parcela](../specs/especificacion-parcela.md).
Las candidaturas activas se estudian como parcelas individuales. La
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md) fija la admisión.

## Preselección y candidaturas conceptuales activas

El registro interno conserva el esquema de análisis y los antecedentes no
activos. La preselección documental (`data/emplazamiento/preseleccion.json`)
registra actualmente **`finalistas: []`** (cero candidaturas activas) y
`data/emplazamiento/seleccion.json` mantiene **`candidaturas_activas: []`** en
estado `en_revision`, listo para cargar cuatro nuevas parcelas compatibles con
`U-45` comercial.

Las candidaturas anteriores (`PLATEA LI-1.7` / `ESP-ARA-01` y `PLAZA ALI-30` /
`ESP-ARA-03`) fueron retiradas del estudio junto con sus datos, geometrías y
registros exclusivos: tras la compactación comercial `I-45` y `U-45`
(`data/distribucion-planta/resultados/encaje-comercial.json` y la
[ficha de requisitos de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial)),
ninguna de las dos admitía el programa exterior completo (dejaban solo
`1.109–2.926 m²` antes de patios de `32 m`, vial PCI y retranqueos). A Reigosa
P-08 (`ESP-GAL-03`) ya había sido retirada previamente por decisión autoral para
priorizar margen de ampliación, sin declarar incompatibilidad.

Monzón de Campos (Palencia), RC `5727802UM7652S`, queda fuera del cribado
por forma. Sus `50.000 m²` catastrales no contienen el rectángulo exterior
de `241,0 × 183,2 m`, incluso antes de aplicar retranqueos. Sobre el
[GML del Catastro](../data/emplazamiento/geometria/monzon-5727802um7652s.gml)
en EPSG:25830 se intersectaron las cuatro traslaciones de la envolvente
convexa necesarias para inscribir los vértices del rectángulo. La intersección
fue vacía para todas las orientaciones entre 0° y 180° a pasos de 0,1°,
incluso ampliando la envolvente 0,20 m. El giro entre muestras solo puede
desplazar un vértice 0,133 m respecto de la orientación más cercana.
[Consulta INSPIRE del Catastro](https://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx?service=WFS&version=2.0.0&request=GetFeature&storedquery_id=GetParcel&refcat=5727802UM7652S&srsname=EPSG:25830).

La parcela 19.1 del Parque Huelva Empresarial, RC `8717406PB8381N`,
queda fuera por anchura. El
[GML del Catastro](../data/emplazamiento/geometria/huelva-19-1.gml) en
EPSG:25829 da una anchura máxima de `162,46 m` en la dirección
perpendicular al lindero largo, inferior al lado menor de la caja
`241,0 × 183,2 m`. El descarte se aplica antes de restar
retranqueos y servidumbres. La superficie gráfica de `62.707 m²` se
contrasta con los `62.668,70 m²` del
[pliego de CASA 47](https://www.casa47.es/w/-parque-huelva-empresarial-1%C2%AA-fase-concurso-2026-1).
[Consulta INSPIRE del Catastro](https://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx?service=WFS&version=2.0.0&request=GetFeature&storedquery_id=GetParcel&refcat=8717406PB8381N&srsname=EPSG:25829).

La parcela TR-3 de Parc Sagunt II, RC `4322507YJ3942S`, queda fuera por
forma. El [GML del Catastro](../data/emplazamiento/geometria/sagunt-tr-3.gml)
en EPSG:25830 recoge `58.117 m²` de superficie gráfica. El contraste de
la envolvente convexa con el mismo método aplicado en Monzón dio
intersección vacía en las 1.800 orientaciones para la caja
`241,0 × 183,2 m`, incluso antes de aplicar retranqueos.
[Consulta INSPIRE del Catastro](https://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx?service=WFS&version=2.0.0&request=GetFeature&storedquery_id=GetParcel&refcat=4322507YJ3942S&srsname=EPSG:25830).

La parcela 5 de Catalunya Sud (Tortosa), RC `7253305BF9175C`, queda
fuera por forma. El contorno resaltado en el anuncio de `50.000 m²`
coincide con la parcela 5 del plano municipal. La Sede del Catastro
registra `49.741 m²`. Con el
[GML oficial](../data/emplazamiento/geometria/tortosa-parcela-5.gml) en
EPSG:25831 y el mismo método aplicado en Monzón, la caja de
`241,0 × 183,2 m` queda fuera del contorno en las 1.800 orientaciones
comprobadas, antes de aplicar retranqueos.
[Plano parcelario municipal](https://www2.tortosa.cat/urbanisme/?slug=pla-parcial-catalunya-sud) ·
[Imagen del anuncio](https://static.fotocasa.es/images/ads/0b4acff0-2ef7-4e56-9417-29b0c314cc1a?rule=web_948x542_ar) ·
[Consulta INSPIRE del Catastro](https://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx?service=WFS&version=2.0.0&request=GetFeature&storedquery_id=GetParcel&refcat=7253305BF9175C&srsname=EPSG:25831).

La [ficha de parcela](../specs/especificacion-parcela.md#implantación-exterior)
recoge el cálculo operativo de `U-45`, la capacidad de su banda de aparcamiento
y la comprobación urbanística que depende de cada finca que se incorpore.
La evidencia de identificación, oferta y condiciones de las nuevas candidaturas
se recogerá en `identificacion-inmuebles.json`
(`data/emplazamiento/identificacion-inmuebles.json`), exigiendo GML o plano
oficial acotado.

### Encajes de la primera búsqueda U-45-COM (retirada del conjunto candidato)

Las cuatro parcelas son unidades catastrales independientes. La
preselección documental del 2 de diciembre de 2026 reunió una oferta en
Tarancón y tres parcelas que el promotor de Noblejas publica como suelo
libre en su plano de febrero de 2026. Las tres últimas comparten entorno
territorial y tienen contornos y frentes distintos.

Tras la auditoría conjunta de escala y comparabilidad (Gemini 4 Neon High y
Grok 4.7 xhigh), **las cuatro fincas quedan retiradas del conjunto candidato**
y se conservan únicamente como evidencia histórica del cribado geométrico:

- `Noblejas I-14-1` (`200.002 m²`, `4,29×` sensibilidad, `+153.349,20 m²`),
  `Noblejas I-14-3` (`125.499 m²`, `2,69×`, `+78.846,20 m²`) y
  `Noblejas I-12-1` (`106.358 m²`, `2,28×`, `+59.705,20 m²`, `10,64 M€`)
  superan la escala del programa, concentran tres ofertas en el mismo parque
  (centros a `426–932 m`), muestran urbanización incompleta en las vistas
  satelitales de julio de 2026 y carecen de precio vigente en el caso de
  `I-14-1` e `I-14-3`.
- `Tarancón I-12` (`79.281 m²`, `1,70×` sensibilidad, `+32.628,20 m²`,
  `4,52 M€`) queda también retirada del cuarteto para buscar cuatro fincas
  nuevas más compactas en parques distintos dentro de la banda orientativa de
  `50.000 – 70.000 m²` (hasta `75.000 m²` con merma de forma y
  `S_max / S_min ≤ 1,40–1,50`), dado que su muesca noreste y retranqueo
  absorben `~22.130 m²` y dejan `~10.500 m²` útiles adicionales pagando el lote
  bruto completo.

| Parcela | RC de parcela y contorno oficial | Cabida catastral | Cabida publicada | Centro de la caja de sensibilidad EPSG:25830 (m) | Giro antihorario desde el Este | Distancia al lindero |
|---|---|---:|---:|---|---:|---:|
| Tarancón I-12, c/ París 2 | [2748501WK0224N](../data/emplazamiento/geometria/tarancon-i12.gml) | 79.281 m² | 79.281 m² | (502565,72; 4425044,79) | 131,5° | 5,69 m |
| Noblejas I-12-1, c/ La Viralta 1201(P) | [0461401VK6206S](../data/emplazamiento/geometria/noblejas-i12-1.gml) | 106.358 m² | 106.355,54 m² | (460233,68; 4426020,13) | 70,5° | 20,28 m |
| Noblejas I-14-1, c/ Benefactores de Noblejas 1401(P) | [9664609VK5296S](../data/emplazamiento/geometria/noblejas-i14-1.gml) | 200.002 m² | 200.000,02 m² | (459326,03; 4426231,78) | 0° | 23,58 m |
| Noblejas I-14-3, c/ Benefactores de Noblejas 1403(P) | [9664607VK5296S](../data/emplazamiento/geometria/noblejas-i14-3.gml) | 125.499 m² | 125.500,00 m² | (459811,88; 4426081,50) | 147,5° | 30,56 m |

Cada posición contiene el rectángulo de sensibilidad de `244,0 × 191,2 m`
íntegro dentro del GML. La caja base de `241,0 × 183,2 m`, con el mismo
centro y giro, también cabe. La distancia indicada es la mínima al
lindero catastral para esa posición. La geometría da margen para estudiar
la implantación y la ampliación; queda por comprobar el contorno útil
urbanístico y el enlace operativo de la caja con cada vial.

Las [capturas de Catastro y Google Earth](../data/emplazamiento/capturas/)
identifican cada finca por el mismo nombre que su GML.

- **Tarancón.** El parcelario provincial sitúa I-12 al sur de la calle
  París. La oferta individual de 79.281 m² coincide con Catastro y publica
  4.520.000 €, ocupación del 60 %, edificabilidad de 1,3 m²/m²,
  25 m a cornisa y retranqueo de 5 m. La vista satelital muestra suelo
  sin nave y frente a calle París junto a su glorieta con calle Atenas.
  La distribuidora documenta la subestación del polígono.
  [Parcelario provincial](https://www.invierteencuenca.es/storage/contents/fichas/180.pdf#page=4) ·
  [Oferta ref. 14583](https://www.loopnet.es/anuncio/tarancon/38349025/) ·
  [Subestación Senda de los Pastores](https://www.iberdrolaespana.com/sala-comunicacion/noticias/detalle/190225_np_02_senda_pastores_tarancon).
- **Noblejas.** El plano de comercialización vincula los tres solares a
  sus viales previstos y el Ayuntamiento documenta actuaciones sobre la
  urbanización y el suministro eléctrico del sector. En la vista
  satelital se aprecian terrenos sin nave, movimientos de tierra y
  tramos de urbanización. La oferta de 10.635.555 € para 106.355,54 m²
  coincide con I-12-1 por cabida. I-14-1 y I-14-3 quedan con precio
  vigente por confirmar. El expediente municipal 70.2021 de I-14-1
  tiene el plazo cerrado, por lo que su precio de salida es histórico.
  [Plano de comercialización publicado por el promotor](https://ptlnoblejas.com/wp-content/uploads/2026/03/Parcelas-disponibles.pdf) ·
  [Urbanismo municipal](https://noblejas.es/area-urbanismo/) ·
  [Oferta de 106.355,54 m²](https://www.solucionesm2.com/es/venta/ref-17696) ·
  [Expediente 70.2021](https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=CP8WoLaJhs9vYnTkQN0%2FZA%3D%3D).

La admisión permanece `inconclusa` en los siete controles de SPEC-001.
Falta vincular la ordenanza y el régimen ambiental a las cuatro
operaciones del proceso (A-01), comprobar retranqueos, alturas y
ampliación en cada implantación (A-02), verificar capacidad eléctrica,
agua, saneamiento y retirada de corrientes en finca (A-03 a A-05), y
completar los barridos, el itinerario hasta portería, la rasante y las
afecciones (A-06 y A-07). En Noblejas también queda por confirmar la
disponibilidad efectiva y la recepción de los viales de cada solar.
Los encajes se conservan como evidencia del cribado geométrico.

### Otros emplazamientos en comprobación

En Parc Sagunt II, el expediente `2026_073_EEE_COM` ofrece hasta el
1 de febrero de 2027 el resto de IN-1 (finca registral 76478,
`585.601,73 m²`) o, alternativamente, sus lotes. Los lotes 3 (A,
`164.407,59 m²`) y 4 (B, `388.377,50 m²`) tienen uso principal
industrial y logístico según el pliego. El lote 2 agrupa A y B y
se solapa con ellos. El lote 5 queda por debajo de la superficie
de cribado. [Pliego de Espacios Económicos Empresariales](https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=wsWrifCK820l5NjlNci%2BtA%3D%3D).

La RC `4322514YJ3942S`, con `618.403 m²` de superficie gráfica,
corresponde a un contorno más amplio que la oferta. En el
[GML del Catastro](../data/emplazamiento/geometria/sagunt-in-1-catastral.gml)
se inscribe la caja de `241,0 × 183,2 m` alineada con los ejes EPSG:25830
y centrada en `(733341,01; 4391704,48) m`. Los lotes A y B requieren
segregación. Su cribado queda pendiente de los planos de los anexos II
y III y del contraste de los límites urbanísticos y las servidumbres
sobre cada contorno ofertado. El enlace a los anexos del pliego devuelve
HTTP 403.
[Consulta INSPIRE del Catastro](https://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx?service=WFS&version=2.0.0&request=GetFeature&storedquery_id=GetParcel&refcat=4322514YJ3942S&srsname=EPSG:25830).

Antes de valorar los quince criterios se desarrollan los encajes conceptuales
comparables: ocupación y distribución general de funciones, accesos y maniobras
de tráiler convencional, EMS y dúo-tráiler, y posible ampliación identificada.
Se representan los supuestos y límites de cada propuesta con el mismo programa,
sin exigir distribución definitiva. El encaje no añade un criterio ni modifica
los pesos.

Los encajes se reproducen desde `encajes-finalistas.json`
(`data/emplazamiento/encajes-finalistas.json`). El script
[calcular_encajes_finalistas.py](../scripts/calcular_encajes_finalistas.py)
genera las figuras y las áreas en
`data/emplazamiento/resultados/encajes-finalistas.json` cuando existen
finalistas activas. Las áreas de crecimiento no son máximos ni capacidad
industrial acreditada, ni presuponen compra o agrupación legal.

No es necesario resolver A-01 a A-07 antes de dibujar: los encajes aportan
evidencia para esas comprobaciones. El modo académico compara las notas
documentadas conservando las condiciones pendientes; cualquier incompatibilidad
demostrada sigue siendo excluyente. No se trasladan rutas ni parámetros
de un lote a otro; los datos de antecedentes no activos no se incorporan a la
matriz de candidaturas activas.
Las notas de contexto territorial se conservan con su alcance publicado. Rutas,
umbrales y puntos de referencia se revisan cuando las nuevas candidaturas
puedan alterar su aplicación.

## Lectura urbanística preliminar

El contraste de cada candidatura se registra en
infraestructuras-inmuebles.json (`data/emplazamiento/infraestructuras-inmuebles.json`),
campo `lectura_tres_estados`, actualmente sin candidaturas activas cargadas tras
la retirada de `PLATEA LI-1.7` y `PLAZA ALI-30`. El AHP no compensa las
condiciones que queden inconclusas.

## Accesos preliminares

Los encajes conceptuales iniciales situaban los muelles en dos frentes del
almacén y dejaban libre la fachada de producción. La configuración comercial
de referencia reúne entrada y salida en el frente oeste. El
resumen de maniobras (`data/emplazamiento/resultados/diagnostico-maniobras-implantaciones-resumen.json`)
recoge el diagnóstico por candidatura; los barridos detallados se reproducen
con el [cálculo de maniobras](../scripts/diagnosticar_maniobras_implantaciones.py).
El retroceso y giro de estudio no quedan contenidos en todos los frentes;
los conjuntos largos tampoco tienen espacio resuelto. El diagnóstico es
insuficiente para autorizar la operación o cerrar la elección.

No hay posiciones de espera/desenganche, itinerario de emergencia ni modelo
del acceso público resueltos. Un solape nulo no acredita simultaneidad.
El encaje debe resolver esos usos y el enlace con la calle; los barridos
preliminares no son una certificación de acceso.

## Servicios y redes publicadas

Los totales de potencia, agua, efluente y residuos siguen en null en
produccion-preliminar.json (`data/emplazamiento/produccion-preliminar.json`).
La [ficha de parcela](../specs/especificacion-parcela.md#suministros-y-servicios)
delimita el contraste documental del TFG y el alcance del proyecto de
instalaciones. El [inventario comercial](inventario-equipos-comerciales.md#acometidas-y-corrientes-residuales)
conserva datos parciales de catálogo y el balance de remoción de material.
`SUP-05-06` es una reserva conceptual.

El contraste por candidatura distingue lo publicado para el parque de lo
acreditado para cada finca: las redes y capacidades anunciadas a escala de
polígono no sustituyen la capacidad asignable a la parcela concreta.

## Precio y utilidad del suelo

La jerarquía para estimar desembolso es oferta individual, media del polígono
y, si faltan, muestra provincial de ofertas. No son fuentes de igual calidad.
El registro de precios (`data/emplazamiento/precios-suelo.json`) conserva
importes de cada lote, cabidas, cocientes, periodos y limitaciones de los proxies,
sin atribuir ofertas ni estimar formalización, partición o acometidas sin datos.

Una mayor extensión no es automáticamente ineficiente. La ampliación requiere
una pieza utilizable, acceso y compatibilidad; no equivale al suelo libre restante.

## Estado de la decisión

El uso industrial requerido se comprueba expresamente en A-01, con el
planeamiento y la correspondencia de zona y parcela. Si no está permitido,
se descarta la candidatura; no se presupone una recalificación ni una
penalización compensable por adaptación. La falta de evidencia conserva el
estado inconcluso. El contraste y sus fuentes se registran en
`infraestructuras-inmuebles.json`, campo `contraste_uso_industrial`, y en la
tabla de calificación industrial de la memoria.

La elección de parcela sigue abierta. Los
[encajes de la primera búsqueda U-45-COM](#encajes-de-la-primera-búsqueda-u-45-com-retirada-del-conjunto-candidato)
quedan retirados del conjunto candidato tras la auditoría de escala y
comparabilidad; se buscarán cuatro parcelas nuevas más compactas en parques
distintos (`50.000–70.000 m²` regulares, hasta `75.000 m²` con merma de forma
y `S_max/S_min ≤ 1,40–1,50`) antes de continuar con la admisión conforme a
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md).
El almacén mantiene `candidaturas_activas: []` en `seleccion.json` y
`finalistas: []` en `preseleccion.json` hasta incorporar esa evidencia.
