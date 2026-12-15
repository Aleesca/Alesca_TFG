# Intralogística automatizada y flota AGV/AMR en `U-45`

Este documento fija el dimensionado técnico y operativo de la manutención interna
automatizada en la configuración de referencia **`U-45` comercial**
(`193,0 × 125,2 m`, `5N/5N · 3,60 m`, escenario único `V300000` con `300.000`
piezas buenas/año por familia y `5.640 h/año` en tres turnos). Su generador es
[`dimensionar_intralogistica_u45.py`](../scripts/simulacion/dimensionar_intralogistica_u45.py),
publicado en `data/fabricacion/resultados/intralogistica-automatizada-u45.json`
y reconciliado aguas abajo en `cobertura-turno-u45.json`,
`dimensionado-plantilla.json`, [`dimensionado de plantilla`](dimensionado-plantilla.md)
y [`costes de fabricación`](costes-fabricacion.md).

> **Caso de dimensionado:** se propone un **parque único compartido a tres turnos**
> de **`23` AGV/AMR físicos (`18` activos + `5` en reserva física `N+1`)**
> distribuidos en **cinco subflotas no intercambiables**, junto con **`2`
> puestos tripulados residuales por turno** justificados por simultaneidad de
> muelles (reducción de **`14` puestos/turno** frente al antecedente tripulado
> de `16`). La valoración económica del **Bloque 4.3** queda fuera de este
> documento. La implantación queda condicionada a la compatibilidad de
> vehículos, placas residuales al centro de carga real y detalle de interfaces.

## Condicionantes del layout fijo `U-45-COM`, corredores comunes e interfaces

El encaje `U-45-COM` (`encaje-comercial.json`) impone restricciones físicas que
impiden una flota homogénea e intercambiable entre almacén, taller, horno y
célula local:

| Subflota | Flujos cubiertos (`U-45-COM`) | Condicionantes físicos y tráfico común | Interfaz física en `U-45-COM` |
| --- | --- | --- | --- |
| **`ALM_5N_RETRACTIL`** *(candidato condicionado)* | `ALM-ENT` (`1.280` huecos vs `1.251` mín.) y `ALM-PT` (`4.860` huecos vs `4.821` mín.) | Pasillos `3,60 m` (`Ast <= 3,40 m`, `UNE-EN 15620:2022`), `h23 = 7,20 m` (`8,70 m` coronación); placa residual `>= 1.000 kg @ 600 mm` a plena altura sin deducir nominal sin ficha. **No transferible** con suelo | Interfaz muelle (`24,80 m` `ENT` / `46,35 m` `PT` vía paso `2,0 m`) e interfaz Este taller (`28,30 m` `ENT` / `48,15 m` `PT` hacia `TRUNK-MID1/2`); `P&D` en nivel `1` (`4` huecos/almacén <= margen `29/39`) sin invadir pasillos |
| **`TALLER_AL_HORIZ`** | `L-01, L-02, L-04, L-05, C-01..C-05, T-01..T-05` (`808.662` viajes/año) | **Sin segregación por `y`** (`Al` sube a `y = 102,6 m`): comparte `TRUNK-SEP-FE`, `TRUNK-MID1/2` y fondo de saco `TRUNK-DIV-W` (`42,4 m`). Bandejas `4` pz (`22–63 kg` netos) y bastidor `12` pz (`<= 1.000 kg` brutos de diseño `@ 600 mm` con placa residual) | `P&D` `ALM-ENT`/`ALM-PT`, `OP-IN` (`L-01`), `REC-AL`, mesas/buffers `CUL-02/03/04` y `TAP-01..04` |
| **`TALLER_FE_HORIZ`** | `L-03A, L-03B, L-06, G-02..G-06A, G-09..G-15` (`935.393` viajes/año) | **Sin segregación por `y`** (`Fe` baja a `y = 29,7 m` en `G-15` y `73,9 m` en `L-03A`): comparte `TRUNK-MID1/2`, `TRUNK-SEP-FE` y `TRUNK-DIV-W`. Cuna no abrasiva tras `OP-90` (`111–122 kg` netos) y bastidor `<= 1.000 kg` brutos (`@ 600 mm` con placa residual) | `OP-10`, `P&D` `ALM-ENT`/`ALM-PT`, `WIP-CIG-1` (`48` pz), `OP-20..OP-140` y `WIP-CIG-3` (`24` pz) |
| **`TERMICO_OP80`** | `G-06B, G-07, G-08` (`25.290` viajes/año) | Cesta de `36` pz: **`1.094,87 kg` netos** (`36 × 30,413 kg`) + **tara `<= 405,13 kg`**, bruto horno `<= 1.500 kg` (`Nabertherm W 2200/.. A` o equiv., cámara `1,00 × 2,25 × 1,00 m`, `180 °C`). Capacidad residual `>= 1.500 kg` al centro de carga real (sin deducir nominal); tiempo transferencia supuesto `15 s + 15 s` | Eje térmico `WIP-CIG-2A -> OP-80 -> WIP-CIG-2B` (`60 min`, `3` cestas / `40 m²`) `-> OP-90` por `TRUNK-CIG-M` (`6,0 m`) y `TRUNK-SEP-FE` (`5,0 m`) |
| **`CUL01_CELDA`** | `4` enlaces bahía + `2` inter-esperas (`455.196` viajes/año) | Pasillos `BR-AL1N..4` de `4,2 m` (`8 × 8 m`); tiempos estimados sobre `6` pares dedicados `(1,1,1,1)+2`, **no prueban** pool ni interfaz `4` vs `2` piezas (`0,7 × 0,6 m`). **No aparcar `7` AMR en `BASE-MAN-CUL` (`24 m²`)**: carga distribuida condicionada al detalle | Soporte local `2` pz (`0,7 × 0,6 m` en banda frontal `2,0 m`) y `16` cunas cerradas (`ESP-CUL-*` y `BASE-MAN-CUL`, donde `8` cunas vacías ocupan `9,60 m²` netos) |

