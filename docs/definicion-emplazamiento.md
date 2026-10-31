# Definición del emplazamiento

Este documento define el programa común de la revisión preliminar.
El estado de admisibilidad y de la comparación está en la memoria
([balance](../TFG_Memoria/sections/emplazamiento/balance_decision.tex))
y en
[balance-criterios.json](../results/emplazamiento/balance-criterios.json).
Los encajes de las cuatro candidaturas activas están en
[encajes-finalistas.json](../data/emplazamiento/encajes-finalistas.json).
La base auxiliar de tres parcelas de Magaz permanece en
[encaje-magaz.json](../data/emplazamiento/encaje-magaz.json)
y no es la configuración de estudio.
Las hipótesis de estudio no son prestaciones verificadas.

## Alcance

La planta de esta comparación procesa y controla culata y cigüeñal, con sus
auxiliares. El volumen es una variable de escenario: V240000, V300000 y V360000
representan 240.000, 300.000 y 360.000 piezas buenas/año por familia. V300000
es la referencia actual, no una obligación para futuros escenarios. El montaje y el ensayo del
motor quedan fuera del dimensionado y de la comparación, conforme a la
[frontera de trabajo](frontera-de-trabajo.md).

Quedan excluidos el proyecto de nave y el estudio de costes de construcción,
edificación o adecuación y de plazos de obra. Se admiten parcelas sin nave
existente. El predimensionado usa rangos e hipótesis comunes; no exige
completar preformas, CAM ni ciclos detallados. Sirve para comprobar si el
programa cabe, sin añadir criterios de obra.

Los pesos se obtienen por AHP jerárquico a partir de
[juicios-ahp.json](../data/emplazamiento/juicios-ahp.json). Sus 33 juicios
proceden de una propuesta técnica cuyos 33 pares y rúbricas fueron ratificados
por el autor el 25-10-2026; no se presentan como una elicitación original de
preferencias personales. Las prioridades directas anteriores quedan como
antecedente en `mis_valoraciones.md`. La demanda local pierde prioridad relativa.
Las unidades y las rúbricas de 0–100 están en
[criterios-usuario.json](../data/emplazamiento/criterios-usuario.json):
son convenciones de cálculo ratificadas, no preferencias adicionales ni
umbrales de aptitud industrial.

## Red hipotética

La red logística conserva sus nodos y destinos en los datos comparables. Las
series territoriales de clima, calendario y seguridad se actualizan para las
identidades activas; no se mantienen cuatro ámbitos fijos heredados de las
candidaturas anteriores. El calendario de producción y el cierre del 1 al 21
de agosto son hipótesis de la fábrica del caso, no un calendario laboral
provincial ni de HORSE. La proximidad a una planta no basta para elegir.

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
[comparacion-criterios.json](../data/emplazamiento/comparacion-criterios.json).

## Escenarios de producción

[escenarios-produccion.json](../data/emplazamiento/escenarios-produccion.json)
identifica volúmenes, entradas y recursos paralelos de estudio. Su
[resultado](../results/emplazamiento/escenarios-produccion.json) recalcula
cadencia, fracción efectiva necesaria y almacén con las mismas hipótesis para
las cuatro candidaturas. Conserva las reservas conceptuales de producción y
auxiliares; no escala dotación ni superficie productiva por volumen sin ciclos
y equipos justificados. Solo V300000 tiene los encajes conceptuales actuales.
Los otros escenarios contrastan áreas, sin heredar la comprobación geométrica.
El volumen mayor requiere revisar la nave inicial: superar su área no acredita
que sea imposible otra distribución en la misma parcela.

## Almacenamiento

Todo el almacenamiento queda dentro del emplazamiento, incluida la reserva de
las entregas durante la parada de agosto cuando se usa esa hipótesis. La
comprobación de encaje toma como referencia las entregas continuadas durante
la parada. Las entregas suspendidas quedan como sensibilidad. Es una hipótesis
del caso, no un calendario de HORSE.

Las disposiciones, las huellas y la envolvente de planta están en
[almacenamiento-preliminar.json](../data/emplazamiento/almacenamiento-preliminar.json),
[envolvente-planta-preliminar.json](../data/emplazamiento/envolvente-planta-preliminar.json)
y en `results/emplazamiento/`.

