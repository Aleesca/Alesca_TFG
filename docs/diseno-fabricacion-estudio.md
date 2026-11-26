# Diseño de estudio de preformas, amarres y aceptación

El caso se concreta como **diseño nominal de estudio para el TFG**, por
decisión del usuario. Las reservas, cargas, tolerancias y límites de este
documento son hipótesis elegidas para calcular y comparar el proceso de culata
y tapa de culata. No son datos de un proveedor, resultados de ensayos ni una
liberación industrial. Se mantienen la culata AlSi7MgCu0.5 T5 y el montaje
externo de guías y asientos; para el cigüeñal, la referencia de partida es
[Ciguenal.step](../data/cad/Ciguenal.step) en 42CrMo4 +QT. Su preforma nominal,
reservas, controles mecánicos y comprobaciones de acceso respaldan la ruta detallada
`OP-10..OP-140` desarrollada en [rutas de fabricación](rutas-fabricacion.md#cigüeñal).

Los nominales de este documento no son una adopción de herramientas ni de
condiciones de corte. Las rutas son dueñas de las secuencias y los tiempos.

Los datos de cálculo (`data/fabricacion/estudio-fabricacion.json`) son la
definición numérica del estudio; los
resultados geométricos (`data/definicion-piezas/resultados/estudio-fabricacion-fusion.json`)
y cálculos (`data/definicion-piezas/resultados/estudio-fabricacion-calculos.json`)
recogen las comprobaciones. Las [rutas](rutas-fabricacion.md)
mantienen la secuencia y los puntos de parada.

La ampliación de radios está en
CUL-E-02 (`data/definicion-piezas/resultados/radios-culata-fusion.json`), y los
requisitos de entrada y controles de lote en la
[especificación de suministro](diseno-fabricacion-estudio.md#suministro-nominal-y-recepción).

## Método de definición y comprobación

Definir primero la operación: superficie y requisito, estado y material,
referencias, amarre, máquina funcional, herramienta, condiciones y procedencia.
Después comprobar acceso, estabilidad, contacto y deformación relevante;
solo entonces adoptar condiciones y tiempos en el modelo de planta. Si una
comprobación esencial falla, revisar proceso/amarre; si depende de un dato
inaccesible, reformular o limitar la conclusión. No cerrar un FEM antes de
conocer las operaciones que originan sus cargas ni reducir cargas/cuotas para cumplir.

## Preforma nominal de cigüeñal

La entrada geométrica adoptada es
[preforma-ciguenal-reservas-axiales.step](../data/cad/estudio/preforma-ciguenal-reservas-axiales.step),
derivada de [preforma-ciguenal-estudio.step](../data/cad/estudio/preforma-ciguenal-estudio.step)
mediante la adición nominal descrita abajo. Representa un forjado 42CrMo4 +QT con las galerías y los
taladros de brida macizos. La pieza final sigue siendo
[Ciguenal.step](../data/cad/Ciguenal.step); rellenar los huecos en la entrada
no resuelve cómo producir después las galerías curvas.

La preforma adoptada tiene un sólido, envolvente **732,7 × 156 × 160 mm**
y volumen **3.899.069,054 mm³**. Con 7.800 kg/m³ resulta una masa nominal de
**30,413 kg**, sin rebaba ni variaciones. Son reservas geométricas de estudio,
no una oferta de forjador ni masa máxima para manipulación.

El sólido original de automóvil representa **27,69 kg** con la misma densidad:
la diferencia geométrica nominal es **2,72 kg**, aproximadamente el **9,0 %**
de la masa de entrada. La preforma conserva de forma idealizada los contornos
de brazos y contrapesos, por lo que esa diferencia no incluye rebaba ni
variaciones reales de forja y no debe tomarse como rendimiento de proveedor.
[Bharat Forge CDP](https://bharatforge.eu/produkt/crankshafts/?lang=en) publica
un intervalo de 12–25 kg para sus brutos de cigüeñales de automóvil de dos a
seis cilindros; es una referencia de otra gama, no un límite universal ni una
masa medida de esta pieza. La masa calculada del original es superior al extremo
de esa gama y se conserva porque procede del sólido elegido para el proyecto.
La densidad empleada coincide con el valor típico del
[42CrMo4 de Ovako](https://steelnavigator.ovako.com/steel-grades/42crmo4/);
[Nippon Steel](https://www.nipponsteel.com/en/news/20151104.html) documenta
la fabricación de cigüeñales de acero forjado para automóviles. Esas fuentes
respaldan el material y la densidad del estudio, pero no identifican el motor
del modelo ni prueban que esta masa corresponda a un componente comercial.

| Zona | Cota nominal de entrada | Referencia final y reserva nominal |
| --- | --- | --- |
| Cinco apoyos | Ø69 mm | Ø64 mm; 2,5 mm radiales |
| Cuatro muñequillas | Ø65 mm | Ø60 mm; 2,5 mm radiales |
| Brida y nariz | Ø156 y Ø36 mm | Ø152 y Ø32 mm; 2 mm radiales |
| Extremos | X = −659,7 y +73 mm | X = −656,7 y +70 mm; 3 mm axiales por extremo |
| Cono y hombro de la nariz | Reserva local añadida | Permite estudiar el saneado del cono; su espesor normal y acceso deben verificarse sobre toda la superficie |
| Hombros de apoyos y muñequillas; cara interior de brida | Anillos añadidos de 0,5 mm axiales | Reserva nominal de estudio, evaluada por muestras interiores |
| Brazos y contrapesos | Contorno nominal conservado | Idealización geométrica sin tolerancia ni salida de matriz |

La reserva local de la nariz se ha muestreado en Fusion sobre el objetivo y
la preforma anterior. En 56 puntos interiores del cono F067 (siete posiciones
axiales y ocho ángulos), la primera salida de la normal exterior está a
**1,414 mm**. En el hombro F068 se han tomado ocho radios y ocho ángulos:
para radios de 18,01 a 29,99 mm, esa distancia es **1,000 mm**. En los radios
de 16,01 a 17,99 mm la normal atraviesa longitudinalmente la nariz de la
preforma hasta x = +73 mm; los 149 mm resultantes no representan una reserva
útil de acabado. Se verificaron pertenencia a las caras y estado de material a
ambos lados del primer cruce. Son muestras nominales, no un mínimo global ni
un presupuesto que incluya variación de entrada. Los datos y condiciones están
en el almacén bajo
`data/definicion-piezas/resultados/reserva-nariz-ciguenal-fusion.json`, con
captura por `scripts/medir_reserva_nariz_fusion.py` y registro por
`scripts/registrar_reserva_nariz.py`.

Para examinar el acceso al rincón vivo F068–F069 se ha contrastado una única
posición de punta ideal en (−76; 0; 16) mm. El inserto prismático ocupa
X = [−76; −73], Y = [−1; 1], Z = [16; 19] mm, y su soporte ocupa el mismo
intervalo X e Y y Z = [19; 29] mm. Sobre la preforma anterior, la intersección
con el soporte es **20,000 mm³**; sobre la pieza terminada es cero. Una
preparación geométrica ideal que retira el anillo X = [−76; −75] mm, radios
18–30 mm, elimina **1.809,557 mm³** de la preforma sin intersección volumétrica
con el acabado y reduce a cero el solape del soporte en esa posición. El inserto
aún interseca 11,944 mm³ del estado intermedio, interpretados como material de
corte. La comparación muestra la influencia del estado previo; no selecciona
una herramienta ni comprueba giro o trayectoria. Los datos están en
`data/definicion-piezas/resultados/acceso-rincon-nariz-ciguenal-fusion.json`,
generados por `scripts/evaluar_rincon_nariz_fusion.py` y registrados con
`scripts/registrar_rincon_nariz.py`.

Para la preforma anterior, en Fusion se importaron los dos STEP en documentos temporales. Las diferencias
en ambos sentidos entre el original importado y el cuerpo abierto «Ciguenal»
devolvieron 0 mm³ y ninguna región. La diferencia `original − preforma`,
calculada también con copias BRep temporales, devolvió **0 mm³ y ninguna
región**. La preforma base
anterior también contiene volumétricamente el objetivo, pero esa prueba no
garantiza reserva positiva: el cono necesita la reserva local de la variante
adoptada. La comparación no acredita espesor mínimo, condiciones de corte,
ángulos de desmoldeo, integridad ni propiedades de suministro. El archivo
original no se modificó. La huella SHA-256 de esa preforma anterior es
`38c0d3b49cfb4187d19411456a11eda5d266831fcc6b4aa48bc5e38f5f28f2b2`.

En 184 puntos interiores de nueve hombros de apoyos, ocho de muñequillas y
F170, la variante añade 18 anillos de **0,5 mm** axiales. Las muestras quedan
dentro del material a 0,499 mm de la cara; no establecen un mínimo global ni
una tolerancia de forja. La adición neta es 9.299,403 mm³. Tras exportar y
reimportar el STEP adoptado, las diferencias en ambos sentidos con la variante
temporal y la diferencia `original − preforma` son 0 mm³, sin regiones. Su
SHA-256 es `caa68cf97f3b4bece2ac7556ea0c5fcff1bbcce615f745c1b36f521f6d89b32e`.
El método, las muestras y las comprobaciones se registran en
`data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json`
mediante `scripts/evaluar_reservas_hombros_fusion.py` y
`scripts/registrar_reservas_hombros.py`.

Para dimensionar las reservas se usa la suma de variación de entrada,
localización, distorsión, saneado y acabado. La [Forging Industry Association](https://www.forging.org/Common/Uploaded%20files/Design%20Engineering%20Center/Product%20Design%20Guide%20for%20Forging.pdf)
propone acumular las tolerancias de forja y el corte mínimo; el desglose y las cifras
siguientes son **hipótesis del estudio**, no tolerancias publicadas por esa
fuente ni garantizadas por un forjador:

| Zona y dirección | Nominal | Variación de entrada | Localización | Distorsión postinducción | Saneado | Acabado | Resto |
|---|---:|---:|---:|---:|---:|---:|---:|
| Apoyos y muñequillas, radial | 2,50 | 0,30 | 0,20 | 0,10 | 0,20 | 0,30 | 1,40 |
| Hombros y cara de brida, axial | 0,50 | 0,10 | 0,10 | 0,05 | 0,10 | 0,10 | 0,05 |

Todas las cifras están en mm por superficie. El resto radial es material para
desbastar; el axial es margen. Si la variación axial fuese 0,15 mm, el margen
nominal sería cero con las demás hipótesis constantes. La asignación axial es
por tanto exigente y requiere que entrada, localización y distorsión cumplan
esos límites en cada zona; el muestreo geométrico no acredita tolerancia de
suministro ni mínimo global. Como contraste, la guía FIA emplea ±0,8 mm como
mínimo en sus tolerancias generales de longitud/anchura para el procedimiento
que describe; no es una tolerancia asignada automáticamente a estos hombros.
Si se supusiera una pérdida axial local de 0,80 mm, el mismo presupuesto daría
un déficit de 0,65 mm. El cálculo reproducible está en
`data/fabricacion/resultados/presupuesto-reservas-ciguenal.json`, generado por
`scripts/calcular_reservas_ciguenal.py`.

La referencia de estudio es [UNE-EN 10243-1:2000](https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/standard/UNE/N0023246)
con ficha de [corrección AC:2005](https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/standard/UNE/N0034229),
para piezas de acero forjadas en estampa en caliente en martillos o prensas
verticales. El anexo informativo A.3 de la norma base estudia un cigüeñal de
28Mn6 y 18 kg y calcula individualmente las cotas menores; por ejemplo, para
48 mm entre centros utiliza ±0,25 mm en grado E. Ese ejemplo no fija el
sobrematerial ni la tolerancia de nuestro forjado de 42CrMo4. Sigue pendiente
identificar qué apartado modifica la corrección. El visor devolvió el texto base.

Como clasificación geométrica de estudio, la preforma ocupa 3.899.069 mm³
frente a 18.288.192 mm³ de su caja alineada con los ejes CAD; la relación
0,213 cae en el intervalo S3 descrito en el apartado 4.4 de la norma base.
La caja utilizada es una aproximación: no se ha demostrado que sea el
paralelepípedo mínimo ni se ha definido la matriz o su partición. Por ello
la clasificación no asigna automáticamente tolerancias a los hombros.

Para estudiar la primera localización sobre el bruto se han comprobado dos
envolventes anulares ideales coaxiales, de anchura 20 mm y radios 34,5–45 mm,
centradas en x = −602 y −110 mm sobre los dos apoyos extremos Ø69. Cada una
contacta únicamente con el cilindro previsto, con área ideal 4.335,398 mm² y
sin intersección volumétrica con la preforma; la envolvente es invariante al
giro alrededor del eje X. Esta geometría orienta la ubicación de apoyos y
sujeción, sin representar patas, apertura o fuerzas de un útil real. El registro
es `data/definicion-piezas/resultados/apoyos-preforma-ciguenal-fusion.json`,
obtenido con `scripts/evaluar_apoyos_ciguenal_fusion.py` y
`scripts/registrar_apoyos_ciguenal.py`.

Como comparación geométrica inicial se estudió una pista central sobre
F139, entre x = −365 y −345 mm. La retirada cilíndrica ideal de Ø69 a Ø64,6 mm
elimina 9.233,769 mm³ sin invadir el objetivo. Sobre ese estado, una envolvente
anular ideal de 18 mm de ancho y radios 32,3–45 mm, centrada en x = −355 mm,
contacta solo con la pista y no interseca volumen de la pieza; quedan 1 mm
axiales libres a cada lado dentro de la pista. El diámetro deja 0,3 mm radiales
nominales sobre el Ø64 terminado; esta cifra geométrica no consume ni acredita
por sí sola el presupuesto frente a distorsión. La comprobación no representa la herramienta que
crea la pista ni las fuerzas o la apertura del apoyo. Se registra en
`data/definicion-piezas/resultados/apoyo-central-ciguenal-fusion.json`, mediante
`scripts/evaluar_apoyo_central_fusion.py` y `scripts/registrar_apoyo_central.py`.

Para la secuencia nominal de transferencia se adoptan tres pistas ideales de
20 mm de ancho a **Ø64,8 mm**, centradas en x = −355, −602 y −110 mm. Se crean
en ese orden: durante la primera se conservan los dos apoyos extremos brutos;
durante la segunda se apoyan la pista central y el extremo bruto de x = −110;
durante la tercera se apoyan la pista central y el extremo mecanizado de
x = −602. Los apoyos mecanizados se representan con anillos de 18 mm de ancho
y 1 mm libre por lado. Cada retirada ideal elimina 8.827,247 mm³, sin invadir
el objetivo ni las envolventes activas; el objetivo sigue contenido en los tres
estados. Los 0,4 mm radiales nominales que quedan hasta Ø64 se asignan a
0,3 mm de acabado y 0,1 mm de distorsión postinducción, según el presupuesto
de estudio. Se trata de estados y apoyos ideales, sin trayectoria ni esfuerzos.
El registro es `data/definicion-piezas/resultados/secuencia-pistas-ciguenal-fusion.json`,
con `scripts/evaluar_secuencia_pistas_fusion.py` y
`scripts/registrar_secuencia_pistas.py`.

Sobre la preforma anterior se comparó en Fusion un cilindro ideal
Ø10 mm por posición, axial en +X desde x = −661,7 hasta −635 mm. Cada uno
atraviesa en la preforma maciza **19,7 mm** y corta **1.547,234 mm³**;
las posiciones tienen radio 59,5 mm y paso angular 36°. En el acabado los
cilindros no intersecan material y solo coinciden con sus respectivas paredes.
El ensayo comprende el diámetro ideal y 5 mm de prolongación respecto de cada
cara terminada; no incluye la punta ni el portabroca. Los resultados se guardan
en `data/definicion-piezas/resultados/acceso-taladros-brida-fusion.json`,
mediante `scripts/evaluar_taladros_brida_fusion.py` y
`scripts/registrar_taladros_brida.py`.

Sobre esa misma preforma anterior, para la broca de estudio Ø10 mm con punta ideal de 135° y 43 mm desde la
punta hasta el portabroca se ha ensayado, en las diez posiciones, un soporte
coaxial supuesto Ø20 × 30 mm. Durante el avance axial de 22,771 mm desde la
cara inicial de la preforma, el barrido del soporte no interseca la preforma;
en la posición final queda una separación axial de 20,229 mm entre el frente
del soporte y el extremo de la preforma. El diámetro completo de la broca
rebasa 1 mm la cara de salida. La comprobación utiliza una envolvente ideal,
sin incluir máquina ni amarre. Sus resultados están en
`data/definicion-piezas/resultados/acceso-broca-brida-fusion.json` y se
obtienen mediante `scripts/evaluar_broca_brida_fusion.py` y
`scripts/registrar_broca_brida.py`.
La preforma adoptada desplaza F170 0,5 mm hacia +X: la brida maciza mide
20,2 mm antes de refrentar. La ruta adopta refrentar ambas caras a su posición
final antes de taladrar. En ese estado intermedio ideal, la broca recorre
19,771 mm desde la cara frontal y el barrido del portabroca supuesto no
interseca material en las diez posiciones; la punta supera 1 mm con diámetro
completo la cara de salida. La comprobación usa el registro de reservas axiales
citado arriba y no incluye el útil de amarre.

Los 2,5, 2 y 3 mm son hipótesis nominales recuperadas del estudio, no valores
universales de forja ni tolerancias de proveedor. El presupuesto completo de
estudio (`data/fabricacion/resultados/presupuesto-reservas-ciguenal.json`,
`scripts/calcular_reservas_ciguenal.py`) amplía el reparto (`nominal − variación − localización − distorsión − saneado − acabado`, usando `0,30 / 0,20 / 0,10 / 0,20 / 0,30 mm` radiales o normales y `0,10 / 0,10 / 0,05 / 0,10 / 0,10 mm` axiales como hipótesis explícitas no prescritas por UNE-EN 10243-1) a todas las zonas mecanizadas y conservadas:

| Zona de la preforma adoptada | Dirección | Nominal (mm) | Suma hipótesis (mm) | Resto / margen (mm) | Alcance y límite |
| --- | --- | ---: | ---: | ---: | --- |
| Apoyos y muñequillas | Radial | 2,500 | 1,100 | 1,400 | Desbaste previo a pistas `Ø64,8 / Ø60,8 mm` (`0,40 mm` dejan `0,10` distorsión + `0,30` rectificado CBN). |
| Hombros de apoyos/muñequillas y `F170` | Axial | 0,500 | 0,450 | 0,050 | Sensible a entrada: si variación axial sube de `0,10` a `0,15 mm`, el margen se anula. |
| Brida exterior `F003` y nariz `F069` | Radial | 2,000 | 1,100 | 0,900 | Sin inducción; los `0,30 mm` de acabado corresponden a pase final de torno. |
| Extremos `F000` y `F002` (cada uno) | Axial | 3,000 | 0,450 | 2,550 | Material eliminable antes de refrentado de acabado (`3,00 − 0,10 − 0,10 − 0,05 = 2,75 mm`). |
| Cono `F067` (45°) | Normal | 1,414 | 1,100 | 0,314 | Muestra de 56 puntos; si la variación sube de `0,30` a `0,62 mm`, el resto normal se anula. |
| Hombro `F068` (`r = 18,01–29,99 mm`) | Axial | 1,000 | 0,450 | 0,550 | Para `r = 16,01–17,99 mm` la normal atraviesa longitudinalmente hasta `x = +73 mm`. |
| 17 acuerdos `R1,5` (`CIG-1`, `CIG-2`) | Normal | 2,552–4,736 | 1,100 | 1,452–3,636 | Muestreo Fusion en preforma adoptada; `1,5 mm` es el radio acabado, no el sobrematerial. |
| 17 collares `Ø71 mm` y 11 toros `R=37,0` | Radial | 0,000 | — | 0,000 | Conservados en estado de forja (`CIG-6`); sin mecanizado en la ruta nominal. |

**Justificación de ausencia de taladros de centrado en extremos:** bajo las
hipótesis axiales anteriores, el material siempre eliminable antes de acabar cada
cara extrema es `2,75 mm`. Un taladro de centrado contenido en `≤ 2,75 mm` no
arrastra una preforma de `30,413 kg`, y cualquier centro más profundo dejaría
vestigio en `x = −656,7` o `+70 mm`. Por ello la ruta prescinde de centros
(referencia normativa de representación `UNE-EN ISO 6411:1998`) y utiliza las tres
pistas `Ø64,8 × 20 mm` en `x = −355, −602 y −110 mm`.

#### Comprobación geométrica de zonas difíciles y modelos mecánicos sin FEM

Sobre la preforma adoptada y su estado semiacabado (`Ø64,8 / Ø60,8 mm`), la
verificación BRep en Fusion (`scripts/evaluar_zonas_dificiles_ciguenal_fusion.py`,
registro `data/definicion-piezas/resultados/zonas-dificiles-ciguenal-fusion.json`)
y los cálculos analíticos conservadores (`scripts/calcular_mecanica_ciguenal.py`,
`data/fabricacion/resultados/mecanica-ciguenal.json`) establecen:

1. **Corredores entre contrapesos y muela CBN (`Ø500 mm`):** sobre la preforma bruta un disco de revolución de `34 mm` centrado en las cuatro muñequillas (`r ∈ [30,4; 130] mm`) interseca `14.109,081 mm³` de material, y uno de `30/60 mm` en los apoyos interseca `13.240,871–26.481,741 mm³`; sobre el estado semiacabado (`Ø64,8 / Ø60,8 mm`) ambos corredores dan **`0,000 mm³` de colisión en los 360°** en todas las posiciones. Una muela CBN `Ø500 mm` de ancho `30,8 mm` en apoyo central `F139` y `37,8 mm` en muñequilla `F103` (`+Z` y `−Z`) tampoco interseca el acabado (`0,000 mm³`), mientras que con esquina viva sin redondear (`33,8 / 40,8 mm`) muerde `5,170 / 5,026 mm³` en los acuerdos `R1,5`: se requiere perfilado de esquina de muela a `R1,5 mm` (anchura total `34,0 / 41,0 mm` entre hombros).
2. **Rincón vivo de nariz `F068–F069`:** el soporte girado alrededor de `X` (`x ∈ [−76; −73]`, `r ∈ [19; 29] mm`) interseca `1.507,965 mm³` en la preforma, pero cae a **`0,000 mm³`** tras el desbaste previo del anillo `x ∈ [−76; −75]`, `r ∈ [18; 30] mm` (dejando `127,963 mm³` de corte al inserto antes de acabar `F068–F069`), con `0,000 mm³` de intrusión en el objetivo. Un radio de punta de placa `r_ε = 0,20 mm` deja un residuo de esquina de `0,863 mm³`, compatible con la especificación `ISO 13715 [0,0; +0,20] mm` sin añadir un acuerdo no pedido.
3. **Volteo de giro:** los diámetros máximos de revolución de la preforma son **`Ø160,0 mm`** alrededor del eje principal y **`Ø248,0 mm`** alrededor de ambos ejes de muñequilla (`z = ±44 mm`), cifras a las que habrá que sumar el voladizo radial de las garras y el útil antes de seleccionar torno o rectificadora.
4. **Par de corte frente a amarre y flecha elástica (sin FEM):** usando como hipótesis explícita de catálogo Sandvik `P2.5.Z.HT` (`330 HB` nominal de catálogo, `kc1 = 2.000 N/mm²`, `mc = 0,25`; **no** dureza medida del lote), el desbaste de apoyos (`ap = 2,1 mm`, `fn = 0,25 mm/rev`) genera `Fc = 1.486,3 N` y `51,28 N·m`, exigiendo `12,7–21,1 kN` de fuerza normal en amarre `Ø64,8 mm` (`μ = 0,25–0,15`, `SF = 2,0`). En `OP-40` (muñequillas, peor brazo excéntrico `76,5 mm` con `Fc = 2.321,4 N`), el par resuelto alcanza `177,59 N·m` y requeriría `43,8–73,1 kN` normales por fricción pura: sin incrementar artificialmente las fuerzas de apriete, esto demuestra que el útil de `OP-40` debe incorporar arrastre mecánico positivo o doble agarre sincronizado en ambos extremos (a dimensionar en la ingeniería del útil). Como viga biapoyada `Ø64,8 mm` (`I = 865.505,7 mm⁴`, `E = 210 GPa` típico de acero), bajo `Fr = 750 N` en torneado la flecha es `1,295 µm` en vano `247 mm` y `1,264 µm` en `245 mm` (`0,43 %` de la reserva de rectificado `0,30 mm` y `25,9 %` de la redondez `0,005 mm`), mientras que sin apoyo central (`492 mm`) ascendería a **`10,238 µm`** (`> 5 µm`), justificando la pista central `x = −355 mm` y el uso de luneta en `OP-30` y `OP-90` (`0,345 µm` bajo `200 N` en CBN). La geometría exacta de brazos es una idealización y ninguna de estas comprobaciones acredita por sí sola el útil físico ni el suministro.

### Alcance del cierre nominal de culata

El usuario limita ese cierre a geometría, operaciones, amarre conceptual,
controles y tiempos para dimensionado y simulación. No exige cargas, rigidez,
estructuras ni FEM. Los resultados mecánicos anteriores conservan su alcance:
no reabren este encargo ni prueban imposibilidad de fabricación. La cualificación
física, repetibilidad y capacidad estadística industrial no se prometen como
etapa posterior del TFG. Montecarlo no convierte supuestos en medidas.

### Medios y modelos mecánicos

La geometría se analiza mediante MCP Fusion, comprobando cuerpo, documento
y revisión según la [base CAD](../data/cad/README.md#base-para-las-operaciones-de-mecanizado).
ToolGuide aporta recomendaciones y Tool Library conjuntos que deben contrastarse.
La cita permitida (`data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/cita-permitida-2026-10-28.json`)
fija los límites de las durezas de catálogo; no son durezas de suministro ni
kc1 una fuerza del caso. La integración no soporta transferencia automática
de torneado. Comprobar sesión y funciones cuando se ejecuten, sin presuponer
su disponibilidad por una consulta histórica (`data/fabricacion/fuentes/preformas-fabricabilidad/coroplus-preformas.json`).

Para estudios mecánicos justificados, usar el modelo más sencillo que permita
decidir: localización, equilibrio, contacto, esfuerzos y presiones en todos
los amarres. FEM se justifica donde ese modelo no resuelve la deformación
relevante. Representar pieza completa y estado realmente mecanizado, refinando
en superficies medidas y contactos; justificar simplificaciones. Antes de
mallar fijar material, cargas, contactos, salidas, error y aceptación. Exigir
solución terminada, equilibrio, contacto coherente, independencia de malla
y sensibilidad a entradas inciertas. Convergencia del solver no basta.
Comprobar licencia, memoria y funciones; no presuponer GPU ni software/datos de pago.
Las acciones de resultados históricos no son órdenes de reanudar un solver.

## Preformas nominales

La entrada nominal de culata es [PF-CUL-J](#definición-lateral-adoptada-para-la-culata).
Deriva de PF-CUL-02 y conserva sus reservas salvo el cambio lateral indicado
en esa sección. Ambas son geometrías de estudio. Las superficies que no se
mecanizan conservan el nominal de referencia, sin escalar el cuerpo completo.
Salidas, llenado, fibra,
integridad y variación de fundición requieren comprobaciones de suministro.

| Zona | Entrada nominal elegida | Reserva o transformación |
| --- | --- | --- |
| Culata, inferior y cierres | z = −3 y 83,559146 mm | 3 mm normales a cada plano de entrega |
| Culata, laterales de gases en PF-CUL-02 | y = ±92 mm | 2 mm por lateral hasta ±90 mm; conservar paredes de conductos |
| Culata, guías | Prenúcleos coaxiales Ø3 mm | Mecanizar a Ø6; exterior Ø12 conservado |
| Culata, asientos | Cámaras Ø30/34 de la referencia | Cajas Ø31/35 y fondos modelados. La reserva radial de 0,5 mm es la semidiferencia de esos diámetros de estudio; las cámaras no se desplazan en la preforma |
| Culata, distribución | Catorce superficies parciales Ø9 | Reserva radial de 1 mm hasta las catorce caras Ø11 |

Los balances siguientes de PF-CUL-02 conservan su alcance histórico.

Fusion comprueba un sólido por preforma, contención completa de la entrega
y diferencia booleana de material positivo. Los STEP se reimportan y se
comparan en ambos sentidos. Los F3D y STEP están en
[data/cad/estudio](../data/cad/estudio/).

Los balances geométricos (`data/definicion-piezas/resultados/estudio-fabricacion-calculos.json`)
usaron densidades hipotéticas y sólidos identificados, no masas máximas de lote.
La culata se comparó contra CUL-E-01: ese balance no se atribuye a CUL-E-02 ni
PF-CUL-J. No usar esas masas históricas para manutención.

Para cada reserva se exige `s − variaciones − saneado − acabado ≥ 0`.
Las partidas son distintas y se suman en peor caso. Por ejemplo, la caja
dispone de 0,5 mm radiales: 0,10 de variación del prenúcleo, 0,10 de
descentrado, 0,05 de localización, 0,10 de saneado y 0,05 de acabado dejan
0,10 mm de margen. Son presupuestos impuestos al estudio, no capacidad
probada del suministro. La contención booleana acredita el nominal; no
acredita automáticamente todos los brutos de una población variable.

### Criterio para dimensionar las reservas

ISO 8062-3:2023, §1, exige dimensiones indicadas y declara que no se aplica
a modelos CAD 3D sin ellas. Sus grados de tolerancia y sobrematerial,
incluida la orientación del anexo B, no eligen automáticamente el grado de
esta culata. ISO 8062-4 ofrece un marco de perfil y referencias generales;
su alcance excluye mecanizar las superficies datum de fundición. No se
declara aplicable ese marco a las referencias mecanizadas propuestas.

En cada zona se deben enfrentar la envolvente extrema de recepción y la
envolvente necesaria para obtener la entrega, incluyendo variación de
forma/posición, material superficial que deba eliminarse y efectos de
tratamientos. Debe comprobarse que no se cuentan dos veces las mismas
desviaciones. Para un diámetro exterior, la relación nominal es
`D_preforma = D_entrega + 2·s_radial`; para un alojamiento prenucleado,
`D_prenúcleo = D_alojamiento − 2·s_radial`. Cada reserva axial se define
por su cara. Son relaciones geométricas. Los valores de `s` elegidos para
el estudio están en el diseño nominal; no son cadenas de tolerancia de un
suministro ni una capacidad demostrada del proveedor. La contracción del molde o la matriz y los ángulos
de salida pertenecen al diseño del proveedor; no se obtienen escalando el
cuerpo final para simular una preforma recibida.

## Referencias y amarres de estudio

Los contactos y cargas nominales (`data/fabricacion/estudio-fabricacion.json`)
y su comprobación geométrica (`data/definicion-piezas/resultados/estudio-fabricacion-fusion.json`)
son la definición detallada. Localizar, apoyar y sujetar son funciones distintas;
las referencias de proceso no son automáticamente datums de aceptación.

| Pieza | Localización y sujeción de estudio | Condición de uso |
| --- | --- | --- |
| Culata | A: plano inferior en tres contactos; B: lateral terminado +Y en dos; C: contacto longitudinal. Antes de terminar B se usa el lateral opuesto. Precargas primarias de 2.500 N, laterales 3.000 N, axial 2.000 N y contrapunto 2.500 N | Palpar cámaras y corregir origen antes de tratar una cara colada como precisa. No apoyar bocas, fondos ni caras parciales; terminar las zonas ocupadas por aprietes tras reubicarlos y verificar referencia |
| Tapa | A/B/C en disposición 3-2-1 sobre caras de entrada; tres aprietes de 2.500 N para los siete taladros. Para planear se sustituyen por uno de 7.500 N, desplazado después para terminar su huella | Mantener A/B/C en el traslado. Sin empuje hacia A existe separación del modelo. Los apoyos no ocupan junta ni taladros; los aprietes sí ocupan junta y no pueden atravesarse con la fresa |

Cada huella Ø12 debe estar contenida en su cara y su zapata exterior de 20 mm
quedar libre. Usar la normal exterior de cara, no la normal matemática del
plano sin comprobarla. El equilibrio rígido de seis reacciones supone precargas
aplicadas; no mide anclaje, elasticidad ni repetibilidad. Presión media no
prueba deformación global y Hertz no cualifica el contacto rugoso real.
El límite de compresión de 80 MPa es elección de estudio, no Rp0,2 de la tapa
ni propiedad T5 medida. Los valores informativos de probetas EN 1706 no se
convierten en presión admisible. El
amarre de tapa (`data/fabricacion/amarres-tapa-culata-2026-11-07.json`)
contiene coordenadas y equilibrio sin corte, peso ni fricción; la
[ruta de tapa](rutas-fabricacion.md#tapa-de-culata) concreta el orden y los traslados.

El [ciclo repetitivo preliminar de tapa](rutas-fabricacion.md#ciclo-repetitivo-preliminar-de-la-tapa)
revisa JA2 a (160;−55) mm en el plano de junta para ampliar el paso del
cabezal, manteniendo los apoyos y la precarga de 2.500 N. La huella y las
reacciones recalculadas se conservan en `/revision_JA2` de
`data/fabricacion/resultados/balance-tapa.json`. El registro base conserva
la posición anterior. La rigidez y la sujeción bajo corte requieren
comprobaciones separadas. El amarre base requiere la
[revisión estabilizada](#auditoría-mecánica-del-amarre-base-colisiones-y-revisión-estabilizada)
antes de liberar el proceso.

La comprobación geométrica de la herramienta de planeado CoroMill® 245
(`data/cad/herramientas/tapa-planeado.stp`) en Fusion con giro de 180° alrededor de X
sitúa el vértice axial más adelantado de corte de las plaquitas H10 (cota nativa
z = −65,6549715523898 mm) en el plano de corte de junta z = 82,141 mm.
Con esa orientación, el frente del cuerpo metálico de la fresa (cota nativa
z = −63,57109373048873 mm) queda en z = 80,057 mm, es decir, 0,584 mm por fuera
de la cara en bruto de la preforma (z = 80,641179 mm, hacia el husillo), garantizando
que el cuerpo no penetra en el material y que la pasada axial de 1,5 mm se realiza
exclusivamente por el filo de corte de las plaquitas (el CRP nativo z = −63,005061 mm
queda en z = 79,491 mm).
En el plano radial, la criba discreta a R90 mm alrededor de la zapata JI1 (radio 6 mm)
arrojó colisión en sus 12 orientaciones (volumen máximo 0,0723 cm³), ya que las puntas
de plaquita alcanzan un radio real de 86,444 mm (86,444 + 6 = 92,444 mm > 90 mm).
El recorrido revisado a R100 mm proporciona una holgura libre calculada de
100 − 86,444 − 6 = 7,556 mm, superando el margen de seguridad de 4 mm adoptado.
El barrido continuo del conjunto y el cuerpo del portafresa se reservan a CAM y taller.

Para el mandrinado, el modelo STEP disponible (`tapa-mandrinado.stp`) conserva la barra
CXS-06-06 030TC05 en su configuración nominal a aprox. Ø6 mm; no se han reconstruido en CAD
los sólidos reglado a Ø8 mm ni la segunda barra CXS-06-08 030TC05 reglada a Ø9,6 y Ø10 mm.
La caja del cabezal mide 32 mm de diámetro exterior (radio 16 mm, envolvente supuesta Ø40 mm);
frente a la distancia mínima de 29,072 mm entre los siete ejes de taladro y las zapatas JA1,
JA2 y JA3 (radio 6 mm), la holgura radial libre es 29,072 − 16 − 6 = 7,072 mm
(o 3,072 mm respecto a la envolvente supuesta Ø40 mm), manteniéndose como comprobación de
estudio pendiente de contrastar con los montajes físicos reales.
Durante el traslado del apriete central de JI1 a JI2, los contactos primarios A1, A2, A3
y los topes B y C se conservan permanentemente apoyados bajo el modelo de precarga unilateral
(reacción mínima en A1 de 1.125 N en ambas posiciones JI y presiones de 66,31 MPa bajo el
apriete de 7.500 N y 43,10 MPa en A2, inferiores al límite de compresión de 80 MPa).
Ese antecedente base (`amarres-tapa-culata-2026-11-07.json`) no incorporaba corte, peso,
rozamiento, envolventes de zapata en B1/B2 ni flexión de la carcasa; su extensión completa se
recoge a continuación.

### Presupuesto de reservas y tolerancias HPDC de la tapa

El cálculo reproducible de propiedades másicas y reservas (`scripts/calcular_reservas_tapa.py`,
`data/fabricacion/resultados/presupuesto-reservas-tapa.json`) mide sobre los STEP de estudio
(`AC-46000`, densidad nominal `2,75 kg/dm³`) **`2.102,6329 cm³` (`5,7822 kg`, `56,704 N`)** para
la preforma (`CG_CAD = (−82,576; 38,413; 105,939) mm`) y **`2.029,3344 cm³` (`5,5807 kg`)** para
la entrega, con **`73,2985 cm³` (`0,2015 kg`, `3,486 %`)** de arranque nominal de viruta.

La consulta directa de **UNE-EN ISO 8062-3:2023 (`N0072273`)** para la mayor dimensión
(`566,90 mm`, tramo `> 400..630 mm`) fija como referencia general de fundición a presión en
aleaciones ligeras `DCTG 9 = 3,6 mm` / `DCTG 10 = 5,0 mm` (Anexo A.1), planitud `GCTG 3 = 0,9 mm`
(`> 300..1000 mm`, Anexo A.3 / Tabla 9) y sobrematerial `RMAG D = 1,5 mm` (Anexo B.1 / Tabla 12),
limitando la pasada nominal a `≤ 1,5 mm` para no perforar la piel densa superficial HPDC.
Para el espesor de pared (`11,50 mm` brutos en junta, tramo `> 10..16 mm`), el capítulo 9
incrementa la clase en +1 hasta `DCTG 10 = 2,2 mm`: con disposición simétrica (`±1,10 mm`),
el extremo inferior (`10,40 mm`, reserva `0,40 mm`) no garantizaría el saneado completo tras
localización y planitud, por lo que **conforme a §7.2 Nota 4 se especifica disposición
asimétrica `+1,10 / −0,40 mm`** sobre los `11,50 mm` (`s_min = 1,10 mm` desde datum `A`):

| Zona de la tapa | Nominal (`mm`) | Variación entrada (`mm`) | Localización 3-2-1 (`mm`) | Alabeo / flexión (`mm`) | Saneado piel (`mm`) | Acabado (`mm`) | Margen (`mm`) | Reserva mín. recepción (`mm`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `TAP-1`: junta axial (`N·x = 82,141`) | `1,50` | `0,40` | `0,25` | `0,25` | `0,20` | `0,15` | **`0,25`** | **`1,10`** |
| `TAP-2`: 7 taladros radial (`Ø7 → Ø10`) | `1,50` | `0,25` | `0,25` | `0,20` | `0,20` | `0,20` | **`0,40`** | **`1,25`** |

En recepción (`PC-TAP-1`), se exige **`s_min_medido − U ≥ 1,10 mm`** (`≥ 1,15 mm` con `U ≤ 0,05 mm`)
y prenúcleos `Ø7 ≤ 7,50 mm`, sin liberación por promedio de lote.

### Auditoría mecánica del amarre base, colisiones y revisión estabilizada

El modelo mecánico reproducible (`scripts/calcular_mecanica_tapa.py`,
`data/fabricacion/resultados/mecanica-tapa.json`) audita fuerzas de corte, equilibrio 6-DOF con
rozamiento, geometría BRep de zapatas en OpenCASCADE y flexión continua sobre **53 secciones
transversales OCCT** (`X = −349..173 mm`, `A = 2.719,1..9.306,0 mm²`,
`I_min = 1.155.828,7 mm⁴`, `I_media = 1.418.344,9 mm⁴`, `L = 522,0 mm`, `E = 70.000 MPa` supuesto):

1. **Fuerzas de corte y rigidez de barra (`ISO N1.3.C.AG`, sin medida en taller):** usando la lectura
   ToolGuide de `R245` (`15,2 kW`, `89,3 N·m` → `Fc_tang = 1.116,25 N` a `R = 80 mm`) y una banda
   Kienzle explícita de estudio (`mc = 0,25`, `kc1 = 700..800 N/mm²`), se obtienen `394,46..450,81 N/diente`
   en planeado (`hm = 0,1708 mm`) y `37,01..42,29 N` (`P1`), `59,21..67,67 N` (`P2`), `14,80..16,92 N`
   (`P3`) en mandrinado. En voladizo `D6 × L30 mm` de carburo (`580 GPa`) bajo `Fp = 0,5·Fc`, la flecha
   pasiva de barra es `5,16 µm` (`P1`), `8,25 µm` (`P2`) y **`2,06 µm` en acabado `P3`**
   (`4,61 µm` resultante; `5,70 µm` si fuera vástago de acero a `210 GPa`).
2. **Equilibrio 6-DOF y rozamiento (`μ`):** el mandrinado `P2` mantiene todas las reacciones positivas
   (`mín. 1.932,33 N`). En planeado sin rozamiento (`μ = 0`), una fuerza tangencial `Fc = ±1.116,25 N`
   aplicada en `±Y` a `x = −435 mm` **descarga `B1` o `B2` hasta `−610,93 N`**; además, soltar `JI1`
   antes de cerrar `JI2` abre los apoyos `A` (`sin_apriete_de_junta`). Sobre los `15.000 N` del par axial `Z`,
   la fricción de Coulomb ofrece **`SF = 2,02`** (`μ = 0,15`, `2.250 N`) a **`SF = 3,36`** (`μ = 0,25`, `3.750 N`),
   exigiendo secuencia solapada (`JI1 + JI2` o pinza auxiliar) durante la transferencia.
3. **Colisión axial de zapatas `B1/B2` en el amarre base:** sobre la preforma girada `+8°`, la zapata base
   `B1_base_D20` (`zm = 88,878 mm`) invade **`−3,263 mm`** por debajo del plano nominal de corte
   (`zm = 82,141 mm`) con **`1,001221 cm³` de colisión volumétrica** frente al cilindro envolvente de la
   fresa (`R = 86,444 mm`), mientras `B2_base_D12` solo conserva `+0,500 mm` axiales (`−3,500 mm` en `D20`).
4. **Flexión estructural OCCT y rediseño estabilizado (`revision_estabilizada`):** bajo `JI1 = 7.500 N`
   (`x = −114,1 mm`) o `JI2 = 7.500 N` (`x = −9,7 mm`) sobre el vano `A3–A2` (`522,0 mm`), el apoyo base
   sin contrapunto flexa **`269,22 µm`** (`I_min`) / **`243,00 µm`** (`EI(x)` variable) en `JI1` y
   **`227,47 µm`** / **`205,99 µm`** en `JI2`, superando unas cinco veces la tolerancia global de planitud
   (`50 µm`). El rediseño **`revision_estabilizada`** desplaza `B1/XB1` a `zm = 104,0 mm` (`ym = −28,648 mm`)
   y `B2/XB2` a `ym = 80,0, zm = 102,0 mm` (`≥ 9,859 mm` libres hasta para `Ø20×30 mm`, `0,000 cm³` de choque)
   e incorpora **dos contrapuntos autoblocantes `Ø12 mm` (`CP1` en cara trasera `F139` en `(−83,52; −67,25; 92,141) mm`
   y `CP2` en `F140` en `(−83,52; 112,50; 92,141) mm` máquina; `+4,0 mm` de holgura axial y `0,000 cm³` de choque)**
   antes de aplicar `JI1/JI2`: la flecha máxima en vano cae a **`6,22 µm` (`2,97 µm` en carga)** para `JI1` y
   **`14,69 µm` (`12,52 µm` en carga)** para `JI2` (`< 20 µm`), con reacción máxima de contrapunto `7.417,9 N`
   (`65,59 MPa` en 1 apoyo `Ø12` o `32,79 MPa` repartidos `< 80 MPa`). El utillaje base registrado queda
   marcado como `requiere_revision_estabilizada` antes de fabricación o liberación CAM.

## Acceso de herramientas en culata

En culata se comprueban desde la cámara el paso del vástago no cortante
Ø5,8 hasta la guía, el portaherramientas Ø20 y el acceso de la caja, sin
choque con los seis apoyos ni con los contrapuntos del último montaje.
Se usan las dos orientaciones de 8°. Ese acceso se calculó sobre CUL-E-01;
la revisión de radios siguiente tiene su comprobación propia. El montaje
externo tendrá que comprobar el inserto real.

### Antecedentes geométricos

PF-CUL-01 fue la definición por zonas de la culata, no el sólido de entrada
vigente. Los códigos de zona y parámetros sin valor (`null`, no cero) están
en preformas.json (`data/definicion-piezas/resultados/preformas.json`), derivado por
[derivar_preformas_fabricabilidad.py](../scripts/derivar_preformas_fabricabilidad.py).
CUL-E-01 añadió alojamientos y cajas; CUL-E-02 incorpora sus radios y llano.
Las caras Fxxx solo valen para la revisión medida.

Los antecedentes de fabricabilidad (`data/definicion-piezas/resultados/fabricabilidad-fusion.json`)
y las fuentes [FEUER y J-STAGE](../data/fabricacion/fuentes/preformas-fabricabilidad/)
conservan métodos, localizadores y límites, sin transferir resultados de probetas.

## Radios y llano de las cajas de culata

Se define **CUL-E-02, revisión 1 de estudio**, en
[culata-radios-estudio.f3d](../data/cad/estudio/culata-radios-estudio.f3d) y
[STEP](../data/cad/estudio/culata-radios-estudio.step). Conserva los ocho
ejes, cajas Ø31/35 y planos de fondo de CUL-E-01. Añade R0,08 mm en la
unión pared exterior–fondo y R0,02 mm en la transición interior hacia la
cámara Ø30/34. La traza identifica las caras y tokens de ambas transiciones.

Fusion comprueba cada una de las ocho cajas, sin extrapolar entre cámaras:

| Familia | Cajas comprobadas | Radios límite del plano, mm | Llano nominal continuo, mm | Área del llano, mm² |
| --- | --- | --- | --- | --- |
| Escape Ø31 | 4 | 15,020–15,420 | 0,400 | 38,252 |
| Admisión Ø35 | 4 | 17,020–17,420 | 0,400 | 43,279 |

Cada fondo tiene dos círculos completos, dos lazos y el área anular
correspondiente; sus vecinos son toros con radios menores 0,02 y 0,08 mm.
En las ocho cajas se comprueba además la coaxialidad de los círculos del
fondo, los toros y las paredes cilíndricas contiguas. Cada transición se
verifica hacia el fondo y hacia su pared mediante geometría analítica y
comparación de normales en 16 puntos de cada círculo completo. La traza
identifica las caras y tokens de esas paredes. El llano nominal ocupa
r=15,020–15,420 mm en escape y r=17,020–17,420 mm en admisión; esos
intervalos describen el plano disponible del cuerpo. La compatibilidad del
borde y la zona de contacto del inserto conjugado sigue sin verificarse y
no se demuestra su retención.

Las longitudes axiales de las caras cilíndricas de ese cuerpo están en
`data/definicion-piezas/resultados/longitudes-cule02.json`.
Los cuatro ejes de cada familia coinciden por debajo de 0,001 mm. Redondeadas
a esa cifra:

| Familia | Longitud del alojamiento Ø6, mm | Longitud de la pared cilíndrica de la caja, mm |
| --- | --- | --- |
| Escape | 11,424 | 5,641 |
| Admisión | 11,847 | 1,048 |

Son medidas del sólido. No son longitud útil de inserción, profundidad de
inserto ni espesor mínimo. Los índices de cara valen solo para esta revisión.

El cuerpo conserva un único sólido de 817 caras. Las reimportaciones F3D
y STEP dan diferencia bidireccional vacía y PF-CUL-02 contiene el nuevo
nominal. No se alteran los archivos de entrega de CUL-E-01 ni sus huellas.

Se repite el acceso en los ocho ejes: vástago Ø5,8 y portaherramientas Ø20
libres, envolvente ideal de cortador de caja con esquina R0,08 libre y sin
choque con los diez localizadores/contrapuntos del montaje de guías/cajas.
Cada disco Ø12 de ese montaje se vuelve a comprobar sobre el nuevo cuerpo.
La separación de 0,001 mm usada en el booleano es numérica; no se declara
holgura de proceso, herramienta comercial elegida ni programa CAM completo.

Los radios son decisiones geométricas del estudio: AERA fundamenta el
fondo plano y la pared recta, pero no prescribe estos valores. El nominal
de 0,400 mm supera en 0,050 mm el criterio vigente de llano ≥0,350 mm.
Se eligen máximos R exterior 0,100 e interior 0,050 mm; esa cuenta presupone
el anillo de 0,500 mm y no sustituye medir el llano efectivo con sus
errores de forma, diámetro y desbarbado. Para recepción de la interfaz se
asigna U de estudio ≤0,010 mm al ancho: exigir `ancho medido − U ≥0,350 mm`
en toda la circunferencia. Los radios se comprueban por perfil con la
misma regla de banda de guarda aplicada a sus máximos. La capacidad real
de mecanizado y de esa medición aún no está demostrada.
El nominal exterior de 0,080 mm reserva 0,020 mm frente a su máximo de
0,100 mm, en lugar de situar el nominal en el límite de aceptación. Los
parámetros de radios (`data/fabricacion/radios-culata.json`) guardan estos
valores y las cuotas U de radio y ancho.

Faltan el radio/chaflán del inserto conjugado, su zona de contacto, ajuste,
material y condiciones de montaje. Por ello el llano del cuerpo queda
definido, pero no se acredita que el inserto apoye sobre él ni su retención.
No se convierte el nominal CAD en una medida de pieza física.

La verificación de revisiones (`data/definicion-piezas/resultados/revision-entrega-fusion.json`)
registra la fecha y la correspondencia entre el cuerpo inspeccionado de Culata
v3 y la copia de entrega. La comprobación se circunscribe a los cuerpos y
revisiones identificados en ese registro.

## Objetivos de aceptación y controles

Los límites completos y las cuotas de incertidumbre U están en los datos.
Se mide a referencia de 20 °C y se aplica banda de guarda: un intervalo
`[L; H]` acepta `L + U ≤ medida ≤ H − U`; un máximo acepta
`medida + U ≤ límite`. Sin medida física y U verificada no hay veredicto
de pieza conforme. La geometría CAD nominal no sustituye la metrología.

| Zona | Objetivo elegido | Control y parada |
| --- | --- | --- |
| Culata, inferior | Planitud global 0,05 mm y 0,02/100 mm; Ra ≤0,8 µm | Medición de plano y textura antes de reutilizarlo como referencia |
| Cierres y laterales | Cierres: planitud 0,03 y perfil respecto de A 0,05 mm; laterales: planitud 0,05, error de posición ±0,10 mm y Ra ≤1,6 µm | Comprobar relación entre referencias antes de invertir o terminar el lateral opuesto; aplicar la cuota de incertidumbre del criterio de laterales |
| Distribución | Perfil total 0,03 mm de las catorce caras parciales | Medir cada superficie respecto del sistema; no aceptar un alojamiento completo sin cierres |
| Guías y cajas | Ø6,000–6,010; Ø31,000–31,020; Ø35,000–35,020 mm; coaxialidad diametral 0,030; fondo ±0,03 mm; Ra ≤0,8 µm | Medición dimensional, eje y fondo anular antes de desbarbado y lavado |
| Limpieza final | Residuo extraíble ≤5 mg/culata y ≤3 mg/tapa; ninguna partícula metálica ≥100 µm ni otra ≥200 µm | Extracción y medida, blanco ≤10 %, recuperación ≥90 % y decaimiento ≤10 %, elegidos como criterios de estudio. Secado y películas requieren comprobación separada |

El Ra ≤0,8 µm queda en el plano inferior de culata y en guías y cajas. Para los
dos laterales de gases se aplica Ra ≤1,6 µm con cuota U ≤0,2 µm, según el
criterio confirmado por el usuario. Cierres, distribución y taladros de culata
conservan sus propios criterios.

La [ficha de tapa](definicion-tecnica-piezas.md#cobertura-de-las-143-caras-ligamentos-y-requisitos-completos-de-la-tapa)
reúne tolerancias, cuotas de incertidumbre y banda de guarda. La
[ruta de tapa](rutas-fabricacion.md#controles-de-parada-cuarentena-y-flujo-de-calidad-de-la-tapa-pc-tap-1-a-pc-tap-5)
describe la inspección y las auditorías de proceso.

## Suministro nominal y recepción

SUM-PF-01 especifica el suministro de estudio de PF-CUL-J. La
cualificación, los certificados y los ensayos del proyecto están
pendientes. Los
datos de suministro (`data/fabricacion/suministro-preformas.json`) conservan
la especificación completa y sus muestras; la
derivación de recepción (`data/definicion-piezas/resultados/suministro-preformas.json`)
relaciona zonas y reservas. La correspondencia EN y propiedades T5 se acuerdan
con el proveedor, sin atribuir mínimos T6 a T5. No se adopta un catálogo de defectos.

### Entregas y reserva de PF-CUL-J

El programa requiere **303.461 preformas admitidas a la ruta por año**
(`η = 0,9906` y reserva estadística fijados en [rendimiento de fabricación](rendimiento-produccion.md)).
La apertura BASE de referencia es de 235 jornadas productivas de 24 h
(5.640 h), con un consumo de **1.291,3 preformas/jornada** o 430,4 por
turno de ocho horas según `cadencia-objetivo.json#/cadencias`. El calendario
de expedición de terminado se gestiona aparte. El rendimiento interno
ya está incluido en el programa; el suministro debe cubrir por separado las
reposiciones por rechazo de recepción y las piezas sacrificadas, cuyo
volumen depende de los lotes reales.

La política de almacenamiento (`almacenamiento-preliminar.json#/politica_entrada_y_retornables`)
prevé 12 preformas por bastidor de entrada de
1,20 × 1,00 m, con altura cargada de hasta 1,50 m y 1 t bruta como
límite de diseño. La PF-CUL-J pesa nominalmente 15,4235 kg según el
volumen almacenado. La carga neta es de 185,082 kg por bastidor completo.
Confirmar tara, altura con separadores, centro de gravedad y compatibilidad
con horquillas, estantería y amarre. [Definición de PF-CUL-J](definicion-tecnica-piezas.md#ficha-de-culata)

**Plan de suministro de estudio:** cinco entregas por jornada productiva,
de **21–22 bastidores (252–264 preformas) por entrega**. Programar 107 o
108 bastidores diarios según el consumo, las existencias y el momento
previsto de liberación. Mantener la secuencia de entregas dentro de las
ventanas de muelle acordadas. La base comercial de una capa es de hasta
26 posiciones para la huella de 1.200 × 1.000 mm. Confirmar la
capacidad útil y el reparto de masa del vehículo concreto con el
bastidor. Un viaje con 26 bastidores completos de culata lleva 4,81 t
netas de piezas, a las que hay que sumar bastidores y separadores.
[Schmitz Cargobull S.CS UNIVERSAL](https://www.cargobull.com/en/products/curtainsider/curtainsider-semi-trailer/s-cs-universal) ·
[Nolan Transport, dimensiones de palé industrial](https://www.nolantransport.com/transport-warehousing-customs-supplychain-systems/transport/fleet-equipment/)

Con 26 plazas verificadas, se puede estudiar concentrar la carga en
cuatro entregas completas y una quinta de ajuste según saldo. Cuatro
entregas aportan 1.248 preformas y dejan un déficit medio de 43,3 por
jornada. El mínimo teórico anual de esta alternativa son 973 viajes
con 25.289 bastidores, antes de fracciones por lote de calidad,
reposiciones o muestras. El plan base de cinco ventanas permite
distribuir el trabajo de recepción y probar su capacidad de liberación.

| Cobertura de consumo | Preformas demandadas, redondeo superior | Bastidores | Plazas de preforma |
| --- | ---: | ---: | ---: |
| 1 jornada | 1.292 | 108 | 1.296 |
| 2 jornadas | 2.583 | 216 | 2.592 |
| 3 jornadas | 3.874 | 323 | 3.876 |

Reservar **108 bastidores liberados** como protección ante una jornada
productiva sin reposición liberada. Usar los otros 108 para el stock
de ciclo, con un objetivo superior de **216 bastidores** tras reponer.
Calcular las coberturas con el consumo anual dividido por 235 y
redondear por bastidor. Programar sobre el saldo de piezas conformes
y el tiempo hasta la siguiente liberación, con alerta si se prevé
consumir la jornada de reserva. Ante una interrupción, confirmar que
el lote sustituto puede entrar liberado en 24 h productivas. Si el
escenario exige dos jornadas de protección más una de ciclo, la
capacidad sube a 323 bastidores. [Reserva espacial y recepción](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)

### Recepción, liberación y retorno de los bastidores de culata

El lote de calidad se define por colada, revisión, modalidad y carga T5.
Un envío puede repartir o reunir lotes con su identidad conservada.
Asignar cada bastidor a un solo lote, registrar cantidades, pieza,
bastidor y albarán, y verificar la integridad de la carga al descargar.
Las preparaciones de CUL-R tienen su propio contador de estudio.

Pedir antes del envío el documento de inspección 3.1 y los informes
trazables de tratamiento, geometría, dureza y ensayos del lote. En
recepción, comprobar la correspondencia entre documentos y piezas y
completar las verificaciones requeridas en el [plan de aceptación](#lote-muestras-y-aceptación).
Los controles unitarios incluyen identidad, visual, geometría, tres
huellas HBW y penetrantes en superficies accesibles. El expediente
incluye tracción de una pieza del lote y examen interno en primera
pieza y una por lote según `suministro-preformas.json#/culata/integridad`.
Usar galgas solo si se cualifican para la característica, con su
incertidumbre. Acordar qué controles se hacen en origen y cuáles en
planta, con trazabilidad de los resultados. Calidad libera el lote
tras comprobar la conformidad con banda de guarda. Un resultado
pendiente o desfavorable retiene el lote, incluso si abarca varios
envíos. Solo el material liberado repone la reserva.

Separar vacíos de entrada, cargados y dañados. Al consumir las
preformas, identificar, contar e inspeccionar los bastidores y
separadores. Limpiar cuando proceda, separar los dañados y registrar
los aptos para devolución. En el siguiente vehículo de reposición,
tras descargar, devolver vacíos aptos disponibles al proveedor y
confirmar el intercambio en albarán. El objetivo es devolver un vacío por cada
bastidor recibido, con regularización de diferencias por viaje. Mantener
el circuito de retorno de preformas separado del de terminado
hasta acreditar compatibilidad. El parque de embalajes se calcula
cuando se conozca el tiempo de retorno, reinspección y recarga.

## Definición lateral adoptada para la culata

Se adopta PF-CUL-J, [preforma-culata-juntas.step](../data/cad/estudio/preforma-culata-juntas.step),
para CUL-01.3. Contiene íntegramente CUL-E-02 y conserva las demás reservas.
La definición de interfaces (`data/fabricacion/interfaces-laterales-culata.json`)
limita los 2 mm normales de reserva al pad X=−535,919…−103,919,
Z=7…53,5 mm y al disco Ø16 en X=−550, Z=30 de cada lado para el apoyo B.
El resto de F004/F251 y los rebajes R6 conservan el nominal colado.
Se mantiene la variación normal ±0,40 mm: 1,6 mm mínimos y 2,4 mm máximos
presupuestados, frente a 2,0 mm en el sólido nominal. En recepción se exige
reserva sobre toda la huella de junta y los discos B, no solo en el centro.
El margen de proceso se comprueba respecto del contorno de la junta; no
se admite que un desplazamiento de la reserva invada esa huella.

Fusion comprueba contención, reimportación y acceso. La variante de reserva
sobre las caras completas queda como antecedente de los ensayos anteriores.
Las propiedades, el material T5 y los controles de recepción siguientes se
conservan como especificación nominal. Coquilla, machos, suministro y
cualificación física pertenecen a la implantación industrial, fuera del TFG.

## Material, obtención y estado

| Preforma | Requisito del caso | Condición que aún debe demostrar el suministro |
| --- | --- | --- |
| Culata (PF-CUL-J) | AlSi7MgCu0.5 T5, fundición por gravedad. Se concreta como hipótesis coquilla metálica con machos. | Composición certificable y correspondencia EN; ciclo T5 y propiedades sobre zonas representativas de la pieza. No se adopta T6 ni se trasladan sus propiedades. |

La [definición de materiales](definicion-tecnica-piezas.md#correspondencia-de-la-aleación-de-culata-y-condición-t5)
conserva las equivalencias candidatas y la alternativa T6 sin aprobar. La
fuente nueva de aluminio solo lista lingote para refundición: no garantiza
una culata T5. Véanse las copias y límites en
el registro de fuentes (`data/fabricacion/fuentes/cierre-diseno/fuentes.json`).

Se eligen los siguientes **objetivos de compra del estudio**, sujetos a
viabilidad. No son propiedades medidas ni mínimos atribuidos a una norma:

| Característica | Culata T5 |
| --- | --- |
| Rp0,2 | ≥160 MPa |
| Rm | ≥200 MPa |
| Alargamiento | ≥1 % |
| Dureza de entrada | 65–100 HBW |

En culata, 160 MPa es dos veces el límite de presión media de estudio de
80 MPa. Esta relación no comprueba
plasticidad local, fatiga ni servicio. Rm, ductilidad y dureza son objetivos
adicionales elegidos: no se deducen de esa criba. No se infiere Rp0,2 de HBW.

## Geometría y variaciones

Las reservas de [preformas nominales](#preformas-nominales) y PF-CUL-J son la base de las variaciones y mínimos
siguientes. No son planos de coquilla o salidas.

| Zona | Variación de entrada admisible, mm | Reserva mínima a recepción, mm |
| --- | --- | --- |
| Culata, inferior y cierres | Suministro ±0,60 | 2,40 |
| Culata, planos de junta laterales F004/F251 | Suministro ±0,40 en planos; perfil ±0,50 en superficies conservadas | 1,60 en planos |
| Culata, guías | Prenúcleo ±0,35 y descentrado ≤0,30 | 0,85 |
| Culata, cajas | Prenúcleo ±0,10 y descentrado ≤0,10 | 0,30 |
| Culata, distribución parcial | Prenúcleo ±0,20 y descentrado ≤0,20 | 0,60 |

Son límites propios de entrada derivados del presupuesto ya elegido. Cada
partida se verifica por separado; su suma no permite compensar un prenúcleo
fuera de límite. Las cuotas de localización y transferencia quedan en el
proceso, además del saneado y acabado. El margen mínimo tras todas esas
partidas es 0,10 mm en cajas; no es una tolerancia adicional de suministro.

Para superficies conservadas se fija inicialmente una banda de perfil
±0,50 mm respecto al nominal, sin reducir la reserva de zonas mecanizadas
ni dar por validada la función de las cavidades. Los datos especifican
escaneado/CMM, alineamiento rígido con datums de proceso, control volumétrico
de prenúcleos inaccesibles y temperatura de referencia de 20 °C. El objetivo
de incertidumbre dimensional es U≤0,05 mm: una reserva mínima de 0,30 mm
exige una medida ≥0,35 mm con esa U, sin tomar una cara colada como datum preciso.

## Lote, muestras y aceptación

Un lote reúne una sola colada, revisión, modalidad y carga de tratamiento.
El pedido de estudio exige documento de inspección 3.1 de EN 10204, por
decisión propia, junto con informes dimensionales, tratamiento y END
trazables. El certificado solo no cualifica el suministro.

Documentación, identidad, visual, geometría y dureza se comprueban en todas
las piezas. En culata se elige una pieza sacrificable por lote T5, con
tracción en puente entre cámaras y zona maciza extrema; no se sustituyen
esas zonas por probetas coladas separadamente sin correlación. La extracción
requiere coordenadas y orientación registradas y método de probeta acordado.

Los datos fijan tres zonas de dureza por pieza, pads fuera del volumen
final, preparación sin piel/cascarilla y perfiles hacia núcleo en la
homologación. El método, su escala/carga, la geometría de probeta, la
incertidumbre y la representatividad se deben demostrar antes de aceptar.

La integridad se comprueba mediante visual y penetrantes en culata,
y examen interno por técnica cualificada.
Se prohíben indicaciones lineales interpretables como grietas/pliegues.
Como límites iniciales propios, la culata no admite poros resueltos >0,50 mm
en la zona de influencia de 2 mm de guías/cajas ni discontinuidades que
intercepten sus superficies finales; la resolución objetivo es ≤0,10 mm.
Estas cifras no se atribuyen a normas ni se presentan como técnicas ya
cualificadas. Una cobertura insuficiente obliga a técnica complementaria
o retención.

Se aplica banda de guarda con la U real de cada característica: máximo
`y + U ≤ T`, mínimo `y − U ≥ L` e intervalo `L + U ≤ y ≤ H − U`.
Sin método y U demostrados no se emite conformidad. Un fallo retiene el lote;
no se compensa con promedios ni con una sustitución silenciosa de muestra.
Después del primer saneado se inspeccionan referencias, defectos abiertos y
reserva antes del siguiente amarre.

Continúan faltando el acuerdo de propiedades T5,
los certificados, las piezas/probetas y la demostración de los
END. Impiden cualificar un suministro real; no dejan sin definir los
objetivos nominales y el procedimiento del caso. La retención funcional de
insertos y la validación térmica/fatiga del motor requieren sus propias
interfaces y no se obtienen de esta recepción de preformas.

Reproducción: `scripts/uv.ps1 run --locked python scripts/verificar_suministro_preformas.py`.

### Suministro y recepción nominal del cigüeñal (`CIG-R`)

La recepción del forjado `42CrMo4 +QT` (`1.7225`, masa nominal `30,413 kg`, preforma
`preforma-ciguenal-reservas-axiales.step`) se gobierna por colada única, revisión y
carga de tratamiento térmico bajo certificado de inspección `3.1` (`UNE-EN 10204:2006`)
e informes dimensionales, metalúrgicos y END trazables, sin que el certificado sustituya
a la comprobación física:

- **Material y tratamiento (`UNE-EN ISO 683-2:2019`):** verificación documental de colada y condición `+QT` del lote, más comprobación de dureza superficial al `100 %` en apoyos brutos tras limpieza de cascarilla (sin adoptar el `311/330 HB` de catálogo ToolGuide como límite contractual sin acuerdo con el forjador) y ensayo de tracción + metalografía sobre una pieza sacrificable por colada/carga térmica para comprobar homogeneidad de temple y revenido en núcleo y muñón.
- **Geometría y reservas (`UNE-EN 10243-1` como marco de forja en estampa):** comprobación por muestreo/escaneado o plantilla en recepción de las reservas mínimas de presupuesto frente a variaciones de entrada (`±0,30 mm` radiales/normales y `±0,10 mm` axiales como hipótesis exigida en apoyos, muñequillas, hombros, cono `F067` y acuerdos `R1,5`), ausencia de desplazamiento de matriz que invada los collares `Ø71 mm` o los planos de brazo, y verificación de masa nominal de lote.
- **Integridad superficial e interna:** inspección visual `100 %` y ensayo no destructivo por partículas magnéticas (MT) superficial e ultrasonidos (UT) volumétrico en zonas críticas (`CIG-1`, `CIG-2`, `CIG-3`, `CIG-4`), con rechazo automático ante grietas, pliegues de forja o discontinuidades internas que intercepten las superficies finales o el corredor de galerías `CIG-5`. Toda desviación en banda de guarda (`L + U ≤ y ≤ H − U`) retiene el lote en cuarentena sin liberación por promedio.

## Estado de las comprobaciones de rigidez

Las entradas de rigidez (`data/fabricacion/rigidez-amarres.json`), el
[cálculo reproducible](../scripts/calcular_rigidez_amarres.py) y sus
resultados (`data/definicion-piezas/resultados/rigidez-amarres.json`) sustituyen la
adopción anterior de UTIL-CUL-01. Son modelos, no ensayos.
Usan módulo hipotético de 70 GPa para aluminio,
sin atribuirlo a propiedades medidas T5.
La cuota es el 20 % de T−U, o del semiancho bilateral tras U: elección del
estudio, no exigencia universal. Equilibrio y reacciones positivas no prueban rigidez.

| Característica | Cuota |
| --- | --- |
| Planitud global del inferior | 0,009 mm |
| Planitud de cierres | 0,0052 mm |
| Planitud de laterales | 0,009 mm |

| Caso | Dictamen y causa que se conserva |
| --- | --- |
| UTIL-CUL-02 | No adoptado: el incremento de corte supera las cuotas de forma y abre contactos en cierres, laterales y guías. La precarga sola entra; añadir cuatro discos no resuelve el corte. La hipótesis coaxial de 1.000 N es distinta y tampoco se adopta |
| Elasticidad sólida de culata | Hay mallas auditadas, sin solución de corte acreditada ni comparación de deformaciones convergidas. No declara capacidad ni prueba imposibilidad de fabricación |

La auditoría de mallas (`data/definicion-piezas/resultados/mallas/export-calculix/auditoria-mallas-calculix.json`)
comprueba conectividades/jacobianos, no elasticidad ni independencia de malla.
El caso sólido (`data/fabricacion/deformacion-util-cul-02.json`) y su
resultado (`data/definicion-piezas/resultados/deformacion-util-cul-02.json`) conservan
precargas y reparto de corte supuesto. No hay repetibilidad ni medida de mesa,
uniones, rugosidad o módulo real. Una estación no representa todas las demás.
Estos antecedentes no encargan reanudar FEM ni condicionan el cierre nominal de culata.

## Alcance del cierre y reproducción

Los nominales y controles permiten estudiar el mecanizado; no resuelven
servicio del motor, retención de insertos, sellado, hidráulica o fatiga.
Planos de proveedor, capacidad de herramienta y cualificación física no se
presentan como obtenidos. La recepción exige demostrar sus métodos y su U.

Los diseños guardados están identificados en la [base CAD](../data/cad/README.md).
El código histórico que los construyó se conserva en Git. El cálculo siguiente
usa las mediciones guardadas y publica `estudio-fabricacion-calculos.json` en
SQLite. Su comprobación de huellas conserva como históricos los scripts de
Fusion retirados.

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_estudio_fabricacion.py
```

`--fusion-sha256` permite indicar la huella esperada de la medición. Por
omisión se calcula la huella del registro actual. Las capturas `*_fusion.py`
requieren una sesión de Autodesk Fusion con acceso a sus documentos.

Las mediciones de CUL-E-02 se conservan en
`data/definicion-piezas/resultados/radios-culata-fusion.json`. Los scripts
`representar_radios_culata.py` y `verificar_suministro_preformas.py` usan
los resultados guardados; no realizan una nueva medición en Fusion.

El registro de fuentes (`data/fabricacion/fuentes/estudio-fabricacion/fuentes.json`)
conserva páginas y pasajes. [Enerpac](https://www.enerpac.com/en-US/resources/education/the-321-locating-principle)
fundamenta localizar, apoyar y sujetar como funciones distintas.
[ISO 16232](https://www.iso.org/standard/70267.html) describe inspección de
partículas, pero no fija los límites de limpieza de estas piezas. Ninguna
de esas fuentes prescribe las hipótesis numéricas elegidas aquí.

## Fundamento consultado

- [Sargent, 2013, §3.2](https://informs-sim.org/wsc13papers/includes/files/027.pdf):
  adecuación al propósito y precisión requerida;
  PDF en el cuaderno C7 del almacén externo de fuentes.
- [Lee y Haynes, NIST, 1987](https://www.nist.gov/publications/finite-element-analysis-flexible-fixturing-system):
  fuerzas, áreas y condiciones de contacto en utillajes;
  [fuente conservada](../data/fabricacion/fuentes/cierre-diseno/nist-flexible-fixturing.html).
- [Guía de convergencia de Mechanical](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/wb_sim/ds_Convergence.html):
  refinamiento ligado a resultados seleccionados;
  [HTML conservado](../data/fabricacion/fuentes/planificacion-procesos/ansys-convergencia-adaptativa.html).
- [Complemento CoroPlus para Fusion](https://apps.autodesk.com/FUSION/en/Detail/HelpDoc?appId=5686383698852266117&appLang=en&os=Win64):
  integración y limitación para torneado;
  [HTML conservado](../data/fabricacion/fuentes/planificacion-procesos/coroplus-integracion-fusion.html).