### Gestión común de tráfico, contenedores protegidos y opción `OP-IN` Este

La traza real de rutas sobre el grafo ortogonal de `U-45-COM` descarta que los
flujos `O-D` estén segregados por coordenada `y`: `Al` alcanza `y = 102,6 m`
(`L-02/L-04/L-05`) y `y = 85,0 m` (`C-02`), mientras `Fe` circula por `y = 73,9 m`
(`L-03A`) y `y = 29,7 m` (`G-15`). Ambos flujos comparten `TRUNK-SEP-FE`,
`TRUNK-MID1`, `TRUNK-MID2` y el fondo de saco oeste `TRUNK-DIV-W`. La convivencia
descansa en: (1) **gestión común de tráfico FMS/RCS** con reserva de cantón en
`CR-U-COM-02/03` y exclusión de sentido único en `TRUNK-DIV-W`; y (2)
**subflotas no intercambiables y portacargas cerrados/dedicados** (bandejas y
bastidores Al frente a cunas no abrasivas y bastidores Fe) sin superficies de
contacto compartidas.

Como **opción trazada dentro del layout fijo `U-45-COM`** (evaluada en grafo
sin alterar la línea base), habilitar un punto de transferencia en la **cabecera
Este accesible de `SUP-01-07-OP-IN`** (`x = 42,0..42,4 m`, eje `TRUNK-MID1` en
`(44,9; 82,4 m)`) valida sin hojas `BR-*` y reduce **`L-01`** de `29,23 m` a
**`3,17 m`** (`3,57 m` contando la brecha de `0,40 m`, `-0,0866` eq. en `Al`) y
**`L-03A`** de `58,20 m` a **`25,80 m`** (`26,20 m` con brecha, `-0,0538` eq. en
`Fe`), sacando ambos flujos de `TRUNK-DIV-W` y del cruce `CR-U-COM-02`.

