# Definición del emplazamiento

Este documento define el programa común de la revisión preliminar.
La [ficha de requisitos de parcela](../specs/especificacion-parcela.md) fija el
cribado para la planta de tres familias con los encajes vigentes en I y U.
El estado de admisibilidad y de la comparación está en la memoria
([balance](../TFG_Memoria/sections/emplazamiento/balance_decision.tex))
y en
balance-criterios.json (`data/emplazamiento/resultados/balance-criterios.json`).
Los encajes de las dos candidaturas activas están en
encajes-finalistas.json (`data/emplazamiento/encajes-finalistas.json`).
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

El registro interno conserva las candidaturas activas y sus antecedentes. La
preselección documental (`data/emplazamiento/preseleccion.json`) delimita los
dos casos que se desarrollan en la memoria, priorizando parcelas
individuales y contornos definidos mediante GML o plano oficial acotado.
Esta preselección
no acredita compatibilidad industrial ni constituye una clasificación por los
quince criterios. La memoria presenta las dos candidaturas activas y su encaje,
sin narrar paso a paso la exploración interna.

| ID | Configuración | Superficie y base | Comprobación pendiente principal |
|---|---|---|---|
| ESP-ARA-01 | PLATEA LI-1.7, lote de estudio condicionado | 35.200,36 m² de ficha | Objeto de venta, autonomía/adquisición individual, precio y costes de división, maniobras |
| ESP-ARA-03 | PLAZA ALI-30 individual | 33.773 m² catastrales | Retranqueos específicos, maniobras y precio de lote |

`data/emplazamiento/seleccion.json` sigue registrando `PLATEA LI-1.7`
(`ESP-ARA-01`) y `PLAZA ALI-30` (`ESP-ARA-03`) como candidaturas activas en
revisión. No obstante, tras la compactación comercial `I-45` y `U-45`
(`data/distribucion-planta/resultados/encaje-comercial.json` y la
[ficha de requisitos de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial)),
**ninguna de las dos fincas admite el programa exterior completo**: aunque
cumplen la ocupación en planta baja y la edificabilidad total, solo quedan
`1.109–2.926 m²` (`2.925,84 m²` en `PLATEA` y `1.498,48 m²` en `PLAZA` con `I-45`;
`2.536,76` y `1.109,40 m²` con `U-45`) tras huella, aparcamiento y espera, antes
de patios de `32 m`, vial PCI y retranqueos.

