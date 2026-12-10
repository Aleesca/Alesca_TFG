# Dimensionado de la plantilla de la simulación

El cálculo distingue **carga de trabajo**, **dotación simultánea por turno**
y **plantilla total en nómina**. Para `U-45` se adopta una
[dotación operativa simulada](#cobertura-real-por-turno-sobre-u-45-comercial)
de **87 personas por turno (78 directos y 9 indirectos)** tras la
[automatización intralogística con AGV/AMR](intralogistica-automatizada.md)
(frente al antecedente tripulado de `101` personas/turno con `16` conductores). El
[cálculo de nómina anual](#equivalencia-en-nómina) requiere la jornada
aplicable, las ausencias y el cuadrante de relevos.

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
| Calendarios, descansos y relevos | Convertir carga en cobertura por turno | Pausas y relevos simulados; cuadrante anual pendiente |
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
dedicados (`dedicado_86`) y `72` en polivalencia intrafamilia**
([contraste simétrico](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)).

### Atención en centros dedicados de CUL-01 (`U-45-COM`)

Los `45` centros `CUL-01` (`8 + 19 + 18` en `CUL-BRUTO`, `CUL-A` y `CUL-CIERRES`)
adoptan la cobertura calculada abajo (`38` directos de producción + `2`
dedicados a `CUL-03`), con los [traspasos en cuna](distribucion-planta.md#traspasos-entre-amarres-de-cul-01)
en la dotación de manutención. Los antecedentes `47–50` centros (`A = 0,85`)
quedan fuera del estudio vigente.

## Roles y plantilla formal de entrada

La salida `/plantilla_entrada` de `dimensionado-plantilla.json` fija
**`lista_para_simular = true`** (`36` campos operativos completos a partir de
`cobertura-turno-u45.json` y `metodo-humano-sup03.json`), dejando los **`3`
campos de nómina anual** (`personas`, `jornada_anual_individual_h`,
`ausencia_no_incluida_en_jornada`) en `null`.

### Cobertura real por turno sobre `U-45` comercial

El [ensayo DES de turno](../scripts/plantilla/simular_cobertura_turno_u45.py)
(`buscar_contexto.py --leer data/fabricacion/resultados/cobertura-turno-u45.json --pointer /simulaciones_directos`
y `--pointer /resumen_plantilla_turno`) ensaya `540` entradas/familia con
desplazamientos a `1,2 m/s` en `U-45-COM` y `8` oleadas de pausa de `20 min/turno`:

- **`polivalente_72_turno_real` (`72` dir. + `9` ind. = `81`):** incumple
  caudal objetivo (`53,805 pz/h`) en culata (`49,67 / 55,30 / 58,40 pz/h`;
  espera `209,5 s/pz`).
- **`polivalente_78_con_relevo_pausas` (`78` dir. + `9` ind. = `87 <= 108`
  `SUP-08`, adoptado):** cumple en las tres familias (`54,20 / 55,31 / 58,38
  pz/h`, espera `100,7 s/pz`, `32,05 h-p` desplazamiento). En el [piloto
  integrado](criterio-modelado-evaluacion.md#ajuste-de-operación-de-cul-03)
  (`8+19+18` dedicado y manutención finita), `2` de las `40` personas de `CUL`
  pasan dedicadas a `CUL-03` (`38+2`).
- **`dedicado_86_turno_real` (`86` + `9` = `95`) y sensibilidad `91` (`100`):**
  mantienen caudales `53,33 / 53,19 / 56,73` y `53,56 / 53,18 / 56,65 pz/h` con
  mayor dotación directa frente al grupo polivalente `78`.

Desglose operativo por turno (`87` personas; antecedente tripulado `101`,
detalle en `cobertura-turno-u45.json#/resumen_plantilla_turno` e
`#/intralogistica_conciliada`):

| Función de flujo | Frontera y regla | Dotación/turno |
| --- | --- | ---: |
| Culata (`produccion_culata`) | `38` polivalentes `CUL` + `2` `CUL-03` + `4` `REC-AL` | **`44`** |
| Tapa (`produccion_tapa`) | `13` polivalentes `TAP` + `4` `REC-AL` | **`17`** |
| Cigüeñal (`produccion_ciguenal`) | `17` polivalentes `CIG` (`OP-10..OP-140`) | **`17`** |
| Metrología y calidad | `1` laboratorio `SUP-03` (`58,36 %`) + `1` verificador planta | **`2`** |
| Mantenimiento (`mantenedores`) | `1` mecánico + `1` eléctrico/CNC + `1` polivalente | **`3`** |
| Manutención (`manutencion`) | **`2` conductores residuales** (muelles `IN/OUT`, residuos `Al/Fe/CBN`, consumibles e incidencias, sensibilidad `3`). El caso de estudio asigna los flujos `5N` y de línea a **`23` AGV/AMR físicos** (`18 + 5` en reserva). | **`2`** |
| Utillaje `SUP-04` y coordinación | `1` preajuste herramientas + `1` coordinador de turno | **`2`** |
| **Total taller por turno** | **`78` directos + `9` indirectos (`+21` holgura `SUP-08`; antecedente `101`)** | **`87`** |

`REC-AL` es agrupación de máquina, no polivalencia automática de tareas;
`1.517,3 h/año` de tapa en `SUP-03` son carga de laboratorio, no horas humanas
acreditadas; ingeniería, administración (`P2/P3`), visitas y limpieza quedan
fuera de este informe.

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

Los tres mantenedores se sostienen para `A996_base` (con preventivo mayor fuera
de turno); siguen pendientes los fallos reales por especialidad y los plazos de
apoyo OEM.

#### Manutención

La [intralogística automatizada](intralogistica-automatizada.md) asigna los
flujos repetitivos de almacén `5N` y suministro a línea a `23` AGV/AMR físicos
(`18` activos y `5` en reserva). La nómina de manutención recoge una bolsa
polivalente de **`2` conductores residuales/turno** para los muelles, los
retornables, los residuos, los consumibles y las incidencias. Se estudia un
tercer conductor como sensibilidad. El antecedente tripulado tenía `16`.

## Equivalencia en nómina

Para cobertura uniforme de `n` personas durante `H` horas abiertas, jornada
individual `J` y ausencias adicionales `a`:

`P_equivalente = n × H / (J × (1 − a))`; `P_entero = techo(P_equivalente)`.

Las `5.640 h` ya contienen los tres turnos (no multiplicar por `3`), `f` no
sustituye a `J`, no se descuentan dos veces descansos o ausencias, el redondeo
se aplica al final sobre el grupo y la conversión definitiva exige el convenio
del [emplazamiento](definicion-emplazamiento.md#estado-de-la-decisión) y un
cuadrante de relevos factible.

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
`dedicado_86` y `polivalente_72` reproducen el nominal de `540` entradas sin
colas; retirar una persona en `CUL-01` sobre `86` genera demoras sin retrasar el
vaciado.

### Contraste estocástico de perfiles candidatos

En `540` entradas (`contraste-personal-estocastico.json#/diseno_s2` y
`#/perfiles`), `ilimitado`, `H-RES-01`, `dedicado_86` y `polivalente_72` se
comparan en nominal, `S2` (variabilidad de ciclo; semiamplitud objetivo `5 %`) y
`S3` (parada de culata, liberando al operario al fallar). `H-RES-01` iguala a
`ilimitado`; `86` y `72` acumulan esperas en culata con intervalos de diferencia
en `S2` que incluyen cero.

#### Contraste continuo de 18.000 entradas por familia en `U-45-COM`

Ampliando la [campaña larga](criterio-modelado-evaluacion.md#campaña-larga-continua-de-18000-entradas-por-familia-en-u-45-com)
con fases de atención y cobertura continua (`contraste-personal-estocastico-largo.json#/escenarios`;
`--modo largo` en [contrastar_personal_estocastico.py](../scripts/plantilla/contrastar_personal_estocastico.py)),
`dedicado_86` y `polivalente_72` sostienen `~53,8 pz/h` en el segundo ciclo y
añaden `~28 s` y `~14 s` por pieza de estancia en culata a `99,6 %` (`72` ya
presenta demoras en nominal al coincidir preparaciones). El [ensayo por turno](#cobertura-real-por-turno-sobre-u-45-comercial)
evalúa aparte los `78` directos con pausas y desplazamientos.

### Ensayos de servicios y límites del cierre

En el [motor de servicios](../scripts/simulacion/simulacion_estocastica/personal.py),
`H-MANT-01` (dos fallos solapados) requiere `2` mantenedores para cero espera, y
`H-TRANS-01` (ráfagas de `4` piezas, demanda congelada) requiere `17`, `18` y `25`
pares para servicios de `30`, `60` y `120 s`; son cotas aisladas que no se
suman a la plantilla operativa. La [cobertura por turno](#cobertura-real-por-turno-sobre-u-45-comercial)
alimenta la [validación de SUP-08](distribucion-planta.md#validación-de-aforos-aparatos-y-relevo-de-sup-08)
y el [aparcamiento](../specs/especificacion-parcela.md#implantación-exterior).

## Reproducción

Desde la raíz, regenerar el catálogo antes de los contrastes de fases y
ejecutar el contraste determinista antes del estocástico (`python -m
simulacion_estocastica.campana` y `python -m simulacion_estocastica` para la
campaña base y la demo sintética):

```powershell
.\scripts\uv.ps1 run --locked python scripts/plantilla/dimensionar_plantilla.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/dimensionar_cobertura.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/catalogar_fases_atencion.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/contrastar_fases_atencion.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/contrastar_personal_estocastico.py
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /cargas/0
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /plantilla_entrada
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/resultados/contraste-personal-estocastico.json --pointer /diseno_s2
.\scripts\uv.ps1 run --locked pytest -m "not slow" tests/plantilla/test_dimensionar_plantilla.py -q
.\scripts\uv.ps1 run --locked pytest -m "not slow" tests/plantilla/test_dimensionar_cobertura.py tests/plantilla/test_personal.py tests/plantilla/test_personal_planta.py tests/plantilla/test_catalogar_fases_atencion.py -q
.\scripts\uv.ps1 run --locked pytest -m "not slow" tests/plantilla/test_motor_estocastico_personal.py tests/plantilla/test_contrastar_personal_estocastico.py -q
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py verificar
```

Al cambiar el modelo de plantilla o sus entradas efectivas, ejecutar las
regresiones largas del ámbito según la [guía de pruebas](../tests/README.md#cómo-ejecutar).
