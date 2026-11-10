# Definición técnica de culata y cigüeñal

Estas fichas caracterizan las piezas del caso y separan lo medido, las decisiones de material y las propuestas de requisitos. No constituyen planos de fabricación liberados. Se mantienen piezas genéricas, sin asignar marca, modelo de motor o prestaciones. La tapa de culata entra como EN 1706 AC-46000-D-F, aluminio inyectado a alta presión en estado F. La ficha cierra la junta con la culata, los taladros de fijación, una sobremedida de 1,5 mm y el sólido de entrada que contiene la entrega. La pieza que apoya en la culata sigue siendo el sólido de entrega.

El [diseño de fabricación de estudio](diseno-fabricacion-estudio.md) fija
preformas nominales, referencias físicas de proceso, cargas y objetivos
numéricos de aceptación. En cigüeñal adopta P-CIG-5-C de estudio, con
puntas de 140° y tres nudos desplazados frente a P-CIG-5-B. Las mediciones
de cuerpos originales y revisiones geométricas 2 que siguen conservan su
alcance histórico; no acreditan ensayos ni tolerancias de un lote industrial.

Las [revisiones geométricas de entrega](../results/definicion-piezas/revision-entrega-fusion.json) están modeladas y guardadas aparte en Fusion y en [data/cad/entrega](../data/cad/entrega/). CUL-E-01, revisión geométrica 2, y P-CIG-5-B, revisión geométrica 2, definen la propuesta de entrega. Los volúmenes y masas de las tablas siguientes corresponden a los cuerpos originales medidos; no se trasladan a las revisiones.

El [diseño de estudio](diseno-fabricacion-estudio.md) conserva sus revisiones
posteriores P-CIG-5-C y CUL-E-02, esta última con radios y llano de las ocho
cajas medidos. La [especificación de preformas](suministro-preformas.md)
define los requisitos nominales y el procedimiento de recepción. Sus
objetivos propios no convierten las propiedades de suministro en garantías
demostradas ni modifican las decisiones de material de esta ficha.

## Base geométrica y procedencia

La inspección se ha realizado mediante el MCP de Autodesk Fusion 2706.1.14 el 2026-10-26. Se seleccionan exclusivamente el cuerpo «Cuerpo1» del componente «Culata» de «Culata v2», revisión 2, y el cuerpo «Cuerpo1» del componente «Ciguenal v1» de «Ciguenal v1», revisión 1. El ensamblaje de culata contiene otros componentes que no se agregan al alcance ni a su masa.

