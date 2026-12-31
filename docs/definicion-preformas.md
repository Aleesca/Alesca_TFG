# Definición geométrica de las preformas

Qué forma trae cada pieza cuando llega del proveedor, qué la generó y qué material retira la planta.
El [diseño de fabricación](diseno-fabricacion-estudio.md) es dueño de las reservas y de la recepción,
y las [rutas](rutas-fabricacion.md), de las operaciones. Las comprobaciones son digitales: no acreditan
la capacidad de un proveedor ni sustituyen el diseño del molde, los machos o la estampa.

## Conclusión por familia

| Familia | ¿Se sostiene el STEP vigente? | Revisión propuesta |
| --- | --- | --- |
| Culata, [PF-CUL-J](../data/cad/estudio/preforma-culata-juntas.step) | Contiene la entrega, pero deja planos que se mecanizan sin reserva y rasgos que no salen de fundición | Parcial: no resuelve las salidas de las paredes conservadas. [preforma-culata-reservas-propuesta.step](../data/cad/estudio/preforma-culata-reservas-propuesta.step) |
| Tapa, [entrada vigente](../data/cad/estudio/preforma-tapa-culata-estudio.step) | Reservas suficientes. Los siete pasos cilíndricos no tienen salida y los canales forman contrasalida | Parcial: igual que en culata. [preforma-tapa-culata-salidas-propuesta.step](../data/cad/estudio/preforma-tapa-culata-salidas-propuesta.step) |
| Cigüeñal, [forjado vigente](../data/cad/estudio/preforma-ciguenal-reservas-axiales.step) | Reservas nominales correctas. Los brazos, sin salida ni radios de forja, no salen de una estampa | Ninguna todavía: depende de la [decisión sobre la piel de forja](#decisiones-abiertas) |

Los STEP vigentes siguen siendo la referencia de cálculos, útiles y ruta. Las propuestas no los
sustituyen hasta que se adopten.

Las construye y contrasta en Fusion
[`proponer_preformas_fusion.py`](../scripts/definicion_piezas/fusion/proponer_preformas_fusion.py) y las registra
[`registrar_preformas.py`](../scripts/definicion_piezas/registrar_preformas.py) en
`data/definicion-piezas/resultados/definicion-preformas-fusion.json`: sólido único reimportado, contraste
en ambos sentidos (`#/familias/<familia>/<estado>`), reserva ausente en los planos de culata, y margen y
primera pasada en las bocas de la tapa en el peor caso. Fuera de las zonas que cambian, las propuestas
coinciden con el sólido vigente y conservan sus comprobaciones: juntas laterales y discos B
(`data/fabricacion/interfaces-laterales-culata.json`), cajas, distribución y
[recepción](diseno-fabricacion-estudio.md#geometría-y-variaciones).

En las tablas, *origen* distingue **fuente** (referencia citada), **ruta o presupuesto** (decisión ya
vigente en su documento dueño), **CAD** (medida en el STEP) y **supuesto** (hipótesis de este estudio).
Las cotas están en mm y en los ejes de cada STEP.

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
   El STEP no dibuja salidas en paredes conservadas: es una [decisión abierta](#decisiones-abiertas).
2. **Al recibirla.** El proveedor ha retirado los machos, serrado las mazarotas, desbarbado y aplicado T5.
   Que una fundición entregue la culata con algún premecanizado es práctica publicada
   ([Umweltbundesamt, REP-0389, §4.3](https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0389.pdf)).
   La reserva de 3 mm debe absorber también el resto de mazarota.
3. **Al entregarla.** CUL-E-02, sin CUL-5 ni CUL-6 mecanizados en planta.

### Relación por zonas

| Zona y función | Entrada → entrega | Referencia | Cómo se forma y quién | Operación | Origen |
| --- | --- | --- | --- | --- | --- |
| Plano inferior, unión al bloque | z = −3 → 0 | Cierres en bruto y laterales | Coquilla, proveedor | `CUL-01.1` | Presupuesto |
| Doce caras de cierre superior | z = 83,559 → 80,559 | A, plano inferior | Coquilla y corte de mazarota, proveedor | `CUL-01.2` | Presupuesto; revisión propuesta en diez |
| Pads de junta y discos B laterales | \|Y\| = 92 → 90 | A y tope longitudinal | Corredera, proveedor | `CUL-01.3` | Ruta |
| Catorce apoyos parciales de distribución | Ø9 → Ø11 | A y B | Coquilla, proveedor | `CUL-01.4` | Presupuesto; boca recta propuesta |
| Ocho pasos de guía | Ø3 → Ø6 vigente; macizo → Ø6 propuesto | Cierres y lateral terminados | Broca y escariador, planta | `CUL-01.5G`, por revisar | Fuente (diámetro mínimo) y ruta |
| Ocho cajas de asiento | Ø30/34 → Ø31/35 | Eje de su guía | Macho del conducto, proveedor | `CUL-01.5C` | Presupuesto |
| Cámaras | Forma final; boca R44 en z = 0 | A | Coquilla, proveedor | Ninguna | CAD; boca recta propuesta |
| Conductos de gases Ø30 y Ø34 | Forma final | Perfil ±0,50 | Macho de arena, proveedor | Limpieza y control | Supuesto |
| Camisa y cavidades | Forma final | Perfil ±0,50 | Macho de arena, evacuado por el plano inferior | Limpieza y control | CAD y supuesto |
| `CUL-5` y `CUL-6` | Forma final | Según el grupo | Ver los apartados siguientes | Limpieza y control | Pendiente de decisión |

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
| Cuatro ciegos laterales Ø5 × 10 | X = −527,9; z = 14,5 y 45,5 | Taladrados por el proveedor o en `CUL-01.3`. No hay dato de rosca |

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

**Hipótesis de trabajo:** el proveedor entrega el conducto y sus ramales ya hechos y cerrados. Así el STEP
se conserva en esa zona y la planta mantiene limpieza y control. No se da por viable: faltan los accesos,
los tapones con su asiento y una solución para los tres ramales obstruidos. Si no la hay, habría que
cambiar el trazado en la entrega.

### Qué cambia la revisión propuesta

| Zona | Defecto del sólido vigente | Cambio |
| --- | --- | --- |
| Plano inferior, \|Y\| = 90…92 | Dos ranuras de 2 × 3 mm a lo largo de toda la cara, resto de la revisión lateral: no hay material que planear | Reserva de 3 mm continua |
| Siete islas centrales y tres resaltes de cierre; seis muescas de 25 × 2 mm en los dos cierres exteriores | Coinciden con la entrega en z = 80,559 pese a declararse mecanizados con 3 mm | Reserva de 3 mm |
| Esquinas R6, \|Y\| = 92…98, z = 70,6…76,6 | Cuatro restos de material que ninguna operación retira | Se llevan a la forma de entrega |
| Canales de distribución | La pared Ø9 continúa por encima de su eje y se cierra: contrasalida | Paredes rectas en la reserva: quita la contrasalida, no añade salida |
| Boca de cámaras, z = −3…0 | El toroide se cierra hacia la boca: contrasalida | Pared recta R44 |
| Pasos de guía | Ø3 no llega a los 4–5 mm mínimos de un macho metálico (BDG, tabla 8) | Macizos. La broca entraría en material lleno por la pared curva e inclinada del conducto de gases: antes hay que hacer un asiento plano o un punteado, que `CUL-01.5G` no incluye |

**Límite que permanece.** En el borde interior de los dos cierres exteriores (\|Y\| = 61,56…64,56) la pared
colada sube a 45° y la reserva vertical cae hasta cero en la arista. Ahí no se garantizan los 2,40 mm de
recepción: una variación del perfil colado desplaza la arista o la deja sin sanear. Se propone no exigir
acabado en esa franja, ajena a las huellas de apoyo. Si resultara ser de sellado, habría que elevar la
pared en vertical.

**Primer amarre.** En `CUL-01.1` los apoyos tocan los cierres exteriores y las bridas, la cara inferior de
las orejetas (z = 76,559). La propuesta no mueve ninguna de las dos.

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
| Siete pasos de fijación | Ø7 cilíndrico vigente; cónico Ø7,60 en junta y Ø7 en brida propuesto → Ø10 | A, B y C | Pasador del molde, proveedor | `TAP-01`, tres pasadas de mandrinado | Fuente (salida) y presupuesto |
| Catorce medios canales Ø11 | Forma final; paredes rectas en la reserva | Junta acabada | Molde, proveedor | Al planear aparece la boca | CAD |
| Cara de apoyo de la brida, s = 92,141 | Forma final | Datum A bruto | Molde, proveedor | Ninguna | Ruta |
| Bóveda, nervios y orejetas | Forma final | Perfil de fundición | Molde, proveedor | Ninguna | CAD |

### Pasos y junta

Los siete pasos pueden salir del molde: Ø7 supera los 2,5 mm mínimos y 11,5 mm quedan por debajo de cinco
diámetros. El pasador necesita 1,5° de salida
([BDG/VDD, en Wackermann, §7.4](https://static1.squarespace.com/static/67b1f4f37c40117de62588d7/t/6b0982b8f1303b6cfea49c45/1795785400934/Wackermann_Leitfaden_Aluminium-Kokillenguss_und_Druckguss.pdf)).
La propuesta conserva Ø7 en la cara de brida y abre hacia la junta. Las dos bocas fallan por motivos
opuestos (`#/familias/tapa/prenucleo_conico`):

- **Junta.** Es donde menos material queda. Cubre las partidas de `tapa_taladros_radial`, con el
  descentramiento incluido.
- **Brida.** Es donde más se corta. La primera pasada nominal, Ø7 → Ø8, no cambia respecto a hoy. En el peor
  caso del presupuesto supera los 0,80 mm de la [plaquita de la ruta](rutas-fabricacion.md#tapa-de-culata) en un
  lado del agujero. Ya ocurre con la preforma vigente, así que llegar a Ø10 con la secuencia prevista
  **no queda demostrado** en condiciones desfavorables.

Si se adopta, el límite de recepción «Ø7 ≤ 7,50» debe fijarse por boca, y la reserva mínima de 1,25 mm,
revisarse en la junta. La reserva axial, el espesor y el alabeo no cambian
([presupuesto](diseno-fabricacion-estudio.md#presupuesto-de-reservas-y-tolerancias-hpdc-de-la-tapa)).

Las caras planas conservadas y las paredes nuevas de los canales son paralelas a la extracción, sin salida. La inyección pide al menos 0,5° por fuera y 0,75° por dentro
(Wackermann, §7.2), y ese ángulo permanece en la entrega.

## Cigüeñal

Secciones de control: [secciones-ciguenal.png](../data/cad/anejo_figuras/preformas/secciones-ciguenal.png), en
Y = 0 (partición, apoyos, muñequillas y extremos) y X = −556 (brazo y contrapeso).

### Estados

1. **Al salir de la estampa.** Partición propuesta en Y = 0, el plano que contiene los ejes de apoyos y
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
| Hombros y anillos de brida | 0,5 por cara | Axial | Estampa, forjador | `OP-30` a `OP-50` | Presupuesto; ver dudas |
| Brida | Ø156 → Ø152; X = −659,7 → −656,7 | 2 radial, 3 axial | Estampa, forjador | `OP-50`, `OP-100` | Presupuesto |
| Nariz | Ø36 → Ø32; X = 73 → 70 | 2 radial, 3 axial | Estampa, forjador | `OP-50`, `OP-100` | Presupuesto |
| Cono F067 | Paralelo al perfil | 1,414 normal | Estampa, forjador | `OP-50`, `OP-100` | Presupuesto |
| Hombro F068 | 1 por fuera de la entrega | 1 axial | Estampa, forjador | `OP-50`, `OP-100` | Presupuesto |
| Diecisiete acuerdos R1,5 mecanizados | Según perfil | Normal, medida en el presupuesto | Estampa, forjador | `OP-30` a `OP-50` | Presupuesto |
| Brazos, contrapesos y collares Ø71 | Forma final | Ninguna | Piel de forja, forjador | Ninguna; `OP-130` taladra solo arcos Ø160 | Pendiente de decisión |
| Cuatro galerías | Macizo → Ø5 recto | Todo | Broca, planta | `OP-60` | Ruta, CIG-5 |
| Diez agujeros de brida | Macizo → cota final | Todo | Broca, planta | `OP-110` | Ruta |

### Lo que la estampa no puede dejar así

- **Salidas.** Las caras de los brazos son perpendiculares al eje, es decir, paralelas a la apertura.
  DIN 7523 da 3° normales en caras exteriores para prensa y 1° con expulsor; en interiores, 6° y 3°
  ([Massivumformung, p. 15](https://www.massivumformung.de/fileadmin/user_upload/6_Presse_und_Medien/Veroeffentlichungen/Extra-Info/00000125.pdf)).
  Cada brazo engrosaría hacia la partición; el sobreespesor por ángulo está en
  `#/familias/ciguenal/sobreespesor_brazo_mm`. En las muñequillas la salida se suma a la reserva axial.
- **Radios.** Los acuerdos junto a collares y apoyos son R1,5. La FIA da 6 mm como mínimo y 10–13 mm como
  preferente, pero para acero al carbono y nervios de 25 mm; aquí el acero es aleado y el brazo, más
  profundo, así que solo orienta
  ([tabla 3-2](https://www.forging.org/Common/Uploaded%20files/Design%20Engineering%20Center/Product%20Design%20Guide%20for%20Forging.pdf)).
  Los que lindan con superficies mecanizadas los puede crear la herramienta. Los conservados no.
- **Reserva axial de hombros.** El presupuesto supone ±0,10 mm de entrada. La tabla 2 de
  EN 10243-1 (grado E, 20–50 kg, forma S3 preliminar) da +1,3/−0,7 mm incluso en cotas de hasta 32 mm. Los
  0,5 mm solo valen con una tolerancia especial acordada; si no, hay que aumentarlos.
- **Variación radial.** Los ±0,30 mm también son más estrictos que ese grado, pero la reserva de 2,5 mm
  deja más margen.

`OP-20` cierra primero sobre los apoyos brutos exteriores (X = −602 y −110) para tornear la pista de
X = −355, y después traslada el apoyo a las pistas ya hechas
([secuencia](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal)). No necesita centros. La línea de
rebaba cruza esos dos apoyos: las garras deben evitar Y = 0 o el forjador debe repasarla. El desajuste entre
estampas descentra el agarre, y la ruta no lo ha comprobado.

## Decisiones abiertas

Corresponden al alumno. Hasta entonces no cambian la entrega, el suministro ni la ruta.

| Decisión | Recomendación | Consecuencia si se adopta |
| --- | --- | --- |
| Sustituir PF-CUL-J por la culata propuesta | Adoptarla | Recalcular masa, `CUL-01.1` y `CUL-01.2`: los tiempos de cierres salen de dos consultas, una por cada cara exterior, y no incluyen las otras diez. Añadir a `CUL-01.5G` el asiento o punteado de entrada y retirar el control de prenúcleo de guías en recepción |
| Conducto Ø6 y sus ramales | Pedirlo hecho y cerrado al proveedor, condicionado a que proponga accesos y tapones | Añadirlo a la compra y a la recepción (continuidad, limpieza y estanqueidad). Hacerlo en planta exigiría operación, máquina, tapones y ensayo. Si no es viable, cambia la entrega |
| Salida en las paredes conservadas de la culata | Admitirla como concesión de la entrega | Cambia el STEP de entrega y los costados donde apoyan topes y empujes |
| `CUL-5` | Exigir los pasos al proveedor, sin rosca mientras no conste | Si se necesita rosca o ajuste, aparece una operación en planta |
| Sustituir la tapa por la propuesta | Adoptarla | Cambiar la recepción de los siete pasos, por boca y con diámetro mínimo |
| Primera pasada de `TAP-01` | Repartir el mandrinado en más pasadas o acordar menos descentramiento | Afecta también a la preforma vigente. Una pasada más añade tiempo de ciclo |
| Salida en las paredes de la tapa | Admitirla como concesión de la entrega | Cambia el STEP de entrega; B, C y sus empujadores tocarían caras inclinadas: hay que repetir el equilibrio del amarre |
| Piel de forja en brazos y contrapesos | Concesión que admita salida, radios de forja y línea de rebaba | Cambian masa, equilibrado y hueco entre brazos para `OP-40`, `OP-60` y `OP-90`; hace falta un nuevo STEP. Mecanizar los brazos evita la concesión, pero añade reserva y tiempo de máquina |
| Reserva axial de hombros | Aumentarla junto con la salida de los brazos | Más viruta en `OP-30` a `OP-50`. La alternativa es comprar una tolerancia especial |

Para el [plan de almacenes, preformas y mecanizado](../plans/intenciones-almacenes-preformas-mecanizado.md),
el visor puede tomar las dos propuestas como forma de entrada en cuanto se adopten. El cigüeñal conserva el
sólido vigente, que no muestra salidas ni radios de forja.
