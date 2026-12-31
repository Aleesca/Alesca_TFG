# Maquinaria 3D

Cada modelo se guarda una vez, aunque se instale en varios puestos. Las
variantes de proceso comparten el original del fabricante. Las piezas y los
útiles permanecen en [CAD](../cad/README.md).

Cada conjunto se guarda solo en el formato de Fusion (`.f3d`), que conserva los
nombres, los colores y los componentes. Si otro programa necesita la geometría,
se exporta desde Fusion a STEP u otro formato en ese momento. La excepción es
`glb/`, con las mallas simplificadas que usa el
[simulador](../../visor/README.md#modelos-de-máquina). No sirven para medir.

| Fabricante y modelo | Operación y unidades | Archivos |
| --- | --- | --- |
| [Schenck 400 TBTZ](schenck-400-tbtz/README.md) | Centrado por masas de cigüeñales antes del torneado (`OP-15`, una unidad) | [Envolvente en Fusion](schenck-400-tbtz/fusion/schenck-400-tbtz.f3d) · [Vista](schenck-400-tbtz/fusion/conjunto.png) |
| [Haas ST-30L](haas-st-30l/README.md) | Torneado de cigüeñales: uno en servicio, uno de reserva y dos de acabado | [Conjunto en Fusion](haas-st-30l/fusion/haas-st-30l.f3d) · [CAD de Haas](haas-st-30l/original/haas-st30l-ly-35l-ly-2020-06.zip) · [Implantación en AutoCAD](haas-st-30l/autocad/implantacion-tornos.dwg) |
| [Lagun L2000](lagun-l2000/README.md) | Mecanizado de culatas (45) y de tapas de culata (5) | [Conjunto en Fusion](lagun-l2000/fusion/lagun-l2000.f3d) · [Cinco amarres](lagun-l2000/README.md#amarres) |
| [Bancos de trabajo](bancos/README.md) | Recepción (7), rebabado (10) y control final (15) de culatas y tapas; recepción y control final de cigüeñales (5) | Cuatro variantes sobre una base común, en Fusion |
| [MecWash MWX600](mecwash-mwx600/README.md) | Lavado de culatas (4) | [Conjunto en Fusion](mecwash-mwx600/fusion/mecwash-mwx600.f3d) |
| [Komatsu NTC GPM320](komatsu-gpm320/README.md) | Fresado de apoyos y muñequillas de cigüeñales (4) | [Conjunto en Fusion](komatsu-gpm320/fusion/komatsu-gpm320.f3d) |
| [Nabertherm W 2200/60 A](nabertherm-w2200/README.md) | Revenido de cigüeñales (3) | [Conjunto en Fusion](nabertherm-w2200/fusion/nabertherm-w2200.f3d) |
| [Inductoheat CrankPro](inductoheat-crankpro/README.md) | Temple por inducción de cigüeñales (2) | [Conjunto en Fusion](inductoheat-crankpro/fusion/inductoheat-crankpro.f3d) |
| [WIDMA Flex OH-900](widma-oh900/README.md) | Taladrado de galerías de aceite del cigüeñal (3); referencia geométrica, no la máquina elegida | [Conjunto en Fusion](widma-oh900/fusion/widma-oh900.f3d) |
| [JUNKER JUCRANK 3S](junker-jucrank-3s/README.md) | Rectificado de apoyos y muñequillas de cigüeñales (4) | [Conjunto en Fusion](junker-jucrank-3s/fusion/junker-jucrank-3s.f3d) |
| [NOYEN Compact 800](noyen-compact-800/README.md) | Lavado de tapas de culata (1) | [Conjunto en Fusion](noyen-compact-800/fusion/noyen-compact-800.f3d) |
| [CEMB ZBK200-TA](cemb-zbk200-ta/README.md) | Equilibrado de cigüeñales (2) | [Conjunto en Fusion](cemb-zbk200-ta/fusion/cemb-zbk200-ta.f3d) |
| [LPW PowerJet 1400 T2](lpw-powerjet-1400/README.md) | Lavado de cigüeñales (3) | [Conjunto en Fusion](lpw-powerjet-1400/fusion/lpw-powerjet-1400.f3d) |

## Piezas de presentación

Las [preformas adoptadas](../cad/README.md) son la referencia para nuevos montajes.
Al revisar contactos y holguras hay que distinguir tres casos.

- Los F3D de los bancos de recepción y de cigüeñales y de los amarres de base y tapa
  de la Lagun incorporan las preformas adoptadas en el sistema de referencia original.
  La sustitución conserva los contactos de presentación, incluidas las pequeñas penetraciones
  de las zapatas. Las imágenes y GLB de origen siguen siendo anteriores. PlantaSim monta
  la entrada desde STEP. El amarre de cierres muestra la preforma con el plano inferior
  terminado y el resto de las reservas.
- El Haas, la Komatsu, la WIDMA, la Inductoheat, la JUNKER, la CEMB, la LPW y
  la ZEISS muestran forjas de presentación. La cesta de revenido lleva una
  versión simplificada. En operaciones posteriores al torneado hace falta el
  estado de la pieza en esa operación para verificar el apoyo.
- Los conjuntos que muestran la pieza acabada mantienen esa referencia.
  Las nuevas entradas no cambian la geometría exterior de las máquinas.

## Equipos auxiliares

| Fabricante y modelo | Uso y unidades | Archivos |
| --- | --- | --- |
| [Vetter PRAKTIKUS PS de 250 kg](vetter-ps-250/README.md) | Cambio de fresa en las fresadoras de cigüeñales (2) | [Conjunto en Fusion](vetter-ps-250/fusion/vetter-ps-250.f3d) |
| [ZEISS CONTURA 7/10/6](zeiss-contura-7106/README.md) | Medición por coordenadas en el laboratorio; unidades sin fijar | [Conjunto en Fusion](zeiss-contura-7106/fusion/zeiss-contura-7106.f3d) |
| [Pall PCCL](pall-pccl/README.md) | Extracción de partículas de la pieza en el laboratorio; unidades sin fijar | [Conjunto en Fusion](pall-pccl/fusion/pall-pccl.f3d) |
| [KNOLL CA 100](knoll-ca-100/README.md) | Limpieza de fluidos de corte y rectificado; equipo de ejemplo, unidades sin fijar | [Conjunto en Fusion](knoll-ca-100/fusion/knoll-ca-100.f3d) |
| [PUDU MP2000](pudu-mp2000/README.md) | AGV de taller; flota en [intralogística](../../docs/intralogistica-automatizada.md) | [Conjunto en Fusion](pudu-mp2000/fusion/pudu-mp2000.f3d) |
| [Oceaneering MaxMover CB D 2000](maxmover-cb-d-2000/README.md) | Contrapesada autónoma que lleva la cesta al carro del horno; flota en [intralogística](../../docs/intralogistica-automatizada.md) | [Conjunto en Fusion](maxmover-cb-d-2000/fusion/maxmover-cb-d-2000.f3d) |
| [PUDU T300](pudu-t300/README.md) | Robot de célula, versión con elevación; flota en [intralogística](../../docs/intralogistica-automatizada.md) | [Conjunto en Fusion](pudu-t300/fusion/pudu-t300.f3d) |
| [Cesta de revenido](cesta-revenido/README.md) | Carga de 36 cigüeñales en el horno; propuesta propia sin validar, unidades sin fijar | [Conjunto en Fusion](cesta-revenido/fusion/cesta-revenido.f3d) |

La extracción de nieblas, los depósitos de fluidos y el transporte de virutas no se
han modelado porque el [inventario](../../docs/inventario-equipos-comerciales.md)
no elige equipo.

## Implantación en planta

El [plano de implantación](planta-maquinaria.dwg) coloca los 117 puestos base y
el torno de reserva. El modelo está en metros y con el norte de proyecto hacia
arriba; los rótulos, la leyenda y el cajetín están en la presentación `Planta`,
en A2 y a escala 1:400, con el cajetín de `Plantilla_TFG.dwt`. Los números de la
lámina remiten a su tabla de operaciones y equipos. El simulador toma del modelo la
[posición, el giro y el contorno](../../visor/implantacion.json) de cada máquina.
La capa `PILARES` recoge la
[retícula supuesta](../../docs/distribucion-planta.md#retícula-de-pilares).

Las zonas del DWG salen de
`data/distribucion-planta/resultados/encaje-comercial.json#/layouts/U-45/layout/elementos`
del [almacén](../../docs/almacen-datos.md). Cada equipo es un bloque con las
cajas de los componentes de su modelo de Fusion. El torno usa las medidas del
[estudio de accesos](haas-st-30l/README.md#estudio-de-accesos-en-autocad).

La capa `MEDIOS-DE-CARGA` lleva la huella de los
[pórticos, las plumas ligeras y los soportes de piezas](../../docs/distribucion-planta.md#pórticos-plumas-ligeras-y-soportes-de-piezas).
Si cambia `suelo_mm` en las [fichas](../../visor/maquinas.json), hay que volver a
dibujarla.

La posición, el giro y el frente de cada equipo dentro de su zona son
propuestas. Todos los equipos caben en su zona sin cruzarse, contando
periféricos y puertas dibujadas. Quedan fuera de esa comprobación la retirada
del transportador de viruta de los tornos y el giro de las plumas, que el plano
muestra invadiendo zonas contiguas. No acredita los accesos de mantenimiento.