Las [mediciones y magnitudes derivadas](../results/definicion-piezas/README.md) conservan identificadores de documento, revisión, caras y huellas. Los originales STEP respaldan las mediciones históricas; para definir operaciones se usan los [pares de preforma y objetivo de estudio](../data/cad/README.md#base-para-las-operaciones-de-mecanizado). La huella de un STEP no demuestra por sí sola identidad BRep con un documento de nube. F000 es la primera cara del recorrido, con índice cero; las referencias Fxxx solo corresponden a la revisión medida. Las coordenadas y envolventes pertenecen a la definición del componente, no a la posición del ensamblaje.

Fusion reconoce un sólido de 785 caras en la culata y uno de 176 en el cigüeñal. Se conservan los límites de los [diagnósticos previos](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md): la lectura no repara ni certifica la validez topológica o funcional de los modelos. El material genérico «Acero» almacenado en Fusion no se adopta como especificación del material del caso.

La [comprobación de interfaces](../results/definicion-piezas/interfaces-fusion.json) amplía esa inspección con la adyacencia de las paredes de los conductos del cigüeñal y la comparación de ejes entre culata y válvulas. Antes de reutilizar Fxxx contrasta documento, revisión, tipos de superficie, envolventes y áreas de todas las caras con la medición original. Los umbrales numéricos de esa comparación no son tolerancias de fabricación. La lectura no altera el estado de modificación de los documentos ni los guarda.

## Ficha de culata

### Entrada, salida y magnitudes

| Característica | Estado y fundamento |
|---|---|
| Material elegido | **AlSi7MgCu0.5 T5**, fundición por gravedad, recibida del proveedor en esa condición. Decisión del caso; correspondencia UNE-EN exacta pendiente de cerrar. |
| Preforma de estudio | [PF-CUL-02](diseno-fabricacion-estudio.md#preformas-nominales), sólido nominal con reservas locales y masa de estudio 15,65 kg. PF-CUL-01 queda como antecedente por zonas. No hay suministro real caracterizado. |
| Pieza final | Cuerpo con ocho alojamientos de guía y ocho cajas de asiento en la revisión geométrica de entrega, sin instalar guías, asientos, válvulas, levas, tapa ni colector. Se conservan los ocho ejes a 8° de Z. Las cotas de estudio no fijan los ajustes ni la retención. |
| Envolvente XYZ medida | **566,90 × 270,00 × 80,56 mm**. No incluye útiles, apoyos o preforma. |
| Volumen de Fusion | **5.338,608 cm³**, precisión solicitada y devuelta VeryHigh. No es una medida de pieza física. |
| Masa nominal derivada | **14,20 kg**, usando 2.660 kg/m³ como referencia preliminar ya aceptada. La ficha Raffmetal publica 2,66 kg/dm³ aproximados para EN AC-45500, AlSi7Cu0,5Mg; no acredita equivalencia exacta con la denominación elegida ni propiedades T5. |

### Características e interfaces

![Características identificadas de la culata](../results/definicion-piezas/vistas/culata-caracteristicas.png)

Las [vistas originales de Fusion](../results/definicion-piezas/vistas/culata-inferior.png) permiten ampliar la geometría. Los rótulos se relacionan con estas características:

| ID | Geometría comprobada | Interpretación funcional y límite |
|---|---|---|
| CUL-1 | Cara inferior plana F784, z = 0. Caras superiores F255 y F258, z = 80,559 mm. | Plano de unión inferior alrededor de cámaras y caras de cierre superior. Falta el plano de bloque, junta y tapa conjugados para definir sellado y tolerancias. |
| CUL-2 | Cuatro cámaras, superficies cónicas F343, F342, F354 y F353. Ejes en x = −490,919; −376,919; −262,919; −148,919 mm, y = 0. Paso **114,00 mm**. Dos ejes de válvula por cámara, a **8° de Z**, cada uno con tramos cilíndricos colineales Ø3,5, Ø12 y Ø30 o Ø34 mm. | Los ocho tramos Ø3,5 F693–F700 coinciden con ejes y diámetros nominales de los vástagos del ensamblaje. No se denominan alojamientos de guía ni se confunden con los conductos de gases. La geometría no determina cilindrada ni una interfaz de entrega válida antes de instalar guías/asientos. |
| CUL-3 | Cuatro tramos cilíndricos laterales Ø30 mm, F279–F282, y cuatro Ø34 mm, F494–F497. | Bocas de escape y admisión, respectivamente, relacionadas por las transiciones tóricas con los ejes de válvula identificados. La entrega propuesta incluye los planos laterales F004/F251; las paredes de los conductos se conservan. No se certifica el comportamiento del flujo. |
| CUL-4 | Superficies cilíndricas parciales longitudinales Ø11 mm sobre dos ejes, y = 35,68 y −34,17 mm, z = 80,56 mm. F257, F329 y F638 pertenecen al primero. | Candidatas a apoyos de distribución. Tres caras no equivalen a tres apoyos. No acreditan ajuste ni alineación del alojamiento completo sin sus cierres conjugados. |
| CUL-5 | Taladros y fijaciones; ejemplos F000/F006 Ø10 mm y F015 Ø13 mm. | Falta distinguir tornillos, centradores y conexiones. Un cilindro liso no acredita una rosca o ajuste. |
| CUL-6 | Cavidades y ventanas entre cámaras y caras exteriores. | Deben identificarse refrigeración, lubricación y comunicaciones. La forma visible no acredita estanqueidad ni ausencia de rebabas internas. |

**Referencias propuestas para describir la geometría:** A = plano F784; B = plano longitudinal y = 0 que contiene los cuatro ejes de cámara; C = plano transversal por el eje de la cámara x = −490,919 mm. Permiten relacionar las características con la unión inferior. B y C son construcciones descriptivas, no datums de un plano aprobado. Faltan los elementos físicos de centrado y las interfaces conjugadas para establecer referencias de aceptación. No se deducen amarres.

### Entrega del cuerpo antes del montaje externo

La frontera ya está decidida en el [documento del caso](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md): la planta mecaniza los alojamientos y entrega el cuerpo lavado; guías y asientos se instalan fuera. La revisión modela las superficies nuevas sobre los ocho ejes medidos. Los diámetros de ajuste, la retención y la pared mínima admisible siguen sin valor.

La comparación se realiza en un mismo contexto de ensamblaje, sin mezclar coordenadas nativas y posiciones de los componentes. F693–F696 se corresponden con los cuatro vástagos de escape y F697–F700 con los de admisión. La diferencia nominal entre diámetro del tramo Ø3,5 y diámetro del vástago es nula dentro del cálculo; ello no acredita una holgura de funcionamiento. Esas superficies Ø3,5 no pueden asumirse como alojamientos para insertar guías de espesor positivo.

En cada eje existen además superficies Ø12 y Ø30/Ø34: por ejemplo, F696/F734/F594 en escape y F700/F735/F595 en admisión. La normal de las ocho caras Ø12 apunta radialmente hacia fuera del cilindro: **son superficies exteriores de salientes, no agujeros Ø12 para guías**. En las caras Ø3,5 y Ø30/Ø34 la orientación es interior. La colinealidad no acredita por sí sola un alojamiento de asiento o su ajuste. La definición previa al montaje requiere guía e inserto concretos y revisión del cuerpo. Las bocas laterales de CUL-3 tienen ejes a 90° de Z y son superficies distintas.

La [comprobación de adyacencia](../results/definicion-piezas/entrega-culata-fusion.json) relaciona cada una de las ocho paredes Ø3,5 con una transición tórica que también limita una boca lateral CUL-3 y la pared Ø30/Ø34 coaxial con la válvula. Cada una de estas últimas paredes linda con la transición y con una superficie cónica de cámara. Esta conexión por aristas identifica las superficies del modelo; no demuestra que la superficie cónica sea un apoyo de inserto ni define el mecanizado de la boca.

El mismo examen registra siete caras cilíndricas Ø11 en cada eje longitudinal CUL-4. En el eje de y = −34,168 mm son F736–F742; sus envolventes y caras adyacentes están en la traza. El recuento identifica caras parciales, no apoyos completos ni cierres.

| Característica a especificar | Aceptación que debe definir la planta | Interfaz externa necesaria |
|---|---|---|
| Alojamiento de guía en el cuerpo | Diámetro y longitud de inserción, forma, posición y orientación respecto de las referencias aprobadas, textura y aristas. | Diámetro exterior, material, longitud, ajuste y método de instalación de la guía. El diámetro interior final y la holgura con el vástago pertenecen al estado posterior al montaje. |
| Alojamiento de asiento en el cuerpo | Diámetro, profundidad, apoyo axial, forma y relación con el eje correspondiente, textura y aristas. | Dimensiones y material del inserto, retención y operaciones posteriores. La banda de contacto con la válvula no se acepta como superficie del cuerpo de aluminio sin inserto. |
| Cuerpo entregado | Identificación de revisión y lote, conformidad de las superficies mecanizadas, limpieza, secado y protección según criterios acordados. | Responsabilidad de instalación y acabado, controles posteriores y tratamiento de una no conformidad atribuible al alojamiento. |

La [revisión CUL-E-01, geométrica 2](../results/definicion-piezas/revision-culata-diseno.json) representa ocho alojamientos nuevos de guía y ocho cajas con fondo anular plano. Fusion devuelve un único sólido cerrado y, en cada fondo, una cara plana con dos lazos. Los fondos se han creado por mecanizado en la revisión; no se reutilizan los extremos de los salientes como apoyos de asiento.

El modelo utiliza Ø6 para las guías y Ø31/Ø35 para las cajas de escape/admisión como **cotas de estudio geométrico**, con anillos de 0,5 mm de ancho radial. No son dimensiones comerciales ni ajustes elegidos. Los diámetros conjugados, las longitudes útiles, la retención y los mínimos estructurales siguen sin valor. La adaptación a los componentes externos exige volver a comprobar la geometría.

El [alcance de entrega](../results/definicion-piezas/alcance-culata-entrega.json) identifica las ocho bocas de gases, los planos F004/F251 y las catorce superficies parciales de distribución. Conserva un censo de paredes cilíndricas interiores y contornos planos sin función acreditada: quedan excluidos del mecanizado de entrega. Las cavidades CUL-6 conservan su forma; no se les atribuye refrigeración o lubricación ni se añade ensayo de un circuito no identificado.

En el [modelo CUL-E-02](../data/cad/estudio/culata-radios-estudio.f3d), cada plano lateral es una cara continua cuyo contorno exterior alcanza X = −566,419 mm. Los lazos 1–4 de cada cara son bordes interiores de las bocas, no el contorno exterior de la superficie de junta. La boca extrema alcanza aproximadamente X = −505,919 mm en un lado y −507,919 mm en el otro. Estas cotas no definen la anchura necesaria de sellado ni justifican excluir el resto de la cara: la extensión funcional se concreta en las interfaces del estudio definidas abajo. La clasificación de los demás contornos por función desconocida tampoco excluye por sí sola el plano que los rodea.

Como referencia de la interfaz de escape, el ensamblaje de Fusion `Culata`, versión 4, contiene `Junta Colector:1` y `Colector Escape:1`. La cara de la junta que mira a la culata está en el plano F004; su contorno exterior ocupa X = −534,919…−104,919 mm y Z = 7,5…52,5 mm en coordenadas de la culata. La operación de solape de caras de Fusion devuelve 12 240,217 mm² de contacto coincidente, igual al área de esa cara de la junta; incluye cuatro contornos de bocas y otros huecos. Es una referencia geométrica del ensamblaje, no una comprobación de presión de contacto ni estanqueidad, y no define por sí sola la interfaz de admisión. El [estudio de Delprete y Rosso](https://saemobilus.sae.org/papers/exhaust-manifold-thermo-structural-simulation-methodology-2005-01-1076) ilustra que la unión de escape involucra colector, junta, culata y pretensión: su análisis no valida esta geometría ni proporciona una anchura universal de sellado.

### Interfaces laterales del estudio

La [definición geométrica de interfaces](../data/fabricacion/interfaces-laterales-culata.json)
conserva íntegra la huella de la junta de escape existente y define una
junta de admisión con el mismo contorno y las cuatro aberturas adaptadas
a Ø34 mm, en Z = 30,5 mm. La diferencia de 0,5 mm respecto de los centros
de escape se mide en CUL-E-02. No es una junta de admisión existente ni
una especificación del fabricante. La definición conserva un anillo nominal
continuo de 5 mm alrededor de cada boca como criterio propio del estudio,
sin atribuirle validación de estanqueidad en servicio.

Fusion comprueba contacto nominal completo de ambas huellas: 12.240,22 mm²
en escape y 11.435,97 mm² en admisión. El mecanizado adoptado cubre toda
esa superficie y un margen de proceso: X = −535,919…−103,919 mm y
Z = 7…53,5 mm. La reserva normal de 2 mm se limita a ese margen y a un
disco Ø16 mm en X = −550, Z = 30 para conservar el apoyo B existente.
El resto de F004/F251 se conserva colado, conservando su nominal. Esta
delimitación se fundamenta en la interfaz y en las referencias de proceso;
no se obtiene del límite de una trayectoria que colisiona.

La [preforma adoptada](../data/cad/estudio/preforma-culata-juntas.step)
contiene CUL-E-02 y conserva las demás reservas. La
[junta de admisión](../data/cad/estudio/junta-admision-estudio.step)
es un sólido separado de estudio. Ambos STEP superan la comparación
bidireccional tras reimportar. Una pasada con envolvente de cabeza Ø63 mm,
frente plano conservador Ø61,4, cuello Ø32, porta Ø50 y husillo Ø120
retira la reserva de ambas zonas sin invadir el nominal. El mismo plato
termina el disco del apoyo B; no requiere cepillado ni electroerosión.
Se comprueban la aproximación desde la derecha, la retirada y el cuerpo
no cortante frente a la preforma. El colector de escape queda a 2 mm del sólido de culata y a 1,5 mm tras
descontar el perfil colado. El amarre conceptual, la máquina funcional y
los tiempos se concretan en la [ruta](rutas-fabricacion.md#culata).
No se realiza estudio de cargas, rigidez o estructural en este cierre.

La ficha de [CoroMill 390 R390-063Q22-17M](https://www.sandvik.coromant.com/en-gb/product-details?c=R390-063Q22-17M&m=5745554)
aporta un comparador de Ø63 mm, cinco filos, ángulo de 90°, longitud de
40 mm y montaje en árbol de 22 mm. La envolvente ensayada es una
especificación funcional del estudio; no es el GTC de ese conjunto. No
se transfieren las condiciones de la CoroMill 245 Ø76 del escenario anterior.

### Requisitos propuestos y pendientes

| Zona | Propuesta fundamentada | Datos necesarios antes de fijar valores |
|---|---|---|
| Preforma | Composición, T5, integridad de fundición, geometría y sobrematerial local. | Designación EN AC exacta y condición por norma; plano de fundición, propiedades garantizadas y defectos admisibles. |
| Caras de unión | Planitud, relaciones entre caras y textura por zona de sellado. | Junta, presiones, temperaturas, apriete y rigidez. Sandvik M5C90 respalda considerar superficie y rebabas, no un límite universal de Ra o planitud. |
| Alojamientos y pasos | Tamaño, forma, posición, orientación y textura de las superficies que entrega la planta. | Piezas conjugadas, interferencias/holguras y condición previa al montaje externo. |
| Fijaciones | Posiciones respecto de referencias, profundidades, roscas donde correspondan y aristas. | Función de cada taladro y plano de interfaces. |
| Circuitos y entrega | Criterios de rebaba, partículas, secado y protección; estanqueidad donde se requiera. | Circuitos identificados, contaminante admisible, método y condiciones de ensayo. No se presupone una prueba ni presión de ensayo concreta. |

## Ficha de cigüeñal

### Entrada, salida y magnitudes

| Característica | Estado y fundamento |
|---|---|
| Material elegido | **42CrMo4 (1.7225), forjado, recibido +QT**. Se conserva la condición de suministro; no se asigna el «Acero» genérico de Fusion. |
| Preforma de estudio | [PF-CIG-02](diseno-fabricacion-estudio.md#preformas-nominales), sólido nominal con reservas locales y masa de estudio 30,31 kg. PF-CIG-01 queda como antecedente por zonas. Matriz y propiedades de suministro no quedan validadas. |
| Pieza final | Cuerpo mecanizado con inducción localizada en planta y acabado posterior. No se añaden nitrocarburizado, rolado ni tratamiento general para conseguir el +QT de entrada. |
| Envolvente XYZ medida | **726,70 × 152,00 × 160,00 mm**. |
| Volumen de Fusion | **3.549,812 cm³**, precisión solicitada y devuelta VeryHigh. |
| Masa nominal derivada | **27,69 kg**, aproximadamente 27,7 kg, con densidad típica de referencia Ovako de 7.800 kg/m³. No es masa medida, de preforma o máxima de lote. |

### Características e interfaces

![Características identificadas del cigüeñal](../results/definicion-piezas/vistas/ciguenal-caracteristicas.png)

Se conserva también la [perspectiva ortográfica](../results/definicion-piezas/vistas/ciguenal-iso.png). Los términos apoyos principales y muñequillas de biela siguen la distinción funcional de Sandvik; la asignación concreta se apoya en los ejes medidos del modelo.

| ID | Geometría comprobada | Función e interfaz por definir |
|---|---|---|
| CIG-1 | Cinco apoyos Ø64 mm sobre y = z = 0: F174, F155, F139, F111 y F095. Extensiones cilíndricas axiales 69,0; 31,0; 31,0; 31,0; 64,5 mm. | Giro respecto al bloque mediante cojinetes. Las extensiones de las caras no son anchuras útiles de cojinete. Faltan contacto, holgura, apoyo axial y lubricación. |
| CIG-2 | Cuatro muñequillas Ø60 mm: F163, F147, F125 y F103. Extensión axial 38,0 mm; paso 114,0 mm; excentricidad 44,0 mm. Disposición +Z, −Z, −Z, +Z en X creciente. | Articulación con las bielas. La carrera cinemática derivada es **88,0 mm**, s = 2e. No determina cargas, régimen o prestaciones. Faltan cojinetes, holgura lateral, radios y tolerancias de carrera/fase. |
| CIG-3 | Brida F003 Ø152 mm, espesor 16,7 mm; diez agujeros Ø10 mm sobre circunferencia Ø119 mm; cara extrema F002. | Unión al elemento que recibe el par. No acredita rosca, centrado o compatibilidad con una unión comercial. |
| CIG-4 | Extremo F069 Ø32 mm, extensión cilíndrica 146,0 mm. | Accionamiento/accesorios: faltan elementos conjugados, ajustes y detalles de transmisión de par. |
| CIG-5 | Doce caras cilíndricas Ø5 mm agrupadas con transiciones tóricas y NURBS en **cuatro conjuntos conexos de paredes**, con dos bocas sobre apoyos/muñequillas en cada conjunto. | Geometría de comunicación entre las parejas de superficies indicadas abajo. No son doce taladros independientes ni se ha validado una ruta de taladrado, capacidad de lubricación o caudal. |
| CIG-6 | Brazos, masas de compensación y transiciones entre diámetros. | Esfuerzos y compensación de masas: faltan análisis de fatiga y zonas autorizadas de corrección de desequilibrio. |

**Referencias descriptivas propuestas:** A = eje común de los cinco apoyos; B = cara F002, x = −656,70 mm; C = plano que contiene A y el eje de la muñequilla F163 en +Z. A expresa las excentricidades, B sitúa las cotas axiales y C fija la fase. El apoyo axial funcional y el sistema de referencias de inspección siguen pendientes. No se eligen sujeciones.

### Comunicaciones internas comprobadas

La adyacencia por aristas de las caras F070–F093 permite separar los siguientes conjuntos. Las caras de apoyo y muñequilla se identifican por su geometría, sin numerarlas según un orden funcional de motor.

| ID | Boca en apoyo principal | Boca en muñequilla | Tramos cilíndricos Ø5 mm | Transiciones |
|---|---|---|---|---|
| CIG-5-1 | F095 | F103 | F071, F072, F074 | F070 y F073, tóricas. |
| CIG-5-2 | F111 | F125 | F077, F078, F081 | F075, F076, F079 y F080, NURBS. |
| CIG-5-3 | F139 | F147 | F084, F087, F088 | F082, F083, F085 y F086, NURBS. |
| CIG-5-4 | F155 | F163 | F090, F091, F093 | F089 y F092, tóricas. |

En un punto de cada una de las 24 caras de pared se ha sondeado a ±0,1 mm de su normal: Fusion clasifica un lado como material y el otro como exterior al material. Es una comprobación local que complementa la adyacencia; no certifica sección mínima, caudal, pérdidas, limpieza o estanqueidad. No se ha acreditado una comunicación interior entre los cuatro conjuntos ni una alimentación desde F174.

La [revisión P-CIG-5-B, geométrica 2](../results/definicion-piezas/revision-ciguenal-diseno.json) sustituye las galerías curvas en una copia mediante cuatro redes independientes de dos taladros ciegos intersectantes, Ø5 de comparación. Cada taladro entra por una boca funcional de su pareja; la disposición elimina el acceso auxiliar y el tapón. Cambian la posición circunferencial y la huella de las bocas. La [comprobación de fabricabilidad](preformas-fabricabilidad.md#revisión-geométrica-2-del-cigüeñal) contrasta los cilindros completos con el cuerpo curado, el solape y la independencia de las redes. La alimentación hidráulica, la fatiga y la aceptación industrial siguen pendientes; la [ruta](rutas-fabricacion.md#cigüeñal) conserva esas condiciones.

### Requisitos propuestos y pendientes

| Zona | Propuesta fundamentada | Datos necesarios antes de fijar valores |
|---|---|---|
| Forjado recibido | Identidad 42CrMo4, +QT, propiedades por sección, integridad y sobrematerial. | Norma aplicable a la modalidad de forja, plano de entrada y documentación del lote. |
| Apoyos y muñequillas | Tamaño, forma, relaciones entre ejes, carrera, fase, textura y orientación de acabado. | Cojinetes, lubricación, cargas, régimen y análisis de fatiga. |
| Inducción | Mapa de zonas y transiciones; dureza, profundidad endurecida y condición residual tras acabado; criterios de fisuras y deformación. | Dimensionamiento de fatiga/desgaste, sección efectiva, validación de tratamiento y ensayos. La aptitud general del 42CrMo4 para inducción no prescribe su dureza o capa. |
| Caras, extremos y radios | Posición axial, orientación, ajustes, transiciones y aristas. | Uniones conjugadas, empuje y tensiones locales. |
| Equilibrado y entrega | Estado de equilibrio, zonas/límites de corrección, limpieza de galerías, secado y protección. | Conjunto rotativo, velocidad de referencia, criterio de aceptación, contaminante admisible y conservación. |

## Ficha de tapa de culata

Fusion 2706.1.17 importó en solo lectura [Tapa Culata.step](../data/cad/CAD%20-%20Piezas/Tapa%20Culata.step) y cerró el documento sin guardarlo. Devuelve un sólido, «Cuerpo1», de 143 caras y 2.029,334423997413 cm³. La caja coincide con la lectura del 2026-10-28. Ese sólido es la pieza mecanizada de partida. La medición está en [tapa-culata-solido-2026-11-07.json](../data/fabricacion/tapa-culata-solido-2026-11-07.json). Los índices de cara pertenecen a esa importación y no son persistentes.

El nombre «Acero» del STEP y de la importación es el material genérico del archivo. Las propiedades físicas de esa importación rotulan 0,00785 g/cm³ y 15,93 g. 7.850 kg/m³ equivalen a 7,85 g/cm³, y el volumen por 7,85 g/cm³ da unos 15,93 kg. Ese material genérico y esa masa quedan fuera de la ficha.

La lectura del 2026-11-07 en AENORmás está en [tapa-culata-aenor-2026-11-07.json](../data/fabricacion/fuentes/definicion-piezas/tapa-culata-aenor-2026-11-07.json). UNE-EN 1706:2020+A1:2022, N0069733, vigente desde el 2022-06-01, es idéntica a EN 1706:2020+A1:2021 y anula UNE-EN 1706:2020. No nombra esta pieza. El anexo C no le asigna aleación. El ejemplo EN 1706 AC-42000-K-T6 es el ejemplo de la norma. La letra D del apartado 5.4 es el nombre que la norma da al moldeo a alta presión.

UNE-EN ISO 8062-3:2023, N0072273, vigente desde el 2023-12-20, anula UNE-EN ISO 8062-3:2009. El apartado 10.1 aplica una sola clase de sobremedida a toda la pieza en bruto, para las superficies a mecanizar, elegida según la mayor dimensión. La tabla 12 no se copia. El apartado 11.2 es un ejemplo de indicación en el plano: una RMA de 6 mm en clase H para una pieza del tramo de más de 400 mm a 630 mm, escrita «RMA 6 (RMAG H)» junto a un DCTG 12 de ejemplo. No se adoptan 6 mm, RMAG H ni DCTG 12. La celda H de esa fila es 6 mm y coincide con el ejemplo. Las clases A y B solo valen para casos especiales acordados. El anexo B es informativo: para aleaciones ligeras y moldeo a presión indica RMAG B a D. No hay acuerdo con una fundición, así que B queda fuera. De lo que queda se toma RMAG D. En la fila de más de 400 mm a 630 mm, RMAG D es 1,5 mm. RMAG C, en la misma fila, es 1,1 mm y no se adopta.

La tapa no lleva la aleación ni el proceso de la culata. La culata sigue siendo AlSi7MgCu0.5 T5 por gravedad. El [capítulo 8 del manual de European Aluminium, versión 2011](https://european-aluminium.eu/wp-content/uploads/2022/11/aam-applications-power-train-8-miscellaneous-engine-components.pdf), muestra la tapa de aluminio como otra pieza, inyectada a alta presión, y no le pone número. La letra D del apartado 5.4 es el nombre de ese proceso.

La designación de esta tapa es **EN 1706 AC-46000-D-F**, EN AC-Al Si9Cu3(Fe). La [ficha Raffmetal de la 46000](https://www.raffmetal.com/wp-content/uploads/sites/4/EN-46000-AlSi9Cu3Fe-1.pdf) la da para inyección a alta presión en estado F y también en T5, y la sitúa en la industria del motor. No escribe «tapa de culata». Se toma el estado F, que es la fila de bruto. La [ficha de la 44300](https://www.raffmetal.com/wp-content/uploads/sites/4/EN-44300-AlSi12Fea-1.pdf), EN AC-Al Si12(Fe)(a), repite el mismo uso genérico de motor y dice que no se trata; no se elige. El registro está en [tapa-culata-raffmetal-2026-11-07.json](../data/fabricacion/fuentes/definicion-piezas/tapa-culata-raffmetal-2026-11-07.json). Los mínimos mecánicos de esas fichas no entran aquí: no se han leído en la celda de AENORmás. El peso específico aproximado de la ficha 46000 es 2,75 kg/dm³. Con el volumen medido da una masa nominal de unos 5,58 kg. No es una masa pesada. El «Acero» del STEP sigue fuera. Los recambios de plástico, de poliamida 66, son otra pieza.

Las caras mecanizadas son solo las dos familias que siguen. El descriptor geométrico está en [tapa-culata-caras-2026-11-07.json](../data/fabricacion/tapa-culata-caras-2026-11-07.json). El índice de la importación no es la lista.

Las nueve caras coplanarias del plano de cierre, de normal (0, sen 8°, cos 8°), son la junta con la culata. La paráfrasis que el contraste de Gemini conserva dice que las Sitzflächen de una tapa metálica inyectada se repasan.

Los siete cilindros interiores de Ø10 mm, con eje paralelo a esa normal, son los taladros de fijación hacia la culata.

Permanecen en la condición de entrada, con reserva nula. El cilindro exterior de Ø180 mm es la envolvente. Los seis arcos interiores de Ø160 mm son la cavidad. Los dos planos paralelos al cierre, a 10 mm, son el dorso de esa pestaña. Los 104 planos no paralelos son paredes de la pieza de entrega. Los catorce cilindros de Ø11 mm con eje X son orificios longitudinales de la pieza de entrega: no entran en la lista mecanizada y no se nombran como bujía, aceite o sensor.

La preforma es la entrega más 1,5 mm de material en las caras mecanizadas. Fusion 2706.1.17 importó el STEP de entrega en un documento nuevo, desplazó esas caras y exportó el resultado sin guardar el documento. No modificó [Tapa Culata.step](../data/cad/CAD%20-%20Piezas/Tapa%20Culata.step) ni la culata. El sólido de entrada es [preforma-tapa-culata-estudio.step](../data/cad/estudio/preforma-tapa-culata-estudio.step) y la medición está en [tapa-culata-preforma-2026-11-07.json](../data/fabricacion/tapa-culata-preforma-2026-11-07.json).

En la junta, los 1,5 mm se añaden hacia el exterior del sólido. El plano pasa de N·x = 82,141 mm a 80,641 mm y el volumen añadido es 70,494591715252 cm³. En cada taladro de Ø10 mm, el bruto queda a Ø7,0 mm: el radio crece 1,5 mm al mecanizar. Ese anillo, sobre los 10 mm de la pestaña, añade 2,8038714433266705 cm³. Con la junta desplazada, el cilindro de Ø7 mm se alarga de 10 mm a 11,5 mm. El dorso de la pestaña sigue en N·x = 92,141 mm.

Los diámetros de 11 mm, 160 mm y 180 mm se mantienen, igual que las áreas de 160 mm y de 180 mm. El área de los cilindros de Ø11 mm pasa de 3.371,765470575058 mm² a 3.964,805148570173 mm², sin cambio de diámetro. El sólido de entrada mide 2.102,6328871559917 cm³ y tiene 143 caras. La entrega menos la entrada tiene volumen 0 y la intersección reproduce el volumen de entrega: la pieza mecanizada está contenida. Esa pieza es la que apoya en la culata. La reserva es la diferencia entre las dos. La mayor extensión de la caja de entrega sigue siendo 566,90 mm.

## Normas UNE y correspondencia europea

Se han abierto las fichas oficiales indicadas abajo. El [mapa normativo con copias, pasajes y límites](../data/fabricacion/fuentes/definicion-piezas/fuentes.json) conserva el respaldo. Las fichas públicas permiten verificar título, ámbito y edición; no sustituyen las tablas completas necesarias para contratar material o emitir un plano.

Para la alternativa de culata se ha abierto además una copia de EN 1706:2020+A1:2021 alojada por Alu-Block, con portada de su adopción húngara. Es texto normativo reproducido por un tercero, no una descarga del organismo español; su procedencia se conserva en el registro. Se han comprobado las páginas de designación, tabla de propiedades y condiciones de ensayo.

| Aplicación | Referencia comprobada | Uso y límite |
|---|---|---|
| Aluminio moldeado | [UNE-EN 1706:2020+A1:2022](https://tienda.aenor.com/p/norma-une-en-1706-2020-a1-2022-n0069733), idéntica a EN 1706:2020+A1:2021. | Composición y propiedades de piezas moldeadas. **Pendiente verificar la correspondencia exacta AlSi7MgCu0.5 T5 → EN AC y su condición de suministro**; no declarar equivalencia por parecido del nombre. EN AC-45500/AlSi7Cu0,5Mg de Raffmetal sigue siendo referencia de densidad, no sustitución aprobada. |
| Suministro de fundición | [UNE-EN 1559-4:2015](https://tienda.aenor.com/p/norma-une-en-1559-4-2015-n0054789). | Requisitos adicionales para piezas moldeadas de aluminio. Requiere concretar el acuerdo de suministro. |
| Acero para temple/revenido | [UNE-EN ISO 683-2:2019](https://tienda.aenor.com/p/norma-une-en-iso-683-2-2019-n0061368), idéntica a EN ISO 683-2:2018. | Referencia candidata para 42CrMo4 +QT. Comprobar forma de producto, sección, propiedades y suministro del forjado concreto. |
| Modalidad de forja | [UNE-EN 10250-3:2022](https://tienda.aenor.com/p/norma-une-en-10250-3-2022-n0069938). | Es de **forja libre**. No trasladarla automáticamente a una preforma de forja en matriz. La modalidad del caso aún no está fijada. |
| Documentación de lote | [UNE-EN 10204:2006](https://tienda.aenor.com/p/norma-une-en-10204-2006-n0036595), EN 10204:2004. | Clasifica documentos de inspección. El tipo requerido debe acordarse; no se impone por defecto 3.1 u otro. |
| Geometría y referencias | [UNE-EN ISO 1101:2017](https://tienda.aenor.com/p/norma-une-en-iso-1101-2017-n0058030) y [UNE-EN ISO 5459:2024](https://tienda.aenor.com/p/norma-une-en-iso-5459-2024-n0073652). | Lenguaje para tolerancias geométricas y referencias del futuro plano; no eligen datums o límites por el diseñador. |
| Textura de perfil | [UNE-EN ISO 21920-1:2023](https://tienda.aenor.com/p/norma-une-en-iso-21920-1-2023-n0071398), [parte 2:2023](https://tienda.aenor.com/p/norma-une-en-iso-21920-2-2023-n0071399) y [parte 3:2023](https://tienda.aenor.com/p/norma-une-en-iso-21920-3-2023-n0071400). | Indicación, parámetros y operadores. No proporcionan Ra/Rz universales para estas piezas. |
| Profundidad endurecida | [ISO 18203:2026](https://tienda.aenor.com/p/norma-iso-18203-2026-089021). Lectura del 2026-11-04 en la suscripción AENORmas, sin archivar el PDF. | La magnitud de la inducción es la profundidad de endurecimiento superficial: distancia normal a la superficie hasta el límite de dureza especificado. UNE-EN ISO 18203:2022, vigente, adopta ISO 18203:2016 y su tabla solo está en HV: recomienda 450 HV si la dureza superficial mínima es 550–575 HV. EN ISO 18203:2026 sustituye a EN ISO 18203:2022 y añade HRC, con el aviso de que la tabla no convierte durezas. Para una dureza superficial mínima de 54 HRC recomienda 475 HV; 450 HV es la fila de 53 HRC. La adopción nacional de 2026 sigue como PNE-EN ISO 18203. El estudio mantiene el cruce de 450 HV y los 2,0 mm. |

[UNE-EN 515:2017](https://tienda.aenor.com/p/norma-une-en-515-2017-n0058580) se refiere a estados de productos forjados de aluminio: no se utiliza como fundamento del estado T5 de la culata moldeada. Ello no demuestra que T5 sea inválido, sino que debe justificarse con la norma de producto y suministro apropiada.

### Correspondencia de la aleación de culata y condición T5

La ficha de Raffmetal, p. 1, identifica EN AC-45500 / AlSi7Cu0,5Mg y remite a EN 1706:2020. Para la pieza moldeada publica Si 6,5–7,5 %, Cu 0,2–0,7 % y Mg 0,20–0,45 %. Su tabla mecánica solo presenta **T6**, en arena y en molde permanente, sobre probetas coladas separadamente. No proporciona propiedades T5 para el suministro elegido; tampoco permite concluir que la norma prohíba un suministro particular en T5.

El [manual de European Aluminium, versión 2011, §4.4, p. 8](https://european-aluminium.eu/wp-content/uploads/2022/11/aam-applications-power-train-4-cylinder-head.pdf), incluye AlSi7MgCu0.5 para culatas. La fila de esa denominación se marca con la nota «4) not standardized» y T6. Es un antecedente histórico, no una prueba de ausencia de normalización en 2026. Su referencia a T4/T5 en el texto corresponde a otras aleaciones y no justifica el T5 del caso.

Se mantiene **AlSi7MgCu0.5 T5** como decisión del caso y **EN AC-45500** como correspondencia candidata. La cláusula 7.1 del texto europeo permite acordar características para procesos o estados no tabulados. Para cerrar la vía T5 sigue faltando vincular la composición elegida con el grado EN y acordar moldeo, propiedades y ensayos con el proveedor. No se deduce una prohibición de T5 ni se le asignan los mínimos T6.

### Alternativa UNE-EN preparada para comparación

**Propuesta, sin aprobación de sustitución:** pieza moldeada **EN AC-45500 / EN AC-Al Si7Cu0,5Mg**, por gravedad en coquilla metálica, recibida **T6** del proveedor. La designación de propuesta es **UNE-EN 1706:2020+A1:2022 — AC-45500-K-T6**; K identifica coquilla/molde permanente. La concreción del proceso y el cambio de estado pertenecen a esta alternativa, no a la decisión T5 vigente.

| Aspecto | Selección vigente | Alternativa a comparar |
|---|---|---|
| Aleación y respaldo | AlSi7MgCu0.5, denominación de la aplicación de referencia; equivalencia exacta pendiente. | EN AC-45500, composición tabulada por norma. No se afirma identidad con la especificación de referencia. |
| Moldeo | Fundición por gravedad; detalle de suministro pendiente. | Gravedad en coquilla metálica, K, propuesta para concretar el suministro. Los machos y el plano de fundición siguen por definir. |
| Estado de entrada | T5; propiedades de suministro sin acuerdo localizado. | T6, con propiedades de referencia tabuladas para probetas separadas. |
| Tratamiento del proveedor | Condición T5 elegida; ciclo y propiedades sin documentación localizada para este suministro. La definición normativa del código no acredita el tratamiento del proveedor. | Solubilizado, temple y envejecido artificial completo, propuestos para suministro T6. Requiere controlar deformación antes de la entrega. |
| Capacidad funcional demostrada | No hay validación de esta culata. | Tampoco hay validación de esta culata. La normalización facilita especificar el suministro, pero no acredita fatiga térmica, estanqueidad o durabilidad. |

La tabla 3 de EN 1706:2020+A1:2021, p. 16 impresa (p. 18 del PDF archivado), establece para **EN AC-45500 T6** en coquilla/baja presión los mínimos **Rm = 320 MPa, Rp0,2 = 240 MPa, A = 4 % y HBW = 100** en probetas coladas separadamente. La ficha de Raffmetal coincide con esa fila. Los valores sirven para comparar el suministro propuesto; no son límites aprobados para toda zona de la culata. Las muestras, su representatividad y la aceptación sobre pieza deben concretarse según las cláusulas 7.3 y 7.4 y el acuerdo de suministro.

Adoptar esta alternativa exigiría aprobar el cambio T5 → T6 y definir garantías sobre pieza y lote. Solubilizado, temple y envejecido continuarían en el proveedor: **no se añade tratamiento general de culata dentro de la planta**. Por su posible deformación habría que confirmar sobrematerial y estabilidad de la preforma antes de cerrar operaciones y controles. No se modifica el CAD, la ruta ni las masas vigentes por preparar esta comparación.

La alternativa ofrece una vía normativa más concreta para el suministro del caso genérico; no se presenta como sustitución metalúrgica demostrada de la referencia T5. Quedan por resolver las propiedades funcionales de la culata y la aceptación de la preforma, cualquiera que sea la opción elegida.

## Consulta CoroPlus y estado de los requisitos

Se comprobó en Fusion el comando integrado «Configuración de integración de CoroPlus®». La consulta se continuó en el [ToolGuide autenticado](https://www.sandvik.coromant.com/es-es/tools/coroplus-toolguide), mediante Computer Use. Se aplicó expresamente **Estándares de materiales → Nacional → UNE** y se seleccionó **F.8232-42CrMo4**, variante que ToolGuide identifica como P2.5.Z.HT, 311 HB nominales. La [captura del filtro](../data/fabricacion/fuentes/definicion-piezas/toolguide-une-42crmo4-busqueda.png) y la [cabecera seleccionada](../data/fabricacion/fuentes/definicion-piezas/toolguide-une-42crmo4-seleccion.png) permiten comprobarlo.

La dureza de catálogo no se convierte en requisito ni acredita conformidad con UNE-EN ISO 683-2 del forjado. El prefijo F del catálogo tampoco reemplaza la especificación europea de suministro. Las capturas de aluminio muestran la cadena buscada con los filtros UNE y EU y un área de resultados sin filas visibles; la captura UNE conserva la cabecera del acero previamente seleccionado. Acreditan la consulta archivada, no una selección de aluminio ni una búsqueda exhaustiva del catálogo. Se conserva el material elegido y el pendiente normativo. Las observaciones se recogen en [coroplus-materiales.json](../data/fabricacion/fuentes/definicion-piezas/coroplus-materiales.json). No se seleccionan herramientas, máquinas, amarres, parámetros de corte ni tiempos.

Las masas se calculan como m = V × ρ / 10⁹ con V en mm³, ρ en kg/m³ y m en kg. La [derivación](../scripts/derivar_definicion_piezas.py) comprueba coherencia de los ejes y pasos.

Las copias de entrega representan los alojamientos y fondos de la culata y las cuatro redes rectas del cigüeñal. Permanecen abiertos los planos y ajustes de los componentes conjugados, los planos de suministro de las preformas, la equivalencia normalizada exacta de culata y T5, el suministro de ambos materiales y la validación hidráulica, estructural y de aceptación. Las cotas de estudio permiten revisar la forma; no sustituyen esos datos.

## Fuentes técnicas

- [Sandvik, M5C90](https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/downloads/global/brochures/sv-se/c-1040-203.pdf): caras de culata de aluminio, acabado y rebabas; no especificación dimensional del caso.
- [Sandvik, Crankshaft Excellence](https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/downloads/global/brochures/en-gb/c-2940-152.pdf): geometría y funciones de apoyos y muñequillas; no transferencia de parámetros de mecanizado.
- [Raffmetal, EN AC-45500](https://www.raffmetal.com/wp-content/uploads/sites/4/EN-45500-AlSi7Cu05Mg-1.pdf), p. 1, Physical Properties: densidad aproximada 2,66 kg/dm³. No se adopta como equivalencia metalúrgica exacta.
- [Ovako, 42CrMo4](https://steelnavigator.ovako.com/steel-grades/42crmo4/), Other properties: referencia de densidad típica de 7.800 kg/m³ ya aceptada para la estimación de masa. No hay copia local recuperada; no se utiliza para dar por verificada una especificación de inducción o propiedades del forjado.
- [European Aluminium, Cylinder heads, versión 2011](https://european-aluminium.eu/wp-content/uploads/2022/11/aam-applications-power-train-4-cylinder-head.pdf), §4.4, p. 8: antecedente de denominación y tratamientos; no equivalencia normativa vigente de la aleación/estado del caso.
- [EN 1706:2020+A1:2021, copia alojada por Alu-Block](https://alublock.net/wp-content/uploads/2024/02/msz-en-1706-2020-a1-2022-english-with-hungarian-cover.pdf), §5.3–5.5, §7.1, tabla 3 y §7.3–7.4: designación y condiciones de la alternativa; procedencia y límites en el registro de fuentes.

Las copias descargables y los pasajes abiertos se conservan en el registro de fuentes. Cuando el servidor impidió descargar una copia, el registro declara esa limitación en lugar de presentar un archivo inexistente.
