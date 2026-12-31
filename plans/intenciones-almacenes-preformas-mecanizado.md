# Intenciones para los almacenes, las preformas y el mecanizado en PlantaSim

Quiero poder seguir un bastidor desde que llega a la planta y entender por qué se guarda en ese
hueco. Al entrar en una máquina, quiero reconocer qué forma traía la pieza del proveedor, ver qué
material retira la herramienta y encontrar esa misma pieza, con el trabajo ya hecho, en el puesto
siguiente. Ahora las tres familias parecen mezcladas en las estanterías y muchas piezas parecen
terminadas antes del primer corte.

Primero quiero revisar la organización de los almacenes. Después, aclarar qué compramos y qué
fabricamos antes de cambiar los CAD y la animación. Las alternativas de este archivo siguen abiertas.

## 1. Qué puede compartir estantería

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

## 2. Qué forma tiene la pieza que recibimos

Antes de representar el primer corte, quiero resolver la
[definición geométrica de las tres preformas](intenciones-definicion-geometrica-preformas.md).
Ese trabajo determinará qué sólido de entrada usar en cada familia y qué detalles quedan por justificar.

El [estudio de costes](../docs/costes-fabricacion.md) parte de preformas compradas. El tocho de
acero que entra en la forja y el aluminio que se vierte en el molde pertenecen al proceso del
proveedor. Quiero distinguir la pieza recién conformada, la que se recibe tras las operaciones
del proveedor y la que se entrega tras el mecanizado. Los [STEP de entrada y entrega](../data/cad/README.md)
son nominales de estudio. Que uno contenga al otro no demuestra que el molde o la matriz puedan
producir todos sus detalles.

### Culata

En [Zhengheng, 00:38 y 01:28](https://www.youtube.com/watch?v=ohKjq87UOGo&t=38s), se colocan los
machos que dejan huecos al retirar la arena y se extrae la culata con metal de alimentación todavía
unido. [FATA, desde 01:54](https://www.youtube.com/watch?v=ElztG1-fxWE&t=114s), muestra el desarenado.
Queda por concretar el estado de recepción tras cortar las mazarotas y limpiar la pieza.

En la preforma `PF-CUL-J` y la entrega `CUL-E-02` coinciden los ejes y diámetros nominales de las
43 paredes cilíndricas de `CUL-5`. El recuento es de caras, no de agujeros independientes. En
`CUL-6` hay una superficie cilíndrica longitudinal de Ø6 mm y 539,4 mm de extensión axial en ambos
modelos. El sólido cierra los dos extremos sobre ese eje. La [ruta](../docs/rutas-fabricacion.md)
asigna a estos grupos limpieza y control. La geometría por sí sola no identifica la función del
conducto ni permite suponer que se taladra desde un extremo.

Quiero revisar primero esas zonas y los prenúcleos de las guías. Para cada hueco hay que aclarar
si lo forma un macho, si requiere preparación del proveedor o si falta una operación en planta.
En el conducto largo, comprobar las comunicaciones laterales, cómo se retiraría el macho y, si
se propone taladrar, por dónde entraría la herramienta y cómo quedaría cerrada la entrada.

### Tapa de culata

En [Task Tools, 00:00–00:26](https://www.youtube.com/watch?v=88QPq_LRCLg), la prensa separa el
canal de alimentación de una tapa que ya tiene su contorno. El encuadre no permite determinar cómo
se obtuvieron sus orificios. Nuestra [tapa de aluminio inyectado](../docs/definicion-tecnica-piezas.md)
llega con siete pasos cilíndricos de Ø7 mm que se amplían a Ø10 mm y con 1,5 mm de reserva en la
junta. Quiero justificar el perfil de entrada de esos pasos, la salida del molde y el material
que queda para mandrinar y planear después del recorte.

### Cigüeñal

En Riken se pasa del [tocho caliente, 05:34](https://www.youtube.com/watch?v=4NTKbSLObM8&t=334s),
a [piezas ya conformadas, 09:17](https://www.youtube.com/watch?v=4NTKbSLObM8&t=557s).
En [H. E. USA, 03:33](https://www.youtube.com/watch?v=-xujg0RkVZQ&t=213s), se aprecian la textura
de forja, los encuentros redondeados y la marca del recorte. Quiero contrastar radios, salidas de
matriz y reservas de apoyos, muñequillas y extremos con el [forjado de estudio](../docs/diseno-fabricacion-estudio.md).
Las galerías y los agujeros de brida parten de material macizo. Para las galerías manda la ruta
aprobada de cuatro taladros rectos de `OP-60`, distinta del STEP original.

## 3. Qué debe cambiar al mecanizar

Los [bastidores del visor](../visor/kit/exts/plantasim.simulador/plantasim/simulador/logistica.py)
cambian de modelo según el circuito y reutilizan la misma pieza por familia. En la vista **Pieza**,
el [exportador](../scripts/simulacion/exportar_piezas.py) agrupa caras de los sólidos finales y el
[visor](../visor/pieza.mts) colorea el avance. [TAP-01](../visor/tapa.mts) ya aproxima la retirada
de material en los orificios y la junta.

Quiero usar el bruto de recepción en el camión, el almacén y la carga de la primera máquina.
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
