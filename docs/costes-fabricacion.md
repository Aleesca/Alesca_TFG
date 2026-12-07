# Costes de fabricación

## Función

Este documento fija el marco de partida para el estudio de costes de fabricación
del TFG. Define la frontera del estudio, las capas y bloques de coste, las reglas
para evitar duplicidades, los criterios de trazabilidad de datos y estimaciones,
y el orden en que se abordarán los entregables siguientes.

## Condiciones vigentes de partida

El estudio económico se apoya en decisiones ya cerradas en sus documentos dueños
y no las reabre:

- **Emplazamiento único:** parcela `I-12` de Tarancón (Cuenca), adoptada como
  emplazamiento vigente en la
  [definición del emplazamiento](definicion-emplazamiento.md#estado-de-la-decisión).
  La exclusión del proyecto de nave y de los costes de obra recogida en aquel
  documento pertenece a la fase de cribado de parcelas y no impide estimar aquí
  el bloque de emplazamiento y nave sin reabrir la elección de Tarancón.
- **Distribución y plantilla:** configuración interior comercial `U-45` en la
  [distribución en planta](distribucion-planta.md) y dotación simultánea en el
  [dimensionado de plantilla](dimensionado-plantilla.md). El análisis de costes
  no bloquea las relaciones funcionales ni el encaje de `U-45`.
- **Escenario único de producción:** `V300000` (`300.000` piezas buenas/año por
  familia; `303.461` entradas por familia con la hipótesis `η = 0,9906` y
  reserva binomial; `5.640 h/año` de apertura productiva; `304` muestras
  destructivas anuales en cigüeñal descontadas de las entregables sin alterar
  `η` ni `303.461`), fijado en
  [rendimiento de producción](rendimiento-produccion.md) y
  [criterio de modelado y evaluación](criterio-modelado-evaluacion.md#vaciado-y-rearranque-con-lavado-dedicado).
  **No queda ningún otro escenario de volumen pendiente.**
- **Piezas, preformas, rutas y equipos:** culata (`AlSi7MgCu0.5 T5`), tapa de
  culata (`EN 1706 AC-46000-D-F`) y cigüeñal (`42CrMo4 +QT`) según la
  [definición técnica de piezas](definicion-tecnica-piezas.md), el
  [diseño de fabricación](diseno-fabricacion-estudio.md), las
  [rutas de fabricación](rutas-fabricacion.md) y el
  [inventario de equipos comerciales](inventario-equipos-comerciales.md).

## Frontera, capas y bloques

Se retira la expresión «coste completo por familia», propia de estructuras que
absorben gastos comerciales y generales de empresa. El estudio adopta una
estructura aditiva en dos capas:

- **Coste de preforma (pieza bruta):** material directo comprado en estado de
  entrada a la ruta para cada familia, sin transporte externo. Si una referencia
  pública no permite desagregar el flete, se deja constancia explícita.
- **Coste de transformación en planta:** suma de los recursos internos de
  fabricación (laboral de fabricación, energía y fábrica).
- **Coste de fabricación en planta:** suma del coste de preforma y del coste de
  transformación en planta.

Cuando se cuantifique en bloques posteriores, el resultado se expresará en
`€/año` y en `€/pieza buena` por familia (tomando `300.000` piezas buenas/año
como referencia unitaria).

### Bloques de recurso y eje operativo

El coste de fabricación en planta se organiza en **cuatro bloques de recurso** y
**un eje operativo transversal**:

1. **Preformas / pieza bruta:** preforma comprada por familia sobre las entradas
   del programa (`303.461`), sin añadir merma externa de proveedor.
2. **Laboral de fabricación:** personal directo e indirecto de planta (operación,
   manutención interna, control de calidad y **mantenimiento propio**).
3. **Energía:** suministro eléctrico de los equipos de proceso y de los
   servicios generales de la nave.
4. **Fábrica:** suelo y nave en Tarancón, maquinaria y medios de manutención
   interna, mantenimiento externo, repuestos y consumibles de mecanizado y
   lavado.
5. **Eje operativo — Proceso (tiempos de ciclo, tiempos muertos y rendimiento):**
   no es un quinto bloque de gasto. Induce consumos, sirve para repartir los
   recursos compartidos y permite cuantificar la subactividad asociada a paradas
   y rechazos.

### Reglas de consistencia y anti-doble conteo

- **Reparto por uso:** los recursos compartidos se asignan según el uso medido
  o modelado por familia, nunca a partes iguales.
- **Sin tarifa horaria superpuesta:** no se añade una tarifa genérica de
  hora-máquina sobre partidas que ya contabilizan personal, energía o
  amortización de equipos.
- **Corte limpio de mantenimiento y consumibles:** el personal propio de
  mantenimiento se imputa exclusivamente en **Laboral**; las contratas externas,
  repuestos, herramientas, taladrina y consumibles de lavado se imputan
  exclusivamente en **Fábrica**. No se aplican ratios globales sobre inversión
  que incluyan mano de obra propia ya contabilizada.
- **Rechazos y muestras destructivas:** las `303.461` entradas y las `304`
  muestras destructivas anuales de cigüeñal (ya contenidas en esas entradas) se
  absorben en el coste anual de la familia al referirlo a la pieza buena, sin
  crear un recargo separado de no calidad ni duplicar preformas.
- **Viruta y chatarra recuperable:** se tratan como **crédito no modelado**
  (valor residual nulo por criterio conservador) y no se descuentan del coste de
  transformación.

## Qué queda fuera

Quedan fuera de la frontera del estudio de costes por corresponder a la
estructura comercial y corporativa ajena al coste de fabricación en planta:

- Logística externa de entrada y salida.
- Comercialización y distribución al cliente (entendida como entrega externa; la
  manutención interna forma parte de la planta).
- Precio de venta, margen comercial y gastos generales corporativos ajenos a
  fabricación.

Quedan además fuera de este documento las claves detalladas de imputación de
los bloques de Fábrica y Transformación interna y cualquier edición en
`TFG_Memoria/`.

## Trazabilidad de datos y estimaciones orientativas

Toda magnitud que se incorpore en los bloques posteriores deberá clasificarse en
uno de estos tres niveles:

1. **Dato interno del TFG:** enlaza el documento dueño o el registro del almacén
   e indica su naturaleza (decisión vigente, medición, derivación o hipótesis;
   por ejemplo, `η = 0,9906` es hipótesis del caso).
2. **Referencia pública directa:** recoge emisor, URL y localizador, fecha de
   publicación o vigencia, fecha de consulta, valor, unidad y condiciones. No se
   restringe a estadística oficial: sirven anuncios comerciales, tarifas
   publicadas, convenios o listas de precios con alcance explícito.
3. **Estimación orientativa documentada:** cuando no exista un precio local
   exacto en Tarancón o una tarifa publicada para un equipo o preforma concreta,
   se autoriza estimar a partir de referencias públicas orientativas de otros
   municipios o zonas de la provincia de Cuenca o de comparables industriales.
   Toda estimación deberá registrar: partida y objeto de destino, fuente y valor
   original del comparable, criterio de selección, diferencias relevantes,
   ajustes reproducibles, valor o intervalo adoptado y límites de validez.

Requisitos mínimos de documentación al estimar cada partida futura:

- **Suelo o nave:** municipio, superficie de referencia y régimen (compra o
  alquiler).
- **Máquinas y medios:** modelo comparable, estado (nuevo o usado),
  configuración y servicios incluidos.
- **Preformas / pieza bruta:** aleación, estado de suministro, proceso de
  conformado (fundición o forja), masa bruta, volumen de lote y si incluye
  utillaje. Una cotización de metal base respalda solo el componente de materia
  prima, no la preforma conformada completa.

Una estimación orientativa documentada aporta un orden de magnitud trazable y
autosuficiente para el estudio académico, dentro de los límites explícitos de
sus hipótesis y comparables. **El estudio de costes se sostiene por sí mismo
dentro de estos tres niveles, sin depender de solicitudes de presupuesto ni de
ofertas comerciales externas:** cualquier partida sin tarifa pública directa se
cierra dentro del propio modelo mediante estimación orientativa documentada
(Nivel 3) con fuentes, ajustes reproducibles e intervalos explícitos.

## Bloque 1: Preformas / pieza bruta (`V300000`)

La evaluación reproducible de este bloque se genera con
[`scripts/fabricacion/calcular_costes_preformas.py`](../scripts/fabricacion/calcular_costes_preformas.py)
y se guarda en el almacén canónico SQLite en
`data/costes/resultados/costes-preformas-v300000.json` (consulta pública del
`2026-12-06` realizada con Codex `gpt-6-luna`, razonamiento `medium`, y Exa,
priorizando España y Europa).

### Parámetros internos de partida (Nivel 1)

Se aplican las identidades de escala del programa `V300000`:
`€/año = €/preforma × 303.461` y `€/pieza buena = €/año ÷ 300.000`, sin añadir
merma externa de proveedor sobre las `303.461` entradas por familia, con las
`304` muestras destructivas de cigüeñal ya contenidas en esas entradas, con
crédito nulo por viruta/chatarra y con el transporte externo fuera de frontera.

| Familia | Material y proceso de suministro | Tratamiento e inspección en origen | Masa bruta nominal | Entradas/año |
| --- | --- | --- | ---: | ---: |
| Culata (`PF-CUL-J`) | `AlSi7MgCu0.5`, fundición por gravedad en coquilla con machos de arena (GDC) | `T5`; certificado `EN 10204 3.1`, dimensional, dureza HBW, LP, tracción y END interno por lote | `15,4235 kg` | `303.461` |
| Tapa de culata | `EN 1706 AC-46000-D-F` (`AlSi9Cu3(Fe)`), inyección a alta presión (HPDC) | Estado `F` (sin TT); tolerancias `ISO 8062-3` asimétricas en junta y control `PC-TAP-1` | `5,7822 kg` | `303.461` |
| Cigüeñal | `42CrMo4 (1.7225)`, forja en estampa en caliente (`UNE-EN 10243-1`) | Bonificado `+QT` en origen (inducción en planta); propiedades por sección, integridad/END y lote | `30,413 kg` | `303.461` (incl. `304` destructivas) |

### Referencias públicas de metal base nominal (no adoptables como preforma)

Las cifras siguientes multiplican referencias públicas de metal o barra por la
masa bruta nominal de cada familia. **No representan el coste de la preforma
conformada** ni constituyen cotas inferiores garantizadas, porque incluyen
flete no separable (`DAP`/`DDP`), canal minorista, desfases de fecha o diferencias
de aleación, y omiten el rendimiento metálico interno del proveedor (mazarotas,
canales o rebaba), la conversión, los utillajes, los tratamientos y los ensayos.

| Familia | Nivel | Fuente y referencia unitaria (consulta `2026-12-06`) | Flete / entrega | Ref. metal nominal (`€/preforma`) | Ref. metal nominal (`€/año`) | Ref. metal nominal (`€/pieza buena`) | Sesgos y límites principales |
| --- | :---: | --- | --- | ---: | ---: | ---: | --- |
| Culata | 3 | LME Cash (`2.997,50 USD/t`, `2026-12-04`, Westmetall) + prima Fastmarkets `MB-AL-0339` PFA Si7 (`975–1.075 USD/t`, prom. `2026-05`), al cambio informativo BCE `1 EUR = 1,0801 USD` (`2026-12-04`) → `3,68–3,77 €/kg` | `DDP` Alemania con CBAM (`flete_separable: false`) | `56,73–58,15` | `17.214.157–17.647.490` | `57,38–58,82` | Suma ilustrativa asíncrona (desfase de 7 meses); aleación PFA Si7 de ruedas sin `0,5 % Cu` (Raffmetal confirma `EN AB-45500` sin precio); sin GDC, machos, coquilla, `T5` ni `3.1`/END. |
| Tapa de culata | 2 | Fastmarkets `MB-AL-0005` lingote `DIN 226/A380` (`2.430–2.530 €/t`, `2026-01-23`) → `2,43–2,53 €/kg` | `DAP` Europa (`flete_separable: false`) | `14,05–14,63` | `4.263.853–4.439.321` | `14,21–14,80` | Lingote secundario entregado; sin rendimiento metálico HPDC, prensa, desbarbado, molde ni `PC-TAP-1`. |
| Cigüeñal | 3 | Barra redonda laminada `1.7225+QT Ø100 mm` en stock (Dobrosteel, `2,10 €/kg` sin IVA). Recargos parciales aparte: Ovako (`423,80 €/t` aleación+chatarra, `2026-01`) y Sidenor (`383 €/t` chatarra, aleantes y `89–103 €/t` energía, `2026-12`), sin precio base SBQ | Desconocido (`flete_separable: null`) | `63,87` (ref. minorista) | `19.381.235` | `64,60` | Tarifa minorista sin fecha ni flete de barra ya `+QT`, no contrato SBQ de `~9,2 kt/año` netas; sin rebaba de forja, prensa pesada, matrices, `+QT` post-forja ni END. |

### Estado del coste de preforma conformada

No se han localizado tarifas públicas europeas directas de preforma conformada
para `303.461` unidades/año en ninguna de las tres familias. Descartado el
recurso a solicitudes de presupuesto externas por ser inviable en el alcance del
TFG, el cierre de este bloque requiere construir una **estimación orientativa
documentada (Nivel 3)** autosuficiente (materia prima con rendimiento metálico,
conversión por proceso y amortización de utillajes a partir de literatura
técnica y comparables reproducibles). Mientras se elabora dicho modelo Nivel 3,
la capa de preforma conformada queda registrada como **pendiente de estimación
Nivel 3**:

| Familia | Estado | `€/preforma` | `€/año` | `€/pieza buena` | Partidas que deberá modelar la estimación Nivel 3 |
| --- | --- | :---: | :---: | :---: | --- |
| Culata (`PF-CUL-J`) | Pendiente de estimación (Nivel 3) | `—` | `—` | `—` | Lingote `AlSi7MgCu0.5` `EXW`, conversión GDC con machos y rendimiento metálico, amortización de coquillas/cajas de machos, `T5`, certificado `3.1` y END. |
| Tapa de culata | Pendiente de estimación (Nivel 3) | `—` | `—` | `—` | Conversión HPDC y rendimiento metálico interno, molde e insertos recurrentes a `303.461 u/año`, desbarbado/granallado, `PC-TAP-1` y ajuste a condición `EXW`. |
| Cigüeñal | Pendiente de estimación (Nivel 3) | `—` | `—` | `—` | Barra/palanquilla SBQ `42CrMo4` gran serie, forja en estampa pesada y aprovechamiento por rebaba, juegos de matrices, `+QT` post-forja, END (`UT`/`MT`) y ajuste a condición `EXW`. |
| **Total bloque preformas** | **Pendiente de estimación (Nivel 3)** | `—` | `—` | `—` | El coste de fabricación en planta se sumará al cerrar la estimación Nivel 3 de las tres familias. |

### Comparables contextuales no equivalentes y restricciones técnicas

- **Agregados sectoriales y clasificación estadística:** la European Foundry
  Federation (EFF, tablas `2024`) arroja cocientes agregados de toda la
  fundición no férrea de `7,50 €/kg` en España (`1.009 M€ / 134,6 kt`) y
  `5,56 €/kg` en el total EFF (`19.928,7 M€ / 3.580,8 kt`, cobertura incompleta);
  EUROFORGE (`2024`) publica únicamente tonelajes de forja en estampa cerrada
  (`259 kt` en España; `3.339 kt` en Europa) sin facturación; y la lista
  PRODCOM `2024` del INE (`24.53.10.10`, `25.50.12.20`, `28.15.22.30`) es solo
  clasificación de códigos heterogéneos. Ninguno constituye una tarifa por pieza.
- **Literatura técnica de proceso (no extrapolable a `V300000`):** Bonollo et al.
  (`2005`, caja GDC de `13 kg`, `2.143 u/año`), Casarotto (`2011`, HPDC
  `7.000 u/año` con `37 %` material en una oferta de `2009`), el proyecto europeo
  REFORCH (`2014`, cigüeñal de 2 cilindros en `38MnVS6`, que documenta
  aprovechamiento convencional de `60–80 %` por rebaba y peso del material de
  hasta el `50 %`), la tesis del Politecnico di Torino (`100.000–250.000` ciclos
  orientativos por molde HPDC y `50.000–100.000` por insertos) y Čada & Matěj
  (`2023`, renovación de insertos de forja tras `15.000` piezas en `C45E`)
  confirman la estructura de costes y el carácter recurrente de los utillajes a
  `303.461 u/año`, pero no aportan ajustes reproducibles para calcular `€/preforma`.
- **Restricción de capacidad en forja de cigüeñal:** Comforsa (España) publica
  capacidad de forja bruta de cigüeñales en prensa de `8.000 t` hasta `40 kg`
  (cubre los `30,413 kg`), pero con longitud máxima de **`600 mm`**, inferior a
  los **`732,7 mm`** de la preforma del caso. Este límite técnico acota el tipo
  de línea de forja pesada (`>8.000 t`) que debe tomarse como referencia en la
  estimación Nivel 3 del cigüeñal.
- **Gestión de fuentes:** no se han incorporado PDFs externos al gestor de
  fuentes (`scripts/fuentes.ps1`) porque ninguna cifra de esos documentos
  contextuales se adopta como precio de preforma; todas las URL, emisores y
  fechas quedan trazados en `data/costes/resultados/costes-preformas-v300000.json`.

## Bloque 2: Laboral de fabricación (`V300000`)

La evaluación reproducible de este bloque se genera con
[`scripts/fabricacion/calcular_costes_laboral.py`](../scripts/fabricacion/calcular_costes_laboral.py)
y se guarda en el almacén canónico SQLite en
`data/costes/resultados/costes-laboral-v300000.json` (consulta pública del
`2026-12-06` realizada con Codex `gpt-6-luna`, razonamiento `medium`, y Exa, y
contrastada directamente contra la API del INE para las tablas ETCL `6044` y
`6061`). Todas las cifras se expresan en **coste empresa anual (`2026`)**, sin
antigüedad ni complementos variables o voluntarios.

### Parámetros internos de partida y frontera (Nivel 1)

Se parte sin reabrirlas de las decisiones cerradas en
[dimensionado de plantilla](dimensionado-plantilla.md) y en
`data/fabricacion/resultados/cobertura-turno-u45.json`:

- **Dotación simultánea y frontera de personal:** `101` puestos operativos por
  turno (`78` directos + `23` indirectos) en `5.640 h/año` de apertura
  productiva (que ya contienen los `3` turnos de `8 h/día`; no se multiplica por
  `3`). Queda explícitamente fuera el personal diurno de `SUP-08` (`P2/P3` y
  recepción general).
- **Directos por familia (`78` puestos/turno):** `44` en culata (`38`
  polivalentes `CUL` + `2` `CUL-03` + `4` de recepción común `REC-AL`), `17` en
  tapa (`13` polivalentes `TAP` + `4` de `REC-AL`) y `17` en cigüeñal
  (`OP-10`..`OP-140`). Se referencian a `300.000` piezas buenas/año por familia
  (con las `303.461` entradas y las `304` muestras destructivas de cigüeñal ya
  absorbidas en la carga).
- **Indirectos en bolsa total planta (`23` puestos/turno, sin reparto):** `16`
  conductores de manutención interna (`13` línea `U-45` + `3` muelles/almacén/residuos
  conciliados), `3` mantenedores propios (`1` mecánico/hidráulico + `1`
  eléctrico/CNC-PLC + `1` polivalente), `2` calidad/metrología (`1` técnico de
  laboratorio `SUP-03` + `1` verificador de planta) y `2` utillaje/coordinación
  (`1` técnico de utillaje/preajuste `SUP-04` + `1` coordinador/jefe de turno).
  Su reparto entre familias queda diferido al eje operativo de Proceso.
- **Corte de mantenimiento fuera de turno:** los `3` mantenedores propios por
  turno cubren el correctivo y el preventivo L–V (`4.013,5 h/año`). Las
  **`4.664,0 h/año`** de preventivo fuera de turno (sábados, parada de agosto y
  campañas OEM/`FEM 4.004`) quedan fuera de este bloque y asignadas al futuro
  **Bloque 4.4** como criterio de modelización para respetar el tope legal de
  `80 h/año` de horas extraordinarias (`ET art. 35.2`) sin reabrir la dotación
  de `101` puestos.
- **Equivalencia en nómina:** `P_eq = n × H / (J × (1 − a))` y
  `P_nom = techo(P_eq)` aplicado por cada familia o rol/especialidad no
  intercambiable (sin polivalencia entre familias ni entre especialidades
  técnicas). En el caso base se adopta **`a = 0 %`** como cota inferior
  explícita (vacaciones y pausas ya absorbidas en `J` y en los `+6` correturnos
  de `U-45`).

### Base salarial y cotización empresarial (`2026`)

Se adopta el **Convenio Colectivo del Metal para la provincia de Cuenca
(`2025–2028`)** (código REGCON `16000185011981`, BOP de Cuenca n.º 27 de
`2026-03-04`, anuncio `495`), con jornada efectiva `J = 1.774 h/año` (`2026`,
art. 26; `1.770 h/año` en `2028`), `22` días laborables de vacaciones L–V
(art. 28), `3` pagas extraordinarias de `30` días de `SB + CC` (art. 15 →
núcleo `15 × (SB + CC)`), **plus salarial de grupo** por día efectivo más
vacaciones (`1.774 / 8 + 22 = 243,75` días/año, art. 5, vigente desde
`2026-01-01` en sustitución del transporte), **plus de turnicidad** de tres
turnos (`10 % × SB × 12` meses, arts. 14 y 28) y **plus de nocturnidad** para
las horas trabajadas entre las `22:00` y las `06:00` (`ET art. 36`). El art. 11
del convenio fija el plus en el `25 %` del valor de la hora ordinaria. El
modelo limita la base de ese plus a `(núcleo + plus de grupo anual) / J` e
incorpora la turnicidad al bruto por separado. Al cumplirse el requisito de
habitualidad del art. 28 (`≥ 7` de los `11` meses anteriores por rotación
uniforme a tres turnos), la nocturnidad incluye su parte proporcional en los
`22` días de vacaciones (`243,75 × 8 / 3 = 650,0 h/año` retribuidas en `2026`).

Para la **cotización empresarial TGSS `2026`** (`Orden PJC/297/2026`, `RDL
3/2026`, `RDL 2/2023`, `LGSS DA 61.ª` en `CNAE-2025`): contingencias comunes
`23,60 %`, desempleo indefinido `5,50 %`, FOGASA `0,20 %`, formación profesional
`0,60 %` y MEI empresa `0,75 %` (`30,65 %` ordinaria) más **AT/EP División 29**
(`29.32`, fabricación de componentes de vehículos de motor: `1,60 %` IT +
`1,20 %` IMS = `2,80 %`), total **`33,45 %`**. Como comprobación orientativa
sobre el bruto anual prorrateado entre `12` (`1.681,89–2.021,08 €/mes`), todos
los grupos profesionales superan la base mínima mensual de los grupos de
cotización TGSS `3` (`1.435,20 €`) y `4–7` (`1.424,40 €`) así como la base
mínima diaria de `31` días de los grupos de cotización TGSS `8–10` de oficiales
y especialistas (`47,48 €/día → 1.471,88 €`), y quedan muy por debajo de la base
máxima (`5.101,20 €/mes`), con cotización adicional de solidaridad nula
(`0,00 €`).

| Grupo Cuenca `2026` (Anexo III) | `SB` (`€/mes`) | `CC` (`€/mes`) | `PG` (`€/día`) | Núcleo `15×(SB+CC)` (`€`) | Plus Grupo `243,75 d` (`€`) | Turnicidad `10 % SB` (`€`) | Nocturnidad `25 %` (`650 h`, `€`) | Bruto anual (`€`) | SS empresa `33,45 %` (`€`) | Coste empresa anual (`€`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `3` (Jefe taller cualif.) | `1.173,04` | `122,89` | `6,11` | `19.438,95` | `1.489,31` | `1.407,65` | `1.917,05` | `24.252,96` | `8.112,62` | **`32.365,58`** |
| `4` (Téc. lab., Encargado gran emp.) | `1.139,72` | `119,40` | `5,93` | `18.886,80` | `1.445,44` | `1.367,66` | `1.862,45` | `23.562,35` | `7.881,61` | **`31.443,96`** |
| `5 I` (Oficial 1.ª) | `1.097,60` | `114,99` | `5,71` | `18.188,85` | `1.391,81` | `1.317,12` | `1.793,61` | `22.691,39` | `7.590,27` | **`30.281,66`** |
| `5 II` (Oficial 2.ª, Cond. maq.) | `1.063,14` | `111,38` | `5,53` | `17.617,80` | `1.347,94` | `1.275,77` | `1.737,28` | `21.978,79` | `7.351,91` | **`29.330,70`** |
| `6 I` (Oficial 3.ª / P. Almacén) | `1.031,55` | `108,07` | `5,37` | `17.094,30` | `1.308,94` | `1.237,86` | `1.685,75` | `21.326,85` | `7.133,83` | **`28.460,68`** |
| `6 II` (Especialista / Almacenero) | `995,56` | `104,30` | `5,18` | `16.497,90` | `1.262,62` | `1.194,67` | `1.626,88` | `20.582,07` | `6.884,70` | **`27.466,77`** |
| `7` (Peón — solo referencia) | `976,24` | `102,27` | `5,08` | `16.177,65` | `1.238,25` | `1.171,49` | `1.595,31` | `20.182,70` | `6.751,11` | `26.933,81` |

### Coste laboral anual estimado en base (`a = 0 %`, `J = 1.774 h`, TGSS `33,45 %`)

El encuadre salarial combina categorías literales de Cuenca `2026` (Nivel 2:
`Conductor de maquinaria` en `5 II` para manutención — con `6 I` `P. de Almacén`
solo como cota mínima baja —; `Técnico de laboratorio` en `4` para `SUP-03`; y
`Jefe de taller` / responsabilidad de turno completo de `101` puestos en `3` con
cota mínima `4` `Encargado de gran empresa`) con encuadres funcionales Nivel 3
apoyados en el **IV Convenio Estatal del Metal** (`BOE-A-2022-479`, arts. 35–37)
sobre filas reales del Anexo III de Cuenca `2026`: operación CNC automatizada
polivalente con carga/descarga, control en puesto y reglajes básicos
(`6 II` / `6 I` / `5 II`), verificación metrológica en puertas PC de planta
(`6 I` / `5 II` / `5 I`), preajuste y montaje de utillaje en `SUP-04`
(`5 II` / `5 I` / `4`) y mantenimiento mecánico, eléctrico/CNC-PLC y polivalente
(`5 II` / `5 I` / `4`):

| Concepto / Rol | Nivel | Puestos/turno (`n`) | `P_eq` | `P_nom` | Grupos `[mín / cen / máx]` | Mínimo (`€/año`) | Central (`€/año`) | Máximo (`€/año`) | `€/pieza buena` (`300.000`) |
| --- | :---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | --- |
| Directos — Culata (`40 + 4` rec.) | 3 | `44` | `139,89` | `140` | `6 II / 6 I / 5 II` | `3.845.347,80` | **`3.984.495,20`** | `4.106.298,00` | `12,82` / **`13,28`** / `13,69` |
| Directos — Tapa (`13 + 4` rec.) | 3 | `17` | `54,05` | `55` | `6 II / 6 I / 5 II` | `1.510.672,35` | **`1.565.337,40`** | `1.613.188,50` | `5,04` / **`5,22`** / `5,38` |
| Directos — Cigüeñal (`OP-10..140`) | 3 | `17` | `54,05` | `55` | `6 II / 6 I / 5 II` | `1.510.672,35` | **`1.565.337,40`** | `1.613.188,50` | `5,04` / **`5,22`** / `5,38` |
| **Subtotal laboral directo** | — | **`78`** | **`247,98`** | **`250`** | — | **`6.866.692,50`** | **`7.115.170,00`** | **`7.332.675,00`** | — |
| Manutención interna (`13 + 3`) | 2/3 | `16` | `50,87` | `51` | `6 I / 5 II / 5 II` | `1.451.494,68` | **`1.495.865,70`** | `1.495.865,70` | *Sin reparto* |
| Mantenimiento propio (`1+1+1`) | 2/3 | `3` | `9,54` | `12` | `5 II / 5 I / 4` (`4` c/u) | `351.968,40` | **`363.379,92`** | `377.327,52` | *Sin reparto* |
| Calidad y metrología (`1+1`) | 2 / 3 | `2` | `6,36` | `8` | Lab `4/4/3`; Verif. `6 I/5 II/5 I` | `239.618,56` | **`243.098,64`** | `250.588,96` | *Sin reparto* |
| Utillaje `SUP-04` y coord. (`1+1`) | 3 / 2 | `2` | `6,36` | `8` | Uti. `5 II/5 I/4`; Coord. `4/3/3` | `243.098,64` | **`250.588,96`** | `255.238,16` | *Sin reparto* |
| **Subtotal laboral indirecto (bolsa)** | — | **`23`** | **`73,12`** | **`79`** | — | **`2.286.180,28`** | **`2.352.933,22`** | **`2.379.020,34`** | ***Bolsa planta*** |
| **Total Bloque 2 — Planta** | — | **`101`** | **`321,10`** | **`329`** | — | **`9.152.872,78`** | **`9.468.103,22`** | **`9.711.695,34`** | *Ref. agreg.: `10,17` / `10,52` / `10,79`* |

Los costes directos de culata y tapa incluyen una imputación provisional de los
`8` puestos de recepción común `REC-AL`. El
[dimensionado de plantilla](dimensionado-plantilla.md#cobertura-real-por-turno-sobre-u-45-comercial)
asigna `4` a cada familia. En el eje de Proceso, el coste de `REC-AL` se repartirá
según la carga de recepción modelada de culata y tapa, conforme a la
[regla de reparto por uso](#reglas-de-consistencia-y-anti-doble-conteo).

*(Advertencias: los subtotales de `P_eq` se redondean desde el valor exacto en
SQLite — `247,9820` y `73,1229` —, por lo que pueden diferir en `0,01` de la
suma de celdas mostradas a dos decimales. El cociente informativo de
`10,17–10,79 €/pieza buena` divide el coste laboral total de planta entre
`900.000` piezas buenas agregadas únicamente como orden de magnitud; no asigna
la bolsa indirecta de `2.352.933,22 €/año` entre culata, tapa y cigüeñal.)*

### Sensibilidades evaluadas (ausencias INE/ETCL, AT/EP, redondeo y jornada `2028`)

| Escenario de sensibilidad | `P_nom` | Coste total planta `[mín – central – máx]` (`€/año`) | Variación central vs base |
| --- | ---: | ---: | --- |
| **Base (`a = 0 %`, `J = 1.774 h`, CNAE Div. 29 `33,45 %`, `P_entero`)** | `329` | `9.152.872,78` – **`9.468.103,22`** – `9.711.695,34` | Referencia (`10,52 €/p` agreg.) |
| 1. Absentismo IT INE ETCL `6044` (`2025` Ind. España, s/ pactadas `a = 5,72 %`) | `347` | `9.650.256,37` – `9.983.005,52` – `10.239.647,94` | `+514.902,30 €/año` (`+5,44 %`; `+18` pers.) |
| 2. Absentismo IT INE ETCL `6044` (`2025`, s/ jornada neta vac./fest. `a = 6,39 %`) | `349` | `9.706.183,82` – `10.040.796,90` – `10.298.309,34` | `+572.693,68 €/año` (`+6,05 %`; `+20` pers.) |
| 3. Ausencias ampliadas (IT + mat./pat. + permisos s/ neta `a = 7,71 %`) | `354` | `9.844.511,58` – `10.183.970,32` – `10.444.962,84` | `+715.867,10 €/año` (`+7,56 %`; `+25` pers.) |
| 4. AT/EP en CNAE-2025 División 25 (`25.53` mecanizado, `3,85 %` → TGSS `34,50 %`) | `329` | `9.224.887,95` – `9.542.598,43` – `9.788.105,75` | `+74.495,21 €/año` (`+0,79 %`; `0` pers.) |
| 5. Cómputo continuo FTE (`P_eq`, sin redondeo `ceil` por rol) | `321,10` | `8.922.423,87` – `9.230.941,35` – `9.467.425,03` | `−237.161,87 €/año` (`−2,50 %`; `−7,90` FTE) |
| 6. Jornada convenio `2028` a tablas `2026` (`J = 1.770 h/año`, art. 26; `243,25 d` PG) | `330` | `9.179.225,74` – `9.495.409,37` – `9.739.840,66` | `+27.306,15 €/año` (`+0,29 %`; `+1` pers.) |

*(Notas sobre sensibilidades: las sensibilidades `1–3` valoran la plantilla
adicional al `100 %` del coste empresa anual como cota superior conservadora,
sin descontar el subsidio de IT a cargo de Seguridad Social/Mutua desde el
día `16` ni pluses no devengados en baja. La sensibilidad `6` aísla el efecto
puro de la reducción de jornada de `1.774` a `1.770 h/año` a tablas salariales
`2026`, sin proyectar las subidas del `3,5 %` en `2027` y `3,5 %` en `2028` de
los Anexos IV–V.)*

### Contraste contextual INE ETCL Castilla-La Mancha y límites abiertos

- **Contraste regional (no adoptado):** en la tabla `6061` del INE (ETCL,
  Castilla-La Mancha, Industria), el coste laboral total medio (`ETCL3924`) fue
  de **`3.227,90 €/mes`** (`38.734,83 €/año`, media 4T `2025`: `2.372,67 €/mes`
  coste salarial `ETCL3923` y `814,84 €/mes` cotizaciones `ETCL3919`), y de
  `3.200,11 €/mes` (`2026T1`) y `3.392,93 €/mes` (`2026T2`). Los unitarios de
  convenio sin antigüedad ni complementos voluntarios de Cuenca (`27.467–32.366
  €/año`) representan el `71–84 %` de esa media industrial agregada, diferencia
  coherente con la exclusión de antigüedad, incentivos, convenios de gran
  empresa y personal técnico/directivo de oficinas.
- **Límites explícitos:**
  - El techo anual en nómina (`329` personas en `a = 0 %`, `349` en IT neta
    `6,39 %`) no diseña el cuadrante detallado de relevos ni incorpora
    indemnizaciones por rotación o formación inicial.
  - La pausa de `15 min` del art. 26 del Convenio de Cuenca no declara
    expresamente su cómputo como tiempo efectivo; el ensayo de turno `U-45` ya
    absorbe pausas de `20 min` mediante `+6` correturnos.
  - El encuadre AT/EP definitivo dependerá del código CNAE-2025 comunicado a la
    TGSS (`29.32` en División 29 vs `25.53` en División 25).
  - Quedan fuera del bloque el personal de `SUP-08` (`P2/P3` y recepción) y las
    `4.664,0 h/año` de mantenimiento fuera de turno (Bloque 4.4). En el eje de
    Proceso se repartirán por uso el coste de `REC-AL` entre culata y tapa y la
    bolsa indirecta entre familias.
- **Gestión de fuentes:** no se han ingerido nuevos PDFs en `scripts/fuentes.ps1`;
  todas las URLs, fechas y parámetros normativos o estadísticos quedan trazados
  en `data/costes/resultados/costes-laboral-v300000.json`.

## Bloque 4.1: Fábrica — Emplazamiento y nave (`V300000`)

La evaluación reproducible de este sub-bloque se genera con
[`scripts/fabricacion/calcular_costes_emplazamiento_nave.py`](../scripts/fabricacion/calcular_costes_emplazamiento_nave.py)
y se guarda en el almacén canónico SQLite en
`data/costes/resultados/costes-emplazamiento-nave-v300000.json` (consulta pública
del `2026-12-06` realizada con Codex `gpt-6-luna`, razonamiento `medium`, y Exa,
priorizando Tarancón, Cuenca, Castilla-La Mancha y España). Todas las cifras se
expresan **sin IVA**, **sin coste financiero** y a nivel **total planta**, bajo
el régimen de compra de parcela `I-12` y construcción de nave a medida.

### Parámetros internos de partida (Nivel 1)

- **Suelo:** parcela `I-12` en Tarancón (Cuenca, Senda de los Pastores, RC
  `2748501WK0224N`, `79.281 m²`), con oferta pública directa de **`4.520.000,00 €`**
  (`57,01 €/m²`, consulta LoopNet `2026-10-21`) adoptada en
  [definición del emplazamiento](definicion-emplazamiento.md#estado-de-la-decisión).
- **Superficies de edificación (`U-45` comercial, `193,0 × 125,2 m`):** la huella
  en planta baja de **`24.163,60 m²`** se descompone en **`23.203,60 m²`** de
  nave industrial en planta baja (`10,00–10,50 m` libres bajo cercha) más
  **`960,00 m²`** de planta baja del bloque social `SUP-08` (`720,00 m²` cuerpo
  base + `180,00 m²` comedor + `60,00 m²` office). Sumando los **`1.440,00 m²`**
  en plantas elevadas de `SUP-08` (`720,00 m²` en `P2` + `720,00 m²` en `P3`),
  `SUP-08` totaliza **`2.400,00 m²`** construidos y la edificación completa de
  planta alcanza **`25.603,60 m²`** construidos.
- **Implantación Tipo A (parcela exterior):** en base (`241,0 × 183,2 m = 44.151,20 m²`),
  la superficie exterior urbanizada es `44.151,20 − 24.163,60 =` **`19.987,60 m²`**
  (`8.492,00 m²` de aparcamiento Sur de `274` plazas + `11.495,60 m²` de playa
  Oeste de `32 m`, esperas y vial perimetral PCI), con **`2` muelles de carga**
  (`1` recepción + `1` expedición, frentes de `12 m`). En sensibilidad cerrada
  (`244,0 × 191,2 m = 46.652,80 m²`), el exterior urbanizado asciende a
  **`22.489,20 m²`** (`10.036,00 m²` de aparcamiento de `334` plazas +
  `12.453,20 m²` de zona pesada y vial) manteniendo `2` muelles en los frentes
  cerrados de `12 m`; el ensayo de `6` muelles (`3` por flujo, `16 m` por frente)
  se evalúa aparte como sensibilidad parcial. El resto de la parcela no ocupado
  ni urbanizado en `V300000` suma **`35.129,80 m²`** en base (que **incluye** la
  reserva contigua de ampliación de `6.562 m²` y `28.567,80 m²` de remanente
  adicional).
- **Referencia productiva agregada (solo informativa):** `300.000` piezas buenas/año
  por familia (`900.000` piezas buenas totales de planta). **No se introduce
  ningún reparto por familia**, que queda diferido al eje operativo de Proceso.

### Inversión inicial estimada (CAPEX sin IVA)

| Partida | Nivel | Municipio, superficie y régimen | Fuente y referencia base | Ajustes reproducibles | Mínimo (`€`) | Central (`€`) | Máximo (`€`) | Límites principales |
| --- | :---: | --- | --- | --- | ---: | ---: | ---: | --- |
| 1. Suelo (`I-12`) | 1/2 | Tarancón · `79.281 m²` · Compra directa sin edificar | `definicion-emplazamiento.md` / LoopNet (`2026-10-21`) | Importe publicado directo (`57,01 €/m²`) | `4.520.000,00` | **`4.520.000,00`** | `4.520.000,00` | Sujeto a disponibilidad; AJD (`67.800,00 €`) fuera de total. |
| 2. Nave industrial `U-45` (PB) | 3 | Tarancón · `23.203,60 m²` · Obra nueva a medida | COACM 2026 (`M=480`, `Cm=1,00`, `Ca=0,95`, `Ch=1,00`, `C_gp=0,90` ap. 7) | PEM (`Cc=0,90/1,00/1,10`; `C_gp=0,90` por `>10.000 m²`) × `1,19` (`13 % GG + 6 % BI`, RGLCAP art. 131) | `10.198.873,22` | **`11.332.081,35`** | `12.465.289,48` | Unitario PEC redondeado: `439,54` / `488,38` / `537,21 €/m²` (totales sobre `PEM × 1,19`); contrastes Quostra `350–650 €/m²` y EY `628 €/m²`. |
| 3. Bloque social `SUP-08` (`PB+P2+P3`) | 3 | Tarancón · `2.400,00 m²` · Obra nueva administrativa | COACM 2026 (`M=480`, `Cm=1,60`, `Ca=0,95`, `Ch=1,00`, `C_gp=0,90` ap. 7) | PEM (`Cc=0,90/1,00/1,10`; `C_gp=0,90` promoción única `>10.000 m²`) × `1,19` (RGLCAP art. 131) | `1.687.838,88` | **`1.875.363,84`** | `2.062.888,80` | Unitario PEC redondeado: `703,27` / `781,40` / `859,54 €/m²`; contraste Quostra oficinas `700–1.600 €/m²`. |
| 4. Urbanización interior básica | 3 | Tarancón · `19.987,60 m²` · Obra nueva Tipo A base | Quostra 2026 plataforma logística (`60–150 €/m²` PEM) | PEM (`60` / `105` / `150 €/m²`) × `1,19` (RGLCAP art. 131) → PEC sin IVA (`71,40` / `124,95` / `178,50 €/m²`) | `1.427.114,64` | **`2.497.450,62`** | `3.567.786,60` | Si Quostra ya incluyera GG+BI, el CAPEX central bajaría `398.752,62 €`; CYPE parcial solo contrasta capas (`MFF010`, `RSI003`, `MPB010`, `UVT`). |
| 5. Muelles de carga (`2` uds base) | 3 | Tarancón · `2` uds (`1 IN + 1 OUT`) · Obra + equipamiento | Quostra 2026 completo (`15.000–30.000 €/ud`; punto medio `22.500 €/ud`) | Multiplicación directa por `2` uds (contraste TRAGSA solo suministro: `20.000 €`) | `30.000,00` | **`45.000,00`** | `60.000,00` | Partida separada de nave y urbanización para evitar doble conteo; fuera de base ICIO por predominio electromecánico (impacto máx. `< 1.350 €`). |
| 6. ICIO Tarancón (`3,00 %`) | 2/3 | Tarancón · Edificación + urbanización · Tributo local | OF n.º 18 Tarancón (BOP Cuenca n.º 82, `2022-07-18`), aviso `2026-11-20` y TRLRHL art. 102 | `3 % × PEM_edif` (`299.665,01` / `332.960,80` / `366.256,60 €`) + `3 % × PEM_urb` (`35.977,68` / `62.960,94` / `89.944,20 €`) | `335.642,69` | **`395.921,74`** | `456.200,80` | Tipo Nivel 2 sobre bases PEM Nivel 3; la modificación provisional del `20-11-2026` afecta a bonificación de vivienda asequible (no al `3 %` industrial); la ordenanza prevé módulos mínimos municipales. |
| **Subtotal inversión amortizable** | — | Activos amortizables (`2 + 3 + 4 + 5 + 6`) | — | Capitalización de ICIO en cada activo (NRV 2.ª PGC) | `13.679.469,43` | **`16.145.817,55`** | `18.612.165,68` | Base amortizable en tabla LIS. |
| **CAPEX total planta** | — | **Total inversión inicial (`1 + subtotal amortizable`)** | — | **Sin IVA, sin coste financiero, sin formalización/tasas** | **`18.199.469,43`** | **`20.665.817,55`** | **`23.132.165,68`** | No constituye presupuesto cerrado de obra. |

> **Nota fiscal separada sobre la compra del suelo (no sumada al CAPEX):** si
> la transmisión de `I-12` tributa por IVA (`21 %`, arts. 20.Uno.20.º y 90 LIVA,
> cuya deducibilidad debe verificarse por separado) y se formaliza en escritura
> sujeta a cuota gradual, el **AJD de Castilla-La Mancha (`1,50 %`, Ley 8/2013
> art. 21)** supondría **`67.800,00 €`** orientativos sobre el precio ofertado
> (la base imponible puede diferir del precio según `TRLITPAJD` arts. 30–31).
> Queda fuera del total cerrado al no estar verificada la condición fiscal del
> vendedor ni los aranceles de notaría y registro.

### Anualización por amortización lineal normativa (Ley 27/2014 art. 12.1.a)

Se aplica exclusivamente amortización lineal fiscal sin tasa de descuento ni
WACC. El suelo permanece separado con cuota anual nula (`RD 634/2015` art. 3.2,
`PGC` NRV 2.ª, `Res. ICAC 01/03/2013`) y el ICIO se amortiza al tipo del activo
en que se capitaliza (`NRV 2.ª PGC`). En urbanización se adopta el epígrafe
`Pavimentos` (`6,0 %`) por predominar firmes pesados y aparcamiento en la caja
de cribado Tipo A (acotando cerramientos y redes menores con la sensibilidad de
`Obra civil general` al `2,0 %`).

| Activo / concepto | Epígrafe tabla LIS (`art. 12.1.a`) | Coef. máx. (`%/año`) | Vida útil / máx. LIS | Mínimo (`€/año`) | Central (`€/año`) | Máximo (`€/año`) |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| 1. Suelo (`I-12`) | No amortizable (`RD 634/2015` art. 3.2) | `0,0 %` | Ilimitada | `0,00` | **`0,00`** | `0,00` |
| 2. Nave industrial + su ICIO | `Edificios industriales` | `3,0 %` | `33,33` años (máx. `68`) | `313.679,63` | **`348.532,92`** | `383.386,21` |
| 3. Bloque social `SUP-08` + su ICIO | `Edificios comerciales, administrativos, de servicios y viviendas` | `2,0 %` | `50,00` años (máx. `100`) | `34.607,79` | **`38.452,84`** | `42.297,89` |
| 4. Urbanización interior + su ICIO | `Pavimentos` | `6,0 %` | `16,67` años (máx. `34`) | `87.785,54` | **`153.624,69`** | `219.463,85` |
| 5. Muelles de carga (`2` uds) | `Resto instalaciones` | `10,0 %` | `10,00` años (máx. `20`) | `3.000,00` | **`4.500,00`** | `6.000,00` |
| **Total amortización anual planta** | **Inversión amortizable (`2 + 3 + 4 + 5`)** | — | — | **`439.072,96`** | **`545.110,45`** | **`651.147,95`** |
| *Referencia agregada informativa* | *Sobre `900.000` piezas buenas totales de planta (sin reparto)* | — | — | *`0,49 €/pieza`* | ***`0,61 €/pieza`*** | *`0,72 €/pieza`* |

*(Advertencia: el cociente informativo de `0,49–0,72 €/pieza buena` divide el
coste anual total de planta entre `900.000` piezas buenas agregadas únicamente
como orden de magnitud; no asigna ni reparte el edificio entre culata, tapa y
cigüeñal.)*

### Sensibilidades evaluadas

| Escenario de sensibilidad | CAPEX total planta `[mín – central – máx]` (`€`) | Amortización anual `[mín – central – máx]` (`€/año`) | Variación central vs base |
| --- | ---: | ---: | --- |
| **Base (`Tipo A base`, COACM ap. 7 `C_gp=0,90`, coef. máx. LIS)** | `18.199.469,43` – **`20.665.817,55`** – `23.132.165,68` | `439.072,96` – **`545.110,45`** – `651.147,95` | Referencia |
| 1a. `Tipo A sensibilidad` cerrada (`22.489,20 m²` urb., `2` muelles) | `18.382.586,55` – `20.986.272,51` – `23.589.958,48` | `450.059,99` – `564.337,75` – `678.615,52` | `+320.454,96 €` CAPEX; `+19.227,30 €/año` |
| 1b. *Sensibilidad parcial:* `Tipo A sens.` + `6` muelles *(frentes `16 m` sin reencajar)* | `18.442.586,55` – `21.076.272,51` – `23.709.958,48` | `456.059,99` – `573.337,75` – `690.615,52` | `+410.454,96 €` CAPEX; `+28.227,30 €/año` |
| 2. COACM sin minoración gran promoción (`C_gp = 1,00` vs `0,90`) | `19.553.498,31` – `22.170.307,11` – `24.787.115,90` | `477.771,30` – `588.108,87` – `698.446,44` | `+1.504.489,56 €` CAPEX; `+42.998,42 €/año` |
| 3. `SUP-08` integrado en `Edificios industriales` (`3,0 %` vs `2,0 %`) | Idéntico a base | `456.376,85` – `564.336,87` – `672.296,89` | `+19.226,42 €/año` |
| 4. Urbanización en `Obra civil general` (`2,0 %` vs `6,0 %`) | Idéntico a base | `380.549,27` – `442.693,99` – `504.838,72` | `−102.416,46 €/año` |
| 5. Períodos máximos LIS (`68` / `100` / `34` / `20` años) | Idéntico a base | `215.600,54` – `267.632,11` – `319.663,68` | `−277.478,34 €/año` |

### Partidas excluidas y límites abiertos

Quedan explícitamente **fuera del total cerrado** por falta de datos asignados a
`I-12`, falta de texto normativo consolidado vigente o pertenencia a fases
posteriores del estudio:

- **Acometidas exteriores** (`MT/CT`, agua potable/PCI, saneamiento, gas,
  telecomunicaciones), no asignadas en `data/emplazamiento/seleccion.json`.
- **Ingeniería de detalle especial:** proyecto PCI/RSCIEI (`RD 164/2025`),
  estudio geotécnico y cimentaciones especiales, y depuración de aguas/hidrocarburos.
- **Tasa municipal de licencias y actuaciones urbanísticas de Tarancón:**
  `OF-02` (`40–800 €`, `1989/2001`) y `OF-27` (`2,4 %`, `2006`) carecen de texto
  consolidado vigente verificado a `2026-12-06`.
- **Honorarios técnicos** (proyecto, DO, DEO, CSS, topográfico/geotécnico):
  la Ley `25/2009` prohíbe los baremos colegiales orientativos; se documentan
  únicamente como contexto no adoptado dos licitaciones del COACM (`015/2023` al
  `1,37 %` PEM para proyecto de rehabilitación y `2026/036938` al `3,74 %` PEM
  para dirección facultativa de un centro tecnológico en CLM).
- **Fiscalidad y formalización de compraventa de suelo:** AJD CLM (`1,50 %` =
  `67.800,00 €` orientativos sobre precio ofertado; base sujeta a `TRLITPAJD`
  arts. 30–31) y gastos de notaría/registro.
- **Suelo no empleado en `V300000`:** resto de parcela no ocupado ni urbanizado
  (`35.129,80 m²` en base, que **incluye** la reserva contigua de ampliación de
  `6.562 m²` y `28.567,80 m²` de remanente adicional).
- **Otros bloques de coste y reparto:** maquinaria de proceso, estanterías y
  manutención interna, mantenimiento externo, repuestos, consumibles y el reparto
  entre culata, tapa de culata y cigüeñal.

### Contraste contextual de mercado de naves en Tarancón y Cuenca (no adoptado)

Ninguna nave en venta localizada en la zona alcanza los `24.163,60 m²` en planta
baja ni los `10,0–10,5 m` libres exigidos por `U-45`; se registran únicamente
como referencia de precios publicados (`2026-12-06`) sin sustituir la
construcción a medida:

| Ubicación y portal | Superficie nave (`m²`) | Parcela (`m²`) | Precio (`€`) | Unitario (`€/m²`) | Observaciones / estado |
| --- | ---: | ---: | ---: | ---: | --- |
| San Juan, Tarancón (Habitaclia) | `649` | `1.280` | `490.000` | `755,01` | Construida en `1984` |
| Antonio Machado, Tarancón (Fotocasa) | `305` | `—` | `150.000` | `491,80` | Nave existente de pequeña escala |
| La Mancha Alta, Tarancón (Habitaclia) | `6.144` | `—` | `2.300.000` | `374,35` | Año `2007`, **sin posesión** |
| Villares del Saz (Pisos.com) | `771` | `3.271` | `200.000` | `259,40` | Act. `2026-03-13` |
| Villares del Saz (Pisos.com) | `2.771` | `3.818` | `270.000` | `97,44` | A reformar, act. `2026-10-12` |

- **Gestión de fuentes:** no se han ingerido nuevos PDFs en `scripts/fuentes.ps1`;
  todas las URLs, fechas y parámetros normativos o comparables quedan trazados en
  `data/costes/resultados/costes-emplazamiento-nave-v300000.json`.

## Bloque 4.2a: Fábrica — Maquinaria CNC general (V300000)

La evaluación reproducible de este sub-bloque y del censo eléctrico inicial para
el Bloque 3 se genera con
[`scripts/fabricacion/calcular_costes_maquinaria_cnc.py`](../scripts/fabricacion/calcular_costes_maquinaria_cnc.py)
y se guarda en el almacén canónico SQLite en
`data/costes/resultados/costes-maquinaria-cnc-v300000.json` y
`data/costes/resultados/censo-electrico-v300000.json` (consulta pública
vigente del `2026-12-07`, sin enlaces `404`). Se valora sobre **tarifas publicadas en EUR
adoptadas como base neta B2B sin IVA por hipótesis de trabajo (Landré NL no
desglosa expresamente IVA ni condiciones de entrega `EXW` en su precio «desde»)**,
para **equipos nuevos** con **`0 %` de descuento por flota** en base.

### Parámetros internos de partida y configuración de flota (Nivel 1)

- **Recuento y encaje `U-45`:** `51` máquinas activas (`45 CUL-01` = `8 CUL-BRUTO`
  + `19 CUL-A` + `18 CUL-CIERRES`; `5 TAP-01`; `1 OP-20-1`), más la plaza de
  reserva interior `OP-20-RES` (`unidades_base = 0`, excluida del CAPEX base y
  de la suma eléctrica).
- **Programa `V300000`:** `300.000` piezas buenas/año por familia y `5.640 h/año`
  (`3` turnos × `8 h/turno` × `235` días laborables/año). En `operaciones-estudio.json`,
  `CUL-01.5G` no exige expresamente refrigeración interna `TSC`, por lo que `TSC`
  no entra en el piso base.
- **Retirada previa de `Haas VF-4SS`:** excluida previamente de los
  comparadores activos por envolvente (`Y = 508 < 650 mm` y `Z = 635 < 800 mm`).
- **Comparador geométrico VMC (`Z ≥ 800 mm` de serie) — `Lagun L2000`:** cubre
  nativamente **`X = 2.000, Y = 820, Z = 820 mm`** (cubre `CUL-01` `900 × 650 ×
  800 mm` y `TAP-01` `800 × 700 × 500 mm` sin suplementos de columna), cono
  `BBT40`, husillo estándar `8.000 rpm` (`18,5/26 kW` S1/S6) con opción
  `12.000 rpm`, ATC `30` (`Ø76 mm` contiguo / `Ø150 mm` alterno) y cuerpo
  **`4,800 × 3,190 × 3,385 m`** (`19.000 kg` → **`7,80 × 7,19 m = 56,08 m² ≤
  64,00 m²`** en `U-45` orientando `4,80 m` según el eje de `5,0 m`), con
  potencia instalada sin opciones de `36 kW` (FANUC) / `24 kW` (FAGOR) / `42 kW`
  (HEIDENHAIN) y sin caudal de aire comprimido publicado.
- **Comparable económico Nivel 3 VMC (`50` centros) — `Haas VF-6/40`:** al no
  existir tarifa pública EUR viva (`HTTP 200`) para `Lagun L2000`, se adopta
  como **comparable económico Nivel 3** el **`Haas VF-6/40`** publicado en
  Landré NL (**`desde 143.995,00 €`**, `HTTP 200`; ficha oficial Haas UK
  `1.626 × 813 × 762 mm`, `CT/BT40`, `8.100 rpm`, `22,4 kW` potencia máxima de
  husillo, ATC `30+1`, `113 l/min @ 6,9 bar`). Se documentan explícitamente sus
  diferencias frente a los requisitos de `CUL-01`/`TAP-01`: déficit de **`−38 mm`
  en `Z`** (`762` vs `800 mm`), husillo base de **`8.100 rpm`** (`< 12.000 rpm`
  en `CUL-01.1` y `< ~9.095 rpm` en `TAP-01`), y opcionales obligatorios no
  desglosados en el precio «desde» de Landré NL (extractor de virutas, husillo
  `12.000 rpm`, accionamiento + mesa giratoria `4.º eje ≥ Ø450 mm` + puente +
  contrapunto en `37` máquinas y verificación `Ø160 mm` en ATC de `5 TAP-01`).
  Como **comparador geométrico de 4.º eje**, **`Haas HRT310`** publica altura
  de centro de **`228,60 mm`** (volteo `Ø457,2 mm ≥ Ø450 mm`), mientras que la
  referencia usada de `12.000 €` en Machineseeker queda estrictamente como
  contexto no adoptado.
- **Torno de bancada larga (`OP-20-1`, alcance parcial en cigüeñal) — `Haas
  ST-30L`:** publicado en Landré NL (**`desde 104.995,00 €`**, `HTTP 200`;
  incluye plato hidráulico de `254 mm` y contrapunto hidráulico programable;
  `22,4 kW` máx., `Z = 1.587 mm`, `113 l/min @ 6,9 bar`), quedando fuera de la
  base valorada la provisión `SRP-2`, la luneta hidráulica y el extractor de
  virutas por carecer de tarifa pública EUR.

### Base valorada de CAPEX (`51` máquinas activas) y partidas fuera de base

| Puesto / familia | Uds. | Modelo y configuración | Unitario (`€`) | CAPEX (`€`) | Partidas fuera de base (Nivel 3 pendiente) / observaciones |
| --- | ---: | --- | ---: | ---: | --- |
| `CUL-01-BRUTO` (`3` ejes) | `8` | Comparable Nivel 3 `Haas VF-6/40` (`desde` Landré NL; ref. geom. `Lagun L2000`) | `143.995,00` | `1.151.960,00` | **Fuera de base:** `Z ≥ 800 mm` (`−38 mm` en `VF-6/40` base), `12.000 rpm`, extractor de virutas y logística/instalación. |
| `CUL-01-A` (`3+1` ejes) | `19` | Comparable Nivel 3 `Haas VF-6/40` (`desde` Landré NL; ref. geom. `Lagun L2000`) | `143.995,00` | `2.735.905,00` | **Fuera de base:** accionamiento + mesa `4.º eje ≥ Ø450 mm` (centro `≥ 225 mm`; ref. `Haas HRT310` `228,60 mm`) + puente/trunnion + contrapunto, `Z ≥ 800 mm`, `12.000 rpm` y extractor. |
| `CUL-01-CIERRES` (`3+1` ejes) | `18` | Comparable Nivel 3 `Haas VF-6/40` (`desde` Landré NL; ref. geom. `Lagun L2000`) | `143.995,00` | `2.591.910,00` | **Fuera de base:** mismo conjunto eje A / puente / contrapunto, `Z ≥ 800 mm`, `12.000 rpm` y extractor. |
| **Subtotal Culata (`CUL-01`)** | **`45`** | **Plataforma comparable `Haas VF-6/40` (geom. `Lagun L2000`)** | — | **`6.479.775,00`** | **No incluye `37` conjuntos eje A, opcionales `Z`/`12.000 rpm`/extractor ni logística/instalación (Nivel 3 pendiente).** |
| `TAP-01` (`3` ejes) | `5` | Comparable Nivel 3 `Haas VF-6/40` (`desde` Landré NL; ref. geom. `Lagun L2000`) | `143.995,00` | `719.975,00` | **Fuera de base:** ajuste para fresa `Ø160 mm` (`R245-160Q40-12H`) en ATC (`L2000` `BBT40` limita alternos a `Ø150 mm` y `VF-6/40` `30+1` a `Ø152 mm` con adyacentes vacíos: exige ATC/configuración alternativa o contraste `Ø114 mm` `RA200-114R38-13M`; carga manual exigiría reevaluar ciclo `E1`), `12.000 rpm` (`~9.095 rpm`) y extractor. |
| `OP-20-1` (`cigüeñal` parcial) | `1` | `Haas ST-30L` (incluye plato hidráulico `254 mm` y contrapunto hidráulico programable) | `104.995,00` | `104.995,00` | Precio «desde» Landré NL (`2026-12-07`). **Fuera de base:** provisión `SRP-2` + luneta hidráulica + extractor. |
| **Total base valorada `4.2a`** | **`51`** | **Equipos nuevos, `0 %` descuento por flota** | — | **`7.304.745,00`** | **Base neta B2B sin IVA por hipótesis de trabajo; partidas fuera de base detalladas abajo.** |

- **Advertencias sobre tarifas publicadas y contraste USD:** las tarifas de
  Landré NL para `Haas VF-6/40` (`desde 143.995,00 €`) y `Haas ST-30L` (`desde
  104.995,00 €`, ambas `HTTP 200` a `2026-12-07`) son precios publicados «desde»
  sin desglose de configuración final ni mención expresa de exclusión de IVA o
  Incoterm `EXW`. En consecuencia, todas las partidas de `4.2a` utilizan
  **tarifas publicadas en EUR adoptadas como base neta B2B sin IVA por hipótesis
  de trabajo**. Como contraste estadounidense no
  adoptado para `Haas ST-30L`, Machine Tool Index (`2026-10-02`, fuente
  secundaria no confirmada en la página primaria de Haas) recoge `119.995 USD`
  que equivalen a **`110.441,79 €`** al cambio oficial BCE del `2026-12-07`
  (`1 EUR = 1,0865 USD`, gráfico oficial) o **`111.096,19 €`** al boletín
  previo del `2026-12-04` (`1,0801 USD`), excluyendo flete marítimo, aranceles,
  *rigging*, impuestos e instalación.
- **Partidas de configuración y puesta en marcha no valoradas en la base de
  `4.2a` (pendientes de estimación Nivel 3):** (1) `37` conjuntos de
  accionamiento de 4.º eje + indexador eje A (`giro ≥ Ø450 mm`, altura de
  centro `≥ 225 mm`) + puente/plato *trunnion* + contrapunto para `CUL-A` y
  `CUL-CIERRES` (`Haas HRT310` aporta únicamente geometría con centro `228,60 mm`
  → volteo `Ø457,2 mm`, sin tarifa EUR nueva publicada; la referencia de `12.000 €`
  en Machineseeker es equipo usado y queda solo como contexto no adoptado);
  (2) ajuste de configuración en los `50` VMC para recorrido útil `Z ≥ 800 mm`
  (`−38 mm` en `Haas VF-6/40` base frente a `820 mm` de serie en `Lagun L2000`),
  husillo `12.000 rpm` (`8.100 rpm` base en `VF-6/40` / `8.000 rpm` base en
  `L2000`) y extractor de virutas; (3) compatibilidad en `5 × TAP-01` de la
  fresa de planeado `Ø160 mm` (`CoroMill 245 R245-160Q40-12H`) en ATC (`Lagun
  L2000` `BBT40` limita puestos alternos a `Ø150 mm`; evaluar puesto
  sobredimensionado, carga manual o el contraste `Ø114 mm` `RA200-114R38-13M`);
  (4) provisión de luneta `SRP-2` + luneta hidráulica completa + extractor de
  virutas en `OP-20-1`; y (5) entrega, descarga, posicionamiento (*rigging*),
  instalación y puesta en marcha de las `51` máquinas en partida separada de
  `4.2a` (sin tarifa unitaria pública; CIEMAT `BOE-B-2026-24947` de `150.000 €`
  agrupados solo como contexto no desagregable).
- **Exclusiones y dueños únicos fuera de `4.2a`:** sondas de palpado (`WIPS`)
  y refrigeración interna `TSC` excluidas de base (sin tarifa pública EUR viva
  `HTTP 200` para equipo nuevo; `CUL-01.5G` no exige `TSC` expresamente);
  portaherramientas iniciales reutilizables en **Bloque `4.4`**; utillajes
  dedicados y pórtico de `OP-20` en **Bloque `4.2b`**; `SUP-05-06`
  (fluidos y viruta centrales) y el resto de máquinas de cigüeñal y lavado
  (`OP-30-50`, `OP-60/110`, `OP-70`, `OP-80`, `OP-90`, `OP-95`, `OP-100`,
  `OP-120`, `OP-130`, `CUL-03`, `TAP-03`) en **Bloque `4.2b`**.

### Anualización por familia (`Ley 27/2014` LIS art. 12.1.a) y sensibilidades

En base se aplica el coeficiente lineal máximo de `Maquinaria` (`12,0 %` / `8,33`
años; período máximo `18` años; en las sensibilidades `1` y `2` la amortización
anual se calcula con las **fracciones exactas `1/18` y `56/225`**, sin redondear
a `6` decimales):

| Familia (referencia `300.000` buenas/año) | Uds. activas | CAPEX (`€`) | Amortización base `12,0 %` (`€/año`) | `€/pieza buena` | Alcance |
| --- | ---: | ---: | ---: | ---: | --- |
| Culata (`CUL-01`) | `45` | `6.479.775,00` | `777.573,00` | `2,59` | Base `4.2a` (excluye eje A, `Z ≥ 800`, `12.000 rpm`, extractor y puesta en marcha) |
| Tapa de culata (`TAP-01`) | `5` | `719.975,00` | `86.397,00` | `0,29` | Base `4.2a` (excluye ajuste ATC `Ø160 mm`, `12.000 rpm`, extractor y puesta en marcha) |
| Cigüeñal (`OP-20-1`) | `1` | `104.995,00` | `12.599,40` | `0,04` | **Parcial (`OP-20-1`)**; resto de máquinas en `4.2b` |
| **Total Bloque `4.2a`** | **`51`** | **`7.304.745,00`** | **`876.569,40`** | ***No aplicable*** | **Sin cociente sobre `900.000` piezas** |

*(Advertencia: no se calcula ningún cociente sobre `900.000` piezas porque
`OP-20-1` cubre únicamente la operación inicial del cigüeñal y el resto de su
parque pertenece al Bloque `4.2b`.)*

| Escenario de sensibilidad | CAPEX `4.2a` (`€`) | Amortización (`€/año`) | Variación vs base |
| --- | ---: | ---: | --- |
| **Base (`51` uds, LIS `12,0 %`, `0 %` desc. flota)** | **`7.304.745,00`** | **`876.569,40`** | Referencia |
| 1. Período máximo LIS (`18` años → fracción exacta `1/18 = 5,5556 %`) | `7.304.745,00` | `405.819,17` | `−470.750,23 €/año` |
| 2. Multi-turno `RD 634/2015` art. 4.2 (`24 h/día`, fracción exacta `56/225 = 24,8889 %`, `~4,02` años) | `7.304.745,00` | `1.818.069,87` | `+941.500,47 €/año` *(cota superior de apertura `24 h/día` frente a utilización efectiva `82,50 %` en `OP-20-1`; excluye uso continuado y sujeto a `LIS art. 11.3`)* |
| 3. Activación de `OP-20-RES` (`+1` `Haas ST-30L`) | `7.409.740,00` | `889.168,80` | `+104.995,00 €` CAPEX; `+12.599,40 €/año` (cigüeñal parcial `0,08 €/p`) |
| 4a. Dos tallas VMC (`45 Haas VF-6/40` + `5 CORMAK MILL1470` a `71.192,44 €/ud` ex VAT `cormak.de`) | `6.940.732,20` | `832.887,86` | `−364.012,80 €` CAPEX; `−43.681,54 €/año` (tapa `0,14 €/p`; ref. `cormak.nl` `71.192,56 €` = `+0,12 €/ud`; pte. discrepancia `BT40`/`BT50-24`, extractor, `Ø160 mm` ATC y `~9.095 rpm` vs `8.000 rpm`) |
| 4b. Contraste VMC económico (`50 CORMAK MILL 1780` a `88.692,44 €/ud` ex VAT `cormak.de` + `1 ST-30L`) | `4.539.617,00` | `544.754,04` | `−2.765.128,00 €` CAPEX; `−331.815,36 €/año` (`1.500×800×700 mm`, `BT50`, `8.000 rpm`, `ATC 24`, `15 kW`, `25 kVA`, `4,22×2,80 m`; `−100 mm` déficit `Z`) |

- **Sensibilidades no evaluadas por ausencia de tarifa pública EUR viva (`HTTP 200`):**
  quedan registradas explícitamente en
  `sensibilidades_no_evaluadas_sin_tarifa_publica_viva` la refrigeración
  interna `TSC`, el `4.º eje en CUL-BRUTO` y el **descuento por flota** (`estado:
  no_evaluada_sin_evidencia_publica`, sin tabla pública en Haas, Lagun, DMG
  MORI, Okuma, Hurco ni Mazak). El **`Haas VR-8`** (`364.995 €`, `HTTP 200`) se
  documenta únicamente como contexto sobredimensionado no adoptado al ser una
  máquina de 5 ejes cuyo cuerpo (`5,198 × 3,835 m`) rebasa el eje de `5,0 m`.
- **Condición literal BOE y alcance en sensibilidad 2 (`RD 634/2015` art. 4.2):**
  sobre el calendario vigente de `3` turnos (`3` turnos × `8 h/turno` × `235 d
  = 5.640 h/año`), `coef_min + (coef_max − coef_min) × (24 / 8) = 1/18 + (0,12
  − 1/18) × 3 = 56/225 = 24,8889 %` (calculado con la fracción exacta `56/225`),
  recordando que *«Lo dispuesto en este apartado no será de aplicación a aquellos
  elementos que por su naturaleza técnica deban ser utilizados de forma
  continuada»*, que tomar `24 h/día` trata la apertura programada completa como
  cota superior frente a la utilización efectiva (por ejemplo, `82,50 %` en
  `OP-20-1`) y que la deducibilidad fiscal queda sujeta a inscripción contable
  (`LIS art. 11.3`).

### Censo eléctrico inicial para Bloque 3 (`censo-electrico-v300000.json`)

El registro inicial del censo armoniza las claves en todos los equipos, separa
los regímenes de husillo sin mezclar `S1/S6` del comparador geométrico VMC con
la potencia máxima del torno (`925,0 kW S1` / `1.300,0 kW S6` en `50` `Lagun
L2000` frente a `22,4 kW máx.` en `1` `Haas ST-30L`, sin `S1` publicado),
distingue la acometida base FANUC sin opciones (`1.800,0 kW`; nota FAGOR `24 kW`
/ HEIDENHAIN `42 kW`) de los periféricos pendientes, documenta como contexto de
comparable económico los `22,4 kW` máx. y `113 l/min @ 6,9 bar` del `Haas
VF-6/40`, deja en `null` los parámetros propios de Energía (`factor_carga`,
`factor_simultaneidad`, `cos_phi`, `horas_activas_ano`, `consumo_kwh_ano`,
`tarifa_eur_kwh`) y excluye de la suma base a `OP-20-RES` (`unidades_base: 0`,
`incluir_en_suma_base: false`, `unidades_reserva: 1`):

| Puesto | Uds. base | Suma en base | Modelo | Husillo (`kW/ud`) | Acometida base sin opciones (`kW/ud`) | Aire comprimido | Periféricos excluidos / notas |
| --- | ---: | :---: | --- | --- | --- | --- | --- |
| `CUL-01-BRUTO` | `8` | Sí | Lagun L2000 FANUC (`ref. geom.`; econ. `Haas VF-6/40`) | `18,5 S1` / `26,0 S6` | `36,0` FANUC (`24` FAGOR / `42` HEIDENHAIN) | `null` (sin dato `L2000`; `VF-6/40`: `113 l/min @ 6,9 bar`) | Excluye opción `12.000 rpm`, extractor de virutas y `TSC`. |
| `CUL-01-A` | `19` | Sí | Lagun L2000 FANUC (`ref. geom.`; econ. `Haas VF-6/40`) | `18,5 S1` / `26,0 S6` | `36,0` FANUC (`24` FAGOR / `42` HEIDENHAIN) | `null` (sin dato `L2000`; `VF-6/40`: `113 l/min @ 6,9 bar`) | Excluye opción `12.000 rpm`, extractor, servodrive/indexador 4.º eje y `TSC`. |
| `CUL-01-CIERRES` | `18` | Sí | Lagun L2000 FANUC (`ref. geom.`; econ. `Haas VF-6/40`) | `18,5 S1` / `26,0 S6` | `36,0` FANUC (`24` FAGOR / `42` HEIDENHAIN) | `null` (sin dato `L2000`; `VF-6/40`: `113 l/min @ 6,9 bar`) | Excluye opción `12.000 rpm`, extractor, servodrive/indexador 4.º eje y `TSC`. |
| `TAP-01` | `5` | Sí | Lagun L2000 FANUC (`ref. geom.`; econ. `Haas VF-6/40`) | `18,5 S1` / `26,0 S6` | `36,0` FANUC (`24` FAGOR / `42` HEIDENHAIN) | `null` (sin dato `L2000`; `VF-6/40`: `113 l/min @ 6,9 bar`) | Excluye opción `12.000 rpm`, extractor de virutas y `TSC`. |
| `OP-20-1` | `1` | Sí | Haas ST-30L | `22,4 máx.` (`S1` no pub.) | `null` (`35 A @ 440 V` / `70 A @ 220 V`) | `113,0 l/min @ 6,9 bar` (`mín. 5,5 bar`) | Sin `kW`/`kVA` a `400 V` ni periféricos (transportador de virutas y luneta hidráulica opcionales) en guía OEM. |
| `OP-20-RES` | `0` (`1` res.) | **No** | Haas ST-30L | `22,4 máx.` (`S1` no pub.) | `null` | `113,0 l/min @ 6,9 bar` | Reserva excluida de la suma base. |
| **Resumen parcial `4.2a`** | **`51`** | — | — | **`925,0 kW S1` VMC (`1.300,0 S6`) + `22,4 kW máx.` torno** | **`1.800,0 kW` base FANUC sin opciones (`50` VMC)** | **`113,0 l/min` (`1` ud; `50` ptes.)** | **Pendientes: `1` torno sin FLA `400 V`/kVA + `50` extractores + `50` husillos `12.000 rpm` + `37` 4.º ejes sin `kW` OEM.** |

- **Gestión de fuentes:** no se han ingerido nuevos PDFs en `scripts/fuentes.ps1`;
  todas las URLs públicas vigentes (sin enlaces `404`), fechas y referencias quedan trazadas en
  `data/costes/resultados/costes-maquinaria-cnc-v300000.json` y
  `data/costes/resultados/censo-electrico-v300000.json`.

## Orden de desarrollo posterior

Los bloques cuantitativos se abren en entregables independientes y pequeños,
priorizando los bloques con mayor peso económico y trazabilidad pública directa,
y cerrando las partidas sin tarifa publicada mediante estimaciones orientativas
documentadas (Nivel 3) sin recurrir a solicitudes de presupuesto externas:

1. **Bloque 1 — Preformas / pieza bruta (`V300000`):** búsqueda y registro de
   referencias públicas de metal base completados (`2026-12-06`); pendiente de
   cierre mediante estimación orientativa documentada (Nivel 3) que incorpore
   rendimiento metálico, conversión por proceso y amortización de utillajes para
   sostener la capa de preforma por sí misma.
2. **Bloque 4.1 — Fábrica: emplazamiento y nave (`V300000`):** **completado**
   (`2026-12-06`) con carácter orientativo para la parcela `I-12` de Tarancón y
   la nave `U-45` comercial.
3. **Bloque 2 — Laboral de fabricación (`V300000`):** **completado**
   (`2026-12-06`) con coste empresa anual `2026` del Convenio del Metal de
   Cuenca (`2025–2028`) y cotización TGSS `2026` para la dotación operativa
   adoptada (`101` puestos/turno en `5.640 h/año`, `78` directos trazados por
   familia y `23` indirectos en bolsa de planta sin reparto), cerrando el corte
   de mantenimiento propio frente a las `4.664,0 h/año` fuera de turno
   (diferidas a `4.4`).
4. **Bloque 4.2a — Maquinaria CNC general (`V300000`):** **base completada**
   (`2026-12-07`) en fuentes **100 % vivas (`HTTP 200`)** para las `51` máquinas
   activas (`50 Haas VF-6/40` como comparable económico Nivel 3 sobre referencia
   geométrica `Lagun L2000` + `1 Haas ST-30L`, excluyendo `OP-20-RES` del CAPEX
   base) sobre tarifas publicadas en EUR adoptadas como base neta B2B sin IVA
   por hipótesis de trabajo, registrando por separado las partidas de
   configuración y puesta en marcha pendientes de estimación Nivel 3 (`37`
   conjuntos de eje A `≥ Ø450 mm`, ajuste de `Z ≥ 800 mm` / `12.000 rpm` /
   extractores, compatibilidad de fresa `Ø160 mm` en ATC para `5 × TAP-01`,
   opcionales de `OP-20-1` y transporte/instalación), e inicio del censo
   eléctrico para el Bloque 3.
5. **Bloque 4.3 — Estanterías y manutención interna:** traducción previa de los
   `13 + 3` pares medio–conductor a activos físicos de una sola flota y
   equipamiento de almacenes `5N/5N` (`ALM-ENT` y `ALM-PT`), descontando los
   `2` muelles ya capitalizados en `4.1` y capturando potencias de carga.
6. **Bloque 4.2b — Maquinaria especial y auxiliares:** resto del parque
   comercial vigente (`28` máquinas con cantidades `3 OP-80 / 4 OP-90 / 3 OP-120`
   más auxiliares y metrología `SUP-03`/`SUP-04`), valorado íntegramente en
   Nivel 2/3 mediante comparables reproducibles y estimaciones orientativas
   documentadas con intervalos y límites de validez explícitos, y cerrando el
   censo de potencias (`kW`).
7. **Bloque 3 — Energía:** consumo eléctrico sobre el censo de potencias y
   estados capturado en `4.2a`/`4.3`/`4.2b` más servicios de nave
   `U-45`/`SUP-08` y tarifa industrial española vigente.
8. **Bloque 4.4 — Mantenimiento externo, repuestos y consumibles:** valoración
   *bottom-up* sin ratios `% CAPEX`, incorporando las `4.664,0 h/año` de
   preventivo fuera de turno (sábados, parada de agosto y campañas OEM/`FEM 4.004`)
   junto con repuestos, herramientas, taladrina y consumibles de lavado.
9. **Eje operativo — Proceso y consolidación (`V300000`):** cierre único final
   con reparto por uso de los bloques compartidos a las tres familias (`€/año` y
   `€/pieza buena` sobre `300.000`), cuantificación de subactividad, **Coste de
   Transformación en Planta** y **Coste de Fabricación en Planta** cerrados de
   forma autosuficiente (incorporando la estimación Nivel 3 de preformas del
   Bloque 1 y los complementos Nivel 3 de `4.2a`), con trazabilidad de fuentes,
   intervalos y sensibilidades.