### Condición de candidato en `ALM 5N` y límites en `OP-80` y `CUL-01`

- **Comparables `5N` (candidato condicionado):** el retráctil autónomo `5N`
  requiere acreditar conjuntamente `1.000 kg @ 600 mm`, elevación `7,20 m` más
  sobrelevantamiento y `Ast <= 3,40 m` para `1.200 × 1.000 mm`. El Toyota
  Autopilot RAE160 publica `1.380 kg` a `7,00 m` y `650 mm` con mástil B y
  autocarga Li-ion; el Linde K-MATIC tiene variante de `7,20 m` y `1.450 kg`
  nominales a `625 mm` con plomo-ácido en ficha; el STILL FM-X iGo publica
  `Ast` `2.975–3.200 mm` transversal hasta `5.532 mm`. Ninguna ficha certifica
  por sí sola la envolvente conjunta con la placa residual en nivel `5` ni la
  estación `P&D` en nivel `1` sin invadir corredores.
  [Toyota](https://media.toyota-forklifts.eu/published/20602_Original%20document_toyota%20mh.pdf) ·
  [Linde](https://www.linde-mh.ie/media/Datasheets/EN_IE_ds_k_matic_5231_en_a_0224_view.pdf) ·
  [STILL](https://data.still.de/assets/products/Intralogistic_Systems/Automation/Automated_guided_vehicles/pdfs/iGo_systems_EN_TD.pdf)
- **Térmico `OP-80`:** la masa de carga es `1.094,87 kg` netos más tara de cesta
  (`<= 405,13 kg`, bruto horno `<= 1.500 kg`); su selección exige placa de
  capacidad residual al centro de carga real en el eje de toma térmico y
  verificación de los `15 s + 15 s` supuestos frente al cargador real (`1`
  activo sigue holgado incluso a `60 s + 60 s`: `0,1753` eq.).
- **`CUL-01`:** la revalidación previa usó `6` pares dedicados `(1,1,1,1)+2`
  con `15 s/pz` local y `15/10 s` en inter-esperas. Siguen **pendientes de
  verificación** el despacho real en pool común con averías y tráfico `4,2 m`, la
  transferencia motorizada `4` vs `2` piezas y la distribución de carga de
  oportunidad fuera de `BASE-MAN-CUL` (`24 m²`).

## Criterio de dimensionado, márgenes sin apilar y reserva física

1. **Cota inferior por ciclos.** La suma $\sum (V_k \cdot T_{\text{ciclo},k}) / H_{\text{anual}}$
   sin tráfico, bloqueos ni recarga da **`11,2411` vehículos equivalentes**
   (`ALM 5N` `2,1296` con distancias diferenciadas muelle/Este taller, `Al`
   `2,3998`, `Fe` `2,7932`, térmico `0,0631`, `CUL-01` `3,8554`).
   [Rjeb et al., §§2.1–2.2](https://hal.science/hal-03171181/document)
2. **Carga de oportunidad sin doble descuento en ociosidad.** Con **`10 %`** de
   recarga Li-ion dentro del **`15 %`** de margen de ociosidad (`85 %` tope) y
   **`A_tec = 98 %`**, el factor neto base es
   **`A_tec × min(0,85; 1 − p_carga) = 0,98 × 0,85 = 0,8330`**, evitando apilar
   dos veces `10 %` y `15 %`. La formulación con márgenes separados (`0,85 × 0,98
   × 0,90 = 0,7497`) se evalúa en sensibilidad.
   [Selmair et al., §§3–4](http://max.selmair.de/pdf/Selmair%20et%20al%202019%20-%20Scheduling%20charging%20operations%20of%20autonomous%20AGVs%20in%20automotive%20in-house%20logistics.pdf) ·
   [Dilefeld et al., §§3, 5, 6](https://doi.org/10.1108/lore-12-2024-0017)
3. **Activación por fórmula vs protección espacial.** Se activan por fórmula las
   subflotas no partidas (`Al`: `ceil(2,3998/0,8330) = 3`; `Fe`: `4`; térmico:
   `1`). Se protegen explícitamente `ALM_5N_RETRACTIL` como **par de zonas
   partidas** (`2` `ALM-ENT` sobre `1,2523` eq. + `2` `ALM-PT` sobre `0,8773`
   eq. = `4`) y `CUL01_CELDA` en **`6` activos** (`4+2`) al no existir contraste
   de pool ni de interfaz `2/4` piezas.
4. **Reserva física `N+1` (supuesto operativo `U-45`):** `+1` unidad física por
   subflota (`5` en reserva) excluida de la operación normal. En `ALM_5N` la
   reserva común incorpora un retardo de activación de **`120 s`** por el
   traslado entre `ALM-ENT` y `ALM-PT` (`~110 m`, `97,1 m` en grafo más acceso).

| Subflota | Carga `Rjeb` (eq.) | Viajes/año | Ciclo medio (s) | Activos base | Util. ciclo (%) | Util. / `A_tec` (%) | Standby `N+1` | Parque físico |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ALM_5N_RETRACTIL` (`2+2`) | 2,1296 | 451.734 | 95,72 | **4** (`2` ENT + `2` PT) | 53,24 | 54,33 | **1** | **5** |
| `TALLER_AL_HORIZ` | 2,3998 | 808.662 | 60,25 | **3** | 79,99 | 81,62 | **1** | **4** |
| `TALLER_FE_HORIZ` | 2,7932 | 935.393 | 60,63 | **4** | 69,83 | 71,26 | **1** | **5** |
| `TERMICO_OP80` | 0,0631 | 25.290 | 50,71 | **1** | 6,31 | 6,44 | **1** | **2** |
| `CUL01_CELDA` | 3,8554 | 455.196 | 171,97 | **6** (protegidos) | 64,26 | 65,57 | **1** | **7** |
| **Total parque único 3 turnos** | **11,2411** | **2.676.275** | — | **18** | **62,45** | — | **5** | **23** |

## Verificación DES de cola aislada (`720 h`) y contraste del núcleo

La simulación a `720 h` (`3` semillas, reserva excluida en operación normal y
`backlog_max` medido **tras** despachar) modela **colas aisladas sin congestión
multi-vehículo, sin bloqueo de cruces `CR-U-COM-01..08`, con proxy de recarga por
umbral (`+600 s`, sin curva `SoC` ni cargadores) y microparadas (`MTTR 1.500 s`)
como indisponibilidad técnica de escenario**. **No valida buffers físicos ni
promete continuidad automática de las máquinas:** acredita exclusivamente
**reducción de cola y espera máxima** ante una baja de `24 h` (`t = 240–264 h`):

- **`ALM_5N_RETRACTIL` (par de colas `2 ENT + 2 PT`, retardo `120 s` en reserva):**
  gobernado por `ALM-ENT` (`nominal` `48` misiones, `68,35 s` media). En la
  ventana de baja `240–264 h`, pasar de sin reserva a `N+1` reduce la cola de
  **`387` a `13` misiones** y la espera media de ventana de **`14.855,69 s` a
  `41,56 s`** (`máx.` `25.974,22 -> 879,32 s`; `ALM-PT` pasa de `13` a `4`).
- **`TALLER_AL_HORIZ` (`3` activos + `1` standby):** `nominal` `116` misiones
  (`179,38 s` media, `2.937,65 s` máx.). Sin reserva en ventana `240–264 h`, la
  cola sube a **`959` misiones** (`14.358,79 s` media, `24.251,67 s` máx.); con
  `N+1`, baja a **`41` misiones** (`132,34 s` media, `1.019,77 s` máx.).
- **`TALLER_FE_HORIZ` (`4` activos + `1` standby):** `nominal` **`47` misiones**
  (`75,45 s` media); baja sin reserva **`243` misiones** (`2.566,30 s` media en
  ventana, `5.255,79 s` máx.); baja con reserva **`51` misiones** (`29` en
  ventana, `56,53 s` media en ventana, `1.090,03 s` máx. `720 h`).
- **`TERMICO_OP80` (`1` activo + `1` standby):** `nominal` **`8` misiones**
  (`3,21 s` media, `6.058,18 s` máx. por solape sintético de microparada/umbral);
  baja sin reserva **`111` misiones** (`46.000,53 s` media y `86.643,15 s` máx.
  en ventana, `90.232,05 s` máx. `720 h`); baja con reserva **`5` misiones** (`0,76 s` media y `243,15 s` máx. en
  ventana, `3.832,05 s` máx. `720 h`). Que `nominal` (`8`) y `con reserva` (`5`)
  superen las `3` plazas de `WIP-CIG-2B` confirma que **los buffers físicos no
  están validados** en este DES de cola abierta.
- **`CUL01_CELDA` (`6` activos + `1` standby):** `nominal` `15` misiones (`50,39 s`
  media); sin reserva **`31` misiones** en ventana (`151,59 s` media); con
  reserva **`14` misiones** en ventana (`15` global, `52,85 s` media).
- **Contraste exclusivo del núcleo en `MotorManutencion` (`3.000` entradas):**
  **omite `L-01`, `L-03A`, `C-05`, `T-05` y `G-15`**, recarga y tráfico de pasillos.
  `bloqueo_maquina_total_s = 0,0 s` indica ausencia de bloqueo de máquina en ese
  núcleo (no ausencia de tráfico). Con `Al=3, Fe=4, térmico=1` cierra en `61,84 % /
  62,49 % / 6,33 %`; caer a `Al=2` eleva el núcleo `Al` a **`92,82 %`** y caer a
  `Fe=3` eleva `Fe` a **`83,38 %`** antes de sumar las entradas y salidas a `ALM`.

## Sensibilidades del parque AGV/AMR (sin suelos ocultos)

| Sensibilidad | Activos / físicos | Lectura técnica |
| --- | --- | --- |
| Carga oportunidad `5 %` / `15 %` en ociosidad | `18 / 23` (`0`) | `15 %` coincide con la ociosidad de `85 %` (`factor = 0,8330`) |
| Carga `20 %` (`> 15 %` ociosidad) o `A_tec = 95 %` | `19 / 24` (`+1` en `Al` a `20 %`) / `18 / 23` (`0` a `95 %`) | A partir de `> 15 %` de carga, `Al` requiere cuarto vehículo |
| **Márgenes separados** (`0,7497`, `10 %` fuera de ociosidad) | `19 / 24` (`+1` en `TALLER_AL_HORIZ`) | Recupera `Al = 4` si las ventanas de carga no coinciden con esperas |
| **Estrés combinado** (`15 %` fuera ociosidad + `95 %` `A_tec`) | `20 / 25` (`+1` `Al`, `+1` `Fe`) | `Al: 3 -> 4`, `Fe: 4 -> 5` (`factor = 0,6864`) |
| `ALM 5N` como pool único sin partición (`retardo 120 s`) | `3` act. / `4` fís. (`-1` vs `2+2`) | DES `3` act.: `89,75 s` media, `46` cola sin medir traslados cruzados `~110 m`; baja a `2` act. con `30 %` doble ciclo (`1,4907` eq.) o sin vacíos en altura (`1,5287` eq.) |
| Taller sin portacargas universal (`bastidor` ≠ `bandeja`) | `8` act. (`+1` vs `Al+Fe=7`) / `+3` fís. | `Al` sube a `4` activos (`2+2`) y exige reservas propias por tipo |
| `CUL-01` fórmula pool (`5`), sensibilidad `2/4` pz (`+15/+30 %`) y `[1,2,2,1]` | `5` (teór.) / `6` (`+15 %`) / `7` (`+30 %`) / `8+1` | A `+30 %` (`223,56 s`), la fórmula pide `7` activos y con `6` la cola DES salta de `15` a `82` (`3.683,2 s` máx.) |
| Opción cabecera Este `OP-IN` | `-0,0866` eq. `Al`, `-0,0538` eq. `Fe` | Saca `L-01` y `L-03A` de `TRUNK-DIV-W` sin modificar `encaje-comercial.json` |
| Retorno interior vacío sin O-D (`CUL-01->04`, `TAP-01->04`, `WIP-CIG-1->OP-140`) | `+0,2775` eq. `Al`, `+0,0507` eq. `Fe` | Si no lo absorbe la vuelta de `L-04/05/06`, `Al` pasa a `4` activos (`2,6773 eq.`) |
| Standby pesado compartido `Fe` / `OP-80` | `22` fís. (`-1`) | Válido solo si reserva `Fe` admite cesta `<= 1.500 kg` (`1.094,87 kg` netos + tara) al centro real |
| Operación tripulada residual `3` puestos/turno | `+1` puesto/turno | Desacopla `100 %` residuos/incidencias de las citas de muelle |

## Operación tripulada residual, calidad `SUP-03`, `S-02` y mantenimiento

- **Justificación por simultaneidad y no doble conteo (`2` puestos/turno):** con
  `15 IN (55 min) + 15 OUT (45 min)` = `25,0 h/día > 24 h` y dos articulados
  atracados en paralelo, `1` conductor colapsa (`comprobar_jornada_muelles_u45.py`).
  La carga base medida **sin doble conteo** de `S-01`/`S-02` (ya contenidos en
  `55/45 min`) ni bolsa `1.500 h` es **`0,5729` eq. (`IN`)** y **`0,4814` eq.
  (`OUT` + `W-01/02/03A` `71,10 h/año` / `2.660` viajes)**. La suma íntegra con
  `S-01`/`S-02` (`680,56 h/año` cada uno) y la **bolsa máxima de sensibilidad de
  `1.500 h/año`** (`W-03B` CBN, consumibles e incidencias, no carga medida) da
  cotas superiores conservadoras (`0,6936` y `0,8680` eq., mantenidas
  compatibles con `dimensionar_muelles_des_u45.py`).
- **Equipo tripulado residual genérico:** `2` equipos genéricos definidos por
  carga e interfaz (`<= 1.000 kg` bastidor `1,20 × 1,00 m` sobre rampa `UNE-EN
  1398` y contenedor `500 kg` viruta/CBN en `SUP-05-06`, contrapesado/apilador/
  transpaleta por concretar en detalle sin preadjudicar transpaleta única).
- **Vacíos `S-02` en consistencia `1:1`:** se contabilizan **una sola vez** en
  `ALM-ENT` vía `S-02 = 75.000` (`1:1` con `S-01`); la diferencia de `+867`
  bastidores/año frente a `3 × 25.289 = 75.867` entradas (`+1,16 %`) se calibra
  como margen explícito (`+0,0069` eq. `5N`), y el eventual retorno interior sin
  arco `O-D` en matriz se cuantifica aparte (`+0,2775` eq. `Al`, `+0,0507` eq. `Fe`).
- **Flujos de calidad `Q-S-*` reconciliados con `SUP-03`:** usando las
  frecuencias de `metodo-humano-sup03.json`, el traslado `1 a 1` sin agrupar
  (`Q-S-TAP-CMM/EXT`, `Q-S-CUL/EXT`, `Q-S-CIG-120/140` y metalografía) sumaría
  `2.519,63 h/año` (`0,4467` eq.), superior a la holgura del técnico `SUP-03`
  (`1.996,1 h/año` sobre `4.794 h`). Bajo **supuesto operativo**, el muestreo
  rutinario se asigna por **rutas agrupadas** (`629,91 h/año` en lotes de `4`
  o `209,97 h/año` en lotes de `12`) al `verificador_calidad_planta` / `SUP-03`,
  y las cuarentenas `QT-*` (`ND`) al apoyo residual sujeto a aviso, **sin
  afirmar cobertura extra sin verificar**.
- **Mantenimiento e indisponibilidad:** el preventivo aplica la hipótesis
  existente de `simular_cobertura_turno_u45.py` (`15 h` L-V + `20 h` fuera de
  turno por medio) sobre **`25` medios** (`23` AGV/AMR + `2` tripulados):
  **`375,0 h/año` L-V + `500,0 h/año` fuera de turno = `875,0 h/año`**. El
  correctivo AGV queda **por resolver** (las microparadas `2 %` / `MTTR 1.500 s`
  son indisponibilidad de escenario y no acreditan horas-persona de reparación).
- **Reconciliación aguas abajo cerrada:** la reducción de `24 -> 23` AGV físicos
  (`19 -> 18` activos; `-35,0 h/año` de preventivo, `-20,0 h/año` fuera de
  turno) ya está incorporada en `intralogistica-automatizada-u45.json`,
  `cobertura-turno-u45.json` (`4.844,0 h/año` fuera de turno),
  `dimensionado-plantilla.json`, [`dimensionado de plantilla`](dimensionado-plantilla.md)
  y [`costes de fabricación`](costes-fabricacion.md).

## Reproducción (solo lectura) y cuestiones pendientes

```powershell
.\scripts\uv.ps1 run --locked ruff check scripts/simulacion/dimensionar_intralogistica_u45.py
```

Permanecen abiertos para ingeniería de detalle: (1) placa residual de retráctil
`5N`, cesta térmica (`<= 1.500 kg` brutos) y bastidor (`<= 1.000 kg`) al centro
de carga real; (2) despacho de pool `CUL-01`, transferencia `4` vs `2` piezas y
carga distribuida fuera de `BASE-MAN-CUL`; (3) confirmación de rutas agrupadas
`Q-S-*`, frecuencias `QT-*`/`W-03B` y equipo residual genérico; (4) simulación
multi-vehículo con bloqueo de cruces `CR-U-COM-01..08`, fondo de saco
`TRUNK-DIV-W`, buffers físicos (`WIP-CIG-2B` etc.) y cargadores reales (para
**Bloque 3** y **Bloque 4.3**); y (5) tasas empíricas de correctivo AGV.

## Contrastes exploratorios de seis enlaces y tráfico

El cálculo actualizado incluye dos ensayos adicionales independientes, no una
validación conjunta de las líneas y la circulación. En el ensayo de seis enlaces
de CUL-01 se agrupan seis servicios por cada lote, con ciclos supuestos de
91,34 a 225,40 s, retornos de cunas y recargas. En 720 h y tres semillas, la
espera media de despacho es 385,42 s con vehículos dedicados y 14,94 s con un
pool de seis; las esperas máximas son 10.970,71 y 1.402,88 s, respectivamente.
Con una baja de 24 h en el pool, el máximo es 2.769,17 s sin reserva y
2.340,99 s con reserva. Las semillas entre modos no son idénticas. Los soportes
de dos piezas se enumeran, pero su capacidad no limita los despachos en este
ensayo: esos resultados no demuestran el encaje ni la ausencia de falta de
material. El reparto supuesto concilia seis activos y una reserva de la celda
con los 18 activos y cinco reservas de la planta, sin añadirlos al parque.

El segundo ensayo representa 240 h, tres semillas, tráfico por cruces,
recarga, relevo y baja de un vehículo durante 24 h. Para la subflota de aluminio,
la espera media de despacho pasa de 182,88 s en nominal a 3.990,24 s con baja
sin reserva y 177,04 s con reserva; son escenarios de semillas distintas. Las
esperas superiores a 1.800 s son un indicador de demora, no una medición de
máquinas sin material. El cruce 08 no recibe viajes en la asignación ensayada;
las rutas de algunos flujos no tienen cruce asignado. Los cruces son reservas
temporales simplificadas, no trayectorias continuas ni un modelo de peatones,
cargadores, buffers y bloqueos acoplado a la producción. La recuperación de
la línea y la suficiencia de las reservas quedan pendientes de comprobar.
