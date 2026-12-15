# Definición técnica de culata, tapa de culata y cigüeñal

**Objetivo del cigüeñal:** la pieza válida de referencia es el sólido original
[Ciguenal.step](../data/cad/Ciguenal.step). La preforma nominal y sus comprobaciones
están en el [diseño de estudio](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal),
y su ruta detallada `OP-10..OP-140` con concesión aprobada de galerías (`CIG-5`) y
autorización de equilibrado (`CIG-6`) en [rutas de fabricación](rutas-fabricacion.md#cigüeñal).

Estas fichas caracterizan las piezas del caso (sin planos liberados ni marca/modelo de motor) separando mediciones, material y requisitos. La tapa de culata entra como `EN 1706 AC-46000-D-F` (HPDC estado `F`) con sobremedida de `1,5 mm`; la culata adopta la revisión `CUL-E-02` (`culata-radios-estudio.step`) sobre `PF-CUL-J` (`CUL-E-01`, revisión geométrica 2, queda en `data/definicion-piezas/resultados/revision-entrega-fusion.json` y [data/cad/entrega](../data/cad/entrega/) como antecedente histórico); y el cigüeñal mantiene el sólido original [Ciguenal.step](../data/cad/Ciguenal.step). El [diseño de fabricación de estudio](diseno-fabricacion-estudio.md) fija preformas, amarres, cargas y criterios de aceptación y [recepción](diseno-fabricacion-estudio.md#suministro-nominal-y-recepción), sin acreditar ensayos ni tolerancias de lote industrial.

## Base geométrica y procedencia

Las capturas proceden del MCP de Autodesk Fusion 2706.1.14 (`Culata v2` rev. 2 `Cuerpo1`, `785` caras; `Ciguenal v1` rev. 1 `Cuerpo1`, `176` caras), con respaldos en `data/definicion-piezas/resultados/culata-fusion.json`, `ciguenal-fusion.json` e `interfaces-fusion.json`. Las operaciones de culata usan los [pares preforma/objetivo](../data/cad/README.md#base-para-las-operaciones-de-mecanizado) y el cigüeñal incorpora la [concesión CIG-5](#concesión-geométrica-aprobada-para-fabricación-cig-5). `F000` inicia la indexación por revisión medida (no es posición de ensamblaje ni identidad BRep automática por huella STEP). Se conservan los límites de diagnóstico geométrico ([definición del emplazamiento](definicion-emplazamiento.md#alcance)): la lectura no repara ni certifica validez funcional, el material genérico «Acero» de Fusion no se adopta y antes de reutilizar `Fxxx` se contrastan tipo, envolvente y área.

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

La frontera ya está decidida en la [definición del emplazamiento](definicion-emplazamiento.md#alcance) y en el [criterio de modelado](criterio-modelado-evaluacion.md#alcance-del-estudio): la planta mecaniza los alojamientos y entrega el cuerpo lavado; guías y asientos se instalan fuera. La revisión modela las superficies nuevas sobre los ocho ejes medidos, manteniendo sin valor diámetros de ajuste, retención y pared mínima admisible.

En el mismo contexto de ensamblaje, `F693–F696` corresponden a los cuatro vástagos de escape y `F697–F700` a los de admisión (holgura nominal nula frente a `Ø3,5`, lo que no acredita holgura de funcionamiento ni permite usarlos para insertar guías). Las caras `Ø12` (`F734/F735`, etc.) tienen normal exterior (superficies exteriores de salientes, no agujeros) y las `Ø3,5` y `Ø30/Ø34` normal interior. La comprobación de adyacencia (`data/definicion-piezas/resultados/entrega-culata-fusion.json`) enlaza cada pared `Ø3,5` con una transición tórica hacia su boca lateral `CUL-3` y su pared `Ø30/Ø34` (que linda con la cámara cónica), y censa siete caras parciales `Ø11` por eje `CUL-4` (`F736–F742` en `y = −34,168 mm`), sin acreditar apoyo completo ni cierres.

| Característica a especificar | Aceptación que debe definir la planta | Interfaz externa necesaria |
|---|---|---|
| Alojamiento de guía en el cuerpo | Diámetro y longitud de inserción, forma, posición y orientación respecto de las referencias aprobadas, textura y aristas. | Diámetro exterior, material, longitud, ajuste y método de instalación de la guía. El diámetro interior final y la holgura con el vástago pertenecen al estado posterior al montaje. |
| Alojamiento de asiento en el cuerpo | Diámetro, profundidad, apoyo axial, forma y relación con el eje correspondiente, textura y aristas. | Dimensiones y material del inserto, retención y operaciones posteriores. La banda de contacto con la válvula no se acepta como superficie del cuerpo de aluminio sin inserto. |
| Cuerpo entregado | Identificación de revisión y lote, conformidad de las superficies mecanizadas, limpieza, secado y protección según criterios acordados. | Responsabilidad de instalación y acabado, controles posteriores y tratamiento de una no conformidad atribuible al alojamiento. |

`CUL-E-01` (`data/definicion-piezas/resultados/revision-culata-diseno.json`, antecedente geométrico) y `CUL-E-02` usan `Ø6` y `Ø31/Ø35` con anillos de `0,5 mm` como cotas de estudio geométrico con fondo anular plano nuevo (sin reutilizar los salientes). El alcance de entrega (`data/definicion-piezas/resultados/alcance-culata-entrega.json`) incluye las ocho bocas, `F004/F251` y las 14 parciales `CUL-4`, excluyendo taladros/contornos sin función acreditada y conservando `CUL-6` sin ensayo atribuido. En [`CUL-E-02`](../data/cad/estudio/culata-radios-estudio.f3d), `F004` alcanza `X = −566,419 mm` y coincide en `12.240,217 mm²` con `Junta Colector:1` (`X = −534,919…−104,919`, `Z = 7,5…52,5 mm`), lo que sirve solo como referencia geométrica sin validar estanqueidad ni anchura de sellado ([Delprete y Rosso](https://saemobilus.sae.org/papers/exhaust-manifold-thermo-structural-simulation-methodology-2005-01-1076)).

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

La partición de las 817 caras de `CUL-E-02` está en `data/definicion-piezas/resultados/cobertura-caras-cylinder-head.json`, generada por `scripts/definicion_piezas/registrar_cobertura_requisitos_cylinder_head.py`. Cubre `F000–F816` sin solapes: 448 planos, 335 cilindros, 4 conos y 30 toros; 67 caras mecanizadas por completo, 2 laterales parciales y 748 conservadas en bruto. El espesor radial guía–saliente es 3,0 mm en los ocho ejes. El ligamento mínimo entre cajas es 16,153 mm, el mínimo al plano inferior es 4,551 mm y la separación mínima a `CUL-4` es 67,304 mm. Los 19 criterios siguen en `data/fabricacion/estudio-fabricacion.json` y se reúnen en `data/definicion-piezas/resultados/requisitos-completos-cylinder-head.json`. Ese registro no adopta `EN AC-45500` ni asigna un grado de ISO 8062-3 a `PF-CUL-J`.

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
| CIG-5 | Doce caras cilíndricas Ø5 mm agrupadas con transiciones tóricas y NURBS en **cuatro conjuntos conexos de paredes**, con dos bocas sobre apoyos/muñequillas en cada conjunto. | El STEP original representa cuatro comunicaciones. El estudio de fabricación aplica la [concesión de cuatro taladros rectos](#concesión-geométrica-aprobada-para-fabricación-cig-5). Quedan por validar el proceso y la lubricación. |
| CIG-6 | Brazos, masas de compensación y transiciones entre diámetros. | Se autoriza la corrección puntual en los ocho arcos exteriores Ø160 mm indicados en la [cobertura de caras](#cobertura-completa-de-las-176-caras-y-requisitos-extendidos-de-estudio). Falta el análisis de fatiga. |

**Referencias descriptivas propuestas:** A = eje común de los cinco apoyos; B = cara F002, x = −656,70 mm; C = plano que contiene A y el eje de la muñequilla F163 en +Z. A expresa las excentricidades, B sitúa las cotas axiales y C fija la fase. El apoyo axial funcional y el sistema de referencias de inspección siguen pendientes. No se eligen sujeciones.

### Extremos, hombros y acuerdos del cigüeñal

En el documento abierto «Ciguenal», cuerpo «Cuerpo1», se han contrastado las
176 caras con la medición original por tipo, área y caja: las diferencias
máximas de área y coordenadas de caja son cero con umbrales de identificación
de 0,001 mm² y 0,001 mm. Esos umbrales no son tolerancias de fabricación.
Las coordenadas siguientes están en milímetros y corresponden al componente.
La lectura y sus adyacencias están en el almacén bajo
`data/definicion-piezas/resultados/censo-exterior-ciguenal-fusion.json`;
se obtiene con `scripts/definicion_piezas/fusion/inspeccionar_ciguenal_fusion.py` y se registra con
`scripts/definicion_piezas/registrar_inspeccion_ciguenal.py`.

El censo de caras exteriores (`results/definicion-piezas/censo-exterior-ciguenal-fusion.json`, script `inspeccionar_ciguenal_fusion.py` / `registrar_inspeccion_ciguenal.py`) localiza la nariz (`F000` en `x = +70 mm`, cilindro `F069` `Ø32` en `x = −76..+70 mm`, hombro vivo `F068` en `x = −76 mm` sin acuerdo interpuesto y cono `F067` `45°` en `x = −78..−76 mm` contiguo a `F095`), la brida (`F002`/`F170` en `x = −656,7`/`−640 mm`, exterior `F003` `Ø152 mm` y `10` taladros `Ø10 mm` en `Ø119 mm`), los `8` acuerdos de muñequillas (`R1,5` en `F101/F104`, `F123/F126`, `F145/F148`, `F161/F164`) y los `9` acuerdos de apoyos (`R1,5` en `F109/F112`, `F137/F140`, `F153/F156`, `F166/F175`, más `F096` en `F095`). El radio menor del toro describe aquí el acuerdo, no su radio mayor ni tolerancias o acabado.

### Comunicaciones internas comprobadas

La adyacencia por aristas separa las 24 caras `F070–F093` en cuatro redes conexas `apoyo ↔ muñequilla` (`CIG-5-1`: `F095 ↔ F103`, longitud estimada `136,893 mm`, transiciones tóricas `F070/F073`; `CIG-5-2`: `F111 ↔ F125`, `≈131,699 mm`, NURBS; `CIG-5-3`: `F139 ↔ F147`, `≈131,699 mm`, NURBS; `CIG-5-4`: `F155 ↔ F163`, `131,621 mm`, transiciones tóricas `F089/F092`). Sus coordenadas de boca, tramos rectos y sondeos se consultan en `results/definicion-piezas/trayectorias-galerias-ciguenal-fusion.json#/networks` (`medir_galerias_ciguenal_fusion.py` / `registrar_galerias_ciguenal.py`). En `CIG-5-1` y `CIG-5-4` el recorrido suma rectas y arcos centrales; en `CIG-5-2` y `CIG-5-3` promedia los arcos de costura NURBS sin demostrar una línea central completa. Los ocho rayos centrales `+Z` no encuentran otra cara; sondeos a `±0,1 mm` confirman orientación local sin certificar caudal, limpieza ni comunicación entre redes o alimentación desde `F174`.

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/censo-exterior-ciguenal-fusion.json --pointer /faces
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/trayectorias-galerias-ciguenal-fusion.json --pointer /networks
```

#### Concesión geométrica aprobada para fabricación (`CIG-5`)

Por decisión del usuario ante la ausencia de capacidad industrial de serie para conductos curvos `R12–R15 mm` a `Ø5 mm` en acero `42CrMo4 +QT` y el rechazo booleano de las alternativas ciegas o con tapón, la ruta nominal adopta **cuatro taladros rectos pasantes `Ø5 mm` sin tapones** (`CIG-5-1..4`), conservando las cuatro comunicaciones `apoyo ↔ muñequilla` y reubicando `180°` cuatro bocas sobre `y = 0` (`F095` `z = +32 → −32`, `F125` `z = −14 → −74`, `F147` `z = −14 → −74`, `F155` `z = +32 → −32`), con longitudes entre bocas de **`127,804 / 128,769 mm`** (`CIG-5-1`, `33,964°`, ligamento mínimo `7,794 mm` a `F096`) y **`120,354 / 121,262 mm`** (`CIG-5-2..4`, `28,269°`, ligamento `8,393–8,541 mm` a `F123/F145/F161`).

Frente a las cuatro redes curvas originales (`10.434,907 mm³` totales), la intersección compartida de los nuevos conductos es `1.645,294 mm³`, se rellenan `8.789,612 mm³` de tramo curvo original y se perforan `7.952,268 mm³` de metal nuevo, lo que supone una variación neta de pieza de **`+837,345 mm³` (`+6,531 g` a `7.800 kg/m³`)**. La separación mínima entre redes es `53,701 mm` (`0,0 mm³` de solape) y las distancias mínimas de boca a borde circular de cara son `12,662–26,886 mm` (`≥ 3,0 mm`). Las coordenadas exactas por red y el balance volumétrico completo se consultan en `results/definicion-piezas/concesion-galerias-ciguenal-fusion.json` (`#/option_c_4straight_approved` y `#/option_c_totals`, generados por `evaluar_concesion_galerias_ciguenal_fusion.py` y `registrar_concesion_galerias_ciguenal.py`). La reubicación angular de las cuatro bocas exige confirmar el engrase de los cojinetes y la concentración de tensiones en el diseño del motor.

### Requisitos de estudio para apoyos, muñequillas y brida

A `20 °C` y bajo regla de banda de guarda (`[L + U; H − U]` o `medida + U ≤ T`, sin ser tolerancias OEM), las hipótesis de acabado en las nueve superficies `CIG-1`/`CIG-2` (`results/definicion-piezas/requisitos-apoyos-ciguenal.json`) fijan: apoyos `63,9875–64,0125 mm` (`U = 0,002`), muñequillas `59,9875–60,0125 mm` (`U = 0,002`), redondez radial `≤ 0,005 mm` (`U = 0,001`), conicidad `≤ 0,010 mm` (`U = 0,002`), excentricidad `44,00 ± 0,02 mm` respecto a `A` (`U = 0,004`), fase `0°, 180°, 180°, 0° ± 0,05°` respecto a `C` (`U = 0,01°`) y `Ra ≤ 0,25 µm` (`U = 0,03 µm`). [MAHLE](https://www.mahle-aftermarket.com/media/local-media-north-america/pdfs-%26-thumbnails/catalogs-and-literature/engine-parts-hd/ep-30jd-06web.pdf) y su [guía de rectificado/pulido](https://www.mahle-aftermarket.com/na/en/support/installation-tips/crank-grinding-and-polishing.jsp) sirven como referencia metodológica sin atribuir categoría de carga ni garantizar `Ra` solo con rectificado (`A` por ejes de `F174/F095`, `C` por `A` y eje de `F163`; carrera `88,00 ± 0,04 mm`).

Para los diez agujeros pasantes de brida (`results/definicion-piezas/requisitos-brida-ciguenal.json`, `registrar_requisitos_brida_ciguenal.py`) se adoptan `Ø10 ± 0,075 mm` (`U = 0,005`), posición `Ø0,20 mm` respecto a `A|B|C` en `Ø119 mm` (`U = 0,020`) y `Ra ≤ 3,2 µm` (`U = 0,3 µm`), desbarbando ambas bocas sin definir rosca ni unión conjugada.

### Requisitos propuestos y pendientes

| Zona | Propuesta fundamentada | Datos necesarios antes de fijar valores |
|---|---|---|
| Forjado recibido | Identidad 42CrMo4, +QT, propiedades por sección, integridad y sobrematerial. La [preforma nominal](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal) fija la modalidad de estudio. | Propiedades acreditadas por sección, plano de entrada y documentación del lote. |
| Apoyos y muñequillas | Criterios de tamaño, redondez, conicidad, excentricidad, fase y textura arriba indicados; definir resto de relaciones entre ejes y orientación de acabado. | Cojinetes, lubricación, cargas, régimen y análisis de fatiga. |
| Inducción | La [ruta](rutas-fabricacion.md#cigüeñal) fija dureza superficial y profundidad residual nominales en pistas de apoyos y muñequillas. | Delimitar extensión y transiciones con acuerdos; no acredita fatiga ni desgaste. |
| Caras, extremos y radios | Posición axial, orientación, ajustes, transiciones y aristas. | Uniones conjugadas, empuje y tensiones locales. |
| Equilibrado y entrega | Estado de equilibrio, zonas/límites de corrección, limpieza de galerías, secado y protección. | Conjunto rotativo, velocidad de referencia, criterio de aceptación, contaminante admisible y conservación. |

#### Cobertura completa de las 176 caras y requisitos extendidos de estudio

La partición exhaustiva de las 176 caras del sólido `Ciguenal.step` (`Cuerpo1`: 1 cono, 82 cilindros, 8 NURBS, 53 planos y 32 toros) frente a `preforma-ciguenal-reservas-axiales.step` (`results/definicion-piezas/cobertura-caras-ciguenal.json#/recuento_por_familia`, `registrar_cobertura_requisitos_ciguenal.py`) cubre `F000–F175` sin solapamientos ni omisiones: **`60` mecanizadas** (`23` `CIG-1`, `20` `CIG-2`, `13` `CIG-3`, `4` `CIG-4`), **`24` interiores** (`CIG-5`) y **`92` conservadas de forja** (`CIG-6`: `17` collares `Ø71 mm`, `11` toros `R = 37,0 mm` y `64` caras de brazos/contrapesos).

En el muestreo sobre `preforma-ciguenal-reservas-axiales.step` (`results/fabricacion/presupuesto-reservas-ciguenal.json#/acuerdos_R1_5_normal_muestreado`), los `17` acuerdos interiores `R1,5` (`R = 33,5 mm` en apoyos y `R = 31,5 mm` en muñequillas) disponen de reserva normal positiva (**`2,5515–4,7361 mm`**, remanente mínimo `1,4515 mm`), mientras que los `17` collares `Ø71 mm` (`R = 35,5 mm`) y sus `11` toros exteriores (`R = 37,0; r = 1,5 mm`) tienen reserva radial nula y se conservan en estado de forja. Sobre los ocho arcos exteriores `Ø160 mm` de contrapesos (`F017/F027/F055/F065` en `−Z` y `F029/F039/F045/F048` en `+Z`) queda autorizada la corrección puntual de equilibrado mediante taladrado radial.

Los criterios extendidos de planificación (`20 °C` y banda de guarda con cuota `U`, no cotas OEM: coaxialidad apoyos intermedios `≤ 0,015 mm`, paralelismo muñequillas `≤ 0,010 mm`, anchuras de hombros `34,00` / `72,00` / `41,00 mm`, `17` acuerdos `R1,50 ± 0,15 mm` con guarda inducción `1,5–2,5 mm`, nariz `F069` `Ø31,984–32,000 mm`, longitud `726,70 ± 0,20 mm`, rincón vivo `F068–F069` `ISO 13715 [0,0; +0,20] mm`, cono `F067` `45,0° ± 0,5°`, brida `Ø152,00 ± 0,05 mm` × `16,70 ± 0,05 mm`, aristas exteriores `[−0,20; 0,0]` / bocas `CIG-5` `[−0,30; −0,05] mm`, equilibrado `≤ 15,0 g·mm/plano` y limpieza `ISO 16232 ≤ 5,0 mg/pieza`, `≤ 1,5 mg` en galerías) se consultan íntegros con sus `U` y métodos en `results/definicion-piezas/requisitos-completos-ciguenal.json`:

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/cobertura-caras-ciguenal.json --pointer /subzonas
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/requisitos-completos-ciguenal.json --pointer /criterios_adicionales
```

## Ficha de tapa de culata

| Característica | Definición del estudio |
| --- | --- |
| Entrega | [Tapa Culata.step](../data/cad/CAD%20-%20Piezas/Tapa%20Culata.step), un sólido. Medición de referencia (`data/fabricacion/tapa-culata-solido-2026-11-07.json`); sus índices solo valen para esa importación |
| Material | EN 1706 AC-46000-D-F, aluminio inyectado a alta presión en estado F. Densidad nominal 2,75 kg/dm³, volumen de entrega 2.029,3344 cm³ y masa nominal aproximada 5,5807 kg |
| Entrada | [Preforma de tapa](../data/cad/estudio/preforma-tapa-culata-estudio.step): 1,5 mm de reserva en las caras mecanizadas (`2.102,6329 cm³`, `5,7822 kg`, arranque `3,486 %`). Medición de preforma (`data/fabricacion/tapa-culata-preforma-2026-11-07.json`), con entrega contenida |
| Mecanizado de junta | Nueve caras coplanarias de unión con culata, con normal (0; sen 8°; cos 8°) y 1,5 mm de sobreespesor retirado |
| Fijaciones | Siete taladros pasantes de entrada Ø7. La profundidad de corte es 12,5 mm (11,5 mm de pieza, 0,5 mm de entrada y 0,5 mm de salida). La longitud acabada es 10,0 mm |
| Superficies conservadas | Diámetros Ø11, Ø160 y Ø180 y restantes paredes conservan la geometría de entrega en bruto HPDC, bajo tolerancias generales de fundición ISO 8062-3. No inferir funciones de bujía, aceite o sensor ni añadir ranuras o roscas |

La ficha Raffmetal de AC-46000 (`data/fabricacion/fuentes/definicion-piezas/tapa-culata-raffmetal-2026-11-07.json`)
respalda la densidad nominal; no identifica esta pieza ni convierte propiedades
informativas en garantías del suministro. El material genérico «Acero» y sus propiedades de importación no son la
especificación del caso. La reserva es decisión geométrica del estudio;
los ejemplos de ISO 8062-3 no asignan automáticamente un grado a esta tapa.
Los [requisitos de aceptación](#cobertura-de-las-143-caras-ligamentos-y-requisitos-completos-de-la-tapa)
son decisiones de estudio para comprobar la estanqueidad con la junta
elastomérica, el paso libre de tornillería y la limpieza antes de liberar la tapa.
Su validación funcional requeriría la especificación industrial de la pieza.
La consulta normativa archivada (`data/fabricacion/fuentes/definicion-piezas/tapa-culata-aenor-2026-11-07.json`)
conserva alcance, designación y límites, sin atribuirle a la norma la elección de pieza.
La pieza de entrega es la que apoya en la culata; la reserva no forma parte
de la interfaz final. La [ruta](rutas-fabricacion.md#tapa-de-culata) contiene
mandrinado y planeado, y el [diseño](diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio)
los contactos y la secuencia de amarre. No se acredita estanqueidad por contacto CAD.

#### Cobertura de las 143 caras, ligamentos y requisitos completos de la tapa

La partición exhaustiva en OpenCASCADE de las 143 caras de `Tapa Culata.step` (`F000–F142`: `115` planos, `28` cilindros; `registrar_cobertura_requisitos_tapa.py`, `results/definicion-piezas/cobertura-caras-tapa.json`) asigna **`16` caras mecanizadas** (`TAP-1`: `9` de junta `46.689,2 mm²`, `N·x = 82,141 mm`; `TAP-2`: `7` taladros `Ø7 → Ø10 H11`, `L = 10,0 mm` acabado / `11,5 mm` bruto) y **`127` conservadas HPDC** (`TAP-3`: `2` bandas datum `A`, `13.888,03 mm²`; `TAP-4`: `73` caras `±X` incl. datum `B`; `TAP-5`: `31` caras `±ym` incl. datum `C`; `TAP-6`: `7` bóvedas `Ø180`/`Ø160` y `14` conductos `Ø11 mm`).

Sobre `TAP-1`, el muestreo BRep 2D (`46.674` puntos a `1 mm`) verifica cobertura del **`98,361 %`** antes de trasladar a `JI2` (distancia máxima `73,062 mm`) y **`100,0 %`** tras `JI2` (`52,456 mm < 57,15 mm`, margen `4,694 mm`). En `TAP-2`, la separación mínima entre ejes es **`45,0 mm`** y los ligamentos mínimos al exterior son **`7,0 mm`** (`F008, F009, F038, F039`) y **`5,0 mm`** (`F010, F040, F041`).

El inventario completo de requisitos bajo regla de banda de guarda (`Ø10 H11` `U=0,005 mm`, localización `Ø0,20 mm` `U=0,020 mm`, planitud `≤ 0,05 mm` `U=0,005 mm`, cota `N·x = 82,141 ± 0,10 mm` `U=0,020 mm`, `Ra ≤ 1,6 / 3,2 µm` `U=0,2/0,3 µm`, aristas `ISO 13715 [−0,20; 0,0] mm` `U=0,050 mm`, limpieza `ISO 16232 ≤ 3,0 mg/tapa` con partículas `< 100 / < 200 µm` y `U=0,3 mg / 10 µm`, y `127` caras HPDC bajo `ISO 8062-3 DCTG 9/10` y `GCTG 3`) se consulta en `results/definicion-piezas/requisitos-completos-tapa.json`:

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/cobertura-caras-tapa.json --pointer /subzonas
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/requisitos-completos-tapa.json --pointer /criterios
```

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
| Profundidad endurecida | [ISO 18203:2026](https://tienda.aenor.com/p/norma-iso-18203-2026-089021) y UNE-EN ISO 18203:2022. Consulta en AENORmás, sin PDF archivado. | Las diferencias entre ediciones y la fecha de consulta se conservan en `data/fabricacion/fuentes/definicion-piezas/fuentes.json#/mapa_normativo/12`. El [tratamiento local](rutas-fabricacion.md#notas-de-soporte-de-proceso-inducción-brida-rectificado-y-superacabado) fija el umbral de estudio. |
| Aristas de forma no definida | UNE-EN ISO 13715:2019 (`ISO 13715:2017`). | Notación de aristas exteriores `[-0,20; 0,0] mm`, bocas `[-0,30; -0,05] mm` y rincón interior vivo `F068–F069` `[0,0; +0,20] mm`. |
| Tolerancias generales GPS | UNE-EN ISO 22081:2023 (`ISO 22081:2021`). | Sustituye a UNE-EN 22768-2:1994. La anulación de esa referencia y de ISO 2768-1:1989 consta en `data/definicion-piezas/resultados/requisitos-completos-ciguenal.json#/normas_verificadas_aenormas/1`. Los grados requieren acotación en plano. |
| Tolerancias de fundición | UNE-EN ISO 8062-3:2023 (`N0072273`). | Marco ya identificado para la tapa. No asigna un grado a `PF-CUL-J` ni gobierna los criterios mecanizados de culata. |
| Tolerancias dimensionales ISO | UNE-EN ISO 286-2:2010. | En la tapa fija `Ø10 H11` del tramo `>6..10 mm`. En la culata, `Ø6,000–6,010` y `Ø31/Ø35` con `+0,020` son límites de estudio, no un ajuste H6 o H7. |
| Limpieza de componentes | ISO 16232:2018. | Marco metodológico de extracción gravimétrica y granulométrica de residuos particulados en automoción (no confundir con UNE-EN 16232 de columpios). |
| Equilibrado de rotores rígidos | ISO 21940-11:2016 + Amd 1:2022. | Marco de referencia para el estudio bifásico de equilibrado; la cota `15,0 g·mm/plano` es hipótesis del estudio, no grado OEM demostrado. |
| Agujeros de centrado | UNE-EN ISO 6411:1998 (`ISO 6411:1982`). | Referencia de representación de centros; la ruta nominal de cigüeñal prescinde de ellos mediante pistas `Ø64,8 mm`. |

[UNE-EN 515:2017](https://tienda.aenor.com/p/norma-une-en-515-2017-n0058580) se refiere a estados de productos forjados de aluminio: no se utiliza como fundamento del estado T5 de la culata moldeada. Ello no demuestra que T5 sea inválido, sino que debe justificarse con la norma de producto y suministro apropiada.

### Correspondencia de la aleación de culata y condición T5

La ficha de Raffmetal, p. 1, identifica EN AC-45500 / AlSi7Cu0,5Mg y remite a EN 1706:2020. Para la pieza moldeada publica Si 6,5–7,5 %, Cu 0,2–0,7 % y Mg 0,20–0,45 %. Su tabla mecánica solo presenta **T6**, en arena y en molde permanente, sobre probetas coladas separadamente. No proporciona propiedades T5 para el suministro elegido; tampoco permite concluir que la norma prohíba un suministro particular en T5.

El [manual de European Aluminium, versión 2011, §4.4, p. 8](https://european-aluminium.eu/wp-content/uploads/2022/11/aam-applications-power-train-4-cylinder-head.pdf) menciona AlSi7MgCu0.5 para culatas, con estado T6 y sin normalización identificada en esa edición. La mención a T4/T5 corresponde a otras aleaciones. La equivalencia de la culata T5 sigue pendiente.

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

La tabla 3 de `EN 1706:2020+A1:2021` (p. 16 impresa; coincide con Raffmetal) fija para **EN AC-45500 T6** en coquilla/baja presión los mínimos **Rm = 320 MPa, Rp0,2 = 240 MPa, A = 4 % y HBW = 100** en probetas coladas separadamente (aceptación sobre pieza según cláusulas 7.3–7.4 y acuerdo de suministro). Adoptarla exigiría aprobar el cambio `T5 → T6` y confirmar estabilidad/sobrematerial ante deformación, manteniendo solubilizado, temple y envejecido en el proveedor (**sin añadir tratamiento general de culata en planta**) y sin modificar CAD, ruta ni masas por esta comparativa. Quedan por resolver las propiedades funcionales y la aceptación de preforma en cualquiera de las dos opciones.

## Consulta CoroPlus y estado de los requisitos

La consulta en [CoroPlus ToolGuide](https://www.sandvik.coromant.com/es-es/tools/coroplus-toolguide) bajo **Estándares de materiales → Nacional → UNE** identificó **F.8232-42CrMo4** (`P2.5.Z.HT`, `311 HB` nominales; [filtro](../data/fabricacion/fuentes/definicion-piezas/toolguide-une-42crmo4-busqueda.png), [selección](../data/fabricacion/fuentes/definicion-piezas/toolguide-une-42crmo4-seleccion.png)), sin filas visibles en aluminio y sin trasladar la dureza de catálogo a requisito contractual ni sustituir `UNE-EN ISO 683-2` (`data/fabricacion/fuentes/definicion-piezas/coroplus-materiales.json`). Las masas se calculan con `m = V × ρ / 10⁹` en [`derivar_definicion_piezas.py`](../scripts/definicion_piezas/derivar_definicion_piezas.py). Siguen abiertos los ajustes conjugados, planos de fundición/forja de proveedor, equivalencia normalizada exacta de culata `T5` y validación estructural/de servicio.

## Fuentes técnicas

- [Sandvik, M5C90](https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/downloads/global/brochures/sv-se/c-1040-203.pdf): caras de culata de aluminio, acabado y rebabas; no especificación dimensional del caso.
- [Sandvik, Crankshaft Excellence](https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/downloads/global/brochures/en-gb/c-2940-152.pdf): geometría y funciones de apoyos y muñequillas; no transferencia de parámetros de mecanizado.
- [Raffmetal, EN AC-45500](https://www.raffmetal.com/wp-content/uploads/sites/4/EN-45500-AlSi7Cu05Mg-1.pdf), p. 1, Physical Properties: densidad aproximada 2,66 kg/dm³. No se adopta como equivalencia metalúrgica exacta.
- [Ovako, 42CrMo4](https://steelnavigator.ovako.com/steel-grades/42crmo4/), Other properties: referencia de densidad típica de 7.800 kg/m³ ya aceptada para la estimación de masa. No hay copia local recuperada; no se utiliza para dar por verificada una especificación de inducción o propiedades del forjado.
- [European Aluminium, Cylinder heads, versión 2011](https://european-aluminium.eu/wp-content/uploads/2022/11/aam-applications-power-train-4-cylinder-head.pdf), §4.4, p. 8: antecedente de denominación y tratamientos; no equivalencia normativa vigente de la aleación/estado del caso.
- [EN 1706:2020+A1:2021, copia alojada por Alu-Block](https://alublock.net/wp-content/uploads/2024/02/msz-en-1706-2020-a1-2022-english-with-hungarian-cover.pdf), §5.3–5.5, §7.1, tabla 3 y §7.3–7.4: designación y condiciones de la alternativa; procedencia y límites en el registro de fuentes.

Las copias descargables y los pasajes abiertos se conservan en el registro de fuentes. Cuando el servidor impidió descargar una copia, el registro declara esa limitación en lugar de presentar un archivo inexistente.
