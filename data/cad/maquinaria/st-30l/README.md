# Haas ST-30L · OP-20 y OP-100

## Estudio de accesos en AutoCAD

El [dibujo de los cuatro tornos](u45-tornos.dwg) está en metros, a tamaño
real y con el norte de proyecto hacia arriba. Usa los bloques de
`data/distribucion-planta/resultados/encaje-comercial.json#/layouts/U-45/layout/elementos`
del [almacén](../../../../docs/almacen-datos.md). Las posiciones dentro de cada
bloque son propuestas de estudio.

El [plano Haas de julio de 2020](https://haascnc.com/content/dam/haascnc/pdp_feed/mld/st-30l-ly-35l-ly_mld_2020-07.pdf)
da 5.389 mm de ancho en la página 1 y 5.366 mm en la 3. Se mantiene la cota
mayor del [inventario](../../../../docs/inventario-equipos-comerciales.md).
La página 3 aporta el fondo de servicio y la distancia de retirada.

| Capa | Lectura |
| --- | --- |
| `U45-PUESTOS` | Bloques del encaje y pasillo transversal. La reserva de OP-20 lleva un torno instalado. |
| `HAAS-OPERACION` | Rectángulo de funcionamiento de 5,389 × 2,500 m, sin las bandas del puesto. |
| `HAAS-FRENTE` | Referencia de acceso de 1,530 m. Posición esquemática. |
| `HAAS-SERVICIO` | Ampliación del fondo hasta 2,968 m. |
| `HAAS-RETIRADA` | Prolongación lateral de 2,845 m. Los 0,70 m de ancho de la marca solo sirven para localizarla. |

Con los dos OP-20 mirando al sur, la retirada hacia el este entra en la banda
de la plaza contigua y, para el torno de reserva, en el bloque de OP-30/40/50.
Con los OP-100 mirando al este, la extracción hacia el norte entra en
`TRUNK-CIG-M`. Revisar el giro y la maniobra antes de fijar la orientación.
El cruce de una marca con un bloque no demuestra una colisión entre sólidos
ni autoriza a ocupar un pasillo durante el mantenimiento.
