# Intención: ronda competitiva de emplazamiento

Quiero una ronda más de búsqueda de suelo industrial en corredores donde una
parcela podría acercarse a Tarancón I-12. La nota que salga no es una
condición de entrada. La comparación vigente y sus condiciones están en
[Estado de la decisión](definicion-emplazamiento.md#estado-de-la-decisión).

## Situación de partida

El balance `data/emplazamiento/resultados/balance-criterios.json` da, con los
quince pesos directos, **76,32** a Tarancón I-12, **64,15** a Albacete Romica
18-19, **63,16** a Escúzar CITAI y **56,86** a Badajoz PLSE LI-8/LI-8a. La
ventaja de Tarancón se concentra en demanda local, acceso a distribuidores y
competencia. En precio del suelo, carga impositiva y logística no queda en el
tramo alto de la rúbrica.

Las cuatro candidaturas siguen activas y con la admisibilidad inconclusa.
`data/emplazamiento/seleccion.json` sigue en revisión. Esta intención no elige
emplazamiento.

## Qué buscar

Busco suelo industrial grande, capaz de alojar la misma nave y el mismo
programa `U-45-COM`, en estos corredores:

- Valladolid–Palencia
- Zaragoza
- Valencia–Sagunto
- Navarra y Vitoria
- entorno de Barcelona y Vigo

Ahí hay tejido de automoción en demanda local, distribuidores o competencia,
así que una parcela podría acercarse a Tarancón. Ese tejido solo orienta
dónde mirar. No se exige que la nota se acerque.

Una parcela entra en la matriz solo si acredita perímetro y pasa el filtro
físico del programa: uso industrial y encaje de la nave, los exteriores y los
recorridos. Las pistas ya retiradas en
[Antecedentes retirados del cribado](definicion-emplazamiento.md#antecedentes-retirados-del-cribado)
no vuelven a estar activas por pertenecer a uno de esos corredores. Solo
entraría una oferta nueva que cumpla ese filtro.

## Cómo cerrar la ronda

La ronda es una. Se mantienen las rúbricas y los pesos directos vigentes. No
se persigue una nota alta, no se fija un umbral de cercanía a Tarancón y no se
modifican los criterios para apretar el resultado. Exigir que la nueva parcela
quede cerca de Tarancón sesgaría la búsqueda.

Cada candidata que pase el filtro físico se puntúa con los quince criterios y
se incorpora al balance, caiga donde caiga la nota. Con ese resultado se ve
si la nueva permanece y si Badajoz sale. Badajoz no sale antes de tener la
nota, ni sale por una distancia calculada respecto de Tarancón.

Una incompatibilidad demostrada sigue siendo excluyente por sí misma, con la
regla ya fijada en
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md).
