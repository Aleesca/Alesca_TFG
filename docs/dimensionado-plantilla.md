# Dimensionado de la plantilla de la simulación

El cálculo distingue **carga de trabajo**, **dotación simultánea por turno**
y **plantilla total en nómina**. Para `U-45` se adopta una
[dotación operativa simulada](#cobertura-real-por-turno-sobre-u-45-comercial)
de **88 personas por turno (79 directos y 9 indirectos)** tras la
[automatización intralogística con AGV/AMR](intralogistica-automatizada.md)
(frente al antecedente tripulado de `102` personas/turno con `16` conductores). El
[cuadrante anual por rol](#cuadrante-anual-por-rol) da **289 personas en nómina
sin ausencias adicionales** y `303–309` con ellas, verificado día a día
(`persona × fecha × turno`) sobre los `235` días productivos de Tarancón `2025`
(`705` turnos, `0` incumplimientos de jornada ni descanso).

Sobre esa base se adopta el [refuerzo `cov4`](#refuerzo-adoptado-para-el-plazo-cov4)
para entregar en plazo: **89 personas por turno y 292 en nómina** sin ausencias
adicionales.

Para avanzar con el modelo existe además una **cobertura conservadora
ejecutable H-RES-01**: reserva personas durante todo el ciclo y la preparación,
incluidos los tramos automáticos. No convierte esa presencia reservada en
trabajo humano activo ni en plantilla industrial adoptada.

El resultado estructurado es
`data/fabricacion/resultados/dimensionado-plantilla.json`, identificador del
[almacén canónico](almacen-datos.md). Este documento conserva el método, las
decisiones y el contrato de entrada; no abre otro plan de trabajo ni cambia la
memoria, las rutas o el parque de referencia.

## Dependencia del emplazamiento

El dimensionado por turno usa la apertura de **5.640 h/año** y el programa de
tres familias (`303.461` entradas/año por familia). Los desplazamientos y la
atención compartida requieren la geometría del layout; el calendario individual y
las ausencias dependen del emplazamiento
([UNIDO, caps. V, VI y VIII](https://www.unido.org/sites/default/files/files/2021-02/manual_for_the_preparation_of_industrial_feasibility_studies.pdf);
[NIST, §3.3.1–3.3.2](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=918224);
[VDI 5200 Blatt 1](https://www.vdi.de/mitgliedschaft/vdi-richtlinien/details/vdi-5200-blatt-1-factory-planning-planning-procedures)).
La iteración entre líneas, cobertura compartida por turno y validación espacial
realimenta `SUP-08` y el aparcamiento sin reabrir la localización tras implantar.
La [cobertura por turno](#cobertura-real-por-turno-sobre-u-45-comercial)
incorpora desplazamientos, pausas y conciliación de conductores; el
[piloto por ventanas](criterio-modelado-evaluacion.md#piloto-integrado-por-ventanas-y-capacidad-anual)
prueba la dotación con relevo explícito.

## Método y requisitos mínimos

El contrato separa **máquina parada**, **máquina automática con persona libre**
y **trabajo humano solapable** mediante fichas por fases ordenadas (duración,
base pieza/lote, frecuencia, recursos retenidos, precedencias y fuente; apoyo de
[IGNOU, §7.7](https://egyankosh.ac.in/bitstream/123456789/7217/1/Unit-7.pdf),
[Çankaya, ej. 2.10](https://ie202.cankaya.edu.tr/uploads/files/Ch12-Intro%20Time%20Study.pdf)
y [NISTIR 6154, §4.2.11–4.2.12](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6154.pdf),
sin importar sus tiempos ni suplementos). Los términos «interno/externo» no
sustituyen estos atributos físicos.

| Requisito | Para qué hace falta | Estado de los datos |
| --- | --- | --- |
| Entradas, mezcla y apertura | Convertir s/entrada en carga anual | Disponibles para las tres familias |
| Tiempo humano separado del ciclo de equipo | Calcular carga de atención | Catálogo disponible; culata incluye reservas de estudio |
| Orden y frecuencia de intervenciones | Comprobar colisiones y acoplamiento | Cronogramas de estudio con hipótesis documentadas |
| Preparaciones por grupo y atención | Imputar una vez cada reglaje | [Desglose de estudio](rutas-fabricacion.md#desglose-del-método-humano-controles-de-culata-reglajes-y-op-20) |
| Desplazamientos, habilitaciones y reparto | Dimensionar grupos compartidos | Hipótesis del [ensayo por turno](#cobertura-real-por-turno-sobre-u-45-comercial) |
| Calendarios, descansos y relevos | Convertir carga en cobertura por turno | Pausas simuladas y [cuadrante nominativo día a día](#cuadrante-anual-por-rol), también para `cov4` (`235` días Tarancón `2025`, `0` incumplimientos) |
| Fallos y reparación por especialidad | Dimensionar mantenedores y esperas | Sin parámetros de planta trazables |
| Viajes, cargas y recorridos | Dimensionar medios y conductores | [Contraste de manutención](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales) y conciliación por turno |

No se inventan tiempos para completar totales: las tareas sin cronometraje se
formulan como hipótesis explícitas por tarea.

### Carga, suplementos y dotación

Para entradas anuales `N`, trabajo humano `t` (s/entrada), apertura `H` y
fracción manual utilizable `f`:

`L = N × t / 3.600` h/año; `n_carga = techo(L / (H × f))`.

Es una cota necesaria de carga idealmente repartible, no una asignación
factible ni acumulable entre familias sin polivalencia interfamilia. Las
**303.461 entradas/familia** ya incorporan `η = 0,9906` y la reserva binomial
para `300.000` buenas ([rendimiento](rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas)).
Las averías se modelan por VDI 3423 en simulación y no entran en el denominador
humano. La fracción manual `f = 0,85` (adoptada en tapa y solo sensibilidad en
cigüeñal y culata) se aplica una sola vez y habrá de conciliarse con los
descansos en calendario definitivo.

## Cálculos ejecutados y suficiencia por familia

Los valores canónicos de carga por bloque residen en SQLite
(`buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /cargas`,
con orígenes `balance-tapa.json`, `ruta-tiempos-ciguenal.json` y
`tiempos-ruta-estudio.json`):

- **Tapa (`E1` activo ATC en `U-45-COM`):** `580,994602 s/entrada` (`90 + 144 +
  191,994602 + 20 + 135 s`), **`48.974,779 h/año`** (`9` equiv. a `f = 1`,
  **`11` equiv. a `f = 0,85`**). Antecedente `E0`: `760,994602 s/entrada`,
  `64.147,829 h/año` (`12`/`14` equiv.). Los `20 s` de lavado ya son por pieza;
  la preparación de campaña queda fuera por no separar su parte humana. Los
  campos históricos `5/6/4/14` corresponden a bases distintas y no se suman.
- **Cigüeñal:** `434,000000 s/entrada` en 14 filas, **`36.583,909 h/año`**
  (`7` equiv. a `f = 1`; `8` con `f = 0,85` solo sensibilidad). Incluye `15 s`
  de atención en `OP-80` (cesta de `36`, `429 s` como sensibilidad a `10 s`) y
  `30 s` en `OP-140`; `OP-95` y preparaciones quedan fuera.
- **Culata:** **`2.170 s-persona/entrada`** de reserva de ciclo (`182.919,547
  h/año`, `33` equiv. a `f = 1`; `39` a `f = 0,85` sensibilidad) más **`300
  s-persona/entrada`** de reglajes amortizados (`2.470 s-persona/entrada` =
  `208.207,964 h-persona/año`, `37` equiv. a `f = 1`; `44` a `f = 0,85`), con
  `1.500 s` de controles íntegramente reservados ([catálogo de fases](rutas-fabricacion.md#catálogo-de-fases-de-atención)).

Estos enteros son cotas parciales por carga, no dotaciones por turno. Al
retirar `0,85` de disponibilidad en máquinas y aprobar `U-45-COM` (`45 CUL-01`,
`5 TAP-01 E1`, `1 OP-20`), los puestos directos de partida quedan en **`86`
dedicados (`dedicado_86`) y `73` en polivalencia intrafamilia**
([contraste simétrico](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)).

### Atención en centros dedicados de CUL-01 (`U-45-COM`)

Los `45` centros `CUL-01` (`8 + 19 + 18` en `CUL-BRUTO`, `CUL-A` y `CUL-CIERRES`)
adoptan la cobertura calculada abajo (`39` directos de producción + `2`
dedicados a `CUL-03`), con los [traspasos en cuna](distribucion-planta.md#traspasos-entre-amarres-de-cul-01)
en la dotación de manutención. Los antecedentes `47–50` centros (`A = 0,85`)
quedan fuera del estudio vigente.

## Roles y plantilla formal de entrada

La salida `/plantilla_entrada` de `dimensionado-plantilla.json` fija
**`lista_para_simular = true`** (`36` campos operativos completos a partir de
`cobertura-turno-u45.json` y `metodo-humano-sup03.json`), dejando los **`3`
campos de nómina anual** (`personas`, `jornada_anual_individual_h`,
`ausencia_no_incluida_en_jornada`) en `null`: la nómina se calcula en el
[cuadrante anual](#cuadrante-anual-por-rol).

### Cobertura real por turno sobre `U-45` comercial

El [ensayo DES de turno](../scripts/plantilla/simular_cobertura_turno_u45.py)
(`buscar_contexto.py --leer data/fabricacion/resultados/cobertura-turno-u45.json --pointer /simulaciones_directos`
y `--pointer /resumen_plantilla_turno`) ensaya `540` entradas/familia con
desplazamientos a `1,2 m/s` en `U-45-COM` y `8` oleadas de pausa de `20 min/turno`:

- **`polivalente_73_turno_real` (`73` dir. + `9` ind. = `82`):** incumple
  caudal objetivo (`53,805 pz/h`) en culata (`51,57 / 55,31 / 58,40 pz/h`;
  espera `175,9 s/pz`).
- **`polivalente_79_con_relevo_pausas` (`79` dir. + `9` ind. = `88 <= 108`
  `SUP-08`, adoptado):** cumple en las tres familias (`54,19 / 55,32 / 58,38
  pz/h`, espera `78,1 s/pz`, `27,50 h-p` desplazamiento). En el [piloto
  integrado](criterio-modelado-evaluacion.md#ajuste-de-operación-de-cul-03)
  (`8+19+18` dedicado y manutención finita), `2` de las `41` personas de `CUL`
  pasan dedicadas a `CUL-03` (`39+2`). En esta ventana corta, ese reparto exige
  [relevar sus pausas](#ausencias-y-sustituciones-por-competencia).
- **`dedicado_86_turno_real` (`86` + `9` = `95`) y sensibilidad `91` (`100`):**
  mantienen caudales `53,34 / 53,22 / 56,73` y `53,56 / 53,19 / 56,65 pz/h` con
  mayor dotación directa frente al grupo polivalente `79`.

Desglose operativo por turno (`88` personas; antecedente tripulado `102`,
detalle en `cobertura-turno-u45.json#/resumen_plantilla_turno` e
`#/intralogistica_conciliada`):

| Función de flujo | Frontera y regla | Dotación/turno |
| --- | --- | ---: |
| Culata (`produccion_culata`) | `39` polivalentes `CUL` + `2` `CUL-03` + `4` `REC-AL` | **`45`** |
| Tapa (`produccion_tapa`) | `13` polivalentes `TAP` + `4` `REC-AL` | **`17`** |
| Cigüeñal (`produccion_ciguenal`) | `17` polivalentes `CIG` (`OP-10..OP-140`) | **`17`** |
| Metrología y calidad | `1` laboratorio `SUP-03` (`58,36 %`) + `1` verificador planta | **`2`** |
| Mantenimiento (`mantenedores`) | `1` mecánico + `1` eléctrico/CNC + `1` polivalente | **`3`** |
| Manutención (`manutencion`) | **`2` conductores residuales** (muelles `IN/OUT`, residuos `Al/Fe/CBN`, consumibles e incidencias, sensibilidad `3`). El caso de estudio asigna los flujos `5N` y de línea a **`23` AGV/AMR físicos** (`18 + 5` en reserva). | **`2`** |
| Utillaje `SUP-04` y coordinación | `1` preajuste herramientas + `1` coordinador de turno | **`2`** |
| **Total taller por turno** | **`79` directos + `9` indirectos (`+20` holgura `SUP-08`; antecedente `102`)** | **`88`** |

`REC-AL` es agrupación de máquina, no polivalencia automática de tareas;
`1.517,3 h/año` de tapa en `SUP-03` son carga de laboratorio, no horas humanas
acreditadas; ingeniería, administración (`P2/P3`), visitas y limpieza quedan
fuera de este informe.

#### Ausencias y sustituciones por competencia

El mismo ensayo (`--pointer /ausencias_y_sustituciones`) retira una persona de
cada grupo, con `2` fijas en `CUL-03`. Competencias de estudio: la recepción
común de Al se cubre desde `CUL` o `TAP`; `CUL` y `TAP`, desde recepción;
lavado, desde `CUL`; la célula Fe solo desde Fe. La tabla da la holgura de la
familia más lenta frente a `53,805 pz/h`, en porcentaje:

| Directos y pausa de lavado | Completa | Falta recepción | Falta `CUL` | Falta `TAP` | Falta `CIG` | Falta lavado |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `79`, sin relevo | `−0,37` | `−0,44` | `−0,51` | `−0,37` | `−0,37` | `−35,70` |
| `79`, relevada desde `CUL` | **`+0,65`** | `+0,71` | `+0,57` | `+0,65` | `+0,65` | `−32,85` |
| `73`, sin relevo | `−3,85` | `−3,56` | `−7,84` | `−3,85` | `−3,85` | `−35,70` |
| `73`, relevada desde `CUL` | `−3,69` | `−2,87` | `−7,44` | `−3,69` | `−3,69` | `−32,85` |

- Con `79` hay que **relevar las pausas de `CUL-03`** (`40 min` por turno de una
  persona de `CUL`, sin contratar) y **cubrir siempre una ausencia de lavado**
  desde `CUL`. Con ambas reglas, cualquier ausencia aislada cumple.
- `73` directos no cumplen en ningún caso.
- El margen de culata es inferior al `1 %`. Las diferencias de décimas entre
  columnas dependen de la secuencia de la ventana y no indican que una ausencia
  mejore el caudal.

#### Recorridos y salida al aseo

El ensayo supone que cada persona polivalente recorre la mitad de la distancia
entre centroides de recursos. Con la distancia Manhattan entera, y con un
trayecto al aseo por persona y turno según las
[rutas del encaje](distribucion-planta.md#núcleos-de-aseos-de-taller)
(sin tiempo de uso, supuesto de estudio), quedan estas holguras con la pausa de
lavado relevada (`--pointer /recorridos`):

| Caso | `79` directos | `73` directos |
| --- | ---: | ---: |
| Base | `+0,65 %` | `−3,69 %` |
| Recorrido entero entre puestos | **`−0,08 %`** | `−11,90 %` |
| Aseo solo en `SUP-08` | `+0,69 %` | `−3,88 %` |
| Con `ASEO-T2` y `ASEO-T3` | `+0,66 %` | `−4,01 %` |
| Trayecto anual de directos, solo `SUP-08` → con los núcleos | `2.735,4` → `1.463,1 h` | `2.527,1` → `1.357,6 h` |

El cumplimiento de `79` **depende de que la polivalencia se organice en
subzonas**: con recorridos enteros culata queda un `0,08 %` por debajo. Los
núcleos ahorran trayecto, pero su efecto sobre el caudal no se distingue en esta
ventana.

Si la salida exige relevo, un desplazamiento por turno (`705` turnos/año, sin el
tiempo de uso, que no está medido) ocupa al sustituto lo siguiente en cada puesto
(`buscar_contexto.py --leer data/distribucion-planta/resultados/validacion-sup08.json --pointer /cobertura_salidas_aseo`):

| Puesto | Destino | Ida y vuelta, solo `SUP-08` → con núcleos (s) | Relevo anual (h) |
| --- | --- | ---: | ---: |
| `CUL-03`, lavado continuo | `ASEO-T3` | `102,7` → `92,8` | `18,2` |
| `OP-70`, tratamiento térmico | `ASEO-T3` | `267,2` → `106,7` | `20,9` |
| `OP-80`, tratamiento térmico | `ASEO-T3` | `226,6` → `66,1` | `12,9` |
| `SUP-03`, laboratorio | `ASEO-T2` | `330,2` → `109,7` | `21,5` |
| `OP-60/110` | `ASEO-T3` | `305,0` → `144,5` | `28,3` |
| `SUP-04`, utillaje | `ASEO-T3` | `289,5` → `81,7` | `16,0` |

### Mantenedores y manutención

En el [motor actual](../scripts/simulacion/simulacion_estocastica/motor.py),
`mantenedores = 1` y `medios = None` son valores por defecto de código, no
resultados. La modelización usa `LeyFallo` sobre reloj operativo
([contraste de disponibilidad](criterio-modelado-evaluacion.md#contraste-monte-carlo-sobre-reloj-nominal-con-leyfallo-operativa);
[NIST Simantha](https://www.nist.gov/services-resources/software/simantha-simulation-manufacturing)
como precedente metodológico sin transferencia numérica).

#### Correctivo y preventivo

Aplicar preventivo según manual y modo de fallo (lubricación/filtros CNC,
bombas/boquillas de lavado, refrigeración y protecciones térmicas). Mantener
correctivo en cada turno: los fallos críticos de seguridad, calidad o capacidad
paran o aíslan de inmediato; los de efecto controlado pueden diferirse con
límite, responsable y registro; operar a fallo se limita a auxiliares sin impacto
en seguridad ni proceso. Apoyos de principio:
[`Mantenimiento_industrial`](https://notebooklm.google.com/notebook/f29cc3ed-8d92-4c94-9564-3bacad9978e1)
(temas 1, 3 y 6),
[EMAG](https://www.emag.com/products-services/after-sales-service/technical-services/maintenance/)
y [Ecoclean](https://ecoclean-group.net/news/downloads/).

#### Cobertura de mantenimiento por turno

El reparto asigna mecánico/hidráulico, eléctrico/CNC-PLC y polivalente (con
escalado OEM para inducción, PLC de seguridad e intervenciones de dos personas).
El [ensayo de cobertura](../scripts/plantilla/simular_cobertura_turno_u45.py)
(`buscar_contexto.py --leer data/fabricacion/resultados/cobertura-turno-u45.json --pointer /mantenimiento`)
modela `79` máquinas (`192,5 s` ida/vuelta desde `SUP-01`, `115,48 m`
ponderados) y estima el preventivo sobre **`104` activos** (`79` máquinas,
`23` AGV/AMR físicos y `2` equipos tripulados residuales, excluyendo el
preventivo autónomo de nivel 1 y TUS/CFD). Resultan **`4.148,5 h/año`** en
turno L–V y **`4.844,0 h/año`** fuera de turno, `8.992,5 h/año` en total.
Los tiempos por vehículo son una hipótesis de cobertura. El correctivo de
la simulación se limita a las máquinas y queda pendiente cerrar las tareas
de reparación de los vehículos y el apoyo del proveedor.

- **Cola común (`3` intercambiables + preventivo L–V *ex post*):** `A996_base`
  (`1.631,1 h/año` corr., `34,16 %` uso, `0,09 min` espera) y `A980_ZF`
  (`8.106,9 h/año` corr., `72,43 %` uso, `6,07 min` espera).
- **Con especialidades y preventivo L–V en la misma cola (CRN, repartos
  mec./eléc. `50/50`, `70/30`, `100/0`):** `A996_base` cumple el `100,00 %` del
  preventivo con esperas medias de `2,55–5,33 min`. En `A980_ZF`, el correctivo
  (`1,44` puestos) rebasa los `1,29` puestos efectivos de una especialidad y
  provoca diferimiento del `10,41–44,10 %` bajo `correctivo_prioritario_np`
  (`22,33–65,41 min` de espera media) o divergencia (`1.223` fallos pendientes en `100/0`) bajo
  `preventivo_protegido`.

**Preventivo compartido y apoyo externo.** Si mecánico y eléctrico también
hacen preventivo cuando no tienen correctivo, con `20 min` de pausa escalonada
por técnico, las `4.148,5 h` se ejecutan enteras. El apoyo externo se ensaya
como sensibilidad: repara lo que sigue en cola a `1 h` o `4 h`. Resultados de
`A980_ZF` para repartos mec./eléc. `50/50`, `70/30` y `100/0`:

| Política | Preventivo diferido (h) | Espera media (min) | Horas externas | Disponibilidad resultante (%) |
| --- | --- | --- | --- | --- |
| Correctivo prioritario, solo polivalente | `431,8 / 723,1 / 1.829,4` | `22,33 / 28,27 / 65,41` | `0` | `96,92 / 96,67 / 95,12` |
| Compartido | `0` | `25,54 / 30,47 / 58,46` | `0` | `96,79 / 96,58 / 95,41` |
| Compartido y externo a `1 h` | `0` | `16,75 / 17,95 / 23,25` | `679,2 / 781,4 / 1.126,2` | `97,16 / 97,11 / 96,88` |
| Compartido y externo a `4 h` | `0` | `25,36 / 30,06 / 52,82` | `5,5 / 7,8 / 77,0` | `96,79 / 96,59 / 95,64` |

En estas filas no quedan averías pendientes al cierre. La disponibilidad
resultante es `MTTF / (MTTF + espera + desplazamiento + reparación)`. La
reparación activa ya está en el `98,0 %` de entrada y el preventivo en turno no
se suma como parada. En `A996_base` (entrada `99,6 %`) las tres políticas
cumplen el preventivo y quedan en `99,49–99,53 %`.

Los tres mantenedores se sostienen para `A996_base` (con preventivo mayor fuera
de turno). Las `4.844,0 h/año` fuera de turno no entran en esta cola y se ejecutan
en sábados, festivos y cierre de agosto vía Bloque 4.4 para no rebasar las
`80 h/año` de horas extra por trabajador (`ET art. 35.2`).

**Conciliación de calendario y refuerzo para `>= 98 %` (`#/mantenimiento/conciliacion_y_refuerzo_disponibilidad`).**
En `705` turnos (`5.640 h` productivas y `3.120 h` no productivas al año), los
`3` técnicos internos suman `16.920,0 h` brutas y **`16.215,0 h` netas** tras
descontar `705,0 h` de pausas. Con `4.148,5 h` de preventivo interno L–V,
`A996_base` consume `5.779,6 h` (`35,64 %` neto, `160,3 h` de desplazamiento) y
`A980_ZF` consume `12.255,4 h` (`75,58 %` neto; `7.561,6 h` de reparación activa
más `545,3 h` de desplazamiento). En `A980_ZF`:

- **Límite matemático del supuesto de desplazamiento:** si los `3,21 min` de ida
  y vuelta se suman sobre los `45,0 min` de `MTTR` contractual, el techo con
  espera nula es **`97,86 %`** (`97,882 %` muestral); ningún refuerzo alcanza
  `98,00 %` sin incluir ese trayecto en el `MTTR` de entrada o mejorar `MTTF`/`MTTR`.
- **Bajo `MTTR = 45 min` total (homogéneo con `MotorEstocastico`, techo `98,00 %`):**
  las opciones mínimas que alcanzan `~98,0 %` en todos los repartos (`50/50`, `70/30` y `100/0`) son:

| Opción de refuerzo en `A980_ZF` | Prev. L–V interno (h) | Ext. corr. máx. (h) | Disp. con desp. extra (%) | Disp. con `MTTR = 45 min` total (%) |
| --- | ---: | ---: | ---: | ---: |
| Base `3` téc. (`1+1+1`) | `4.148,5` | `0` | `95,41–96,79` | `96,00–97,06` |
| Base `3` téc. + ext. `1 h` | `4.148,5` | `1.126,2` | `96,88–97,16` | `97,08–97,37` |
| Base `3` téc. + traslado prev. a Bloque 4.4 | `0` | `0` | `95,88–97,37` | `96,47–97,59` |
| `4` téc. (`1+1+2`) + traslado prev. a Bloque 4.4 | `0` | `0` | `97,61–97,80` | `97,81–97,96` |
| **`5` téc. (`1+1+3`) + traslado prev. a Bloque 4.4** | **`0`** | **`0`** | `97,83–97,87` | **`97,99–98,01`** |
| **`6` téc. (`1+1+4`) con prev. interno** | **`4.148,5`** | **`0`** | `97,86–97,87` | **`98,00–98,02`** |

Si el cierre de simulación exige sostener `98 %` bajo `A980_ZF`, el refuerzo mínimo
acreditable es **`+2` polivalentes/turno trasladando las `4.148,5 h` de preventivo
al Bloque 4.4**, o **`+3` polivalentes/turno manteniendo el preventivo interno**. Siguen
pendientes los fallos reales por especialidad y los plazos de apoyo OEM.

#### Refuerzo adoptado para el plazo (`cov4`)

El [corte anual](criterio-modelado-evaluacion.md#refuerzo-de-mantenimiento-adoptado)
decide por entrega en plazo y no por sostener el `98 %` bajo `A980_ZF`: adopta
un polivalente más por turno (**4 mantenedores propios por turno**: `1`
mecánico, `1` eléctrico y `2` polivalentes), con el preventivo dentro del turno,
que opera al `97,2–97,5 %` de disponibilidad efectiva y cumple los seis casos
simulados.
La comparación de nómina, taquillas y aparcamiento sale de
[`comparar_refuerzo_mantenimiento.py`](../scripts/fabricacion/comparar_refuerzo_mantenimiento.py)
(`results/costes/comparativa-refuerzo-mantenimiento-v300000.json`):

| Ausencias | `0 %` | `5,72 %` | `6,39 %` | `7,71 %` |
| --- | ---: | ---: | ---: | ---: |
| Nómina con `cov4` | `292` | `306` | `307` | `312` |
| Taquillas libres de `373` | `81` | `67` | `66` | `61` |

Con `89` puestos de taller por turno, el aparcamiento pide `207` plazas
operativas y `240` en la sensibilidad conservadora, dentro de las `274`
trazadas. El [cuadrante nominativo](#cuadrante-anual-por-rol) verifica día a día
las cuatro nóminas de la tabla.

#### Manutención

La [intralogística automatizada](intralogistica-automatizada.md) asigna los
flujos repetitivos de almacén `5N` y suministro a línea a `23` AGV/AMR físicos
(`18` activos y `5` en reserva). La nómina de manutención recoge una bolsa
polivalente de **`2` conductores residuales/turno** para los muelles, los
retornables, los residuos, los consumibles y las incidencias. El antecedente
tripulado tenía `16`.

##### Dos frente a tres conductores

El [contraste](../scripts/plantilla/contrastar_conductores_residuales.py)
(`conductores-residuales-u45.json`, `24` réplicas de `235` jornadas, mismos
camiones para ambas dotaciones) usa el DES de muelles `2 IN + 2 OUT` con vacíos,
residuos, la bolsa de `1.500 h/año` de consumibles e incidencias y pausas. Cada
celda da `2 / 3` conductores:

| Escenario de muelle | Uso con pausas (%) | Camión espera conductor, media (min) | Espera de camión p95 (min) | Servicio auxiliar p95 (min) | Servicio auxiliar máx. (min) |
| --- | --- | --- | --- | --- | --- |
| Normal | `65,6 / 45,1` | `1,13 / 0,06` | `5,85 / 5,93` | `14,8 / 0,0` | `73 / 24` |
| Incidencias de tráfico | `67,0 / 46,1` | `2,21 / 0,26` | `9,26 / 9,33` | `31,4 / 1,6` | `139 / 61` |
| Avería de muelle | `65,6 / 45,1` | `1,15 / 0,06` | `5,84 / 5,95` | `15,1 / 0,0` | `65 / 17` |
| Estrés combinado | `72,5 / 49,8` | `2,93 / 0,36` | `16,45 / 16,31` | `43,0 / 4,5` | `153 / 65` |

- **Dos conductores sostienen los muelles:** el p95 de espera de camión es
  equivalente y ningún camión se desvía fuera.
- El tercero reduce la **respuesta de los servicios a demanda**. Añade `3`
  personas (`292` sobre la base de `289`) y **`87.992,10 €/año`**.
- Las cuarentenas no tienen frecuencia conocida. Con `360 min/jornada` de carga
  extra en el estrés combinado, dos conductores llegan al `85,0 %` de uso y un
  p95 auxiliar de `64,4 min`, frente a `58,1 %` y `8,5 min` con tres.

Se mantienen `2` como base (`manutencion_puestos_turno = 2`; `0 %` de camiones
desviados y espera p95 equivalente de `16,45` frente a `16,31 min` en `S4`). La
opción queda parametrizada (`conductores-residuales-u45.json#/criterio_decision`)
para activar `manutencion_puestos_turno = 3` (`+87.992,10 €/año`, `+3` personas en
base / `+4` con absentismo del `7,71 %`) solo si el cierre de simulación o las
cuarentenas exigen una respuesta auxiliar `p95 < 10 min` o elevan la ocupación
por encima del `80 %`. El modelo no incluye recorridos, cruces ni compatibilidad
de equipos.

## Equivalencia en nómina

Para cobertura uniforme de `n` personas durante `H` horas abiertas, jornada
individual `J` y ausencias adicionales `a`:

`P_equivalente = n × H / (J × (1 − a))`; `P_entero = techo(P_equivalente)`.

Las `5.640 h` ya contienen los tres turnos (no multiplicar por `3`), `f` no
sustituye a `J`, no se descuentan dos veces descansos o ausencias, el redondeo
se aplica al final sobre el grupo y la conversión definitiva exige el convenio
del [emplazamiento](definicion-emplazamiento.md#estado-de-la-decisión) y un
cuadrante de relevos factible.

### Cuadrante anual por rol

El [cuadrante](../scripts/plantilla/cuadrante_anual_u45.py) y su programación
nominativa ([`programacion_turnos_u45.py`](../scripts/plantilla/programacion_turnos_u45.py),
resultado en `cuadrante-anual-u45.json`) toman el calendario `2025` de Tarancón
(`ESP-CLM-01 BASE`, `236` días ajustados a **`235` días productivos / `705` turnos /
`5.640 h`** retirando el `2025-12-31` para preservar las `504 h` de agosto), la
jornada (`1.774 h`), las ausencias de [coste laboral](costes-fabricacion.md#bloque-2-laboral-de-fabricación-v300000)
y el [relevo escalonado de `SUP-08`](distribucion-planta.md#relevo-escalonado):
entrega presencial de `10 min` solo en `7` puestos. Las vacaciones (`14` días no
festivos en agosto más un bloque continuo de `10` días fuera de agosto, `>= 28`
días laborables `>= 22`) quedan fuera de la jornada efectiva y la pausa dentro de
la presencia de `8 h`. Sin ausencias adicionales (`289` personas):

| Rol | Puestos/turno | Nómina | Relevo presencial (h/año) | Noches por persona |
| --- | ---: | ---: | ---: | ---: |
| Culata (incluye `2` de lavado y `4` de recepción) | `45` | `144` | `235` | `73` |
| Tapa | `17` | `55` | `0` | `73` |
| Cigüeñal | `17` | `55` | `117,5` | `73` |
| Conductores | `2` | `7` | `0` | `67` |
| Mecánico, polivalente y utillaje (cada uno) | `1` | `4` | `0` | `59` |
| Eléctrico/CNC, laboratorio, verificador y coordinador (cada uno) | `1` | `4` | `117,5` | `59` |

El balance anual es **`512.686 h` contratadas − `496.320 h` de puesto abierto −
`822,5 h` de relevo = `15.543,5 h`** de margen (`4.683,5` en directos y `10.860`
en indirectos, casi todo por redondeo de personas). El solape íntegro anterior
de `79` puestos habría exigido `9.282,5 h`.

**Verificación día a día (`persona × fecha × turno`, `#/verificacion_nominativa_por_escenario`).**
La asignación completa (`62.040` registros persona-fecha-turno en `88` puestos/turno
y `62.745` en `89`) cumple con **`0` incumplimientos legales ni de cobertura** en la
base (`289` y `309` personas), con tres conductores (`292` y `313`) y en la dotación
adoptada `cov4` (`292`, `306`, `307` y `312`, claves `cov4` y `cov4_<ausencia>`):

- `4.935 / 4.935` relevos presenciales verificados por competencia (`822,5 h/año` exactas).
- `705 / 705` turnos con relevo de pausas en `CUL-03` y pareja completa en las pausas de los `9` indirectos (`2.115,0 h/año`; con `cov4`, `10` y `2.350,0 h/año`).
- Jornada máxima individual `<= 1.768,0 h` (`<= 1.774 h`) en `289`/`292` y `<= 1.648,0 h` en `309`/`313`; descanso mínimo entre jornadas `15,83 h` (`>= 12 h`) y descanso semanal mínimo `47,83 h` (`>= 36 h`).

Las pausas de los `9` indirectos de la base (`/pausa_indirectos`) se cubren dentro de la
presencia, por parejas y sin salir las dos a la vez: conductores entre sí;
mecánico y eléctrico con el polivalente; laboratorio con verificador; utillaje
con coordinador. En `cov4` cada uno de los cuatro mantenedores sale en su propia
oleada. La cobertura del laboratorio exige formar al verificador.

**Absentismo del `7,71 %` y matriz mínima de polivalencia (`#/absentismo_y_polivalencia`).**
Se simulan `100` años (`70.500` turnos) sobre el cuadrante nominativo: cada titular
y cada reserva faltan con la tasa del `7,71 %`, y las reservas presentes cubren las
bajas de su rol. Cada persona es reserva solo en las jornadas que le quedan hasta
`1.774 h`, fuera de su bloque libre más largo y con `12 h` de descanso.

- **Sin polivalencia entre grupos**, ampliar la plantilla reduce mucho el riesgo en
  directos, pero apenas cambia el bloqueo de los indirectos singulares, que ronda
  uno de cada cuatro turnos: con un puesto por turno no hay reserva todos los días.
- **Con la matriz mínima** (`CUL -> LAV` `>= 4`/turno; `REC-AL -> CUL` `>= 4`/turno;
  `TAP -> REC-AL` `>= 3`/turno; `OP-70/80` `>= 4`/cohorte en `CIG`; parejas cruzadas
  en calidad, mantenimiento, utillaje/coordinación y respaldo `REC-AL` en
  carretilla) ambos riesgos bajan mucho, aunque no desaparecen.

Con `cov4` (`/absentismo_y_polivalencia/cov4_292_vs_312`), `312` personas y la
misma matriz, queda en riesgo el `0,148 %` de los turnos en directos y el `0,743 %`
en indirectos, unos `1` y `5` turnos al año. La ampliación hace falta por los
directos; en indirectos no mejora el resultado de las `292`. Las bajas se suponen
independientes cada día: no se representan bajas largas ni con causa común.
El riesgo en directos está **subestimado y pendiente de recalcular**: admite hasta
`4` ausentes en `CIG` y `3` en `TAP`, umbrales de un ensayo corto sin averías que
los ensayos posteriores con averías no confirman.
El bloqueo de indirectos mide si falta una **competencia**: con cuatro
mantenedores, dos ausencias dejan todavía una mecánica y otra eléctrica. No mide
el plazo, que se ha simulado con los cuatro presentes y no se cumple siempre con
tres. Las horas contratadas bastan para reponerlos con el `7,71 %` (`180,5 h/año` de
margen en polivalentes, el rol más justo), pero el cuadrante no deja reserva de
mantenimiento todos los días: esas bajas exigen mover jornadas, y la sustitución
no se ha simulado en el DES.

| Escenario | Nómina | Taquillas libres de `373` |
| --- | ---: | ---: |
| Sin ausencias adicionales | `289` | `84` |
| Ausencias `5,72 %` / `6,39 %` / `7,71 %` | `303` / `304` / `309` | `70` / `69` / `64` |
| Tres conductores | `292` | `81` |
| Tres conductores y `7,71 %` | `313` | `60` |

Las de `cov4` están en el
[refuerzo adoptado](#refuerzo-adoptado-para-el-plazo-cov4).

## Integración especificada y ensayo controlado

`/integracion_motor_productivo` está integrado tanto en [`MotorPersonal`](../scripts/simulacion/simulacion_estocastica/personal_planta.py)
como en [`MotorEstocastico`](../scripts/simulacion/simulacion_estocastica/motor.py)
y [campana.py](../scripts/simulacion/simulacion_estocastica/campana.py) (quedan
fuera relevos individuales, desplazamientos físicos generales y cola de
`SUP-03`), bajo cuatro reglas contractuales:

1. Descomponer cada suboperación en fases ordenadas y conciliarlas con ciclo y
   preparaciones sin duplicar `proceso_s`.
2. Adquirir persona habilitada y equipo, registrar espera con retención de
   máquina, liberar persona en automático y asignar `144 s` en `TAP-01 E1`.
3. Definir calendarios, relevos, prioridades, bloqueo, interrupción `preempt-resume`
   por avería e invalidez de solapes.
4. Publicar trabajo humano, esperas, colas, retención, caudal y WIP conservando
   la referencia ilimitada y rechazando entradas incompletas.

El ensayo sintético de verificación (`24` piezas, `20 s` manual + `10 s` aut.,
FCFS; `dimensionado-plantilla.json#/ensayo_sintetico`) confirma la liberación en
automático (`490 s` con `1` op. y `2/3` máq.; `360 s` con `2/3` op. y `2` máq.,
`0 s` espera), sin validar por sí solo las rutas de planta ni sustituir las `540`
entradas.

## Cobertura conservadora ejecutada sobre las rutas

`H-RES-01` (`116` puestos instalados, pico `112` en `R0`) reproduce el
determinista de `540` entradas sin esperas ni WIP final
(`data/fabricacion/resultados/cobertura-plantilla.json#/contraste`). En
[`MotorPersonal`](../scripts/simulacion/simulacion_estocastica/personal_planta.py),
cuando las fases concilian con el ciclo, la persona queda libre en automático.

### Contraste con las fases del catálogo

Con tiempo desatendido explícito (`contraste-fases-atencion.json#/escenarios`),
`dedicado_86` y `polivalente_73` reproducen el nominal de `540` entradas sin
colas; retirar una persona en `CUL-01` sobre `86` genera demoras sin retrasar el
vaciado.

### Contraste estocástico de perfiles candidatos

En `540` entradas (`contraste-personal-estocastico.json#/diseno_s2` y
`#/perfiles`), `ilimitado`, `H-RES-01`, `dedicado_86` y `polivalente_73` se
comparan en nominal, `S2` (variabilidad de ciclo; semiamplitud objetivo `5 %`) y
`S3` (parada de culata, liberando al operario al fallar). `H-RES-01` iguala a
`ilimitado`; en `S2`, `86` y `73` acumulan `27,6` y `8,6 s/pz` de espera de
personal en culata. Frente a `ilimitado`, la estancia de culata crece
`53,5 s/pz` en `86` (IC95 `27,0–80,0`), y en `73` el intervalo incluye cero.

#### Contraste continuo de 18.000 entradas por familia en `U-45-COM`

Ampliando la [campaña larga](criterio-modelado-evaluacion.md#campaña-larga-continua-de-18000-entradas-por-familia-en-u-45-com)
con fases de atención y cobertura continua (`contraste-personal-estocastico-largo.json#/escenarios`;
`--modo largo` en [contrastar_personal_estocastico.py](../scripts/plantilla/contrastar_personal_estocastico.py)),
`dedicado_86` y `polivalente_73` sostienen `~53,8 pz/h` en el segundo ciclo y
añaden `~30 s` y `~6 s` por pieza de estancia en culata a `99,6 %` (`73` ya
presenta demoras en nominal al coincidir preparaciones). El [ensayo por turno](#cobertura-real-por-turno-sobre-u-45-comercial)
evalúa aparte los `79` directos con pausas y desplazamientos.

### Ensayos de servicios y límites del cierre

En el [motor de servicios](../scripts/simulacion/simulacion_estocastica/personal.py),
`H-MANT-01` (dos fallos solapados) requiere `2` mantenedores para cero espera, y
`H-TRANS-01` (ráfagas de `4` piezas, demanda congelada) requiere `17`, `18` y `25`
pares para servicios de `30`, `60` y `120 s`; son cotas aisladas que no se
suman a la plantilla operativa. La [cobertura por turno](#cobertura-real-por-turno-sobre-u-45-comercial)
alimenta la [validación de SUP-08](distribucion-planta.md#validación-de-aforos-aparatos-y-relevo-de-sup-08)
y el [aparcamiento](../specs/especificacion-parcela.md#implantación-exterior).

## Reproducción

El cuadrante necesita antes el coste laboral y `validar_sup08.py`, que parten de
la cobertura por turno. Desde la raíz, regenerar el catálogo antes de los contrastes de fases y
ejecutar el contraste determinista antes del estocástico (`python -m
simulacion_estocastica.campana` y `python -m simulacion_estocastica` para la
campaña base y la demo sintética):

```powershell
.\scripts\uv.ps1 run --locked python scripts/plantilla/simular_cobertura_turno_u45.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/dimensionar_plantilla.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/cuadrante_anual_u45.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/contrastar_conductores_residuales.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/dimensionar_cobertura.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/catalogar_fases_atencion.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/contrastar_fases_atencion.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/contrastar_personal_estocastico.py
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /cargas/0
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /plantilla_entrada
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/resultados/contraste-personal-estocastico.json --pointer /diseno_s2
.\scripts\uv.ps1 run --locked pytest tests/plantilla -q
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py verificar
```
