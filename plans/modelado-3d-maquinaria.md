# Modelado 3D de las máquinas de fabricación

El objetivo es poder recorrer la planta U-45, acercarse a cualquier puesto y
entender cómo se carga, trabaja y mantiene la máquina. Para ello se propone
una biblioteca de conjuntos editables, con una versión ligera de cada conjunto
para la nave completa. El piloto es una célula de torneado. El trabajo no
cambia la selección de equipos.

## Qué podemos reconstruir

El [parque de partida](../docs/distribucion-planta.md#parque-de-partida-para-el-inventario-comercial)
fija las cantidades. Los 116 puestos base incluyen bancos manuales. Además,
`OP-20-RES` lleva torno instalado y equipado, aunque su espacio figure como
reserva en el plano. `OP-95` y las bandas `RES-*` se mostrarían como espacio
reservado, sin equipamiento ficticio.

Para cada puesto, cruzar el [inventario comercial](../docs/inventario-equipos-comerciales.md)
con las [rutas de fabricación](../docs/rutas-fabricacion.md). Identificar el
modelo de referencia, la variante, las opciones, el útil y el estado de la
pieza. Un equipo usado para estimar costes no determina la geometría.

Antes de dibujar cada familia, buscar por este orden el CAD del fabricante,
el plano de instalación y los planos de conjunto, la ficha técnica y las
fotografías de varias vistas. Registrar fuente, revisión y página junto a
las cotas que gobiernan el conjunto. Separar tres clases de detalle.

| Evidencia | Tratamiento en el modelo |
| --- | --- |
| Geometría documentada | Conservar el original disponible, contrastar variante y dimensiones y parametrizar las cotas de referencia. Usar esta geometría para comprobaciones dentro de su precisión. |
| Detalle visible sin cota | Reconstruir paneles, juntas, tiradores, rejillas, mandos, tornillería y acabados a partir de vistas calibradas. Marcar lo estimado y excluirlo de las conclusiones de holgura. |
| Mecanismo oculto o interfaz sin definir | Identificar la pieza o el subconjunto pendiente y el documento que falta. Si condiciona el montaje, representar su espacio de forma provisional y dejar abierta la comprobación. |

Un despiece completo de transmisiones, rodamientos, circuitos y cableado
interno requiere planos de detalle, listas de piezas o CAD suficiente del
fabricante. Se incorporaría por subconjuntos cuando exista esa información.
El catálogo por sí solo no permite afirmar que el interior sea una réplica.

## Piloto con el Haas ST-30L de OP-20

El [conjunto de Fusion y el DWG de accesos](../data/maquinaria-3d/haas-st-30l/README.md)
son la base para estudiar el amarre y la maniobra. Mantener los modelos de las
demás familias en la misma [biblioteca](../data/maquinaria-3d/README.md).

1. **Configurar el modelo del fabricante.** El [ZIP de Haas](https://pub-aem.haascnc.com/content/dam/haascnc/pdp_feed/3d/ST30L-LY-35L-LY_%202020-06.zip)
   incluye STEP y Parasolid de junio de 2020 con opciones superpuestas.
   Usar el STEP en Fusion y contrastar la configuración con el
   [plano de instalación](https://haascnc.com/content/dam/haascnc/pdp_feed/mld/st-30l-ly-35l-ly_mld_2020-07.pdf).
   El plano abarca varias máquinas. Separar ST-30L de las versiones con eje Y
   y elegir una sola configuración de torreta para cada estudio.
2. **Fijar las referencias en Fusion.** Definir el suelo, el frente, el origen
   de la chapa indicado en la página 2 y el eje del husillo. Contrastar los
   5.389 × 2.500 × 2.289 mm de funcionamiento de la página 1 con el desglose
   de la página 3, que rotula 5.366 mm de ancho. Conservar 5.389 mm para el
   encaje del proyecto mientras se aclara la diferencia. Distinguir las cotas
   de transporte, las de trabajo y las de servicio.
3. **Construir por subconjuntos.** Empezar por apoyos, bancada y cerramiento.
   Seguir con puertas, ventanas, consola, armario y evacuación de viruta.
   Añadir plato, garras, apoyo, torreta, portaherramientas y la
   [preforma de cigüeñal](../data/cad/estudio/preforma-ciguenal-reservas-axiales.step).
   Separar lo que se desplaza, cambia de amarre o se desmonta. Conservar el
   árbol de componentes para obtener vistas explosionadas y una lista de piezas.
4. **Ensayar el uso.** Representar máquina cerrada, carga con puertas abiertas,
   posiciones de trabajo y mantenimiento. Contrastar la apertura máxima de
   1.530 mm y la retirada del transportador indicada en la página 3. Revisar
   por separado los tres amarres, el apoyo de la pieza y el cargador. Si falta
   el diseño de las garras, dejar pendiente el volteo libre con el útil.
5. **Probar el flujo completo.** Superponer la huella y los barridos en
   `OP-20-1` y `OP-20-RES`. Preparar una vista cercana con puerta abierta y
   otra del conjunto en planta. Reutilizar la base en los dos `OP-100` con
   su amarre, extracción y acceso propios. Revisar el resultado y medir el
   trabajo de importación, reconstrucción y comprobación antes de estimar el
   resto por familias.

## Secuencia después del piloto

En cada familia se termina una unidad representativa y se comprueban sus
variantes antes de distribuir las copias.

| Orden | Familia y puestos | Qué resolver antes de repetir |
| --- | --- | --- |
| 1 | Lagun L2000 para 45 `CUL-01` y 5 `TAP-01` | Un cuerpo común y variantes de bruto, referencia A, cierres y tapa. La [ficha Lagun](https://www.lagunmachinery.com/en/l-2000/ficha-producto) aporta mesa, recorridos y dimensiones. Contrastar el indexador, puente y apoyo de culata, el barrido lateral y la cuna de 8° de tapa. |
| 2 | Cuatro Komatsu GPM320 de `OP-30/40/50` y dos plumas | Modelar primero una pareja con su pluma. Estudiar el cambio de fresa, la altura, el alcance a cada husillo y la invasión del pasillo. El centro de la carcasa no localiza los husillos. |
| 3 | Cuatro MecWash MWX600 de `CUL-03` y tres hornos Nabertherm W 2200/.. A de `OP-80` como referencias | Cámara, puerta, cuna o cesta, carro extraído y recorrido de carga. Revisar el giro y la entrada de la pieza con su soporte. |
| 4 | Tres equipos de taladrado `OP-60/110`, dos de inducción `OP-70`, cuatro rectificadoras `OP-90` y dos equilibradoras `OP-130` | Concretar la referencia de taladrado entre las alternativas, la célula de inducción y sus periféricos, la variante JUCRANK y la corrección radial de la CEMB. Mantener provisionales las interfaces abiertas. |
| 5 | Una lavadora `TAP-03` y tres `OP-120` | Resolver por separado el lavado por cestas de tapas y el lavado dirigido de galerías del cigüeñal. Faltan configuraciones comerciales cerradas. |
| 6 | Bancos de `REC-AL`, `CUL-02/04`, `TAP-02/04` y `OP-10/140` | Preparar una base modular y dotarla según la operación con apoyo, manipulación, instrumentos y extracción. |
| 7 | Auxiliares compartidos de producción y control | Completar metrología y limpieza de `SUP-03`, fluidos y virutas de `SUP-05-06` y las interfaces con bastidores y vehículos. Incorporar antes los periféricos que condicionen una máquina. |

## Herramientas, intercambio y cierre

- **Fusion** conserva el conjunto maestro en milímetros, los parámetros, las
  uniones y las posiciones. Reutilizar las [piezas del proyecto](../data/cad/README.md)
  en el estado que corresponda a cada operación. Guardar el diseño editable
  con sus referencias y exportar STEP para intercambio geométrico.
- **AutoCAD** permite cotejar las proyecciones con el
  [DWG de planta](../data/cad/planos/plano_planta_industrial.dwg) en metros,
  en un dibujo de trabajo vinculado al original. Separar por capas cuerpo,
  apertura, carga, mantenimiento y reservas. Comprobar la escala con una cota
  conocida y usar el norte de proyecto.
- **Blender** reúne las mallas por componentes, con materiales, cristales,
  rótulos, iluminación y cámaras. Probar en el piloto la conversión a malla
  conservando nombres, escala y pivotes. Usar instancias ligeras para la vista
  general y el conjunto detallado para primeros planos y secuencias de uso.
- **Implantación en AutoCAD.** Usar bloques para repetir equipos e identificar
  sus posiciones según
  `data/distribucion-planta/resultados/encaje-comercial.json#/layouts/U-45/layout/elementos`
  del [almacén](../docs/almacen-datos.md). Para bloques de varias unidades,
  definir y revisar la posición y el giro de cada máquina dentro del bloque.
  Las coordenadas de la zona no determinan por sí solas el frente de carga.

Por cada familia, entregar el conjunto editable, STEP, huella con espacios
de servicio, versión ligera, vistas de detalle y relación de fuentes y
pendientes. Reabrir los intercambios, contrastar cotas y orientación, comprobar
interferencias en los recorridos documentados y conciliar las instancias con
el parque. Indicar qué se pudo verificar y qué queda condicionado a nuevos
planos. El alcance es digital y no acredita la instalación física.
