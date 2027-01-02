# Rutas de fabricación de culata, tapa y cigüeñal

Las rutas de culata y tapa desarrollan los bloques de la
[organización espacial](distribucion-planta.md). Son recorridos funcionales
candidatos, con escenarios de tiempos por operación.
El recuento nominal de puestos se consulta en la distribución; no selecciona
equipos. Las capacidades discretas de espera intermedia (`WIP-CUL-1`,
`WIP-TAP-1`, `WIP-CIG-1/2A/2B/3`, `ESP-CUL-*`) y las envolventes de puesto
comerciales ya están definidas a nivel de estudio en
`data/distribucion-planta/resultados/encaje-comercial.json` y en el
[criterio de modelado y evaluación](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales),
quedando pendientes la ingeniería física de contenedores/maniobras y las
envolventes definitivas de fabricante.
Cada bloque puede contener varias operaciones
y amarres; una flecha no representa un transportador elegido.

El documento reúne las rutas de [culata](#culata), [tapa de culata](#tapa-de-culata)
y [cigüeñal](#cigüeñal). La tapa se mecaniza como pieza independiente;
montarla sobre la culata queda fuera de esta fase. La ruta del cigüeñal sobre
[Ciguenal.step](../data/cad/Ciguenal.step) y la concesión de galerías `CIG-5`
aprobada por el usuario desarrollan abajo la secuencia `OP-10` a `OP-140`,
controles, tiempos y sensibilidad reproducibles.

Los enlaces remiten a datos, comprobaciones o fuentes que justifican lo escrito.
La decisión y su límite se explican aquí; consultar una referencia permite
comprobar su fundamento. Los códigos de herramienta son referencias comerciales
para identificar el producto, no nombres de operaciones.

Su desarrollo en fichas y la comprobación de los amarres siguen el
[contexto de fabricación](diseno-fabricacion-estudio.md#método-de-definición-y-comprobación).

## Base del caso

La [frontera de trabajo](criterio-modelado-evaluacion.md#alcance-del-estudio) mantiene el mecanizado y el
control de las piezas del caso con sus auxiliares. Montaje y ensayo del motor
quedan fuera de esta fase; la salida conserva una interfaz futura con ellos.

El marco vigente de la [definición del emplazamiento](definicion-emplazamiento.md#alcance)
y la [definición técnica de piezas](definicion-tecnica-piezas.md) registran las
decisiones del usuario sobre materiales, tratamientos y frontera de planta:

- **Culata:** cuerpo de AlSi7MgCu0.5 T5 fundido por gravedad y recibido en esa
  condición. Se mecanizan cuerpo y alojamientos; no se instalan asientos,
  guías, válvulas, levas, tapa ni colector. Fundición y condición térmica de
  entrada pertenecen al proveedor.
- **Cigüeñal:** la pieza de referencia es [Ciguenal.step](../data/cad/Ciguenal.step)
  en acero forjado 42CrMo4 +QT; la ruta nominal `OP-10` a `OP-140` parte de la
  [preforma nominal adoptada](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal)
  e incorpora la concesión de cuatro taladros rectos pasantes `Ø5 mm` en `CIG-5`
  y corrección radial de equilibrado en los arcos `Ø160 mm` de contrapesos (`OP-130`).

Los identificadores CUL remiten a los bloques de
producción preliminar (`data/emplazamiento/produccion-preliminar.json`).
Ese archivo registra una línea final dedicada de lavado individual para
culata. No se transfieren aquí sus referencias
de máquinas como equipos seleccionados ni sus hipótesis como capacidad probada.

**Estado de las secuencias:** se conservan las funciones aceptadas. El orden
de estudio de superficies, transferencias de amarre y controles de parada
toma los alojamientos y las cajas de CUL-E-02. CUL-E-01, revisión geométrica
2, se conserva como copia histórica de entrega. El [diseño de estudio](diseno-fabricacion-estudio.md)
recoge PF-CUL-J como preforma nominal, los contactos de útil, las cargas y los
límites numéricos de control, con sus comprobaciones. La cualificación industrial y
la conformidad de piezas físicas no se deducen de esos cálculos.
El desglose siguiente relaciona cada operación candidata con las zonas de
[PF-CUL-01](diseno-fabricacion-estudio.md#antecedentes-geométricos)
o con una función de la ruta. Las tablas de secuencia concretan la precedencia
dentro de CUL-01. Las superficies de amarre se concretan en
contactos de estudio; no son útiles comerciales seleccionados. Las columnas
de datos pendientes incluyen definición aún incompleta y comprobaciones de cada función:
los objetivos del estudio están en su documento dueño. Una operación
situada y calculada no acredita una pieza fabricada conforme.

CUL-5 y CUL-6 siguen fuera del mecanizado de entrega salvo justificación de
otra función; les corresponden limpieza y control. CUL-01.3 consume PF-CUL-J
y el plato funcional Ø63, sin el recorrido de extremo incompatible anterior.

Las mediciones CAD (`data/fabricacion/mediciones-cad-operaciones-fusion.json`)
y el estado intermedio de culata (`data/fabricacion/cierre-geometria-proceso.json#/intencion_2`)
respaldan referencias y accesos. Para el montaje invertido hay que retirar
la reserva local que invade cada zapata antes de usarla. Los índices de cara
pertenecen a la revisión medida, no identifican caras de otra importación.

Las consultas de corte (`data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json`),
los comparadores preliminares fechados de máquinas (`data/emplazamiento/fuentes/maquinas-candidatas-mecanizado.json`, `2026-11-02`, superados por el [inventario de equipos comerciales](inventario-equipos-comerciales.md) donde `Haas VF-4SS` quedó retirada por envolvente)
y la estimación inicial de planeado (`data/fabricacion/fuerzas-planeado-preliminares.json`)
conservan sus entradas y límites. Catálogo no significa propiedad medida,
equipo elegido ni fuerza completa del caso. Las operaciones y tiempos de la
tapa están en su apartado; los subtotales preliminares (`data/fabricacion/subtotales-tiempos-preliminares.json`)
son antecedentes y no se suman a la ruta vigente. El cálculo de esos subtotales y
de la estimación de planeado se conserva en el historial Git.

## Culata

La reserva y recepción de PF-CUL-J se definen en el
[suministro nominal](diseno-fabricacion-estudio.md#definición-lateral-adoptada-para-la-culata);
las huellas de junta pertenecen a la [definición de piezas](definicion-tecnica-piezas.md#interfaces-laterales-del-estudio).
CUL-01.3 usa un único plato funcional Ø63 para ambas huellas y los apoyos B.

**Secuencia de CUL-01.3.** En CUL-A, sobre el plano inferior A terminado,
localizar mediante el extremo y el costado −Y, con la sujeción por encima del
barrido. Los dos laterales se mecanizan sin soltar la pieza; el primero se
controla antes de cortar el segundo. Las dos huellas B existentes quedan terminadas por el mismo plato;
no requieren cepillado, electroerosión ni una segunda herramienta lateral.

Se concreta un centro vertical con indexador A paralelo a X de la culata:
A=0 para cierres y distribución, A=+90°/−90° para los laterales. El recorrido
se expresa en coordenadas de pieza: entrar en Y desde X=−70, Z=37,2 mm,
cortar hacia X=−533,5 y retirar en Y. La reserva nominal es 2,0 mm;
2,4 mm es el máximo presupuestado al sumar la variación de suministro de
0,4 mm, no el espesor medido en el sólido. Se hacen dos capas por lado,
de hasta 1,2 mm. Antes del indexado, retirar el frente a 300 mm del eje.
El [montaje de estudio en Fusion](../data/cad/estudio/cul-01-3-indexado.f3d)
apoya la caja de 700 × 360 mm y Z = −60…100 mm sobre la superficie del
puente en el eje A (Y = 0, Z = −60 mm de pieza). Para una altura de centro
de 292,10 mm, la cota sobre mesa es 292,10 + Y sen A + (Z + 60) cos A. El
barrido de la caja libra la mesa y el frente retirado.

El modelo muestra la salida de corte en X = −533,5 mm sobre CUL-E-02.
Para ver la otra posición, ocultar los 21 cuerpos A+90 y mostrar los
21 A−90. El plano transparente de 700 × 304,8 mm representa la cara
de montaje. Los tres apoyos Ø12 × 20 mm conservan las coordenadas de
CUL-A. Los tres cilindros transparentes «Limite base» representan el espacio
disponible entre el plano del puente y los apoyos, de Z = −60 a −20 mm.
Los topes no están modelados.

Para bases circulares coaxiales e iguales, el ancho de placa limita su
diámetro. Con el diámetro máximo se agota el margen lateral, así que ese
límite no reserva espacio para el anclaje ni fija el diámetro de fabricación.
En Fusion, a ±90°, las envolventes de base quedan separadas entre sí y de
CUL-E-02. En la pasada recta, el plato, el cuello y el porta quedan por encima
de Z = −20 mm en coordenadas de pieza, y el husillo empieza en |Y| = 260 mm,
fuera de los 152,4 mm que alcanzan las bases. Holguras en
`results/costes/costes-maquinaria-cnc-v300000.json#/complementos_4_2a/cribado_geometrico_cul_01_3/montaje_indexado/limite_bases_coaxiales`.

Los apoyos están en Y = ±80 mm. PF-CUL-J ocupa Y = −125…145 mm y queda dentro
de la placa. Solo la caja conceptual vuela por cada lado y ningún apoyo queda
bajo ese voladizo. Los apoyos y las bridas permanecen dentro de la caja. Para
alojarlos no hace falta subplaca ni se consume margen de la VF-6/40. La
fijación y la resistencia de las bases quedan fuera del diseño geométrico de
estudio.

**Marco superior durante las pasadas laterales.** Sobre los cierres acabados en
Z = 80,559 mm se coloca un marco desmontable de una pieza. Lleva las tres bridas
verticales sobre los apoyos A, los topes del costado −Y y las palancas que empujan
desde +Y. Se fija a dos placas en los extremos del puente, que quedan por debajo del
corte de cierres y no hay que quitar (el modelo 3D y el cálculo resistente usan
`4 × M10` clase `10.9` como referencia; sostener la descarga inversa en `45 s` exige
amarres rápidos de alta capacidad detallados más abajo). Sus medidas están en
`estudio-fabricacion.json#/culata_util/marco_superior` y su cálculo en
[amarres de estudio](diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio).

En el [modelo de Fusion](../data/maquinaria-3d/lagun-l2000/README.md#amarres), los
barridos del plato, el cuello, el porta y el husillo libran todo el amarre a `+90°` y
`−90°` en pasada recta, entrada, retirada y giro completo `0° → +90° → −90° → 0°`, con
holgura mínima aceptada de `4,0 mm` tras elevar los topes y palancas superiores a
`Z = 73 mm` y rebajar `2 mm` los montantes abatidos (`estudio-fabricacion.json#/culata_util/marco_superior`).

Durante el planeado de cierres no puede estar el marco: queda por encima del corte. La
culata se sujeta entonces con [bridas bajas sobre el ala inferior y topes y empujes en
montantes](diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio). Terminados
los cierres, se coloca y se cierra el marco, se sueltan las sujeciones bajas y se abaten
por debajo del barrido antes de girar a los laterales. Al terminar la pieza se hace el
paso contrario, dentro de la descarga ya prevista.

El relevo ocupa el centro y a una persona `90 s` por pieza. El desglose elemental por
pasos (`estudio-fabricacion.json#/culata_util/relevo_bridas`, sin cronometraje de taller:
puertas y soplado `6 s`, aproximación del marco con pluma sobre pasadores `18 s`,
fijación de las cuatro esquinas `3 s` por hipótesis rápida o `20 s` con `4 × M10` según
base DFMA, acoplamiento hidráulico cara plana `5 s`, presurización y confirmación `5 s`
según [Roemheld](https://ws.roemheld.de/en/products/threaded-body-cylinders~psZoNbLE37wE),
despresurización y abatimiento de los siete elementos con bulón rápido `24 s` y
despeje/cierre `8 s`, con el giro ya imputado en `indexado_A = 40 s`) y el límite estático
de los `19` centros `CUL-A` se calculan en
`estudio-fabricacion-calculos.json#/util_culata/relevo_bridas`. La descomposición separada
en carga (`45 s`, al límite sin cronometraje de taller) y descarga inversa (`45 s`) muestra que los `4 × M10` del modelo actual
caben en el relevo intermedio de `90 s`, pero superan el presupuesto de descarga inversa;
sostener `45 + 45 s` sin ampliar recursos exige amarres rápidos de alta capacidad
(`≥ 10 kN/esquina`, p. ej. punto cero o tracción hidráulica en el alcance de utillaje y maquinaria especial,
descartando cierres ligeros de cuarto de vuelta), pendientes de oferta, cronometraje de
taller y actualización del modelo 3D. La limitación abierta de distorsión de precarga en
acabado de `CUL-01.1` y `CUL-01.2` ([rigidez en posiciones reales](diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio))
no añade por ahora ningún escalón de presión a los tiempos de ruta y queda sujeta a FEM 3D y
prueba de corte.

La masa del marco superior en Fusion (`estudio-fabricacion.json#/culata_util/propiedades_cad_fusion`)
supera las condiciones habituales de manipulación repetida dentro de una cabina CNC. Como
decisión preventiva y presupuestaria conforme al principio de evitar la manipulación manual
mediante medios mecánicos ([RD 487/1997, art. 3.1](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8670#a3);
nota: la [Guía Técnica del INSST de 2024](https://www.insst.es/noticias-insst/guia-tecnica-para-la-evaluacion-y-prevencion-de-los-riesgos-relativos-a-la-manipulacion-manual-de-cargas-2024)
retiró el método cuantitativo simplificado de la edición de 2003 y remite a `UNE-EN 1005-2` e
`ISO 11228-1`), se presupuesta **una pluma giratoria ligera de columna dedicada (`125 kg`,
`2,9–3,0 m`, `270°`) por cada uno de los `19` centros `CUL-01-A`** (base `Ø530 mm` prevista
en la plaza existente de `64 m²`, incluida en la inversión base en
[costes](costes-fabricacion.md#complementos-de-la-maquinaria-cnc-nivel-3)). La evaluación
ergonómica detallada, la comprobación geométrica de alcance en cabina y la alternativa de brazo
articulado neumático de gravedad cero quedan pendientes de oferta industrial. El acceso de
`CUL-01.4` a `A = 0°` queda comprobado en el [cierre de compatibilidad](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación).

**Extremos del puente.** En Fusion se midieron las proyecciones en X respecto de
los planos extremos del puente, X = −650 y +50 mm. Bridas, bases límite y
husillo Ø120 quedaban dentro de ellos durante la pasada completa
(`results/costes/costes-maquinaria-cnc-v300000.json#/complementos_4_2a/cribado_geometrico_cul_01_3/montaje_indexado/margenes_axiales_x_mm`). El giro alrededor de X conserva
las proyecciones del montaje.

**Divisor a la derecha.** Se usa la orientación del [Stallion 12-48](https://www.trunniontable.com/_files/ugd/d314d4_77c3c39e2e4346f59244d3d5f833bd13.pdf).
La placa de unión de 2 pulgadas entre el extremo X = 50 mm y el plato
sitúa su cara en X = 100,8 mm. En las vistas superior y lateral de la
[HRT450, revisión A de 2016, p. 1](https://www.haas.co.uk/wp-content/uploads/2019/10/HRT450_Dimensions.pdf#page=1)
la carcasa queda detrás de esa cara. Se toma la profundidad total de
286 mm y la altura de 568 mm. Para cubrir cualquier posición transversal
del eje dentro de los 725 mm de ancho, se reservan 725 mm a cada lado.
La caja de comprobación ocupa X = 100,8…386,8 mm, Y = ±725 mm y
Z = 0…568 mm sobre mesa. En Fusion se puede mostrar «HRT450 | Limite
conservador de carcasa y plato» junto al plano frontal Ø450 mm.

En las dos posiciones, la caja del divisor libraba las bridas, CUL-E-02 y el
husillo en X = −70 mm, que es el elemento más próximo de la herramienta
(`results/costes/costes-maquinaria-cnc-v300000.json#/complementos_4_2a/cribado_geometrico_cul_01_3/montaje_indexado/divisor_derecho`). La separación axial se conserva
durante la retirada en Y y el indexado con la herramienta aparcada dentro del
intervalo de X. El resultado depende de esa revisión y orientación, sin
accesorios salientes ni comprobación de la tornillería.

**Apoyo exterior a la izquierda.** En el alzado del Stallion el apoyo y la placa
de extremo quedan fuera del vano. En Fusion se ocupó todo el paso a la izquierda
de X = −650 mm en la zona del montaje. A ±90° quedaba holgura hasta el marco superior,
las placas de extremo, las bases límite, CUL-E-02 y husillo. La menor es la reserva axial si se
conserva la disposición del alzado. La cota de 2,5 pulgadas corresponde al
soporte y no se suma a esa reserva. Si el apoyo adaptado a 292,10 mm de altura o
sus anclajes invaden esa reserva, la separación por X deja de bastar para
descartar el choque.

En Fusion 2706.1.17 se reimportaron PF-CUL-J y CUL-E-02. En la pieza terminada,
las sondas Ø12 tocaban cada punto y las zapatas exteriores no invadían el
sólido. En cada lateral se barrió el plato, el cuello, el porta y el husillo de
`interfaces-laterales-culata.json#/fresado` entre los dos extremos de X. Para
cada cilindro se unieron las dos posiciones extremas y el prisma tangente entre
centros. Ningún barrido intersectó el volumen final. Esta prueba se limita a las
pasadas rectas y a la herramienta funcional, sin simular el arranque de material
ni el movimiento de los órganos de la máquina.

**Tiempo nominal.** Se eligen 3.000 rpm y fz=0,10 mm con cinco filos:
vf=1.500 mm/min. Las cuatro pasadas de 463,5 mm suman **74,16 s de corte**.
Son condiciones de estudio, no recomendaciones transferidas de la 245 ni
datos medidos. Se asignan 40 s a aproximaciones y retornos, 40 s al indexado
0→+90→−90→0, 12 s al cambio de herramienta, 60 s al palpado/control y 90 s al
relevo de la sujeción.
Sin duplicar la manipulación compartida con CUL-01.2, CUL-01.3 ocupa
**316,16 s/pieza**. La preparación de lote se conserva separada.
Los factores 0,8–1,5 son sensibilidad de tiempo, no confianza estadística.

El objetivo de inspección conserva planitud 0,05 mm, posición ±0,10 mm y
Ra≤1,6 µm. El control incluye las huellas y la relación con A antes de
transferir. Son requisitos nominales de entrega; cualificar el proceso y
medir piezas reales pertenece a la implantación industrial.

**Alcance del cierre.** Se adopta una definición nominal para alimentar la
simulación de eventos discretos y el dimensionamiento. Se conservan las
operaciones, herramientas, secuencias y controles ya definidos de inferior,
cierres, distribución, guías/cajas, desbarbado, lavado y control final;
CUL-01.3 sustituye el escenario incompatible. No se ejecutan ni se exigen
para este cierre análisis de cargas o rigidez, diseño constructivo del
útil, homologación de fundición ni cualificación industrial. Los resultados
mecánicos anteriores conservan su propio alcance y no son una lista de
tareas que reabrir.

Los ensayos anteriores de
cilindros (`data/fabricacion/comprobacion-desahogo-lateral-culata.json`),
disco fino (`data/fabricacion/acceso-junta-lateral-culata.json`) y
cepillado (`data/fabricacion/cepillado-junta-lateral-culata.json`)
conservan las configuraciones y sus límites. No se usan para dimensionar: los
sustituyen la interfaz funcional y el recorrido descritos arriba.

```mermaid
flowchart TD
    R[Recepción: identificación y comprobación de preforma] --> A{¿Entrada liberada?}
    A -- Sí --> S[Almacén de preformas de culata]
    A -- No o pendiente --> Q[Retención de recepción]
    Q -. Solo tras aceptación .-> S
    S --> C[CUL-01: referencias, amarres y mecanizado del cuerpo]
    C --> D[CUL-02: desbarbado, integrado o dedicado]
    D --> W[Espera candidata antes del lavado]
    W --> L[CUL-03: lavado individual, aclarado y secado]
    L --> K[CUL-04: control de liberación e identificación]
    K --> B{¿Conforme y liberada?}
    B -- Sí --> P[Protección y bastidor en CUL-04]
    P --> E[Almacén de terminado y expedición]
    B -- No o pendiente --> N[Retención de calidad junto a detección]
    N --> J[Decisión de calidad: aceptar, recuperar o rechazar]
    J -. Recuperación no adoptada .-> U[Sin ruta de reparación]
    J -. Aceptación documentada sin recuperación .-> B
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

Los controles intermedios de `CUL-01` retienen la pieza no conforme o
pendiente junto a la detección, antes del lavado y fuera del flujo de cunas
conformes de `ESP-CUL-*`. El diagrama no impone esperar al final para
detectar una desviación. No hay arco de retorno a un mecanizado anterior
ni tasa de recuperación.

### Secuencia de CUL-01 y transferencia de referencias

La secuencia nominal de culata conserva las precedencias, los amarres conceptuales y los controles que detienen el avance (`data/fabricacion/tiempos-ruta-estudio.json#/operaciones` y `results/fabricacion/recuento-puestos.json#/preparaciones_culata_hipotesis`). Los valores de tiempo son escenarios nominales sin colas. El [diseño](diseno-fabricacion-estudio.md#objetivos-de-aceptación-y-controles) es dueño de los requisitos de entrega. No instalar guías/asientos ni mecanizar sus conjugados externos en esta planta; `CUL-5`/`CUL-6` no reciben operaciones por inferencia de su forma, ni los cierres y caras parciales heredan el `Ra` de otra zona.

- **`CUL-R` (Recepción, `MAN-CUL`, `120 s` proceso / `210 s` residencia):** sin amarre de corte; identifica y libera la preforma (durómetro y control documental/lote) antes de abastecer. La aceptación del lote (documental y muestreo) ocurre al descargar y permite guardarlo en `ALM-ENT`; la comprobación unitaria (durómetro e identidad) se hace después, al abastecer la línea y a su ritmo ([efecto del abastecimiento](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)).
- **`1 · CUL-01.1` (Plano inferior `CUL-1`, `CUL-BRUTO`, `178,7 s` / `410,7 s`):** sujeción sobre zonas exteriores de fundición en bruto (superior y laterales) dejando libre el plano inferior; fresado con `CoroMill Dura Ø25 H10F` (`Weldon Ø25`) y transferencia al plano inferior obtenido como datum `A`. **Parada:** continuidad de apoyos, planitud `0,05 mm` (`0,02/100 mm`) y `Ra ≤ 0,8 µm` antes de invertir.
- **`2 · CUL-01.2` (Cierres superiores `CUL-1`, `CUL-A`, `28,7 s` / `260,7 s`):** apoyo sobre plano inferior terminado `A`, tope longitudinal y orientación lateral, con bridas bajas sobre el ala inferior; planeado (`CoroMill 245 Ø125` y `Ø76`, con una pasada más de la `Ø76` por las siete islas centrales) dejando terminadas las huellas `Ø12 mm` para el apoyo posterior. El avance del desbaste `Ø125` se reduce al par continuo de `61 Nm` del husillo de serie de la VF-6/40 (la [ficha](https://www.haas.co.uk/machines/vf-6-40/) da `122 Nm` a `2.000 rpm` y la [curva](https://haascnc.com/content/dam/haascnc/productivity/spindles/torque-chart-jpg/torque-chart-machine-pdp-binder-/VF-40T%20Series%20Binder.pdf#page=1) está al `200 %` de carga). **Parada:** planitud `0,03 mm`, perfil respecto de `A` `0,05 mm` y repetibilidad de amarre.
- **`3 · CUL-01.3` (Huellas escape/admisión y referencias `B`, `CUL-A`, `74,2 s` / `316,2 s`):** mismo apoyo sobre `A`, con topes en el costado −Y y en el extremo, tras relevar la sujeción baja por el marco superior; plato funcional `Ø63` con indexador `A = +90°/−90°` en dos capas por lado, terminando ambos discos de referencia `B` (el primer lateral controlado antes del segundo). **Parada:** planitud `0,05 mm`, posición `±0,10 mm` y `Ra ≤ 1,6 µm` antes de transferir.
- **`4 · CUL-01.4` (Catorce caras parciales `CUL-4`, `CUL-A`, `395,8 s` / `587,8 s`):** en el mismo amarre `CUL-A`, interpolación con fresa esférica funcional `Ø5`; después invertir sobre las zonas de cierre superior terminadas y transferir la referencia. **Parada:** perfil total `0,03 mm`; no aceptar un alojamiento cerrado desde superficies parciales sin sus cierres.
- **`5 · CUL-01.5G` y `5 · CUL-01.5C` (Ocho guías antes de sus cajas, `CUL-CIERRES`, `125,8 s` / `571,8 s` y `117,4 s` / `473,4 s`):** apoyo en cierres superiores terminados con localización lateral/longitudinal en caras ya usadas, acceso inferior y reorientación para cada familia a `8°`, manteniendo la localización entre guía (`broca Ø5,8` de punta plana desde macizo, con avance reducido en la entrada inclinada, + `escariador Ø6,005`) y caja (`apertura Ø20` + perfiladores propios `UT-CUL-P31/P35`) del mismo eje. **Parada:** `Ø6,000–6,010`, `Ø31,000–31,020` / `Ø35,000–35,020 mm`, coaxialidad diametral `0,030 mm`, fondo `±0,03 mm`, `Ra ≤ 0,8 µm` y conservación del exterior `Ø12`.
- **`6 · CUL-02` → `CUL-03` → `CUL-04` (Acabado y liberación, `MAN-CUL`):** descarga en apoyos protectores hacia `CUL-02` (`120 s` / `280 s`, rascado/desbarbado de aristas, bocas y fondos accesibles; **retención** antes de lavado de toda pieza pendiente o no conforme), lavado individual `CUL-03` (`140 s` / `200 s`) y control final `CUL-04` (`0 s` / `630 s`, retención si falta conformidad o protección en bastidor).

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/tiempos-ruta-estudio.json --pointer /operaciones
```

### Acabado de las ocho cajas con perfilador especial

Se elige apertura helicoidal coaxial con fresa funcional Ø20 R0,2, dejando
Ø30,8/34,8, y acabado con los perfiladores propios UT-CUL-P31/P35.
El perfilado comparte eje con la guía y termina pared, fondo y transiciones
R0,080 exterior/R0,020 interior. Las condiciones iniciales de estudio son
120 m/min y 0,02 mm/rev para perfilado; no son recomendaciones medidas.
El diseño del perfilador (`data/fabricacion/perfilador-cajas.json`) conserva
geometría, precorte, condiciones y comprobaciones. Sus modelos de
[escape](../data/cad/herramientas/perfilador-cajas-31.step) y
[admisión](../data/cad/herramientas/perfilador-cajas-35.step) no son herramientas comerciales.

CoroBore 825/BR20 queda como contraste descartado: el radio de su plaquita
no reproduce las transiciones elegidas. Los límites de catálogo (`data/fabricacion/acceso-cajas.json#/dictamen_catalogo`)
y la selección (`data/fabricacion/seleccion-herramientas-cajas.json`)
conservan el fundamento. No reducir una herramienta comercial ni extrapolar
condiciones para declarar el acceso. La capacidad de fabricación, corte y
control del perfilador debe sostenerse antes de adoptar su proceso.

### Desarrollo preliminar de CUL-02

**CUL-02.** Elimina rebabas en superficies mecanizadas, bocas y fondos accesibles protegiendo referencias y alojamientos terminados; la inspección visual exterior no acredita el interior y cualquier integración en `CUL-01`/`CUL-03` exige demostrar compatibilidad con geometría y control.

### Lavado, descarga y liberación de culata

**CUL-03.** Operan cuatro cámaras acuosas individuales (atendidas por dos personas) con aspersión, colector hacia las ocho guías, aclarado, drenaje y secado sobre cuna de apoyos laterales a `15°` (cámara funcional `700 × 400 × 250 mm` para la culata de `566,9 mm` y **`14,1932 kg`**, valor nominal de la ficha técnica. El registro de lavado utiliza `14,194 kg`; `soluciones-procesos-posteriores.json#/lavado/culata`). El ciclo operativo de `200 s` suma `30 s` carga + `140 s` automáticos (`40` aspersión + `5` colector + `20` aclarado + `15` drenaje + `60` secado) + `30 s` descarga; el recuento estático de estudio conserva aparte `600 s` de preparación prorrateados cada `20` piezas (`30 s/entrada`), mientras que en operación dedicada no se aplica montaje periódico automático y el cambio de cuna (`600 s`) solo interviene al alternar con tapas en contingencia. Acceso, drenaje, secado, química y tiempos reales quedan pendientes de cualificación; las piezas afectadas por interrupción de ciclo o fallo se segregan.

**CUL-04 y `SUP-03`.** `CUL-04` verifica por pieza identidad, registro de lavado, aspecto visual, ausencia de viruta/humedad y conformidad de pasos anteriores (`CUL-01`/`CUL-02`) en banco asistido, liberando al bastidor o reteniendo ante desviación o resultado pendiente. `SUP-03` audita por muestreo en CMM, rugosímetro y extracción segregada Al/Fe (`≤ 5 mg/culata` y límites de partícula de [diseño](diseno-fabricacion-estudio.md#objetivos-de-aceptación-y-controles), más blanco/recuperación/decaimiento; `1` muestra cada `300` piezas y al abrir serie por cámara), con frecuencias en la [carga de laboratorio](distribucion-planta.md#carga-de-laboratorio-para-el-estudio). Las piezas afectadas quedan bloqueadas hasta el resultado, sin trasladar la espera al equipo de ensayo.

## Cigüeñal

La [ficha de la pieza](definicion-tecnica-piezas.md#ficha-de-cigüeñal) es
dueña de la geometría y del estado de sus requisitos. El objetivo es el STEP
original, no una revisión con galerías distintas. En Fusion se ha comprobado
un cuerpo sólido de 176 caras, envolvente 726,70 × 152,00 × 160,00 mm y
volumen 3.549,812 cm³; el STEP tiene SHA-256
`e9eb888a9c65774c80baf6cd9ce2c836f8f3cb75e2c498be157e1a37f189d2ae`.
La coincidencia de estas magnitudes no establece por sí sola identidad BRep
entre el archivo y el documento abierto. La masa del acabado no es la del
forjado. Las referencias A, B y C de la ficha describen la geometría; no son
datums de fabricación o inspección aprobados.

La ruta nominal `OP-10` a `OP-140` cubre las 176 caras del sólido (`60` mecanizadas,
`24` interiores bajo la concesión aprobada de cuatro taladros rectos pasantes `Ø5 mm`
sin tapones y `92` conservadas del forjado incluidos los 17 collares `Ø71 mm`).
Cada operación parte de un estado previo verificado y solo utiliza referencias ya creadas:

### Fichas de operaciones y transferencias (`OP-10` a `OP-140`)

El desglose de herramientas, parámetros de corte y tiempos por operación se consulta en `results/fabricacion/ruta-tiempos-ciguenal.json#/operaciones`. La cadena de referencias y amarres conserva las siguientes transferencias y controles:

- **`OP-10` (`CIG-R`, recepción y END):** sin amarre de corte; cuna por colada/carga térmica `+QT` (`EN 10204 3.1`), dureza `HBW 100 %`, reservas (`CIG-R`), MT/UT y **cupón/probeta testigo de colada** aportada por el forjador dentro del certificado `3.1` (sin consumir preformas admitidas en planta; si recepción exigiera seccionar preforma completa, se limita a una por colada/carga real con reposición en compra y carga exclusiva de `OP-10`, sin duplicar por analogía las `304` metalografías internas de `OP-70/80`; [sensibilidad por coladas](diseno-fabricacion-estudio.md#suministro-y-recepción-nominal-del-cigüeñal-cig-r)). Puerta **`PC-CIG-1`**.
- **`OP-15` (Centrado por masas):** mide el desequilibrio de la forja y taladra un punto en cada extremo sobre su eje de inercia ([decisión, comparador `Schenck 400 TBTZ` y respaldo](definicion-preformas.md#centrado-por-masas-en-op-15)). Incorporada a la ruta (`1` unidad, `32 s` proceso + `26 s` carga/descarga asistida + preparación amortizada), distribución en planta (`U-45-COM`), plantilla (`CIG_OP20_60_110`), mantenimiento preventivo, costes (comparable Nivel 3 actualizado a EUR 2026 en maquinaria especial y auxiliares) y simulación.
- **`OP-20` (Torno de pistas):** tres pistas `Ø64,8 × 20 mm` sobre bruto `Ø69 mm`. Entre puntos (`Haas ST-30L` con contrapunto `MT4` y plato compensador `SMW-Autoblok CSC-260` con adaptador `A2-6 → A2-8`) tornea `−602` y `−110`; después amarra en ellas para `−355`. Si `OP-15` se para, alterna garras sobre apoyos brutos (`−602`/`−110` para `−355`; luego `−355`/`−110` para `−602`; luego `−355`/`−602` para `−110`), conservando `0,40 mm` radiales de distorsión y CBN. Control de `Ø64,8 ± 0,05 mm` y salto.
- **`OP-30` → `OP-40` → `OP-50` (Mismo turn-mill, amarre continuo):** `OP-30` amarra en pistas `Ø64,8` (`−602`/`−110`) con **luneta en pista central `−355`** (reduce mucho la flecha calculada, `mecanica-ciguenal.json#/flexion_viga/casos`) y semiacaba los 5 apoyos/hombros/`R1,5` sin tocar los `0,40 mm` ni los collares `Ø71`; `OP-40` mantiene apoyos extremos con **arrastre mecánico positivo obligatorio** (por el par al mecanizar muñequillas en `e = 44 mm`, `mecanica-ciguenal.json#/par_y_amarre`), fresa por disco las 4 muñequillas a `Ø60,8 mm` en fases `0°` (`F163/F103`) y `180°` (`F147/F125`) — puerta **`PC-CIG-2`** —; `OP-50` sin desmontar tornea brida `F003`, nariz `F069`, cono `F067` y hombro `F068` a `0,30 mm` de acabado despejando el anillo `x ∈ [−76; −75]`, `r ∈ [18; 30] mm` antes de descargar.
- **`OP-60` (Centro de taladrado, compartido con `OP-110`):** pistas `Ø64,8`, tope axial provisional y muñequilla para fase `C`; fresa 4 asientos planos y ejecuta los 4 taladros rectos pasantes `CIG-5` `Ø5 mm` sin tapones en material que `OP-90` rebaja `0,40 mm`. Puerta **`PC-CIG-3`**.
- **`OP-70` (Inducción) → `OP-80` (Horno revenido, cesta `36 pz`):** `OP-70` sobre útil propio dedicado en caliente (sin reutilizar amarre de torno ni lunetas) en 9 pistas con guarda `1,5–2,5 mm` en acuerdos `R1,5`, brida/nariz fuera (`PC-CIG-4`); `OP-80` en cestas protegidas a `150–180 °C`, `60 min` meseta y enfriamiento al aire (`PC-CIG-5`: `≥ 53 HRC` objetivo tras rectificado, sin fisuras, alabeo `< 0,10 mm`).
- **`OP-90` (Rectificadora CBN + `OP-95` condicional):** arrastre y amarre sobre pistas con **luneta obligatoria**; secuencia `US6878043B1` (desbaste apoyos → desbaste muñequillas → acabado muñequillas → acabado apoyos). Puerta **`PC-CIG-6`** (`OP-95` superacabado aparte si `Ra > 0,25 µm` con diámetros en cota, sin consumir los `0,30 mm`).
- **`OP-100` (Torno de acabado de extremos) → `OP-110` (2.º programa centro `OP-60`):** `OP-100` amarra con pinzas protegidas sobre apoyos rectificados `F174/F095` (`Ø64,000`) y cara axial intermedia para acabar longitud `726,70 mm`, brida, nariz, cono y rincón `F068–F069`; `OP-110` toma datum `A` (`F174/F095`), `B` (`F002` refrentada) y `C` (`F163`) con libre acceso a 10 entradas/salidas para los `10 × Ø10 mm` de brida.
- **`OP-120` (Desbarbado + lavado) → `OP-130` (Equilibradora) → `OP-140` (Control final y protección):** cunas sin contacto metálico en muñones acabados; `OP-120` desbarba `8` bocas `CIG-5`, `20` de brida y aristas más lavado por boquillas (`PC-CIG-7` boroscopio `100 %` + `ISO 16232`); `OP-130` apoya en rodillos protegidos sobre `F174/F095`, mide en 2 planos y taladra radialmente `Ø8–12 mm` solo en arcos exteriores `Ø160 mm` (ligamento `≥ 8 mm` a `CIG-5`); `OP-140` integra los `30 s` de paso de brida, control `100 %`, marcaje y protección (`PC-CIG-8`).

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/fabricacion/ruta-tiempos-ciguenal.json --pointer /operaciones
```

### Controles de parada, cuarentena y flujo de calidad (`PC-CIG-1` a `PC-CIG-8`)

Toda parada separa inmediatamente pieza **conforme**, **retenida** (cuarentena física identificada junto al punto de detección) o **rechazada** (segregada fuera del flujo). No se autoriza recuperación silenciosa ni liberación por promedio:

```mermaid
flowchart TD
    IN[Preforma 42CrMo4 +QT y cert. 3.1] --> PC1{PC-CIG-1: Recepción OP-10\nHBW 100%, reservas, MT/UT}
    PC1 -- Conforme --> OP15[OP-15: Centrado por masas]
    OP15 --> M1[OP-20 a OP-50: Pistas y semiacabado]
    PC1 -- No conforme --> Q1[Retención/Rechazo de lote en recepción]
    M1 --> PC2{PC-CIG-2: Pistas, Ø60,8, fase C}
    PC2 -- Conforme --> OP60[OP-60: 4 galerías CIG-5 Ø5]
    PC2 -- Desviado --> Q2[Cuarentena / ajuste previo]
    OP60 --> PC3{PC-CIG-3: Paso libre galerías}
    PC3 -- Conforme --> OP70[OP-70 y OP-80: Inducción + Revenido]
    PC3 -- Obstruida / rotura --> REJ[Rechazo / análisis de causa]
    OP70 --> PC4{PC-CIG-4 y PC-CIG-5:\nReceta, >=53 HRC, sin fisuras, alabeo}
    PC4 -- Conforme --> OP90[OP-90: Rectificado CBN]
    PC4 -- Fisura o alabeo > límite --> REJ
    OP90 --> PC6{PC-CIG-6: Ø64/Ø60, redondez,\nexcentricidad, fase, R1,5, Ra<=0,25}
    PC6 -- Ra > 0,25 um con Ø en cota --> OP95[OP-95 condicional: Superacabado]
    OP95 --> PC6
    PC6 -- Conforme --> OP100[OP-100 y OP-110: Extremos y brida]
    PC6 -- Fuera de cota --> REJ
    OP100 --> OP120[OP-120: Desbarbado y lavado]
    OP120 --> PC7{PC-CIG-7: Boroscopio bocas\ny residuo ISO 16232}
    PC7 -- Rebaba o suciedad --> OP120
    PC7 -- Conforme --> OP130[OP-130: Equilibrado y corrección arcos Ø160]
    OP130 --> PC8{PC-CIG-8: <=15 g·mm/plano,\npaso brida 30 s, control final}
    PC8 -- Conforme --> OUT[Protección apoyos/bocas y bastidor terminado]
    PC8 -- No conforme --> Q3[Segregación del no conforme]
```

### Consulta común de tiempos

Ejecuta `.\scripts\uv.ps1 run --locked python scripts/fabricacion/vista_entradas_fabricacion.py` (o `scripts/uv.sh` en Unix) para distinguir ciclo físico, carga por pieza, preparación y residencia con su puntero SQLite.

#### Catálogo de fases de atención

- **Culata:** `data/fabricacion/tiempos-ruta-estudio.json#/operaciones` conserva el ciclo por pieza (`CUL-R` y `TAP-R` comparten recepción; `CUL-01` dedica centros por amarre; `CUL-04` suma `630 s` sin desglose de apoyo). El catálogo ([`catalogar_fases_atencion.py`](../scripts/plantilla/catalogar_fases_atencion.py) → `data/fabricacion/resultados/fases-atencion.json`) recoge la atención por persona antes de preparaciones (`30 s` carga + `30 s` descarga en `CUL-03` aparte de `140 s` automáticos). Las preparaciones agrupadas, frente a las contadas por fila, usan `results/fabricacion/recuento-puestos.json#/preparaciones_culata_hipotesis`.

##### Desglose del método humano (controles de culata, reglajes y `OP-20`)

- El análisis [`analizar_metodo_humano_sup03.py`](../scripts/plantilla/analizar_metodo_humano_sup03.py) (`data/fabricacion/resultados/metodo-humano-sup03.json`) estima **`780 s` de atención y `720 s` automáticos** en los `1.500 s` de control de culata, y separa prueba/purga en reglajes. Para `OP-20` se prevé pórtico integrado (`≥ 50 kg`, `54 s` con `18 s` manuales; `OP-20-RES` sin máquina ni operario).
- **Tapa:** `results/fabricacion/balance-tapa.json` separa ocupación (`TAP-03`), espera de cesta (`#/residencia_fisica_serie_s`) y desglose final (`#/operaciones_finales_hipotesis`). `E1` es el escenario activo de `TAP-01` (`E0` queda como antecedente sin ATC). `TAP-04` (`135,0 s + 0,6 s` prep.) incluye `45 s` de identificación/protección; aparte figuran las auditorías compartidas en `balance-tapa.json#/auditoria_compartida_hipotesis` (**CMM `300 s` c/20 pz** y **extracción ISO 16232 `900 s` c/300 pz**, con `capacidad_libre_acreditada: false`).
- **Cigüeñal:** `results/fabricacion/ruta-tiempos-ciguenal.json` agrupa `OP-30–50` en un amarre (un solo reglaje inicial) y `OP-60/110` en el mismo recurso; el trabajo directo está en `#/resumen_pieza/trabajo_operario_directo_s_pieza`; `OP-10`, `OP-120` y `OP-140` superaban el tiempo disponible de un operario (`f = 0,85`, ver [cobertura por turno](dimensionado-plantilla.md#cobertura-real-por-turno)). En `OP-140` (`96,0 s` ciclo + `1,5 s` prep. = `97,5 s/pz`), los `30,0 s` de paso visual de brida (`taladrado-brida-ciguenal.json#/auxiliares_hipotesis/control_pasante_visual_diez_agujeros_s`) se imputan una sola vez sin sumar doble.
- **Laboratorio compartido (`SUP-03`):** el catálogo registra las seis auditorías en `laboratorio_compartido` fuera de las estaciones, manteniendo los ciclos en estación (`CUL-04` `630 s`, `TAP-04` `135 s`, `OP-140` `96 s`) y las frecuencias de estudio en [dimensionado de `SUP-03`](distribucion-planta.md#carga-de-laboratorio-para-el-estudio). Las esperas de resultado retienen pieza/lote fuera del equipo de ensayo.

### Tiempos reproducibles, recursos compartidos y sensibilidad

El cálculo reproducible (`scripts/fabricacion/calcular_ruta_ciguenal.py`, registro `results/fabricacion/ruta-tiempos-ciguenal.json`) aplica `303.461` entradas/año (`η = 0,9906`, `5.640 h/año`, `takt = 66,908104 s/pz`, **VDI 3423 `A_T = 99,6 %`** en máquina y **`f = 0,85`** únicamente en puestos manuales). Sus totales por pieza están en `#/resumen_pieza`, los puestos y la banda de sensibilidad `[0,80×..1,35×]` en `#/puestos_funcionales`; la suma convencional en serie no incluye espera de cesta ni enfriamiento de [WIP-CIG-2B](criterio-modelado-evaluacion.md#enfriamiento-forzado-en-wip-cig-2b). `OP-95` y `OP-20-RES` se cuentan aparte. La mayor carga por unidad corresponde a `OP-60/110`: mantener sus `3` centros exige taladrar los `518,55 mm` con el avance nominal; con un avance bastante menor o con taladro piloto separado haría falta un cuarto centro (`#/contraste_op60_28xd_y_compartido_op110`). La validación dinámica se hace en **`I-45` y `U-45` comerciales** ([contraste simétrico](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)). Si `PC-CIG-6` detecta `Ra > 0,25 µm` con diámetros en cota, `OP-95` añade ~`35–45 s/pz` sin consumir los `0,30 mm`.

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/fabricacion/ruta-tiempos-ciguenal.json --pointer /puestos_funcionales
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/fabricacion/ruta-tiempos-ciguenal.json --pointer /resumen_pieza
```

### Notas de soporte de proceso (inducción, brida, rectificado y superacabado)

El tratamiento local elegido para el caso se orienta a endurecer las pistas de
los cinco apoyos y las cuatro muñequillas después del mecanizado previo y antes
del rectificado. Como hipótesis nominal de estudio se adopta, después del
acabado, dureza superficial **≥53 HRC** y profundidad **0,7–1,5 mm hasta
450 HV**, medida desde la superficie en una sección perpendicular. No se
atribuye por defecto la misma capa a los acuerdos. Tras la inducción se incluye
un alivio a **150–180 °C durante 60 min de meseta**, seguido de enfriamiento en aire.

[Ovako](https://steelnavigator.ovako.com/steel-grades/42crmo4/pdf?variantIDs=50)
indica para su 42CrMo4 aptitud para inducción y una dureza superficial mínima de
53 HRC, y recomienda el alivio en ese intervalo de temperatura. Adoptar ese
valor para el forjado acabado, los 60 min de meseta y la banda residual con
umbral 450 HV son hipótesis propias de estudio, no propiedades garantizadas.
Como antecedente general, la
[patente US20190143398A1](https://patents.google.com/patent/US20190143398A1/en)
describe 1,5–3 mm antes de rectificado y al menos 0,5 mm tras acabado, sin
prescribir un umbral HV ni valores para este acero o esta pieza. La capa previa
debe presupuestar la retirada y distorsión del acabado.
La dureza superficial y la ausencia de fisuras se controlan por pieza; el
perfil de microdureza se mide en sección de una pieza o probeta representativa
tras el acabado. Se mide la deformación antes de rectificar. La especificación
no acredita por sí sola fatiga o desgaste de servicio. Sus datos están
en `data/fabricacion/resultados/especificacion-induccion-ciguenal.json`.

**Plazo entre temple y revenido.** El plan de control fija **2 h como máximo** desde el
final del temple en `OP-70` hasta que la cesta entra en `OP-80`. El motivo es el riesgo
de fisuración retardada, por el que la literatura pide revenir lo antes posible
([Thermal Processing](https://thermalprocessing.com/troubleshooting-and-prevention-of-cracking-in-induction-hardening-of-steels-lessons-learned-part-2/),
[Inductoheat](https://www.inductoheat.com/wp-content/uploads/sites/11/2019/08/79.pdf)).

- *Quién fija el plazo.* No se ha encontrado un máximo publicado para 42CrMo4 ni para
  cigüeñales.
  [CQI-9, 4.ª ed., tabla A3.11](https://assets-global.website-files.com/5ce60004d355ee060ae09de8/643440bbf2de65968f03b30f_CQI-9%204th%20Ed%20AMP%20041023.pdf)
  exige que figure en el plan de control y se vigile. UNE-EN ISO 683-2:2019 (tabla 9)
  da los `53 HRC` mínimos tras inducción y una relajación de alrededor de `1 h` entre
  150 °C y 180 °C, sin plazo.
- *De dónde salen las 2 h.* Es el límite de SAE AMS 2759/2 (aeroespacial), dentro de lo que
  dan otras referencias: 60–90 min como práctica general
  ([Gear Solutions](https://gearsolutions.com/departments/hot-seat/getting-back-to-basics-with-tempering/))
  y nunca más de 4 h en temple por inducción
  ([Lindert, 2008](https://foreninglet-cms-files.s3-eu-west-1.amazonaws.com/3129/CyyM25p9btgK.pdf),
  diap. 28). Ninguna es de automoción ni de 42CrMo4: es una hipótesis de estudio.
- *Cómo se cumple.* La cesta sale incompleta si su primera pieza lleva `45 min` esperando, y
  `OP-70` deja de templar cuando están ocupadas la cesta que se forma y la que espera ante los
  hornos. La simulación aplica estas dos reglas, pero no vigila las 2 h pieza a pieza: en pruebas
  cortas con averías corrientes no se superan, y una parada larga de los hornos exige retener lo
  templado y que Calidad decida.

**Ciclos interrumpidos.** Una pieza o cesta cortada en `OP-70` u `OP-80` no sigue donde se
quedó: se retiene hasta que Calidad la libera y repite el paso entero. CQI-9 exige
contener lo afectado por una emergencia (pregunta 2.8) y reprocesar con un procedimiento
aprobado y liberación autorizada (pregunta 1.11). No impone el rechazo ni dice cómo
contar una meseta interrumpida. No se modelan las piezas que Calidad rechazaría.

Para los diez agujeros de brida se adopta taladrar después de refrentar las dos
caras hasta F002 y F170: la entrada se realiza sobre una cara mecanizada y se
dispone de la referencia axial B. Como
referencia de herramienta se usa la broca de metal duro Nachi AQRVDS
`9198601000`, Ø10 mm, punta de 135° y longitud de corte 43 mm. El
[catálogo](https://www.nachi.de/media/2023-05-02_ne-23016_tool_aquarevo_micro_bro_en_web.pdf)
indica para la columna de 42CrMo4 a 20–30 HRC 2.500 rpm y 840 mm/min con
refrigerante soluble; esa dureza se toma como hipótesis de cálculo, no como
propiedad certificada del lote.

El espesor nominal entre las caras es 16,7 mm. Una punta cónica ideal añade
`5/tan(67,5°) = 2,071 mm`; con 1 mm adicional de salida supuesto, el avance
es 19,771 mm por agujero. Los diez avances suman
`10 × 19,771 / 840 × 60 = 14,1 s`. Reducir el avance alarga esta partida en
proporción.
Para la transferencia se plantea localizar el eje A sobre los apoyos extremos
premecanizados F174 y F095, tomar la posición axial en F002 refrentada y
orientar la pieza mediante F163 para materializar C. El amarre debe dejar libres
las diez entradas y salidas; la envolvente de broca y soporte supuesto se ha
comprobado contra la pieza, no contra el útil. Tras posicionar cada agujero se
avanza, se atraviesa la brida y se retira la broca; se desbarban ambas caras.
El [criterio de estudio](definicion-tecnica-piezas.md#requisitos-propuestos-y-pendientes-1)
incluye diámetro, posición, textura y ausencia de rebaba. Se controla el paso
y las bocas en cada pieza y se comprueban diámetro, posición y textura en la
primera pieza de cada lote y cada 20 piezas como hipótesis; una pieza que no
pase se retiene para revisión.

Para estudiar la ocupación incremental se añaden como hipótesis 2 s por agujero
para posicionamiento, aproximación y retirada, y 12 s para cambio de herramienta
como en CUL-01.3: **46,1 s por pieza** incluyendo los 14,1 s de avance. Se
reservan además **30 s de trabajo manual** en un puesto de control separado,
tras liberar la máquina, para comprobar el paso y el aspecto de los diez
agujeros; las mediciones de auditoría se contabilizan aparte.
Estas cifras no incluyen carga, amarre, palpado ni preparación de lote compartidos;
un ciclo con retiradas adicionales para evacuar viruta requiere sumarlas. La
comprobación geométrica de los cilindros y su alcance figuran
en el [diseño de estudio](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal);
el cálculo reproducible se registra en
`data/fabricacion/resultados/taladrado-brida-ciguenal.json` mediante
`scripts/fabricacion/calcular_taladrado_brida_ciguenal.py`.

Para desarrollar el acabado, la patente [US6878043B1](https://patents.google.com/patent/US6878043B1/en)
describe el rectificado de un cigüeñal de acero tratado en un amarre: desbaste
de apoyos, desbaste de muñequillas cuando procede, acabado de muñequillas y,
después, acabado de apoyos. Plantea un apoyo de luneta sobre un muñón y una
muela CBN como opción. Es un precedente para ordenar el estudio; no acredita
el amarre, el acceso a los acuerdos R1,5 ni los tiempos de esta pieza. Para
la textura de estudio se considera también un superacabado posterior: existen
[cabezales de piedra o cinta para cigüeñales](https://attachments.supfina.com/en/werkstuecke-en/51-workpieces/345-kurbelwelle-en.html).
La elección y el tiempo deben corresponder a las condiciones concretas del
proceso y al control de Ra.

### Restricción de las galerías

Los cuatro conjuntos de paredes del STEP contienen tramos Ø5 mm con
transiciones curvas. La continuidad superficial descrita en la ficha no
demuestra un procedimiento de fabricación, caudal o limpieza. Una broca
convencional de eje recto no reproduce por sí sola una trayectoria curva.
El cribado siguiente explica por qué se aprobó la
[concesión CIG-5](definicion-tecnica-piezas.md#concesión-geométrica-aprobada-para-fabricación-cig-5).
`OP-60` aplica cuatro taladros rectos pasantes sin tapones. La reproducción
exacta de las redes curvas del STEP original y la validación funcional de las
bocas reubicadas siguen pendientes.

La inspección de las caras tóricas en Fusion registra en `results/definicion-piezas/interfaces-fusion.json#/ciguenal/wall_faces` radios menores de `2,5 mm` y radios mayores de `12,0695 mm` (`F070`), `15,0 mm` (`F073`), `12,0 mm` (`F089`) y `15,0 mm` (`F092`) en `CIG-5-1` y `CIG-5-4`, mientras las transiciones de `CIG-5-2` y `CIG-5-3` son NURBS sin radio constante ni demostración de acceso o acabado de electrodo.

El cribado geométrico guardado en
`data/definicion-piezas/resultados/fabricabilidad-fusion.json#/ciguenal`
rechaza un cilindro recto Ø5 entre las bocas de cada conjunto por impactos
intermedios en caras ajenas: F097, F119, F038 y F157, respectivamente. La
comprobación usó un rayo central y 16 periféricos; no es una comprobación
continua del volumen ni del ligamento. Las prolongaciones de tres tramos
rectos tampoco reproducen los codos y pueden necesitar accesos y cierres que
no figuran en el objetivo. Estas alternativas no son una ruta para el STEP.

La electroerosión curva es una vía experimental a estudiar. [Ota et al. (2018)](https://doi.org/10.1299/jsmemmt.2018.12.B07)
describen conductos de alrededor de 5 mm con electrodo esférico y vibración en
aluminio y carburo cementado; el resumen accesible no fija un radio aplicable
a esta pieza. [Ota et al. (2015)](https://www.jstage.jst.go.jp/article/pscjspe/2015A/0/2015A_5/_pdf)
ensayan un conducto curvo en acero SKD11 con esfera Ø7 mm: no cabe extrapolar
ese electrodo al Ø5 del objetivo. Para 42CrMo4 martensítico,
[Zander et al.](https://doi.org/10.1002/maco.201910928) estudian la
integridad superficial tras electroerosión, con capa refundida y tensiones
residuales; no estudian galerías curvas. Estas referencias justifican evaluar
la tecnología y sus efectos superficiales, pero no seleccionan un proceso ni
demuestran la geometría, el estado +QT o la productividad de este caso.

[Yamaguchi et al. (2015)](https://www.jstage.jst.go.jp/article/jsmelem/2015.8/0/2015.8__1104-1_/_pdf)
ensayan en una aleación de zinc un electrodo esférico suspendido: con bola
Ø3 mm obtienen agujeros de aproximadamente Ø3,5 mm y muestran curvas de
hasta 45° mediante inclinación de la pieza. Para estas curvas parten de un
tramo recto de 15 mm y comunican tiempos posteriores a la inclinación de
5.100 a 6.970 s. Son resultados experimentales en otro material y geometría;
no acreditan la accesibilidad ni la reproducción de las cuatro redes del
cigüeñal y no se trasladan como tiempos de producción.

Como alternativa de investigación, las patentes
[US2419408A](https://patents.google.com/patent/US2419408/en) y
[JP2817319B2](https://patents.google.com/patent/JP2817319B2/en) describen
taladros rectos inclinados o combinados para lubricación de cigüeñales. Son
precedentes, no prueba de compatibilidad con este sólido ni autorización para
cambiarlo. Antes de elegir esa alternativa hay que comprobar la envolvente de
la herramienta, salida, ligamentos e intersecciones en la pieza, y resolver la
aceptación funcional de cualquier geometría distinta. El catálogo de
[Gühring](https://guhring.com/media/catalogs/PCD_Automotive_2018_EN_Internet.pdf)
ilustra operaciones de taladro de aceite de cigüeñal; no prescribe condiciones
para esta pieza ni acredita el mecanizado de sus codos.

El cribado previo de tres cilindros rectos `Ø5 mm` por comunicación, con una
entrada diagonal adicional
(`data/definicion-piezas/resultados/candidata-taladros-ciguenal-fusion.json`),
quedó descartado porque abría salidas no admisibles sobre superficies acabadas.

Sobre el estado realmente taladrado (semiacabado `Ø64,8 / Ø60,8 mm` derivado de `preforma-ciguenal-reservas-axiales.step`), la comprobación BRep en Fusion (registro `data/definicion-piezas/resultados/concesion-galerias-ciguenal-fusion.json`) cierra `OP-60` en dos pasos:

1. **Rechazo geométrico de taladros ciegos y diagonales:** entrar por las bocas originales con vástago `Ø5 mm` y porta `Ø16 × 60 mm` colisiona con los brazos y contrapesos, especialmente en `F125/F147` frente al contrapeso `R80` (`concesion-galerias-ciguenal-fusion.json#/option_a_2blind_rejected`); la variante diagonal con salida por cara de brazo tampoco aloja el porta `Ø16 × 60 mm` en el vano de `45 mm` y añade un tapón ausente en el objetivo.
2. **Concesión geométrica aprobada para `OP-60` (`4` taladros rectos pasantes `Ø5 mm`, `0` tapones):** cada red pasa en línea recta desde la muñequilla hasta la generatriz opuesta del apoyo principal (`y = 0`, reubicando `180°` cuatro bocas), deja exactamente dos cuerpos exteriores en el booleano contra preforma y semiacabado, conserva ligamentos positivos sin solape entre redes y no presentaba **interferencia** con el porta `Ø16 × 60 mm` a `8` y `10 mm` de vuelo fuera de `Ø60,8 mm`. Las coordenadas, longitudes, márgenes, ligamentos detallados y el balance volumétrico completo figuran en la [concesión geométrica aprobada para fabricación (`CIG-5`)](definicion-tecnica-piezas.md#concesión-geométrica-aprobada-para-fabricación-cig-5) y en `data/definicion-piezas/resultados/concesion-galerias-ciguenal-fusion.json` (`#/option_c_4straight_approved` y `#/option_c_totals`).

La operación de taladrado se asigna a `OP-60` en el centro de taladrado mediante broca de metal duro integral para agujeros inclinados tipo [Sandvik CoroDrill® 865 Ø5 mm](https://www.industrysourcing.com/article/boosting-production-inclined-oil-holes-crankshafts?email=%5BEMAIL%5D), con condiciones nominales de partida de catálogo para acero ISO P (`vc = 80 m/min`, `f = 0,20–0,28 mm/rev`, adoptando `0,22 mm/rev` como hipótesis nominal de ciclo). La fuente documenta capacidad industrial en producción en serie de cigüeñales para agujeros inclinados de `Ø5–8 mm`, pero el caso concreto a `Ø5 mm` citado en el artículo corresponde a fundición `GGG80`, por lo que las condiciones de corte sobre `42CrMo4 +QT`, la vida de herramienta y el fresado/chaflanado previo de entrada en plano inclinado (`28,269°` / `33,964°`) requieren validación de proceso, así como la verificación hidráulica y de fatiga de las bocas reubicadas en el motor. Se adopta una longitud útil de **`140,0 mm`** (`28,0×D` en `Ø5 mm`), sobre el mínimo geométrico de `CIG-5-1` y sin interferencia del porta `Ø16 × 60 mm` en las cuatro galerías, con **refrigeración interior obligatoria** y vida útil/consumible sin tarifa en el Bloque 4.4 (`ruta-tiempos-ciguenal.json#/contraste_op60_28xd_y_compartido_op110` y [cierre de compatibilidad](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación)).

## Tapa de culata

La tapa llega como una pieza de aluminio obtenida por inyección a alta presión,
con material adicional en las superficies que se mecanizan. La ruta amplía
siete taladros pasantes hasta Ø10 mm y planea las nueve superficies que
forman la junta con la culata. Ambas operaciones se realizan en el mismo
centro de mecanizado. El montaje posterior de tapa y culata no forma parte de esta ruta.

La [ficha de la tapa](definicion-tecnica-piezas.md#ficha-de-tapa-de-culata)
identifica la pieza de entrada y la geometría final. El
[diseño de estudio](diseno-fabricacion-estudio.md) define cómo localizarla y
sujetarla durante el corte. La consulta de herramientas de la tapa (`data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json`)
conserva las recomendaciones de catálogo y sus límites.

### Material y consulta ToolGuide

- **Material prescrito:** EN 1706 AC-46000-D-F, EN AC-Al Si9Cu3(Fe), inyección a alta presión, estado F.
- **Rótulo en CoroPlus ToolGuide:** `L-2630` bajo `Estándares de materiales → Nacional → UNE`, grupo `N1.3.C.AG`, dureza nominal `80 HB` (alias unívocos en pantalla: `EN AC-46000`, `AlSi9Cu3` y `G-AlSi9Cu3`).
- **Procedencia de las herramientas:** CoroPlus Tool Library es el catálogo
  de conjuntos de herramienta. Se consultaron por separado la fresa de
  planeado y el conjunto de mandrinado. Las referencias elegidas aparecen
  en la tabla de operaciones; tenerlas en el catálogo no acredita por sí
  solo su montaje físico o funcionamiento en la máquina.

### Operaciones y parámetros de corte

Mandrinar es ampliar y terminar un agujero existente mediante una herramienta
de corte. Planear es mecanizar una superficie plana; aquí, las caras de unión
con la culata. La tabla siguiente separa cortes y manipulaciones del amarre.

El cálculo de corte de ToolGuide para el planeado usó como referencia un centro
universal de 28 kW y 18.000 1/min. El [inventario comercial](inventario-equipos-comerciales.md)
contrasta `TAP-01` con el Lagun L2000 y su opción de 12.000 rpm. El mismo puesto
realiza el mandrinado y el planeado. La asignación del mandrinado forma parte
del estudio de proceso.

1. **Ampliación y mandrinado de los 7 taladros pasantes (cónicos de $\varnothing 8\text{ mm}$ en junta y $\varnothing 7,4\text{ mm}$ en brida, a $\varnothing 10\text{ mm}$, profundidad $11,5\text{ mm}$):**
   - ToolGuide no devolvió herramienta. El cierre es CoroBore® 824 XS. El cabezal `C3-R824XS06-016` ajusta 1 mm en radio. La barra `CXS-06-06 030TC05` tiene mango de 6 mm, $D_\min = 6\text{ mm}$ y anchura funcional 3 mm, así que corta de $\varnothing 6\text{ mm}$ a $\varnothing 8\text{ mm}$. La barra `CXS-06-08 030TC05` tiene el mismo mango y $D_\min = 8\text{ mm}$, y con el mismo ajuste llega a $\varnothing 10\text{ mm}$. El asiento admite `TCEX 05 01 01L-F`; esa plaquita no existe en H10. Se usa `TCEX 05 01 01L-F 1125`.
   - La ficha de la 1125 publica, para el grupo que muestra, $a_p = 0,05\text{–}0,80\text{ mm}$, $f_n = 0,05\text{ mm/rev}$ y $v_c = 200\text{ m/min}$. Con $a_p \le 0,80\text{ mm}$ hacen falta tres pasadas: hasta $\varnothing 8\text{ mm}$ ($0,30\text{ mm}$ en la brida, $0,80\text{ mm}$ en el peor caso), $\varnothing 8 \to 9,6\text{ mm}$ ($0,80\text{ mm}$) y $\varnothing 9,6 \to 10\text{ mm}$ ($0,20\text{ mm}$). La longitud de corte es 12,5 mm. Los siete taladros de cada pasada suman 13,20 s, 15,83 s y 16,49 s. El cambio de barra y el segundo ajuste del cabezal usan los mismos 30 s de manipulación. ToolGuide no devolvió máquina.

2. **Planeado de la junta sobre las 9 caras coplanarias (sobreespesor $1,5\text{ mm}$):**
   - El área **de preforma** a mecanizar sobre las 9 caras suma $47.050,75\text{ mm}^2$ (frente a los $46.689,2\text{ mm}^2$ de la junta de **entrega** en `cobertura-caras-tapa.json#/area_junta_entrega_mm2`).
   - ToolGuide recomendó primero la CoroMill® 245 `R245-160Q40-12H` (Ø160 mm, 16 plaquitas, $Q = 1.270\text{ cm}^3\text{/min}$, $v_c = 830\text{ m/min}$, $v_f = 6.260\text{ mm/min}$, $h_{ex} = 0,171\text{ mm}$, $15,2\text{ kW}$). Su envolvente de 173 mm no cabe en el ATC de la L2000, que admite Ø150 mm con posiciones alternas. Para evitar un cambiador sobredimensionado se adopta la segunda recomendación, CoroMill® 200 `RA200-114R38-13M` con 10 plaquitas redondas `RCKT 13 04 00-WM H10F`. Según el [catálogo Sandvik de 2020, p. I136](https://s33.sussextool.com/c/uploads/2022/07/Sandvik-Rotating-2020-compressed.pdf#page=140), tiene DC 114,3 mm en el centro de la plaquita, DCX 127 mm, alojamiento de 38,1 mm, longitud funcional 63 mm, 2,95 kg y un máximo de 14.000 min⁻¹.
   - No se han encontrado valores de inicio de Sandvik para esta plaquita en ISO N. Como estimación de Nivel 3 se conservan la $v_c$ y el $h_{ex}$ de la pantalla de ToolGuide. La [ficha de RCKT 13 04 00](https://www.sandvik.coromant.com/es-es/product-details?c=RCKT+13+04+00-PM++++1130) da para otra calidad un $h_{ex}$ de partida de 0,17 mm (0,07–0,20 mm). Con la [relación de Sandvik para plaquitas redondas, p. 72](https://cdn.sandvik.coromant.cn/files/sitecollectiondocuments/downloads/global/technical%20guides/en-gb/c-2920-034.pdf#page=74), $h_{ex} = f_z\sqrt{4a_p/iC - (2a_p/iC)^2}$ con $iC = 12,7\text{ mm}$, resultan $f_z = 0,265\text{ mm}$, $D_{cap} = 122,5\text{ mm}$, $n = 2.116\text{ min}^{-1}$ y $v_f = 5.606\text{ mm/min}$. Con la misma relación $a_e/D$ y energía específica que ToolGuide, la potencia estimada quedaba por debajo de los $18,5\text{ kW}$ S1 de la L2000 y la fuerza, de la de la R245. Los valores están en `balance-tapa.json#/mecanizado_preliminar/corte_planeado`.
   - La pasada es única, de $1,5\text{ mm}$. El disco del apriete de $7.500\text{ N}$ mide $\varnothing 12\text{ mm}$ ($113\text{ mm}^2$). A la misma tasa, esa huella son $0,008\text{ s}$ y el resto de las nueve caras, $3,326\text{ s}$. El traslado de ese apriete ocupa $30\text{ s}$. Cada manipulación manual de amarre de esta ruta usa ese mismo tiempo de estudio.

### Alcance de tiempos de corte y condiciones de `TAP-01`

La solución verificada de `TAP-01` es el escenario **`E1` con ATC**, arco
abierto `R = 80,0 mm` y `CP1/CP2` en la secuencia hidráulica de carga:
**`312,242 s` de ciclo / `313,442 s` de ocupación / `144 s` manuales**. El DES
conserva `312,858 s` / `314,058 s` (arco completo de `73,5 mm`) como cota
superior ([resumen de escenarios](#resumen-reproducible-de-recursos-residencia-sensibilidad-y-escenarios-de-tap-01)).
El escenario preliminar sin ATC (`E0`) queda superado. La profundidad de corte de
`12,5 mm` ya contiene `1 mm` adicional sobre los `11,5 mm` de entrada; antes de
añadir aproximación debe repartirse ese milímetro entre entrada y salida para
evitar contarlo dos veces.

Los 45,52 s de mandrinado (tres pasadas de 13,20 s, 15,83 s y 16,49 s sobre
los siete taladros) adoptan $v_c = 200\text{ m/min}$ y $f_n = 0,05\text{ mm/rev}$
como hipótesis de estudio procedente de la ficha de TCEX 05 01 01L-F 1125 (grupo
ISO M), justificada por la ausencia de calidad H10 para el microasiento CXS.
La descripción de [CoroBore 824 XS](https://www.sandvik.coromant.com/en-us/tools/boring-and-reaming-tools/fine-boring-tools/corobore-824-xs)
y las [indicaciones de aplicación](https://www.sandvik.coromant.com/en-us/knowledge/boring/how-to-apply-boring)
no certifican esos valores para aluminio ISO N AC-46000. Se conservan como hipótesis
técnica de proyecto, señalando el ensayo de taller como comprobación necesaria
para validar desgaste y formación de filo de aportación.

La lectura en Fusion de la preforma anterior dio 143 caras y
siete cilindros Ø7 con ejes (0; 0,139173; 0,990268), paralelos a la normal
de junta. CoroPlus Tool Library muestra el conjunto C3-R824XS06-016 con
CXS-06-06 030TC05, calidad 1125 y longitud utilizable 30 mm. Esa lectura
no valida alcance sin colisiones, refrigeración ni el acoplamiento al husillo.
Hace falta orientar la pieza o el husillo para mecanizar según esos ejes;
no basta prescribir un centro vertical sin esa orientación.

El tiempo de planeado base (`33,774 s`) se calcula por la longitud real de trayectorias a avance de trabajo, incluidos tramos en aire, entradas, retiradas y enlaces (`3.155,427 mm` a `5.606 mm/min`, no `V/Q` ni el hueco de caja), con tres pasadas en `Y = −50`, `0` y `115 mm` y un arco completo de `73,5 mm` alrededor de `JI1`, que cubre toda la junta tras el traslado. La solución verificada usa el arco abierto superior (`0°..180°`, `R = 80,0 mm`, extensión `10 mm`, `2.243,717 mm` de avance = `24,016 s` y `10.469,829 mm` en rápido = `15,705 s`), que cubre igualmente **toda** la junta y deja sitio al brazo de `JI1`. Las `144 s` manuales incluyen un relevo `JA→JI1` y otro `JI1→JI2` de `30 s` cada uno, con `A/B/C` en equilibrio unilateral. `CP1/CP2` bloquean en la carga como apoyos hidráulicos (`+10 s` automáticos) y se mantienen **`5` centros** tanto en referencia como en la cadencia de cierre; una intervención manual separada de **`30 s`** para `CP1/CP2` exigiría un centro más (`balance-tapa.json#/analisis_riesgos_04_05`). El cálculo presupuesta el ciclo sin constituir un programa NC liberado. El [útil de estudio](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación) se comprueba con envolventes 3D y las trayectorias se han [programado en Fusion Manufacture](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación).

### Ciclo repetitivo preliminar de la tapa

El escenario histórico `E0` parte de un cabezal único y 324 s manuales
por pieza. `E1` usa cuatro conjuntos preajustados en ATC y conserva
144 s manuales. Se adopta para cinco centros en el encaje comercial,
condicionado a validar preajuste, envolvente y tiempos. Los tiempos
comparados están en
[escenarios de TAP-01](#resumen-reproducible-de-recursos-residencia-sensibilidad-y-escenarios-de-tap-01).

El útil gira la pieza 8° en X para alinear los taladros con Z. El planeado
usa el arco abierto de `80,0 mm` alrededor de `JI1` y barre el residual tras
trasladar el apriete a `JI2`. La envolvente real de la fresa debe quedar
dentro de los `63,5 mm` del DCX para conservar 4 mm de margen. Se revisa
`JA2` a `(160; −55) mm` en el plano de junta con 2.500 N. La prueba de
contacto y precarga es nominal. La [auditoría mecánica](diseno-fabricacion-estudio.md#auditoría-mecánica-del-amarre-base-colisiones-y-revisión-estabilizada)
calcula las fuerzas de corte y revisa las interferencias del amarre estabilizado.
El arco completo de `73,5 mm` no deja salida lateral al brazo de `JI1`. El
[cierre de compatibilidad](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación)
recoge los brazos, las retiradas lineales de `85 mm`, la secuencia y lo que
queda para oferta del útil.

Se reserva una máquina con cuna a 8° y recorridos mínimos de 800 × 700 ×
500 mm. Las entradas de trayectoria exceden la caja de la pieza. Consulta
coordenadas, comprobaciones y tiempos en
`balance-tapa.json#/mecanizado_preliminar`, `#/revision_JA2` y el
[cálculo del ciclo](../scripts/fabricacion/calcular_ciclo_tapa.py).

### Validación digital, alcance y secuencia posterior de tapa (`results/fabricacion/balance-tapa.json`)

La validación geométrica de la herramienta de mandrinado exportada de CoroPlus ([`tapa-mandrinado.stp`](../data/cad/herramientas/tapa-mandrinado.stp)) en `data/fabricacion/resultados/validacion-tapa.json` (`scripts/fabricacion/validar_fabricacion_tapa.py`) y la auditoría mecánica/OCCT completa (`results/fabricacion/mecanica-tapa.json`, `revision_estabilizada`, desplazamiento de `B1/B2`, contrapuntos `CP1`/`CP2` y transferencia solapada `JI1→JI2`) se consultan en su documento dueño, el [diseño de estudio](diseno-fabricacion-estudio.md#auditoría-mecánica-del-amarre-base-colisiones-y-revisión-estabilizada). La fresa adoptada `RA200-114R38-13M` no tiene STEP de catálogo y se comprueba con una envolvente paramétrica (`DC 114,3`, `DCX 127`, `L 63 mm`) en el [cierre de compatibilidad](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación); [`tapa-planeado.stp`](../data/cad/herramientas/tapa-planeado.stp) corresponde a la fresa `Ø160` anterior. Para preparar CAM se adopta `revision_estabilizada`, quedando pendiente la simulación continua de barrido con útil, barras, portafresa y husillo reales.

No se han realizado ensayos físicos de corte, lavado, extracción, secado, rigidez o cronometraje. El presupuesto temporal posterior (`scripts/fabricacion/calcular_balance_tapa.py`, campaña `1.000` tapas, lote `4` tapas en lavado) se registra en `results/fabricacion/balance-tapa.json#/operaciones_finales_hipotesis` y `#/residencia_fisica_serie_s`:

- **`TAP-R` (Recepción común, `90,6 s` eq.):** verificación de lote, material y reserva `s_min − U ≥ 1,10 mm` (`PC-TAP-1`).
- **`TAP-01` (Escenario activo `E1` ATC):** **`312,242 s` ciclo / `313,442 s` ocupación** (`144 s` manuales, arco abierto `R = 80,0 mm` y `CP1/CP2` hidráulicos; cota del DES `312,858 s` / `314,058 s`; `4` conjuntos preajustados, cuna `8°`, `PC-TAP-2`). Antecedente `E0`: `444,858 s` ciclo / `446,058 s` ocupación.
- **`TAP-02` (Desbarbado, `192,295 s` eq.):** rascado de `14` bocas y `4.399,730 mm` de contorno exterior (`87,995 s` a `50 mm/s`), aristas `ISO 13715 [−0,20; 0,0] mm` (`PC-TAP-3`).
- **`TAP-03` (Lavado acuoso en cesta de `4`, `53,1 s/pz` ocupación):** `210 s/lote` (`80` carga/descarga + `35` lavado + `20` aclarado + `15` drenaje + `60` secado) más la espera de lote; cámara `800×800×600 mm` (ref. `NOYEN Compact 800`, sin validar ciclo ni chorros), `PC-TAP-4` (`ISO 16232 ≤ 3,0 mg/tapa`).
- **`TAP-04` (Control final y protección, `135,6 s/pz` eq.):** `90 s` de inspección (`100 %` visual, `Ø10 H11` P/NP, planitud `≤ 0,05 mm`, `Ra ≤ 1,6/3,2 µm`) + `45 s` de identificación/protección incluidos (no sumar de nuevo), `PC-TAP-5`.

Los detalles de frecuencias compartidas de laboratorio y criterios de aceptación de tapa se conservan en la [ficha técnica de la tapa](definicion-tecnica-piezas.md#ficha-de-tapa-de-culata). El lavado sigue al desbarbado con manipulación limpia; no conformes segregados en posición identificada sin reparación definida.

#### Controles de parada, cuarentena y flujo de calidad de la tapa (`PC-TAP-1` a `PC-TAP-5`)

```mermaid
flowchart TD
    IN[Preforma AC-46000 HPDC] --> PC1{"PC-TAP-1: Recepción TAP-R\nReserva s_min−U≥1,10 mm, Ø8±0,20 junta y Ø7,4±0,20 brida"}
    PC1 -- Conforme --> OP1[TAP-01: Mandrinado Ø10 H11 + Planeado RA200 Ø114]
    PC1 -- No conforme --> QT1[Q-TAP-1: Retención lote recepción]
    OP1 --> PC2{"PC-TAP-2: Primera pieza / ajuste\nPlanitud ≤0,05, N·x=82,141±0,10, P/NP Ø10 H11"}
    PC2 -- Desviado --> AJ[Reajuste / parada amarre]
    AJ --> OP1
    PC2 -- Conforme --> OP2[TAP-02: Desbarbado 14 bocas y 4.399,7 mm]
    OP2 --> PC3{"PC-TAP-3: Visual rebabas / aristas\nISO 13715 [−0,20; 0,0] mm, sin rayado junta"}
    PC3 -- Rebaba / defecto leve --> OP2
    PC3 -- Daño en junta --> REJ[REJ-TAP: Cuarentena / segregación rechazo]
    PC3 -- Conforme --> OP3[TAP-03: Lavado acuoso lote 4 tapas]
    OP3 --> PC4{"PC-TAP-4: Secado + Auditoría ISO 16232\nResiduo ≤3,0 mg, <100/<200 µm c/300 pz"}
    PC4 -- Humedad o residuo alto --> OP3
    PC4 -- Conforme --> OP4[TAP-04: Control final, Ra, CMM c/20 pz y protección]
    PC4 -- Lote fuera de límite --> QT2[Q-TAP-2: Cuarentena lote lavado]
    OP4 --> PC5{"PC-TAP-5: Liberación final\n100 % P/NP, planitud, Ra, trazabilidad"}
    PC5 -- Conforme --> OUT[Bastidor terminado liberado]
    PC5 -- No conforme --> QT3[Q-TAP-3: Segregación no conforme]
```

#### Resumen reproducible de recursos, residencia, sensibilidad y escenarios de `TAP-01`

Para `300.000` buenas/año (`303.461` entradas con `η = 0,9906`, `5.640 h/año`, `takt = 66,908104 s/entrada`, **VDI 3423 `A_T = 99,6 %`** en máquina CNC y **`f = 0,85`** en puestos manuales; `results/fabricacion/balance-tapa.json` y `results/fabricacion/recuento-puestos.json`), se adopta el escenario **`E1` con ATC** (`4` conjuntos preajustados) con **`5` centros `TAP-01`**; el DES usa como cota `312,858 s` de ciclo / `314,058 s` de ocupación / `144,0 s` manuales. La ocupación equivalente, la residencia en serie, el tiempo de operario y los puestos de la familia están en los registros. Si `CP1/CP2` exigieran una intervención manual separada de `30 s`, `TAP-01` necesitaría un centro más (`#/analisis_riesgos_04_05`). `E0` sin ATC queda como antecedente, y los escenarios con actuadores solapados o con sonda quedan cuantificados sin activar (`#/comparativa_escenarios_TAP_01`). El campo `#/escenarios/0/intervalo_objetivo_s` de `balance-tapa.json` es el intervalo por pieza buena; el dimensionado usa el takt por entrada.

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/fabricacion/balance-tapa.json --pointer /resumen_operario_y_ocupacion
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/fabricacion/balance-tapa.json --pointer /comparativa_escenarios_TAP_01
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/fabricacion/recuento-puestos.json --pointer /puestos
```

## Fichas de operación y escenario de ruta completa

Las tablas de [culata](#secuencia-de-cul-01-y-transferencia-de-referencias) y
[tapa](#ciclo-repetitivo-preliminar-de-la-tapa) recogen las secuencias de estudio
que se usan para reproducir las rutas. Las entradas de operación (`data/fabricacion/operaciones-estudio.json`)
contienen condiciones, auxiliares, comparadores y limitaciones por fila.
Los requisitos se consultan en el diseño, sin convertir una ficha de catálogo
en máquina seleccionada o propiedades de lote.

CUL-01.3 consume PF-CUL-J y el plato funcional Ø63; su cierre nominal puede
alimentar el dimensionado según el alcance confirmado.

### Casos mecánicos, tiempos y condiciones de adopción

Los casos de amarre (`data/fabricacion/casos-comprobacion-amarres.json#/definicion_operativa`)
son dueños de estados, contactos, cargas, posiciones y condiciones de contorno.
Los límites de rigidez permanecen en los registros dueños y en
[rigidez de amarres](diseno-fabricacion-estudio.md#estado-de-las-comprobaciones-de-rigidez).
El cierre nominal de culata excluye cargas y rigidez según el
[alcance de la fase](diseno-fabricacion-estudio.md#alcance-del-cierre-nominal-de-culata).

Los totales de ruta (`data/fabricacion/tiempos-ruta-estudio.json#/totales`)
son la referencia numérica de residencia y ocupación por recurso. Culata
consume CUL-01.3 con PF-CUL-J. No se suman de nuevo subtotales históricos.

Cada fila separa corte, aproximación, cambios, manipulación y control.
El registro conserva preparación por fila; el recuento estático de estudio agrupa los
reglajes compartidos como hipótesis explícita y los prorratea por campaña.
En operación (`planta.entradas()`), las estaciones dedicadas monorreferencia parten ya
montadas en régimen sin montaje periódico automático (`lote_preparacion = 0`), separando
el recuento estático de estudio y la puesta en servicio de la operación diaria; el reglaje
solo se carga ante intervenciones reales (cambio de amarre en el tercer centro de
`OP-60/110`, reposición manual por desgaste, aperturas o averías).
La sensibilidad 0,8–1,5 explora duración y no cubre errores de modelo o colisiones.
Quedan fuera colas, retención y transporte interpuesto sin definir.
Sumar residencias de recursos distintos no produce una cadencia de planta.
El [recuento de puestos](distribucion-planta.md#recuento-nominal-de-puestos)
incluye la preparación amortizada de tapa y la preparación agrupada de culata.
Mantiene los términos abiertos y no selecciona equipos.

Para recalcular los tiempos desde las entradas guardadas y publicar
`tiempos-ruta-estudio.json` en SQLite:

```powershell
.\scripts\uv.ps1 run --locked python scripts/fabricacion/calcular_ruta_completa.py
```

### Reposición de herramienta gastada y cambio de fresa

Los tiempos de ciclo incluyen el cambio automático de herramienta (ATC), pero no
la reposición por desgaste. Como referencia prudente de vida en taladrado profundo
de cigüeñal (`42CrMoS4`, 12 taladros de 5 mm), un caso publicado da
[97 piezas por broca](https://www.machinery-market.co.uk/news/12246/Drilling-up-to-50x-diameter-in-steel),
lo que a `54,5 pz/h` supone cambios frecuentes en el conjunto de `OP-60/110`
(referencia prudente porque nuestra pieza tiene cuatro galerías; no se extrapola
a otras herramientas).

- **Herramienta gemela en almacenes con sitio:** comprobadas las posiciones de
  cada cargador a partir del [inventario comercial](inventario-equipos-comerciales.md#equipos-de-producción-y-auxiliares)
  y las operaciones de cada ruta:
  - `CUL-01` y `TAP-01` (`Lagun L2000`, ATC de `30` posiciones): con las fresas
    grandes en posición alterna, todas las etapas tienen posiciones libres y
    admiten herramienta gemela.
  - `OP-20` (`Haas ST-30L`, torreta de `12` posiciones): admite herramienta gemela
    para las tres pistas (confirmar con torreta definitiva).
  - `OP-60/110`: se pide ATC con gemela para cada programa y gestión independiente
    de la vida de cada broca. Una oferta monohusillo sin cargador necesita su
    propio contraste anual con reposición manual y primera pieza verificada.
  - `OP-30/40/50` (`Komatsu GPM320`): sin almacén interno de fresas de repuesto;
    cambio manual asistido por las dos plumas de columna de `250 kg` descritas en
    [distribución en planta](distribucion-planta.md#parque-de-partida-para-el-inventario-comercial).
- **Preparación, escalonamiento y responsables:** el especialista de utillaje de
  `SUP-04` (`1` persona/turno en `cobertura-turno.json#/calidad_y_utillaje/utillaje_y_coordinacion_por_turno/tecnico_utillaje_preajuste_sup04`)
  monta y preajusta los juegos en el banco de preajuste y programa los relevos de
  vida para **escalonar los cambios** y evitar que coincidan máquinas de la misma
  etapa. La reposición en ATC la ejecuta el operario de zona o `SUP-04` durante
  ciclo o parada breve; el cambio de fresa en `OP-30/40/50` con pluma lo realiza
  el operario de `OP-30–50` con apoyo de `SUP-04` o mantenimiento, seguido de
  verificación de primera pieza buena.
- **Vida de herramienta en aluminio:** hay casos publicados en culatas, ninguno en AlSi7Mg ni
  transferible sin ensayo: `40.000` culatas con PCD en AlSi9Cu1
  ([Sandvik Coromant](https://eurotec-online.com/improved-milling-performance-in-the-automotive-industry)),
  `300.000` y `150.000` agujeros en AlSi10MgCu y AlSi9Mg
  ([Unimerco](https://www.senkeles.com/dimg/dosyalar/Cylinderhead_061_1082.pdf)) y
  `3.000` piezas con broca de metal duro en A356
  ([Allied Machine](https://alliedmachine.cld.bz/Superion-Solid-Carbide-and-PCD-Drilling-Solutions/6/)).
- **Efecto del preajuste externo:** en un caso reduce el cambio de una barra de mandrinar de
  `15 min` a menos de `1 min` en husillo
  ([Next Generation Tooling](https://www.nextgentooling.com/news/category/set-up-reduction/2)).
- **Limitaciones declaradas:** no existen datos publicados para esta planta sobre
  los minutos por cambio de herramienta gastada y hasta la primera pieza buena, la
  vida de la fresa interior de `OP-30/40/50` o de la broca de `OP-60` en nuestras
  condiciones, ni el peso de la fresa de la `GPM320` con su soporte (`250 kg` es
  un supuesto pendiente de confirmación por el fabricante). La oferta se evalúa
  con los tiempos de intervención y las vidas del conjunto completo.

#### Bandas de reposición

La planta nominal del [motor](../src/simulador/planta.py) adopta el escalonamiento
y las gemelas de la oferta de referencia. Se exigen **2 min como máximo por recarga de brocas de
OP-60 o de OP-110, 15 min por cambio de disco y 5 min por recarga de cada etapa
de aluminio**. Son tiempos de máquina parada. La verificación de primera pieza
tras el disco se suma aparte. Se mantienen los tiempos de muela y torretas de
la tabla y se exige la banda corta como mínimo. La compra queda condicionada
a repetir el [contraste anual](criterio-modelado-evaluacion.md#decisión-sobre-una-campaña-de-fiabilidad)
con la oferta real. Estos topes forman un conjunto ensayado, sin garantía de
monotonía al cambiar las coincidencias entre paradas, averías y relevos.

Las siguientes entradas de [sensibilidad](../scripts/simulacion/sensibilidades_motor_des.py)
son hipótesis de compra. Cada pareja indica piezas por juego en las bandas corta y
larga. La recarga agrupada de dos juegos preajustados ocupa 120 s tras consumir
ambos en el contraste `parque_atc_corta`. En la oferta de referencia la recarga de aluminio
se amplía a 300 s. El salto a la gemela queda en ciclo. Se supone espacio para ella también
en OP-100, pendiente de comprobar con la oferta.

| Operación | Piezas por juego | Intervención en máquina |
| --- | --- | --- |
| OP-60 y OP-110 | 100 / 150 y 330 / 500, respectivamente | 300 s por juego manual o recarga agrupada por operación |
| OP-30/40/50 | 1.200 / 5.000 | 900 s por disco preajustado con pluma, un contador común para las tres operaciones |
| OP-90 | 4.200 / 5.900 | 1.200 s por muela, diamantado en ciclo |
| CUL-01 y TAP-01 | 500 / 1.500 | Recarga agrupada por etapa |
| OP-20 y OP-100 | 300 / 500 | Recarga agrupada por torreta |

La recepción del equipo debe comprobar las prácticas que permiten esos tiempos.

- El control debe avisar antes del agotamiento, pasar a la gemela cualificada y
  conservar los contadores de ambos programas al alternar amarres. La gestión
  de grupos de [SINUMERIK ONE](https://cache.industry.siemens.com/dl/files/996/109973996/att_1295726/v1/ONE_tool_manage_fct_man_0724_en-US.pdf)
  y el [preajuste externo de ZOLLER](https://solutions.zoller.info/de/einstellen-und-messen/home)
  ilustran funciones complementarias. Se debe demostrar la transferencia de
  correctores y la detección en máquina de una gemela ausente o fuera de tolerancia.
  Si el plan de control exige primera pieza, se vuelve a simular con verificación.
- Para OP-60/110 se comprobarán el alojamiento y el intercambio de la broca más
  larga con su portaherramientas, así como la presión y el caudal de refrigerante
  en punta. [WIDMA Flex OH](https://www.widma.com/product/flex-series-machines/flex-oh-series-flex-machine-for-crankshaft-oil-hole-drilling/)
  ilustra la integración de ATC y refrigeración en taladrado de galerías.
  [HELLER](https://www.heller.biz/en/services/retrofit-packages/retrofit-packages-finder/products/in-process-tool-breakage-monitoring-vn9100080)
  comprueba la punta en el almacén durante el cambio. Su detector tiene límites
  geométricos y de rotura detectable. El proveedor deberá demostrar para cada
  programa que el control impide usar una broca dañada dentro del umbral acordado.
  Esta comprobación de herramienta no acredita las dimensiones del taladro.
- En fresado se cronometra la retirada y el montaje del disco completo. La
  renovación de plaquitas sobre el juego retirado se hace en SUP-04, como en
  la separación entre cambio e indexado externo que muestra
  [WFL](https://www.wfl.at/en/newsroom/news/detail/kurbelwellen-effizient-vorbearbeiten-wfl-setzt-mit-dem-neuen-scheibenfraesaggregat-erneut-einen-hohen-massstab).
  El proveedor debe confirmar el medio de elevación para la GPM320.
- En rectificado se distingue el diamantado con compensación CNC sobre la
  muela instalada, descrito por [JUNKER JUCRANK](https://www.junker-group.com/grinding-machines/products/jucrank/),
  de la parada para sustituirla y verificar la primera pieza.

Las bandas proceden del diseño del ensayo. El caso de [Seco](https://www.secotools.com/article/case_studies__crankshaft)
ilustra el fresado por juegos de plaquitas y [Komatsu](https://www.komatsu.com/en-us/products/equipment/machine-tools/crankshaft-processing-machines/gpm320)
exceptúa la GPM320 del cambio sin grúa. [Tyrolit GENIS](https://www.tyrolit.pl/fileadmin/products/doc/eeb80da3120c_gb-0909_genis_rz_low.pdf#page=4)
ilustra el uso de CBN en cigüeñales de 42CrMo4. Las bandas
exploran la menor profundidad de OP-110 frente a OP-60, el filo limitante de
cada etapa de aluminio y el torneado. Los tiempos y esas vidas requieren ensayo
del proveedor. SUP-04 prepara los juegos fuera de máquina. Su cola, el reafilado
y las existencias de herramientas quedan fuera del DES.

### Centros compartidos de `OP-60` y `OP-110`

`OP-60` amarra en pistas en bruto y `OP-110` en apoyos rectificados, así que los tres
centros no alternan libremente:

- Un centro queda fijo en `OP-60`, otro en `OP-110` y el tercero cambia de operación.
- El tercero cambia cuando la otra operación reúne una campaña y él ya ha hecho la suya, y
  paga el reglaje de la operación que monta. La campaña es de `48` piezas, doce cunas.
- Con el cambio pagado, estos centros son el cuello del cigüeñal. Por eso llevan delante la
  mayor cola de la línea, hasta `64` piezas por operación. Una campaña igual a la cola los
  dejaba sin piezas, y con menos campaña o menos cola la admisión se perdía más veces con las
  averías y el calentamiento de cada apertura.
- Lo bruto y lo rectificado esperan en cunas separadas. Mezclarlos expone los apoyos
  rectificados a viruta y finos
  ([Tungaloy](https://tungaloy.com/wpdata/wp-content/uploads/GC_2023-2024_US_UsersGuide.pdf#page=37),
  [Filtra Systems](https://www.filtrasystems.com/products/metal-cutting-filtration/)).

No bastan dos centros en `OP-60` y uno en `OP-110`, porque la carga de `OP-110` supera un
centro. El cambio se cuenta como un reglaje completo por prudencia: los cambiadores de
palés ([Midaco](https://www.midaco-corp.com/faq/), `6–30 s`) y el amarre de punto cero
([KOSMEK](https://www.kosmek.co.jp/english/ap/zpcs/index.html)) lo acortarían, pero no se ha
encontrado el tiempo publicado de un cambio de útil en una línea de cigüeñal ni un caso con
estas dos operaciones. Hay líneas flexibles con centros de mecanizado
([FEUER](https://feuer-pt.de/en/production/),
[Starrag](https://star-digital.starrag.com/en-us/p/issues/issue-02-2016/market-conquered-with-flexibility-1206.html))
y máquinas dedicadas ([Komatsu NTC](https://ntc.komatsu/en/product/crankshaft)).

## Esperas, calidad y retornos comunes

| Punto candidato | Motivo funcional | Regla |
| --- | --- | --- |
| Recepción pendiente | Documentación, identificación o inspección sin resolver | Retener separado de preformas liberadas; la devolución al proveedor se decide fuera del flujo disponible |
| Entrada de cada familia | Abastecimiento y desacoplamiento de la logística | Posiciones identificadas por familia; capacidad y prioridad por definir |
| Entre bloques | Diferencias de ciclo, transferencia, avería o control | Capacidades discretas (`WIP-CUL-1`, `WIP-TAP-1`, `WIP-CIG-1/2A/2B/3`, `ESP-CUL-*`) y envolventes comerciales ya definidas a nivel de estudio en `data/distribucion-planta/resultados/encaje-comercial.json` y [criterio de modelado](criterio-modelado-evaluacion.md#piloto-integrado-por-ventanas-y-capacidad-anual) sin crear un buffer obligatorio tras cada máquina; pendientes ingeniería física de contenedores/maniobras y envolventes definitivas de fabricante |
| Antes y después del lavado | Disponibilidad del lavado y recepción de la descarga | Distinguir pieza sucia de limpia y proteger la salida; tamaños de espera ya definidos a nivel de estudio (`WIP-CUL-1`, `WIP-TAP-1`, `WIP-CIG-2A/2B/3` en `encaje-comercial.json` y `criterio-modelado-evaluacion.md`), pendientes la ingeniería física de contenedores/maniobras y las envolventes definitivas de fabricante |
| Retención de calidad | Pieza o lote sin liberar | Retirarla del flujo conforme, bloquear consumo y expedición, y aplicar la clase de su puerta y la [reserva de retención](distribucion-planta.md#retención-de-auditorías) |
| Producto terminado | Pieza liberada pendiente de pedido o entrega | Conservar protección y estado; sin mezclar pendiente de control con disponible |

No se adopta un catálogo de defectos ni una ruta de reparación. La pieza no conforme se retiene. El [rendimiento de diseño](rendimiento-produccion.md) se aplica de forma agregada. Las puertas carecen de tasas de rechazo y tiempos de decisión asignados. El rechazo se segrega y recibe un destino autorizado; no se trata automáticamente como viruta de mecanizado.

### Capacidad de proceso, primera pieza buena y contención

No existe un estudio físico de capacidad de proceso en el TFG. Como requisito de compra, cualificación de máquinas y control en serie:

- **Cotas críticas y requisito `Ppk > 1,33`:** se adopta **`Ppk > 1,33`** en producción en serie sobre las características críticas de cada familia —tomando como referencia los requisitos de cliente de [Ford (IATF CSR Nov. 2026 SCCAF)](https://www.iatfglobaloversight.org/wp/wp-content/uploads/2026/11/Ford-IATF-CSR_Nov-2026-SCCAF.pdf), como **requisito de aceptación y no como resultado acreditado de la planta**—:
  - *Culata:* planitud y rugosidad del plano inferior datum `A` (`0,05 mm`, `Ra ≤ 0,8 µm`), planitud/perfil de cierres superiores (`0,03 / 0,05 mm`), diámetros de guías (`Ø6,000–6,010 mm`), cajas de asiento (`Ø31,000–31,020` / `Ø35,000–35,020 mm`), coaxialidad guía–caja (`0,030 mm`) y limpieza técnica (`CUL-03`).
  - *Tapa de culata:* planitud y rugosidad del plano de junta, diámetros y posición/coaxialidad de mandrinados (`PC-TAP-2`) y limpieza técnica (`PC-TAP-4`).
  - *Cigüeñal:* diámetros, excentricidad, fase y rugosidad (`Ra ≤ 0,25 µm`) de apoyos y muñequillas (`PC-CIG-6`), capa templada y dureza (`PC-CIG-4/5`), posición de taladros de brida (`OP-110`), limpieza en galerías (`≤ 1,5 mg`) y total (`≤ 5 mg`, `PC-CIG-7`), y desequilibrio residual (`≤ 15,0 g·mm/plano`, `OP-130`).
- **Primera pieza buena y retención sospechosa:** se exige verificación y liberación de **primera pieza buena** tras cada apertura (fin de semana, festivo o agosto), tras cada cambio de herramienta gastada o reajuste y tras cada avería (salvo averías puramente auxiliares sin impacto en geometría, receta ni amarre, documentadas por Calidad). Ante cualquier no conformidad detectada en un control periódico o tras incidencia, se **retiene todo lo producido desde la última comprobación conforme** en los recintos de cuarentena (`Q-CUL`, `Q-TAP`, `Q-CIG-FIN` / `Q-CIG-90/120`) hasta inspección al 100 % o disposición autorizada. IATF 16949 §8.5.1.3 pide verificar el ajuste y validar primeras y últimas piezas cuando proceda ([FAQ 23](https://www.iatfglobaloversight.org/wp/wp-content/uploads/2021/04/IATF-16949-FAQs_April-2021.pdf#page=20)). La selección de puestos y el tiempo de comprobación son hipótesis de planta. No se ha encontrado un tiempo publicado hasta la primera pieza buena; solo referencias parciales de CMM ([Renishaw](https://3dmicrosurf.ro/wp-content/uploads/2021/07/REVO_high_performance_5-axis_measurement.pdf), [Inspection Engineering](https://inspectionengineering.com/automotive-case-study-2/)). El reparto entre calibre en puesto y CMM sale del plan de control.
- **Capacidad de `SUP-03` en apertura:** el contraste de carga de la CMM y el técnico en la apertura del domingo consta en [distribución en planta](distribucion-planta.md#carga-de-laboratorio-para-el-estudio).

Cada espera `ESP-CUL-*` reserva tres plazas de cuna llena y una de intercambio de cunas vacías para el flujo conforme. La pieza retenida por calidad queda fuera de esas plazas. El DES de reparto local no añade por esa retención una parada de CNC. La espera de un resultado de auditoría ya previsto retiene la pieza o el lote y no reserva puesto, equipo ni persona. Los `210 s` de `CUL-R`, los `630 s` de `CUL-04` y los `96 s` de `OP-140` permanecen en su puesto. En `SUP-03`, las horas de tapa se integran dentro de la carga humana total de laboratorio de las tres familias ([distribución de planta](distribucion-planta.md#carga-de-laboratorio-para-el-estudio)).

| Puerta | Condición | Clase y destino |
| --- | --- | --- |
| `CUL-R` | Preforma o lote sin liberar | **Retención** en recepción, separada de lo liberado. El lote pasa a disponible en `ALM-ENT` tras su aceptación, y cada preforma pasa a la línea tras la comprobación unitaria. |
| `CUL-01` | Desviación en un control intermedio | **Retención** junto a la detección, antes del lavado. |
| `CUL-02` | Dimensión pendiente o no conforme, o rebaba tras el control | **Retención** antes de `CUL-03`. |
| `CUL-03` | Lavado, aclarado o secado no conforme | **Retención** junto a la detección. La cualificación física del método queda fuera del TFG. |
| `CUL-04` | Resultado pendiente o en revisión | **Retención** junto a la detección. La aceptación documentada vuelve a la puerta de liberación. |
| `CUL-04` | Rechazo confirmado | **Segregación** al destino autorizado. Sin ruta de reparación. |
| `PC-TAP-1` | Lote de recepción no conforme | **Retención** en `Q-TAP-1`. La rama conforme sigue a `TAP-01`. |
| `PC-TAP-2` | Primera pieza desviada | **Vuelta** a `TAP-01` tras el reajuste del amarre. |
| `PC-TAP-3` | Rebaba o defecto leve, con junta intacta | **Vuelta** a `TAP-02`. |
| `PC-TAP-3` | Daño en la junta | **Segregación** a `REJ-TAP`. |
| `PC-TAP-4` | Humedad o residuo alto | **Vuelta** a `TAP-03`. |
| `PC-TAP-4` | Lote fuera de límite | **Segregación** a `Q-TAP-2`. |
| `PC-TAP-5` | No conforme en la liberación final | **Segregación** a `Q-TAP-3`. |
| `PC-CIG-1` | Grieta, pliegue de forja o discontinuidad interna que intercepta una superficie final o el corredor `CIG-5` | **Sin recuperación**. Rechazo automático en recepción. |
| `PC-CIG-1` | Resto sin liberar, incluidos `+QT`, integridad, reserva y banda de guarda | **Retención** del lote en recepción. |
| `PC-CIG-2` | Desviación de pistas, muñequillas, excentricidad o fase | **Retención** en cuarentena. Sin retorno a `OP-20`..`OP-50`. |
| `PC-CIG-3` | Obstrucción o rotura de broca | **Sin recuperación**, a `REJ`. |
| `PC-CIG-3` | Desviación de broca sin obstrucción ni rotura | **Retención** junto a `OP-60`. |
| `PC-CIG-4` | Grieta térmica | **Sin recuperación**, a `REJ`. |
| `PC-CIG-4` | Fallo de receta o de energía sin grieta | **Retención** junto a `OP-70`, antes del horno. |
| `PC-CIG-5` | Fisura o alabeo por encima del límite | **Sin recuperación**, a `REJ`. |
| `PC-CIG-5` | Dureza fuera de criterio, sin fisura ni alabeo fuera de límite | **Retención** junto a `OP-80`. |
| `PC-CIG-6` | `Ra > 0,25 µm` con los diámetros en cota | **Vuelta** por `OP-95` y nueva comprobación en `PC-CIG-6`. |
| `PC-CIG-6` | Cota geométrica no conforme | **Sin recuperación**, a `REJ`. No pasa por `OP-95`. |
| `OP-110` | Auditoría de brida no conforme | **Retención** de la pieza para revisión. |
| `PC-CIG-7` | Rebaba o suciedad en la inspección visual o el boroscopio | **Vuelta** a `OP-120`. |
| `OP-130` | Desequilibrio fuera de `≤ 15,0 g·mm/plano` tras la corrección, o zona prohibida | **Retención** junto a `OP-130`. |
| `PC-CIG-8` | No conformidad final de pieza o lote, incluida la limpieza | **Segregación** en `Q3`. Sin relavado. |

Correspondencia entre los códigos de ruta y los recintos dibujados en el [layout comercial](distribucion-planta.md#retención-de-auditorías): `Q-CUL` cubre la retención y segregación final de `CUL-04`; `Q-TAP` cubre el cierre de `TAP-04` (`Q-TAP-3`) y la retención tras lavado de `TAP-03` (`Q-TAP-2`), mientras `Q-TAP-1` corresponde a recepción aluminio (`Q-REC-AL`) y `REJ-TAP` se segrega junto a `TAP-02`; en cigüeñal, `Q-CIG-FIN` corresponde a `Q3` (`PC-CIG-8`), `Q1` a `Q-REC-FE`, las retenciones de `PC-CIG-6` y `PC-CIG-7` a `Q-CIG-90` y `Q-CIG-120`, y los rechazos `REJ` (sin recuperación) se segregan en punto de detección hacia destino autorizado sin recinto propio de retención.

El programa mantiene las `303.461` entradas por familia (`η = 0,9906` y
reserva estadística descrita en el [rendimiento de fabricación](rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas)).
Cada retorno a `OP-95`, `OP-120`, `TAP-01`, `TAP-02` o `TAP-03` vuelve a
ocupar la operación. Para estimar la carga se requieren, por puerta y
causa, el número inspeccionado, las piezas que vuelven, el número de
vueltas por pieza, los segundos adicionales de equipo y de atención y
los tiempos de traslado y nueva inspección. Registrar también el destino
final y las bajas por muestreo. Las horas adicionales de cada recurso se
obtienen sumando el tiempo de cada nueva intervención, incluidos los
reglajes que provoque. Sin esos datos, la planta simulada devuelve el `2 %` en cada puerta
(`PUERTAS` en [`planta.py`](../src/simulador/planta.py)), una vez por pieza:

- Tras `TAP-02`, la rebaba vuelve a `TAP-02`. Tras `TAP-03` se relava la cesta entera, y tras
  `OP-120`, la pieza.
- Tras `OP-90`, la rugosidad recuperable pasa por `OP-95` y sigue a `OP-100`, sin repetir el
  rectificado. `OP-95` no ocupa máquina ni operario en el modelo: solo alarga la espera.
- Tras `CUL-02`, la pieza queda retenida hasta que Calidad la libera, porque la ruta no tiene
  reparación.

## Fuentes y límites

Los precedentes de JLR y GROB y su alcance están en el
registro de ejemplos industriales de distribución (`data/distribucion-planta/fuentes/fuentes.json`).
Respaldan estudiar mecanizado, lavado y control dentro de cada familia, pero
no transfieren geometría, ciclo ni estaciones al caso. En particular, la
instalación de asientos/guías del ejemplo GROB queda fuera de nuestra ruta.

Las copias, citas y localizadores de los ejemplos de Menon e IIC se conservan
en el registro de fuentes de rutas (`data/distribucion-planta/fuentes/rutas-fuentes.json`).

| Fuente y pasaje | Aportación al recorrido | Límite de la aplicación |
| --- | --- | --- |
| [Menon: ejemplo de taller de mecanizado](https://www.menon.in/machinshop.html); apartado de características | Declara líneas de culata, taladrado robotizado y lavado, además de carga/descarga automatizada | La página reúne culatas y bloques; no permite asignar todos sus taladros a nuestra culata ni copiar sus capacidades |
| [IIC: mecanizado y montaje de culatas](https://www.oemsupplier.com/project/cylinder-head-manufacturing-and-assembly/), recepción, mecanizado, inspección y limpieza | Describe recepción e identificación de fundiciones, varias operaciones de mecanizado, verificación y limpieza de culatas | Incluye ensamblaje y pruebas de otra frontera; no obliga a instalar componentes ni a reproducir su plan de inspección |

Estas evidencias respaldan las familias de operaciones desarrolladas. La propuesta de posición relativa de los apoyos y la
comparación I/U siguen siendo razonamientos del diseño; las fuentes no
demuestran su optimalidad. El orden de estudio y las transferencias de
amarre de este documento son propuestas propias apoyadas en las superficies
de entrega, no prescripciones de esas fuentes. La recuperación de
calidad no está adoptada.
