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

La entrada adoptada es
[preforma-ciguenal-reservas-axiales.step](../data/cad/estudio/preforma-ciguenal-reservas-axiales.step),
un forjado de estudio 42CrMo4 +QT con galerías y taladros de brida macizos.
Mide **732,7 × 156 × 160 mm** y pesa nominalmente **30,413 kg** a
`7.800 kg/m³`. El [sólido de referencia](../data/cad/Ciguenal.step) pesa
27,69 kg bajo la misma hipótesis. La diferencia excluye rebaba y variación
de forja. La [ruta](rutas-fabricacion.md#restricción-de-las-galerías) aplica
la concesión de las galerías.

El presupuesto de reservas (`results/fabricacion/presupuesto-reservas-ciguenal.json`) asigna `2,5 mm` radiales en los `5` apoyos (`Ø69 mm`) y `4` muñequillas (`Ø65 mm`, quedando `1,4 mm` de desbaste), `2 mm` radiales en brida (`Ø156 mm`) y nariz (`Ø36 mm`), `3 mm` axiales por extremo (`X = −659,7` y `+73 mm`, `2,75 mm` de desbaste), `0,5 mm` axiales en los `18` anillos de hombros/brida (`0,05 mm` de margen, agotado con `0,15 mm` de variación), `1,414 mm` normal en cono `F067`, `1 mm` axial en la zona muestreada de `F068` y `2,5515–4,7361 mm` normal muestreada en los `17` acuerdos `R1,5` (manteniendo sin reserva brazos, contrapesos y collares `Ø71 mm`). Resta variación de entrada, localización, distorsión, saneado y acabado (`buscar_contexto.py --leer results/fabricacion/presupuesto-reservas-ciguenal.json --pointer /`). Como marco de estudio se utiliza
[UNE-EN 10243-1:2000](https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/standard/UNE/N0023246)
para forja en estampa en caliente. La clasificación S3 es preliminar, por
caja CAD alineada. El ejemplo de la norma corresponde a otra pieza y queda
por identificar qué modifica la
[corrección AC:2005](https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/standard/UNE/N0034229).

Se prescinde de centros en los extremos porque el material eliminable de
2,75 mm no permite alojar un centrado con arrastre suficiente sin dejar
vestigio. Se crean tres pistas **Ø64,8 × 20 mm**, en el orden **X = −355,
−602 y −110 mm**, empezando sobre los apoyos brutos exteriores y trasladando
el apoyo a las pistas mecanizadas. Los 0,4 mm radiales hasta Ø64 se reservan
para distorsión (0,1 mm) y rectificado CBN (0,3 mm). La brida se refrenta
antes de taladrar. El recorrido ideal de broca en ese estado es de 19,771 mm,
con salida de 1 mm a diámetro completo. El barrido del soporte supuesto
queda libre en las diez posiciones. Falta verificar el útil.

Las mediciones, revisiones y huellas se consultan en
`data/definicion-piezas/resultados/`: `reservas-axiales-ciguenal-fusion.json`,
`reserva-nariz-ciguenal-fusion.json`, `acceso-rincon-nariz-ciguenal-fusion.json`,
`apoyos-preforma-ciguenal-fusion.json`, `apoyo-central-ciguenal-fusion.json`,
`secuencia-pistas-ciguenal-fusion.json`, `acceso-taladros-brida-fusion.json` y
`acceso-broca-brida-fusion.json`. Los ensayos de acceso de la preforma anterior
se interpretan con la revisión registrada. La contención BRep, incluso tras
reimportar el STEP adoptado, acredita el nominal y deja por verificar el
suministro, el mínimo de reserva y las trayectorias reales.

#### Comprobación geométrica de zonas difíciles y modelos mecánicos sin FEM

- El corredor de muela CBN Ø500 queda libre en el estado semiacabado
  `Ø64,8 / Ø60,8 mm`. Se requiere perfilar las esquinas a **R1,5** para
  conservar los acuerdos.
- El rincón F068–F069 requiere desbastar el anillo
  `X = [−76; −75] mm`, radios 18–30 mm, antes del acabado. El ensayo con
  radio de punta 0,20 mm es compatible con la arista de estudio
  ISO 13715 `[0,0; +0,20] mm`.
- El volteo nominal es Ø160 mm en el eje principal y **Ø248 mm en el eje
  de muñequilla**. A ambos hay que añadir el gálibo del amarre.
- El par estimado en `OP-40` es 177,59 N·m. El útil requiere **arrastre
  positivo o doble agarre sincronizado**. El contraste de flecha justifica
  la **luneta sobre la pista central** en `OP-30` y `OP-90`.

Consulta la geometría, las cargas y los supuestos en
`data/definicion-piezas/resultados/zonas-dificiles-ciguenal-fusion.json` y
`data/fabricacion/resultados/mecanica-ciguenal.json`. Los modelos son de
estudio. Sigue pendiente la comprobación con herramienta y útil reales.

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

La entrada nominal de culata es [PF-CUL-J](#definición-lateral-adoptada-para-la-culata). Deriva de `PF-CUL-02` y conserva sus reservas (`3 mm` normales en plano inferior `z = −3` y cierres `83,559146 mm`, prenúcleos coaxiales `Ø3 → Ø6 mm` en guías conservando exterior `Ø12`, `0,5 mm` radiales en cajas `Ø31/35`, `1 mm` radial en `14` superficies parciales `Ø9 → Ø11` de distribución, sustituyendo los `2 mm` laterales completos de `PF-CUL-02` por el pad y discos `B` de `PF-CUL-J`). Las superficies no mecanizadas conservan el nominal de referencia, sin escalar el cuerpo completo; llenado, fibra, integridad y variación de fundición requieren comprobaciones de suministro.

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

El planeado adoptado usa la fresa `RA200-114R38-13M` de las [rutas](rutas-fabricacion.md#ciclo-repetitivo-preliminar-de-la-tapa), sin modelo 3D exportado. La exclusión de `73,5 mm` alrededor de `JI1` toma como envolvente el DCX de catálogo (`63,5 mm` de radio), con la zapata R6 y `4 mm` de margen (`validacion-tapa.json#/fresa_planeado`). El [útil de estudio](#cierre-de-compatibilidad-de-fabricación) se comprueba en 3D contra el barrido continuo de la fresa y su árbol; quedan pendientes la retirada de material y la simulación CAM. En mandrinado (`tapa-mandrinado.stp` a `Ø6 mm`, `CXS-06-06 030TC05`), la envolvente `Ø32 mm` (`Ø40 mm` supuesta) guarda `7,072 mm` (`3,072 mm` vs `Ø40`) respecto a `JA1–JA3` (`63` poses discretas sin choque en la primera barra; quedan pendientes el barrido continuo CAM, la segunda barra y el portafresa real). Durante el traslado `JI1→JI2`, los apoyos `A1–A3`, `B` y `C` permanecen cargados bajo precarga unilateral (`1.125 N` mín. en `A1`, `≤ 66,31 MPa < 80 MPa`), pero el antecedente base (`amarres-tapa-culata-2026-11-07.json`) exigía la [revisión estabilizada](#auditoría-mecánica-del-amarre-base-colisiones-y-revisión-estabilizada) detallada abajo.

### Presupuesto de reservas y tolerancias HPDC de la tapa

El cálculo reproducible de propiedades másicas y reservas (`scripts/fabricacion/calcular_reservas_tapa.py`,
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
asimétrica `+1,10 / −0,40 mm`** sobre los `11,50 mm` (`s_min = 1,10 mm` desde datum `A`). El desglose por partidas (`results/fabricacion/presupuesto-reservas-tapa.json#/presupuesto_zonas_mm`) fija para **`TAP-1` junta axial** (`1,50 mm` nominal, variación `0,40`, localización `0,25`, alabeo `0,25`, saneado `0,20`, acabado `0,15`) un margen de **`0,25 mm`** y reserva mínima en recepción de **`1,10 mm`**, y para **`TAP-2` 7 taladros** (`1,50 mm` nominal radial, variación `0,25`, localización `0,25`, alabeo `0,20`, saneado `0,20`, acabado `0,20`) un margen de **`0,40 mm`** y reserva mínima de **`1,25 mm`**.

En recepción (`PC-TAP-1`), se exige **`s_min_medido − U ≥ 1,10 mm`** (`≥ 1,15 mm` con `U ≤ 0,05 mm`)
y prenúcleos `Ø7 ≤ 7,50 mm`, sin liberación por promedio de lote.

### Auditoría mecánica del amarre base, colisiones y revisión estabilizada

El modelo mecánico reproducible (`scripts/fabricacion/amarres/calcular_mecanica_tapa.py`,
`data/fabricacion/resultados/mecanica-tapa.json`) audita fuerzas de corte, equilibrio 6-DOF con
rozamiento, geometría BRep de zapatas en OpenCASCADE y flexión continua sobre **53 secciones
transversales OCCT** (`X = −349..173 mm`, `A = 2.719,1..9.306,0 mm²`,
`I_min = 1.155.828,7 mm⁴`, `I_media = 1.418.344,9 mm⁴`, `L = 522,0 mm`, `E = 70.000 MPa` supuesto):

1. **Fuerzas de corte y rigidez de barra (`ISO N1.3.C.AG`, sin medida en taller):** usando la lectura
   ToolGuide de `R245` (`15,2 kW`, `89,3 N·m` → `Fc_tang = 1.116,25 N` a `R = 80 mm`; la fresa Ø114
   adoptada se estima en `766 N` y su envolvente es menor, de modo que el equilibrio siguiente queda
   del lado conservador) y una banda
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
[derivar_preformas_fabricabilidad.py](../scripts/fabricacion/derivar_preformas_fabricabilidad.py).
CUL-E-01 añadió alojamientos y cajas; CUL-E-02 incorpora sus radios y llano.
Las caras Fxxx solo valen para la revisión medida.

Los antecedentes de fabricabilidad (`data/definicion-piezas/resultados/fabricabilidad-fusion.json`)
y las fuentes [FEUER y J-STAGE](../data/fabricacion/fuentes/preformas-fabricabilidad/)
conservan métodos, localizadores y límites, sin transferir resultados de probetas.

## Radios y llano de las cajas de culata

**CUL-E-02, revisión 1 de estudio** ([`culata-radios-estudio.f3d`](../data/cad/estudio/culata-radios-estudio.f3d), [STEP](../data/cad/estudio/culata-radios-estudio.step), `817` caras; contenido en `PF-CUL-02` sin alterar `CUL-E-01`) conserva ejes, cajas `Ø31/35` y fondos de `CUL-E-01` añadiendo `R0,08 mm` exterior (`≤ 0,100 mm`, `0,020 mm` de reserva) y `R0,02 mm` interior (`≤ 0,050 mm`). Fusion comprueba en las ocho cajas (`results/definicion-piezas/radios-culata-fusion.json`) un **llano nominal continuo de `0,400 mm`** (`≥ 0,350 mm`; escape `Ø31`: `r = 15,020–15,420 mm`, `38,252 mm²`; admisión `Ø35`: `r = 17,020–17,420 mm`, `43,279 mm²`), coaxialidad y normales en `16` puntos, sin verificar aún el apoyo ni la retención del inserto conjugado. Las longitudes axiales (`results/definicion-piezas/longitudes-cule02.json`) coinciden `< 0,001 mm` por familia (`11,424 / 5,641 mm` en escape y `11,847 / 1,048 mm` en admisión, medidas de sólido).

El acceso se repite en los ocho ejes (`vástago Ø5,8`, `portaherramientas Ø20`, cortador `R0,08` y discos `Ø12` libres frente a los diez localizadores/contrapuntos a `0,001 mm` numéricos, sin ser programa CAM ni holgura de proceso). Para recepción de interfaz (`data/fabricacion/radios-culata.json`), se exige `ancho medido − U ≥ 0,350 mm` (`U ≤ 0,010 mm`) y banda de guarda en perfiles de radio (AERA fundamenta fondo plano y pared recta, sin prescribir estas cotas ni demostrar capacidad real). La correspondencia con Culata v3 queda en `data/definicion-piezas/resultados/revision-entrega-fusion.json`.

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

El programa exige **303.461 preformas admitidas/año** ([rendimiento de fabricación](rendimiento-produccion.md)) en `235` jornadas de `24 h` (`5.640 h`): consumo de **`1.291,3` preformas/jornada** (`430,4` por turno; `cadencia-objetivo.json#/cadencias`), debiendo el suministro reponer aparte rechazos de recepción y muestras. La política de almacenamiento (`almacenamiento-preliminar.json#/politica_entrada_y_retornables`) fija `12` preformas por bastidor (`1,20 × 1,00 × ≤ 1,50 m`, `≤ 1 t` bruta, `185,082 kg` netos de `PF-CUL-J` a `15,4235 kg` [nominal](definicion-tecnica-piezas.md#ficha-de-culata); tara y centro de gravedad por confirmar).

El **plan de suministro** prevé `5` entregas/jornada de **`21–22` bastidores (`252–264` preformas)** (`107–108` bastidores/día dentro de las ventanas de muelle, en vehículos con hasta `26` plazas en una capa = `4,81 t` netas; concentrarlo en `4` cargas completas + `1` de ajuste implicaría mínimo `973` viajes/año y `25.289` bastidores antes de mermas; [Schmitz Cargobull](https://www.cargobull.com/en/products/curtainsider/curtainsider-semi-trailer/s-cs-universal) · [Nolan Transport](https://www.nolantransport.com/transport-warehousing-customs-supplychain-systems/transport/fleet-equipment/)).

El plan de coberturas (`303.461 / 235` redondeado por bastidor de `12` plazas) requiere **`1.292` preformas (`108` bastidores, `1.296` plazas)** para `1` jornada, **`2.583` (`216` bastidores, `2.592` plazas)** para `2` jornadas y **`3.874` (`323` bastidores, `3.876` plazas)** para `3` jornadas. Se reservan **108 bastidores liberados** de protección (ante `24 h` sin reposición) más `108` de ciclo (**`216` bastidores objetivo**, subiendo a `323` con `2` jornadas de protección; [reserva espacial](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)).

### Recepción, liberación y retorno de los bastidores de culata

Cada lote de calidad se define por colada, revisión, modalidad y carga T5, asignando cada bastidor a un solo lote y documentando antes del envío certificado `3.1` e informes de tratamiento, geometría, dureza y ensayos. En recepción (`CUL-R`), se comprueban identidad, visual, geometría, tres huellas HBW y penetrantes accesibles, más tracción de una pieza por lote y examen interno en primera pieza y una por lote (`data/fabricacion/suministro-preformas.json#/culata/integridad`), con galgas cualificadas y banda de guarda. Solo Calidad libera el lote para reponer la reserva (cualquier pendiente o fallo retiene el lote completo). Los bastidores vacíos aptos se inspeccionan, segregan de los dañados y se devuelven `1:1` en el vehículo de reposición en circuito separado del de terminado hasta dimensionar el parque con tiempos reales de retorno.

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

Reproducción: `scripts/uv.ps1 run --locked python scripts/fabricacion/verificar_suministro_preformas.py`.

### Suministro y recepción nominal del cigüeñal (`CIG-R`)

La recepción del forjado `42CrMo4 +QT` (`1.7225`, masa nominal `30,413 kg`, preforma
`preforma-ciguenal-reservas-axiales.step`) se gobierna por colada única, revisión y
carga de tratamiento térmico bajo certificado de inspección `3.1` (`UNE-EN 10204:2006`)
e informes dimensionales, metalúrgicos y END trazables, sin que el certificado sustituya
a la comprobación física:

- **Material y tratamiento (`UNE-EN ISO 683-2:2019`):** verificación documental de colada y condición `+QT` del lote, comprobación de dureza superficial al `100 %` en apoyos brutos tras limpieza de cascarilla (sin adoptar el `311/330 HB` de catálogo ToolGuide como límite contractual sin acuerdo con el forjador) y ensayo de tracción + metalografía sobre **cupón/probeta testigo de colada y carga térmica `+QT` aportada por el forjador dentro del certificado `EN 10204 3.1`**, sin consumir preformas admitidas en el flujo de planta. Si la cualificación o recepción exigiera seccionar una preforma completa para verificar homogeneidad en núcleo y muñón, se acota al número real de coladas/cargas con reposición del forjador y carga exclusiva en `OP-10`, **sin duplicar por analogía las `304` metalografías internas destructivas** de `OP-70/80` (`cierre-capacidad-u45.json`; en culata aparte rige `1` pieza testigo por lote T5 en `CUL-R` repuesta fuera de las `303.461` entradas).
- **Geometría y reservas (`UNE-EN 10243-1` como marco de forja en estampa):** comprobación por muestreo/escaneado o plantilla en recepción de las reservas mínimas de presupuesto frente a variaciones de entrada (`±0,30 mm` radiales/normales y `±0,10 mm` axiales como hipótesis exigida en apoyos, muñequillas, hombros, cono `F067` y acuerdos `R1,5`), ausencia de desplazamiento de matriz que invada los collares `Ø71 mm` o los planos de brazo, y verificación de masa nominal de lote.
- **Integridad superficial e interna:** inspección visual `100 %` y ensayo no destructivo por partículas magnéticas (MT) superficial e ultrasonidos (UT) volumétrico en zonas críticas (`CIG-1`, `CIG-2`, `CIG-3`, `CIG-4`), con rechazo automático ante grietas, pliegues de forja o discontinuidades internas que intercepten las superficies finales o el corredor de galerías `CIG-5`. Toda desviación en banda de guarda (`L + U ≤ y ≤ H − U`) retiene el lote en cuarentena sin liberación por promedio.

**Probeta de `OP-10`: trazabilidad y sensibilidad.** Supuesto adoptado: el
forjador aporta el cupón testigo de colada y carga `+QT` bajo el certificado `3.1`.
El certificado presupuestado por colada o carga no incluye el precio del cupón,
pendiente de oferta. Si en su lugar se sacrificase una preforma propia por colada
o carga (`suministro-preformas.json#/probeta_OP10_ciguenal`):

| Coladas o cargas al año | Preformas compradas si se reponen | Preformas añadidas, €/año: base (mín.–máx.) | Horas de `OP-10` | Margen de buenas si no se reponen | Probabilidad de cumplir con el rechazo puntual, sin reponer |
| ---: | ---: | ---: | ---: | ---: | ---: |
| `0` (adoptado) | `303.768` | `0` | `0` | `+50` | `83,34 %` |
| `1` | `303.769` | `131,63` (`98,71–156,71`) | `0,03` | `+49` | `82,87 %` |
| `152` | `303.920` | `20.007,76` (`15.003,92–23.819,92`) | `4,64` | `−100` | `3,05 %` |
| `304` | `304.072` | `40.015,52` (`30.007,84–47.639,84`) | `9,29` | `−251` | `< 0,001 %` |
| `608` | `304.376` | `80.031,04` (`60.015,68–95.279,68`) | `18,58` | `−552` | `≈ 0 %` |

Con reposición no cambia la carga de mecanizado: solo la compra y el tiempo de
`OP-10`. Sin reposición cada probeta ocupa una de las `303.206` entradas que caben
al takt (cota desfavorable) y desde `152` coladas deja de alcanzarse el objetivo;
con el límite superior de rechazo la probabilidad es prácticamente nula en todas
las filas. Las `304` coladas son la hipótesis de un lote por certificado: con
ellas la alternativa solo es admisible con reposición en compra.

## Estado de las comprobaciones de rigidez

Las entradas de rigidez (`data/fabricacion/rigidez-amarres.json`), el
[cálculo reproducible](../scripts/fabricacion/amarres/calcular_rigidez_amarres.py) y sus
resultados (`data/definicion-piezas/resultados/rigidez-amarres.json`) sustituyen la
adopción anterior de UTIL-CUL-01. Son modelos, no ensayos.
Usan módulo hipotético de 70 GPa para aluminio,
sin atribuirlo a propiedades medidas T5.
La cuota es el 20 % de T−U, o del semiancho bilateral tras U: elección del
estudio, no exigencia universal. Equilibrio y reacciones positivas no prueban rigidez.

Las cuotas de rigidez (`results/definicion-piezas/rigidez-amarres.json#/cuotas`) fijan `0,009 mm` en planitud global del inferior, `0,0052 mm` en planitud de cierres y `0,009 mm` en planitud de laterales. El dictamen conserva la no adopción de `UTIL-CUL-02` (el incremento de corte supera las cuotas de forma y abre contactos en cierres, laterales y guías; tampoco se adopta la hipótesis coaxial de `1.000 N`) y mantiene las mallas auditadas de elasticidad sólida de culata sin solución de corte acreditada ni comparación de deformaciones convergidas, lo que no declara capacidad ni prueba imposibilidad de fabricación.

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/rigidez-amarres.json --pointer /cuotas
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/longitudes-cule02.json --pointer /ejes
```

La auditoría de mallas (`data/definicion-piezas/resultados/mallas/export-calculix/auditoria-mallas-calculix.json`)
comprueba conectividades/jacobianos, no elasticidad ni independencia de malla.
El caso sólido (`data/fabricacion/deformacion-util-cul-02.json`) y su
resultado (`data/definicion-piezas/resultados/deformacion-util-cul-02.json`) conservan
precargas y reparto de corte supuesto. No hay repetibilidad ni medida de mesa,
uniones, rugosidad o módulo real. Una estación no representa todas las demás.
Estos antecedentes no encargan reanudar FEM ni condicionan el cierre nominal de culata.

## Cierre de compatibilidad de fabricación

Comprobaciones de `V300000` en `U-45` comercial sobre los sólidos del estudio
([script](../scripts/fabricacion/comprobar_compatibilidad_fabricacion.py),
`results/fabricacion/cierre-compatibilidad-fabricacion.json`). Son envolventes
y márgenes; no sustituyen CAM, útiles constructivos ni ensayos.

```powershell
.\scripts\uv.ps1 run --locked --group geometria python scripts/fabricacion/comprobar_compatibilidad_fabricacion.py
```

**A. Tiempo de `TAP-01` (`#/A_ciclo_TAP_01` y `balance-tapa.json#/analisis_riesgos_04_05`).** La solución verificada combina el arco abierto superior `R = 80,0 mm` con `CP1/CP2` como apoyos hidráulicos en la secuencia de carga (`+10 s` automáticos): `312,242 s` de ciclo, `313,442 s` de ocupación y `144,0 s` manuales, con **`5` centros (`320 m²`)**, **`3` operarios locales** y `11` equivalentes manuales en tapa (`580,995 s/pz`). A la cadencia de referencia (`303.461` entradas, `53,805 pz/h`, techo `333,202 s`) quedan `19,760 s` de ocupación antes del sexto centro y `26,616 s` manuales antes del cuarto operario local; a la de cierre (`303.768` entradas, `53,905 pz/h` brutos, techo `332,866 s`), `19,424 s` y `26,443 s`. La ocupación queda `0,616 s` bajo los `314,058 s` del DES vigente, que se conserva como cota superior. Las `144,0 s` manuales son `60` de carga y descarga, `30` de relevo `JA→JI1`, `30` de relevo `JI1→JI2` y `24` de palpado; en cada relevo el apriete entrante cierra antes de soltar y retirar el saliente. La solución exige que `CP1/CP2` no requieran intervención manual: una maniobra separada de `30 s` eleva `TAP-01` a **`6` centros (`384 m²`)** y **`4` operarios locales** (`174,0 s` manuales, `610,995 s/pz`), y `60 s` pasan además a `12` equivalentes.

**B. Envolventes de tapa (`#/B_tapa_envolventes`).** En mandrinado, la holgura
mínima es `2,12 mm` entre la barra `Ø10` y las zapatas `CP1/CP2`, cuyos ejes
quedan a `13,12 mm` del taladro; el cabezal `Ø32` medido en el STEP guarda
`7,07 mm` con `JA3` (`3,07 mm` si se usara la envolvente supuesta `Ø40`) y
`19 mm` con la preforma. En planeado con `RA200-114`, los apoyos quedan al menos
`5,5 mm` por detrás del plano de corte, `JI1` guarda `3,99 mm` radiales y `JI2`,
`35 mm`. La envolvente del árbol `BBT40-FMB38.1-60` (`R = 42,5 mm < 63,5 mm`)
se acota por inclusión y cota axial, no por sólido 3D completo.

El arco completo alrededor de `JI1` (`R = 73,5 mm`) no deja salida lateral para un brazo que sostenga ese apriete, y con arco abierto al mismo radio el brazo queda limitado a `11,9 × 20,0 mm` (`SF = 1,01`). El **arco abierto superior a `R = 80,0 mm`** (`10,0 mm` de extensión tras `JI1`, `balance-tapa.json#/mecanizado_arco_abierto_R80`) cubre el `100 %` de la junta (`2.243,717 mm` de avance) y deja sitio a los brazos del útil.

**Útil de estudio de `TAP-01` (`util-tap01-fusion.json` y `mecanica-tapa.json#/brazos_util_3d`).** La comprobación en Fusion sobre el STEP de la preforma girada `8°` monta los cinco brazos retráctiles (`JA1–JA3`, `JI1`, `JI2`), sus guías, los contrapuntos y los apoyos, y los enfrenta a la envolvente continua de la herramienta en los tres estados. No hay solape; la holgura mínima es `2,12 mm` en mandrinado (barra frente a `CP2`), `4,0 mm` en el planeado con `JI1` (guía de `JA1`) y `4,05 mm` en la pasada tras el traslado (guía de `JI1`). Las retiradas lineales, con `2 mm` de despegue y `85 mm` de carrera común, tampoco solapan (`2,0 mm` mínimos; `0,5 mm` en `JI2` sobre la junta bruta). El útil queda `2,36 mm` detrás del plano de rápidos `55,641 mm` y la preforma, `25 mm`. Los brazos de acero quedan así:

| Brazo | Sección, mm | Fuerza, N | Voladizo, mm | Von Mises, MPa | `SF` sobre `Rp0,2 = 650 MPa` | Flecha, mm |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `JA1` | `16 × 16` | `2.500` | `70,23` | `258,4` | `2,52` | `0,252` |
| `JA2` | `16 × 16` | `2.500` | `63,50` | `233,9` | `2,78` | `0,186` |
| `JA3` | `16 × 16` | `2.500` | `23,75` | `90,6` | `7,17` | `0,010` |
| `JI1` | `24 × 20` | `7.500` | `77,53` | `365,7` | `1,78` | `0,347` |
| `JI2` | `24 × 20` | `7.500` | `73,19` | `345,5` | `1,88` | `0,292` |

Las condiciones que debe cumplir el útil, como hipótesis del estudio sin modelo de proveedor, son:

- Caras de guía en `y = +182,5` (`JA1`), `−128,5` (`JI1`) y `−118,5 mm` (`JA2`, `JA3`, `JI2`), con retirada lineal de `85 mm` tras `2 mm` de despegue.
- `JI2` apoya sobre la junta ya planeada, `1,5 mm` por detrás del resto: la zapata necesita esa carrera.
- `CP1/CP2` como apoyos hidráulicos de émbolo `Ø12` (`≥ 20 mm` hasta el cuerpo) que sostengan `≥ 7.418 N`, bloqueados después de `JA1–JA3`.
- Secuencia: localizar en `A/B/C`, cerrar aprietes laterales y `JA`, bloquear `CP1/CP2` y mandrinar; cerrar `JI1` y retirar `JA`; planear; cerrar `JI2` y retirar `JI1`; pasada final y descarga.
- Enclavamiento: el husillo solo avanza con el brazo saliente retirado y presión confirmada en el entrante.

Quedan para oferta e implantación las bridas y apoyos hidráulicos concretos, la fatiga de los brazos y la simulación CAM con la fresa y el portafresa reales.

**C. `CUL-01.4` y alcance del puente de `37` centros (`#/C_culata_CUL_01_4` y `costes-maquinaria-cnc-v300000.json#/complementos_4_2a`).** En lo verificado en OCCT, la fresa esférica `Ø5`, la pinza `Ø12`, el porta `Ø50` y el husillo `Ø120` recorren las `14` caras `CUL-4` a `A = 0°` con al menos `28,2 mm` hasta travesaños, pilares y contactos, sin solape con `CUL-E-02` ni cambio de tiempo respecto a `CUL-01.3`. En el montaje de `CUL-01.3`, los cuerpos giratorios modelados quedan a `≤ 201,95 mm` del eje `A`, dentro de la [envolvente del puente](costes-fabricacion.md) de `240,83 mm`; con `VF-6/40` quedan `59,17 mm` en el origen de `Z` con la herramienta admisible más larga, y el apilado de fijación dispone de `19,44 mm` desde `z = 80,559 mm`, suficiente para `19,441 mm` de la solución estudiada y no para una zapata de `20 mm`. El cribado del puente con divisor `HRT450` en `37` centros (`439.470,78 €` CAPEX / `52.736,49 €/año` netos sin placa tras descontar `37` contrapuntos, o `541.633,69–556.106,77 €` CAPEX / `64.996,04–66.732,81 €/año` con placa opcional, excluidos en el bloque `4.2a` base) deja para oferta e implantación el perfil del apoyo izquierdo y sus accesorios, la masa e inercia de plato, puente y dos culatas, el par de indexado, las placas de unión y fijaciones reales y la elección de máquina por el proveedor.

**D. Equilibrado `OP-130` (`#/D_equilibrado_OP_130`).** Con el supuesto de
ligamento `≥ 8 mm` y densidad `7,8 g/cm³`, las galerías `CIG-5` permiten al
menos `64 mm` de profundidad desde el centro de cada arco. Exigiendo `8 mm` al
resto de caras excepto las dos laterales del contrapeso (`15,50 mm` de espesor
en bruto de forja), un taladro `Ø12 × 34,5 mm` comprobado a `0°`, `±15°` y
`±30°` aporta una cota superior geométrica individual de `1,91 kg·mm` (cilindro
de fondo plano, `~5 %` por encima de una punta de `118°`). En suma vectorial
estática sobre la ventana `±30°`, el mínimo garantizado a la fase más
desfavorable (`±30°/±150°`) es `1,65 kg·mm`, y dado que los contrapesos
superiores e inferiores ocupan planos axiales `X` distintos, el equilibrado en
dos planos requiere descomposición vectorial entre planos. Además, `Ø12` deja
solo **`1,75 mm` nominales de pared lateral** por lado sobre superficies
conservadas de forja (`L/t ≈ 20`), cota geométrica límite no validada frente a
tolerancia de forja, desvío de broca ni fatiga; como referencias conservadoras
ya calculadas en el registro, `Ø10` deja `2,75 mm` de pared (`1,34 kg·mm`) y
`Ø8` deja `3,75 mm` (`0,87 kg·mm`). El desequilibrio inicial de la forja no está
medido.

**E. Cabina de `SUP-03` (`#/E_cabina_SUP_03`).** Sobre el sólido real (refinando
la cota de caja envolvente de `36,50` y `16,693 mm` en
[costes de fabricación](costes-fabricacion.md#metrología-y-limpieza-de-sup-03)),
el cigüeñal cabe en `700 × 600 × 700 mm` inclinado `45°` en XZ con `60,5 mm` por
cara, o girado `38,5°` en planta (con giro axial de `39°` sobre su eje) con
`37,0 mm`. La `DJ-CC767` queda condicionada a que cuna, apoyos y boquillas
quepan en esa holgura; en caso contrario se requiere una cámara de mayor
dimensión útil.

**F. Muela y broca (`#/F_muela_y_broca`).** El barrido anular de muela `Ø500`
con acuerdo `R1,5` queda libre en los nueve muñones (valida la banda abrasiva y
acuerdos sin modelar brida ni buje). En `OP-60`, frente al antecedente de ensayo
de `135 mm` útiles (que interfería bajo el umbral geométrico estricto de
`137,628 mm` en `CIG-5-1`: `128,769 mm` en semiacabado + `3 mm` de salida +
`5,859 mm` de separación mínima del porta `Ø16 × 60 mm` a `33,964°`), la ruta
adopta **`140,0 mm` útiles** (`28,0×D` en `Ø5 mm`, `≥ 138 mm` requeridos),
obteniendo **`0,0 mm³` de solape** (`2,372 mm` de margen sobre el umbral,
`sin_choque_adicional: true`) en las cuatro galerías `CIG-5`. Con `518,55 mm` de
recorrido total (`27,77 s` nominales a `80 m/min` y `0,22 mm/rev`), mantener los
`3` centros compartidos `OP-60/110` (`173,39 s/pz` frente al techo VDI de
`199,921 s/pz`, `26,531 s/pz` de holgura) exige refrigeración interior
obligatoria y avance compatible con `t_taladrado ≤ 54,30 s` (`f ≥ 0,113 mm/rev`
a `vc = 80 m/min`, o `vc = 60 m/min` con `f = 0,15 mm/rev` → `199,92 s/pz`),
pasando a `4` centros si `f = 0,11 mm/rev` (`201,16 s/pz`) o con taladro piloto
separado (`211,92 s/pz`); vida de herramienta y coste específico de la broca
`28×D` quedan sin tarifa en el Bloque 4.4 (`ruta-tiempos-ciguenal.json#/contraste_op60_28xd_y_compartido_op110`).

### Equipos condicionales y de reserva (`OP-95` y `OP-20-RES`)

- **`OP-95` (Superacabado condicional, `costes-consolidados-v300000.json#/incertidumbres_criticas/opciones_condicionadas_y_fiscales/op95_superacabado_condicional`):** no se activa en la inversión base porque `OP-90` presupuesta `Ra ≤ 0,25 µm` en un solo reglaje; si `PC-CIG-6` detecta `Ra > 0,25 µm` con diámetros en cota, añade una estación por piedra/cinta (`88.586,89 €` CAPEX / `10.630,43 €/año` al `12 %` LIS) con **`~35–45 s/pieza`** (`1` unidad cubre hasta el `100 %` del flujo sin consumir los `0,30 mm` ni duplicar `OP-90`). En planta ya reserva una bahía de **`42,25 m²` (`6,5 × 6,5 m`)** entre `OP-90` y `OP-100`; su impacto humano (`~10–15 s/pz` de atención si se activa) supone `< 0,03` equivalentes con tasa de repaso `≤ 10 %` (absorbible por polivalencia `CIG`) y hasta `0,18–0,26` equivalentes si se aplicase al `100 %`.
- **`OP-20-RES` (Torno de pistas en reserva fría `N − 1`):** excluido de la inversión base (`104.995,00 €` CAPEX base / **`12.599,40 €/año`**, más **`+27.959,76–28.880,15 €`** / `3.355,17–3.465,62 €/año` en `complementos_4_2a` si se equipa `SRP-2`, luneta hidráulica y extractor), cuenta con **`54,53 m²`** reservados (`ST-30L` en celda `RES-*`). En estado nominal pasivo no modifica el ciclo ni añade operarios (**`0 s/pz`** y **`0` personas**, manteniéndose el único torno activo de `OP-20` al `82,50 %`); ante indisponibilidad prolongada de `OP-20` (un fallo de `2.687,07 s` en `contraste-tornos-op20.json` acumula `43` piezas de déficit con `1` torno frente a `3` con `2`), absorbe la parada sin duplicar plantilla fija si opera por reasignación temporal de `OP-20-1`.

### Condiciones que solo cierra la implantación

| Condición pendiente | Resultado académico que depende de ella |
| --- | --- |
| Ensayos de corte (`TCEX 1125`, `RCKT`, `CoroDrill 865` `140 mm (≥ 138 mm)` en `42CrMo4 +QT`, `UT-CUL-P31/P35`) | Tiempos de ciclo, vida de herramienta, parques de mecanizado (`3` vs `4` `OP-60/110`) y consumibles. |
| Cualificación de preformas, metalurgia y pared lateral de `OP-130` (`Ø12` vs `Ø10/Ø8`) | Sobremedidas, masas, desequilibrio inicial, capacidad de equilibrado en 2 planos sin rotura lateral, rendimiento `0,9906` y precio de preforma. |
| Inducción, revenido, rectificado `CBN` y `OP-95` | Dureza, alabeo, `Ra` del cigüeñal y uso real de `OP-95`. |
| Validación funcional del motor y de `CIG-5` (caudal y fatiga) | Concesión de cuatro taladros rectos sin tapones. |
| Oferta e ingeniería de útiles: bridas y apoyos hidráulicos de `TAP-01`, fatiga de brazos, puente (`37` uds.) y apoyo exterior | Amarres supuestos, `5` centros y `3` operarios locales de `TAP-01` y `45` `CUL-01`. |
| Homologación de lavado y limpieza `ISO 16232` | Ciclos y número de lavadoras, carga de `SUP-03` y aceptación por residuo. |
| Ofertas OEM e instalaciones | Envolventes de máquina y cabina, superficie, inversión y acometidas. |

## Alcance del cierre y reproducción

Los nominales y controles permiten estudiar el mecanizado; no resuelven
servicio del motor, retención de insertos, sellado, hidráulica o fatiga.
Planos de proveedor, capacidad de herramienta y cualificación física no se
presentan como obtenidos. La recepción exige demostrar sus métodos y su U.

El útil de `TAP-01` se reconstruye en Fusion con
`scripts/definicion_piezas/fusion/evaluar_util_tap01_fusion.py` y su salida se
registra con `registrar_util_tap01.py`.

Los diseños guardados están identificados en la [base CAD](../data/cad/README.md).
El código histórico que los construyó se conserva en Git. El cálculo siguiente
usa las mediciones guardadas y publica `estudio-fabricacion-calculos.json` en
SQLite. Su comprobación de huellas conserva como históricos los scripts de
Fusion retirados.

```powershell
.\scripts\uv.ps1 run --locked python scripts/fabricacion/calcular_estudio_fabricacion.py
```

`--fusion-sha256` permite indicar la huella esperada de la medición. Por
omisión se calcula la huella del registro actual. Las capturas `*_fusion.py`
requieren una sesión de Autodesk Fusion con acceso a sus documentos.
Si el repositorio está en otra ubicación, define `TFG_ROOT` con la ruta
absoluta de su raíz en el entorno del proceso que ejecuta la captura.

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