A Reigosa P-08 (ESP-GAL-03) se retiró por decisión autoral para priorizar el
margen de ampliación después de revisar el programa inicial. Esta retirada no
declara incompatibilidad, ni establece un umbral universal de superficie.
Los dos esquemas conceptuales iniciales (`encajes-finalistas.json`) dibujan
32 plazas de 2,5 × 5 m. La
[ficha de parcela](../specs/especificacion-parcela.md#implantación-exterior)
recoge el cálculo operativo de `U-45`, la capacidad de su banda de aparcamiento
y la comprobación urbanística que depende de la finca elegida.

La evidencia de identificación, oferta y condiciones está en
identificacion-inmuebles.json (`data/emplazamiento/identificacion-inmuebles.json`).
La ficha oficial acotada de PLATEA LI-1.7 (`platea-li17.pdf`, cuaderno C1 del
almacén externo de fuentes) permite trabajar con su contorno propio y publica
ocupación del 70 %, techo de 35.200,36 m² y retranqueos de 7,5 m. La unidad
catastral mayor no sustituye ese contorno. La ficha no acredita oferta actual ni
precio de adquisición.
El antecedente de división urbanística y el estado de su gestión, junto con la
distinción entre ficha, inventario APL y Catastro, están en
identidad-platea.json (`data/emplazamiento/identidad-platea.json`).
La reconstrucción propia permite ilustrar la correspondencia de tres lados,
pero no acredita un lindero interior catastral ni una finca vendible independiente.
Se continúa con el concepto condicionado a aclarar qué se transmitiría y con
qué título o procedimiento. Precio individual, costes de eventual división o
regularización y su reparto entre las partes permanecen desconocidos.

Antes de valorar los quince criterios se desarrollan dos encajes
conceptuales comparables: ocupación y distribución general de funciones,
accesos y maniobras de tráiler convencional, EMS y dúo-tráiler, y posible
ampliación identificada. Se representan los supuestos y límites de cada
propuesta con el mismo programa, sin exigir distribución definitiva.
El encaje no añade un criterio ni modifica los pesos.

Los dos esquemas se reproducen desde
`encajes-finalistas.json` (`data/emplazamiento/encajes-finalistas.json`).
El script [calcular_encajes_finalistas.py](../scripts/calcular_encajes_finalistas.py)
genera las figuras y las áreas en `data/emplazamiento/resultados/encajes-finalistas.json`.
El cálculo contrasta la implantación inicial holgada y el crecimiento separado
en las dos candidaturas activas. Las áreas de crecimiento se consultan en
su resultado geométrico, sin anticiparlas a partir de la cabida. No son máximos
ni capacidad industrial acreditada. Las siluetas de los esquemas no son el
barrido; el diagnóstico de las trazas hipotéticas está en el apartado de
accesos y no declara la maniobra comprobada. Tampoco presuponen compra o
agrupación legal.

No es necesario resolver A-01 a A-07 antes de dibujar: los encajes aportan
evidencia para esas comprobaciones. El modo académico compara las notas
documentadas conservando las condiciones pendientes; cualquier incompatibilidad
demostrada sigue siendo excluyente. No se trasladan rutas ni parámetros
de un lote a otro; los datos internos de las candidaturas no activas no se
incorporan a la matriz de candidaturas activas.
Las notas de contexto territorial se conservan con su alcance publicado. Rutas, umbrales y puntos de referencia se revisan cuando
la nueva identidad física pueda alterar su aplicación.

## Lectura urbanística preliminar

El contraste de cada candidatura está en
infraestructuras-inmuebles.json (`data/emplazamiento/infraestructuras-inmuebles.json`),
campo `lectura_tres_estados`. No hay incompatibilidad probada del mecanizado
en ambas candidaturas activas. El AHP no compensa las condiciones que siguen inconclusas.

| Candidatura | Cumplimiento documental | Condición inconclusa | Qué reabre el caso |
|---|---|---|---|
| PLATEA LI-1.7 | Zona L.I. con producción industrial principal; ocupación 0,70, techo 35.200,36 m² y retranqueo 7,5 m del lote dibujado | El autor adopta como hipótesis académica la porción publicada de 35.200,36 m², entendida como media parcela. Catastro registra 62.380 m². La formalización de la división y el objeto de adquisición siguen sin confirmar | Título transmisible distinto del contorno de estudio, o uso no admitido en el lote |
| PLAZA ALI-30 | Ficha logística-industrial; producción industrial con componente logístico; ocupación 0,75 | Industrial vinculado y accesorio al logístico; altura y retranqueos no publicados en la ficha | Mecanizado autónomo incompatible con esa accesoriedad, o retranqueos distintos de la banda de estudio |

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
acreditado para cada finca. PLATEA anuncia electricidad, agua y tratamiento
sin cifras para LI-1.7. Los 240 MW anunciados por PLAZA corresponden al parque
y la capacidad asignable a ALI-30 sigue inconclusa.

## Precio y utilidad del suelo

La jerarquía para estimar desembolso es oferta individual, media del polígono
y, si faltan, muestra provincial de ofertas. No son fuentes de igual calidad.
El registro de precios (`data/emplazamiento/precios-suelo.json`) conserva
importes de cada lote, cabidas, cocientes, periodos y limitaciones de los proxies.

Para PLATEA LI-1.7 y PLAZA ALI-30 se conservan referencias provinciales: las ofertas reales de ambos lotes siguen
pendientes. No se estiman formalización, partición o acometidas sin datos.

Una mayor extensión no es automáticamente ineficiente. La ampliación requiere
una pieza utilizable, acceso y compatibilidad; no equivale al suelo libre restante.

## Estado de la decisión

El uso industrial requerido se comprueba expresamente en A-01, con el
planeamiento y la correspondencia de zona y parcela. Si no está permitido,
se descarta la candidatura; no se presupone una recalificación ni una
penalización compensable por adaptación. La falta de evidencia conserva el
estado inconcluso. El contraste y sus fuentes están en
`infraestructuras-inmuebles.json`, campo `contraste_uso_industrial`, y en la
tabla de calificación industrial de la memoria.

La elección de parcela sigue abierta. El registro
`data/emplazamiento/seleccion.json` conserva la comparación preliminar de
[PLATEA LI-1.7 y PLAZA ALI-30](#preselección-y-candidaturas-conceptuales-activas).
Ambas quedan sin cabida para el programa exterior completo en el cribado
comercial. Para retomar la búsqueda, delimitar primero el conjunto de
alternativas con la [ficha de parcela de `U-45`](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial).
Documentar la admisión y comparar las candidaturas según
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md).
