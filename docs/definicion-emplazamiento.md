# Definición del emplazamiento

Este documento define el programa común de la revisión preliminar.
La [ficha de requisitos de parcela](../specs/especificacion-parcela.md) fija el
cribado para la planta de tres familias con los encajes vigentes en I y U.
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

El emplazamiento se pospuso para definir las operaciones y los procesos de
fabricación, la colocación de las máquinas y la simulación de Monte Carlo.
Ese trabajo fija el programa común con el que se comparan las cuatro fincas.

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

El contraste de `resultados/calendario-candidaturas-2025.json` da 235 días de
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
- **Competencia:** ecosistema de empresas afines con capacidad de cooperación.
- **Restricciones medioambientales:** evaluación simplificada que atiende
  exclusivamente a la calificación del suelo para uso industrial (penalizando
  al mínimo o descartando cualquier alternativa que exija recalificación por
  sobrecoste de adaptación) y a la disponibilidad de saneamiento en cada
  parcela o parque, sin análisis exhaustivo de legislación medioambiental
  específica; condiciones equivalentes reciben la misma valoración.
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
recoge el paso a `5N/5N · 3,60 m` y las comprobaciones pendientes de altura
y capacidad residual.

## Programa y encaje conceptual

En las cuatro alternativas vigentes, la ampliación se mide sobre el programa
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

## Preselección y candidaturas conceptuales activas

Los registros de SQLite (`data/emplazamiento/preseleccion.json` y
`data/emplazamiento/seleccion.json`) contienen las cuatro candidaturas
activas que se detallan a continuación.

### Cuatro alternativas de implantación U-45-COM

Se mantiene la nave de `193,0 × 125,2 m` (`24.163,60 m²` PB / `25.603,60 m²`
construidos con `SUP-08` en tres plantas) y el programa de producción
`U-45-COM`. Los encajes permiten comparar cuatro emplazamientos en parques y
municipios distintos. La sección constructiva, el detalle de acometidas y las
autorizaciones de obra se resolverían en proyecto. La geometría se comprobó
sobre Catastro.

