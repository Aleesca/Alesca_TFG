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
Después comprobar acceso, estabilidad y contacto;
solo entonces adoptar condiciones y tiempos en el modelo de planta. Si una
comprobación esencial falla, revisar proceso/amarre; si depende de un dato
inaccesible, reformular o limitar la conclusión. No reducir cargas ni cuotas para cumplir.

## Preforma nominal de cigüeñal

La entrada adoptada es
[preforma-ciguenal.step](../data/cad/estudio/preforma-ciguenal.step),
un forjado de estudio 42CrMo4 +QT con galerías y taladros de brida macizos.
Mide **732,7 × 156 × 160 mm** y pesa nominalmente **31,375 kg** a
`7.800 kg/m³`. La diferencia con el [sólido de referencia](../data/cad/Ciguenal.step)
excluye rebaba y variación de forja. La [ruta](rutas-fabricacion.md#restricción-de-las-galerías)
aplica la concesión de las galerías. El sólido lleva 1° de salida en los brazos, pero no radios de forja
ni línea de rebaba; la [definición de las preformas](definicion-preformas.md#qué-cambia-en-el-cigüeñal)
explica por qué se admiten en la entrega.

El presupuesto de reservas (`results/fabricacion/presupuesto-reservas-ciguenal.json`)
asigna `2,5 mm` radiales en los `5` apoyos (`Ø69 mm`) y `4` muñequillas
(`Ø65 mm`), `2 mm` radiales en brida (`Ø156 mm`) y nariz (`Ø36 mm`), `3 mm`
axiales por extremo (`X = −659,7` y `+73 mm`), `1,5 mm` axiales en los anillos
de hombros y brida y en `F068`, y `1,414 mm` normal en el cono `F067`. Los acuerdos `R1,5` llevan la reserva normal medida
sobre el sólido. Brazos, contrapesos y collares `Ø71 mm` quedan sin reserva.
De cada reserva se restan la variación de entrada, la localización, la
distorsión, el saneado y el acabado, según la
[guía de diseño para forja de la FIA](https://www.forging.org/Common/Uploaded%20files/Design%20Engineering%20Center/Product%20Design%20Guide%20for%20Forging.pdf);
la reserva axial de hombros es la más ajustada. La variación de longitud es la del grado E de la norma, con
cotas desde `X = −355`. Como marco de estudio se utiliza
[UNE-EN 10243-1:2000](https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/standard/UNE/N0023246)
para forja en estampa en caliente. La clasificación S3 es preliminar, por
caja CAD alineada. El ejemplo de la norma corresponde a otra pieza y queda
por identificar qué modifica la
[corrección AC:2005](https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/standard/UNE/N0034229).

La forja recibe en `OP-15` un punto por extremo sobre su
[eje de masas](definicion-preformas.md#centrado-por-masas-en-op-15); el resto que deja se admite en la entrega.
Se crean tres pistas **Ø64,8 × 20 mm**: **X = −602 y −110 mm** entre puntos y **−355 mm** con amarre en las dos
anteriores. La secuencia sin centros, **−355, −602 y −110 mm** empezando sobre los apoyos brutos exteriores, queda como
respaldo si para `OP-15`; en ella se traslada
el apoyo a las pistas mecanizadas. Los 0,4 mm radiales hasta Ø64 se reservan
para distorsión (0,1 mm) y rectificado CBN (0,3 mm). La brida se refrenta
antes de taladrar y la broca sale 1 mm a diámetro completo. El barrido del
soporte supuesto no encontró interferencias. Falta verificar el útil.

Las mediciones, revisiones y huellas se consultan en
`data/definicion-piezas/resultados/`: `definicion-preformas-fusion.json` y, de la preforma anterior,
`reservas-axiales-ciguenal-fusion.json`,
`reserva-nariz-ciguenal-fusion.json`, `acceso-rincon-nariz-ciguenal-fusion.json`,
`apoyos-preforma-ciguenal-fusion.json`, `apoyo-central-ciguenal-fusion.json`,
`secuencia-pistas-ciguenal-fusion.json`, `acceso-taladros-brida-fusion.json` y
`acceso-broca-brida-fusion.json`. Los ensayos de acceso de la preforma anterior
se interpretan con la revisión registrada. La contención BRep, incluso tras
reimportar el STEP adoptado, acredita el nominal y deja por verificar el
suministro, el mínimo de reserva y las trayectorias reales.

#### Comprobación geométrica de zonas difíciles y modelos mecánicos

- El corredor de muela CBN Ø500 se comprobó sobre el estado semiacabado
  `Ø64,8 / Ø60,8 mm`. Se requiere perfilar las esquinas a **R1,5** para
  conservar los acuerdos.
- El rincón F068–F069 requiere desbastar el anillo
  `X = [−76; −75] mm`, radios 18–30 mm, antes del acabado. El ensayo con
  radio de punta 0,20 mm es compatible con la arista de estudio
  ISO 13715 `[0,0; +0,20] mm`.
- Al volteo nominal de cada eje hay que añadir el gálibo del amarre.
- Por el par estimado en `OP-40`, el útil requiere **arrastre positivo o
  doble agarre sincronizado**. El contraste de flecha justificó la **luneta
  sobre la pista central** en `OP-30` y `OP-90`.

Consulta la geometría, las cargas y los supuestos en
`data/definicion-piezas/resultados/zonas-dificiles-ciguenal-fusion.json` y
`data/fabricacion/resultados/mecanica-ciguenal.json`. Los modelos son de
estudio. Sigue pendiente la comprobación con herramienta y útil reales.

### Alcance del cierre nominal de culata

El usuario limita ese cierre a geometría, operaciones, amarre conceptual,
controles y tiempos para dimensionado y simulación. No exige cargas, rigidez
ni estructuras. Los resultados mecánicos anteriores conservan su alcance:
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
los amarres.

## Preformas nominales

La [definición geométrica de las preformas](definicion-preformas.md) recoge, zona por zona, cómo se forma cada rasgo, qué lo retira y qué fuentes respaldan cada decisión.

La entrada nominal de culata es [PF-CUL-J](#definición-lateral-adoptada-para-la-culata). Deriva de `PF-CUL-02` y conserva sus reservas (`3 mm` normales en plano inferior `z = −3` y cierres `83,559146 mm`, guías macizas que se taladran a `Ø6 mm` conservando el exterior `Ø12`, `0,5 mm` radiales en cajas `Ø31/35`, `1 mm` radial en `14` superficies parciales `Ø9 → Ø11` de distribución, sustituyendo los `2 mm` laterales completos de `PF-CUL-02` por el pad y discos `B` de `PF-CUL-J`). Las superficies no mecanizadas conservan el nominal de referencia, sin escalar el cuerpo completo; llenado, fibra, integridad y variación de fundición requieren comprobaciones de suministro.

Fusion comprueba un sólido por preforma, contención completa de la entrega
y diferencia booleana de material positivo. Los STEP se reimportan y se
comparan en ambos sentidos. Los F3D y STEP están en
[data/cad/estudio](../data/cad/estudio/).

Los balances geométricos de masa (`data/definicion-piezas/resultados/estudio-fabricacion-calculos.json`)
usaron densidades hipotéticas sobre `PF-CUL-02` y `CUL-E-01`: no son masas
máximas de lote ni se usan para manutención.

Para cada reserva se exige `s − variaciones − saneado − acabado ≥ 0`.
Las partidas son distintas y se suman en peor caso. Por ejemplo, la caja
dispone de 0,5 mm radiales: 0,10 de variación del prenúcleo, 0,10 de
descentrado, 0,05 de localización, 0,10 de saneado y 0,05 de acabado dejan
margen positivo. Son presupuestos impuestos al estudio, no capacidad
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
| Culata | A: plano inferior en tres contactos; B: dos contactos en un costado; C: contacto longitudinal. En cierres, laterales y distribución B apoya siempre en el costado −Y; en guías y cajas, en el lateral terminado +Y. Precargas por montaje en `estudio-fabricacion.json#/culata_util` | Palpar cámaras y corregir origen antes de tratar una cara colada como precisa. No apoyar bocas, fondos ni caras parciales; en los dos planeados ningún apriete ocupa la cara; verificar la referencia tras cada cambio de bridas |
| Tapa | A/B/C en disposición 3-2-1 sobre caras de entrada; tres aprietes de 2.500 N para los siete taladros. Para planear se sustituyen por uno de 7.500 N, desplazado después para terminar su huella | Mantener A/B/C en el traslado. Sin empuje hacia A existe separación del modelo. Los apoyos no ocupan junta ni taladros; los aprietes sí ocupan junta y no pueden atravesarse con la fresa |

Las posiciones de los aprietes que se apartan de los contactos ideales están en
`culata_util.bridas_reales`, y ninguno de esos montajes lleva apriete primario
opuesto:

- **Plano inferior:** las bridas aprietan en resaltes del flanco de cierres, uno
  junto a cada apoyo, porque enfrente de los apoyos ocuparían la cara que se mecaniza.
- **Cierres:** tres bridas bajas de `3.500 N` sobre el ala inferior, por debajo del corte. Los topes y
  empujes laterales (`3.000 N`) se llevan casi a los extremos de la culata sobre montantes abatibles
  (`eje Ø16 en Z = −19 mm`) para aguantar el giro que provoca el desbaste. Este montaje toma la carga
  tangencial y el par del [desbaste elegido](rutas-fabricacion.md#culata) junto con una **hipótesis
  conservadora de diseño** de `600 N` para la fuerza axial de la `CoroMill 245` (`κ_r = 45°`, plaquita
  `R245-12 T3 E-AL H10` con desprendimiento `+15°` en [Sandvik Coromant](https://www.sandvik.coromant.com/es-es/knowledge/materials/specific-cutting-force),
  `estudio-fabricacion.json#/culata_util/bridas_reales/CUL cierres/carga`): en `κ_r = 45°` se igualan
  las proyecciones radial y axial y las componentes axiales de los filos en corte se suman, pero Sandvik
  no publica una relación `Fa/Fc` medida para `AlSi7MgCu0.5 T5`, por lo que `600 N` queda pendiente de
  confirmación con dinamómetro o prueba de corte. Los demás montajes conservan la hipótesis común de
  `300 N` (pendiente también de validación para `Ø25` y `Ø63`); el límite axial de despegue con factor `2`
  de cada montaje se publica en `estudio-fabricacion-calculos.json#/util_culata/fases`. Elevar el
  apriete bajo a `3.500 N` mantiene el equilibrio unilateral sin modificar el avance de `CUL-01.2`.
- **Laterales y distribución:** un marco superior de una pieza lleva las tres bridas
  verticales (`2.500 N`), dos topes en el costado `−Y` y dos palancas de empuje en el `+Y`
  (`2.500 N` en `Z = 76,75 mm`, eje en `Z = 94,5 mm` y cilindro lateral en `Z = 110 mm`). Topes,
  palancas y montantes abatidos (`Z ≤ 1 mm`) se ajustan en Fusion para cumplir el **criterio de holgura
  mínima de `4,0 mm`** respecto al plato `Ø63` (supuestos de estudio de `±0,50 mm` para perfil colado,
  `±0,50 mm` para útil/bisagras y `±0,50 mm` para herramienta/reglaje, más `2,50 mm` de margen de viruta
  y aproximación), con medición por maniobra en pasada, entrada, retirada y giro `±90°` registrada en
  `estudio-fabricacion.json#/culata_util/marco_superior/holguras_fusion_por_maniobra_mm`. Así una sola
  sujeción sirve para los dos laterales y las catorce caras de distribución, sin retirar topes ni cambiar
  de referencia.

El marco cierra sobre los cierres terminados y solo entonces se sueltan las bridas
bajas. El [cálculo de amarres](../scripts/fabricacion/amarres/calcular_amarres_estudio.py)
(`estudio-fabricacion-calculos.json#/util_culata`) comprueba:

- las seis reacciones con factor 2, sin que se despegue ningún contacto;
- el momento del relevo, con ambos juegos de bridas cerrados;
- la raíz de cada saliente de la pieza, como voladizo nominal frente al `Rp0,2`
  objetivo de compra (en `CUL inferior`, la tercera brida apoya sobre la zona de `7 mm`, quedando
  el espesor de `4 mm` solo en el borde exterior);
- los largueros del marco (`S355`) y los montantes abatibles, con el límite elástico dividido por dos;
- las piezas auxiliares del útil (`#/util_culata/piezas_util`): bisagras y bulones en acero aleado
  `42CrMo4 +QT` (`EN ISO 683-2`, `Rp0,2 ≥ 900 MPa` para `d ≤ 16 mm`): `Ø16` en montantes abatibles con
  tope mecánico a `35 mm` del eje (comprobado tanto a doble cortadura `EC3` como bajo la cota puntual
  `L/4`) y `Ø12` en bridas bajas bajo carga de fulcro (comprobado bajo reparto `EC3` en la horquilla; la
  cota puntual `L/4` se registra aparte y exigiría cubo repartido en toda la luz, bulón `Ø14` o la brida
  compacta autocontenida `Roemheld B1.827`), fijación de las cuatro esquinas del marco (modelo 3D y cálculo
  resistente `VDI 2230` sobre referencia `4 × M10` clase `10.9`, penetración `28 mm`; para cumplir el
  tiempo de descarga inversa en [rutas](rutas-fabricacion.md#culata) se requieren amarres rápidos de
  alta capacidad —punto cero o tracción hidráulica `≥ 10 kN` por esquina en maquinaria especial y auxiliares, pendientes de
  oferta y actualización CAD—, descartando cierres ligeros de cuarto de vuelta), placas de extremo fijadas
  al puente (`4 × M10` clase `10.9` en `Y = ±65 mm` + dos pasadores `Ø8`), bases de los apoyos `A`
  (`4 × M6` clase `10.9`, zapata `Ø12 × 20` a compresión y pandeo), palancas laterales y ejes `Ø10`, y las
  presiones nominales de los cilindros seleccionados.

Como selección de catálogo verificada en presión nominal (pendiente de oferta constructiva, pérdidas de
carga, regulación independiente y plano hidráulico de detalle), se adoptan cilindros roscados
[Roemheld B1.4301 `1431001`](https://ws.roemheld.de/en/products/threaded-body-cylinders~psZoNbLE37wE)
(`M24×1,5`, `L = 37 mm`, `10 kN` a `500 bar`) en las cinco posiciones del marco, cilindros compactos
[Roemheld `B1.827` tamaño 2](https://roemheld.pl/wp-content/uploads/2019/11/B1827_en_0823.pdf#page=3)
(palanca corta, `4,5 kN` a `250 bar`, alcance de palanca pendiente de confirmación) en las tres bridas
bajas y [Roemheld `1430101`](https://ws.roemheld.de/en/download/l07Gd8mKym?filename=B14301_EN_1106.PDF)
(`M20×1,5`, collarín `Ø29 mm`, `L = 27 mm`, `5,6 kN` a `500 bar`, requiriendo ampliar el alojamiento
conceptual `Ø26 mm` del empujador longitudinal o sustituirlo por cartucho empotrado en oferta) en los
empujadores de cierres y axial. La toma rápida del marco usa cara plana `ISO 16028`
([Roemheld `F9.430`](https://ws.roemheld.de/en/download/AaO2PgGKmJ?filename=F9430_EN_0318.PDF) o
[CEJN serie 265](https://www.cejn.com/globalassets/documents/brochures/hydraulic-products/hyd_prd-en.pdf), `500 bar`),
y el giro `±90°` se resuelve con bucle guiado de manguera `DN 6` de radio mínimo `50 mm`
([Parker `462TC-4`](https://www.parker.com/content/dam/Parker-com/Literature/Polymer-Hose-Division-Europe/Catalogs/4400_Rubber-Hydraulic/Parker-Hydraulic-Hoses--Fittings-and-Equipment-Catalogue-CAT_4400_UK.pdf) o
[Manuli `H01126006`](https://www.manuli-hydraulics.com/wp-content/uploads/2024/09/Hydraulic-Hoses-V2-1.pdf)),
con alternativa de junta rotativa [Roemheld `F9.280`](https://ws.roemheld.de/fr/download/loKQQ22K5d?filename=F9280_EN_0625.PDF)
por el paso central `Ø190,5 mm` del `HRT450`. Ninguna de estas comprobaciones incluye concentraciones de
tensión ni fatiga; los pasadores `Ø8`, el brazo real de la brida baja, la soldadura del tope del montante,
los cierres rápidos de alta capacidad del marco, los racores y el recorrido físico de mangueras quedan
pendientes de oferta.

Cada huella, Ø12 salvo las Ø8 del eje longitudinal de la tapa, debe estar
contenida en su cara y su zapata exterior de 20 mm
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

El planeado adoptado usa la fresa `RA200-114R38-13M` de las [rutas](rutas-fabricacion.md#ciclo-repetitivo-preliminar-de-la-tapa), sin modelo 3D exportado. La exclusión de `73,5 mm` alrededor de `JI1` toma como envolvente el DCX de catálogo (`63,5 mm` de radio), con la zapata R6 y `4 mm` de margen (`validacion-tapa.json#/fresa_planeado`). El [útil de estudio](#cierre-de-compatibilidad-de-fabricación) se comprobó en 3D contra el barrido continuo de la fresa y su árbol; quedan pendientes la retirada de material y la simulación CAM. En mandrinado (`tapa-mandrinado.stp` a `Ø6 mm`, `CXS-06-06 030TC05`), las poses discretas de la primera barra no chocaron con `JA1–JA3`; quedan pendientes el barrido continuo CAM, la segunda barra y el portafresa real. Durante el traslado `JI1→JI2`, los apoyos `A1–A3`, `B` y `C` permanecieron cargados dentro del límite de `80 MPa`, pero el amarre base (`amarres-tapa-culata-2026-11-07.json`) exige la [revisión estabilizada](#auditoría-mecánica-del-amarre-base-colisiones-y-revisión-estabilizada) detallada abajo.

### Presupuesto de reservas y tolerancias HPDC de la tapa

El cálculo reproducible de propiedades másicas y reservas (`scripts/fabricacion/calcular_reservas_tapa.py`,
`results/fabricacion/presupuesto-reservas-tapa.json#/propiedades_fisicas_AC46000`) mide
masas, centro de gravedad y arranque de viruta sobre los STEP de estudio
(`AC-46000`, densidad nominal `2,75 kg/dm³`).

La consulta directa de **UNE-EN ISO 8062-3:2023 (`N0072273`)** para la mayor dimensión
(`566,90 mm`, tramo `> 400..630 mm`) fija como referencia general de fundición a presión en
aleaciones ligeras `DCTG 9 = 3,6 mm` / `DCTG 10 = 5,0 mm` (Anexo A.1), planitud `GCTG 3 = 0,9 mm`
(`> 300..1000 mm`, Anexo A.3 / Tabla 9) y sobrematerial `RMAG D = 1,5 mm` (Anexo B.1 / Tabla 12),
limitando la pasada nominal a `≤ 1,5 mm` para no perforar la piel densa superficial HPDC.
Para el espesor de pared (`11,50 mm` brutos en junta, tramo `> 10..16 mm`), el capítulo 9
incrementa la clase en +1 hasta `DCTG 10 = 2,2 mm`: con disposición simétrica (`±1,10 mm`),
el extremo inferior (`10,40 mm`, reserva `0,40 mm`) no garantizaría el saneado completo tras
localización y planitud, por lo que **conforme a §7.2 Nota 4 se especifica disposición
asimétrica `+1,10 / −0,40 mm`** sobre los `11,50 mm` (`s_min = 1,10 mm` desde datum `A`). El desglose por partidas (`results/fabricacion/presupuesto-reservas-tapa.json#/presupuesto_zonas_mm`) fija para **`TAP-1` junta axial** (`1,50 mm` nominal, variación `0,40`, localización `0,25`, alabeo `0,25`, saneado `0,20`, acabado `0,15`) una reserva mínima en recepción de **`1,10 mm`**, y para **`TAP-2` 7 taladros**, en la boca de junta (`1,00 mm` nominal radial, variación `0,30`, localización `0,20`, saneado `0,20`, acabado `0,20`), una reserva mínima de **`0,70 mm`**.

En recepción (`PC-TAP-1`), se exige **`s_min_medido − U ≥ 1,10 mm`** (`≥ 1,15 mm` con `U ≤ 0,05 mm`)
y prenúcleos cónicos de `Ø8,00 ± 0,20 mm` en junta y `Ø7,40 ± 0,20 mm` en brida, con descentramiento radial
de `0,20 mm` como máximo, sin liberación por promedio de lote. Con esos límites la primera pasada de
mandrinado respeta la profundidad de catálogo de la plaquita
([motivo](definicion-preformas.md#pasos-y-junta)).

### Auditoría mecánica del amarre base, colisiones y revisión estabilizada

El modelo mecánico reproducible (`scripts/fabricacion/amarres/calcular_mecanica_tapa.py`,
`results/fabricacion/mecanica-tapa.json`) audita fuerzas de corte, equilibrio 6-DOF con
rozamiento, geometría BRep de zapatas en OpenCASCADE y flexión continua sobre secciones
transversales OCCT (`E = 70.000 MPa` supuesto):

1. **Fuerzas de corte y rigidez de barra** (`#/corte_y_barra`; `ISO N1.3.C.AG`, sin medida en
   taller). Se usan la lectura ToolGuide de `R245` (`15,2 kW`, `89,3 N·m` a `R = 80 mm`, con una
   fuerza mayor que la estimada para la fresa Ø114 adoptada, del lado conservador) y una banda
   Kienzle explícita de estudio (`mc = 0,25`, `kc1 = 700..800 N/mm²`). La barra de mandrinar es
   de carburo `D6 × L30 mm` (`580 GPa`) bajo `Fp = 0,5·Fc`.
2. **Equilibrio 6-DOF y rozamiento** (`#/equilibrio_base_auditado`, `μ = 0,15..0,25`). El
   mandrinado mantuvo las reacciones positivas. En planeado sin rozamiento, la fuerza tangencial
   descargaba `B1` o `B2`, y soltar `JI1` antes de cerrar `JI2` abría los apoyos `A`. Por eso la
   transferencia exige secuencia solapada (`JI1 + JI2` o pinza auxiliar).
3. **Colisión axial de zapatas `B1/B2`** (amarre base, preforma girada `+8°`). La zapata base de
   `B1` invadía el plano de corte de la fresa.
4. **Flexión y rediseño estabilizado** (`#/flexion_y_rediseno_estabilizado`). Sin contrapunto, la
   flecha bajo `JI1` o `JI2` superaba la tolerancia global de planitud (`50 µm`). La
   **`revision_estabilizada`** desplaza `B1/XB1` a `zm = 104,0 mm` (`ym = −28,648 mm`) y `B2/XB2`
   a `ym = 80,0, zm = 102,0 mm`, sin choque, e incorpora **dos contrapuntos autoblocantes
   `Ø12 mm`** (`CP1` en cara trasera `F139` en `(−83,52; −67,25; 92,141) mm` y `CP2` en `F140` en
   `(−83,52; 112,50; 92,141) mm` máquina) que se aplican antes de `JI1/JI2`. El utillaje base
   registrado queda marcado como `requiere_revision_estabilizada` antes de fabricación o
   liberación CAM.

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
en preformas.json (`data/definicion-piezas/resultados/preformas.json`).
CUL-E-01 añadió alojamientos y cajas; CUL-E-02 incorpora sus radios y llano.
Las caras Fxxx solo valen para la revisión medida.

Los antecedentes de fabricabilidad (`data/definicion-piezas/resultados/fabricabilidad-fusion.json`)
y las fuentes [FEUER y J-STAGE](../data/fabricacion/fuentes/preformas-fabricabilidad/)
conservan métodos, localizadores y límites, sin transferir resultados de probetas.

## Radios y llano de las cajas de culata

**CUL-E-02, revisión 1 de estudio** ([`culata-radios-estudio.f3d`](../data/cad/estudio/culata-radios-estudio.f3d), [STEP](../data/cad/estudio/culata-radios-estudio.step); contenido en `PF-CUL-02` sin alterar `CUL-E-01`) conserva ejes, cajas `Ø31/35` y fondos de `CUL-E-01` añadiendo `R0,08 mm` exterior (`≤ 0,100 mm`) y `R0,02 mm` interior (`≤ 0,050 mm`). Fusion comprobó en las ocho cajas (`results/definicion-piezas/radios-culata-fusion.json`) un llano nominal continuo que cumplió el mínimo de `0,350 mm`, además de coaxialidad y normales, sin verificar aún el apoyo ni la retención del inserto conjugado. Las longitudes axiales medidas sobre el sólido están en `results/definicion-piezas/longitudes-cule02.json#/ejes`.

El acceso se repitió en los ocho ejes (`vástago Ø5,8`, `portaherramientas Ø20`, cortador `R0,08` y discos `Ø12`) sin interferir con los localizadores y contrapuntos; no es programa CAM ni holgura de proceso. Para recepción de interfaz (`data/fabricacion/radios-culata.json`), se exige `ancho medido − U ≥ 0,350 mm` (`U ≤ 0,010 mm`) y banda de guarda en perfiles de radio (AERA fundamenta fondo plano y pared recta, sin prescribir estas cotas ni demostrar capacidad real). La correspondencia con Culata v3 queda en `data/definicion-piezas/resultados/revision-entrega-fusion.json`.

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

El [cupo de entrega en plazo](rendimiento-produccion.md#reparto-del-riesgo-entre-rechazo-y-plazo)
fija las preformas admitidas al año, en jornadas de 24 h.
Se reponen aparte los rechazos de recepción y las muestras. La política de almacenamiento (`almacenamiento-preliminar.json#/politica_entrada_y_retornables`) fija `12` preformas por bastidor (`1,20 × 1,00 × ≤ 1,50 m`, `≤ 1 t` bruta, con la masa [nominal](definicion-tecnica-piezas.md#ficha-de-culata) de `PF-CUL-J`; tara y centro de gravedad por confirmar).

El **plan de suministro** prevé cinco entregas por jornada, de hasta 26
bastidores según las retiradas. Es una capa completa del vehículo ([Schmitz Cargobull](https://www.cargobull.com/en/products/curtainsider/curtainsider-semi-trailer/s-cs-universal) · [Nolan Transport](https://www.nolantransport.com/transport-warehousing-customs-supplychain-systems/transport/fleet-equipment/)).

**Alcance del embalaje único.** El bastidor único de `1,20 × 1,00 × ≤ 1,50 m` (`12` piezas, capa única) se conserva como hipótesis conservadora en superficie, camiones/día y huecos de almacén para mantener acoplados todos los cálculos del estudio. En una implantación industrial europea el embalaje suele especializarse por familia y estado: racks metálicos o `GLT` `1200 × 1000 mm` con bandejas termoformadas y funda antipolvo para culata mecanizada (`~18–24` pz/ud), `GLT` plásticos plegables con bandejas para tapa (`~20–36` pz/ud, aliviando el retorno de vacíos) y racks metálicos con cunas poliméricas y bolsa/film `VCI` anticorrosión para cigüeñal mecanizado (`~16–24` pz/ud, primera familia limitada por masa útil del remolque); asimismo, la carga lateral en semirremolque tautliner `EN 12642 Code XL` es una alternativa operativa frente a la carga trasera por muelle modelada.

**Protección durante 24 h.** Se reservan 109 bastidores liberados, el consumo de
una jornada completa de admisión, y se limita a 120 el inventario de ciclo,
incluidos los envíos comprometidos (`plazo-cobertura-continua.json#/reserva_culata`).
La jornada se repone con una entrega completa y cuatro de 20 a 22 bastidores,
ajustadas a las retiradas. La cola ante `CUL-01` no cuenta como protección.
El [balance de reposición](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
comprueba que la reserva se mantiene si el aviso al proveedor y la
liberación de calidad suman como máximo 16 h. Por eso solo se expiden lotes
cuya tracción ya esté aceptada.

### Recepción, liberación y retorno de los bastidores de culata

Cada lote de calidad se define por colada, revisión, modalidad y carga T5, asignando cada bastidor a un solo lote y documentando antes del envío certificado `3.1` e informes de tratamiento, geometría, dureza y ensayos. En recepción (`CUL-R`), se comprueban identidad, visual, geometría, tres huellas HBW y penetrantes accesibles, más tracción de una pieza por lote y examen interno en primera pieza y una por lote (`data/fabricacion/suministro-preformas.json#/culata/integridad`), con galgas cualificadas y banda de guarda. Solo Calidad libera el lote para reponer la reserva (cualquier pendiente o fallo retiene el lote completo). Los bastidores vacíos aptos se inspeccionan, segregan de los dañados y se devuelven `1:1` en el vehículo de reposición en circuito separado del de terminado hasta dimensionar el parque con tiempos reales de retorno.

## Definición lateral adoptada para la culata

Se adopta PF-CUL-J, revisión 2, [preforma-culata.step](../data/cad/estudio/preforma-culata.step),
para CUL-01.3. Contiene íntegramente CUL-E-02 y conserva las demás reservas.
La definición de interfaces (`data/fabricacion/interfaces-laterales-culata.json`)
limita los 2 mm normales de reserva al pad X=−535,919…−103,919,
Z=7…53,5 mm y al disco Ø16 en X=−550, Z=30 de cada lado para el apoyo B.
El resto de F004/F251 conserva el nominal colado. La revisión 2 no toca la reserva lateral y corrige
[otras zonas](definicion-preformas.md#qué-cambia-en-la-culata).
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
siguientes. No son planos de coquilla. Las salidas de las paredes conservadas van como nota general
([ISO 8062-3](definicion-preformas.md#decisiones-y-práctica-habitual)), añadiendo material.

| Zona | Variación de entrada admisible, mm | Reserva mínima a recepción, mm |
| --- | --- | --- |
| Culata, inferior y cierres | Suministro ±0,60 | 2,40 |
| Culata, planos de junta laterales F004/F251 | Suministro ±0,40 en planos; perfil ±0,50 en superficies conservadas | 1,60 en planos |
| Culata, cajas | Prenúcleo ±0,10 y descentrado ≤0,10 | 0,30 |
| Culata, distribución parcial | Prenúcleo ±0,20 y descentrado ≤0,20 | 0,60 |

Son límites propios de entrada derivados del presupuesto ya elegido. Cada
partida se verifica por separado; su suma no permite compensar un prenúcleo
fuera de límite. Las cuotas de localización y transferencia quedan en el
proceso, además del saneado y acabado. El margen que queda tras todas esas
partidas no es una tolerancia adicional de suministro.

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

La recepción del forjado `42CrMo4 +QT` (`1.7225`, masa nominal `31,375 kg`, preforma
`preforma-ciguenal.step`) se gobierna por colada única, revisión y
carga de tratamiento térmico bajo certificado de inspección `3.1` (`UNE-EN 10204:2006`)
e informes dimensionales, metalúrgicos y END trazables, sin que el certificado sustituya
a la comprobación física:

- **Material y tratamiento (`UNE-EN ISO 683-2:2019`):** verificación documental de colada y condición `+QT` del lote, comprobación de dureza superficial al `100 %` en apoyos brutos tras limpieza de cascarilla (sin adoptar el `311/330 HB` de catálogo ToolGuide como límite contractual sin acuerdo con el forjador) y ensayo de tracción + metalografía sobre **cupón/probeta testigo de colada y carga térmica `+QT` aportada por el forjador dentro del certificado `EN 10204 3.1`**, sin consumir preformas admitidas en el flujo de planta. Si la cualificación o recepción exigiera seccionar una preforma completa para verificar homogeneidad en núcleo y muñón, se acota al número real de coladas/cargas con reposición del forjador y carga exclusiva en `OP-10`, **sin duplicar por analogía las metalografías internas destructivas** de `OP-70/80` (`cierre-capacidad.json`; en culata rige aparte `1` pieza testigo por lote T5 en `CUL-R`, repuesta fuera de las entradas de producción).
- **Geometría y reservas (`UNE-EN 10243-1` como marco de forja en estampa):** comprobación por muestreo/escaneado o plantilla en recepción de las reservas mínimas de presupuesto frente a variaciones de entrada (`±0,30 mm` radiales/normales como hipótesis exigida en apoyos, muñequillas, cono `F067` y acuerdos `R1,5`; longitudes desde `X = −355` según el grado E, con un defecto máximo de `1,10 mm` en hombros), rebaba a ras en los apoyos `X = −602` y `−110`, ausencia de desplazamiento de matriz que invada los collares `Ø71 mm`, y verificación de masa nominal de lote.
- **Integridad superficial e interna:** inspección visual `100 %` y ensayo no destructivo por partículas magnéticas (MT) superficial e ultrasonidos (UT) volumétrico en zonas críticas (`CIG-1`, `CIG-2`, `CIG-3`, `CIG-4`), con rechazo automático ante grietas, pliegues de forja o discontinuidades internas que intercepten las superficies finales o el corredor de galerías `CIG-5`. Toda desviación en banda de guarda (`L + U ≤ y ≤ H − U`) retiene el lote en cuarentena sin liberación por promedio.

**Probeta de `OP-10`: trazabilidad y sensibilidad.** Supuesto adoptado: el
forjador aporta el cupón testigo de colada y carga `+QT` bajo el certificado `3.1`.
El certificado presupuestado por colada o carga no incluye el precio del cupón,
pendiente de oferta. Si en su lugar se sacrificase una preforma propia por colada
o carga, la sensibilidad al número de coladas está en
`suministro-preformas.json#/probeta_OP10_ciguenal`. Con reposición no cambia la
carga de mecanizado, solo la compra y el tiempo de `OP-10`. Sin reposición, cada
probeta ocupa una entrada de producción y con muchas coladas deja de alcanzarse
el objetivo. Con la hipótesis de un lote por certificado, la alternativa solo es
admisible con reposición en compra.

## Estado de las comprobaciones de rigidez

Las entradas de rigidez (`data/fabricacion/rigidez-amarres.json`), el
[cálculo reproducible](../scripts/fabricacion/amarres/calcular_rigidez_amarres.py) y sus
resultados (`data/definicion-piezas/resultados/rigidez-amarres.json`) sustituyen la
adopción anterior de UTIL-CUL-01. Son modelos, no ensayos.
Usan módulo hipotético de 70 GPa para aluminio,
sin atribuirlo a propiedades medidas T5.
La cuota es el 20 % de T−U, o del semiancho bilateral tras U: elección del
estudio, no exigencia universal. Equilibrio y reacciones positivas no prueban rigidez.
Los modelos de rigidez (`rigidez-amarres.json`, calculado por
[`calcular_rigidez_amarres.py`](../scripts/fabricacion/amarres/calcular_rigidez_amarres.py)) conservan
los apoyos y aprietes ideales como base comparativa e incorporan la evaluación con **posiciones reales**
(`#/culata_posiciones_reales`: matriz de flexibilidad `2×2` acoplada en los largueros del marco para
topes laterales, rigidez en voladizo de montantes abatibles y suma conservadora de flecha local de
resaltes y ala; la flexibilidad vertical del marco y la compresibilidad del circuito hidráulico no están
acopladas en este modelo 1D) y la estimación analítica de **frecuencias propias frente a armónicos
`1×–3×` del paso de filos** (`#/vibracion_marco_y_montantes`):

- **Limitación abierta de rigidez en acabado (`#/culata_posiciones_reales/resumen`):** en los montajes
  con bridas desplazadas sobre resaltes y ala (`CUL inferior` y `CUL cierres`), la distorsión por
  precarga deja abierta la exigencia de planitud en acabado, por lo que será necesario valorar un escalón
  de menor presión hidráulica en acabado y/o apoyos hidráulicos auxiliares bajo las bridas mediante FEM 3D
  y prueba de corte (medida aún no incorporada a los tiempos ni a la secuencia de [rutas](rutas-fabricacion.md#culata)).
- **Vibración (`#/vibracion_marco_y_montantes`):** tanto el marco superior como el montante abatible
  (por proximidad de armónicos) requieren ensayo modal (*tap test*) y prueba de corte en puesta en marcha,
  con ajuste de velocidad de giro si apareciese resonancia. Esta estimación analítica no sustituye a una
  prueba de corte.

Las cuotas de rigidez (`results/definicion-piezas/rigidez-amarres.json#/cuotas`) cubren la planitud del inferior, de los cierres y de los laterales. No se adoptó `UTIL-CUL-02` porque el incremento de corte superaba las cuotas de forma y abría contactos en cierres, laterales y guías; tampoco se adopta la hipótesis coaxial de `1.000 N`. Esto no declara capacidad ni prueba imposibilidad de fabricación.

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/rigidez-amarres.json --pointer /cuotas
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer results/definicion-piezas/longitudes-cule02.json --pointer /ejes
```

## Cierre de compatibilidad de fabricación

Comprobaciones de `V300000` sobre los sólidos del estudio
([script](../scripts/fabricacion/comprobar_compatibilidad_fabricacion.py),
`results/fabricacion/cierre-compatibilidad-fabricacion.json`). Son envolventes
y márgenes; no sustituyen CAM, útiles constructivos ni ensayos.

```powershell
.\scripts\uv.ps1 run --locked --group geometria python scripts/fabricacion/comprobar_compatibilidad_fabricacion.py
```

**A. Tiempo de `TAP-01` (`#/A_ciclo_TAP_01` y `balance-tapa.json#/analisis_riesgos_04_05`).** La solución adoptada combina el arco abierto superior `R = 80,0 mm` con `CP1/CP2` como apoyos hidráulicos en la secuencia de carga (`+10 s` automáticos). Las operaciones manuales son `60 s` de carga y descarga, `30 s` de relevo `JA→JI1`, `30 s` de relevo `JI1→JI2` y `24 s` de palpado; en cada relevo el apriete entrante cierra antes de soltar y retirar el saliente. Se eligió porque evita añadir un centro y un operario local. Esto exige que `CP1/CP2` no requieran intervención manual: una maniobra separada de `30 s` obligaba a añadir ambos.

**B. Envolventes de tapa (`#/B_tapa_envolventes`).** En mandrinado y en planeado con `RA200-114` no se encontró solape de barra, cabezal ni árbol con zapatas, aprietes y preforma. La envolvente del árbol `BBT40-FMB38.1-60` (`R = 42,5 mm < 63,5 mm`) se acota por inclusión y cota axial, no por sólido 3D completo.

El arco completo alrededor de `JI1` (`R = 73,5 mm`) no deja salida lateral para un brazo que sostenga ese apriete, y con arco abierto al mismo radio la sección del brazo quedaba sin margen de resistencia. Por eso se usa el **arco abierto superior a `R = 80,0 mm`** (`balance-tapa.json#/mecanizado_arco_abierto_R80`), que cubre la junta completa y deja sitio a los brazos del útil.

**Trayectorias de `TAP-01` en CAM.** [`recorrido_tap01`](../scripts/fabricacion/calcular_ciclo_tapa.py) reúne los movimientos del ciclo, con rápidos y avances. Las dos mitades de cada pasada interrumpida por `JI1` entran desde fuera de la pieza. En sentido contrario, la fresa bajaba en rápido sobre la reserva de `1,5 mm`. Los últimos `2 mm` de cada bajada van a avance, porque el arco empieza `0,97 mm` al lado de la recta anterior y queda un filo por cortar. Ese tiempo sale de la reserva de aceleración y no cambia el ciclo. [`generar_cam_tap01.py`](../scripts/definicion_piezas/fusion/generar_cam_tap01.py) programa los tres mandrinados y las siete pasadas en Fusion Manufacture, con la preforma como material, y compara el NC con la receta punto a punto. La fresa y los portas son envolventes de catálogo. Fusion no expone su simulador en la API, así que las interferencias con el útil se siguen comprobando con los barridos del párrafo siguiente. No se ha simulado la cinemática de la máquina.

**Útil de estudio de `TAP-01` (`util-tap01-fusion.json` y `mecanica-tapa.json#/brazos_util_3d`).** La comprobación en Fusion sobre el STEP de la preforma girada `8°` monta los cinco brazos retráctiles (`JA1–JA3`, `JI1`, `JI2`), sus guías, los contrapuntos y los apoyos, y los enfrenta a la envolvente continua de la herramienta en los tres estados. No hubo solape, tampoco en las retiradas lineales con `2 mm` de despegue y `85 mm` de carrera común. Los brazos son de acero, con `Rp0,2 = 650 MPa` supuesto; tensiones y flechas están en el registro:

| Brazo | Sección, mm | Fuerza, N |
| --- | --- | ---: |
| `JA1`, `JA2`, `JA3` | `16 × 16` | `2.500` |
| `JI1`, `JI2` | `24 × 20` | `7.500` |

Las condiciones que debe cumplir el útil, como hipótesis del estudio sin modelo de proveedor, son:

- Caras de guía en `y = +182,5` (`JA1`), `−128,5` (`JI1`) y `−118,5 mm` (`JA2`, `JA3`, `JI2`), con retirada lineal de `85 mm` tras `2 mm` de despegue.
- `JI2` apoya sobre la junta ya planeada, `1,5 mm` por detrás del resto: la zapata necesita esa carrera.
- `CP1/CP2` como apoyos hidráulicos de émbolo `Ø12` (`≥ 20 mm` hasta el cuerpo) que sostengan la reacción máxima de contrapunto calculada, bloqueados después de `JA1–JA3`.
- Secuencia: localizar en `A/B/C`, cerrar aprietes laterales y `JA`, bloquear `CP1/CP2` y mandrinar; cerrar `JI1` y retirar `JA`; planear; cerrar `JI2` y retirar `JI1`; pasada final y descarga.
- Enclavamiento: el husillo solo avanza con el brazo saliente retirado y presión confirmada en el entrante.

El tope longitudinal `C` y su apriete `OC` actúan enfrentados en el canto exterior del ala, en `x = −60 mm`. Las paredes interiores no sirven: la cúpula cierra la cavidad y el soporte tendría que entrar por el lado de la fresa. La posición queda cerca del centro del recorrido de planeado, para reducir el giro que descarga `B`, y separada de las orejetas y de las guías de los brazos. Las zapatas son `Ø8` porque el canto mide `10 mm` tras planear y una `Ø12` invadiría el corte. La fresa pasa por encima de ellas, así que nada de su soporte puede sobresalir de la zapata hacia el husillo en la zona barrida.

Quedan para oferta e implantación las bridas y apoyos hidráulicos concretos, la fatiga de los brazos y la simulación CAM con la fresa y el portafresa reales.

**C. `CUL-01.4` y alcance del puente (`#/C_culata_CUL_01_4` y `costes-maquinaria-cnc-v300000.json#/complementos_4_2a`).** En lo verificado en OCCT, la fresa esférica `Ø5`, la pinza `Ø12`, el porta `Ø50` y el husillo `Ø120` recorren las caras `CUL-4` a `A = 0°` sin solape con `CUL-E-02` ni cambio de tiempo respecto a `CUL-01.3`. En el montaje de `CUL-01.3`, los cuerpos giratorios modelados quedan dentro de la [envolvente del puente](costes-fabricacion.md). La comprobación usa el [marco superior](#referencias-y-amarres-de-estudio) con sus cilindros y las placas de extremo. Los **19 puentes giratorios de `CUL-01-A`** con divisor `HRT450` pasan a la **inversión base** de centros CNC (
sustituyendo al contrapunto de esas 19 unidades; los `18` de `CUL-01-CIERRES` conservan mesa basculante
`±8°` y quedan como sensibilidad opcional). La comprobación reproducible de masa, par de indexado y par de
freno a partir de las propiedades CAD y la envolvente `FS = 2` se publica en
`#/complementos_4_2a/cribado_geometrico_cul_01_3/montaje_indexado/verificacion_divisor_hrt450`. Quedan
pendientes de oferta e implantación el límite de inercia admisible (no publicado por Haas), la capacidad
estructural certificada del puente `Stallion 12-48` (no publicada por Martin/Hennig), el perfil del apoyo
izquierdo y la elección final de máquina.

**D. Equilibrado `OP-130` (`#/D_equilibrado_OP_130`).** Con el supuesto de ligamento `≥ 8 mm` y densidad `7,8 g/cm³`, se comprobó un taladro `Ø12 × 34,5 mm` en los contrapesos a `0°`, `±15°` y `±30°`. La corrección obtenida es una cota geométrica y el equilibrado en dos planos requiere descomposición vectorial, porque los contrapesos superiores e inferiores ocupan planos `X` distintos. `Ø12` deja una pared lateral muy fina sobre superficies conservadas de forja, no validada frente a tolerancia de forja, desvío de broca ni fatiga. `Ø10` y `Ø8` conservan más pared a cambio de menos corrección. Con `Ø8`, la corrección no cubre todo el presupuesto radial de la forja, pero sí el descentrado que queda tras el centrado por masas de `OP-15` ([comprobación](definicion-preformas.md#equilibrado-en-op-130)). El desequilibrio de forjas reales no está medido.

**E. Cabina de `SUP-03` (`#/E_cabina_SUP_03`).** Sobre el sólido real, el cigüeñal cabe en una cámara de `700 × 600 × 700 mm` inclinado `45°` en XZ o girado `38,5°` en planta (con giro axial de `39°` sobre su eje). La `DJ-CC767` queda condicionada a que cuna, apoyos y boquillas quepan en la holgura restante; en caso contrario se requiere una cámara de mayor dimensión útil (ver [metrología y limpieza](costes-fabricacion.md#metrología-y-limpieza-de-sup-03)).

**F. Muela y broca (`#/F_muela_y_broca` y `ruta-tiempos-ciguenal.json#/contraste_op60_28xd_y_compartido_op110`).** El barrido anular de muela `Ø500` con acuerdo `R1,5` quedó libre en los nueve muñones (sin modelar brida ni buje). En `OP-60` se adoptan **`140,0 mm` útiles** (`28×D` en `Ø5 mm`) porque la broca de `135 mm` del ensayo anterior interfería en `CIG-5-1`. Mantener compartidos los centros `OP-60/110` exige refrigeración interior y el avance mínimo calculado en el registro; con un avance menor o con taladro piloto separado se necesita otro centro. La vida de la herramienta y el coste específico de la broca `28×D` quedan sin tarifa en mantenimiento externo y consumibles.

### Equipos condicionales y de reserva (`OP-95` y `OP-20-RES`)

- **`OP-95` (superacabado condicional, `costes-consolidados-v300000.json#/incertidumbres_criticas/opciones_condicionadas_y_fiscales/op95_superacabado_condicional`):** no se activa en la inversión base porque `OP-90` presupuesta `Ra ≤ 0,25 µm` en un solo reglaje. Si `PC-CIG-6` detecta `Ra > 0,25 µm` con diámetros en cota, se añade una estación por piedra o cinta (supuesto de `35–45 s/pieza`) sin consumir los `0,30 mm` ni duplicar `OP-90`. La planta le reserva una bahía de `6,5 × 6,5 m` entre `OP-90` y `OP-100`; su atención se absorbe por polivalencia `CIG` salvo que el repaso se generalice.
- **`OP-20-RES` (torno de pistas de reserva `N − 1`, preparado para producir en `1 h`):** [adoptado frente a averías largas de `OP-20`](criterio-modelado-evaluacion.md#averías-largas-en-op-20-y-tap-03) e incluido en la [inversión](costes-fabricacion.md#complementos-de-la-maquinaria-cnc-nivel-3) con el mismo equipamiento que `OP-20-1` (`SRP-2`, luneta hidráulica y extractor), con bahía propia. En estado nominal no modifica el ciclo ni añade operarios; ante una indisponibilidad prolongada de `OP-20` absorbe la parada por reasignación temporal de `OP-20-1` (`contraste-tornos-op20.json`).

### Condiciones que solo cierra la implantación

| Condición pendiente | Resultado académico que depende de ella |
| --- | --- |
| Ensayos de corte (`TCEX 1125`, `RCKT`, `CoroDrill 865` `140 mm (≥ 138 mm)` en `42CrMo4 +QT`, `UT-CUL-P31/P35`) | Tiempos de ciclo, vida de herramienta, parque de centros `OP-60/110` y consumibles. |
| Cualificación de preformas, metalurgia y pared lateral de `OP-130` (`Ø12` vs `Ø10/Ø8`) | Sobremedidas, masas, desequilibrio inicial, capacidad de equilibrado en 2 planos sin rotura lateral, rendimiento del proceso y precio de preforma. |
| Inducción, revenido, rectificado `CBN` y `OP-95` | Dureza, alabeo, `Ra` del cigüeñal y uso real de `OP-95`. |
| Validación funcional del motor y de `CIG-5` (caudal y fatiga) | Concesión de cuatro taladros rectos sin tapones. |
| Oferta e ingeniería de útiles: bridas y apoyos hidráulicos de `TAP-01`, fatiga de brazos, puente y apoyo exterior | Amarres supuestos, centros y operarios de `TAP-01` y puestos de `CUL-01`. |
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
El código histórico que los construyó se conserva en Git, igual que el de las
mediciones del cigüeñal: el `script_sha256` de cada registro identifica la
versión que lo generó. El cálculo siguiente
usa las mediciones guardadas y publica `estudio-fabricacion-calculos.json` en
SQLite. Su comprobación de huellas conserva como históricos los scripts de
Fusion retirados.

```powershell
.\scripts\uv.ps1 run --locked python scripts/fabricacion/calcular_estudio_fabricacion.py
```

`--fusion-sha256` permite indicar la huella esperada de la medición. Por
omisión se calcula la huella del registro actual. Las capturas `*_fusion.py`
requieren una sesión de Autodesk Fusion.
Si el repositorio está en otra ubicación, define `TFG_ROOT` con la ruta
absoluta de su raíz en el entorno del proceso que ejecuta la captura.

Las mediciones de CUL-E-02 se conservan en
`data/definicion-piezas/resultados/radios-culata-fusion.json`.
`verificar_suministro_preformas.py` usa los resultados guardados; no realiza
una nueva medición en Fusion.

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
