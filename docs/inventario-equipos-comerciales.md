# Inventario comercial preliminar de equipos

El [parque de partida](distribucion-planta.md#parque-de-partida-para-el-inventario-comercial)
usa el dimensionado validado por **VDI 3423 y DES** (`U-45-COM`, `116` puestos
base + `OP-95` condicional + reserva interior `OP-20-RES`): **45 centros
dedicados de culata** (`8+19+18`) y **cinco de tapa con ATC (`TAP-01 E1`)**. El
inventario cubre las posiciones del programa espacial, incluidas las que
requieren un útil, un sistema a medida o una oferta de fabricante. Las
dimensiones indicadas son ancho × fondo × alto salvo que se especifique otro
orden. Tanto el balance de tapa como los encajes comerciales vigentes
(`U-45-COM` e `I-45-COM`) adoptan **`E1` (`310,072 s` de ciclo / `311,272 s`
de ocupación / `144 s` manuales / `5` centros de `64 m²`)** sobre reloj
nominal (`66,908104 s/entrada`), conservando `E0` y el antecedente histórico de
`0,85` únicamente como referencia de comparación. Como criterio general de
ingeniería de selección comercial, los equipos de catálogo se ofrecen en
escalones discretos de capacidad, volteo, potencia o altura: cuando una cota
calculada cae entre dos escalones, se adopta el **escalón comercial inmediato
superior** con margen explícito, sin exigir coincidencia exacta con el valor
teórico.

## Preselección para dimensionar las estaciones críticas

**OP-20.** La línea base aprobada tras retirar `0,85` de disponibilidad en CNC es
**`1` torno en servicio (`OP-20-1`, `82,50 %` de carga nominal sobre
`66,908104 s/entrada`, `+11,708 s/entrada` de margen estático con `55,20 s` de
ocupación)** más **`1` plaza interior planificada de reserva flexible
(`OP-20-RES`, contigua al puesto activo)** y **`4` plazas (`48` piezas) en
`WIP-CIG-1`**, conforme a la sensibilidad del
[contraste estocástico de disponibilidad](criterio-modelado-evaluacion.md#contraste-monte-carlo-sobre-reloj-nominal-con-leyfallo-operativa)
y del
[contraste de tornos OP-20](../scripts/simulacion/contrastar_tornos_op20.py):
en una parada de `45 min` (`2.700 s`) con un torno, `WIP-CIG-1` alcanza `41`
piezas (absorbido dentro de las `48` plazas de `4` bastidores, `+0,106 %` de
impacto en makespan), mientras que un segundo torno queda reservado en `OP-20-RES`
por si una variación de ciclo o demanda exigiera duplicar la posición sin ampliar
la nave. Para tres pistas de `20 mm`, con `ap = 2,1 mm`, `vc = 180 m/min` y
`fn = 0,25 mm/rev`, el tiempo teórico de corte es de `17,34 s` a `Ø69 mm` y de
`16,29 s` a `Ø64,8 mm`. El proceso presupuestado es de `24 s` (`55,20 s` totales
con `30 s` auxiliares y `1,20 s` de preparación). En la banda `1,35×` una sola
unidad admitiría `49,56 s` en reloj nominal, de modo que cualquier ampliación de
producción encuentra espacio inmediato en `OP-20-RES`. Este cribado no
selecciona torno ni cierra las tres posiciones de amarre, el control de salto
y diámetro ni un cargador. Ver
[ruta de OP-20](rutas-fabricacion.md#fichas-de-operaciones-y-transferencias-op-10-a-op-140).

La sensibilidad de continuidad sobre reloj nominal (`66,908104 s/entrada`, sin
descuento `0,85`) compara `1` frente a `2` tornos ante un fallo de una unidad
durante `2.684,874 s` desde la entrada `1.800` en `9.000` entradas: da un
déficit máximo de **`36` piezas con un torno y de `0` con dos** (`saldo = 0`
al cierre en ambos casos; con un torno, vuelta al ritmo a los `33.445,502 s` y
absorción a los `21.402,043 s` desde el fin de la reparación). Con traslado nulo
en esta prueba sin flota, se mide exclusivamente la recuperación interna de `OP-20` en
`data/fabricacion/resultados/contraste-tornos-op20.json`.

- **Haas ST-30L**, comparador de bancada larga. Recorrido Z de 1.587 mm y
  husillo de 22,4 kW. Publica volteo de 533 mm y diámetro máximo
  de corte de 381 mm con BOT o 349 mm con BMT65. El plano general
  da **5,389 × 2,500 × 2,289 m**
  en operación con iluminación superior (2,070 m de alto sin ella)
  y acota 2,968 m de fondo máximo de servicio y 2,845 m para extraer
  el transportador. Con las bandas de
  estudio de 1,5 m por lateral y 2,0 m delante y detrás, la caja inicial
  es de **8,389 × 6,500 m (54,53 m²) por torno**, antes de comprobar la
  extracción del transportador, el manipulador, la altura de retirada
  y el acceso a mantenimiento. Dos cajas suman 109,06 m² frente al
  módulo histórico de 48 m² para un torno. El plano sitúa las tomas de
  aire y electricidad. La RD0036, revisión A, asigna al ST-30/ST-30L
  113 kg en plato y 227 kg con contrapunto. Las cifras publicadas son
  estimaciones que excluyen la masa del amarre y sirven para el cribado
  preliminar del montaje. La forja de 30,413 kg queda por debajo de las
  dos cifras. La misma nota pide contrapunto o luneta cuando la relación
  longitud/diámetro supera 3. Con 726,70 mm, la relación supera 3 sobre
  el volteo de Ø160 mm y sobre el bruto de Ø69 mm. La fila de 57 kg es
  la del ST-30SS, no un límite de este modelo. La ficha del ST-30L(Y)
  publica la misma longitud máxima de corte de 1.587 mm en los modelos
  con eje Y, variable con el amarre, y un plato de 254 mm. La provisión
  de luneta es una opción de fabricante, sin cota de este proceso.
  [Ficha técnica](https://haascnc.com/reference-container/Technical-Details/Machines/Lathes/st-30l.html) · [Plano, pp. 1–3](https://haascnc.com/content/dam/haascnc/pdp_feed/mld/st-30l-ly-35l-ly_mld_2020-07.pdf) · [Guía de preinstalación](https://haascnc.com/pre-install-guide/st-30l) · [RD0036](https://www.haascnc.com/service/troubleshooting-and-how-to/reference-documents/lathe-work-piece-weight-limits.html).
- **CMZ TA Z1100**, alternativa de fabricante español. Recorrido Z de
  1.100 mm y diámetro máximo de torneado de 460 mm. La página de la serie
  no publica masa de pieza ni plano de instalación. El GL20II publica
  20 kg de elevación y la presentación de dos piezas de 10 kg cada una.
  La forja de 30,413 kg supera las dos. El GL 100, de 2 × 50 kg, queda
  fuera de este cribado. El plano general de Haas permite el cribado de
  dimensiones. En ambos casos quedan la implantación con periféricos, la
  longitud útil con garras y luneta, las tres posiciones de amarre, el
  volteo libre de Ø160 mm sobre el eje principal más garras y útiles, y
  el ciclo completo con carga y descarga.
  [Serie TA](https://www.cmz.com/en/ta-series/) · [Pórtico GL20II](https://www.cmz.com/es/gantry-loader/).

**CUL-03.** La configuración vigente `U-45-COM` adopta **cuatro cámaras individuales**
sobre el reloj nominal (`66,908 s/entrada`, `5.640 h/año`).
La ruta requiere una envolvente funcional de 700 × 400 × 250 mm para la
culata de 566,9 mm, la cuna inclinada y el colector. La ocupación de
estudio suma 230 s por entrada, con 140 s automáticos, 60 s de maniobras
y 30 s de preparación amortizada. Cuatro cámaras aportan 267,632 s por
entrada, con un margen de 37,632 s por entrada y una utilización nominal
del 85,94 %. Esto no cualifica el lavado ni dimensiona
acometidas. `CUL-3`, `CUL-5` y `CUL-6` siguen sin función y fuera del ciclo.
[Ruta y condiciones de CUL-03](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata) ·
[Capacidad en el programa de implantación](distribucion-planta.md#capacidad-de-lavado-control-y-auditoría-de-culata) ·
[Ficha de la pieza](definicion-tecnica-piezas.md#entrada-salida-y-magnitudes).

- **MecWash Maxi 600**, comparador publicado en catálogo. Cámara
  nominal de 600 × 600 × (800–1.000) mm y cuerpo de
  **3,830 × 2,015 × 2,400 m**. Documenta lavado y aclarado por
  inundación/aspersión, chorros dirigidos con útil y secado por aire y vacío.
  Las bandas de estudio dan **6,830 × 6,015 m (41,08 m²)** antes de
  situar mesa de carga, colector, tratamiento de agua, extracción y
  mantenimiento. La abertura útil y la carga máxima quedan pendientes
  de confirmar. [Catálogo, pp. 4 y 6](https://www.mecwash.com/downloads/mecwash-brochure.pdf).
- **MecWash MWX600**, candidata de la gama publicada en la web.
  La tabla vigente da una cámara de 600 × 600 × 800–2.000 mm
  (ancho × alto × largo), una carga máxima de 200 kg y un cuerpo de
  **4,254 × 2,780 × 2,500 m** (ancho × fondo × alto). Con las mismas
  bandas se dibuja una caja de **7,254 × 6,780 m (49,18 m²)** antes de
  periféricos. El eje de 700 mm se orienta al largo y deja 100 mm sobre
  el mínimo de 800 mm. La sección de 400 × 250 mm entra en 600 × 600 mm. La noticia
  da una abertura de 600 × 660 mm y una cámara de 600 × 660 × 1.000 mm
  en el texto, mientras que el pie de foto da 600 × 600 × 1.000 mm. La
  sección de estudio de 400 × 250 mm cabe nominalmente en la abertura
  anunciada y en ambas secciones de cámara. La ficha vigente no separa
  la abertura de puerta y no hay plano de instalación. La culata a 15°
  sobre el eje largo, con 270,0 mm de ancho y 80,559 mm de alto, proyecta
  281,7 × 147,7 mm, dentro de la envolvente de estudio. Esa envolvente
  sigue siendo la caja funcional con cuna y colector, no un sólido medido.
  La cesta publica 3–10 rpm de giro u oscilación, sin eje. La diagonal
  de la sección de estudio es 471,7 mm y cabe en 600 mm si el giro es
  el del largo y la sección va centrada. Esa condición no está publicada.
  La página de la serie
  publica, para la gama que incluye la MWX600, lavado y aclarado por
  inundación o aspersión, chorro dedicado, purga de aire, ultrasonidos y
  secado por aire caliente y por vacío. La receta de estudio conserva
  40 + 5 + 20 + 15 + 60 s. El catálogo no sustituye esos tiempos. La
  culata de 14,194 kg queda por debajo de 200 kg; la masa de la cuna no
  está pesada. [Gama MWX](https://www.mecwash.com/industrial-parts-washers/mwx/) ·
  [Abertura anunciada](https://www.mecwash.com/news/company-news/mecwash-unveils-the-mwx600-the-next-generation-in-aqueous-component-cleaning).
- **TEIJO** cita la descarbonización de culatas y bloques antes de
  reacondicionarlos y describe el lavado acuoso con recirculación
  filtrada. Queda por identificar una configuración con dimensiones
  útiles, colector, secado y tiempos compatibles. [Catálogo TEIJO 2025](https://teijo.no/uploads/btrlZiHZ/TEIJO_kuvasto_WEB_ver1-2025.pdf).

## Equipos de producción y auxiliares

Las cantidades de esta tabla reflejan el parque comercial aprobado (`U-45-COM`,
**VDI 3423 + DES**, reloj nominal `66,908104 s/entrada`): `116` puestos base
más la reserva condicional `OP-95` y la plaza interior de reserva `OP-20-RES`.
Respecto al antecedente histórico de `0,85` (`125` puestos), pasan a línea base
`45` centros `CUL-01` (`8+19+18`), `4` lavadoras `CUL-03`, `5` centros `TAP-01 E1`,
`1` torno `OP-20-1` en servicio (+ `OP-20-RES`), `3` `OP-60/110`, `4` `OP-90` y `2` `OP-130`.
Las cantidades de accesorios, estanterías y carretillas dependen del encaje y
de los recorridos.

| Puesto | Uds. | Datos disponibles | Dato que gobierna la implantación o el proceso |
| --- | ---: | --- | --- |
| `REC-AL`, `CUL-02/04`, `TAP-02/04`, `OP-10/140` | 7 / 6 / 12 / 4 / 3 / 3 / 2 | Bancos con dotación según ruta (`f = 0,85` manual). | Modelo de ayuda mecánica, masas con útiles, extracción, alcances y gálibo de carga. |
| `CUL-01` | 45 | **Lagun L2000** como comparador geométrico europeo del centro vertical: recorridos nativos **2.000 × 820 × 820 mm** (`Z = 820 ≥ 800 mm` de serie, cubre `900 × 650 × 800 mm`), cono `BBT40`, husillo estándar `8.000 rpm` (`18,5/26 kW` S1/S6) con opción `12.000 rpm`, cambiador ATC de `30` herramientas (`Ø76 mm` contiguo / `Ø150 mm` alterno) y cuerpo **4,800 × 3,190 × 3,385 m** (`19.000 kg`; **7,80 × 7,19 m = 56,08 m² ≤ 64,00 m²** con bandas de estudio en módulo `U-45` orientando `4,80 m` según el eje de `5,0 m`). [Ficha técnica Lagun L2000](https://www.lagunmachinery.com/en/l-2000/ficha-producto). | Plano con indexador A (`≥ Ø450 mm`, centro `≥ 225 mm`; comparador geométrico [Haas HRT310](https://www.haas.co.uk/rotaries/hrt310/) con altura de centro `228,60 mm` → volteo `Ø457,2 mm`), puente y contrapunto pendientes de oferta OEM, útiles, extracción y mantenimiento por amarre (`8+19+18` dedicados). |
| `CUL-03` | 4 | MecWash Maxi 600 / MWX600. | Cribado nominal de cámara en la ficha. Siguen sin oferta el ciclo con cuna, la masa del útil y el plano de instalación. |
| `TAP-01` | 5 | Escenario 1 (`E1`), con cuatro conjuntos preajustados en ATC (validado DES). Comparador unificado de plataforma **Lagun L2000** (`2.000 × 820 × 820 mm` de serie, cubre `800 × 700 × 500 mm`, opción de husillo `12.000 rpm` para el primer mandrinado a `~9.095 rpm`, sin requerir `18.000 rpm`; `56,08 m² ≤ 64,00 m²`). | Centro compatible con barras, cuna de 8°, amarre estabilizado, cuatro cambios de 12 s y verificación OEM/herramienta de la fresa `Ø160 mm` (`R245-160Q40-12H`) en el ATC `BBT40` (ficha limitada a `Ø76 mm` contiguo / `Ø150 mm` alterno: puesto sobredimensionado, carga manual o contraste `Ø114 mm` `RA200-114R38-13M`). |
| `TAP-03` | 1 | Lavado acuoso por cestas de cuatro. | Equipo y cuna con receta de 210 s por cesta, consumos y medidas de instalación. |
| `OP-20` | 1 + 1 res. | Haas ST-30L / CMZ TA Z1100 (`OP-20-1` en servicio + `OP-20-RES` interior). | Referencia de un torno en servicio al 82,50 % nominal + plaza contigua de reserva. Siguen sin cerrar el ciclo ofertado, las tres posiciones de amarre y el cargador. |
| `OP-30–50` | 4 | **Komatsu NTC GPM320** (escalón inmediato superior al GPM240, descartado por volteo de 240 < 248 mm): volteo máximo **Ø320 mm** (`+72 mm` sobre los 248 mm libres de preforma en eje excéntrico), longitud máx. 1.500 mm, 2 husillos, fresa interior Ø330 mm, cuerpo **6,800 × 4,680 × 3,050 m** (60.000 kg; **9,80 × 8,68 m = 85,06 m²** con bandas de estudio de 1,5/2,0 m frente al módulo histórico de 9,5 × 8,0 m). Comparador europeo multitarea turn-mill: **WFL M35/M40 MILLTURN** (volteo **Ø520 mm**, distancia entre puntos 1.000–2.000 mm). [Komatsu GPM320](https://www.komatsu.com/en-us/products/equipment/machine-tools/crankshaft-processing-machines/gpm320) · [WFL M35](https://www.wfl.at/en/machines/millturn/m30-m30-g-m35-m35-g) · [WFL M40](https://www.wfl.at/en/machines/millturn/m40-m40-g-m40x-m40x-g). | Oferta de equipo que ejecute la secuencia turn-mill con amarre continuo, gálibo real con garras y plano de periféricos. |
| `OP-60/110` | 3 compartidas | Mollart DrillSprint, 3,000 × 1,500 m para 750 mm de profundidad de taladro, motor de husillo de 7,5 kW y rango Ø2–22 mm con un husillo. Su opción de giro admite hasta Ø72 mm. Widma FLEX OH-900 publica longitudes de 500–900 mm y envolvente máxima Ø210 mm para taladrado de agujeros de aceite. [Mollart, p. 4](https://www.graffmachinetools.com/upload_area/78-baitygundrill/misc/mollart.pdf) · [Widma FLEX OH](https://www.widma.com/product/flex-series-machines/flex-oh-series-flex-machine-for-crankshaft-oil-hole-drilling/). | Cuna, alcance y ciclo de ambos programas. Verificar el acceso a galerías en OP-60, el amarre y los diez taladros de brida en OP-110, y la refrigeración con la configuración ofertada. |
| `OP-70` | 2 | Inducción con enfriador, tanque de polímero y extracción. [Gama industrial EMA Indutec](https://www.ema-indutec.com/the-company/download/). | Generador, útiles, potencia absorbida, circuito de temple y envolvente de mantenimiento. |
| `OP-80` | 3 | Candidato Nabertherm W 2200/.. A de convección, variante de 600 °C. Carga máxima 1.500 kg, cámara 1.000 × 2.250 × 1.000 mm, cuerpo 1.980 × 3.100 × 2.560 mm y calefacción trifásica de 96 kW por unidad. Quedan unos 405 kg de capacidad nominal para la cesta y accesorios de la carga de 36 piezas. [Catálogo, p. 45](https://nabertherm.com/sites/default/files/2023-05/thermalprocesstechnology_english.pdf). | Cesta, gálibo con carro extraído, carga realmente admisible con la distribución propuesta, uniformidad a 150–180 °C y ciclo de 5.040 s. La conexión puede superar la potencia de calefacción publicada. |
| `OP-90` | 4 | Plataforma JUNKER JUCRANK para rectificado de cigüeñales, comparador de familia. [Catálogo](https://www.junker-group.com/fileadmin/user_upload/Prospekte/JUNKER_JUCRANK_en.pdf). | Configuración de pieza, filtrado CBN de aceite segregado, extracción de neblina y cambio de muelas. |
| `OP-95` | 1 condicional | Reserva de superacabado. | Máquina y ciclo si se activa por `PC-CIG-6`. |
| `OP-100` | 2 | Acabado sobre apoyos rectificados. | Modelo, cuna no abrasiva y planos con accesos. |
| `OP-120` | 3 | Lavado dirigido a alta presión de galerías y secado. LPW ofrece soluciones adaptadas. [Catálogo LPW](https://www.lpw-reinigungssysteme.de/data/uploads/downloads/LPW-More-than-Cleaning.en.pdf). | Equipo que acredite ≤1,5 mg en galerías, ciclo y consumos por receta. |
| `OP-130` | 2 | CEMB ZBK200-TA, comparador de equilibrado automático. El catálogo de familia desglosa el modelo ZBK200/G/TT. [Gama CEMB](https://www.cemb.com/en/industry/balancing-machines-for-special-purpose/crankshafts/) · [Catálogo](https://www.kmc.se/wp-content/uploads/2025/05/CEMB_Crankshafts.pdf). | Capacidad y repetibilidad con la pieza real, corrección radial, ciclo, aspiración seca y acometidas del modelo ofertado. |
| `SUP-03` | Por dimensionar | ZEISS CONTURA para medición. Pall/Leica PCCL y PCCXL para extracción por enjuague a presión, con cuerpos de 2.095 × 911 × 2.304 y 2.495 × 1.215 × 2.662 mm, respectivamente. La cabina usa disolvente presurizado recirculado y requiere alimentación eléctrica y salida de extracción. [ZEISS](https://qualityforum.zeiss.com/migration/images/4521_1758ceda87d840003bcdc02d5524183a.pdf) · [Pall/Leica, p. 2](https://www.pall.com/content/dam/pall/industrial-manufacturing/literature-library/non-gated/PCC-LEICA%20datasheet%20(2).pdf). | Volumen de medida y apertura de extracción con útiles, control ambiental, rugosimetría, circuitos de extracción dedicados para Al y Fe con blanco verificado, filtrado, secado, balanza y análisis de partículas. |
| `SUP-05-06` | Reserva conceptual | KNOLL CA 100, ejemplo de centrífuga de baño auxiliar, hasta 80 l/min de emulsión o 60 l/min de aceite. La ficha publica versión de 11 kW y 2.309 mm de alto o de 15 kW y 2.366 mm, planta de cuerpo de 817 × 790 mm y cotas L1/B1 ampliadas de 1.017 × 1.230 mm y capacidad por carga de lodo de 4,2 kg o 4 l. [Sistemas centrales](https://www.knoll-mb.de/fileadmin/Home/Zentralsysteme/KNOLL-Data-sheet-Central-systems-Overall-brochure-EN.pdf) · [CA 100, p. 4](https://www.knoll-mb.de/fileadmin/Home/Einzelanlagen/Filteranlagen/Fluessigkeitszentrifuge_CA_100/KNOLL-Data-sheet-Filter-system-Fluid-centrifuge-CA100-EN.pdf). | Red segregada Al/Fe, filtración dedicada de aceite CBN, depósitos y transporte de virutas y lodos. Los caudales de la centrífuga corresponden al tratamiento interno del baño. El cálculo de la instalación debe considerar el caudal simultáneo y el tiempo de regeneración de al menos cinco minutos. |

## Estanterías y manutención

- **`ALM-PT 5N` y `ALM-ENT 5N` (línea base de optimización espacial).** La
  estantería selectiva Mecalux permite acceder individualmente a cada palé. En
  naves industriales europeas de automoción con altura libre estándar bajo
  cercha de **10,0–10,5 m**, operar ambos almacenes a **5 niveles (`5N/5N`)**
  con carretilla retráctil unifica la flota y la altura de nave (evitando
  desaprovechar gálibo sobre `ALM-ENT`, con asignación vertical ABC: niveles
  1–3 para alta rotación diaria y 4–5 para reserva y vacíos). El proyecto
  requiere plano de bastidores, luces, carga por nivel y por puntal, losa
  (planitud para retráctil), protecciones, inspección y coordinación con PCI.
  Aplicando el criterio de escalón inmediato superior sobre el `Ast` derivado
  del comparador `BT Reflex RRE200H` (abajo), se adopta **pasillo de trabajo
  de 3,60 m** para los redibujos comerciales de `I-45` y `U-45` (conservando
  `4,2 m` como antecedente de contrapesada `EFG 320`): `ALM-PT 5N` ocupa
  **3.956,04 m² (`66,6 × 59,4 m`)** y `ALM-ENT 5N` **1.204,16 m²
  (`42,4 × 28,4 m`)**, sumando **5.160,20 m²** frente a los `10.023,18 m²` de
  `3N/2N` a `4,2 m` (**−4.862,98 m²**, −48,5 %). [Paletización convencional](https://www.mecalux.com/warehouse-racking-and-shelving/pallet-racking) ·
  [Alturas y holguras de estudio](../specs/especificacion-parcela.md#altura-libre-y-ampliación).
- **Residual a la cota de 5N.** El apoyo superior de 5N está a 7.200 mm:
  cuatro pasos de 1.800 mm, y cada paso es 1.500 mm de unidad, 150 mm
  de larguero y 150 mm de holgura de colocación. La horquilla tiene que
  superar ese apoyo en el sobrelevantamiento de depósito, y esa cota
  adicional no está cuantificada. Los 7,5 m del encargo de cribado no
  son una altura calculada. Los 600 mm son el centro de la unidad de
  estudio: la base mide 1.200 mm en la dirección de las horquillas y una
  unidad centrada sitúa el centro a unos 600 mm, mientras la EFG 320
  tasa 2.000 kg a 500 mm. La coronación de la carga, 8.700 mm, es la
  cota para el gálibo bajo cercha y no es la altura de las horquillas.
- **Cierre del cribado de 5N.** Hace falta, a la vez, luz entre brazos
  mayor que la base de 1.000 mm y kilogramos impresos a 600 mm por
  encima del apoyo. El libro de datos BT Reflex de octubre de 2017
  imprime esa pareja en la tabla de capacidad real a 600 mm. El RRE200H
  con topes de apoyo marca 1.880 kg a h23 de 7.500 mm en los tres
  compartimentos de batería, de 347, 419 y 491 mm, en la fila de mástil
  tipo B. El encabezado lista 900, 1.100 y 1.300 mm entre brazos, y la
  nota dice que 1.300 mm es sin topes. 1.100 mm deja 50 mm por lado
  frente a la base de 1.000 mm. La fila anterior impresa es h23 de
  7.000 mm, por debajo del apoyo, así que 7.500 mm es el **escalón comercial
  inmediato superior**: 300 mm sobre 7.200 mm (la p. 208 del mismo manual
  publica `h3 = 7.445 mm` y `h4 = 8.046 mm` extendido, por debajo de los
  8.700 mm de coronación de carga; el escalón siguiente `h23 = 8.000 mm` marca
  `h4 = 8.547 mm`, también bajo 8.700 mm). Esa diferencia de 300 mm cubre el
  rango operativo habitual de sobrelevantamiento, pendiente de acotar con la
  luz exacta del bastidor propio. 1.880 kg queda holgadamente por encima de la
  unidad de 1.000 kg. En la misma p. 208, el `RRE200H` con mástil `Triplex
  Hi-Lo - B` publica `Wa = 1.777 mm`, `x = 433 / 361 / 289 mm` (baterías de
  347 / 419 / 491 mm) y `Ast` VDI 2198 de `2.802 / 2.853 / 2.907 mm` para palé
  `1.000 × 1.200 mm` transversal y `2.842 / 2.906 / 2.972 mm` para
  `800 × 1.200 mm` longitudinal. Aplicando la fórmula VDI 2198 (que ya incluye
  `a = 200 mm`) a nuestra orientación longitudinal de `1.000 × 1.200 mm`
  (`1.200 mm` en horquillas) resulta `Ast = 2.893 / 2.954 / 3.016 mm`. Con la
  holgura adicional `UNE-EN 15620:2022` (`+200 mm`), el margen de chasis ancho
  (`b4 = 1.100 mm`) y protecciones de puntal, el escalón operativo inmediato
  superior adoptado para el redibujo es **3,60 m** (`+584 mm` sobre el peor
  `Ast` de `3.016 mm` y por encima del mínimo de doble sentido `2 × 1,270 +
  0,900 = 3,440 m` de `UNE-EN 15620:2022`). La tabla dice horquillas estándar,
  carro estándar y desplazador lateral con o sin él, según CE. Se conserva
  `RRE200H` como comparador de referencia sin adjudicar marca. HELI CQD16 y
  CQD20 GB2SLi imprimen 1.300 kg y 1.700 kg a 7.500 mm y 600 mm, con
  900 mm entre brazos, y no abren la base. El EP CQD16/20RV2 marca
  915 mm; sus curvas no se leen sin interpolar. El cociente medio de
  ese muestreo no se aplica a ningún chasis. STILL FM-X W/EW, Linde
  R20 W y las opciones anchas del Crown ESR 1245/1265 siguen sin
  kilogramos frente a la altura. La EFG 320 llega a 7.000 mm y su curva
  publicada es de kilogramos frente al centro.
  [BT Reflex, pp. 208 y 231](https://www.kraftvelar.is/wp-content/uploads/2018/11/RRE140H-RRE250H-allar-ger%C3%B0ir.pdf) ·
  [HELI G2 1,6–2,0 t](https://helieurope.eu/wp-content/uploads/2024/02/G2-1.6-2.0-series-lithium-battery-reach-truck-80V.pdf) ·
  [EP CQD16/20RV2](https://ep-equipment.com/wp-content/uploads/2021/09/CQD16-20RV2.pdf).
- **Jungheinrich.** Las fichas VDI oficiales de las series vigentes
  se han leído en jungheinrich.de y jungheinrich.es. El `b4` del ETV
  es 940 mm en 2i, 3, 3i, 4i, C y Q; en la serie 2 el ETV 210/212 marca
  900 mm y el 214/216 marca 940 mm. El ETM marca 780 o 790 mm. Ninguna
  de esas fichas deja pasar una base de 1.000 mm ni trae kilogramos
  frente a la altura. En el ETV 214/216 el primer h3 por encima del
  apoyo de 7.200 mm es 7.310 mm, sin kg. El ETV MC 320 de la copia de
  05/2024 sigue aparte: su triplex pasa de 7.100 a 7.700 mm y tampoco
  trae la curva.
- **Crown ESR 1225-1.6.** La tabla de mástiles publica 7.525 mm de
  elevación y 8.100 mm de mástil extendido para el triplex TT Heavy
  Duty, sin el respaldo de carga. Quedan 325 mm sobre el apoyo de
  7.200 mm. La ficha da 1.600 kg nominales a 600 mm y no publica la
  residual a 7.525 mm. Para palé BSI de 1.200 × 1.000 mm, batería
  opción 6 y mástil TL, la celda de `Ast` del modelo 1.6 es 2.808 mm.
  La columna de incremento imprime +21 mm para el triplex TT y no suma
  esa cifra en la celda. Los 2.829 mm de la misma tabla son la celda TL
  del palé GMA de 1.219 × 1.016 mm. El chasis estándar deja 905 mm
  entre brazos y solapa 47,5 mm por lado si la base ocupa 1.000 mm a
  esa altura. La tabla 2 publica 1.070, 1.105 y 1.255 mm en chasis
  ESR 1245/1265. El estándar de esos dos chasis es 965 mm y no deja
  pasar la base; 1.070, 1.105 y 1.255 mm son opciones. En el tablero
  de cuatro rodillos el primer h3 por encima del apoyo de 7.200 mm es
  7.225 mm (25 mm) para 1,4 t y 1,6 t. En el de seis rodillos, el de
  2,0 t, es 7.230 mm (30 mm). El mástil inclinable del ESR 1245 de
  1,4 t y 1,6 t tiene 7.140 mm, por debajo del apoyo, y el siguiente
  escalón es 7.500 mm. Esas filas no traen kilogramos. El margen de
  25 o 30 mm no demuestra que quepa el sobrelevantamiento, que sigue
  sin cifra.
  [Crown ESR 1200, pp. 9–11](https://www.crown.com/content/dam/crown/pdfs/en-uk/specs/reach-truck-esr1200-spec-GB.pdf).
- **Linde R25 F, serie 8923.** La fila VDI junta 2,5 t, centro 600 mm
  y h3 de 7.500 mm. No hay curva de kg frente a la altura. La luz entre
  brazos es 903 mm y solapa la base de 1.000 mm. Es una retráctil de
  cuatro vías. Los R20 W-1470 y W-1670 de la serie 1120 publican 1.120
  y 1.320 mm entre brazos y dejan pasar la base. En la serie 1506 el
  primer h3 opcional por encima del apoyo de 7.200 mm es 7.255 mm
  (h4 7.810 mm), 55 mm por encima, también para R20 W-1470 y W-1670.
  El de 7.755 mm sigue siendo opcional. Esas filas no traen kilogramos.
  Las fichas leídas en linde-mh.com, .de y .es no publican la curva de
  residual frente a la altura.
  [R20–R25 F](https://www.linde-mh.com/media/Datasheets/EN_ds_r20_r25_f_8923_en_b_0125_view.pdf) ·
  [R14–R25, serie 1120](https://www.linde-mh.com/media/Datasheets/EN_ds_r14_r25_hd_w_n_1120_en_c_0323_view.pdf).
- **STILL FM-X 20/25 W y EW.** La ficha de 11/2025 publica luces entre
  brazos de 1.120 mm (W) y 1.320 mm (EW). La nominal de 2.000 o 2.500 kg
  a 600 mm va emparejada con h3 de 5.580 mm, no con el mástil alto. En
  los bloques que incluyen W y EW hay un escalón h3 de 7.200 mm, igual
  al apoyo, y el siguiente es 7.500 mm, 300 mm por encima. Esas filas
  no traen kilogramos. Las curvas del folleto son kg frente al centro
  de carga: el grupo FM-X 20 está en 2.000 kg a 600 mm y el FM-X 25 en
  2.500 kg. La frase de 1.000 kg a 13 m no nombra modelo ni centro. El
  manual trae una placa de ejemplo, con 1.500 kg a 600 mm en la fila de
  7.400 mm, y dice que solo vale la placa de la carretilla. El chasis
  estándar de FM-X 20 y FM-X 25 mide 920 mm y no deja pasar la base.
  La variante estrecha N del FM-X 20 mide 790 mm.
  [FM-X](https://data.still.de/assets/products/Vehicles/Reach_Trucks/FM-X/pdfs/FM-X_EN_TD.pdf).
- **Bastidor propio.** Sigue sin altura, tara y plano inferior. No hay
  ficha europea de ese bastidor con la luz de entrada de horquillas, y
  no se rellena el hueco con un europalé. La base exterior de estudio
  permanece en
  `almacenamiento-preliminar.json#/evidencia_operacion/carga_y_geometria`
  y `propuesta-embalaje-ciguenal.json#/hipotesis_propuesta`.
- **Transpaleta Yale MP20XUX.** Para transporte a nivel de suelo,
  carga nominal de 2.000 kg a 600 mm, elevación de 202 mm,
  1,710–1,830 m de largo y 0,775 m de ancho. `Ast` de 1,910–2,030 m
  con palé transversal de 1.000 × 1.200 mm, según horquillas.
  Batería de 24 V y 210 Ah. Comprobar autonomía, potencia de carga,
  pendiente cargada de hasta 8 %, quiebros con 28 mm de distancia
  al suelo y compatibilidad de horquillas con el bastidor.
  [Ficha EMEA, p. 2](https://www.yale.com/globalassets/coms/yale/emea/documents/pallet-trucks/mp20xux/mp20xux-series-spec-sheet-rev01-en.pdf).

## Acometidas y corrientes residuales

El horno candidato para `OP-80` tiene `96 kW` de calefacción nominal de
catálogo por unidad (`288 kW` para tres hornos). La cesta de `36` piezas y
el ciclo de `5.040 s` son hipótesis del DES. El análisis térmico, incluida
la comprobación de uniformidad con la carga prevista y el CFD, queda fuera
del TFG.

El inventario aporta al cribado de parcela los servicios requeridos y las
cargas parciales publicadas. La potencia total de conexión, la simultaneidad
y el dimensionado de acometidas y redes corresponden al proyecto de
instalaciones. [Comprobación documental por parcela](../specs/especificacion-parcela.md#suministros-y-servicios).

Como balance parcial de sólidos, la remoción de material de las tres rutas
suma **1.328,95 t/año** con la hipótesis de producción registrada.
Incluye 441,02 t/año de aluminio de culata (proxy), 61,15 t/año de aluminio
de tapa y 826,78 t/año de acero bruto removido antes de separar la fracción
CBN. Faltan las taras, la humedad y los fluidos retenidos, los reactivos
agotados, los consumibles y otras corrientes para obtener toneladas de
residuos a retirar. [Balance de flujos de residuos](distribucion-planta.md#intralogística-unidades-de-transferencia-y-encaje-comercial-compactado).

Los originales accesibles se registran con sus URL y revisiones en
`data/fuentes/catalogo.json` mediante el
[gestor de fuentes externas](gestion-fuentes.md). Las fichas Crown ESR 1200 y
Toyota BT Reflex `RRE140H–RRE250H` (octubre de 2017) están archivadas en `C8`.
Las fichas Linde R20–R25 F, Linde serie 1120 y STILL FM-X se han leído en el
dominio del fabricante y todavía no están en ese archivo. Las fichas oficiales
de Jungheinrich se han leído en su dominio y todavía no están en ese archivo.
