# Definición del emplazamiento

Este documento define el programa común de la revisión preliminar.
La [ficha de requisitos de parcela](../specs/especificacion-parcela.md) fija el
cribado para la planta de tres familias con la referencia U-45-COM.
El dictamen de admisibilidad, la comparación y el estado de la elección se
consultan en [Estado de la decisión](#estado-de-la-decisión) y en los registros
SQLite que allí se indican.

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

La comparación usa las [prioridades directas del autor](../data/emplazamiento/mis_valoraciones.md)
normalizadas a suma uno. Cada criterio recibe una nota de 0 a 100 a partir de
una medida o de un nivel cualitativo con evidencia, según
`data/emplazamiento/criterios-usuario.json`. El AHP jerárquico se ensayó como
antecedente. La decisión vigente usa la suma de las notas ponderadas y exige
una nota global puntual o una horquilla de hasta 3 puntos sobre 100 por finca.

## Red hipotética

La red logística conserva sus nodos y destinos en los datos comparables. Las
series territoriales de clima, calendario y seguridad se actualizan para las
identidades activas; no se mantienen ámbitos fijos heredados de las
candidaturas anteriores. El calendario de producción y el cierre del 1 al 21
de agosto toman como referencia el **año base de calendario 2025**
(`data/emplazamiento/calendario-2025.json`) y son hipótesis de la fábrica del
caso, no un calendario laboral provincial ni de HORSE. La proximidad a una
planta no basta para elegir.

El contraste de `data/emplazamiento/resultados/calendario-candidaturas-2025.json` da 235 días de
apertura nominal en Escúzar y Badajoz, y 236 en Tarancón y Albacete. Ningún
festivo local coincide con el cierre del 1 al 21 de agosto. El 15 de agosto
es festivo nacional dentro del cierre. Escúzar tiene un festivo local el
viernes 22 y la reapertura nominal pasa al lunes 25. Las otras tres fincas
reabren nominalmente el viernes 22. El [calendario de candidaturas](../data/emplazamiento/README.md#archivos-en-disco)
remite a los boletines aplicados.

## Criterios con interpretación confirmada

- **Demanda local:** posibles compradores cercanos, sin suponer compras ni
  contratos. El destino de la red no acredita por sí solo un comprador. El
  autor señala que es un criterio de escasa relevancia para este tipo de
  fábrica, sin eliminarlo del modelo.
- **Acceso a distribuidores:** presencia y proximidad de industrias auxiliares
  de automoción en la provincia propia y en provincias limítrofes (locales de
  la división CNAE 29 del DIRCE 2025, plantas de componentes verificadas,
  clústeres formales y tiempos OSRM por carretera), otorgando mayor puntuación
  a las alternativas más próximas al tejido industrial del sector.
- **Competencia:** ecosistema de empresas afines con capacidad de cooperación
  (más competidores no implican por sí solos una nota mejor). Personal, ayudas
  y suministros siguen en sus propios criterios.
- **Restricciones medioambientales:** se aplica la regla simplificada definida
  en [SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md#quince-criterios-y-economía).

La evidencia y las notas de los quince criterios están en
comparacion-criterios.json (`data/emplazamiento/comparacion-criterios.json`).

## Programa de producción vigente (V300000)

La única demanda vigente es `V300000` (`300.000` piezas buenas/año por familia);
no aplica ningún otro escenario de volumen. El programa de tres familias usa la
demanda autorizada en [rendimiento de producción](rendimiento-produccion.md).
Las sensibilidades cambian recursos y almacenamiento manteniendo fija esa misma
demanda. La cadencia y las reservas previas quedan en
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
hasta el 31 de julio hay 144 de 235 días productivos en el calendario base de
estudio y 145 de 249 días de expedición en el calendario hipotético del cliente. El saldo teórico por familia partiendo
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
recoge los límites de altura y capacidad residual del esquema `5N/5N · 3,60 m`.

## Programa y encaje conceptual

En las cuatro alternativas comparadas en la fase de selección, la ampliación se mide sobre el programa
interior `U-45-COM` conservando nave, exteriores y recorridos. Se informa en
proporción a la parcela y a la nave inicial. La incertidumbre de las reservas
iniciales queda fuera de la superficie de ampliación.

El autor pidió contrastar tráiler convencional, EMS y dúo-tráiler. El
[diagnóstico de accesos](#accesos-preliminares) recoge los límites del ensayo.
Para cada finca se mide la unión de muelles, circulación, espera, aparcamiento
y auxiliares, incluidos los usos permitidos en retranqueos, comprobando
simultáneamente forma, ocupación, edificabilidad y exteriores según la
[ficha de parcela](../specs/especificacion-parcela.md). La
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md) fija la admisión.

## Preselección y candidaturas comparadas (fase cerrada)

La selección de emplazamiento quedó cerrada el 4 de diciembre de 2026 a favor de
Tarancón `I-12` ([estado de la decisión](#estado-de-la-decisión)); las otras
tres fincas se conservan solo como registro de aquella comparación. El registro
`data/emplazamiento/preseleccion.json` identifica las cuatro candidaturas
comparadas.

### Cuatro alternativas de implantación U-45-COM

Se mantiene la nave de `193,0 × 125,2 m` (`24.163,60 m²` PB / `25.603,60 m²`
construidos con `SUP-08` en tres plantas) y el programa de producción
`U-45-COM`. Los encajes permiten comparar cuatro emplazamientos en parques y
municipios distintos. La sección constructiva, el detalle de acometidas y las
autorizaciones de obra se resolverían en proyecto. La geometría se comprobó
sobre Catastro.

| Finca | Cabida y precio del suelo | Implantación de estudio | Límites del encaje |
| --- | --- | --- | --- |
| Escúzar, CITAI, SUBS-IT 29 | `51.811 m²` · anuncio `3.367.715 €` · `65,00 €/m²` | Tipo B base. Patio pesado en un extremo y acceso social en el opuesto. La nave conserva `12,14 m` al lindero más cercano. | Calificación pormenorizada y conexión de los dos frentes al viario sin acreditar. [Anuncio](https://www.pisos.com/comprar/terreno-escuzar_centro_urbano-46668181875_996567/) |
| Tarancón, Senda de los Pastores, I-12 | `79.281 m²` · anuncio `4.520.000 €` · `57,01 €/m²` | Tipo A con sensibilidad. Reservar dos accesos separados sobre la calle París y un itinerario interior protegido al bloque social. | No se ha encontrado la sección ni un acceso medido de la calle París. La comparación contabiliza el desembolso del lote entero. [Parcelario](https://www.invierteencuenca.es/storage/contents/fichas/180.pdf#page=4) · [Anuncio](https://www.loopnet.es/anuncio/tarancon/38349025/) |
| Badajoz, Plataforma Logística del Suroeste Europeo, L.I.-8 y L.I.-8A | `61.644 m²` · última licitación `4.315.000 €` sin impuestos · `70,00 €/m²` | Variante del Tipo B de `313,0 × 143,2 m`, con `6 m` en la recta norte, `12 m` al sur y los módulos de patio pesado y aparcamiento del Tipo B. | El dibujo supone la agrupación de las dos fincas. El encaje requiere ensanches en los giros y una parada de servicio fuera de la recta. La oferta corresponde a un concurso cerrado. [Concurso de CASA 47](https://www.casa47.es/w/p.i.r.-de-badajoz-badajoz-1) |
| Albacete, Polígono Industrial Romica, Avda. Finlandia 54–56 (Parcelas 18 y 19) | `53.796 m²` catastrales (`54.000 m²` comerciales) · anuncio «a negociar» | Tipo A base (`241,0 × 183,2 m`), con `274` plazas de estudio en superficie. La nave de la lámina queda a `8,06 m` del lindero más cercano. | El dibujo supone la agrupación de las parcelas (`221,41 m` de lindero común). La afección de la AB-823, la aplicación de la excepción de altura y la edificabilidad de la agrupación limitan la lectura urbanística. [Anuncio ADEPRO](https://www.adepro.org/venta-y-alquiler-en-romica/parcela-disponible-avenida-a-poligono-romica/) |

El precio unitario usa la superficie completa ofrecida. En Badajoz se trata del
precio base de un concurso cerrado el 29 de octubre de 2026. En Albacete Romica
la oferta de las dos parcelas contiguas figura «a negociar». La nota de
precio del suelo es `75/100` y usa `38,18 €/m²` de la muestra provincial
industrial, como referencia de comparación.

- **Escúzar (CITAI, SUBS-IT 29).** RC `3242103VG3034S0001ZA`, suelo urbano con
  `51.811 m²` catastrales y `0 m²` construidos, coincidente en cabida y
  localización con la oferta en avenida Entrecaminos (`3.367.715 €` antes de
  impuestos, `65,00 €/m²`; el anuncio no publica la RC). Sobre el
  [GML oficial](../data/emplazamiento/geometria/escuzar-citai-3242103vg3034s.gml)
  en EPSG:25830, el cribado encuentra encaje bruto Tipo B base y de
  sensibilidad a `39,1°` desde el Este; en la posición base con centro
  `(433190,18; 4103921,21) m` quedan `0,08 m` de holgura mínima al lindero y
  `12,14 m` entre la nave y el lindero (nave desplazada `18,0 m` al oeste
  local). El artículo O.2.3.1.1 de la innovación n.º 6 del Plan Parcial SUBS-IT
  fija para la zona industrial extensiva ocupación del `60 %`, edificabilidad
  de `0,90 m²/m²`, altura reguladora de `14 m` (tres plantas) y retranqueos de
  `5 m` a linderos públicos y `3 m` al resto, superando el `46,64 %` y
  `0,4942 m²/m²` requeridos si los `51.811 m²` resultan computables. No hay
  plano de ordenación, compatibilidad de actividades, acometidas ni enlace
  operativo publicados para ambos frentes.
  [Consulta catastral](https://www1.sedecatastro.gob.es/CYCBienInmueble/OVCListaBienes.aspx?RC1=3242103&RC2=VG3034S) ·
  [Consulta INSPIRE](https://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx?service=WFS&version=2.0.0&request=GetFeature&storedquery_id=GetParcel&refcat=3242103VG3034S&srsname=EPSG:25830) ·
  [Ordenanza industrial extensiva, BOP de Granada n.º 6, p. 37](https://bop.dipgra.es/export/sites/bop/publica/boletines-anteriores/.galleries/Boletines-Anteriores/20210112-2021006.pdf#page=37).
- **Tarancón (Senda de los Pastores, I-12).** RC `2748501WK0224N` (c/ París 2),
  con `79.281 m²` catastrales y publicados y oferta individual de `4.520.000 €`
  (`57,01 €/m²`). Sobre el
  [GML oficial](../data/emplazamiento/geometria/tarancon-i12.gml) en
  EPSG:25830, el rectángulo de sensibilidad Tipo A (`244,0 × 191,2 m`) —y la
  caja base de `241,0 × 183,2 m`— queda íntegro dentro del contorno con centro
  `(502565,72; 4425044,79) m`, giro `131,5°` antihorario desde el Este y
  `5,69 m` de distancia mínima al lindero. El acuerdo de aprobación de la
  modificación n.º 4 confirma para OR-S1 una ocupación del `60 %` y una
  edificabilidad de `1,30 m²/m²` de parcela neta. Los `25 m` de cornisa y los
  `5 m` de retranqueo proceden de la oferta. Las
  [capturas de Catastro y Google Earth](../data/emplazamiento/capturas/)
  muestran suelo sin nave frente a c/ París junto a la glorieta con c/ Atenas,
  y la distribuidora documenta la subestación del polígono. No se ha
  encontrado el articulado de altura, plantas, retranqueos, uso de bandas o
  admisión del mecanizado, ni las medidas de la calle París frente a la
  parcela. Las acometidas en finca siguen sin dato asignado a I-12.
  [Acuerdo de la Comisión Provincial de Urbanismo, 31/07/2002, punto 2](https://urbanismo.castillalamancha.es/sites/default/files/expedientes/CPUCU2002_07_31.pdf) ·
  [Parcelario provincial](https://www.invierteencuenca.es/storage/contents/fichas/180.pdf#page=4) ·
  [Oferta ref. 14583](https://www.loopnet.es/anuncio/tarancon/38349025/) ·
  [Subestación Senda de los Pastores](https://www.iberdrolaespana.com/sala-comunicacion/noticias/detalle/190225_np_02_senda_pastores_tarancon).
- **Badajoz (P.I.R. Plataforma Logística del Suroeste Europeo, L.I.-8 y L.I.-8A).**
  La unión de los
  [GML de L.I.-8 (RC `3289701PD7038G`, `28.585 m²`)](../data/emplazamiento/geometria/badajoz-li-8.gml) y
  [L.I.-8A (RC `3289702PD7038G`, `33.059 m²`)](../data/emplazamiento/geometria/badajoz-li-8a.gml)
  suma `61.644 m²` (`4.315.000 €` sin impuestos, `70,00 €/m²` en la licitación
  de CASA 47 cerrada el 29 de octubre de 2026). La anchura mínima entre
  paralelas de la envolvente convexa conjunta es `144,33 m` y contiene la caja
  Tipo B adaptada (`313,0 × 143,2 m`) a `124,4°` desde el Este, con centro
  `(673213,88; 4309043,98) m` en EPSG:25829 y `0,47 m` de holgura al perímetro;
  la nave queda desplazada `−18 m` en X local y `+3 m` en Y local, con `6,50 m`
  de holgura mínima a linderos. El uso industrial es predominante, la
  edificabilidad máxima es `0,90 m²/m²`, el retranqueo ordinario a viario es
  `5 m` (muelle hacia el vial D a más de `15 m`) y la altura máxima es `15 m` a
  cumbrera (hasta cinco plantas), con agrupación y uso de retranqueos para
  maniobra o aparcamiento permitidos con licencia.
  [Ordenanza del P.I.R., arts. 19, 49, 52 y 67–71](https://doe.juntaex.es/pdfs/doe/2016/2290o/16040210.pdf) ·
  [Plano parcelario](https://www.casa47.es/documents/36596/1061026/Plano_PIR%2BBadajoz_2026.pdf/4aa65a6e-2118-3857-c3b4-8ac48b33387b) ·
  [Pliego de CASA 47](https://www.casa47.es/documents/36596/540853/2026%2BPliego%2BPIR%2BBadajoz.pdf/697acea2-1a1f-5b30-0568-5701b03ae1a4#page=2) ·
  [Precios base](https://www.casa47.es/documents/36596/45079/Precios_PIR%2BBadajoz_2026.pdf/52e67e15-6643-d9e9-5167-d5701a186fb5).
- **Albacete (Polígono Industrial Romica, Avda. Finlandia 54–56, Parcelas 18 y 19).**
  La unión de los
  [GML de Avda. Finlandia 54 (RC `1047107XJ0214N`, `31.668 m²`)](../data/emplazamiento/geometria/albacete-romica-18.gml) y
  [Avda. Finlandia 56 (RC `1047108XJ0214N`, `22.128 m²`)](../data/emplazamiento/geometria/albacete-romica-19.gml)
  forma un único polígono contiguo de `53.794,64 m²` (`53.796 m²` catastrales,
  `221,41 m` de lindero común, ambas fincas sin edificar `sfc = 0`). Contiene
  la plantilla **Tipo A base (`241,0 × 183,2 m`)** a `98,8°` desde el Este, con
  centro `(600853,19; 4324836,94) m` en EPSG:25830 y `0,92 m` de holgura al
  lindero bruto. La lámina orienta la implantación a `278,8°` desde el Este y
  deja `8,06 m` entre la nave y el lindero. El Plan Parcial Romica (mod.
  26/02/2015, art. 2.3.2.2) admite
  el uso industrial en tipos D, E y F (mecanizado y metalurgia compatibles, no
  afectados por la Mod. n.º 60 del PGOU de diciembre de 2024). La Norma Zonal
  11 Grado 2.º del
  [PGOU de Albacete (refundido dic. 2024)](https://gerencia-urbanismo.albacete.es/sites/default/files/repositorio-archivos/refundido_normas_con_modificacion_n60_actualizado_dic-2024_-_sefycu_5269104.pdf)
  establece `70 %` de ocupación máxima, `1,00 m²/m²` de edificabilidad de
  referencia, retranqueos de `5 m` a vial y `3 m` a linderos (`8 m` con riesgo
  de incendio), agrupación permitida con licencia (art. 8.54), uso de
  retranqueos para aparcamiento y maniobra, hasta `3` plantas de oficinas y
  altura máxima general de `10,50 m` con excepción expresa por exigencias del
  proceso productivo. No hay cédula urbanística que ratifique esa excepción ni
  los `10,00 m` libres bajo cercha. El polígono cuenta con
  EUC consolidada, subestación propia (`400/132/20 kV`), red municipal de Aguas
  de Albacete, saneamiento separativo conectado a la EDAR de Albacete, gas
  natural y fibra óptica.
  [Cuadros de normativa de polígonos](https://gerencia-urbanismo.albacete.es/sites/default/files/repositorio-archivos/cuadros_de_normativa_y_comparativas_de_uso_de_los_poligonos_industriales.pdf) ·
  [EUC Romica](https://eucromica.es/la-euc.html).

La evidencia de identificación, oferta, vistas y geometrías oficiales de las
cuatro candidaturas se consulta en `data/emplazamiento/identificacion-inmuebles.json`.

Antes de valorar los quince criterios se desarrollan los encajes conceptuales
comparables: ocupación y distribución general de funciones, accesos y maniobras
de tráiler convencional, EMS y dúo-tráiler, y posible ampliación identificada.
Se representan los supuestos y límites de cada propuesta con el mismo programa,
sin exigir distribución definitiva. El encaje no añade un criterio ni modifica
los pesos.

Los [cuatro encajes a escala 1:2000](../data/emplazamiento/resultados/encajes-finalistas.pdf)
conservan la misma nave y muestran el reparto exterior y los accesos
conceptuales. La reserva contigua dibujada es de 1.502,4 m² en Escúzar,
6.562,0 m² en Tarancón, 11.768,8 m² en Badajoz y 4.439,0 m² en Albacete. Son
las áreas de las piezas ensayadas, sujetas al espacio de maniobras, a los
límites urbanísticos y, cuando procede, a la agrupación. El registro
`data/emplazamiento/resultados/encajes-finalistas.json` guarda las comprobaciones
por finca y la proporción respecto a la parcela y a la nave inicial.

El orden entre encajes y comprobaciones `A-01` a `A-07`, el modo académico
condicionado, la exclusión por incompatibilidad y la no reutilización de
parámetros entre lotes se rigen por
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md#comprobaciones-y-alcance-de-la-decisión).
Las notas de contexto territorial se conservan con su alcance publicado. Rutas,
umbrales y puntos de referencia se revisan cuando las nuevas candidaturas
puedan alterar su aplicación.

## Lectura urbanística preliminar

El contraste de cada candidatura se registra en
`data/emplazamiento/infraestructuras-inmuebles.json`, campo `lectura_tres_estados`.
Las condiciones sin evidencia pública delimitan el estudio.

## Accesos preliminares

La configuración comercial de referencia `U-45-COM` reúne recepción y
expedición en el frente oeste común (`32 m` de playa y `2` plazas de espera de
`20 × 4 m` en cribado base, con `4` plazas recomendadas por el
[dimensionado DES de muelles](distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com)
e incluidas en la envolvente de la sensibilidad `Tipo A` sobre `I-12`). Se
reservan **`4` muelles (`2 IN + 2 OUT`)** en los dos frentes de `12,0 m`.
El cribado analítico de cuatro ejes comprueba las salidas con tres puertas y dos
esperas ocupadas (`31,59 m` de fondo y `2,27 m` al articulado contiguo). El
contraste AutoTURN sobre los cuatro muelles (`2 IN + 2 OUT`) en
[tarancon-autoturn-piloto.dwg](../data/emplazamiento/resultados/tarancon-autoturn-piloto.dwg)
(desglosado en [distribución en planta](distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com))
confirma con `MdF 2016 ES` (`16,50 m`) que `OUT-1` e `IN-1` ocupan `31,883 m`
(dentro de la playa de `32 m`, margen `+0,117 m`) y que `OUT-2` e `IN-2`
(con `+3,0 m` de avance alineado) alcanzan `34,883 m` (dentro del patio
pavimentado de `35 m` en `x = -112 m`, margen `+0,117 m`, con `+4,117 m` al
vial PCI en `x = -116 m`, `>= 15,12 m` a las cuatro esperas desplazadas y
`2,427 m` al articulado contiguo). En ventana exclusiva desde `OUT-1`, el
`Custom EMS Fliegl-Schmitz 390` (`25,25 m`) alcanza `40,992 m` y el
`Custom Duo Krone Schmitz 390` (`32,10 m`, `4` partes) alcanza `48,573 m`. Con la optimización de la banda oeste adoptada en el DWG (alineando las `4`
esperas en paralelo al lindero oeste a `2,0 m`, desplazando el vial PCI a
`x = [-132,5; -126,5] m` y ampliando el patio a `49 m` en
`x = [-126,0; -77,0] m`, con planos paralelos de `4 × conv`, `1 × EMS + 3 × conv`
y `1 × dúo + 3 × conv`), los cuatro articulados convencionales mantienen
`+14,12` a `+17,12 m` dentro del patio, el EMS queda en patio (`+8,008 m`,
`+8,508 m` al PCI y `3,322 m` a `OUT-2`) y el dúo-tráiler queda contenido en el
patio de `49 m` (`+0,427 m`) sin invadir el vial PCI (`+0,927 m`, `8,741 m` a
las esperas alineadas y `3,217 m` a `OUT-2`), manteniendo ambos ventana
exclusiva. El enlace desde calle París, el atraque
en retroceso alineado a los cuatro muelles (esta edición de AutoTURN solo
automatiza `Forward Line Path` por comandos y el ensayo exploratorio en `OUT-2`
deja la pose final no alineada) y la entrada/salida independiente de las cuatro
esperas ocupadas siguen pendientes. La hipótesis de maniobra está en
[especificacion-parcela.md](../specs/especificacion-parcela.md#operación-y-barrido-del-frente-oeste)
y el diagnóstico por finca se recoge en el
[plano de barridos](../data/emplazamiento/resultados/figuras/maniobras-implantaciones-ems.png)
y en `data/emplazamiento/resultados/diagnostico-maniobras-implantaciones.json`.
El retroceso interior recto desde pose prealineada del tráiler convencional
llega a los dos muelles en los cuatro casos. En un ensayo aparte, la salida
con radio de 15 m ocupa 28,588 m de fondo, dentro de las playas de 32 a 35 m.
El mismo ensayo exige 37,348 m en EMS y 44,088 m en dúo-tráiler, por encima
de la playa dibujada. No hay sección publicada del vial para alinear la
entrada. El estudio se queda con el retroceso interior ya medido.

En I-12 se ha ensayado una salida alternativa hacia el lindero de calle París
desde cada muelle, desplazando las cuatro esperas 15 m hacia el oeste y con un
tráiler convencional atracado en el otro muelle. Para las geometrías base del
convencional, EMS y dúo, los seis barridos no se solapan con nave, aparcamiento,
esperas desplazadas ni vehículo atracado. La separación mínima a las esperas
es 5,91 m y al vehículo atracado 7,36 m; las esperas desplazadas caben en la
parcela y no se solapan con el vial PCI dibujado. El barrido del dúo cruza ese
vial durante la maniobra: no se ha comprobado su disponibilidad simultánea.
El ensayo cruza el lindero y termina transversal a la calle, sin resolver la incorporación a la calzada,
la llegada desde ella ni las maniobras de las esperas. Es una propuesta de
trazado, no una modificación adoptada de la implantación. Los detalles y la
comparación de pasos de cálculo se guardan en
`data/emplazamiento/resultados/salidas-tarancon.json`, reproducible con
[`ensayar_salidas_tarancon.py`](../scripts/emplazamiento/ensayar_salidas_tarancon.py).

Sobre esa salida, el [piloto previo de AutoTURN del dúo-tráiler](../data/emplazamiento/resultados/tarancon-autoturn-piloto-salida-duo.dwg)
recorrió el muelle de expedición de la disposición anterior, con un eje por
flujo (antecedente sustituido para `2 IN + 2 OUT` por el contraste actualizado
en [tarancon-autoturn-piloto.dwg](../data/emplazamiento/resultados/tarancon-autoturn-piloto.dwg)
recogido en [distribución en planta](distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com)).
En esa implantación, las cuatro esperas desplazadas quedan al oeste
del vial PCI. El acceso a ellas por la playa cruza esa banda y requiere un
barrido específico. El encaje de referencia con cuatro esperas deja `6,0 m`
longitudinales entre los rectángulos de cada pareja. El acceso independiente
con la plaza vecina ocupada sigue pendiente. La directriz del piloto previo es la polilínea `44E8`, en la capa
`PILOTO_DIRECTRIZ_SALIDA_DUO_390`, con 275 vértices y 283,535 m. El vehículo
Duo Krone Schmitz 390 mide 32,10 m; los 0,11 m sobre los 31,99 m del estudio
corresponden a la tractora MdF de batalla 3,90 m y no se retocaron. El barrido
`6335` se extiende de x = −121,180 m a −26,570 m y de y = −170,500 m a 39,020 m.
La punta sur queda 7,845 m por debajo del mínimo de la parcela (`30`,
y = −162,655 m): la directriz ya termina en y = −169,1 m y el voladizo delantero
de 1,40 m añade el resto. El extremo oeste queda al oeste de la línea interior
del vial PCI, x = −116 m. AutoTURN avisó de un posible solape de carrocerías o
grupos de ejes y la geometría se conservó. El barrido se limita a ese tramo
de salida. Su alcance excluye el cálculo de área exterior, la entrada y el
enlace con la calzada.

El dimensionado de la jornada habitual usa articulados convencionales. Los
trenes de carretera EMS y dúo-tráiler se estudian como casos ocasionales de
margen, con una ventana de acceso y maniobra exclusiva para cada conjunto.
El ensayo geométrico anterior con un convencional atracado durante la salida
del dúo queda como contraste de concurrencia extraordinaria. El aviso del
piloto AutoTURN corresponde al barrido del propio dúo y su causa queda por
comprobar. [Ficha de requisitos](../specs/especificacion-parcela.md#implantación-exterior)

No hay plano público del enlace con el vial ni del itinerario de emergencia
en Escúzar, Romica, Badajoz ni I-12. En I-12 no se
ha encontrado un itinerario de
emergencia que nombre la calle París, Senda de los Pastores o I-12. La
relación de planes municipales homologados anota para Tarancón un PAM FEMAS
de 22/07/2021 y solo publica tipo y fecha. El vial PCI interior medido sigue
siendo el vial interior de la parcela. Tampoco se ha encontrado la sección,
la anchura, el sentido, las rasantes ni un acceso medido de la calle París
frente a I-12. Un solape nulo no acredita
simultaneidad y los barridos preliminares no constituyen certificación de
acceso.
[Relación de planes municipales homologados, p. 5](https://112.castillalamancha.es/sites/default/files/2025-06/Planes%20Municipales%20Homologados%20WEB%2017-06-25.pdf#page=5).

Con las esperas ocupadas, el vial PCI dibujado conserva su ancho: las cajas
de espera tocan el borde interior y el solape es nulo. En I-12 los cuatro
tramos miden 6,0 m, por encima de los 5 m de recta del RD 164/2025. La banda
de 6 m coincidente con ese vial cubre 125,2 m en el este y 193,0 m en el sur,
318,2 m en total, por encima de los 95,46 m que resultan del 15 % del
perímetro de 636,4 m. Las cuatro esquinas son vivas. El radio exterior que
cabe desde la esquina interior es 6,0 m, y la corona de 5,3 m y 12,5 m no
entra en el vial. Romica mide 5,75 m en el tramo oeste y 6,0 m en los otros
tres, con la misma fachada de 318,2 m y sin esa corona. Escúzar mantiene
6,0 m en los cuatro tramos y 386,0 m de fachada sobre el vial. Badajoz mide
12,0 m en el sur y 6,0 m en los tramos que limitan la esquina, con 386,0 m de
fachada; sus esquinas tampoco contienen la corona. El detalle está en
`data/emplazamiento/resultados/giros-pci-esperas.json`, reproducible con
[`medir_giros_pci.py`](../scripts/distribucion_planta/medir_giros_pci.py).

La red de itinerarios aptos para conjuntos euromodulares incluye la A-3 del
km 14,460 al 352,50, de Madrid (M-50) a Valencia (V-30). Fuera de la red, el
conjunto puede recorrer como máximo 10 km cuando sea necesario para unir dos
tramos o para llegar del origen a la red o de la red al destino. Esa distancia
se cuenta cada vez que sale de la red, desde donde se encuentra hasta el punto
de salida o de entrada, y el titular debe comprobar la viabilidad, sobre todo
en los ramales. El anexo no incluye la CM-200, la calle París ni Senda de los
Pastores, así que esa regla no acredita la entrada al muelle, el enlace con la
calzada ni un itinerario de emergencia.
[Resolución de la DGT de 22 de octubre de 2025, apartado segundo y anexo I](https://www.boe.es/buscar/doc.php?id=BOE-A-2025-21711).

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

En Tarancón, la distribuidora documenta la puesta en servicio en 2019 de la
subestación del polígono con un transformador de 25 MVA en su primera fase.
No se ha encontrado el punto de conexión ni la potencia asignable a I-12. El
mapa de capacidad de consumo de i-DE publica nudos de más de 1 kV y no
identifica la parcela.
[Ficha de la distribuidora](https://www.iberdrolaespana.com/sala-comunicacion/noticias/detalle/190225_np_02_senda_pastores_tarancon) ·
[Mapa de capacidad de consumo de i-DE](https://www.i-de.es/es/conexion-red-electrica/suministro-electrico/mapa-capacidad-consumo).

Aqualia identifica la red industrial **SINAC 3004** y su alimentación desde el
sondeo Rozalén. En la consulta del 3 de diciembre de 2026, SINAC recoge un
análisis completo del 18 de agosto con resultado de no aptitud para consumo y
un análisis de control del 6 de octubre con resultado de aptitud. Para la nota
económica se usa la tarifa industrial de proceso que Aqualia publica para
Tarancón (0,8009 €/m³). Con la cuota variable y el recargo de contador sin
acceso, el perfil de referencia alcanzaría 0,9086 €/m³ y seguiría en el tramo
de 100/100. No se ha encontrado la red de I-12, ni su caudal, presión o agua
de PCI, ni la aplicación de esas partidas a la parcela. La nota de la Junta
del 25 de mayo de 2023 dice que la Mancomunidad El Girasol no abastecía el
polígono y que la conexión a la tubería de la Llanura Manchega quedaba por
estudiar y ejecutar.
[Ciclo del agua de Aqualia](https://www.aqualia.com/informacion-al-ciudadano/ciclo-integral/tarancon) ·
[Ficha SINAC 3004](https://sinacv2.sanidad.gob.es/CiudadanoWeb/ciudadano/informacionAbastecimientoActionDetalleRed.do?codMunicipio=16203&idRed=3004) ·
[Tarifas publicadas por el operador](https://www.aqualia.com/en/web/servicio-municipal-de-agua-tarifas/cuenca) ·
[Nota de la Junta, 25 de mayo de 2023](https://www.castillalamancha.es/actualidad/notasdeprensa/autorizada-la-firma-de-un-protocolo-para-la-conexion-de-la-mancomunidad-el-girasol-y-el-poligono).

La ordenanza municipal de vertidos de Tarancón establece permiso, limitaciones
y control del vertido industrial. Consta una EDARI con un caudal medio de
diseño publicado de 4.500 m³/día. La ampliación aprobada en el expediente
AD-CU-25-002 corresponde a la depuradora urbana. No se ha encontrado el
colector, el caudal ni la composición admisibles del efluente de I-12, ni un
gestor que recoja en la parcela viruta de aluminio, viruta de acero o lodo de
rectificado CBN. El censo de vertidos autorizados de la Confederación
Hidrográfica del Tajo a 31 de diciembre de 2025, en las filas de Tarancón,
lista la EDAR urbana, expediente AV-0464/1987, con 650.000 m³/año al arroyo
Salado, y no lista la parcela ni la EDARI industrial.
[Ordenanza municipal](https://nuevaweb.tarancon.es/wp-content/uploads/2021/09/21-ORDENANZA-DE-VERTIDOS-Pleno-141030.pdf) ·
[Ficha de la EDARI](https://www.fondoseuropeos.hacienda.gob.es/sitios/dgfc/es-ES/ipr/fcp1420/c/ac/aa/Documents/A%c3%91O%202017/E_D_A_R_I_TARANCO_N_Buena%20Pra_ctica-CM.pdf) ·
[Expediente de la EDAR urbana](https://docm.jccm.es/docm/detalleDocumento.do?idDisposicion=1768209162806910213) ·
[Censo de vertidos de la CHT a 31 de diciembre de 2025](https://www.chtajo.es/documents/d/guest/censo-vertidos-web-31_12_2025-pdf).

La rehabilitación de la urbanización del parque consta como contrato
formalizado en enero de 2025. No se ha encontrado la sección, la anchura,
el sentido, las rasantes ni un acceso medido de la calle París frente a
I-12. El parcelario provincial describe el polígono y recoge que I-10 e
I-12 son propiedad de Liberbank, y no publica esas medidas. Los dos accesos
dibujados siguen siendo trazas conceptuales. El formulario municipal de vado
pide croquis de localización y memoria justificativa del paso.
[Parcelario provincial, p. 4](https://www.invierteencuenca.es/storage/contents/fichas/180.pdf#page=4) ·
[Expediente municipal de obras 12095/2024](https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=BpV7YifSjIMtm4eBPtV6eQ%3D%3D) ·
[Solicitud municipal de vado](https://nuevaweb.tarancon.es/wp-content/uploads/2022/01/SolicitudAutorizacionVados.pdf).

## Precio y utilidad del suelo

La jerarquía para estimar desembolso es oferta individual, media del polígono
y, si faltan, muestra provincial de ofertas. No son fuentes de igual calidad.
El registro de precios (`data/emplazamiento/precios-suelo.json`) conserva
importes de cada lote, cabidas, cocientes, periodos y limitaciones de los proxies,
sin atribuir ofertas ni estimar formalización, partición o acometidas sin datos.

Una mayor extensión no es automáticamente ineficiente. La ampliación requiere
una pieza utilizable, acceso y compatibilidad; no equivale al suelo libre restante.

## Estado de la decisión

El contraste del uso industrial requerido en `A-01` (conforme a
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md#comprobaciones-y-alcance-de-la-decisión))
y sus fuentes se registran en `data/emplazamiento/infraestructuras-inmuebles.json`,
campo `contraste_uso_industrial`, y en la tabla de calificación industrial de
la memoria.

Las cuatro fichas contienen el dictamen A-01 a A-07 en
`data/emplazamiento/comparacion-criterios.json`. La admisibilidad queda
inconclusa en las cuatro. El dictamen conserva las condiciones de uso y
encaje, acometidas, vertidos y residuos, accesos, maniobras y afecciones.

En Tarancón, el cruce del GML de I-12 con el SIU regional sitúa **78.903,05 m²**
en el sector industrial urbanizado **SAU I-1**, ordenanza **S1**. Otros
**378,52 m²** del borde coinciden con la capa de suelo rústico de reserva.
La nave, la ampliación, las zonas de mercancías y personal y el vial PCI del
encaje conceptual quedan íntegros dentro del sector industrial cartografiado.
El vial PCI es el elemento más próximo al suelo rústico, a 2,79 m. La CPU de
Cuenca aprobó definitivamente la modificación puntual n.º 4 el 31 de julio
de 2002. Su acta identifica el SAU I-1 como Expansión Industrial Sócrates 1
y recoge los límites de la ordenanza OR-S1 sobre parcela neta.

Sobre los **78.903,05 m²** de suelo industrial cartografiado, el encaje con
ampliación ocupa **30.725,60 m² (38,94 %)** y suma **32.165,60 m² de techo
(0,4077 m²/m²)**. Ambos valores quedan dentro del **60 %** y **1,30 m²/m²**
del acuerdo. La nave ampliada queda a **8,99 m** del borde más próximo de
la superficie industrial utilizada en el cálculo. No se ha encontrado el
articulado de la ordenanza S1 sobre altura, número de plantas, retranqueos,
uso de bandas o admisión del mecanizado. El acta de la CPU de 31 de julio
de 2002, punto 2, dice que el proyecto establece unas ordenanzas particulares
de edificación y usos y no transcribe esos límites. Los 25 m de cornisa y
los 5 m de retranqueo siguen siendo oferta. La ocupación del 60 % y la
edificabilidad de 1,30 m²/m² permanecen como están. La descarga autonómica
consultada contiene la modificación n.º 26, que se refiere a OR-6.
[Acta de aprobación de la modificación n.º 4, punto 2](https://urbanismo.castillalamancha.es/sites/default/files/expedientes/CPUCU2002_07_31.pdf) ·
[SIU de Castilla-La Mancha](https://geoservicios.castillalamancha.es/arcgis/rest/services/WFS/SIU_WFS/MapServer/0) ·
[Descarga autonómica del planeamiento](https://ficheroscomunes.castillalamancha.es/planeamiento/CUENCA/16203_TARANCON.zip).

En el cribado del SNCZI, la envolvente de I-12 ampliada 2 km en cada eje no
devuelve elementos de las capas de inundación fluvial T10, T50, T100 y T500,
flujo preferente y dominio público hidráulico cartográfico y deslindado. La
consulta a 50 km sí devuelve elementos de las siete capas. No hay dato
público del drenaje pluvial local, de las rasantes ni de las servidumbres
de redes.
[Catálogo de capas del MITECO](https://www.miteco.gob.es/es/cartografia-y-sig/ide/directorio_datos_servicios/agua/wms-inspire-agua.html).

En Romica, la autorización AAI-AB-064 de Naturcomval Ambiental (NIMA
`0200015609`, Hoya Gonzalo) y el Anexo II acreditan las cuatro familias de
residuos mediante R12 y R13, operaciones previas a la valorización. El mayor
tiempo de ida y vuelta por carretera es de 45,89 minutos sobre un límite de
90 minutos por sentido. La rúbrica asigna **100/100** de cobertura documental
preliminar. No hay aceptación publicada del gestor para los residuos reales
de la parcela. La nota de la comparación corresponde a la cobertura
documental de la autorización.
[Resolución DOCM y Anexo II](https://docm.jccm.es/docm/verArchivoHtml.do?ruta=2023%2F04%2F27%2Fhtml%2F2023_3689.html&tipo=rutaDocm).

El coste de mano de obra de Badajoz recibe una nota estimada de **75/100**. El
cálculo usa los importes de 2026 del convenio provincial para Oficial de 1.ª,
con 365 días de salario base y tres pagas extraordinarias. El anexo omite
la cuantía de las extras. Por indicación del autor se estiman
30 días de salario base por paga a partir de las pagas de verano y Navidad
de los convenios del metal de Sevilla y Córdoba. El cálculo aplica también
ese multiplicador a la paga de beneficios de Badajoz. El plus de asistencia
se computa íntegro en los 12 meses ordinarios y se excluye de las extras
conforme al artículo 38. El cálculo `365 × 36,66 + 12 × 287,60 + 3 × 30 × 36,66`
da **20.131,50 €/año**. La nota baja de 100 a 75 en cuanto las extras superan
3.167,90 €/año con ese subtotal ordinario. La cuantía provincial de las extras
no está publicada. El estudio adopta esta estimación y la nota de 75.
[DOE 122, arts. 32–39 y anexo de 2026](https://doe.juntaex.es/otrosFormatos/html.php?anio=2025&doe=1220o&xml=2025062518) ·
[Tabla de 2026 difundida por UGT](https://www.ugtextremadura.org/sites/www.ugtextremadura.org/files/Tabla_Metal_Badajoz_2026.pdf) ·
[Convenio de Sevilla, art. 14.4](https://bopsevilla.dipusevilla.es/export/sites/bop/.galleries/Documentos-Anuncios-en-PDF/firmado-1730851327255-final-6634d5de-1.pdf) ·
[Convenio de Córdoba, arts. 15 y 17](https://bop.dipucordoba.es/visor-pdf/02-11-2023/BOP-A-2023-4554.pdf) ·
[REGCON, convenio de Badajoz](https://expinterweb.mites.gob.es/regcon/pub/consultaCodigoMapas?convenioMapa=06000505011981).

El balance `data/emplazamiento/resultados/balance-criterios.json` aplica los
quince pesos directos. Con los valores de referencia, las notas globales
(0–100) son **76,32** para Tarancón I-12, **64,15** para Albacete Romica 18-19,
**63,16** para Escúzar CITAI y **56,86** para Badajoz PLSE LI-8/LI-8a. Granada
conserva la tabla de 2025 como referencia salarial. El balance nominal satisface
el umbral académico de amplitud de 3,0 puntos.

Al sustituir las notas salariales de Badajoz y Granada por el intervalo
completo [0, 100], sus notas globales de base quedan en [51,76–58,56] y
[58,06–64,86], respectivamente, con una amplitud de 6,80 puntos en cada caso.
En ese contraste Tarancón conserva una
ventaja de 11,46 puntos en la base, con una ventaja mínima de 9,56 en los 60
ensayos de pesos (±10 % y ±20 %) y de 8,73 en los seis escenarios logísticos.
La ventaja mínima es de 6,77 puntos al aplicar los seis escenarios logísticos
a cada uno de los 60 juegos de pesos. El cálculo usa los mismos pesos y
escenarios que `data/emplazamiento/resultados/sensibilidad-ponderada.json`.

El 4 de diciembre de 2026 se adopta Tarancón I-12, `ESP-CLM-01`, como
emplazamiento del TFG. La nota de referencia es 76,32. La ventaja en la base
es de 11,46 puntos y la mínima del contraste de pesos y logística es de 6,77.
La falta de datos públicos delimita el alcance de la elección académica.
Tarancón conserva el encaje y la reserva contigua de 6.562 m². El registro está en
`data/emplazamiento/seleccion.json`.

El almacén conserva las búsquedas que sustentan los límites documentales en
`data/emplazamiento/fuentes/tarancon-i12/busqueda-abiertos.json` y
`data/emplazamiento/fuentes/tarancon-i12/busqueda-cierre.json`.