La hipótesis que sostiene el almacén de referencia es geométrica: bastidor de
1,20 × 1,00 m, doce piezas, tres niveles incluido el suelo para el producto
terminado de cierre y protección, dos niveles para preformas y vacíos, y
pasillo de estudio de 4,2 m frente a un Ast calculado de 3,749 m con la
geometría publicada del EFG 320. El autor acepta el 25-10-2026 esa hipótesis
de tres niveles, pasillo de 4,2 m y 1–2 jornadas de preformas y retornables.
La capacidad residual a 600 mm y la altura libre de la nave no están
acreditadas. Siguen sin cuantificar el stock de ciclo, el material en curso,
la cuarentena y la operación de recepción y expedición. Esa ausencia es propia
de esta fase y no impide cerrar el emplazamiento. No se adopta una tasa de
rechazo para cerrar esos huecos.

## Programa y encaje conceptual

El almacén de referencia ocupa 4.811,06 m² bajo las hipótesis de bastidores,
tres niveles y pasillo de 4,2 m. También es una hipótesis condicionada, no un
límite fijo de la necesidad real de almacenamiento. Se aprobó estudiar una
alternativa de dos niveles de 125,7 × 110,4 m (13.877,28 m²) y un almacén de
7.039,50 m²; esa envolvente no permite inferir capacidad de almacenamiento.
Se conservan como autorización de estudio stocks de 1–2 jornadas. Las otras funciones se separan en producción
de cada familia, recepción/expedición/preformas/retornables, WIP/cuarentena y
circulación troncal, metrología, herramientas/mantenimiento, fluidos/virutas y
personal/oficinas. Sus ocho reservas suman 2.640–4.868,06 m²: son hipótesis de concepto,
pendientes de relacionar con recursos y servicios, no mínimos acreditados.
`fuentes/produccion/huecos-programa.json` aporta las cotas de la configuración
citada. Esas cotas no modifican el programa ni acreditan la nave: siguen sin
banda de mantenimiento publicada, sin potencia conectada de Komatsu, Alfing,
Junker, Haas, CEMB, EcoCflex y LPW, y sin agua de proceso en todas las
referencias. El husillo, el depósito y el aire de la ST-30L, la salida MF de
la FLEX 1.5 y los 75 kW de la opción de alta presión de la EcoCflex no son
carga conectada.
Los datos necesarios para derivarlas están junto a cada bloque en
[envolvente-planta-preliminar.json](../data/emplazamiento/envolvente-planta-preliminar.json).
No se adoptan cantidades de máquinas por una cita genérica o por la superficie
de una parcela.

La nave de estudio suma 7.451,06–9.679,12 m². La diferencia de 2.228,06 m²
representa incertidumbre del programa inicial y no se cuenta como crecimiento.
Los esquemas comunes usan una plantilla rectangular de 110,3 × 98,2 m
(10.831,46 m²), que integra las ocho reservas con pasillos. No es una huella
industrial acreditada. Solo después se identifican piezas adicionales de
crecimiento, manteniendo nave, exteriores y recorridos. Las áreas ilustradas
son 1.400 m² en Magaz, 4.556,29 m² en PLATEA LI-1.7, 2.444 m² en PLAZA ALI-30
y 2.651 m² en Valcorba 2.6.B12. En la variante de cuatro parcelas de Magaz,
la nave en L mide 10.395 m² y se ilustran 400 m². La distribución funcional
completa queda pendiente. Esa variante no sustituye el resultado de cinco
parcelas ni hereda su distribución. Las áreas no son máximos ni capacidad
productiva acreditada. Se distingue conservar la implantación de reorganizarla;
el suelo libre no es por sí solo ampliación aprovechable.