| Finca | Cabida y precio del suelo | Implantación propuesta | Condición que puede cambiar el encaje |
| --- | --- | --- | --- |
| Escúzar, CITAI, SUBS-IT 29 | `51.811 m²` · anuncio `3.367.715 €` · `65,00 €/m²` | Tipo B base. Patio pesado en un extremo y acceso social en el opuesto. La nave conserva `12,14 m` al lindero más cercano. | Confirmar la zona industrial extensiva y la conexión de los dos frentes al viario. [Anuncio](https://www.pisos.com/comprar/terreno-escuzar_centro_urbano-46668181875_996567/) |
| Tarancón, Senda de los Pastores, I-12 | `79.281 m²` · anuncio `4.520.000 €` · `57,01 €/m²` | Tipo A con sensibilidad. Reservar dos accesos separados sobre la calle París y un itinerario interior protegido al bloque social. | Comprobar la separación efectiva de accesos. La comparación contabiliza el desembolso del lote entero. [Parcelario](https://www.invierteencuenca.es/storage/contents/fichas/180.pdf#page=4) · [Anuncio](https://www.loopnet.es/anuncio/tarancon/38349025/) |
| Badajoz, Plataforma Logística del Suroeste Europeo, L.I.-8 y L.I.-8A | `61.644 m²` · última licitación `4.315.000 €` sin impuestos · `70,00 €/m²` | Variante del Tipo B de `313,0 × 143,2 m`, con `6 m` en la recta norte, `12 m` al sur y los módulos de patio pesado y aparcamiento del Tipo B. | Agrupar las dos fincas, reservar ensanches en los giros y resolver la parada de servicio fuera de la recta. Los dos solares tendrían que volver a estar disponibles juntos. [Concurso de CASA 47](https://www.casa47.es/w/p.i.r.-de-badajoz-badajoz-1) |
| Albacete, Polígono Industrial Romica, Avda. Finlandia 54–56 (Parcelas 18 y 19) | `53.796 m²` catastrales (`54.000 m²` comerciales) · anuncio «a negociar» | Tipo A base (`241,0 × 183,2 m`), con `274` plazas de estudio en superficie. La nave de la lámina queda a `8,06 m` del lindero más cercano. | Agrupar las dos parcelas (`221,41 m` de lindero común), aclarar la afección de la AB-823, ratificar la excepción de altura y la edificabilidad y cerrar la oferta. [Anuncio ADEPRO](https://www.adepro.org/venta-y-alquiler-en-romica/parcela-disponible-avenida-a-poligono-romica/) |

El precio unitario usa la superficie completa ofrecida. En Badajoz se trata del
precio base de un concurso cerrado el 29 de octubre de 2026. En Albacete Romica
la oferta de las dos parcelas contiguas figura «a negociar», por lo que se
conserva una horquilla orientativa de `25,00–71,25 €/m²` de anuncios del parque.
La nota sigue en `[0,100]` hasta contar con el precio de los dos lotes o una
referencia media trazable que cumpla la rúbrica.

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
  `0,4942 m²/m²` requeridos si los `51.811 m²` resultan computables. Quedan por
  acreditar la calificación pormenorizada en el plano de ordenación, la
  compatibilidad de actividades/exteriores, las acometidas y el enlace
  operativo de ambos frentes.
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
  y la distribuidora documenta la subestación del polígono. Quedan por
  comprobar la altura, los retranqueos, los usos pormenorizados, la separación
  efectiva de accesos y las acometidas en finca.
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
  proceso productivo (pendiente de ratificar en cédula urbanística municipal
  junto con la sección de `10,00 m` libres bajo cercha). El polígono cuenta con
  EUC consolidada, subestación propia (`400/132/20 kV`), red municipal de Aguas
  de Albacete, saneamiento separativo conectado a la EDAR de Albacete, gas
  natural y fibra óptica.
  [Cuadros de normativa de polígonos](https://gerencia-urbanismo.albacete.es/sites/default/files/repositorio-archivos/cuadros_de_normativa_y_comparativas_de_uso_de_los_poligonos_industriales.pdf) ·
  [EUC Romica](https://eucromica.es/la-euc.html).

La evidencia de identificación, oferta, vistas y geometrías oficiales de las
cuatro candidaturas se consulta en `data/emplazamiento/identificacion-inmuebles.json`.

### Antecedentes retirados del cribado

Las candidaturas anteriores al encaje `U-45-COM` (`PLATEA LI-1.7`, `PLAZA
ALI-30` y `A Reigosa P-08`) y las pistas descartadas durante la búsqueda
(`Noblejas I-12-1/I-14-1/I-14-3`, `Monzón de Campos`, `Parque Huelva
Empresarial 19.1`, `As Somozas`, `Parc Sagunt II TR-3` e `IN-1`, `Tortosa
parcela 5`, y las ofertas sin perímetro acreditado de `Reus`, `Calasparra`,
`San Isidro` y `Alcalá de Guadaíra`) quedan retiradas de la documentación
activa junto con sus geometrías y capturas; su trazabilidad se conserva en el
historial de Git.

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
`data/emplazamiento/infraestructuras-inmuebles.json`, campo `lectura_tres_estados`.
Las condiciones siguen abiertas hasta que se acredite cada comprobación.

## Accesos preliminares

La configuración comercial de referencia `U-45-COM` reúne recepción y
expedición en el frente oeste común (`32 m` de playa y `2` plazas de espera de
`20 × 4 m`). El ensayo cinemático base sobre fachada oeste está en
[especificacion-parcela.md](../specs/especificacion-parcela.md#operación-y-barrido-del-frente-oeste)
y el diagnóstico por finca se recoge en el
[plano de barridos](../data/emplazamiento/resultados/figuras/maniobras-implantaciones-ems.png)
y en `data/emplazamiento/resultados/diagnostico-maniobras-implantaciones.json`.
El retroceso interior recto desde pose prealineada del tráiler convencional
llega a los dos muelles en los cuatro casos. En un ensayo aparte, la salida
con radio de 15 m ocupa 28,588 m de fondo, dentro de las playas de 32 a 35 m.
El mismo ensayo exige 37,348 m en EMS y 44,088 m en dúo-tráiler, por encima
de la playa dibujada. La entrada y alineación desde el vial siguen pendientes.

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
[`ensayar_salidas_tarancon.py`](../scripts/ensayar_salidas_tarancon.py).

Quedan abiertos por candidatura el enlace con el vial público, los giros PCI
con esperas ocupadas, el itinerario de emergencia y la verificación de
conjuntos largos (EMS y dúo-tráiler). Un solape nulo no acredita simultaneidad
y los barridos preliminares no constituyen certificación de acceso.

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
Quedan por acreditar el punto de conexión y la potencia asignable a I-12.
[Ficha de la distribuidora](https://www.iberdrolaespana.com/sala-comunicacion/noticias/detalle/190225_np_02_senda_pastores_tarancon).

Aqualia identifica la red industrial **SINAC 3004** y su alimentación desde el
sondeo Rozalén. En la consulta del 3 de diciembre de 2026, SINAC recoge un
análisis completo del 18 de agosto con resultado de no aptitud para consumo y
un análisis de control del 6 de octubre con resultado de aptitud. Quedan por
confirmar la red de I-12, el suministro apto para el personal, la calidad de
proceso y el caudal y presión de servicio y de PCI. Para la nota económica se
usa la tarifa industrial de proceso que Aqualia publica para Tarancón
(0,8009 €/m³). Con la cuota variable y el recargo de contador sin acceso, el
perfil de referencia alcanzaría 0,9086 €/m³ y seguiría en el tramo de 100/100.
La aplicación de esas partidas a I-12 queda por comprobar.
[Ciclo del agua de Aqualia](https://www.aqualia.com/informacion-al-ciudadano/ciclo-integral/tarancon) ·
[Ficha SINAC 3004](https://sinacv2.sanidad.gob.es/CiudadanoWeb/ciudadano/informacionAbastecimientoActionDetalleRed.do?codMunicipio=16203&idRed=3004) ·
[Tarifas publicadas por el operador](https://www.aqualia.com/en/web/servicio-municipal-de-agua-tarifas/cuenca).

La ordenanza municipal de vertidos de Tarancón establece permiso, limitaciones
y control del vertido industrial. Consta una EDARI con un caudal medio de
diseño publicado de 4.500 m³/día. La ampliación aprobada en el expediente
AD-CU-25-002 corresponde a la depuradora urbana. Quedan por confirmar el
colector al que conectaría I-12, el caudal y la composición admisibles del
efluente y la aceptación y destino de los residuos.
[Ordenanza municipal](https://nuevaweb.tarancon.es/wp-content/uploads/2021/09/21-ORDENANZA-DE-VERTIDOS-Pleno-141030.pdf) ·
[Ficha de la EDARI](https://www.fondoseuropeos.hacienda.gob.es/sitios/dgfc/es-ES/ipr/fcp1420/c/ac/aa/Documents/A%c3%91O%202017/E_D_A_R_I_TARANCO_N_Buena%20Pra_ctica-CM.pdf) ·
[Expediente de la EDAR urbana](https://docm.jccm.es/docm/detalleDocumento.do?idDisposicion=1768209162806910213).

La rehabilitación de la urbanización del parque consta como contrato
formalizado en enero de 2025. Los dos accesos de I-12 sobre calle París
siguen siendo trazas conceptuales pendientes de contraste con los vados,
las rasantes y los barridos desde el vial. El formulario municipal de vado
pide croquis de localización y memoria justificativa del paso.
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

El uso industrial requerido se comprueba expresamente en A-01, con el
planeamiento y la correspondencia de zona y parcela. Si no está permitido,
se descarta la candidatura; no se presupone una recalificación ni una
penalización compensable por adaptación. La falta de evidencia conserva el
estado inconcluso. El contraste y sus fuentes se registran en
`infraestructuras-inmuebles.json`, campo `contraste_uso_industrial`, y en la
tabla de calificación industrial de la memoria.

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
la superficie industrial utilizada en el cálculo. La comprobación de altura,
retranqueos y admisión pormenorizada del proceso exige el articulado del plan
y el cotejo del lindero con su plano normativo. La descarga autonómica
consultada contiene la modificación n.º 26, que se refiere a OR-6.
[Acta de aprobación de la modificación n.º 4, punto 2](https://urbanismo.castillalamancha.es/sites/default/files/expedientes/CPUCU2002_07_31.pdf) ·
[SIU de Castilla-La Mancha](https://geoservicios.castillalamancha.es/arcgis/rest/services/WFS/SIU_WFS/MapServer/0) ·
[Descarga autonómica del planeamiento](https://ficheroscomunes.castillalamancha.es/planeamiento/CUENCA/16203_TARANCON.zip).

En el cribado del SNCZI, la envolvente de I-12 ampliada 2 km en cada eje no
devuelve elementos de las capas de inundación fluvial T10, T50, T100 y T500,
flujo preferente y dominio público hidráulico cartográfico y deslindado. La
consulta a 50 km sí devuelve elementos de las siete capas. Quedan por
comprobar el drenaje pluvial local, las rasantes y las servidumbres de redes.
[Catálogo de capas del MITECO](https://www.miteco.gob.es/es/cartografia-y-sig/ide/directorio_datos_servicios/agua/wms-inspire-agua.html).

En Romica, la autorización AAI-AB-064 de Naturcomval Ambiental (NIMA
`0200015609`, Hoya Gonzalo) y el Anexo II acreditan las cuatro familias de
residuos mediante R12 y R13, operaciones previas a la valorización. El mayor
tiempo de ida y vuelta por carretera es de 45,89 minutos sobre un límite de
90 minutos por sentido. La rúbrica asigna **100/100** de cobertura documental
preliminar. La clasificación de los residuos reales, su destino final y su
aceptación por el gestor quedan por determinar.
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
y el alcance de la retribución de vacaciones siguen pendientes de aclaración.
Una tabla de 2026 que detalle las tres pagas de Oficial de 1.ª o un acta de la
comisión paritaria permitiría sustituir la estimación en el mismo cálculo.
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

El registro `data/emplazamiento/seleccion.json` sigue en revisión hasta adoptar
la decisión académica de forma expresa. Tarancón I-12 conserva su encaje, su
reserva contigua de 6.562 m² y la referencia a la revisión AHP anterior
(`1d62c43`).
