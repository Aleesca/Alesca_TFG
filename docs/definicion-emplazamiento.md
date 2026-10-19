# Definición del emplazamiento

Este documento conserva las hipótesis con las que se compararon las parcelas.
Las notas, los intervalos y la elección están en la memoria
([balance](../TFG_Memoria/sections/emplazamiento/balance_decision.tex))
y en
[balance-criterios.json](../results/emplazamiento/balance-criterios.json).
La geometría de la variante aceptada está en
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

## Parcelas comparadas

| ID | Propuesta | Referencia | Superficie de trabajo |
|---|---|---|---|
| ESP-CYL-01 | Magaz, agrupación A.2 (M2-10, M2-11 y M2-12) | 9590310UM7499S, 9590311UM7499S y 9590312UM7499S | 17.584 m² catastrales |
| ESP-CYL-02 | Ircio, 14.14 | 6832414WN0263S | 6.000 m² catastrales |
| ESP-ARA-01 | PLATEA, LI-1.7 | Lote comercial; la unidad catastral mayor no es el lote | 35.200,36 m² del lote |
| ESP-ARA-03 | PLAZA, ALI-30 | 6922921XM6162D | 33.773 m² catastrales |
| ESP-GAL-01 | PLISAN, LE-3.6 | 36050A07101428 | 8.744 m² catastrales |
| ESP-GAL-03 | A Reigosa, P-08 | 4747153NG3944N | 21.470 m² catastrales |

La agrupación A.2 es la configuración de Magaz. M2-12 sola, de 7.538 m², no
es la parcela de la elección. A Reigosa sustituye a la nave de Valladares y
no hereda sus prestaciones. El registro de identidades está en
[identificacion-inmuebles.json](../data/emplazamiento/identificacion-inmuebles.json).

El precio del suelo compara la oferta publicada del suelo, sin obras ni
edificación. En Aragón se usa el precio medio de polígono del censo del IAF.
Los importes están en
[precios-suelo.json](../data/emplazamiento/precios-suelo.json).
El calendario de los seis emplazamientos está en
[calendario-2025.json](../data/emplazamiento/calendario-2025.json).