Los ejemplos corporativos no fijan un rango de crecimiento ni añaden un
criterio de puntuación.
[Ford, el 24 de marzo de 2023](https://www.fromtheroad.ford.com/us/en/articles/2023/ford-to-build-next-electric-truck--project-t3--at-blueoval-city),
publica 380 acres para expansión sobre un campus de 3.600 acres en BlueOval
City, el 10,56 % de ese suelo. El
[plano de NACL de 2021](https://environmentclearance.nic.in/writereaddata/Online/TOR/12_Oct_2021_17521662783059762Annexure.pdf)
señala un 28,01 % del suelo como expansión futura. Son programas distintos.
Aquí el crecimiento ilustrado se informa como porcentaje de la parcela y de
la nave inicial, con ambos denominadores.

Se estudian tráiler convencional, EMS y dúo-tráiler, por indicación del autor
del 21-10-2026, con alcance preliminar para tener una idea de la implantación.
Los 3.200–4.800 m² exteriores son reservas conceptuales, sin maniobras completas
verificadas ni un máximo exigido a los dibujos. Muelles, circulación,
espera/desacople, aparcamiento y auxiliares
se delimitan y se mide su unión. Una franja de retranqueo aprovechada para un
uso permitido no se suma de nuevo. Las normas de vehículos no validan por sí
solas el tamaño del patio. No se exige proyecto constructivo para comparar.

Las sumas de reservas no fijan superficie óptima, máximo de parcela ni
horquilla de búsqueda. Se contrasta el mismo programa con forma, envolvente,
ocupación, edificabilidad y exteriores simultáneos. Magaz es el único caso
de agrupación: M2-08 a M2-12 como configuración principal, y M2-09 a M2-12
como contraste auxiliar bajo el mismo programa. Las otras tres candidaturas son
individuales; no se extiende la investigación de agrupaciones a ellas.
Las condiciones pendientes no son cumplimiento ni incompatibilidad. La regla
de admisión previa está en la [SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md).

## Preselección y candidaturas conceptuales activas

El registro interno conserva las candidaturas activas y sus antecedentes. La
[preselección documental](../data/emplazamiento/preseleccion.json) delimita los
cuatro casos que se desarrollan en la memoria, priorizando parcelas
individuales y contornos definidos mediante GML o plano oficial acotado.
Magaz se conserva como único caso puntual de agrupación. Sus configuraciones
de tres, cuatro y cinco parcelas se distinguen en
[configuraciones-magaz.json](../data/emplazamiento/configuraciones-magaz.json).
La de tres parcelas es una base auxiliar, no la configuración principal actual.
Su anillo, su cota rectangular y su tabla de zonas quedan en
[encaje-magaz.json](../data/emplazamiento/encaje-magaz.json) y en las salidas
`encaje-magaz.*`. El rótulo «Producción y servicios: distribución pendiente»
pertenece a esa base y no cubre el escenario holgado vigente. Esas cotas no
se transfieren a las configuraciones de cuatro o cinco parcelas.
Esta preselección
no acredita compatibilidad industrial ni constituye una clasificación por los
quince criterios. La memoria presenta las cuatro candidaturas activas y su encaje,
sin narrar paso a paso la exploración interna.

| ID | Configuración | Superficie y base | Comprobación pendiente principal |
|---|---|---|---|
| ESP-CYL-01 | Magaz, M2-08 a M2-12; auxiliar M2-09 a M2-12 | 27.662 m² catastrales; auxiliar 23.565 m² | Programa holgado, crecimiento separado y régimen conjunto |
| ESP-ARA-01 | PLATEA LI-1.7, lote de estudio condicionado | 35.200,36 m² de ficha | Objeto de venta, autonomía/adquisición individual, precio y costes de división, maniobras |
| ESP-ARA-03 | PLAZA ALI-30 individual | 33.773 m² catastrales | Retranqueos específicos, maniobras y precio de lote |
| ESP-CYL-04 | Valcorba, parcela 2.6.B12 | 38.719 m² de Catastro; 38.718,75 m² GML; 38.792,92 m² de pliego | Disponibilidad y adquisición en propiedad, afecciones, servicios de parcela, maniobras y admisibilidad urbanística |

A Reigosa P-08 (ESP-GAL-03) se retiró por decisión autoral para priorizar el
margen de ampliación después de revisar el programa inicial. Esta retirada no
declara incompatibilidad, ni establece un umbral universal de superficie.
Valcorba se mantiene como concepto condicionado: el Catastro identifica la
parcela 8829101WM4282N y su GML propio concuerda con la identidad registral
publicada en el pliego de 2024, con una diferencia documental de 73,92 m².
El plan parcial la clasifica como Industrial Productivo Grado 2, categoría II,
con ocupación y edificabilidad de 0,45, techo documental de 17.456,81 m² y
retranqueos de 10 m a alineación y 5 m a laterales/testero. Estos parámetros
son preliminares y la aplicabilidad de afecciones viarias sigue pendiente.
El pliego de 2024 ofrecía derecho de superficie a 30 años con opción de compra
sujeta a obligaciones; no es una oferta actual de compra plena. Disponibilidad,
titularidad y vía de adquisición en propiedad siguen desconocidas. La tarifa de
agua municipal localizada es la publicada en 2023; la recepción municipal del
parque acredita servicios generales de electricidad y agua, no capacidades de
acometida de la parcela ni conexión específica a EDAR.
El esquema de Valcorba dibuja 144 plazas frente a un contraste de 109 para la
nave inicial y 135 para nave más ampliación, con la referencia de una plaza por
cada 100 m². Los otros tres esquemas reservan 32 plazas conceptuales de
2,5 × 5 m. El cálculo no acredita cumplimiento integral ni sustituye la
comprobación de la regla aplicable y su base de cómputo.

La evidencia de identificación, oferta y condiciones está en
[identificacion-inmuebles.json](../data/emplazamiento/identificacion-inmuebles.json).
La ficha oficial acotada de PLATEA LI-1.7 (`platea-li17.pdf`, cuaderno C1 del
almacén externo de fuentes) permite trabajar con su contorno propio y publica
ocupación del 70 %, techo de 35.200,36 m² y retranqueos de 7,5 m. La unidad
catastral mayor no sustituye ese contorno. La ficha no acredita oferta actual ni
precio de adquisición.
El antecedente de división urbanística y el estado de su gestión, junto con la
distinción entre ficha, inventario APL y Catastro, están en
[identidad-platea.json](../data/emplazamiento/identidad-platea.json).
La reconstrucción propia permite ilustrar la correspondencia de tres lados,
pero no acredita un lindero interior catastral ni una finca vendible independiente.
Se continúa con el concepto condicionado a aclarar qué se transmitiría y con
qué título o procedimiento. Precio individual, costes de eventual división o
regularización y su reparto entre las partes permanecen desconocidos.

Antes de valorar los quince criterios se desarrollan cuatro encajes
conceptuales comparables: ocupación y distribución general de funciones,
accesos y maniobras de tráiler convencional, EMS y dúo-tráiler, y posible
ampliación identificada. Se representan los supuestos y límites de cada
propuesta con el mismo programa, sin exigir distribución definitiva.
El encaje no añade un criterio ni modifica los pesos.

Los cuatro esquemas se reproducen desde
[`encajes-finalistas.json`](../data/emplazamiento/encajes-finalistas.json).
El script [calcular_encajes_finalistas.py](../scripts/calcular_encajes_finalistas.py)
genera las figuras y las áreas en `results/emplazamiento/encajes-finalistas.json`.
El cálculo contrasta la implantación inicial holgada y el crecimiento separado
en las cuatro candidaturas activas, con una comparación adicional de las configuraciones
de cuatro y cinco parcelas de Magaz. Las áreas de crecimiento se consultan en
su resultado geométrico, sin anticiparlas a partir de la cabida. No son máximos
ni capacidad industrial acreditada. Las siluetas de los esquemas no son el
barrido; el diagnóstico de las trazas hipotéticas está en el apartado de
accesos y no declara la maniobra comprobada. Tampoco presuponen compra o
agrupación legal.
Magaz, en su configuración principal de cinco parcelas, utiliza una nave de
149 × 80 m (11.920 m²). Su circulación particular eleva el programa neto a
9.692,98 m², frente a 9.679,12 m² de la plantilla común. Lleva una banda
conservadora de 10 m a todo el perímetro para los edificios, sin afirmar qué
bordes son viales públicos. Los dos accesos propuestos se separan en el frente
local y ≈ 0, con paso lateral de personal; no se hereda el acceso norte del
auxiliar.

No es necesario resolver A-01 a A-07 antes de dibujar: los encajes aportan
evidencia para esas comprobaciones. El modo académico compara las notas
documentadas conservando las condiciones pendientes; cualquier incompatibilidad
demostrada sigue siendo excluyente. No se trasladan rutas ni parámetros
de un lote a otro; los datos internos de las candidaturas no activas no se
incorporan a la matriz de candidaturas activas.
El cambio de configuración de Magaz obliga a recomputar su precio y contrastar
geometría, accesos, parámetros y suficiencia de servicios. Las notas de contexto
territorial se conservan con su alcance publicado; no acreditan acometidas de
los lotes añadidos. Rutas, umbrales y puntos de referencia se revisan cuando
la nueva identidad física pueda alterar su aplicación.

## Lectura urbanística preliminar

El contraste de cada candidatura está en
[infraestructuras-inmuebles.json](../data/emplazamiento/infraestructuras-inmuebles.json),
campo `lectura_tres_estados`. No hay incompatibilidad probada del mecanizado
en las cuatro. El AHP no compensa las condiciones que siguen inconclusas.

| Candidatura | Cumplimiento documental | Condición inconclusa | Qué reabre el caso |
|---|---|---|---|
| Magaz, M2-08 a M2-12 | Manzana M2 industrial de parcelas grandes; parámetros generales de la ficha | Régimen conjunto de las cinco subparcelas y retranqueo de cada lindero | Régimen que impida el uso o la agrupación, o retranqueos distintos de la banda de 10 m |
| PLATEA LI-1.7 | Zona L.I. con producción industrial principal; ocupación 0,70, techo 35.200,36 m² y retranqueo 7,5 m del lote dibujado | El objeto de estudio es la hipótesis académica del autor del 25-10-2026: la porción publicada de 35.200,36 m², entendida como media parcela. No se equipara a los 62.380 m² catastrales ni se da por formalizada la división. El objeto de adquisición sigue inconcluso | Título transmisible distinto del contorno de estudio, o uso no admitido en el lote |
| PLAZA ALI-30 | Ficha logística-industrial; producción industrial con componente logístico; ocupación 0,75 | Industrial vinculado y accesorio al logístico; altura y retranqueos no publicados en la ficha | Mecanizado autónomo incompatible con esa accesoriedad, o retranqueos distintos de la banda de estudio |
| Valcorba 2.6.B12 | IPG2, categoría II, ocupación y edificabilidad 0,45, techo 17.456,81 m², retranqueos 10 y 5 m | Compra plena desconocida; alineaciones y afección de carretera sin comprobar | Imposibilidad de adquirir en propiedad, uso principal no admitido, o afección que recorte el encaje |

El pliego de Valcorba de 2024 licitaba un derecho de superficie a 30 años con
opción de compra de 8 años. Ese canon y su base histórica no son una oferta
actual de pleno dominio. La línea de 25 m de la N-122/N-234 no está
comprobada sobre B12.

## Accesos preliminares

El autor sitúa los muelles en dos frentes del bloque de almacén: uno de
entrada y otro de salida. La fachada de producción no tiene muelles. El
diagnóstico ya mide el retroceso a esos frentes y lo deja como fallo. El
conjunto de 16,49 m llega en retroceso recto donde el fondo alcanza. El giro
de estudio de 15 m solo cabe en la playa oeste de Valcorba, y allí la cola
articulada queda a 14,117 m, con 14,782 m² de barrido fuera y articulación de
−27,544° a −72,057°. En Magaz de cinco parcelas los fondos son 12 m y 12 m,
con 12,256 m² y 12,248 m² fuera. En PLATEA el sur de 27,5 m contiene el
conjunto recto y el oeste de 15 m deja 12,266 m² fuera. En PLAZA el sur de
15 m deja 12,265 m² fuera y el oeste de 22 m contiene el recto. En Magaz de
cuatro parcelas los dos tramos del oeste miden 11 m y dejan 15,117 m² y
15,118 m² fuera. En los retrocesos rectos la cola del B-double y del dúo entra
8,76 m y 15,5 m en la nave. En el oeste de Valcorba los conjuntos largos quedan
entre 19,112 m y 25,521 m, con 37,12 m² y 54,307 m² fuera. El fondo de
referencia de 32 m falla en todos. El círculo de reserva de 14,5 m exige 29 m
de diámetro y solo ese fondo oeste lo cubre; el diagnóstico no coloca el
círculo. No hay polígono de espera ni de desenganche. El solape de 0 m² no
valida la simultaneidad. La emergencia no tiene itinerario y el acceso público
sigue sin modelo. La superficie de recepción sigue sin cifra. El fallo no es
operación autorizada ni barrido certificado.

## Servicios y redes publicadas

Los totales de potencia, agua, efluente y residuos siguen en null en
[produccion-preliminar.json](../data/emplazamiento/produccion-preliminar.json).
El autor decide el 25-10-2026 no fijar esas demandas mientras falten la
distribución de planta, las máquinas y el cálculo de producción. Esa
comprobación queda para después y no bloquea el emplazamiento.
El contraste por candidatura distingue la red publicada del parque de la
capacidad asignada a la parcela: Magaz publica electricidad, agua, ETAP y EDAR
de polígono; PLATEA anuncia electricidad, agua y tratamiento sin cifras de
LI-1.7; PLAZA publica la red del parque, incluidos 240 MW de capacidad total,
sin asignarlos a ALI-30; Valcorba tiene disponibilidad informada de
electricidad y agua de parque, y no tiene confirmada la aceptación individual
de efluentes. La reserva SUP-05-06 no está dimensionada con estos totales. Si
la demanda, cuando exista, supera esa capacidad no publicada o no hay
aceptación del efluente, se revisan la reserva y la candidatura.

## Precio y utilidad del suelo

Se muestra precio unitario y desembolso de la candidatura completa, sobre
oferta base sin IVA, obras ni bonificaciones condicionadas. Los importes
publicados se conservan con la superficie comercial de su fuente; la cabida
catastral sirve para geometría. No se calcula una oferta de parcela con el
precio medio de un polígono. Precio Suelo conserva su rúbrica unitaria y recibe el peso del AHP vigente;
el balance deberá explicar también el desembolso y la utilidad de la reserva,
sin añadir prioridades para favorecer una ubicación.

La referencia de Precio Suelo sigue la prioridad oferta individual, media industrial del polígono y muestra provincial industrial. Las medias requieren precios fechados desde 2023; se excluyen las referencias IAF de 2012 y el suelo urbano de usos mezclados. La muestra documentada en `data/emplazamiento/precios-industriales-muestra-provincial.json` suma bases públicas sin IVA y las divide por la superficie conjunta: Teruel 19,53 EUR/m² (cuatro lotes de dos municipios, 2024), Zaragoza 91,79 EUR/m² (dos lotes de dos municipios, 2023–2025) y Soria 13,81 EUR/m² (28 lotes de Los Rábanos, Navaleno y Vinuesa, 2024–2025; cociente 52.109.995/3.773.100). Son muestras limitadas de ofertas, sin media oficial del mercado provincial. La de Soria es la referencia sustituta de Valcorba: no es oferta de la parcela 2.6.B12 ni compra plena. El contraste de igual peso municipal, 18,58 EUR/m², no sustituye a la media ponderada. El canon de 1.552.000 EUR del pliego de 2024 queda fuera. Su producto por los 38.792,92 m² publicados de B12 es 535.766,05 EUR y sigue separado de la oferta real, pendiente también para LI-1.7 y ALI-30. No estima formalización, partición ni acometidas.

La tarifa 2026–2027 de Magaz suma 415.238,09 EUR y 23.566,59 m² comerciales
para M2-09 a M2-12; con M2-08, 486.227,44 EUR y 27.663,39 m² comerciales.
Se conservan los importes publicados de cada lote: la tarifa unitaria
redondeada de 17,33 EUR/m² no sustituye esos importes directos. El promedio
se deriva del desembolso y la cabida comercial conjunta. Las ofertas y
las limitaciones de los proxies se conservan en el registro interno de
[precios-suelo.json](../data/emplazamiento/precios-suelo.json).
Una mayor extensión no es automáticamente ineficiente. La ampliación exige
identificar una pieza utilizable, acceso y compatibilidad; no se equipara al
suelo libre restante.

## Estado de la decisión

El uso industrial requerido se comprueba expresamente en A-01, con el
planeamiento y la correspondencia de zona y parcela. Si no está permitido,
se descarta la candidatura; no se presupone una recalificación ni una
penalización compensable por adaptación. La falta de evidencia conserva el
estado inconcluso. El contraste y sus fuentes están en
`infraestructuras-inmuebles.json`, campo `contraste_uso_industrial`, y en la
tabla de calificación industrial de la memoria.

La elección está reabierta, sin emplazamiento definitivo. El estado se recoge
en [seleccion.json](../data/emplazamiento/seleccion.json). Se comparan las nuevas
configuraciones de Magaz y las tres parcelas individuales con el escenario
holgado inicial y el crecimiento paramétrico separado, junto con los quince
criterios, sus incertidumbres y el desembolso revisado. La sensibilidad no
genera una elección automática. La lectura urbanística, el diagnóstico de
maniobras y el contraste de redes dejan visibles las condiciones que siguen
abiertas: régimen conjunto, objeto de adquisición de LI-1.7, accesoriedad de
ALI-30, compra plena de Valcorba y emergencias. El objeto de estudio de
LI-1.7 es la hipótesis académica de la porción publicada de 35.200,36 m².
Los totales de servicios permanecen null y el stock de ciclo, el material en
curso, la cuarentena y la recepción siguen sin cifra; ninguna de esas ausencias
bloquea el cierre por sí sola. Los muelles quedan en dos frentes del almacén
y la fachada de producción no los tiene. La maniobra de esos frentes está
comprobada como insuficiente y no cierra la elección. Siguen abiertos la
espera, el desacople, la emergencia y el enlace con la calle.
Programa y distribución conservan carácter conceptual. La elección no está
registrada.
