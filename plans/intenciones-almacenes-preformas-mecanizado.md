# Intenciones para los almacenes, las preformas y el mecanizado en PlantaSim

Quiero poder seguir un bastidor desde que llega a la planta y entender por qué se guarda en ese
hueco. Al entrar en una máquina, quiero reconocer qué forma traía la pieza del proveedor, ver qué
material retira la herramienta y encontrar esa misma pieza, con el trabajo ya hecho, en el puesto
siguiente. Ahora las tres familias parecen mezcladas en las estanterías y muchas piezas parecen
terminadas antes del primer corte.

Primero quiero revisar la organización de los almacenes (sección 1) y después llevar las
preformas adoptadas y la retirada progresiva de material a los CAD de presentación y a la
animación en PlantaSim (sección 3). La definición geométrica de las preformas y su impacto en
planta, campañas, DWG y costes (sección 2) ya están resueltos e integrados en `main` (`#91`).
Las secciones 1 y 3 siguen abiertas.

## 1. Qué puede compartir estantería *(pendiente)*

En las jornadas normal y con avería, cada bastidor lleva una sola familia y se respetan los circuitos
de preformas y de terminado. La mezcla se da **entre bastidores vecinos**. Al guardar, la
[reconstrucción de la jornada](../scripts/simulacion/jornada_logistica.py) favorece los huecos
cercanos a las transferencias y los niveles bajos. Al retirar, busca por familia y estado y da
prioridad al bastidor disponible más antiguo. El [visor](../visor/logistica.mts) reproduce esas ubicaciones.

La [distribución de planta](../docs/distribucion-planta.md) comparte la capacidad de entrada entre
las tres preformas. Para terminado, el [dimensionamiento](../scripts/distribucion_planta/calcular_encaje_comercial.py)
cuenta [pares de filas por familia](../scripts/distribucion_planta/calcular_almacenamiento_preliminar.py),
pero la jornada no reserva esas filas. Además, los bastidores no aptos pueden ocupar huecos ordinarios
de terminado aunque no se elijan para pedidos. El bloqueo informático y la separación física de
calidad son dos comprobaciones distintas.

En [Brose, desde 02:53](https://www.youtube.com/watch?v=yt1_jnITr34&t=173s), se ven distintas cargas
en un almacén de gran altura y otro sistema para cajas pequeñas. En
[Ford Almussafes, desde 00:53](https://www.youtube.com/watch?v=xdD8JmKi9k0&t=53s), los árboles de
levas y los bloques usan equipos distintos junto a la línea. Los vídeos permiten comparar soportes
y accesos. La regla de asignación de cada hueco no se ve.

Quiero comparar la asignación actual con **filas preferentes por familia y reserva compartida
compatible**. En terminado también quiero comprobar qué pasa si se respetan las filas del cálculo.
Hay que distinguir los vacíos, las preformas retenidas y los no aptos, y comprobar que el soporte,
la carga admisible por nivel y la [separación de contactos entre aluminio y acero](../docs/intralogistica-automatizada.md)
permiten cada ubicación. Para decidir, comparar capacidad útil, faltas de sitio, recorridos y servicio
a línea y expedición. La jornada usa tiempos de ciclo por almacén e interfaz. Acercar un bastidor
en pantalla no demuestra un ahorro de tiempo.

## 2. Qué forma tiene la pieza que recibimos *(resuelto en `main`, `#91`)*

La [definición geométrica de las tres preformas](../docs/definicion-preformas.md) recoge qué trae
cada pieza y qué retira cada operación. Quedan adoptados los tres sólidos de entrada
(`preforma-culata`, `preforma-tapa-culata` y `preforma-ciguenal`, en `.step` y `.f3d` editables en
[data/cad/README.md](../data/cad/README.md)), junto con sus efectos en planta:

- **Culata:** guías macizas taladradas con broca plana; conducto longitudinal `CUL-6` y ramales
  entregados hechos y cerrados por el proveedor.
- **Tapa de culata:** inyección de aluminio con siete pasos cónicos (Ø8 mm en junta y Ø7,4 mm en
  brida), 1,5 mm de reserva en la junta y amarre comprobado con paredes conservadas a 1,5° bajo
  precarga y fuerzas de corte.
- **Cigüeñal:** forja contrastada frente a variación de equilibrado; se adopta `OP-15` (centrado
  por masas `Schenck 400 TBTZ`) antes de `OP-20` entre puntos (`Haas ST-30L` con plato compensador
  `SMW-Autoblok CSC-260`), se ajustan la plantilla (`CIG`), la flota AGV de acero, los planos DWG
  ([planta-maquinaria.dwg](../data/maquinaria-3d/planta-maquinaria.dwg) en A2 1:400 y
  [plano_planta_industrial.dwg](../data/cad/planos/plano_planta_industrial.dwg)), la valoración de
  `OP-15` en [costes-fabricacion.md](../docs/costes-fabricacion.md) y todas las campañas de
  simulación.

Quedan anotados como flecos de detalle (no bloquean la sección 1): confirmar la brida adaptadora
`A2-6`/`A8` del `CSC-260` (sin tarifa pública) y sustituir los brutos anteriores en los bancos,
amarres Lagun y la escena piloto `TAP-01` al abordar la sección 3.

## 3. Qué debe cambiar al mecanizar *(pendiente)*

Los [bastidores del visor](../visor/kit/exts/plantasim.simulador/plantasim/simulador/logistica.py)
cambian de modelo según el circuito y reutilizan la misma pieza por familia. En la vista **Pieza**,
el [exportador](../scripts/simulacion/exportar_piezas.py) agrupa caras de los sólidos finales y el
[visor](../visor/pieza.mts) colorea el avance. [TAP-01](../visor/tapa.mts) ya aproxima la retirada
de material en los orificios y la junta, pero todavía sobre la geometría anterior de la tapa.

Quiero usar los brutos de recepción ya adoptados en el camión, el almacén y la carga de la primera
máquina (incluyendo `OP-15` en cigüeñal y la sustitución en bancos, amarres Lagun y `TAP-01`).
Como primera prueba, seguir uno de los diez taladros de brida de `OP-110` desde la cara ya
refrentada. Debe verse cómo penetra la punta, cuándo atraviesa la cara opuesta y cómo queda
abierto el agujero al retirar la broca. Al retroceder y volver al mismo instante debe quedar
la misma geometría. Después, extenderlo al resto de operaciones, conservando el sobrematerial
entre desbaste y acabado. Dejar el verde como ayuda opcional y distinguir la piel de fundición
o forja de las superficies recién cortadas. Añadir viruta y refrigerante donde proceda.

Si cambia el suministro o la ruta, revisar masas, amarres, herramientas, tiempos, capacidad y
costes antes de adoptar el cambio. Si solo cambia la representación, comprobar que se conservan
los eventos del motor y que el visor sigue siendo fluido. Las comprobaciones son digitales.
Los vídeos orientan la revisión y no acreditan el suministro concreto del TFG.
