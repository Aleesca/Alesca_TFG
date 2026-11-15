# Definición técnica de culata, tapa de culata y cigüeñal

**Objetivo del cigüeñal:** la pieza válida de referencia es el sólido original
[Ciguenal.step](../data/cad/Ciguenal.step). La preforma nominal y sus comprobaciones
están en el [diseño de estudio](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal),
y su ruta detallada `OP-10..OP-140` con concesión aprobada de galerías (`CIG-5`) y
autorización de equilibrado (`CIG-6`) en [rutas de fabricación](rutas-fabricacion.md#cigüeñal).

Estas fichas caracterizan las piezas del caso y separan lo medido, las decisiones de material y las propuestas de requisitos. No constituyen planos de fabricación liberados. Se mantienen piezas genéricas, sin asignar marca, modelo de motor o prestaciones. La tapa de culata entra como EN 1706 AC-46000-D-F, aluminio inyectado a alta presión en estado F. La ficha cierra la junta con la culata, los taladros de fijación, una sobremedida de 1,5 mm y el sólido de entrada que contiene la entrega. La pieza que apoya en la culata sigue siendo el sólido de entrega.

El [diseño de fabricación de estudio](diseno-fabricacion-estudio.md) fija
preformas nominales, referencias físicas de proceso, cargas y objetivos
numéricos de aceptación para culata y tapa de culata. Las mediciones
de cuerpos originales y revisiones geométricas 2 que siguen conservan su
alcance histórico; no acreditan ensayos ni tolerancias de un lote industrial.

La revisión geométrica previa de entrega de culata (`data/definicion-piezas/resultados/revision-entrega-fusion.json`) está modelada y guardada aparte en Fusion y en [data/cad/entrega](../data/cad/entrega/); `CUL-E-01`, revisión geométrica 2, queda como antecedente histórico de la propuesta de entrega. Las mediciones de los cuerpos originales conservan su alcance histórico y no se trasladan automáticamente entre revisiones.

El [diseño de estudio](diseno-fabricacion-estudio.md) y la ficha siguiente adoptan la revisión posterior
`CUL-E-02` (`culata-radios-estudio.step`, con radios y llano de las ocho cajas medidos) sobre la preforma nominal `PF-CUL-J`, mientras que la ficha de cigüeñal mantiene el sólido original [Ciguenal.step](../data/cad/Ciguenal.step). La
[especificación de preformas](diseno-fabricacion-estudio.md#suministro-nominal-y-recepción)
define los requisitos nominales y el procedimiento de recepción. Sus
objetivos propios no convierten las propiedades de suministro en garantías
demostradas ni modifican las decisiones de material de esta ficha.

## Base geométrica y procedencia

La inspección se ha realizado mediante el MCP de Autodesk Fusion 2706.1.14 el 2026-10-26. Se seleccionan exclusivamente el cuerpo «Cuerpo1» del componente «Culata» de «Culata v2», revisión 2, y el cuerpo «Cuerpo1» del componente «Ciguenal v1» de «Ciguenal v1», revisión 1. El ensamblaje de culata contiene otros componentes que no se agregan al alcance ni a su masa.

Las mediciones de culata (`data/definicion-piezas/resultados/culata-fusion.json`) y cigüeñal (`data/definicion-piezas/resultados/ciguenal-fusion.json`) conservan identificadores de documento, revisión, caras y huellas. Los originales STEP respaldan las mediciones históricas. Las operaciones de culata usan los [pares de preforma y objetivo de estudio](../data/cad/README.md#base-para-las-operaciones-de-mecanizado); el cigüeñal usa solo el sólido original. La huella de un STEP no demuestra por sí sola identidad BRep con un documento de nube. F000 es la primera cara del recorrido, con índice cero; las referencias Fxxx solo corresponden a la revisión medida. Las coordenadas y envolventes pertenecen a la definición del componente, no a la posición del ensamblaje.

Fusion reconoce un sólido de 785 caras en la culata y uno de 176 en el cigüeñal. Se conservan los límites de los [diagnósticos previos](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md): la lectura no repara ni certifica la validez topológica o funcional de los modelos. El material genérico «Acero» almacenado en Fusion no se adopta como especificación del material del caso.

La comprobación de interfaces (`data/definicion-piezas/resultados/interfaces-fusion.json`) amplía esa inspección con la adyacencia de las paredes de los conductos del cigüeñal y la comparación de ejes entre culata y válvulas. Antes de reutilizar Fxxx contrasta documento, revisión, tipos de superficie, envolventes y áreas de todas las caras con la medición original. Los umbrales numéricos de esa comparación no son tolerancias de fabricación. La lectura no altera el estado de modificación de los documentos ni los guarda.

## Ficha de culata

### Entrada, salida y magnitudes

| Característica | Estado y fundamento |
|---|---|
| Material elegido | **AlSi7MgCu0.5 T5**, fundición por gravedad, recibida del proveedor en esa condición. Decisión del caso; correspondencia UNE-EN exacta pendiente de cerrar. |
| Preforma de estudio | [`PF-CUL-J`](diseno-fabricacion-estudio.md#definición-lateral-adoptada-para-la-culata) (`preforma-culata-juntas.step`). Volumen almacenado `5.798.297,554 mm³` (`data/fabricacion/interfaces-laterales-culata.json`, `/preforma/volumen_mm3`). Con `2.660 kg/m³` salen `15,4235 kg` y, frente al volumen de `CUL-E-02`, un arranque de `1,2303 kg` (`7,977 %`). `PF-CUL-02` (`5.882.129,185 mm³`, `15,65 kg`) y `PF-CUL-01` quedan como antecedentes geométricos. No hay suministro real caracterizado. |
| Pieza final | Cuerpo `CUL-E-02`, con ocho alojamientos de guía y ocho cajas de asiento, sin instalar guías, asientos, válvulas, levas, tapa ni colector. Se conservan los ocho ejes a 8° de Z. Las cotas de estudio no fijan los ajustes ni la retención. `CUL-E-01` no es esta pieza. |
| Envolvente XYZ medida | **566,90 × 270,00 × 80,56 mm**. No incluye útiles, apoyos o preforma. |
| Volumen de `CUL-E-02` | **`5.335.771,687 mm³`**, `817` caras, en `data/fabricacion/acceso-alb225-estandar-fusion.json` (`/fuentes/1/volumen_mm3`) sobre `culata-radios-estudio.f3d`. La consulta Fusion del cuerpo original sigue en **`5.338,608 cm³`**. No es una medida de pieza física. |
| Masa nominal derivada | **`14,1932 kg`**, con `2.660 kg/m³` sobre ese volumen. La ficha Raffmetal publica `2,66 kg/dm³` aproximados para `EN AC-45500`, `AlSi7Cu0,5Mg`; no acredita equivalencia exacta con la denominación elegida ni propiedades T5. |

### Características e interfaces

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

La comprobación de adyacencia (`data/definicion-piezas/resultados/entrega-culata-fusion.json`) relaciona cada una de las ocho paredes Ø3,5 con una transición tórica que también limita una boca lateral CUL-3 y la pared Ø30/Ø34 coaxial con la válvula. Cada una de estas últimas paredes linda con la transición y con una superficie cónica de cámara. Esta conexión por aristas identifica las superficies del modelo; no demuestra que la superficie cónica sea un apoyo de inserto ni define el mecanizado de la boca.

El mismo examen registra siete caras cilíndricas Ø11 en cada eje longitudinal CUL-4. En el eje de y = −34,168 mm son F736–F742; sus envolventes y caras adyacentes están en la traza. El recuento identifica caras parciales, no apoyos completos ni cierres.

| Característica a especificar | Aceptación que debe definir la planta | Interfaz externa necesaria |
|---|---|---|
| Alojamiento de guía en el cuerpo | Diámetro y longitud de inserción, forma, posición y orientación respecto de las referencias aprobadas, textura y aristas. | Diámetro exterior, material, longitud, ajuste y método de instalación de la guía. El diámetro interior final y la holgura con el vástago pertenecen al estado posterior al montaje. |
| Alojamiento de asiento en el cuerpo | Diámetro, profundidad, apoyo axial, forma y relación con el eje correspondiente, textura y aristas. | Dimensiones y material del inserto, retención y operaciones posteriores. La banda de contacto con la válvula no se acepta como superficie del cuerpo de aluminio sin inserto. |
| Cuerpo entregado | Identificación de revisión y lote, conformidad de las superficies mecanizadas, limpieza, secado y protección según criterios acordados. | Responsabilidad de instalación y acabado, controles posteriores y tratamiento de una no conformidad atribuible al alojamiento. |

La revisión CUL-E-01, geométrica 2 (`data/definicion-piezas/resultados/revision-culata-diseno.json`) representa ocho alojamientos nuevos de guía y ocho cajas con fondo anular plano. Fusion devuelve un único sólido cerrado y, en cada fondo, una cara plana con dos lazos. Los fondos se han creado por mecanizado en la revisión; no se reutilizan los extremos de los salientes como apoyos de asiento.

El modelo utiliza Ø6 para las guías y Ø31/Ø35 para las cajas de escape/admisión como **cotas de estudio geométrico**, con anillos de 0,5 mm de ancho radial. No son dimensiones comerciales ni ajustes elegidos. Los diámetros conjugados, las longitudes útiles, la retención y los mínimos estructurales siguen sin valor. La adaptación a los componentes externos exige volver a comprobar la geometría.

El alcance de entrega (`data/definicion-piezas/resultados/alcance-culata-entrega.json`) identifica las ocho bocas de gases, los planos F004/F251 y las catorce superficies parciales de distribución. Conserva un censo de paredes cilíndricas interiores y contornos planos sin función acreditada: quedan excluidos del mecanizado de entrega. Las cavidades CUL-6 conservan su forma; no se les atribuye refrigeración o lubricación ni se añade ensayo de un circuito no identificado.

En el [modelo CUL-E-02](../data/cad/estudio/culata-radios-estudio.f3d), cada plano lateral es una cara continua cuyo contorno exterior alcanza X = −566,419 mm. Los lazos 1–4 de cada cara son bordes interiores de las bocas, no el contorno exterior de la superficie de junta. La boca extrema alcanza aproximadamente X = −505,919 mm en un lado y −507,919 mm en el otro. Estas cotas no definen la anchura necesaria de sellado ni justifican excluir el resto de la cara: la extensión funcional se concreta en las interfaces del estudio definidas abajo. La clasificación de los demás contornos por función desconocida tampoco excluye por sí sola el plano que los rodea.

Como referencia de la interfaz de escape, el ensamblaje de Fusion `Culata`, versión 4, contiene `Junta Colector:1` y `Colector Escape:1`. La cara de la junta que mira a la culata está en el plano F004; su contorno exterior ocupa X = −534,919…−104,919 mm y Z = 7,5…52,5 mm en coordenadas de la culata. La operación de solape de caras de Fusion devuelve 12 240,217 mm² de contacto coincidente, igual al área de esa cara de la junta; incluye cuatro contornos de bocas y otros huecos. Es una referencia geométrica del ensamblaje, no una comprobación de presión de contacto ni estanqueidad, y no define por sí sola la interfaz de admisión. El [estudio de Delprete y Rosso](https://saemobilus.sae.org/papers/exhaust-manifold-thermo-structural-simulation-methodology-2005-01-1076) ilustra que la unión de escape involucra colector, junta, culata y pretensión: su análisis no valida esta geometría ni proporciona una anchura universal de sellado.

### Interfaces laterales del estudio

La definición geométrica de interfaces (`data/fabricacion/interfaces-laterales-culata.json`)
conserva íntegra la huella de la junta de escape existente y define una
junta de admisión con el mismo contorno y las cuatro aberturas adaptadas
a Ø34 mm, en Z = 30,5 mm. La diferencia de 0,5 mm respecto de los centros
de escape se mide en CUL-E-02. No es una junta de admisión existente ni
una especificación del fabricante. La definición conserva un anillo nominal
continuo de 5 mm alrededor de cada boca como criterio propio del estudio,
sin atribuirle validación de estanqueidad en servicio.

La comprobación nominal de huellas, contención y reimportación está en el
registro de interfaces (`data/fabricacion/interfaces-laterales-culata.json`).
El colector de escape conserva separación respecto al cuerpo colado; esa
comprobación geométrica no valida estanqueidad en servicio.
La [especificación de suministro](diseno-fabricacion-estudio.md#definición-lateral-adoptada-para-la-culata)
es dueña de la reserva PF-CUL-J y de sus controles de recepción.
La [ruta CUL-01.3](rutas-fabricacion.md#culata) define herramienta, amarre
conceptual, secuencia y tiempos. El cierre nominal excluye cargas, rigidez y FEM.

### Requisitos propuestos y pendientes

| Zona | Propuesta fundamentada | Datos necesarios antes de fijar valores |
|---|---|---|
| Preforma | Composición, T5, integridad de fundición, geometría y sobrematerial local. | Designación EN AC exacta y condición por norma; plano de fundición, propiedades garantizadas y defectos admisibles. |
| Caras de unión | Planitud, relaciones entre caras y textura por zona de sellado. | Junta, presiones, temperaturas, apriete y rigidez. Sandvik M5C90 respalda considerar superficie y rebabas, no un límite universal de Ra o planitud. |
| Alojamientos y pasos | Tamaño, forma, posición, orientación y textura de las superficies que entrega la planta. | Piezas conjugadas, interferencias/holguras y condición previa al montaje externo. |
| Fijaciones | Posiciones respecto de referencias, profundidades, roscas donde correspondan y aristas. | Función de cada taladro y plano de interfaces. |
| Circuitos y entrega | Criterios de rebaba, partículas, secado y protección; estanqueidad donde se requiera. | Circuitos identificados, contaminante admisible, método y condiciones de ensayo. No se presupone una prueba ni presión de ensayo concreta. |

La partición de las 817 caras de `CUL-E-02` está en `data/definicion-piezas/resultados/cobertura-caras-cylinder-head.json`, generada por `scripts/registrar_cobertura_requisitos_cylinder_head.py`. Cubre `F000–F816` sin solapes: 448 planos, 335 cilindros, 4 conos y 30 toros; 67 caras mecanizadas por completo, 2 laterales parciales y 748 conservadas en bruto. El espesor radial guía–saliente es 3,0 mm en los ocho ejes. El ligamento mínimo entre cajas es 16,153 mm, el mínimo al plano inferior es 4,551 mm y la separación mínima a `CUL-4` es 67,304 mm. Los 19 criterios siguen en `data/fabricacion/estudio-fabricacion.json` y se reúnen en `data/definicion-piezas/resultados/requisitos-completos-cylinder-head.json`. Ese registro no adopta `EN AC-45500` ni asigna un grado de ISO 8062-3 a `PF-CUL-J`.

## Ficha de cigüeñal

### Entrada, salida y magnitudes

| Característica | Estado y fundamento |
|---|---|
| Material elegido | **42CrMo4 (1.7225), forjado, recibido +QT**. Se conserva la condición de suministro; no se asigna el «Acero» genérico de Fusion. |
| Preforma de estudio | [Preforma nominal con reservas axiales](../data/cad/estudio/preforma-ciguenal-reservas-axiales.step), comprobada por contención frente al sólido abierto de referencia. Su [alcance y reservas](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal) no validan matriz ni suministro. |
| Pieza final | Sólido de referencia [Ciguenal.step](../data/cad/Ciguenal.step), sin modelo de entrega derivado aparte. No se añaden nitrocarburizado, rolado ni tratamiento general para conseguir el +QT de entrada. |
| Envolvente XYZ medida | **726,70 × 152,00 × 160,00 mm**. |
| Volumen de Fusion | **3.549,812 cm³**, precisión solicitada y devuelta VeryHigh. |
| Masa nominal derivada | **27,69 kg**, aproximadamente 27,7 kg, con densidad típica de referencia Ovako de 7.800 kg/m³. No es masa medida, de preforma o máxima de lote. |

### Características e interfaces

| ID | Geometría comprobada | Función e interfaz por definir |
|---|---|---|
| CIG-1 | Cinco apoyos Ø64 mm sobre y = z = 0: F174, F155, F139, F111 y F095. Extensiones cilíndricas axiales 69,0; 31,0; 31,0; 31,0; 64,5 mm. | Giro respecto al bloque mediante cojinetes. Las extensiones de las caras no son anchuras útiles de cojinete. Faltan contacto, holgura, apoyo axial y lubricación. |
| CIG-2 | Cuatro muñequillas Ø60 mm: F163, F147, F125 y F103. Extensión axial 38,0 mm; paso 114,0 mm; excentricidad 44,0 mm. Disposición +Z, −Z, −Z, +Z en X creciente. | Articulación con las bielas. La carrera cinemática derivada es **88,0 mm**, s = 2e. No determina cargas, régimen o prestaciones. Faltan cojinetes y holgura lateral; los acuerdos y los criterios de estudio se detallan abajo. |
| CIG-3 | Brida F003 Ø152 mm, espesor 16,7 mm; diez agujeros Ø10 mm sobre circunferencia Ø119 mm; cara extrema F002. | Unión al elemento que recibe el par. No acredita rosca, centrado o compatibilidad con una unión comercial. |
| CIG-4 | Extremo F069 Ø32 mm, extensión cilíndrica 146,0 mm. | Accionamiento/accesorios: faltan elementos conjugados, ajustes y detalles de transmisión de par. |
| CIG-5 | Doce caras cilíndricas Ø5 mm agrupadas con transiciones tóricas y NURBS en **cuatro conjuntos conexos de paredes**, con dos bocas sobre apoyos/muñequillas en cada conjunto. | Geometría de comunicación entre las parejas de superficies indicadas abajo. No son doce taladros independientes ni se ha validado una ruta de taladrado, capacidad de lubricación o caudal. |
| CIG-6 | Brazos, masas de compensación y transiciones entre diámetros. | Esfuerzos y compensación de masas: faltan análisis de fatiga y zonas autorizadas de corrección de desequilibrio. |

**Referencias descriptivas propuestas:** A = eje común de los cinco apoyos; B = cara F002, x = −656,70 mm; C = plano que contiene A y el eje de la muñequilla F163 en +Z. A expresa las excentricidades, B sitúa las cotas axiales y C fija la fase. El apoyo axial funcional y el sistema de referencias de inspección siguen pendientes. No se eligen sujeciones.

### Extremos, hombros y acuerdos del cigüeñal

En el documento abierto «Ciguenal», cuerpo «Cuerpo1», se han contrastado las
176 caras con la medición original por tipo, área y caja: las diferencias
máximas de área y coordenadas de caja son cero con umbrales de identificación
de 0,001 mm² y 0,001 mm. Esos umbrales no son tolerancias de fabricación.
Las coordenadas siguientes están en milímetros y corresponden al componente.
La lectura y sus adyacencias están en el almacén bajo
`data/definicion-piezas/resultados/censo-exterior-ciguenal-fusion.json`;
se obtiene con `scripts/inspeccionar_ciguenal_fusion.py` y se registra con
`scripts/registrar_inspeccion_ciguenal.py`.

| Zona | Geometría nominal medida |
|---|---|
| Nariz | F000 es la cara circular completa Ø32 en x = +70; F069 es el cilindro Ø32 entre x = −76 y +70. F068 es el hombro plano en x = −76, entre Ø32 y Ø60. Su unión con F069 es una arista viva en el modelo, sin superficie de acuerdo interpuesta. |
| Transición de nariz | F067 es una superficie cónica de 45° entre x = −78 y −76, de Ø64 a Ø60, contigua al apoyo F095. |
| Brida | F002 y F170 son las caras en x = −656,7 y −640; F003 es el exterior Ø152. Las paredes F001 y F004–F012 forman diez agujeros pasantes Ø10, entre esas caras y con centros a 59,5 del eje. |
| Acuerdos de muñequillas | Los pares F101/F104, F123/F126, F145/F148 y F161/F164, contiguos respectivamente a F103, F125, F147 y F163, son toros de radio menor 1,5. |
| Acuerdos de apoyos | Los pares F109/F112, F137/F140, F153/F156 y F166/F175, contiguos respectivamente a F111, F139, F155 y F174, son toros de radio menor 1,5. En F095, F096 es el acuerdo de radio menor 1,5 por el lado del brazo y F067 la transición por el lado de la nariz. |

El radio menor del toro describe aquí el acuerdo; no debe confundirse con su
radio mayor. Estas medidas describen el modelo y no designan una cara de
empuje funcional ni especifican tolerancias o acabado.

### Comunicaciones internas comprobadas

La adyacencia por aristas de las caras F070–F093 permite separar los siguientes conjuntos. Las caras de apoyo y muñequilla se identifican por su geometría, sin numerarlas según un orden funcional de motor.

| ID | Boca en apoyo principal | Boca en muñequilla | Tramos cilíndricos Ø5 mm | Transiciones |
|---|---|---|---|---|
| CIG-5-1 | F095 | F103 | F071, F072, F074 | F070 y F073, tóricas. |
| CIG-5-2 | F111 | F125 | F077, F078, F081 | F075, F076, F079 y F080, NURBS. |
| CIG-5-3 | F139 | F147 | F084, F087, F088 | F082, F083, F085 y F086, NURBS. |
| CIG-5-4 | F155 | F163 | F090, F091, F093 | F089 y F092, tóricas. |

Las coordenadas de intersección de los ejes de los tramos extremos con las
superficies de apoyo y muñequilla, y las longitudes obtenidas en Fusion, son:

| Red | Boca en apoyo (x, y, z), mm | Boca en muñequilla (x, y, z), mm | Longitudes de tramos rectos, mm | Longitud estimada de recorrido, mm |
|---|---|---|---|---:|
| CIG-5-1 | (−112,6; 0; 32) | (−184; 0; 74) | 19,930; 72,458; 4,540 | 136,893 |
| CIG-5-2 | (−241; 0; 32) | (−298; 0; −14) | 22,807; 50,247; 18,773 | ≈131,699 |
| CIG-5-3 | (−355; 0; 32) | (−412; 0; −14) | 22,807; 50,247; 18,773 | ≈131,699 |
| CIG-5-4 | (−469; 0; 32) | (−526; 0; 74) | 20,000; 50,247; 21,580 | 131,621 |

En CIG-5-1 y CIG-5-4 el recorrido suma rectas y arcos centrales de los toros;
en CIG-5-2 y CIG-5-3 usa la media de los dos arcos de costura de cada transición
NURBS como aproximación, sin demostrar una línea central de toda la pared.
Los ocho rayos centrales exteriores en dirección +Z no encuentran otra cara;
no incluyen diámetro ni portaherramientas. Las medidas, condiciones e
identificación de las caras están en el almacén bajo
`data/definicion-piezas/resultados/trayectorias-galerias-ciguenal-fusion.json`,
con captura por `scripts/medir_galerias_ciguenal_fusion.py` y registro por
`scripts/registrar_galerias_ciguenal.py`.

En un punto de cada una de las 24 caras de pared se ha sondeado a ±0,1 mm de su normal: Fusion clasifica un lado como material y el otro como exterior al material. Es una comprobación local que complementa la adyacencia; no certifica sección mínima, caudal, pérdidas, limpieza o estanqueidad. No se ha acreditado una comunicación interior entre los cuatro conjuntos ni una alimentación desde F174.

#### Concesión geométrica aprobada para fabricación (`CIG-5`)

Por decisión del usuario ante la ausencia de capacidad industrial de serie para conductos curvos `R12–R15 mm` a `Ø5 mm` en acero `42CrMo4 +QT` y el rechazo booleano de las alternativas ciegas o con tapón, la ruta nominal adopta **cuatro taladros rectos pasantes `Ø5 mm` sin tapones** (uno por red), conservando las cuatro comunicaciones `apoyo ↔ muñequilla` y reubicando `180°` cuatro de las ocho bocas sobre sus respectivos cilindros (`y = 0`):

| Red | Entrada en muñequilla (mm) | Salida en apoyo (mm) | Boca reubicada `180°` | Longitud entre bocas (acabado / semiacabado), mm | Ángulo vs. normal | Ligamento mínimo a exterior |
| --- | --- | --- | --- | ---: | ---: | --- |
| `CIG-5-1` | `(−184,0; 0; +74,0)` [`F103`] | `(−112,6; 0; −32,0)` [`F095`] | `F095`: `z = +32 → −32` | `127,804 / 128,769` | `33,964°` | `7,794 mm` (`F096`) |
| `CIG-5-2` | `(−298,0; 0; −74,0)` [`F125`] | `(−241,0; 0; +32,0)` [`F111`] | `F125`: `z = −14 → −74` | `120,354 / 121,262` | `28,269°` | `8,393 mm` (`F123`) |
| `CIG-5-3` | `(−412,0; 0; −74,0)` [`F147`] | `(−355,0; 0; +32,0)` [`F139`] | `F147`: `z = −14 → −74` | `120,354 / 121,262` | `28,269°` | `8,393 mm` (`F145`) |
| `CIG-5-4` | `(−526,0; 0; +74,0)` [`F163`] | `(−469,0; 0; −32,0)` [`F155`] | `F155`: `z = +32 → −32` | `120,354 / 121,262` | `28,269°` | `8,541 mm` (`F161`) |

Frente a las cuatro redes curvas originales (`10.434,907 mm³` totales), la intersección compartida de los nuevos conductos es `1.645,294 mm³`, se rellenan `8.789,612 mm³` de tramo curvo original y se perforan `7.952,268 mm³` de metal nuevo, lo que supone una variación neta de pieza de **`+837,345 mm³` (`+6,531 g` a `7.800 kg/m³`)**. La separación mínima entre redes es `53,701 mm` (`0,0 mm³` de solape) y las distancias mínimas de boca a borde circular de cara son `12,662–26,886 mm` (`≥ 3,0 mm`). El respaldo completo está en `data/definicion-piezas/resultados/concesion-galerias-ciguenal-fusion.json`, generado por `scripts/evaluar_concesion_galerias_ciguenal_fusion.py` y `scripts/registrar_concesion_galerias_ciguenal.py`. La reubicación angular de las cuatro bocas exige confirmar el engrase de los cojinetes y la concentración de tensiones en el diseño del motor.

### Requisitos de estudio para apoyos y muñequillas

Para dimensionar el acabado y su control se adoptan las siguientes hipótesis
en las nueve superficies cilíndricas CIG-1 y CIG-2. No son tolerancias del
fabricante del motor ni establecen holgura de cojinete. La temperatura de
referencia es 20 °C; U es una cuota máxima de incertidumbre expandida del
método, no una incertidumbre medida. Para un intervalo se acepta la medida
entre L + U y H − U; para un máximo, si medida + U no supera el límite.

| Característica | Límite de estudio | Cuota U | Control previsto |
|---|---:|---:|---|
| Diámetro de apoyos | 63,9875–64,0125 mm | 0,002 mm | Micrómetro o medición equivalente en varias secciones y direcciones. |
| Diámetro de muñequillas | 59,9875–60,0125 mm | 0,002 mm | Igual que los apoyos. |
| Redondez | Zona radial ≤ 0,005 mm | 0,001 mm | Medición de forma en varias secciones de cada cilindro. |
| Conicidad | Diferencia de diámetros entre secciones extremas ≤ 0,010 mm | 0,002 mm | Comparar diámetros en ambos extremos de cada cilindro. |
| Excentricidad de muñequillas | 44,00 ± 0,02 mm respecto a A | 0,004 mm | Medir los ejes de muñequillas respecto al eje de estudio A. |
| Fase de muñequillas | 0°, 180°, 180°, 0° ± 0,05° respecto a C, en el orden F163, F147, F125, F103 | 0,01° | Medir orientación de los ejes respecto al plano C. |
| Textura | Ra ≤ 0,25 µm | 0,03 µm | Rugosímetro sobre cada cilindro, con procedimiento y filtro definidos para la inspección. |

[MAHLE](https://www.mahle-aftermarket.com/media/local-media-north-america/pdfs-%26-thumbnails/catalogs-and-literature/engine-parts-hd/ep-30jd-06web.pdf)
recomienda para muñones de 38 a 250 mm una amplitud diametral de 0,025 mm;
para aplicaciones de alta carga indica una diferencia de diámetros por falta de
redondez de 0,005 mm y Ra de 10 micropulgadas, aproximadamente 0,254 µm. Centrar
el intervalo en el nominal, usar una zona radial de redondez de 0,005 mm y
redondear Ra a 0,25 µm son elecciones del estudio: la zona radial no equivale
directamente a la diferencia de diámetros de la fuente. Se adopta esa textura
como objetivo conservador sin atribuir al motor una categoría de carga. Para la
conicidad se usa como hipótesis 0,010 mm en toda la cara cilíndrica; la fuente
asocia ese valor a longitudes de 25 a 50 mm. Las cuotas U son hipótesis para
planificar la metrología. La guía de [rectificado y pulido de MAHLE](https://www.mahle-aftermarket.com/na/en/support/installation-tips/crank-grinding-and-polishing.jsp)
trata el acabado de muñones; alcanzar el valor de textura mediante rectificado
solo no se presupone.
Para el control de estudio, A se materializa con los ejes de F174 y F095 y C
contiene A y el eje de F163. Las bandas de excentricidad y fase son hipótesis
de planificación, no datos de servicio: implican una carrera cinemática de
88,00 ± 0,04 mm y un arco de aproximadamente 0,038 mm para 0,05° a 44 mm.
Los criterios y su procedencia se registran en
`data/definicion-piezas/resultados/requisitos-apoyos-ciguenal.json`, generado
por `scripts/registrar_requisitos_ciguenal.py`.

### Requisitos propuestos y pendientes

| Zona | Propuesta fundamentada | Datos necesarios antes de fijar valores |
|---|---|---|
| Forjado recibido | Identidad 42CrMo4, +QT, propiedades por sección, integridad y sobrematerial. | Norma aplicable a la modalidad de forja, plano de entrada y documentación del lote. |
| Apoyos y muñequillas | Los criterios de tamaño, redondez, conicidad, excentricidad, fase y textura de estudio figuran arriba; definir las demás relaciones entre ejes y orientación de acabado. | Cojinetes, lubricación, cargas, régimen y análisis de fatiga para establecer requisitos de servicio. |
| Inducción | La [ruta de estudio](rutas-fabricacion.md#cigüeñal) fija dureza superficial y profundidad residual nominales para las pistas de apoyos y muñequillas. | Delimitar la extensión efectiva y transiciones con los acuerdos; la especificación de estudio no acredita fatiga ni desgaste en servicio. |
| Caras, extremos y radios | Posición axial, orientación, ajustes, transiciones y aristas. | Uniones conjugadas, empuje y tensiones locales. |
| Equilibrado y entrega | Estado de equilibrio, zonas/límites de corrección, limpieza de galerías, secado y protección. | Conjunto rotativo, velocidad de referencia, criterio de aceptación, contaminante admisible y conservación. |

Para los diez agujeros pasantes de brida se adoptan como hipótesis de estudio
Ø10 ± 0,075 mm, posición diametral máxima 0,20 mm respecto a A|B|C sobre la
circunferencia nominal Ø119 mm y Ra ≤ 3,2 µm. Las cuotas U para la regla de
aceptación anterior son respectivamente 0,005 mm, 0,020 mm y 0,3 µm. Se
desbarban ambas bocas sin dejar rebaba visible. Son valores para planificar
taladrado y control, no definen rosca, ajuste de pasador ni una unión conjugada.
El registro reproducible es
`data/definicion-piezas/resultados/requisitos-brida-ciguenal.json`, generado
por `scripts/registrar_requisitos_brida_ciguenal.py`.

#### Cobertura completa de las 176 caras y requisitos extendidos de estudio

La partición exhaustiva de las 176 caras del sólido `Ciguenal.step` (`Cuerpo1`: 1 cono, 82 cilindros, 8 NURBS, 53 planos y 32 toros) distingue tres tratamientos de estudio, verificados frente a `preforma-ciguenal-reservas-axiales.step`:

| Familia | Subzonas cubiertas (F000–F175) | Tratamiento | N.º caras |
| --- | --- | --- | ---: |
| CIG-1 | 5 apoyos (`F095, F111, F139, F155, F174`), 9 acuerdos `R1,5` y 9 hombros planos | Mecanizada | 23 |
| CIG-2 | 4 muñequillas (`F103, F125, F147, F163`), 8 acuerdos `R1,5` y 8 hombros planos | Mecanizada | 20 |
| CIG-3 | Brida (`F002, F003, F170`) y 10 agujeros pasantes Ø10 (`F001, F004–F012`) | Mecanizada | 13 |
| CIG-4 | Nariz (`F000, F069, F068`) y cono 45° (`F067`) | Mecanizada | 4 |
| CIG-5 | 4 redes de galerías Ø5 (`F070–F093`, incluidas transiciones tóricas/NURBS) | Interior | 24 |
| CIG-6 | 17 collares cilíndricos Ø71 mm (`0,000 mm` de reserva radial), 11 toros exteriores `R=37,0 mm` y 64 caras de brazos/contrapesos | Conservada de forja | 92 |
| **Total** | **F000–F175 sin solapamientos ni omisiones** | **60 mec. / 24 int. / 92 forja** | **176** |

En el muestreo sobre `preforma-ciguenal-reservas-axiales.step`, los 17 acuerdos interiores `R1,5` (`R = 33,5 mm` en apoyos y `R = 31,5 mm` en muñequillas) disponen de reserva normal positiva (`2,582–4,113 mm`), mientras que los 17 collares cilíndricos Ø71 mm (`R = 35,5 mm`) y sus 11 toros exteriores (`R = 37,0; r = 1,5 mm`) tienen reserva radial nula y se conservan en estado de forja. Sobre los ocho arcos exteriores Ø160 mm de los contrapesos (`F017/F027/F055/F065` en `−Z` y `F029/F039/F045/F048` en `+Z`) queda autorizada, por decisión del usuario, la corrección puntual de equilibrado mediante taladrado radial.

Como hipótesis de planificación para cerrar la ruta nominal (20 °C y banda de guarda con cuota `U`, no cotas de fabricante de motor), se añaden:

| Característica extendida | Criterio nominal de estudio | Cuota U | Control previsto |
|---|---|---:|---|
| Coaxialidad de apoyos intermedios `F155/F139/F111` | `≤ 0,015 mm` respecto a A | 0,003 mm | Comparador / CMM sobre apoyos |
| Paralelismo de muñequillas `F163/F147/F125/F103` | `≤ 0,010 mm` en 38 mm respecto a A | 0,002 mm | CMM respecto a A |
| Anchura de hombros: empuje `F138/F136` | `34,00 ± 0,04 mm`; salto axial `≤ 0,015 mm`; `Ra ≤ 0,8 µm` | 0,006 mm | Galga / CMM y rugosímetro |
| Anchura de hombros: apoyos `F155/F111` y `F174` | `34,00 ± 0,06 mm` y `72,00 ± 0,08 mm`; salto `≤ 0,030 mm`; `Ra ≤ 1,6 µm` | 0,006 mm | Calibre / CMM |
| Anchura de hombros de muñequillas (4 pares) | `41,00 ± 0,05 mm`; perpendicularidad `≤ 0,025 mm`; `Ra ≤ 0,8 µm` | 0,006 mm | Calibre / CMM y rugosímetro |
| 17 acuerdos `R1,5` (`CIG-1` y `CIG-2`) | `R = 1,50 ± 0,15 mm`; escalón tangencia `≤ 0,010 mm`; `Ra ≤ 0,8 µm`; guarda inducción `1,5–2,5 mm` | 0,020 mm | Proyector / perfilómetro |
| Nariz `F069` y frente `F000` | `F069`: `Ø31,984–32,000 mm`, redond. `0,005`, conic. `0,010`, coax. `0,020 mm`, `Ra ≤ 0,8 µm`. `F000`: long. total `726,70 ± 0,20 mm`, perp. `0,050 mm`, `Ra ≤ 3,2 µm` | 0,002 / 0,030 mm | Micrómetro / medidor de longitud |
| Hombro `F068`, rincón vivo `F068–F069` y cono `F067` | `F068`: pos. B `580,70 ± 0,10 mm`, salto `≤ 0,020 mm`, `Ra ≤ 1,6 µm`; arista interior `ISO 13715 [0,0; +0,20] mm`. `F067`: `45,0° ± 0,5°`, perfil `≤ 0,10 mm`, `Ra ≤ 1,6 µm` | 0,030 / 0,015 mm | Perfilómetro / plantilla óptica / CMM |
| Brida `F003`, `F002` y `F170` | `F003`: `Ø152,00 ± 0,05 mm`, coax. `0,030 mm`. `F002`: planitud `0,015`, salto `0,020 mm`, `Ra ≤ 0,8 µm`. Espesor `16,70 ± 0,05 mm`, paral. `F170 ≤ 0,040 mm`, `Ra ≤ 3,2 µm` | — | Micrómetro, comparador y rugosímetro |
| Aristas exteriores y bocas `CIG-5` | Exteriores y brida: `ISO 13715 [-0,20; 0,0] mm`; bocas `CIG-5`: `[-0,30; -0,05] mm` sin rebaba | 0,050 mm | Inspección visual / boroscopio y galga |
| Equilibrado dinámico (2 planos) | Desequilibrio residual `≤ 15,0 g·mm/plano` (referencia metodológica `ISO 21940-11`, no dato OEM); corrección por taladro radial Ø8–12 mm en arcos Ø160 mm (ligamento `≥ 8,0 mm` a `CIG-5` y `≥ 3,0 mm` a caras laterales) | 1,5 g·mm | Equilibradora dinámica bifásica |
| Limpieza técnica (`ISO 16232`) | Residuo total `≤ 5,0 mg/pieza` (subcuota galerías `≤ 1,5 mg`); partículas metálicas `< 100 µm`, no metálicas `< 200 µm`; blanco `≤ 10 %`, recuperación `≥ 90 %`, decaimiento `≤ 10 %` | 0,5 mg / 10 µm | Extracción gravimétrica y granulométrica por lote |

Los registros reproducibles de cobertura y requisitos completos se almacenan bajo
`data/definicion-piezas/resultados/cobertura-caras-ciguenal.json` y
`data/definicion-piezas/resultados/requisitos-completos-ciguenal.json`, generados
por `scripts/registrar_cobertura_requisitos_ciguenal.py`.

## Ficha de tapa de culata

| Característica | Definición del estudio |
| --- | --- |
| Entrega | [Tapa Culata.step](../data/cad/CAD%20-%20Piezas/Tapa%20Culata.step), un sólido. Medición de referencia (`data/fabricacion/tapa-culata-solido-2026-11-07.json`); sus índices solo valen para esa importación |
| Material | EN 1706 AC-46000-D-F, aluminio inyectado a alta presión en estado F. Densidad nominal 2,75 kg/dm³, volumen de entrega 2.029,3344 cm³ y masa nominal aproximada 5,5807 kg |
| Entrada | [Preforma de tapa](../data/cad/estudio/preforma-tapa-culata-estudio.step): 1,5 mm de reserva en las caras mecanizadas (`2.102,6329 cm³`, `5,7822 kg`, arranque `3,486 %`). Medición de preforma (`data/fabricacion/tapa-culata-preforma-2026-11-07.json`), con entrega contenida |
| Mecanizado de junta | Nueve caras coplanarias de unión con culata; su normal es (0; sen 8°; cos 8°). Cota mecanizada N·x = 82,141 mm (sobreespesor 1,5 mm retirado). Tolerancia de planitud global ≤ 0,05 mm y posición nominal ±0,10 mm respecto a apoyos A |
| Fijaciones | Siete taladros pasantes de entrada Ø7 terminados a Ø10 H11 (+0,090 / 0,000 mm según ISO 286-2:2010 en tramo >6..10 mm), profundidad de corte 12,5 mm (11,5 mm de pieza más 0,5 mm de entrada y 0,5 mm de salida; 10,0 mm acabados). Tolerancia geométrica de localización Ø0,20 mm respecto a A\|B\|C |
| Textura y rugosidad | Plano de junta mecanizado con fresa R245: Ra ≤ 1,6 µm (U ≤ 0,2 µm). Paredes de los siete taladros mandrinados con CoroBore 824 XS: Ra ≤ 3,2 µm (U ≤ 0,3 µm) |
| Aristas y desbarbado | Matado de bordes según UNE-EN ISO 13715:2019 en intervalo [−0,20; 0,0] mm, sin rebaba cortante, viruta adherida ni redondeo destructivo de las caras de junta |
| Limpieza final | Residuo particulado extraíble según ISO 16232: masa total ≤ 3,0 mg/tapa (U ≤ 0,3 mg); ninguna partícula metálica ≥ 100 µm ni no metálica ≥ 200 µm |
| Control y liberación | 100 % en línea: calibres pasa/no pasa Ø10 H11, mármol/comparadores para planitud, rugosímetro en junta e inspección visual de aristas y secado. Auditoría CMM cada 20 piezas y gravimétrica cada 300 piezas |
| Superficies conservadas | Diámetros Ø11, Ø160 y Ø180 y restantes paredes conservan la geometría de entrega en bruto HPDC, bajo tolerancias generales de fundición ISO 8062-3. No inferir funciones de bujía, aceite o sensor ni añadir ranuras o roscas |

La ficha Raffmetal de AC-46000 (`data/fabricacion/fuentes/definicion-piezas/tapa-culata-raffmetal-2026-11-07.json`)
respalda la densidad nominal; no identifica esta pieza ni convierte propiedades
informativas en garantías del suministro. El material genérico «Acero» y sus propiedades de importación no son la
especificación del caso. La reserva es decisión geométrica del estudio;
los ejemplos de ISO 8062-3 no asignan automáticamente un grado a esta tapa.
Los requisitos dimensionales, geométricos, de rugosidad, aristas y limpieza arriba tabulados
son decisiones funcionales del TFG para garantizar estanqueidad con la junta elastomérica,
paso libre de tornillería sin acuñamiento y ausencia de contaminantes hacia la distribución;
no se atribuyen tolerancias OEM inexistentes.
La consulta normativa archivada (`data/fabricacion/fuentes/definicion-piezas/tapa-culata-aenor-2026-11-07.json`)
conserva alcance, designación y límites, sin atribuirle a la norma la elección de pieza.
La pieza de entrega es la que apoya en la culata; la reserva no forma parte
de la interfaz final. La [ruta](rutas-fabricacion.md#tapa-de-culata) contiene
mandrinado y planeado, y el [diseño](diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio)
los contactos y la secuencia de amarre. No se acredita estanqueidad por contacto CAD.

#### Cobertura de las 143 caras, ligamentos y requisitos completos de la tapa

La partición exhaustiva en OpenCASCADE de las 143 caras del sólido de entrega `Tapa Culata.step` (`F000–F142`: `115` planos, `28` cilindros y `0` otras superficies) asigna todas las caras sin omisiones ni solapamientos mediante `scripts/registrar_cobertura_requisitos_tapa.py`:

| Familia | Subzonas cubiertas (`F000–F142`) | Tipo geométrico | Tratamiento | N.º caras |
| --- | --- | --- | --- | ---: |
| `TAP-1` | Plano de junta (`2` largueros `F005/F142` + `7` puentes coplanarios `N·x = 82,141 mm`; `46.689,2 mm²`) | Plane | Mecanizada (`TAP-01` planeado `R245`, `−1,5 mm`) | 9 |
| `TAP-2` | `7` taladros pasantes de fijación `Ø7 → Ø10 H11` (`L = 10,0 mm` acabado / `11,5 mm` bruto) | Cylinder | Mecanizada (`TAP-01` mandrinado `CoroBore`, `+1,5 mm` radial) | 7 |
| `TAP-3` | `2` bandas traseras de apoyo datum `A` (`N·x = 92,141 mm`, `13.888,03 mm²`; alojan `A1–A3` y contrapunto) | Plane | Conservada HPDC (referencia primaria `A`) | 2 |
| `TAP-4` | `73` caras frontales longitudinales (`±X`) y nervios (incluye datum `B1/B2` en `F001/F007` y `XB` en `F031`) | Plane | Conservada HPDC (incluye datum `B`) | 73 |
| `TAP-5` | `31` caras laterales transversales (`±ym`; incluye datum `C` en `F138` y apriete `OC` en `F086`) | Plane | Conservada HPDC (incluye datum `C`) | 31 |
| `TAP-6` | `7` bóvedas cilíndricas (`1×Ø180 F004 + 6×Ø160`) y `14` conductos cilíndricos `Ø11 mm` | Cylinder | Conservada HPDC (sin función de inyector/sensor atribuida) | 21 |
| **Total** | **`F000–F142` sin solapamientos ni omisiones** | **115 Plane / 28 Cylinder** | **16 mec. / 127 HPDC** | **143** |

Sobre las nueve caras coplanarias de `TAP-1`, la comprobación BRep 2D en malla de `1 mm` (`46.674` puntos muestreados) verifica una cobertura del **`97,842 %`** antes del traslado a `JI2` (`distancia_maxima_previa = 99,561 mm`) y del **`100,0 %`** tras el segmento de `JI2`, con distancia máxima **`54,062 mm < 80,0 mm`** (margen radial residual `25,938 mm`). En los siete taladros `TAP-2`, la separación mínima entre ejes es **`45,0 mm`** y los ligamentos mínimos de pared al contorno exterior medidos en `BRepExtrema` son **`7,0 mm`** en `F008, F009, F038, F039` y **`5,0 mm`** en `F010, F040, F041`.

El inventario de requisitos y cuotas de incertidumbre `U` (`data/definicion-piezas/resultados/requisitos-completos-tapa.json`, derivado de `data/definicion-piezas/resultados/cobertura-caras-tapa.json`) aplica la regla de aceptación con banda de guarda (`[L + U; H − U]` o `medida + U ≤ T`):

| Característica de la tapa | Criterio nominal de estudio | Cuota `U` | Control y norma de referencia |
| --- | --- | ---: | --- |
| Diámetro `7` taladros (`TAP-2`) | `Ø10 H11` (`[10,000; 10,090] mm`, ISO 286-2 tramo `>6..10 mm`) | `0,005 mm` | Calibre P/NP en puesto + CMM c/20 pz (`ISO 286-2`) |
| Localización de taladros | `Ø0,20 mm` respecto a `A\|B\|C` | `0,020 mm` | Auditoría CMM c/20 pz (`ISO 1101 / ISO 5459`) |
| Planitud global de junta (`TAP-1`) | `≤ 0,05 mm` sobre `9` caras coplanarias (incl. huella `JI1`) | `0,005 mm` | Mármol/comparadores `100 %` + CMM c/20 pz |
| Cota de plano de junta | `N·x = 82,141 ± 0,10 mm` respecto a `A` (espesor `10,00 ± 0,10 mm`) | `0,020 mm` | Galga/comparador respecto a `A` + CMM c/20 pz |
| Rugosidad `Ra` junta / taladros | Junta `≤ 1,6 µm`; taladros `≤ 3,2 µm` (validar BUE en `1125`) | `0,2 / 0,3 µm` | Rugosímetro (`UNE-EN ISO 21920-1/-2/-3:2023`) |
| Matado de aristas (`14` bocas y junta) | `[−0,20; 0,0] mm` sin rebaba desprendible ni rayado | `0,050 mm` | Visual `100 %` (`UNE-EN ISO 13715:2019`) |
| Limpieza técnica | Residuo `≤ 3,0 mg/tapa`; metálicas `< 100 µm`, no met. `< 200 µm` | `0,3 mg / 10 µm` | Gravimetría/granulometría c/300 pz (`ISO 16232:2018`) |
| `127` superficies HPDC conservadas | `DCTG 9 = 3,6 mm` (`>400..630 mm`), `GCTG 3 = 0,9 mm`, pared `DCTG 10 = 2,2 mm` | — | Control de recepción de lote (`UNE-EN ISO 8062-3:2023`) |

## Normas UNE y correspondencia europea

Se han abierto las fichas oficiales indicadas abajo. El mapa normativo con copias, pasajes y límites (`data/fabricacion/fuentes/definicion-piezas/fuentes.json`) conserva el respaldo. Las fichas públicas permiten verificar título, ámbito y edición; no sustituyen las tablas completas necesarias para contratar material o emitir un plano.

Para la alternativa de culata se ha abierto además una copia de EN 1706:2020+A1:2021 alojada por Alu-Block, con portada de su adopción húngara. Es texto normativo reproducido por un tercero, no una descarga del organismo español; su procedencia se conserva en el registro. Se han comprobado las páginas de designación, tabla de propiedades y condiciones de ensayo.

| Aplicación | Referencia comprobada | Uso y límite |
|---|---|---|
| Aluminio moldeado | [UNE-EN 1706:2020+A1:2022](https://tienda.aenor.com/p/norma-une-en-1706-2020-a1-2022-n0069733), idéntica a EN 1706:2020+A1:2021. | Composición y propiedades de piezas moldeadas. **Pendiente verificar la correspondencia exacta AlSi7MgCu0.5 T5 → EN AC y su condición de suministro**; no declarar equivalencia por parecido del nombre. EN AC-45500/AlSi7Cu0,5Mg de Raffmetal sigue siendo referencia de densidad, no sustitución aprobada. |
| Suministro de fundición | [UNE-EN 1559-4:2015](https://tienda.aenor.com/p/norma-une-en-1559-4-2015-n0054789). | Requisitos adicionales para piezas moldeadas de aluminio. Requiere concretar el acuerdo de suministro. |
| Acero para temple/revenido | [UNE-EN ISO 683-2:2019](https://tienda.aenor.com/p/norma-une-en-iso-683-2-2019-n0061368), idéntica a EN ISO 683-2:2018. | Referencia candidata para 42CrMo4 +QT. Comprobar forma de producto, sección, propiedades y suministro del forjado concreto. |
| Modalidad de forja | [UNE-EN 10250-3:2022](https://tienda.aenor.com/p/norma-une-en-10250-3-2022-n0069938). | Es de **forja libre**. No trasladarla automáticamente a una preforma de forja en matriz. La modalidad de estudio se fija en [suministro](diseno-fabricacion-estudio.md#material-obtención-y-estado); no está cualificada industrialmente. |
| Documentación de lote | [UNE-EN 10204:2006](https://tienda.aenor.com/p/norma-une-en-10204-2006-n0036595), EN 10204:2004. | Clasifica documentos de inspección. La norma clasifica los tipos sin elegir uno para el caso. El [suministro de estudio](diseno-fabricacion-estudio.md#lote-muestras-y-aceptación) exige 3.1 por decisión propia. |
| Geometría y referencias | [UNE-EN ISO 1101:2017](https://tienda.aenor.com/p/norma-une-en-iso-1101-2017-n0058030) y [UNE-EN ISO 5459:2024](https://tienda.aenor.com/p/norma-une-en-iso-5459-2024-n0073652). | Lenguaje para tolerancias geométricas y referencias del futuro plano; no eligen datums o límites por el diseñador. |
| Textura de perfil | [UNE-EN ISO 21920-1:2023](https://tienda.aenor.com/p/norma-une-en-iso-21920-1-2023-n0071398), [parte 2:2023](https://tienda.aenor.com/p/norma-une-en-iso-21920-2-2023-n0071399) y [parte 3:2023](https://tienda.aenor.com/p/norma-une-en-iso-21920-3-2023-n0071400). | Indicación, parámetros y operadores. No proporcionan Ra/Rz universales para estas piezas. |
| Profundidad endurecida | [ISO 18203:2026](https://tienda.aenor.com/p/norma-iso-18203-2026-089021) (vigente ISO; UNE-EN ISO 18203:2022 vigente en UNE). Lectura del 2026-11-04 en la suscripción AENORmás, sin archivar el PDF. | La definición, el umbral de dureza mantenido en el caso y el alcance de las ediciones consultadas se conservan en los [objetivos de aceptación](diseno-fabricacion-estudio.md#objetivos-de-aceptación-y-controles). |
| Aristas de forma no definida | UNE-EN ISO 13715:2019 (`ISO 13715:2017`, vigente en AENORmás). | Notación de aristas exteriores `[-0,20; 0,0] mm`, bocas `[-0,30; -0,05] mm` y rincón interior vivo `F068–F069` `[0,0; +0,20] mm`. |
| Tolerancias generales GPS | UNE-EN ISO 22081:2023 (`ISO 22081:2021`, vigente en AENORmás). | Sustituye a UNE-EN 22768-2:1994 (anulada 08/02/2023) y evita usar ISO 2768-1:1989 (anulada 09/11/2026); no asigna grados sin acotación en plano. |
| Tolerancias de fundición | UNE-EN ISO 8062-3:2023 (`N0072273`). | Marco ya identificado para la tapa. No asigna un grado a `PF-CUL-J` ni gobierna los criterios mecanizados de culata. |
| Tolerancias dimensionales ISO | UNE-EN ISO 286-2:2010. | En la tapa fija `Ø10 H11` del tramo `>6..10 mm`. En la culata, `Ø6,000–6,010` y `Ø31/Ø35` con `+0,020` son límites de estudio, no un ajuste H6 o H7. |
| Limpieza de componentes | ISO 16232:2018 (vigente en AENORmás). | Marco metodológico de extracción gravimétrica y granulométrica de residuos particulados en automoción (no confundir con UNE-EN 16232 de columpios). |
| Equilibrado de rotores rígidos | ISO 21940-11:2016 + Amd 1:2022 (vigente en catálogo AENORmás). | Marco de referencia para el estudio bifásico de equilibrado; la cota `15,0 g·mm/plano` es hipótesis del estudio, no grado OEM demostrado. |
| Agujeros de centrado | UNE-EN ISO 6411:1998 (`ISO 6411:1982`, vigente en AENORmás). | Referencia de representación de centros; la ruta nominal de cigüeñal prescinde de ellos mediante pistas `Ø64,8 mm`. |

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

La dureza de catálogo no se convierte en requisito ni acredita conformidad con UNE-EN ISO 683-2 del forjado. El prefijo F del catálogo tampoco reemplaza la especificación europea de suministro. Las capturas de aluminio muestran la cadena buscada con los filtros UNE y EU y un área de resultados sin filas visibles; la captura UNE conserva la cabecera del acero previamente seleccionado. Acreditan la consulta archivada, no una selección de aluminio ni una búsqueda exhaustiva del catálogo. Se conserva el material elegido y el pendiente normativo. Las observaciones se recogen en coroplus-materiales.json (`data/fabricacion/fuentes/definicion-piezas/coroplus-materiales.json`). No se seleccionan herramientas, máquinas, amarres, parámetros de corte ni tiempos.

Las masas se calculan como m = V × ρ / 10⁹ con V en mm³, ρ en kg/m³ y m en kg. La [derivación](../scripts/derivar_definicion_piezas.py) comprueba coherencia de los ejes y pasos.

Las copias de entrega representan los alojamientos y fondos de la culata. Permanecen abiertos los planos y ajustes de los componentes conjugados, los planos de suministro de las preformas, la equivalencia normalizada exacta de culata y T5, el suministro de ambos materiales y la validación estructural y de aceptación. Las cotas de estudio permiten revisar la forma; no sustituyen esos datos.

## Fuentes técnicas

- [Sandvik, M5C90](https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/downloads/global/brochures/sv-se/c-1040-203.pdf): caras de culata de aluminio, acabado y rebabas; no especificación dimensional del caso.
- [Sandvik, Crankshaft Excellence](https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/downloads/global/brochures/en-gb/c-2940-152.pdf): geometría y funciones de apoyos y muñequillas; no transferencia de parámetros de mecanizado.
- [Raffmetal, EN AC-45500](https://www.raffmetal.com/wp-content/uploads/sites/4/EN-45500-AlSi7Cu05Mg-1.pdf), p. 1, Physical Properties: densidad aproximada 2,66 kg/dm³. No se adopta como equivalencia metalúrgica exacta.
- [Ovako, 42CrMo4](https://steelnavigator.ovako.com/steel-grades/42crmo4/), Other properties: referencia de densidad típica de 7.800 kg/m³ ya aceptada para la estimación de masa. No hay copia local recuperada; no se utiliza para dar por verificada una especificación de inducción o propiedades del forjado.
- [European Aluminium, Cylinder heads, versión 2011](https://european-aluminium.eu/wp-content/uploads/2022/11/aam-applications-power-train-4-cylinder-head.pdf), §4.4, p. 8: antecedente de denominación y tratamientos; no equivalencia normativa vigente de la aleación/estado del caso.
- [EN 1706:2020+A1:2021, copia alojada por Alu-Block](https://alublock.net/wp-content/uploads/2024/02/msz-en-1706-2020-a1-2022-english-with-hungarian-cover.pdf), §5.3–5.5, §7.1, tabla 3 y §7.3–7.4: designación y condiciones de la alternativa; procedencia y límites en el registro de fuentes.

Las copias descargables y los pasajes abiertos se conservan en el registro de fuentes. Cuando el servidor impidió descargar una copia, el registro declara esa limitación en lugar de presentar un archivo inexistente.
