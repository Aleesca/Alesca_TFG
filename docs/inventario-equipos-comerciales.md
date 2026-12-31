# Inventario comercial preliminar de equipos

El [parque de partida](distribucion-planta.md#parque-de-partida-para-el-inventario-comercial)
es el dueño de los puestos y cantidades de la planta, dimensionados con
**VDI 3423 + DES**. Criterio de escalón comercial: cuando una cota calculada cae
entre dos escalones de catálogo, se adopta el **escalón comercial inmediato
superior** con margen explícito, sin exigir coincidencia exacta. Dimensiones en
ancho × fondo × alto salvo indicación contraria.

## Preselección para dimensionar las estaciones críticas

**OP-20.** La línea base aprobada adopta **un torno en servicio (`OP-20-1`)** +
**un torno de reserva instalado y equipado (`OP-20-RES`)** + **`4` plazas (`48` pz) en
`WIP-CIG-1`**, porque ante un fallo largo un solo torno acumulaba más déficit que
dos (`data/fabricacion/resultados/contraste-tornos-op20.json#/recuperacion`).
El corte presupuestado (`3` pistas de `20 mm`, `ap = 2,1 mm`, `vc = 180 m/min`,
`fn = 0,25 mm/rev`) es `24 s` (ver [ruta OP-20](rutas-fabricacion.md#fichas-de-operaciones-y-transferencias-op-10-a-op-140)):

- **Apto en cribado geométrico — Haas ST-30L:** Z `1.587 mm`, `22,4 kW`, volteo
  `Ø533 mm` (corte `Ø381` BOT / `Ø349 mm` BMT65), cuerpo `5,389 × 2,500 × 2,289 m`
  (`8,389 × 6,500 m` con bandas `1,5/2,0 m`); admite `31,375 kg`
  (`113/227 kg` plato/contrapunto, con luneta o contrapunto obligatorios por
  `L/D > 3`). [Ficha](https://haascnc.com/reference-container/Technical-Details/Machines/Lathes/st-30l.html) ·
  [Plano](https://haascnc.com/content/dam/haascnc/pdp_feed/mld/st-30l-ly-35l-ly_mld_2020-07.pdf) ·
  [RD0036](https://www.haascnc.com/service/troubleshooting-and-how-to/reference-documents/lathe-work-piece-weight-limits.html).
- **Alternativa sin plano público ni pórtico suficiente — CMZ TA Z1100:** Z
  `1.100 mm`, torneado `Ø460 mm`, sin plano de instalación publicado y con pórtico
  `GL20II` (`20 kg` / `2×10 kg`) insuficiente para `31,375 kg` (requiere `GL 100`
  o solución OEM). [Serie TA](https://www.cmz.com/en/ta-series/) ·
  [GL20II](https://www.cmz.com/es/gantry-loader/).
- Pendientes en ambos: ciclo ofertado, tres posiciones de amarre, volteo libre
  `Ø160 mm` con garras/útiles y cargador.

**CUL-03.** Se adoptan **cámaras individuales** (`230 s/entrada` =
`140 s` aut. + `60 s` maniobra + `30 s` prep.) para envolvente
funcional de `700 × 400 × 250 mm` (culata `566,9 mm`, `14,194 kg`, cuna
inclinada y colector; `CUL-3/5/6` fuera del ciclo; ver
[ruta CUL-03](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata)):

- **Apto en envolvente — MecWash MWX600 (y Maxi 600):** cámara `600 × 600 ×
  800–2.000 mm`, carga `200 kg`, cuerpo `4,254 × 2,780 × 2,500 m`
  (**Maxi 600:** `3,830 × 2,015 × 2,400 m`), cubre
  `700 × 400 × 250 mm` girada `15°` con inmersión-aspersión, chorro dedicado, ultrasonidos y secado
  aire/vacío; pendientes giro de cesta, masa de cuna, plano y receta de `140 s`.
  [Gama MWX](https://www.mecwash.com/industrial-parts-washers/mwx/) ·
  [Catálogo](https://www.mecwash.com/downloads/mecwash-brochure.pdf).
- **Pendiente de cota — TEIJO:** lavado acuoso recirculado apto en aplicación,
  sin modelo cerrado con cota útil, colector ni secado.
  [Catálogo 2025](https://teijo.no/uploads/btrlZiHZ/TEIJO_kuvasto_WEB_ver1-2025.pdf).
- **Descartado — EcoCflex 3L:** cota útil de `500 mm < 566,9 mm`.

Las fuentes externas completas constan en `data/fuentes/catalogo.json`.

## Equipos de producción y auxiliares

Las cantidades de cada puesto son las del
[parque de partida](distribucion-planta.md#parque-de-partida-para-el-inventario-comercial).
Las de accesorios, estanterías y carretillas dependen del encaje y de los
recorridos.

Los modelos de esta tabla son comparadores funcionales o geométricos.
[Costes](costes-fabricacion.md) presupuesta en varios puestos un comparable
económico de Nivel 3 distinto, como `UMC-1250` para `OP-60/110`, `PMT Prime
1086` para la CMM y `DJ-CC767` para la extracción de limpieza. Ese comparable
no sustituye la selección funcional ni acredita su aptitud.

| Puesto | Datos disponibles | Dato que gobierna la implantación o el proceso |
| --- | --- | --- |
| `REC-AL`, `CUL-02/04`, `TAP-02/04`, `OP-10/140` | Bancos con dotación según ruta (`f = 0,85` manual). | Modelo de ayuda mecánica, masas con útiles, extracción, alcances y gálibo de carga. |
| `CUL-01` | **Lagun L2000** como comparador geométrico europeo del centro vertical: recorridos nativos **2.000 × 820 × 820 mm** (cubre `900 × 650 mm` en XY y la nariz a `762,10 mm` de la retirada lateral), cono `BBT40`, husillo estándar `8.000 rpm` (`18,5/26 kW` S1/S6) con opción `12.000 rpm` (solo en `CUL-01-BRUTO`), cambiador ATC de `30` herramientas (`Ø76 mm` contiguo / `Ø150 mm` alterno) y cuerpo **4,800 × 3,190 × 3,385 m** (`19.000 kg`; **7,80 × 7,19 m** con bandas de estudio en el módulo de planta orientando `4,80 m` según el eje de `5,0 m`). [Ficha técnica Lagun L2000](https://www.lagunmachinery.com/en/l-2000/ficha-producto). | El [montaje lateral](rutas-fabricacion.md#culata) necesita Ø481,66 mm libres para la caja. La [HRT310](https://www.haas.co.uk/rotaries/hrt310/) a 228,60 mm no basta para ese barrido. Con la HRT450 a 292,10 mm faltan plano de fijaciones, puente y apoyo exterior, útiles, extracción y mantenimiento por amarre. |
| `CUL-03` | MecWash Maxi 600 / MWX600. | Cribado nominal de cámara en la ficha. Siguen sin oferta el ciclo con cuna, la masa del útil y el plano de instalación. |
| `TAP-01` | Escenario 1 (`E1`), con cuatro conjuntos preajustados en ATC (validado DES). Comparador unificado de plataforma **Lagun L2000** (`2.000 × 820 × 820 mm` de serie, cubre `800 × 700 × 500 mm`, opción de husillo `12.000 rpm` para el primer mandrinado a `~9.095 rpm`, sin requerir `18.000 rpm`). | Centro compatible con barras, cuna de 8°, amarre estabilizado, cuatro cambios de 12 s y fresa de planeado `Ø114 mm` (`RA200-114R38-13M`, DCX `127 mm`) en posiciones alternas del ATC `BBT40` (`Ø150 mm`). |
| `TAP-03` | Lavado acuoso por cestas de cuatro. | Equipo y cuna con receta de 210 s por cesta, consumos y medidas de instalación. |
| `OP-15` | [Schenck 400 TBTZ](https://www.schenck-rotec.com.au/products/product-catalog/product-details/en-400-sbrz-600-sbrz-400-mbrz.html), centradora por masas con medición y taladrado separados (`7–50 kg`, `360–790 mm`, apoyo `45–80 mm`, ciclo `25–32 s` sin carga ni descarga, `20 kVA` y envolvente no vinculante `3,9 × 4,0 × 2,0 m`; plaza de estudio `6,9 × 8,0 m` en `U-45-COM`). | Oferta de fabricante (valorada en Nivel 3 con el comparable actualizado `SM-002(A)`), cargador superior para `31,375 kg` y plano vinculante de periféricos. |
| `OP-20` | Haas ST-30L / CMZ TA Z1100 (`OP-20-1` en servicio + `OP-20-RES` interior). | Referencia de un torno en servicio + torno de reserva en la plaza contigua. Siguen sin cerrar el ciclo ofertado, las tres posiciones de amarre y el cargador. |
| `OP-30–50` | **Komatsu NTC GPM320** (escalón inmediato superior al GPM240, descartado por volteo de 240 < 248 mm): volteo máximo **Ø320 mm** (`+72 mm` sobre los 248 mm libres de preforma en eje excéntrico), longitud máx. 1.500 mm, 2 husillos, fresa interior Ø330 mm, cuerpo **6,800 × 4,680 × 3,050 m** (60.000 kg; **9,80 × 8,68 m** con bandas de estudio de 1,5/2,0 m frente al módulo histórico de 9,5 × 8,0 m). La [ficha de la serie](../data/fabricacion/fuentes/produccion/komatsu-ntc-gpm240-ficha.html) exceptúa a la GPM320 y la GPM240 del cambio de fresa sin grúa. Se incorporan **2 plumas giratorias de columna de `250 kg` con polipasto eléctrico** (una por cada dos máquinas; referencia orientativa [Vetter 250 kg, 5,0 m](https://www.ttools-shop.de/produkt/vetter-krantechnik-250kg-50m-saeulenschwenkkran-ps-verbundanker-system-elektrokettenzug/), brazo a `2,5 m`, anclaje químico en hormigón C20/25 `≥ 170 mm`). Comparador europeo multitarea turn-mill: **WFL M35/M40 MILLTURN** (volteo **Ø520 mm**, distancia entre puntos 1.000–2.000 mm). [Komatsu GPM320](https://www.komatsu.com/en-us/products/equipment/machine-tools/crankshaft-processing-machines/gpm320) · [WFL M35](https://www.wfl.at/en/machines/millturn/m30-m30-g-m35-m35-g) · [WFL M40](https://www.wfl.at/en/machines/millturn/m40-m40-g-m40x-m40x-g). | Oferta de equipo que ejecute la secuencia turn-mill con amarre continuo, gálibo real con garras y plano de periféricos. **Peso de la fresa con soporte no publicado** (`250 kg` es un supuesto a confirmar por el fabricante); como la máquina mide `3,05 m` y el brazo consultado queda a `2,5 m`, se exige **columna más alta o acceso frontal** y verificar el espesor de solera (`≥ 170 mm` C20/25, sin definir en obra civil). |
| `OP-60/110` | Mollart DrillSprint, 3,000 × 1,500 m para 750 mm de profundidad de taladro, motor de husillo de 7,5 kW y rango Ø2–22 mm con un husillo. Su opción de giro admite hasta Ø72 mm. Widma FLEX OH-900 publica longitudes de 500–900 mm y envolvente máxima Ø210 mm para taladrado de agujeros de aceite. [Mollart, p. 4](https://www.graffmachinetools.com/upload_area/78-baitygundrill/misc/mollart.pdf) · [Widma FLEX OH](https://www.widma.com/product/flex-series-machines/flex-oh-series-flex-machine-for-crankshaft-oil-hole-drilling/). | Cuna, alcance y ciclo de ambos programas. Verificar el acceso a galerías en OP-60, el amarre y los diez taladros de brida en OP-110, y la refrigeración con la configuración ofertada. |
| `OP-70` | Inducción con enfriador, tanque de polímero y extracción. [Gama industrial EMA Indutec](https://www.ema-indutec.com/the-company/download/). | Generador, útiles, potencia absorbida, circuito de temple y envolvente de mantenimiento. |
| `OP-80` | Candidato Nabertherm W 2200/.. A de convección, variante de 600 °C. Carga máxima 1.500 kg, cámara 1.000 × 2.250 × 1.000 mm, cuerpo 1.980 × 3.100 × 2.560 mm y calefacción trifásica de 96 kW por unidad, para una carga de 36 piezas. [Catálogo, p. 45](https://nabertherm.com/sites/default/files/2023-05/thermalprocesstechnology_english.pdf). | Cesta, cota del carro para la [carga con contrapesada](intralogistica-automatizada.md#carga-del-carro-de-op-80), gálibo con carro extraído, carga realmente admisible con la distribución propuesta, uniformidad a 150–180 °C y ciclo de 5.040 s. La conexión puede superar la potencia de calefacción publicada. |
| `OP-90` | Plataforma JUNKER JUCRANK para rectificado de cigüeñales, comparador de familia. [Catálogo](https://www.junker-group.com/fileadmin/user_upload/Prospekte/JUNKER_JUCRANK_en.pdf). | Configuración de pieza, filtrado CBN de aceite segregado, extracción de neblina y cambio de muelas. |
| `OP-95` | Reserva de superacabado. | Máquina y ciclo si se activa por `PC-CIG-6`. |
| `OP-100` | Acabado sobre apoyos rectificados. Misma plataforma que `OP-20` (referencia Haas ST-30L), para [tornear pistas si fallan los dos tornos](criterio-modelado-evaluacion.md#averías-largas-en-op-20-y-tap-03). En la plaza de `12 × 8 m` caben dos con el lado largo según los `8 m`: quedan `2 m` en cada extremo, `3 m` compartidos entre los dos y `1,3 m` a los lados, en vez de los `1,5 m` de `OP-20`. | Oferta, pinzas no abrasivas, manipulador para la forja de `30,4 kg`, sitio para el extractor y planos con accesos. Cambio a las garras de `OP-20` en `4 h`. |
| `OP-120` | Lavado dirigido a alta presión de galerías y secado. LPW ofrece soluciones adaptadas. [Catálogo LPW](https://www.lpw-reinigungssysteme.de/data/uploads/downloads/LPW-More-than-Cleaning.en.pdf). | Equipo que acredite ≤1,5 mg en galerías, ciclo y consumos por receta. |
| `OP-130` | CEMB ZBK200-TA, comparador de equilibrado automático. El catálogo distingue la ZBK200/G/TT (p. 3) y la AWS-K con taladrado radial (p. 5). Esta última acredita el método en la gama, sin demostrarlo para la ZBK200-TA. [Gama CEMB](https://www.cemb.com/en/industry/balancing-machines-for-special-purpose/crankshafts/) · [Catálogo](https://www.kmc.se/wp-content/uploads/2025/05/CEMB_Crankshafts.pdf). | Corrección radial y repetibilidad a 15 g·mm por plano con la pieza real, ciclo, aspiración seca y acometidas del modelo ofertado. |
| `SUP-03` | ZEISS CONTURA para medición. Pall/Leica PCCL y PCCXL para extracción por enjuague a presión, con cuerpos de 2.240 × 1.206 × 2.466 mm según la hoja propia de la PCCL y de 2.495 × 1.215 × 2.662 mm según la hoja de la serie para la PCCXL. La hoja de la serie da 2.095 × 911 × 2.304 mm para la PCCL; se reserva la medida mayor. La cabina usa disolvente presurizado recirculado y requiere alimentación eléctrica y salida de extracción. [ZEISS](https://qualityforum.zeiss.com/migration/images/4521_1758ceda87d840003bcdc02d5524183a.pdf) · [Pall PCCL, p. 2](https://pall.com/content/dam/pall/industrial-manufacturing/literature-library/non-gated/mepcclen.pdf) · [Pall/Leica, p. 2](https://www.pall.com/content/dam/pall/industrial-manufacturing/literature-library/non-gated/PCC-LEICA%20datasheet%20(2).pdf). | Volumen de medida y apertura de extracción con útiles, control ambiental, rugosimetría, circuitos de extracción dedicados para Al y Fe con blanco verificado, filtrado, secado, balanza y análisis de partículas. |
| `SUP-05-06` | KNOLL CA 100, ejemplo de centrífuga de baño auxiliar, hasta 80 l/min de emulsión o 60 l/min de aceite. La ficha publica versión de 11 kW y 2.309 mm de alto o de 15 kW y 2.366 mm, planta de cuerpo de 817 × 790 mm y cotas L1/B1 ampliadas de 1.017 × 1.230 mm y capacidad por carga de lodo de 4,2 kg o 4 l. [Sistemas centrales](https://www.knoll-mb.de/fileadmin/Home/Zentralsysteme/KNOLL-Data-sheet-Central-systems-Overall-brochure-EN.pdf) · [CA 100, p. 4](https://www.knoll-mb.de/fileadmin/Home/Einzelanlagen/Filteranlagen/Fluessigkeitszentrifuge_CA_100/KNOLL-Data-sheet-Filter-system-Fluid-centrifuge-CA100-EN.pdf). | Separación por tipo de fluido y material según [circuitos de fluidos](#circuitos-de-fluidos-de-corte-y-rectificado). Depósitos, filtración dedicada, transporte de virutas/lodos y tiempo de regeneración (≥ 5 min) corresponden al proyecto de instalaciones. |

## Estanterías y manutención

- **Almacenes `5N/5N · 3,60 m`:** bajo `10,0–10,5 m` libres, la estantería
  selectiva [Mecalux](https://www.mecalux.com/warehouse-racking-and-shelving/pallet-racking)
  a **5 niveles** (`4 × 1.800 mm`, apoyo `7.200 mm`, coronación `8.700 mm`) y
  pasillo de **3,60 m** se adoptó porque reducía la superficie de `ALM-PT` y
  `ALM-ENT` frente a `3N/2N · 4,2 m`
  ([alturas](../specs/especificacion-parcela.md#altura-libre-y-ampliación)).
- **Cribado de retráctil `5N` (`1.000 kg`, `1.200 × 1.000 mm`, centro `600 mm`):**
  - **Apto (comparador de referencia) — Toyota BT Reflex RRE200H** (oct. 2017,
    *Triplex Hi-Lo - B*): **`1.880 kg`** a `h23 = 7.500 mm` (escalón inmediato
    superior a `7.200 mm`, `h4 = 8.046 mm < 8.700 mm`), **`1.100 mm`** entre
    brazos y `Ast <= 3.016 mm` VDI 2198 -> pasillo adoptado de **3,60 m**
    (`+200 mm` `UNE-EN 15620:2022` y chasis ancho, sin adjudicar marca).
    [BT Reflex](https://www.kraftvelar.is/wp-content/uploads/2018/11/RRE140H-RRE250H-allar-ger%C3%B0ir.pdf).
  - **Descartados por luz `< 1.000 mm` o falta de curva residual a altura:**
    `HELI CQD16/20` (`900 mm`), `EP CQD16/20RV2` (`915 mm`), `Jungheinrich
    ETV/ETM` (`780–940 mm`, sin curva), `Crown ESR 1225/1245/1265` (`905/965 mm`
    estándar, opciones anchas `1.070–1.255 mm` sin kg), `Linde R25 F / R20 W`
    (`903 mm` en F; `1.120/1.320 mm` en W sin curva) y `STILL FM-X 20/25 W/EW`
    (`1.120/1.320 mm` sin kg a `7.500 mm`). `EFG 320` queda como antecedente de
    `4,2 m`. [HELI](https://helieurope.eu/wp-content/uploads/2024/02/G2-1.6-2.0-series-lithium-battery-reach-truck-80V.pdf) ·
    [EP](https://ep-equipment.com/wp-content/uploads/2021/09/CQD16-20RV2.pdf) ·
    [Crown](https://www.crown.com/content/dam/crown/pdfs/en-uk/specs/reach-truck-esr1200-spec-GB.pdf) ·
    [Linde F](https://www.linde-mh.com/media/Datasheets/EN_ds_r20_r25_f_8923_en_b_0125_view.pdf) ·
    [Linde W](https://www.linde-mh.com/media/Datasheets/EN_ds_r14_r25_hd_w_n_1120_en_c_0323_view.pdf) ·
    [STILL FM-X](https://data.still.de/assets/products/Vehicles/Reach_Trucks/FM-X/pdfs/FM-X_EN_TD.pdf).
- **Largueros y bastidores (comparador SSI Schäfer PR 600):** cada tramo lleva dos
  bastidores por nivel y el primer nivel descansa en el suelo. Se toma la unidad de
  `1.000 kg` como límite. El catálogo da la carga por par de largueros según la luz
  (p. C7) y la del bastidor según la separación entre niveles, con `DIN EN 15512:2020`
  (p. C6). La luz y la separación se redondean a la fila siguiente, que admite menos
  carga. Se adoptan el larguero **CE 110/40**, con el que está calculada la tabla de
  bastidores, y el bastidor **P95**, porque el P93 no cubre la carga del tramo. La tabla
  exige filas de cinco tramos o más y carga repartida. La lista de pedido del P95 acaba en
  `7.400 mm`, así que la coronación de `8.700 mm` necesita una altura bajo consulta. El
  tramo del plano queda más corto que la luz de catálogo más el montante, y ampliarlo alarga
  las filas. [Catálogo](https://ssi-schaefer.com/resource/blob/1193146/63e9e96a4c9504c0477820c384e37498/pallet-racking-systems-dam-download-en-15750--data.pdf) ·
  [cálculo](../scripts/distribucion_planta/comprobar_estanteria.py) ·
  `results/distribucion-planta/capacidad-estanteria.json#/largueros`, `#/bastidores` y `#/luz`.
- **Bastidor y suelo:** bastidor propio `1.200 × 1.000 mm` pendiente de altura,
  tara y luz de entrada (`buscar_contexto.py --leer data/emplazamiento/almacenamiento-preliminar.json --pointer /evidencia_operacion`
  y `propuesta-embalaje-ciguenal.json#/hipotesis_propuesta`). En suelo se toma
  como comparador la transpaleta **Yale MP20XUX** (`2.000 kg` a `600 mm`, `Ast
  1,910–2,030 m`, `24 V / 210 Ah`, pendiente `<= 8 %`).
  [Ficha Yale](https://www.yale.com/globalassets/coms/yale/emea/documents/pallet-trucks/mp20xux/mp20xux-series-spec-sheet-rev01-en.pdf).

## Acometidas y corrientes residuales

`OP-80` tiene `96 kW` nominales por horno (cesta `36` pz y
ciclo `5.040 s` de DES; análisis térmico/CFD fuera del TFG). La potencia total
de conexión y simultaneidad corresponden al proyecto de instalaciones
([parcela](../specs/especificacion-parcela.md#suministros-y-servicios)).

### Aire comprimido y reserva de compresores

Un fallo del aire comprimido para las tres familias a la vez. En una encuesta del
[DOE](https://www.energy.gov/sites/prod/files/2016/03/f30/Improving%20Compressed%20Air%20Sourcebook%20version%203.pdf),
el `35 %` de las empresas tuvo una parada imprevista del aire en doce meses y en
el `60 %` de esos casos duró dos días o más.

- **Caudal publicado y lagunas declaradas (`results/costes/censo-electrico-v300000.json` y `censo-electrico-maquinaria-especial-v300000.json`):**
  - `OP-20-1` (`Haas ST-30L`): **`113 l/min` a `6,9 bar`** (presión mínima `5,5 bar`). `OP-20-RES` tiene la misma ficha pero no produce simultáneamente.
  - `CUL-01` y `TAP-01`: el comparador geométrico `Lagun L2000` **no publica caudal de aire**. Su comparable económico `Haas VF-6/40` publica `113 l/min` a `6,9 bar` (solo referencia orientativa de plataforma, no dato adoptado del `Lagun L2000`).
  - **Sin caudal publicado (declarado sin rellenar):** `OP-30–50`, `OP-60/110`, `OP-70`, `OP-80`, `OP-90`, `OP-100`, `OP-120`, `OP-130`, `CUL-03`, `TAP-03`, `CMM` de `SUP-03` (aire seco para cojinetes neumáticos), `SUP-04`, `SUP-05-06` y cabinas de limpieza.
- **Requisito de reserva:** la sala de compresores debe incorporar **compresor de reserva** en esquema redundante (`2 × 100 %` o `3 × 50 %`, formas habituales descritas por [CAGI](https://www.cagi.org/assets/documents/pdfs/SizingTechnicalBrief.pdf)), con alternancia operativa y tratamiento (secado y filtración) acorde a la `CMM` y a los controles neumáticos. El caudal total, la potencia eléctrica y el coste quedan fuera de suma hasta recibir ofertas de los equipos.

### Circuitos de fluidos de corte y rectificado

Se adopta la **separación física en tres circuitos independientes** dentro de
`SUP-05-06`: (1) taladrina de aluminio (`CUL-01`, `TAP-01`), (2) taladrina de
acero (`OP-20`, `OP-30–50`, `OP-60/110`, `OP-100`) y (3) aceite de rectificado
CBN (`OP-90`, más `OP-95` si se activa). Esta segregación evita mezclar virutas
de aluminio, acero y lodo CBN y evita que un fallo pare toda la planta; como
`CUL-01` y `TAP-01` comparten taladrina de aluminio, el proyecto de instalaciones
debe dotar de ramales aislables y bombeo redundante a ese circuito si se exige
que un fallo en aluminio no afecte a la vez a culata y tapa.

### Protección ante corte eléctrico y orden de recuperación

No hay datos publicados sobre qué suministro para más una planta de mecanizado
de este tipo ni cuánto tarda en recuperarse; esta falta de dato se declara como
limitación. Como criterio de diseño e implantación:

- **Equipos protegidos con respaldo (SAI / parada segura):**
  1. **Controles CNC, PLC, servidores, comunicaciones, gestor de flota AGV/AMR y `SUP-03`:** SAI para cierre ordenado sin pérdida de estado, programas ni trazabilidad y para retirar palpadores en seguro.
  2. **`OP-70` (inducción):** respaldo de refrigeración de emergencia y descarga segura de bobina/generador; cualquier cigüeñal templado que no pueda entrar a revenido queda retenido para inspección.
  3. **`OP-80` (revenido):** respaldo de control y registro térmico para documentar la interrupción del ciclo y decidir la disposición de la cesta en curso.
  4. **Seguridad y contraincendios:** alumbrado de emergencia, detección/extinción (prioritaria en aceite CBN de `OP-90`) y cierre seguro de válvulas.
- **Orden de recuperación tras el restablecimiento:**
  1. Verificación de protecciones eléctricas y puesta en servicio de suministros comunes: aire comprimido a presión nominal, extracción/ventilación y los tres circuitos de fluidos.
  2. Equipos térmicos y baños (`OP-80`, `OP-70`, `CUL-03`, `TAP-03`, `OP-120`): recuperación de temperatura, evaluación de lotes interrumpidos (en especial piezas templadas pendientes de revenido) y verificación de baño.
  3. Laboratorio (`SUP-03`) y rearme seguro de la flota AGV/AMR en pasillos despejados.
  4. Arranque escalonado de máquinas CNC (priorizando `OP-20`, `TAP-01` y `CUL-01` para evitar puntas de intensidad simultáneas), retirada de piezas interrumpidas en corte y liberación tras primera pieza buena.

### Corrientes residuales

La remoción parcial de sólidos de aluminio y acero, antes de separar lodos CBN
y sin taras, fluidos ni consumibles, está en
`results/distribucion-planta/encaje-espacial-iu.json#/intralogistica_y_distancias/unidades_transferencia_y_masas/corrientes_virutas_y_lodos`.

Las fuentes accesibles constan en `data/fuentes/catalogo.json` mediante el
[gestor de fuentes externas](gestion-fuentes.md) (Crown ESR 1200 y Toyota BT
Reflex archivados en `C8`; Linde, STILL FM-X y Jungheinrich leídos en fabricante).
