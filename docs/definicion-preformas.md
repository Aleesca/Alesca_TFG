# Definición geométrica de las preformas

Qué forma trae cada pieza cuando llega del proveedor, qué la generó y qué material retira la planta.
El [diseño de fabricación](diseno-fabricacion-estudio.md) es dueño de las reservas y de la recepción,
y las [rutas](rutas-fabricacion.md), de las operaciones. Las comprobaciones son digitales: no acreditan
la capacidad de un proveedor ni sustituyen el diseño del molde, los machos o la estampa.

## Preformas adoptadas

| Familia | Entrada adoptada | Qué cambia respecto a la anterior |
| --- | --- | --- |
| Culata, PF-CUL-J revisión 2 | [preforma-culata.step](../data/cad/estudio/preforma-culata.step) | Reserva completa en los planos, guías macizas y sin contrasalidas en cámaras y canales |
| Tapa, PF-TAP-01 | [preforma-tapa-culata.step](../data/cad/estudio/preforma-tapa-culata.step) | Pasos cónicos y canales rectos en la reserva |
| Cigüeñal | [preforma-ciguenal.step](../data/cad/estudio/preforma-ciguenal.step) | Brazos con salida de 1° y hombros con 1,5 mm de reserva axial |

El alumno decidió pedir menos descentramiento en los pasos de la tapa y recibir la culata con el conducto
Ø6 ya hecho. En lo demás se ha seguido la [práctica más habitual](#decisiones-y-práctica-habitual).

Las construye y contrasta en Fusion
[`construir_preformas_fusion.py`](../scripts/definicion_piezas/fusion/construir_preformas_fusion.py) y las registra
[`registrar_preformas.py`](../scripts/definicion_piezas/registrar_preformas.py) en
`data/definicion-piezas/resultados/definicion-preformas-fusion.json`: sólido único reimportado, masa,
contraste con la entrega (`#/familias/<familia>/<estado>`), reserva ausente en los planos de culata, y
margen y primera pasada en las bocas de la tapa en el peor caso.

Fuera de las zonas que cambian, cada una coincide con la preforma anterior. Los amarres, el CAM de la tapa
y las coberturas de caras se calcularon sobre los sólidos anteriores y no se han repetido. Los apoyos y
aprietes no caen en zonas modificadas, salvo por las salidas de la nota general.

En las tablas, *origen* distingue **fuente** (referencia citada), **ruta o presupuesto** (decisión ya
vigente en su documento dueño), **CAD** (medida en el STEP) y **supuesto** (hipótesis de este estudio).
Las cotas están en mm y en los ejes de cada STEP.

## Decisiones y práctica habitual

| Decisión | Qué se hace | Fuente |
| --- | --- | --- |
| Guías de la culata | Macizas; se taladran en planta desde el metal base con broca de punta plana, sin fresar antes un asiento | [European Aluminium, p. 9](https://european-aluminium.eu/wp-content/uploads/2022/11/aam-applications-power-train-4-cylinder-head.pdf); broca de 180° para entradas de hasta 45°, [Gühring RT 100 FB](https://guehring.com/de-en/save-one-working-step-when-drilling-on-inclined-surfaces/) |
| Salida en paredes conservadas de culata y tapa | Nota general de plano. La salida añade material y el STEP conserva el nominal | [ISO 8062-3, §5 y §6](https://cdn.standards.iteh.ai/samples/77952/dfc94491c8324e58b3a7890f41a5fab3/ISO-8062-3-2023.pdf); la nota general es lo normal según [NADCA](https://sksdiecasting.com/uploads/NADCA-Product-Standards-for-Die-Casting.pdf) |
| Pasos de la tapa | Núcleo cónico mayor y más centrado; mandrinado en las mismas tres pasadas | Decisión del alumno; salida según BDG/VDD |
| Conducto Ø6 de la culata | Taladrado y cerrado con tapones por el proveedor | Decisión del alumno; tapones expansivos de catálogo, [SFC Koenig, pp. 82–85](https://www.sfckoenig.com/wp-content/uploads/2026/02/4223-SFC-KOENIG-EN-Catalog-HiRes-Feb62026_compressed.pdf) |
| Brazos y contrapesos del cigüeñal | Quedan en piel de forja, con salida, radios y línea de rebaba | [GM, US10821527B2](https://patents.google.com/patent/US10821527B2/en) admite dejarlos sin mecanizar; un forjador de turismos describe los contrapesos «basically no machining» y 1–1,5° de salida ([Evergreen](https://qd-evergreen.com/en/crankshaft-forging/)) |
| Hombros del cigüeñal | 1,5 mm axiales y longitudes acotadas desde el centro | [EN 10243-1, tabla 2 y ejemplo A.3](https://itforging.com/wp-content/uploads/2023/07/BS-EN-10243-1-1999-2006.pdf) |

## Culata

Secciones de control: [secciones-culata.png](../data/cad/anejo_figuras/preformas/secciones-culata.png), en
X = −205,919 (apoyos y ramas de aceite), X = −262,919 (cámara y guías), Y = 91 (resaltes y planos) e
Y = 73,445 (conducto longitudinal).

### Estados

1. **Al salir de la coquilla.** Supuesto: apertura según Z, partición exterior en el escalón entre el ala
   inferior y los costados (z = 5), correderas laterales según ±Y para las bocas
   de gases y machos de arena para conductos de gases y camisa. La camisa y las cavidades abren por el
   plano inferior, por donde sale la arena. Las mazarotas se suponen sobre los cierres superiores, que
   después se mecanizan. Los machos metálicos fijos piden al menos 2° de salida
   ([BDG, tabla 8](https://www.guss.de/fileadmin/user_upload/richtlinien/sand-_und_kokillenguss_aus_aluminium.pdf)).
   El STEP no dibuja salidas en las paredes conservadas: van en la nota general.
2. **Al recibirla.** El proveedor ha retirado los machos, serrado las mazarotas, desbarbado y aplicado T5.
   Que una fundición entregue la culata con algún premecanizado es práctica publicada
   ([Umweltbundesamt, REP-0389, §4.3](https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0389.pdf)).
   La reserva de 3 mm debe absorber también el resto de mazarota.
3. **Al entregarla.** CUL-E-02, sin CUL-5 ni CUL-6 mecanizados en planta.

### Relación por zonas

| Zona y función | Entrada → entrega | Referencia | Cómo se forma y quién | Operación | Origen |
| --- | --- | --- | --- | --- | --- |
| Plano inferior, unión al bloque | z = −3 → 0 | Cierres en bruto y laterales | Coquilla, proveedor | `CUL-01.1` | Presupuesto |
| Doce caras de cierre superior | z = 83,559 → 80,559 | A, plano inferior | Coquilla y corte de mazarota, proveedor | `CUL-01.2` | Presupuesto |
| Pads de junta y discos B laterales | \|Y\| = 92 → 90 | A y tope longitudinal | Corredera, proveedor | `CUL-01.3` | Ruta |
| Catorce apoyos parciales de distribución | Ø9 → Ø11 | A y B | Coquilla, proveedor | `CUL-01.4` | Presupuesto |
| Ocho pasos de guía | Macizo → Ø6 | Cierres y lateral terminados | Broca de punta plana y escariador, planta | `CUL-01.5G` | Fuente y ruta |
| Ocho cajas de asiento | Ø30/34 → Ø31/35 | Eje de su guía | Macho del conducto, proveedor | `CUL-01.5C` | Presupuesto |
| Cámaras | Forma final; boca R44 en z = 0 | A | Coquilla, proveedor | Ninguna | CAD |
| Conductos de gases Ø30 y Ø34 | Forma final | Perfil ±0,50 | Macho de arena, proveedor | Limpieza y control | Supuesto |
| Camisa y cavidades | Forma final | Perfil ±0,50 | Macho de arena, evacuado por el plano inferior | Limpieza y control | CAD y supuesto |
| `CUL-5` y `CUL-6` | Forma final | Según el grupo | Proveedor; ver los apartados siguientes | Limpieza y control | Decisión |

### `CUL-5` por continuidad

Las 43 paredes no son 43 agujeros. Siete son los acuerdos exteriores R6 bajo las orejetas superiores. Al
seguir ejes, bocas y fondos, las otras 36 forman estos grupos. Los usos entre
paréntesis son lecturas compatibles con la forma, no funciones acreditadas.

| Grupo | Geometría | Cómo puede llegar |
| --- | --- | --- |
| Diez pasos verticales Ø10 en el ala inferior (fijación al bloque) | Y = ±108; longitud 8 en recepción y 5 en entrega; abiertos a ambos lados | Con macho metálico o taladrados por el proveedor |
| Siete pasos Ø10 en orejetas superiores (fijación de la tapa) | Longitud 7 en recepción y 4 en entrega; abiertos a ambos lados | Igual |
| Seis pozos Ø13 | X = −205,9, −319,9 y −433,9; Y = ±57; abren en z = 0 y mueren en el conducto Ø12 | Mismo macho que la cavidad interior: son sus ramas |
| Conductos longitudinales Ø12 y transversales Ø10 | z = 54; longitudinales en Y = ±60 | Macho de arena; Ø10 está en el límite inferior de la referencia BDG para arena (10–15 mm) |
| Salida frontal Ø12 × 44 | Y = 0, z = 54; abre en X = −44,52 y comunica con la cavidad interior | Mismo macho; sirve de apoyo y salida de arena |
| Cuatro ciegos laterales Ø5 × 10 | X = −527,9; z = 14,5 y 45,5 | Taladrados por el proveedor, lisos. No hay dato de rosca |

### Conducto longitudinal Ø6 (`CUL-6`)

El eje está en Y = 73,445, z = 72,559, entre X = −587,92 y −48,52. Los extremos son ciegos, con unos 4 mm
de pared; junto al primer ramal, en −X, quedan 2,55 mm. Lo alimenta un ramal vertical Ø6 desde z = 0 en X = −319,919. Siete ramales Ø4 lo unen con los
apoyos de distribución, donde salen catorce orificios Ø1,5. La forma es compatible con el engrase de los
árboles, pero ningún documento del caso acredita la función y **sigue abierta**.

No puede llegar solo de fundición:

- Un macho metálico de Ø6 admite entre 6 y 8 diámetros de longitud (BDG, tabla 8) y este tramo ronda 90.
  Con los dos extremos cerrados tampoco podría extraerse.
- Un macho de arena de Ø6 queda por debajo de los 10–15 mm de la misma tabla. Se han patentado machos
  de menos de 10 mm y unos 500 mm de longitud
  ([Nemak, EP 3827911 A1](https://patents.google.com/patent/EP3827911A1/en)), pero solo se apoyaría en
  ramales de Ø4 y Ø6, y la arena tendría que salir por ellos.
- El tramo recto sí se puede taladrar: hay broca de catálogo para un conducto principal de aceite de Ø6,95 perforado
  desde ambos lados
  ([Gühring RT 100 T ALU](https://guehring.com/wp-content/uploads/2018/dokumente/Bohren/RT-100-T-ALU_ExclusiveLine.pdf)).
  Aquí serían unos 270 mm por lado. Habría que atravesar las dos paredes extremas y cerrar las bocas con
  tapones, que con 3,5–4 mm de pared tienen poco asiento.
- Los siete ramales Ø4 mueren dentro de la galería. Taladrarlos desde el costado +Y abriría siete bocas
  más, cada una con su tapón. En tres de ellos la broca encuentra antes un resalte o la pared del extremo:
  X = −586,87, −319,92 y −50,04.
- El ramal vertical Ø6 se alcanza desde z = 0, y los catorce Ø1,5, desde los canales de distribución.

**Decisión:** el proveedor lo entrega hecho, limpio y cerrado. La
[especificación de suministro](diseno-fabricacion-estudio.md#suministro-nominal-y-recepción)
(`suministro-preformas.json#/culata/conducto_aceite_D6`) pide taladrar desde ambos extremos, tapones
metálicos expansivos y evidencia de paso, limpieza y estanqueidad en cada pieza. La planta conserva
limpieza y control.

Quedan sin demostrar los accesos, los tres ramales obstruidos y el asiento del tapón en −X: SFC Koenig
pide para Ø6 un cuerpo de unos 8,5 mm y ahí solo hay 2,55 mm hasta el primer ramal. Resolverlo exige
consultar a un fabricante, que es un [límite declarado del trabajo](distribucion-planta.md#límites-fuera-del-alcance-digital-y-sin-consulta-externa).
El estudio supone que la culata llega con el conducto hecho y conserva el trazado de la entrega.

### Qué cambia en la culata

| Zona | Defecto del sólido anterior | Cambio |
| --- | --- | --- |
| Plano inferior, \|Y\| = 90…92 | Dos ranuras de 2 × 3 mm a lo largo de toda la cara, resto de la revisión lateral: no hay material que planear | Reserva de 3 mm continua |
| Siete islas centrales y tres resaltes de cierre; seis muescas de 25 × 2 mm en los dos cierres exteriores | Coinciden con la entrega en z = 80,559 pese a declararse mecanizados con 3 mm | Reserva de 3 mm |
| Esquinas R6, \|Y\| = 92…98, z = 70,6…76,6 | Cuatro restos de material que ninguna operación retira | Se llevan a la forma de entrega |
| Canales de distribución | La pared Ø9 continúa por encima de su eje y se cierra: contrasalida | Paredes rectas en la reserva: quita la contrasalida, no añade salida |
| Boca de cámaras, z = −3…0 | El toroide se cierra hacia la boca: contrasalida | Pared recta R44 |
| Pasos de guía | Ø3 no llega a los 4–5 mm mínimos de un macho metálico (BDG, tabla 8) | Macizos. La broca entra por la pared inclinada del conducto de gases, a 38,5° como máximo entre la normal y el eje, dentro de los 45° de una broca de punta plana |

**Límite que permanece.** En el borde interior de los dos cierres exteriores (\|Y\| = 61,56…64,56) la pared
colada sube a 45° y la reserva vertical cae hasta cero en la arista. Ahí no se garantizan los 2,40 mm de
recepción: una variación del perfil colado desplaza la arista o la deja sin sanear. No se exige
acabado en esa franja, ajena a las huellas de apoyo. Si resultara ser de sellado, habría que elevar la
pared en vertical.

**Primer amarre.** En `CUL-01.1` los apoyos tocan los cierres exteriores y las bridas, la cara inferior de
las orejetas (z = 76,559). La nueva preforma no mueve ninguna de las dos.

## Tapa de culata

Sección de control: [secciones-tapa.png](../data/cad/anejo_figuras/preformas/secciones-tapa.png), en
X = −83,525, por dos pasos y los dos canales. La cota *s* se mide sobre la normal de la junta, inclinada 8°
respecto a Z: junta bruta en 80,641, junta acabada en 82,141 y cara de apoyo de la brida en 92,141.

### Estados

1. **Al salir del molde.** La partición se supone en el contorno de la junta bruta, con extracción según
   *s*. La contracción aprieta el metal sobre los núcleos y retiene la pieza en el lado del expulsor
   ([NADCA, §4A](https://industry.plantautomation-technology.com/suppliers/a-b-die-casting-company/catalog/1780046535-Section-04a-Tolerancing.pdf)).
2. **Al recibirla.** El proveedor ha recortado canal, rebosaderos y rebaba en matriz. Tras un recorte
   comercial puede quedar hasta 1,59 mm en entradas de más de 3 mm de grueso, 0,38 mm en la partición y
   0,25 mm en agujeros
   ([NADCA 2015, p. 6-7](https://sksdiecasting.com/uploads/NADCA-Product-Standards-for-Die-Casting.pdf)).
   La entrada debe quedar en un borde largo de la brida, lejos de X = −60, donde actúan el apoyo C y su
   empujador, y fuera de los extremos, donde actúan B1, B2 y los suyos.
3. **Al entregarla.** Junta planeada y siete pasos Ø10 H11.

### Relación por zonas

| Zona y función | Entrada → entrega | Referencia | Cómo se forma y quién | Operación | Origen |
| --- | --- | --- | --- | --- | --- |
| Nueve caras de junta | s = 80,641 → 82,141 | A1–A3 en la cara de brida | Molde y recorte, proveedor | `TAP-01`, planeado | Presupuesto |
| Siete pasos de fijación | Cónico, Ø8 en junta y Ø7,4 en brida → Ø10 | A, B y C | Pasador del molde, proveedor | `TAP-01`, tres pasadas de mandrinado | Fuente (salida) y presupuesto |
| Catorce medios canales Ø11 | Forma final; paredes rectas en la reserva | Junta acabada | Molde, proveedor | Al planear aparece la boca | CAD |
| Cara de apoyo de la brida, s = 92,141 | Forma final | Datum A bruto | Molde, proveedor | Ninguna | Ruta |
| Bóveda, nervios y orejetas | Forma final | Perfil de fundición | Molde, proveedor | Ninguna | CAD |

### Pasos y junta

El pasador necesita 1,5° de salida
([BDG/VDD, en Wackermann, §7.4](https://static1.squarespace.com/static/67b1f4f37c40117de62588d7/t/6b0982b8f1303b6cfea49c45/1795785400934/Wackermann_Leitfaden_Aluminium-Kokillenguss_und_Druckguss.pdf)),
abriendo hacia la junta. Las dos bocas fijan el tamaño por motivos opuestos
(`#/familias/tapa/prenucleo_conico`):

- **Junta, Ø8.** Es donde menos material queda. Cubre las partidas de `tapa_taladros_radial`. En el
  nominal la primera pasada apenas toca esa boca; la segunda la limpia.
- **Brida, Ø7,4.** Es donde más se corta. Con un núcleo de ±0,10 mm en radio, 0,20 mm de descentramiento y
  0,20 mm de localización, la primera pasada no rebasa los 0,80 mm de la
  [plaquita de la ruta](rutas-fabricacion.md#tapa-de-culata) ni en el peor caso.

Reducir solo el descentramiento no bastaba: con el Ø7 anterior quedaban 0,30 mm para núcleo,
descentramiento y localización, y esta última ya consume 0,20. Por eso el núcleo también crece.

El descentramiento de 0,20 mm es más estricto que lo ordinario. La tabla P-4A-1 de
[NADCA](https://sksdiecasting.com/uploads/NADCA-Product-Standards-for-Die-Casting.pdf) da para la clase de
precisión ±0,05 mm hasta 25 mm y 0,025 mm más por cada pulgada, dentro de la misma mitad del molde. Los
pasos de los extremos quedan lejos del datum C y superan ese valor si se acota desde él. Es una condición
especial de compra que el estudio supone cumplida; no se ha contrastado con ningún fabricante, por el
[límite declarado](distribucion-planta.md#límites-fuera-del-alcance-digital-y-sin-consulta-externa).

Las paredes conservadas llevan la salida de la nota general (1,5°), que añade material. Se ha repetido el
equilibrio de precarga y corte inclinando las normales de B, C y sus empujadores ±1,5° en
[`calcular_mecanica_tapa.py`](../scripts/fabricacion/amarres/calcular_mecanica_tapa.py)
(`mecanica-tapa.json#/equilibrio_base_auditado/salida_caras_conservadas_1_5_deg`): los seis apoyos
conservan reacción positiva en precarga (`JA`, `JI1` y `JI2`) y en mandrinado con corte en ambos sentidos de
inclinación; en planeado sin rozamiento (`μ = 0`), `B1`/`B2` despegan de forma equivalente a las caras
rectas y el cierre sigue dependiendo de la fricción de Coulomb.

## Cigüeñal

Secciones de control: [secciones-ciguenal.png](../data/cad/anejo_figuras/preformas/secciones-ciguenal.png), en
Y = 0 (partición, apoyos, muñequillas y extremos) y Z = −30 (salida de los brazos).

### Estados

1. **Al salir de la estampa.** Partición en Y = 0, el plano que contiene los ejes de apoyos y
   muñequillas, con apertura según ±Y. Es plano y simétrico, como recomienda la
   [guía de estampas de cigüeñal](https://www.dropforging.net/design-guide-of-forged-crankshaft.html).
   La rebaba rodea la silueta de brazos, contrapesos, collares y muñones.
2. **Al recibirlo.** El forjador ha recortado, enderezado, aplicado +QT, limpiado e inspeccionado. En una
   forja de 20–50 kg con partición recta, EN 10243-1 grado E admite 0,8 mm de desajuste entre estampas y
   1,0 mm de rebaba residual
   ([tabla 2](https://itforging.com/wp-content/uploads/2023/07/BS-EN-10243-1-1999-2006.pdf)).
   En las superficies conservadas esa línea queda en la pieza.
3. **Al entregarlo.** Referencia CAD con la concesión CIG-5. El STEP original dibuja otro trazado de
   galerías, así que ni su diferencia con el bruto ni la sección Y = 0 reproducen el corte aprobado. El balance de las
   cuatro rectas está en `concesion-galerias-ciguenal-fusion.json#/option_c_totals`, en
   `data/definicion-piezas/resultados/`.

### Relación por zonas

| Zona y función | Entrada → entrega | Reserva | Cómo se forma y quién | Operación | Origen |
| --- | --- | --- | --- | --- | --- |
| Cinco apoyos | Ø69 → Ø64 | 2,5 radial | Estampa, forjador | `OP-20` a `OP-50`, `OP-90` | Presupuesto |
| Cuatro muñequillas | Ø65 → Ø60 | 2,5 radial | Estampa, forjador | `OP-30` a `OP-50`, `OP-90` | Presupuesto |
| Hombros y anillos de brida | 1,5 por cara | Axial | Estampa, forjador | `OP-30` a `OP-50`, `OP-90` | Fuente y presupuesto |
| Brida | Ø156 → Ø152; X = −659,7 → −656,7 | 2 radial, 3 axial | Estampa, forjador | `OP-50`, `OP-100` | Presupuesto |
| Nariz | Ø36 → Ø32; X = 73 → 70 | 2 radial, 3 axial | Estampa, forjador | `OP-50`, `OP-100` | Presupuesto |
| Cono F067 | Paralelo al perfil | 1,414 normal | Estampa, forjador | `OP-50`, `OP-100` | Presupuesto |
| Hombro F068 | 1,5 por fuera de la entrega | 1,5 axial | Estampa, forjador | `OP-50`, `OP-100` | Presupuesto |
| Diecisiete acuerdos R1,5 mecanizados | Según perfil | Normal, medida en el presupuesto | Estampa, forjador | `OP-30` a `OP-50` | Presupuesto |
| Brazos y contrapesos | Forma final, con salida de 1° | Ninguna | Piel de forja, forjador | Ninguna; `OP-130` taladra solo arcos Ø160 | Fuente |
| Collares Ø71 | Forma final en diámetro | Ninguna radial | Piel de forja, forjador | Ninguna | CAD |
| Cuatro galerías | Macizo → Ø5 recto | Todo | Broca, planta | `OP-60` | Ruta, CIG-5 |
| Diez agujeros de brida | Macizo → cota final | Todo | Broca, planta | `OP-110` | Ruta |

### Qué cambia en el cigüeñal

- **Salida de los brazos.** Las dieciséis caras engrosan 1° hacia la partición. El máximo está en Y = 0 y se
  anula en el borde, así que solo añade material y es simétrico. Con 1°, el collar Ø71 aún sobresale del
  brazo en el nominal y la herramienta de muñequillas y apoyos no toca la piel de forja; con 3° quedaría
  enterrado. La tolerancia de la forja puede consumir ese resalte: la recepción debe comprobarlo.
  Ese ángulo exige expulsor
  ([DIN 7523, en Massivumformung, p. 15](https://www.massivumformung.de/fileadmin/user_upload/6_Presse_und_Medien/Veroeffentlichungen/Extra-Info/00000125.pdf)).
- **Concesión de la entrega.** La pieza terminada conserva esas cuñas, los radios de forja y la línea de
  rebaba, que [Ciguenal.step](../data/cad/Ciguenal.step) no dibuja. El desequilibrio que deje la forja se
  corrige en [`OP-130`](#equilibrado-en-op-130), después de [centrar por masas](#centrado-por-masas-en-op-15).
- **Hombros.** El grado E admite hasta 1,1 mm menos en longitudes de 250 a 400 mm. Por eso las cotas parten
  del centro, X = −355, como en el ejemplo del cigüeñal de la norma. Sumadas las demás partidas del
  presupuesto, 1,5 mm las cubre con poco margen. El tiempo añadido en `OP-30` está en la ruta.
- **Radios.** Los de estampa no se dibujan. Los que lindan con superficies mecanizadas los crea la
  herramienta; los conservados son los del forjador, dentro de la nota general.
- **Variación radial.** Los ±0,30 mm siguen siendo más estrictos que el grado E; la reserva de 2,5 mm deja
  más margen.

El portabrocas Ø16 × 60 mm de `OP-60` no toca la nueva preforma en ninguna de las cuatro galerías, con 8 y
10 mm de vuelo. Se comprobó en Fusion con el mismo criterio que
[`CIG-5`](definicion-tecnica-piezas.md#concesión-geométrica-aprobada-para-fabricación-cig-5).

`OP-20` tornea entre puntos sobre el [eje de masas](#centrado-por-masas-en-op-15). Solo si `OP-15` está parada
cierra sobre los apoyos brutos exteriores (X = −602 y −110)
([secuencia](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal)). `OP-15` también los usa para girar la forja. La línea de
rebaba cruza esos dos apoyos y el forjador la repasa a ras. El desajuste entre estampas descentra ese
agarre, pero no los puntos, que siguen el eje de masas.

### Equilibrado en `OP-130`

Se ha comprobado si los taladros de los contrapesos pueden corregir el desequilibrio que deja la forja.
[`medir_equilibrado_ciguenal_fusion.py`](../scripts/definicion_piezas/fusion/medir_equilibrado_ciguenal_fusion.py)
mide la pieza terminada en Fusion y
[`calcular_equilibrado_ciguenal.py`](../scripts/fabricacion/calcular_equilibrado_ciguenal.py) contrasta en dos
planos los desequilibrios posibles con los corregibles
(`data/fabricacion/resultados/equilibrado-ciguenal.json`).

**Supuestos.** Taladros Ø8, el único diámetro del intervalo Ø8–12 que respeta los 3 mm de pared lateral, y
hasta cinco por contrapeso, a 0°, ±15° y ±30°. Cada brazo puede desviarse del eje mecanizado en cualquier
dirección. La forma varía entre brazos lo que admite el grado E, con los signos más desfavorables.

**Qué cubre la corrección:**

- **Pieza nominal.** Las cuñas de salida y los radios casi no la desequilibran.
- **Descentrado de 0,50 mm (localización más variación radial de entrada).** Es lo que podía darse al amarrar en los
  apoyos brutos. No se corrige si va perpendicular a los contrapesos, porque ahí solo ayuda la parte oblicua de los
  taladros.
- **Con centrado por masas (0,07 mm residuales).** Se corrige en cualquier dirección, también con la variación de
  forma del grado E, y los taladros del descentrado caben en los 42 s de `OP-130` (`#/casos`).

**Contraste con la industria.** El orden de magnitud y el problema coinciden con lo publicado:

- En una línea de cuatro cilindros con centrado geométrico, el desequilibrio inicial rondaba 1.000–1.150 g·mm en
  algunas cavidades de estampa. Hacían falta casi 10 taladros por pieza y 38 de 200 no se corregían en dos pasadas; al
  ajustar la forja bajaron a unos 6 ([汽车制造业, 2016](https://auto.jgvogel.cn/c699411.shtml)).
- La patente [US 4,446,732](https://patents.google.com/patent/US4446732A/en) describe que, si se mecaniza la forja sin
  buscar antes su eje de masas, gran parte de los cigüeñales terminados ya no se puede compensar.

### Centrado por masas en `OP-15`

**Decisión del alumno:** la forja se centra por masas antes de `OP-20`. Así se ataca la causa sin cambiar la
preforma, `OP-130` ni las operaciones a partir de `OP-30`.

1. **`OP-15`.** Una centradora mide el desequilibrio de la forja y taladra un punto en cada extremo sobre su eje
   de inercia. Sirve de comparador la
   [Schenck 400 TBTZ](https://www.schenck-rotec.com.au/products/product-catalog/product-details/en-400-sbrz-600-sbrz-400-mbrz.html)
   (en la ficha conjunta de la serie `400/600 SBRZ` y `400 TBTZ/MBRZ`, es la `400 TBTZ` la que corresponde a
   forjas de 7–50 kg, 360–790 mm y apoyos de 45–80 mm, con ciclo de 25–32 s sin carga ni descarga, envolvente
   de 3,9 × 4,0 × 2,0 m y 20 kVA; la `600 SBRZ` es para 40–200 kg y 70–130 mm de apoyo). Con carga y descarga
   asistida (26 s) y preparación amortizada, basta una máquina en el takt.
2. **`OP-20`.** El mismo torno (`Haas ST-30L`), que trae contrapunto hidráulico `MT4` de serie (`1.588 mm` entre
   cara de husillo y contrapunto, volteo sobre carro `527 mm`, `227 kg` entre puntos), tornea entre puntos las
   pistas de X = −602 y −110. El par lo da un plato de mordazas compensadoras sobre la brida, que no desplaza
   el eje ([SMW-Autoblok CSC-260, catálogo julio 2024, p. 244](https://www.smwautoblok.com/wp-content/uploads/catalogs/turning/products/pdf/CSC_Turning2024_SMWAutoblok.pdf):
   Ø260 mm, longitud 281 mm hasta inserto sin punta, amarre máx. Ø175 mm, 70 kg sin mordazas). La longitud axial
   total (~1.214 mm con adaptador, forja de 732,7 mm y punto `MT4`) y el volteo caben holgadamente; como el
   `CSC-260` lleva montaje `A8` y el `Haas ST-30L` lleva nariz `A2-6`, requiere placa adaptadora `A2-6 → A2-8`
   (o escalar a un torno `A2-8` como `ST-35L`) y confirmar interfaz de tirante y cargador con fabricante.
   Después amarra en esas dos pistas y tornea la de X = −355.
3. **`OP-30` en adelante.** Sin cambios: las tres pistas transmiten el nuevo eje.

- **Punto de centrado.** Forma A con piloto Ø4, cono Ø8,5 y 7,4 mm de profundidad, el tamaño que una
  [tabla de taller](https://ww3.cad.de/foren/ubb/uploads/irgendwas/Zentrierbohrungen.pdf) da para ejes de 22 a 40 mm.
  La DIN 332-7, que lo elige por el peso de la pieza, no se ha podido consultar.
- **Concesión de la entrega.** Al refrentar los 3 mm de cada extremo queda parte del punto en la pieza terminada.
  Se admite: es concéntrico y no la desequilibra. La
  [ISO 6411](https://cdn.standards.iteh.ai/samples/12753/e745a5ac764443c99c55fd64f9b9710b/ISO-6411-1982.pdf) prevé que el
  plano pueda aceptarlo.
- **Sobrematerial.** El eje de masas no coincide con el geométrico. Su desvío por la variación de forma cabe en el
  remanente radial (`#/variacion_de_forma_grado_E`).
- **Si `OP-15` se para.** `OP-20` vuelve al amarre sobre apoyos brutos. La línea sigue, pero `OP-130` puede
  rechazar piezas, porque reaparece el caso de los 0,50 mm. Por eso no se añade una centradora de reserva.

## Qué queda pendiente

- **Cálculos aguas abajo (repetidos).** Se han regenerado con [`regenerar.py`](../scripts/infra/regenerar.py)
  las reservas, el suministro, las rutas, el encaje `U-45-COM`/`I-45-COM` (`OP-15` en `6,9 × 8,0 m`), la
  plantilla (subiendo `CIG_OP20_60_110` a `5` y `CIG_OP30_50` a `2` operarios/turno para sostener la
  admisión con `OP-15` y los `+8 s` de `OP-30` sin añadir máquinas), las campañas de simulación, la
  intralogística y los costes. El CAPEX Nivel 3 de `OP-15` se valora en el Bloque 4.2b con el comparable
  `SM-002(A)` (folleto OPV Guilin Fuda 2014, `3,50 M CNY` convertidos a EUR de 2014 y actualizados por
  inflación HICP de la zona euro a 2026), sujeto a oferta de fabricante.
- **Útiles de `OP-20`.** Comprobado el encaje axial, de volteo y de peso entre puntos del `CSC-260` en el
  `Haas ST-30L`; queda pendiente de confirmación industrial la placa adaptadora `A2-6 → A2-8`, el tirante del
  cilindro y la interferencia con el pórtico de carga.

El conducto Ø6, el descentramiento de los pasos de la tapa y la capacidad de forja no son tareas pendientes. Solo
los cerraría un fabricante, y la consulta externa es un [límite declarado](distribucion-planta.md#límites-fuera-del-alcance-digital-y-sin-consulta-externa).

Para el [plan de almacenes, preformas y mecanizado](../plans/intenciones-almacenes-preformas-mecanizado.md),
el visor puede tomar los tres sólidos adoptados como forma de entrada.
