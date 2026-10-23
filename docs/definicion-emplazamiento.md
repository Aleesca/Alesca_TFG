# Definición del emplazamiento

Este documento define el programa común de la revisión preliminar.
El estado de admisibilidad y de la comparación está en la memoria
([balance](../TFG_Memoria/sections/emplazamiento/balance_decision.tex))
y en
[balance-criterios.json](../results/emplazamiento/balance-criterios.json).
La geometría conceptual de Magaz está en
[encaje-magaz.md](encaje-magaz.md).
Las hipótesis de estudio no son prestaciones verificadas.

## Alcance

La planta de esta comparación procesa y controla culata y cigüeñal, con sus
auxiliares: 300.000 piezas al año de cada familia. El montaje y el ensayo del
motor quedan fuera del dimensionado y de la comparación, conforme a la
[frontera de trabajo](frontera-de-trabajo.md).

Quedan excluidos el proyecto de nave y el estudio de costes de construcción,
edificación o adecuación y de plazos de obra. Se admiten parcelas sin nave
existente. El predimensionado usa rangos e hipótesis comunes; no exige
completar preformas, CAM ni ciclos detallados. Sirve para comprobar si el
programa cabe, sin añadir criterios de obra.

Los pesos son las prioridades de
[mis_valoraciones.md](../data/emplazamiento/mis_valoraciones.md).
Las unidades y las rúbricas de 0–100 están en
[criterios-usuario.json](../data/emplazamiento/criterios-usuario.json):
son convenciones de cálculo, no preferencias adicionales.

## Red hipotética

La red común usa suministro en Ourense y en el País Vasco, destino español en
Valladolid y sensibilidad europea en Steyr. El mismo escenario vale para todos
los inmuebles. HORSE localiza el nodo de Valladolid. El calendario, el volumen
y la política de agosto son hipótesis de la fábrica del caso. La proximidad a
esa planta no basta para elegir.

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

## Programa y encaje conceptual

El almacén de referencia ocupa 4.811,06 m² bajo las hipótesis de bastidores,
tres niveles y pasillo de 4,2 m. También es una hipótesis condicionada, no un
límite fijo de la necesidad real de almacenamiento. Las otras funciones se separan en producción
de cada familia, recepción/expedición/preformas/retornables, WIP/cuarentena y
circulación troncal, metrología, herramientas/mantenimiento, fluidos/virutas y
personal/oficinas. Sus reservas suman 2.640–4.290 m²: son hipótesis de concepto,
pendientes de relacionar con recursos y servicios, no mínimos acreditados.
Los datos necesarios para derivarlas están junto a cada bloque en
[envolvente-planta-preliminar.json](../data/emplazamiento/envolvente-planta-preliminar.json).
No se adoptan cantidades de máquinas por una cita genérica o por la superficie
de una parcela.

La nave de estudio suma 7.451,06–9.101,06 m². La diferencia de 1.650 m²
representa incertidumbre del programa inicial y no se cuenta como crecimiento.
Los encajes comunes cubren primero el extremo holgado de 9.101,06 m²;
las huellas de 9.200 o 9.350 m² responden a la geometría del dibujo, sin
convertirse en una demanda industrial acreditada. Solo después se identifican
piezas adicionales de crecimiento, manteniendo el programa inicial y los
exteriores. Se ensayan 1.000, 2.000 y 4.000 m² adicionales como parámetros
absolutos comunes, sin mínimo obligatorio, porcentaje universal ni respaldo
normativo. Los ensayos comparan los umbrales con la superficie conjunta de
las piezas ilustradas, sin verificar una distribución funcional de cada
incremento. La superficie comprobada de una pieza no demuestra capacidad
productiva ni crecimiento máximo. Se distingue conservar la implantación de
reorganizarla; el suelo libre no es por sí solo ampliación aprovechable.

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
de agrupación: M2-08 a M2-12 como configuración de memoria, y M2-09 a M2-12
como contraste auxiliar bajo el mismo programa. Las otras tres finalistas son
individuales; no se extiende la investigación de agrupaciones a ellas.
Las condiciones pendientes no son cumplimiento ni incompatibilidad. La regla
de admisión previa está en la [SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md).

## Preselección y cuatro finalistas

