# Haas ST-30L · Torneado de cigüeñales

## Conjunto en Fusion

Es el torno de pistas y el de acabado de extremos (`OP-20` y `OP-100` en las
[rutas de fabricación](../../../docs/rutas-fabricacion.md)). Abrir
[haas-st-30l.f3d](fusion/haas-st-30l.f3d) para editarlo. La [vista general](fusion/conjunto.png) muestra la máquina con las
puertas abiertas y la [vista de detalle](fusion/presentacion.png) identifica
en amarillo la preforma del cigüeñal. Para ver la máquina vacía, ocultar el
componente `Preforma del cigüeñal · presentación sin amarre`.

El archivo conserva los cuerpos del STEP de la variante seleccionada,
incluidas superficies abiertas. Las dos puertas son componentes independientes
en posición de apertura. Para cerrarlas, desplazar la izquierda +673 mm y la
derecha −857 mm sobre X desde la posición guardada. No se han definido
uniones cinemáticas ni se ha comprobado el barrido completo. Para implantar
la máquina se emplean las cotas del plano de instalación, que difieren de
la envolvente de los cuerpos importados.

## Modelo de partida

El [paquete original](original/haas-st30l-ly-35l-ly-2020-06.zip) procede de
[Haas](https://pub-aem.haascnc.com/content/dam/haascnc/pdp_feed/3d/ST30L-LY-35L-LY_%202020-06.zip).
Contiene el STEP y el Parasolid de junio de 2020 y las instrucciones de configuración.
Las opciones del ST-30L, ST-35L y sus variantes con eje Y aparecen superpuestas.

Para reproducir el piloto en Fusion, abrir el STEP y conservar el eje Z
`Non-Y`, el eje X común, la torreta BOT y el plato de 254 mm `RETRACT`.
Retirar el eje Z de la versión LY, el eje Y, las torretas BMT65 y VDI y los
platos de 310 y 380 mm. Se mantienen el contrapunto, la base de luneta, la
sonda, el depósito y el transportador. Es una configuración de estudio.

En las coordenadas del STEP, X sigue el husillo, Y apunta hacia arriba y Z
hacia el operario. Separar las hojas del cerramiento y trasladarlas desde
la posición cerrada −673 mm y +857 mm en X. Para la vista de presentación,
insertar la [preforma](../../cad/estudio/preforma-ciguenal-reservas-axiales.step)
sin giro, con un desplazamiento de +879,7 mm en X. La pieza queda enfrentada
al plato y separada de las garras. Quedan por definir los tres amarres
del torneado de pistas, el apoyo y el cargador. El torneado de acabado necesita
sus propios útiles.

## Estudio de accesos en AutoCAD

El [dibujo de los cuatro tornos](autocad/implantacion-tornos.dwg) está en metros, a tamaño
real y con el norte de proyecto hacia arriba. Usa los bloques de
`data/distribucion-planta/resultados/encaje-comercial.json#/layouts/U-45/layout/elementos`
del [almacén](../../../docs/almacen-datos.md). Las posiciones dentro de cada
bloque son propuestas de estudio.

El [plano Haas de julio de 2020](https://haascnc.com/content/dam/haascnc/pdp_feed/mld/st-30l-ly-35l-ly_mld_2020-07.pdf)
da 5.389 mm de ancho en la página 1 y 5.366 mm en la 3. Se mantiene la cota
mayor del [inventario](../../../docs/inventario-equipos-comerciales.md).
La página 3 aporta el fondo de servicio y la distancia de retirada.

| Capa | Lectura |
| --- | --- |
| `PUESTOS` | Bloques del encaje y pasillo transversal. El puesto de reserva lleva un torno instalado. |
| `HAAS-OPERACION` | Rectángulo de funcionamiento de 5,389 × 2,500 m, sin las bandas del puesto. |
| `HAAS-FRENTE` | Referencia de acceso de 1,530 m. Posición esquemática. |
| `HAAS-SERVICIO` | Ampliación del fondo hasta 2,968 m. |
| `HAAS-RETIRADA` | Prolongación lateral de 2,845 m. Los 0,70 m de ancho de la marca solo sirven para localizarla. |

Con los dos tornos de pistas mirando al sur, la retirada hacia el este entra en la banda
de la plaza contigua y, para el torno de reserva, en la zona de fresado de cigüeñales.
Con los tornos de acabado mirando al este, la extracción hacia el norte entra en
el pasillo central. Revisar el giro y la maniobra antes de fijar la orientación.
El cruce de una marca con un bloque no demuestra una colisión entre sólidos
ni autoriza a ocupar un pasillo durante el mantenimiento.