El registro interno conserva siete candidaturas exploradas. La
[preselección documental](../data/emplazamiento/preseleccion.json) delimita los
cuatro casos que se desarrollan en la memoria, priorizando parcelas
individuales y contornos trazables mediante GML o plano oficial acotado.
Magaz se conserva como único caso puntual de agrupación. Sus configuraciones
de tres, cuatro y cinco parcelas se distinguen en
[configuraciones-magaz.json](../data/emplazamiento/configuraciones-magaz.json).
La de tres parcelas es una base auxiliar, no la configuración principal actual.
Esta preselección
no acredita compatibilidad industrial ni constituye una clasificación por los
quince criterios. La memoria presenta las cuatro finalistas y su encaje,
sin narrar paso a paso la exploración interna de las siete.

| ID | Configuración | Superficie y base | Comprobación pendiente principal |
|---|---|---|---|
| ESP-CYL-01 | Magaz, M2-08 a M2-12; auxiliar M2-09 a M2-12 | 27.662 m² catastrales; auxiliar 23.565 m² | Programa holgado, crecimiento separado y régimen conjunto |
| ESP-ARA-01 | PLATEA LI-1.7, lote de estudio condicionado | 35.200,36 m² de ficha | Objeto de venta, autonomía/adquisición individual, precio y costes de división, maniobras |
| ESP-ARA-03 | PLAZA ALI-30 individual | 33.773 m² catastrales | Retranqueos específicos, maniobras y precio de lote |
| ESP-GAL-03 | A Reigosa P-08 individual | 21.470 m² catastrales | Programa y exteriores completos |

La evidencia de identificación, oferta y condiciones está en
[identificacion-inmuebles.json](../data/emplazamiento/identificacion-inmuebles.json).
La [ficha oficial acotada de PLATEA LI-1.7](../data/emplazamiento/fuentes/platea-li17.pdf)
permite trabajar con su contorno propio y publica ocupación del 70 %, techo de
35.200,36 m² y retranqueos de 7,5 m. La unidad catastral mayor no sustituye ese
contorno. La ficha no acredita oferta actual ni precio de adquisición.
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
La figura y las áreas calculadas están en
[`results/emplazamiento/encajes-finalistas.json`](../results/emplazamiento/encajes-finalistas.json).
El cálculo contrasta la implantación inicial holgada y el crecimiento separado
en las cuatro finalistas, con una comparación adicional de las configuraciones
de cuatro y cinco parcelas de Magaz. Las áreas de crecimiento se consultan en
su resultado geométrico, sin anticiparlas a partir de la cabida. No son máximos
ni capacidad industrial acreditada. Los esquemas no verifican el barrido de
los vehículos ni presuponen compra o agrupación legal.
Magaz utiliza una nave inicial de 110 × 85 m (9.350 m²) y una banda conservadora
de 10 m a todo el perímetro para los edificios, sin afirmar qué bordes son
viales públicos. Los dos accesos propuestos se separan en el frente local
y ≈ 0, con paso lateral de personal; no se hereda el acceso norte del auxiliar.

No es necesario resolver A-01 a A-07 antes de dibujar: los encajes aportan
evidencia para esas comprobaciones. El modo académico compara las notas
documentadas conservando las condiciones pendientes; cualquier incompatibilidad
demostrada sigue siendo excluyente. No se trasladan rutas ni parámetros
de un lote a otro; los datos internos de las otras tres candidaturas no se
incorporan a la matriz de finalistas.
El cambio de configuración de Magaz obliga a recomputar su precio y contrastar
geometría, accesos, parámetros y suficiencia de servicios. Las notas de contexto
territorial se conservan con su alcance publicado; no acreditan acometidas de
los lotes añadidos. Rutas, umbrales y puntos de referencia se revisan cuando
la nueva identidad física pueda alterar su aplicación.

## Precio y utilidad del suelo

Se muestra precio unitario y desembolso de la candidatura completa, sobre
oferta base sin IVA, obras ni bonificaciones condicionadas. Los importes
publicados se conservan con la superficie comercial de su fuente; la cabida
catastral sirve para geometría. No se calcula una oferta de parcela con el
precio medio de un polígono. Precio Suelo mantiene su peso y rúbrica unitaria;
el balance deberá explicar también el desembolso y la utilidad de la reserva,
sin añadir prioridades para favorecer una ubicación.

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

La elección está reabierta, sin emplazamiento definitivo. El estado se recoge
en [seleccion.json](../data/emplazamiento/seleccion.json). Se comparan las nuevas
configuraciones de Magaz y las tres parcelas individuales con el escenario
holgado inicial y el crecimiento paramétrico separado, junto con los quince
criterios, sus incertidumbres y el desembolso revisado. La sensibilidad no
genera una elección automática. El régimen conjunto, suministros, efluentes,
maniobras y recorridos de emergencia siguen pendientes de contraste; programa
y distribución conservan carácter conceptual.
