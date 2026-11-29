# Dimensionado de la plantilla de la simulación

El cálculo distingue **carga de trabajo conocida**, **dotación simultánea
factible** y **plantilla total en nómina**. Las cotas de las tres familias
usan el catálogo de fases y las hipótesis de reserva documentadas. La atención
efectiva en controles y preparaciones, la carga humana del laboratorio, los
relevos, la fiabilidad y el transporte siguen pendientes para dimensionar la planta.
Los valores pendientes permanecen en `null`; no significan cero personas.

Para avanzar con el modelo existe además una **cobertura conservadora
ejecutable H-RES-01**: reserva personas durante todo el ciclo y la preparación,
incluidos los tramos automáticos. Se verifica abajo sobre las rutas reales del
modelo. No convierte esa presencia reservada en trabajo humano activo ni en
plantilla industrial adoptada.

El resultado estructurado es
`data/fabricacion/resultados/dimensionado-plantilla.json`, identificador del
[almacén canónico](almacen-datos.md). Este documento conserva el método, las
decisiones y el contrato de entrada; no abre otro plan de trabajo ni cambia la
memoria, las rutas o el parque de referencia.

## Dependencia del emplazamiento

Para ejecutar este dimensionado se conserva la apertura común de **5.640 h/año**
y el programa vigente. No se exige elegir antes una parcela, diseñar los muelles
ni completar los costes por pieza. La posición de las máquinas se necesita
cuando se calculan desplazamientos o se acredita atención compartida; la
geografía interviene al fijar calendario individual y disponibilidad de personal.
El cierre de estos bloques se trata dentro de sus entradas, sin convertirlos en
un encargo completo de emplazamiento.

El manual de [UNIDO, *Manual for the Preparation of Industrial Feasibility
Studies*](https://www.unido.org/sites/default/files/files/2021-02/manual_for_the_preparation_of_industrial_feasibility_studies.pdf)
describe un estudio iterativo, con relaciones entre localización, ingeniería y
recursos humanos. Distingue el esquema preliminar de la distribución detallada
previa a la implantación (capítulos V, VI y VIII; especialmente VI.D, p. 179).
El modelo [NIST, *Factory Design and Improvement*](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=918224)
trata la localización como una decisión difícil y costosa de cambiar y distingue
el diseño de líneas de su integración espacial y comprobación conjunta
(§3.3.1–3.3.2). En el marco europeo, la directriz
[VDI 5200 Blatt 1 (2011-02), *Factory planning – Planning procedures*](https://www.vdi.de/mitgliedschaft/vdi-richtlinien/details/vdi-5200-blatt-1-factory-planning-planning-procedures)
estructura la planificación de fábricas de producción discreta en siete fases
recorridas de forma **secuencial y parcialmente iterativa** (*sequenziell und
teilweise iterativ*): el desglose de tareas y métodos independientes de la
distancia puede avanzarse antes o en paralelo, mientras que la cobertura
compartida por turno (desplazamientos, manutención, mantenimiento, relevos,
validación de `SUP-08` y demanda operativa de aparcamiento) se cierra sobre el
layout elegido y realimenta el encaje si altera superficies o accesos. La
iteración del estudio no equivale a cambiar continuamente de terreno una vez
implantada la planta.

Como criterio de este encargo, se vuelve únicamente a una entrada que impida
calcular personal. La matriz origen–destino Manhattan interna (`52` pares en
`data/distribucion-planta/resultados/encaje-comercial.json`) y la simulación
determinista de manutención entre estaciones (`MotorManutencion`, `13` pares
totales en `I-45-COM` y `U-45-COM`) ya están disponibles y evaluadas en el
[contraste simétrico de manutención](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales);
quedan pendientes los servicios logísticos exteriores (muelles, almacenes y
residuos), los relevos de turno y su integración en la campaña estocástica. Esa
pendencia no impide publicar las cargas manuales de las operaciones. Una futura
elección definitiva de emplazamiento deberá acreditar sus propios requisitos;
este informe no la elige ni reduce su grado de cierre.

## Método y requisitos mínimos

El diagrama de actividad múltiple representa personas y máquinas en una escala
temporal común y permite distinguir trabajo y espera. Esa función se describe
en [IGNOU, *Work Design*, unidad 7, §7.7](https://egyankosh.ac.in/bitstream/123456789/7217/1/Unit-7.pdf).
La separación de trabajo secuencial y solapable con el ciclo automático aparece
en [Çankaya University, *Introduction to Time Study*, ejemplo 2.10](https://ie202.cankaya.edu.tr/uploads/files/Ch12-Intro%20Time%20Study.pdf).
Sus ejemplos y suplementos no se transfieren numéricamente a esta planta.

Se usará una ficha por operación con fases ordenadas: carga, mecanizado,
intervenciones intercaladas, descarga, control, preparación y desplazamiento
cuando existan. Cada fase necesita duración, base por pieza o lote, frecuencia,
persona y equipo requeridos, precedencias, posibilidad de solape y procedencia.
Se distinguirá expresamente **máquina parada**, **máquina automática con persona
libre** y **trabajo humano solapable**. Los términos «interno/externo» cambian de
significado entre algunas convenciones de estudio de tiempos y preparación;
no sustituyen estos atributos físicos.

El [NISTIR 6154, §4.2.11–4.2.12](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6154.pdf)
separa recursos, cantidades y tiempos de carga, proceso, preparación y descarga;
incluye operarios y transporte. Se adopta esa separación para el contrato, sin
adoptar su software ni afirmar que proporciona los tiempos de este caso.

| Requisito | Para qué hace falta | Estado de los datos |
| --- | --- | --- |
| Entradas, mezcla y apertura | Convertir segundos por entrada en carga anual | Disponibles para las tres familias |
| Tiempo humano separado del ciclo de equipo | Calcular carga de atención | Catálogo disponible; culata incluye reservas de estudio |
| Orden y frecuencia de las intervenciones | Comprobar colisiones y acoplamiento multimáquina | Cronogramas de estudio con hipótesis documentadas |
| Preparaciones por grupo y participación humana | No contar varios reglajes ni omitir personal | Ocupación registrada, parte humana pendiente |
| Desplazamientos, habilitaciones y reglas de reparto | Acreditar pools compartidos | No resueltos |
| Calendarios, descansos y relevos | Convertir carga en cobertura real por turno | Apertura conocida; organización pendiente |
| Fallos y reparación activa por especialidad | Dimensionar mantenedores y sus esperas | Sin parámetros de planta trazables |
| Viajes, unidades de carga y recorridos | Dimensionar medios y conductores | Matriz O–D Manhattan interna (`52` pares en `data/distribucion-planta/resultados/encaje-comercial.json`) y simulación determinista entre estaciones (`MotorManutencion`, `13` pares totales en `I-45-COM` / `U-45-COM`, [contraste simétrico](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)); pendientes servicios logísticos exteriores (muelles, almacenes, residuos), relevos de turno e integración estocástica |

No hace falta un cronometraje físico para formular una hipótesis de diseño del
caso académico, pero debe existir una hipótesis explícita y justificable por
tarea. Un porcentaje general no crea el reparto temporal que falta. No se han
inventado tiempos para completar una cifra total.

### Carga, suplementos y dotación

Para un bloque con entradas anuales `N`, trabajo humano conocido `t` en
segundos por entrada, apertura `H` y fracción manual utilizable `f`:

`L = N × t / 3.600` horas anuales;
`n_carga = techo(L / (H × f))`.

Es una condición necesaria de carga de un grupo idealmente repartible, no una
asignación factible. No acredita que las personas estén libres cuando las
máquinas las solicitan. Las cotas de operaciones solo se agregan antes del techo
si compartir personal es admisible. Si cada puesto exige un grupo dedicado,
sus techos se calculan por separado. No se adopta polivalencia entre familias.

Las **303.461 entradas por familia** incorporan `η = 0,9906` y la reserva
binomial del programa de 300.000 buenas
([rendimiento de fabricación](rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas)):
todas reciben la ruta completa y no se vuelve a dividir por rendimiento. La
disponibilidad de máquina `A = 0,85` no entra en el denominador humano ni
permite inferir plantilla de mantenimiento. La fracción manual `f = 0,85`,
preexistente en tapa, tiene distinto significado y se aplica una sola vez
(`f = 1` muestra la carga sin ese descuento; en cigüeñal y culata `f = 0,85` es
solo sensibilidad, sin adoptarse). No se añaden otros suplementos de fatiga,
absentismo o velocidad; al modelar descansos o eventos de calendario habrá que
conciliar qué cubre `f` para no descontar lo mismo dos veces.

## Cálculos ejecutados y suficiencia por familia

Las entradas canónicas consultadas por puntero son:

- `balance-tapa.json#/operaciones_finales_hipotesis`,
  `#/comparativa_escenarios_TAP_01`, `#/escenarios/0`,
  `#/horas_nominales_base` y `#/fraccion_tiempo_manual_utilizable_hipotesis`.
- `ruta-tiempos-ciguenal.json#/programa`, `#/operaciones` y
  `#/resumen_pieza/trabajo_operario_directo_s_pieza`.
- `tiempos-ruta-estudio.json#/operaciones` para verificar la ausencia de un
  campo de atención humana. Los tres registros pertenecen al ámbito fabricación;
  sus resultados están en `data/fabricacion/resultados/`, salvo la ruta de culata
  en `data/fabricacion/`. La salida conserva las huellas SHA-256.

| Bloque | Manual conocido, s/entrada | Carga, h/año | Equivalentes con f = 1 → techo | Equivalentes con f = 0,85 → techo |
| --- | ---: | ---: | ---: | ---: |
| Tapa, E1 (activo validado ATC en `balance-tapa`, `dedicado_86` y `U-45-COM`) | 580,994602 | 48.974,779 | 8,6835 → 9 | 10,2158 → 11 |
| Tapa, E0 (antecedente preliminar sin ATC) | 760,994602 | 64.147,829 | 11,3737 → 12 | 13,3809 → 14 |
| Cigüeñal, ruta vigente de estudio | 434,000000 | 36.583,909 | 6,4865 → 7 | 7,6312 → 8, solo sensibilidad |
| Culata, reserva de ciclo de estudio | 2.170,000000 | 182.919,547 | 32,4325 → 33 | 38,1559 → 39, solo sensibilidad |

Los valores enteros son **cotas parciales por carga**, no dotaciones adoptadas
por turno. No se suman para publicar una plantilla de planta.

**Tapa.** `E1` suma `90 + 144 + 191,9946015524 + 20 + 135 s/entrada`
de recepción, centro, desbarbado, lavado y control y es la entrada activa
en `balance-tapa.json` (`dimensionado-plantilla.json`) y en el contraste
estocástico `dedicado_86` (**`U-45-COM`**, `5` centros `TAP-01 E1`). Se usa la
precisión del desglose de desbarbado, no su resumen redondeado a 191,995. **`E0`
(`324 s` manuales) permanece como antecedente cuantificado**; al retirar
`0,85` de disponibilidad de máquina (VDI 3423 / DES) y aprobar **`U-45-COM`**
(`45 CUL-01`, `5 TAP-01 E1`, `1 OP-20`), el punto de partida de puestos directos
en grupos dedicados queda en **`86` puestos (`dedicado_86`) y `72` en
polivalencia intrafamilia** ([contraste simétrico en `I-45` y `U-45`](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)). Los
20 s de lavado ya son por pieza; no se dividen otra vez por la cesta de cuatro.
La preparación de campaña registra `600/1.200/300/600/600 s` por 1.000 piezas,
pero no distingue su parte humana: queda fuera de esta carga conocida.

Los campos históricos de tapa `5`, `6`, `4` y `14` tienen numeradores o
denominadores diferentes: centro de 324 s sin descuento, centro con `f = 0,85`,
subtotal anterior de 180 s con ese factor y ruta completa con ese factor.
No se suman ni se tratan como cuatro propuestas de dotación. Los seis
equivalentes de centro no acreditan una asignación a ocho centros.

**Cigüeñal.** Las catorce filas concilian 434 s de trabajo humano por
entrada. `operario_s` ya se expresa por pieza. En OP-80 los 15 s corresponden a
la hipótesis de atención durante los 540 s de carga y descarga por cesta de 36.
El supuesto previo de 10 s por pieza queda como sensibilidad, con 429 s por
entrada y los mismos techos por carga. Los 30 s de control de brida ya están en
OP-140. OP-95 es condicional y no se incorpora sin frecuencia ni trabajo humano
definidos. Preparaciones y atención intercalada siguen pendientes.

**Culata.** El [catálogo de fases](rutas-fabricacion.md#catálogo-de-fases-de-atención)
imputa **2.170 s-persona por entrada** de reserva de ciclo. De ellos, 360 s
proceden de partidas registradas, 310 s de hipótesis de reparto e imputación y 1.500 s de
reservar íntegramente los controles cuya atención efectiva se desconoce. Los
reglajes añaden **300 s-persona por entrada** como reserva amortizada separada.
En conjunto son 2.470 s-persona por entrada y 208.207,964 h-persona/año. El
techo por carga pasa de 33 a 37 equivalentes al incluir las preparaciones con
`f = 1`, y de 39 a 44 en la sensibilidad con `f = 0,85`.

### Atención en centros compartidos y dedicados de CUL-01

Las dos [configuraciones de máquinas](distribucion-planta.md#comparación-de-centros-compartidos-y-dedicados-en-cul-01)
conservan 270 s de manipulación por entrada, 720 s de reserva íntegra
de controles y 150 s de reserva íntegra de reglajes. Se presupone que
la persona queda disponible durante los otros 1.544,874 s de ciclo CNC.
La parte humana efectiva de los controles y reglajes sigue pendiente.

| Amarre | Manipulación, s-persona/entrada | Control reservado | Reglaje reservado | Cota por carga con f = 1 | Sensibilidad con f = 0,85 |
| --- | ---: | ---: | ---: | ---: | ---: |
| CUL-BRUTO | 90 | 90 | 45 | 4 | 4 |
| CUL-A | 90 | 270 | 45 | 7 | 8 |
| CUL-CIERRES | 90 | 360 | 60 | 8 | 9 |
| Grupos de personas independientes | 270 | 720 | 150 | 19 | 21 |
| Grupo común de personas | 270 | 720 | 150 | 18 | 21 |

La reserva suma 96.095,983 h-persona/año para 303.461 entradas. Las
cotas usan 5.640 h/año y el factor manual `f`, sin aplicar la
disponibilidad de máquina al tiempo humano. Con centros dedicados se
puede seguir estudiando un grupo común de personas habilitadas en los
tres amarres.

Se contrastó la atención con el mismo catálogo, intervalo de 56,871888 s
y ventana de 540 entradas por familia del [modelo determinista](#contraste-con-las-fases-del-catálogo).
Para la configuración dedicada se asignó cada paso de `centro_culata` a
un recurso independiente conservando sus operaciones y preparaciones.
Se midió el pico con cobertura suficiente y se repitió cada caso con ese
pico para comprobar que reproduce los intervalos sin espera de personal.

| Centros CUL-01 | Pico de personas con grupo común | Pico con grupos separados | Culatas terminadas al entrar la última pieza |
| --- | ---: | ---: | ---: |
| 48 compartidos en el modelo agregado | 26 | — | 464 |
| 49 dedicados (9 + 20 + 20) | 26 | 32 (7 + 12 + 13) | 463 |
| 50 dedicados (9 + 21 + 20) | 26 | 33 (7 + 12 + 14) | 464 |
| 47 dedicados (8 + 20 + 19), sensibilidad con reglaje cada 200 entradas | 24 | — | 465 |

Todos los casos completan las 540 culatas al vaciar la ventana. Las
cifras son reservas simultáneas para reproducir esas secuencias, con
desplazamiento nulo, sin averías y con las preparaciones contadas por
grupo. Los primeros tres conservan el reglaje cada 20 entradas.
La dotación industrial depende de los recorridos, los relevos
y la atención efectiva que se defina para cada intervención.

El [traspaso en cuna entre amarres](distribucion-planta.md#traspasos-entre-amarres-de-cul-01)
añade una reserva separada de conductor y medio. Los picos de la tabla
cubren las operaciones con desplazamiento nulo. Para estudiar una
cobertura compartida hay que conciliar los intervalos de CNC y de
manutención en el mismo reloj.

## Roles y plantilla formal de entrada

La salida `/plantilla_entrada` de `dimensionado-plantilla.json` fija **`lista_para_simular = true`** en alcance operativo por turno (`36` campos operativos completos a partir de `cobertura-turno-u45.json` y `metodo-humano-sup03.json`). Los **`3` campos de nómina anual** (`personas`, `jornada_anual_individual_h` y `ausencia_no_incluida_en_jornada`) permanecen en `null`, aplazados a la fase de selección de emplazamiento y convenio aplicable.

### Cobertura real por turno sobre `U-45` comercial

El [simulador DES de turno real](../scripts/simular_cobertura_turno_u45.py) (`data/fabricacion/resultados/cobertura-turno-u45.json`) extiende la ventana de `540` entradas/familia sobre la geometría vigente de `U-45` comercial (`193,0 × 125,2 m`), incorporando desplazamientos peatonales reales (`1,2 m/s`, distancias Manhattan entre bloques), pausas reglamentarias escalonadas (`20 min` en `8` oleadas por turno de `8 h`) y solape de relevo de `10 min` en puesto (calibrado en `44.059,85 s` y `0,0 s` de espera sin pausas ni desplazamientos):

| Perfil directo simulado en `U-45` | Directos/turno | Caudal `CUL` / `TAP` / `CIG` (pz/h, obj. `53,805`) | Espera media (s/pz) | Desplazamiento (h-persona) | Total con `23` indirectos |
| --- | ---: | --- | ---: | ---: | ---: |
| `polivalente_72_turno_real` (sin correturnos) | `72` | `49,67` / `55,30` / `58,40` (incumple `CUL`) | `209,5` | `50,86` | `95` |
| **`polivalente_78_con_relevo_pausas` (adoptado)** | **`78`** | **`54,20` / `55,31` / `58,38` (cumple 3 familias)** | **`100,7`** | **`32,05`** | **`101` (`<= 108` `SUP-08`)** |
| `dedicado_86_turno_real` | `86` | `53,33` / `53,19` / `56,73` | `70,0` | `14,64` | `109` |
| `dedicado_91_con_relevo_pausas` (sensibilidad) | `91` | `53,56` / `53,18` / `56,65` | `46,1` | `12,40` | `114` (`+6` sobre `108`) |

- **Producción directa adoptada (`78` personas/turno):** `8` en recepción común `REC-AL` (repartidos `4` a culata y `4` a tapa en el contrato por familia), `40` en `CUL`, `13` en `TAP` y `17` en `CIG`. Con polivalencia intrafamilia y `+6` correturnos de pausa/desplazamiento, las tres familias superan el caudal objetivo (`53,805 pz/h`).
- **Intralogística conciliada (`16` conductores/turno en base; `15` en mínima):** los `13` pares de línea (`3` Al + `3` Fe + `1` térmico + `6` `CUL-01`) cubren el flujo productivo interno. De los `4` indirectos preliminares de muelles/intralogística de `SUP-08`, se consolidan **`3` conductores dedicados** (`2` muelles/`ALM-MP`/`ALM-PT` + `1` retirada segregada de residuos Al/Fe y consumibles) y la cuarta plaza se absorbe con la capacidad libre del conductor térmico de línea (`6,33 %` de uso en `OP-80`), evitando la suma bruta `13 + 4 = 17`.
- **Mantenimiento (`3` mantenedores/turno):** `1` mecánico/hidráulico + `1` eléctrico/CNC-PLC + `1` polivalente preventivo/correctivo sobre las `79` máquinas electromecánicas (recorrido medio `118,94 m` desde `SUP-01`, `198,2 s` ida y vuelta). En simulación DES anual (`5.640 h`), la utilización total (correctivo + preventivo) es **`38,0 %`** en `A996_base` (`0,09 min` espera) y **`76,34 %`** en `A980_ZF` (`6,11 min` espera).
- **Calidad (`2` personas/turno) y utillaje/coordinación (`2` personas/turno):** `1` técnico de laboratorio `SUP-03` (`58,4 %` de uso en 3 turnos) + `1` verificador de calidad en planta; `1` técnico de utillaje/preajuste `SUP-04` + `1` coordinador de turno.

| Función de flujo | Frontera y regla | Dotación simultánea por turno |
| --- | --- | ---: |
| Producción de culata (`produccion_culata`) | `40` polivalentes `CUL` + `4` de `REC-AL` | **`44`** |
| Producción de tapa (`produccion_tapa`) | `13` polivalentes `TAP` + `4` de `REC-AL` | **`17`** |
| Producción de cigüeñal (`produccion_ciguenal`) | `17` polivalentes `CIG` (`OP-10`..`OP-140`) | **`17`** |
| Metrología y calidad (`metrologia_compartida`) | `1` laboratorio `SUP-03` + `1` verificador planta | **`2`** |
| Mantenimiento (`mantenedores`) | `1` mecánico + `1` eléctrico/CNC + `1` polivalente | **`3`** |
| Manutención (`manutencion`) | `13` línea `U-45` + `3` muelles/almacén/residuos (conciliado) | **`16`** |
| Utillaje `SUP-04` y coordinación de turno | `1` preajuste herramientas + `1` jefe/coordinador de turno | **`2`** |
| **Total taller por turno (perfil operativo)** | **`78` directos + `23` indirectos (`+7` de holgura en `SUP-08`)** | **`101`** |

La recepción común culata–tapa es una agrupación de recurso del parque,
no prueba de que una persona pueda compartir todas las tareas. TAP-R ya está
en la carga de tapa y no se suma como otro bloque; OP-10 permanece separado.
Las `1.517,3 h/año` de auditoría de tapa son carga de procesos de laboratorio,
no horas humanas acreditadas. CUL-04 y OP-140 ya incorporan controles; el
laboratorio solo añadirá intervención que no esté contada en ellos.

Ingeniería, administración, dirección, recepción de visitas, limpieza y
servicios generales quedan fuera de los eventos de mecanizado. Su dimensionado
organizativo y espacial se conserva como necesidad distinta en la
[distribución en planta](distribucion-planta.md); no se les asigna personal en
este informe.

### Mantenedores y manutención

El [motor actual](../scripts/simulacion_estocastica/motor.py) admite colas de
mantenimiento y de medios. Sus valores por defecto son configuraciones de
código, no resultados: `mantenedores = 1` no dimensiona el taller y
`medios = None` significa capacidad no limitada, no cero vehículos.

Para mantenimiento hacen falta fallos por equipo y exposición temporal,
reparación activa frente a espera, especialidades, prioridad, prevención y
cobertura. `LeyFallo` usa reloj, no horas operativas; no se renombra su media
como MTBF operativo. Se compararán enteros de mantenedores con demanda y
recuperación del flujo y espera de reparación; todavía no hay umbrales de
aceptación adoptados. [NIST Simantha](https://www.nist.gov/services-resources/software/simantha-simulation-manufacturing)
proporciona un precedente de simulación con mantenedor y políticas alternativas,
no parámetros de fiabilidad transferibles a esta planta.

Para manutención hacen falta demandas origen–destino, piezas por viaje,
carga/descarga, trayectos cargados y vacíos, velocidades, disponibilidad y
conductor. La cota de carga de un medio será `viajes × tiempo de servicio /
tiempo disponible`, seguida de comprobación de colas y bloqueo. El
[contraste de manutención comercial](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)
aplica este cálculo a misiones por carga y ensaya pares medio–conductor
con capacidad de espera finita desde recepción hasta control final.
La dotación de estudio usa cobertura continua durante la ventana. La
equivalencia en nómina requiere turnos y relevos, y queda pendiente integrar
la carga de los servicios logísticos fuera de esa frontera.

## Equivalencia en nómina

Para cobertura uniforme de `n` personas simultáneas durante `H` horas abiertas,
jornada individual `J` y ausencias adicionales `a` no incluidas en ella:

`P_equivalente = n × H / (J × (1 − a))`;
`P_entero = techo(P_equivalente)`.

Si varía la dotación entre turnos, el numerador será la suma de personas por
horas de cada turno. Las 5.640 h ya contienen los tres turnos: no se multiplica
otra vez por tres. La fracción manual `f` no sustituye a la jornada individual.
No se descuentan dos veces descansos o ausencias ya incorporados. El techo
anual no demuestra por sí solo que exista un cuadrante de relevos factible.

El cálculo recupera evidencia ya registrada, sin actualizar ni certificar su
vigencia legal: `comparacion-criterios.json#/parcelas/0/evidencia_criterios/13/medida`
recoge 1.752 h para Teruel en `data/emplazamiento/`. Para la apertura
común da **3,2192 equivalentes anuales por puesto
simultáneo**, sin ausencias adicionales. Es una conversión condicionada, no
selección de provincia ni nómina cerrada. No se redondea cada puesto antes de
sumar una cobertura agrupable. La nómina total sigue ND porque la dotación
simultánea y la jornada aplicable al caso no están cerradas.

## Integración especificada y ensayo controlado

La salida `/integracion_motor_productivo` conserva el contrato completo de
extensión. Las fases ordenadas, los grupos de personal por recurso y la
interrupción por avería (`preempt-resume`) están integrados tanto en el modo
determinista ([`MotorPersonal`](../scripts/simulacion_estocastica/personal_planta.py))
como en el motor estocástico
([`MotorEstocastico`](../scripts/simulacion_estocastica/motor.py) y
[campana.py](../scripts/simulacion_estocastica/campana.py)). Quedan fuera los
relevos individuales y calendarios de turno, los desplazamientos físicos entre
puestos y la cola del laboratorio compartido. El contrato completo fija estas
reglas para el modelo y sus ampliaciones:

1. Descomponer cada suboperación en fases ordenadas con duración, base pieza o
   lote, frecuencia, recursos retenidos y fuente o hipótesis identificada.
   Conciliar las fases con el ciclo y las preparaciones por grupo, sin sumar
   de nuevo la atención que ya forma parte de `proceso_s`.
2. Adquirir persona habilitada y equipo cuando la fase lo requiera. Registrar
   aparte la espera por persona e indicar si retiene máquina. Liberar a la
   persona durante el tramo automático. Para tapa, usar el orden de fases y
   asignar los 324 s de atención a los tramos correspondientes.
3. Definir calendarios, relevos, asignaciones, prioridad y desempate, bloqueo,
   interrupción por avería y liberación de recursos. Impedir solapes de fases
   asignadas a una persona e invalidar los eventos afectados por un fallo.
4. Publicar trabajo humano activo, espera de atención, cola, retención de
   máquina, caudal y WIP. Conservar la referencia con personal ilimitado y
   rechazar el modo de personal limitado si faltan entradas.

Como comprobación ejecutada del mecanismo se usa un **ensayo sintético
separado**: 24 piezas, 20 s manuales seguidos de 10 s automáticos por pieza,
dos máquinas con 12 piezas cada una, solicitudes FCFS y empate por índice.
La máquina espera a su operario; este se libera durante el automático.

| Caso | Fin del vaciado, s | Trabajo humano total, s | Espera acumulada de máquina por persona, s |
| --- | ---: | ---: | ---: |
| 2 máquinas, 1 operario | 490 | 480 | 240 |
| 2 máquinas, 2 operarios | 360 | 480 | 0 |
| 2 máquinas, 3 operarios | 360 | 480 | 0 |
| 3 máquinas, 1 operario, 8 piezas por máquina | 490 | 480 | 690 |

El último caso conserva las mismas 24 piezas. Con una persona, añadir máquina
no reduce el fin; añadir una segunda persona sí. Desde dos personas, una
tercera no mejora el resultado. Se comprueban conservación, precedencias y
ausencia de solapes de persona y máquina. Esto verifica contención y liberación
en el prototipo; **no valida el motor productivo ni dimensiona personal de las
tres familias**. Su ventana propia tampoco reemplaza las 540 entradas de la
campaña estocástica de referencia.

Para aislar el efecto de la dotación, las comparaciones mantienen entradas,
parque, calendario, buffers y reglas comunes. Ante una espera, se comprueba
su efecto en caudal o vaciado y se compara la respuesta a añadir una persona
o una máquina. El ensayo sintético solo verifica el mecanismo de contención.

## Cobertura conservadora ejecutada sobre las rutas

El resultado `data/fabricacion/resultados/cobertura-plantilla.json` conserva
una configuración ejecutable sin inventar el desglose humano pendiente.
**H-RES-01 reserva una persona durante todo el ciclo de cada puesto y toda
preparación.** Es una decisión de cobertura para este escenario, no una
medición ni una recomendación de contratación. La persona queda reservada
incluso en automático; no se acredita atención compartida entre puestos.
Se supone que cada intervención modelada puede hacerla una sola persona.

El [motor con personal](../scripts/simulacion_estocastica/personal_planta.py)
conserva las rutas, el parque, el orden de amarres, las cestas de cuatro tapas
y 36 cigüeñales, y los contadores de preparación por grupo de planta. No suma
atención sobre el ciclo. Retiene la máquina si falta persona y registra esa
espera aparte. Cuando se suministran fases descompuestas válidas, el tramo
automático libera a la persona; la suma debe conciliar con el ciclo original.
Una configuración incompleta se rechaza. Por defecto cada recurso usa un grupo
dedicado. El contraste admite agrupar recursos con una asignación explícita de
habilitaciones para evaluar la polivalencia idealizada.

La cobertura continua bajo **`H-RES-01`** reserva los **`116` puestos instalados** en `U-45-COM` (concurrencia determinista máxima de **`112` puestos simultáneos en `R0`** —`41` activos simultáneos en `centro_culata` frente a `45` instalados como reserva VDI 3423— registrada en `data/fabricacion/resultados/cobertura-plantilla.json`) y reproduce la
ventana de **540 entradas por familia**, con **540 terminadas de cada una**,
sin WIP al acabar, **44.059,850034 s de vaciado** (reloj nominal `66,908104 s/entrada`) y **cero espera de atención**.
Las preparaciones y los ciclos concilian con el determinista original; las
trazas conservan tiempos y unidades, salvo redondeo flotante. En `R0` sin
averías el pico concurrente suma `7` personas en recepción común, `63` activos
en culata (`67` instalados con `45 CUL-01`), `13` en tapa y `29` en cigüeñal. No
se suman a estas reservas las cargas manuales calculadas en los apartados anteriores.

Ese pico es el mínimo para reproducir **esos intervalos reservados sin
demora**, con pools dedicados y H-RES-01. No es el mínimo que conserva el caudal,
el mínimo de trabajo manual ni una plantilla económica: incluye presencia
durante operaciones automáticas. Tampoco acredita cobertura anual ni tareas
ausentes de las rutas. El objetivo de este caso es proporcionar una entrada
ejecutable y una referencia conservadora para posteriores alternativas.

La cobertura se expresa en tiempo abierto neto, con presencia continua. No se
aplican otra vez disponibilidad, calidad ni `f = 0,85`. Para trasladarla a
turnos reales habría que garantizar relevos y pausas sin romper esa cobertura.
La jornada individual y el cuadrante siguen sin adoptarse; **`116` (`112`
concurrentes `R0`) no es nómina**. La huella del bloque social `SUP-08`
(`96` directos de diseño base + `12` indirectos) mantiene `+10` puestos de holgura
frente al perfil `dedicado_86` sin redibujo arquitectónico, y el aparcamiento
cribado (`278–334` plazas) cubre `H-RES-01` (`318` plazas con `116 + 12`).

### Contraste con las fases del catálogo

El [contraste determinista](../scripts/contrastar_fases_atencion.py) publica
`data/fabricacion/resultados/contraste-fases-atencion.json`. Usa **`TAP-01 E1`**,
540 entradas por familia, el parque vigente **`U-45-COM` (`116` puestos)** y el
intervalo nominal de **`66,908104 s`**.
El adaptador aplica el residuo de redondeo de TAP-01 al último tramo
automático en el reloj del motor. El catálogo conserva su precisión original.

| Escenario | Puestos | Reserva total, h-persona | Espera total por petición, s |
| --- | ---: | ---: | ---: |
| H-RES-01 | 116 | 946,500 | 0 |
| Fases con grupos dedicados (`dedicado_86`) | 86 | 527,499 | 0 |
| Fases, una persona menos en el centro de culata | 85 | 527,499 | 556,198 |
| Fases con polivalencia dentro de cada familia (`polivalente_72`) | 72 | 527,499 | 0 |

Los cuatro casos completan las 540 piezas de cada familia y vacían a los
`44.059,850 s`. Al entrar la última pieza han terminado `477` culatas, `523` tapas
y `413` cigüeñales. Con `85` puestos se demoran `125` peticiones de personal. Los
`86` puestos se obtienen calculando el pico por recurso y
repitiendo la simulación con esa asignación. Los cinco grupos que bajan respecto
al parque son el centro de culata (`45` a `21`), la lavadora de culata (`4` a `2`),
el centro de tapa (`5` a `4`), el turn-mill de amarre continuo (`4` a `2`) y el
horno de revenido (`3` a `2`). La sensibilidad de
`72` conserva un grupo de recepción común de `7`, con otros `37`, `12` y `16`
para culata, tapa y cigüeñal. La reducción adicional libera contención combinada
dentro de cada familia bajo desplazamiento nulo e igual habilitación. Las cifras
corresponden a esta ventana y sus hipótesis.

La cota por carga al takt es el techo del trabajo por entrada dividido por el
intervalo nominal de la ventana (**`66,908104 s`**, sin descuento `0,85` de máquina). La
cota anual usa 5.640 h de apertura sin aplicar disponibilidad de máquina. Para
`OP-10`, `OP-120` y `OP-140` la cota al takt resulta `5`, `2` y `1` personas sobre el ciclo y los picos dedicados observados en DES son
`3`, `3` y `2`. Cada fase solicita una persona. Los picos superiores a la cota
surgen de peticiones coincidentes de piezas distintas.

La espera de personal se publica por petición y por pieza. En una cesta,
una petición puede afectar a todas las piezas. Para conciliar la estancia,
el contraste separa la espera de personal del agregado `sobre_recurso`.
La cola fuera del recurso conserva su métrica y la formación de cesta se
identifica dentro de esa espera. La integración estocástica ya implementada
conserva estas identidades e invalida los eventos afectados por averías;
siguen pendientes los relevos individuales, los desplazamientos físicos,
la ocupación y atención efectiva del laboratorio compartido y la retención
por calidad.

### Contraste estocástico de perfiles candidatos

El [motor estocástico](../scripts/simulacion_estocastica/motor.py),
[`ejecutar`](../scripts/simulacion_estocastica/experimentos.py) y
[`correr_perfiles`](../scripts/simulacion_estocastica/campana.py) integran
las fases de atención y los grupos de personal junto con la variabilidad de
ciclo y las averías. El modo sin personal (`dotacion = None`) y la campaña de
referencia [`correr()`](../scripts/simulacion_estocastica/campana.py) permanecen
intactos. El [productor](../scripts/contrastar_personal_estocastico.py) publica
el resultado verificado en
`data/fabricacion/resultados/contraste-personal-estocastico.json` dentro del
[almacén canónico](almacen-datos.md).

Se adoptan tres decisiones de modelado para este contraste:

1. **Variabilidad sobre fases (`cv_proceso > 0`):** cada suboperación muestrea
   un único factor aleatorio (`proceso_unitario / sub.proceso_s`) y escala por
   igual todas sus fases. Se conserva la lognormal del ciclo, el orden de
   semillas frente al modo sin personal y la equivalencia exacta
   `H-RES-01 == ilimitado`.
2. **Reanudación manual tras avería (`preempt-resume`):** un fallo en máquina
   ocupada invalida el evento pendiente mediante `unidad.token`, libera de
   inmediato al operario retenido o cancela su petición en cola, retiene la
   pieza en estado averiado y solicita operario FCFS solo por el tiempo manual
   restante tras la reparación. Se cierra la identidad de estancia por pieza
   en cuatro términos separados:
   `estancia = sobre_recurso + espera_personal + averia + espera_fuera_de_recurso`.
3. **Regla secuencial de réplicas en `S2`:** a partir de un piloto de `8`
   réplicas en `S2`, se añaden réplicas por tramos (`flujos_rango`) hasta que
   las `12` combinaciones `(perfil, familia)` cumplen semiamplitud IC95
   marginal `<= 5 %` de la media o se alcanza `MAX_REPLICAS = 128`. `S1`
   reutiliza ese tamaño común con semilla compartida por índice de réplica.
   Los IC95 publicados son marginales (sin ajuste simultáneo ni por parada
   opcional).

El cierre en `S2` se alcanza en **13 réplicas comunes**. El cuello de precisión
es `ilimitado` / `H-RES-01` en cigüeñal (`CIG`): media `10.365,720 s` y
semiamplitud `485,170 s` (`4,68 %` de la media, frente al `5 %` objetivo).

Los resultados clave de los cuatro perfiles sobre la ventana de `540` entradas
por familia (`TAP-01 E1`, `U-45-COM` de `116` puestos al takt nominal
`66,908 s/entrada`, semilla `20261116`) —con *makespan*, espera media
por petición (demoras) y espera `CUL / TAP / CIG` en `s/pza`— se resumen abajo:

| Perfil (`puestos`) | `R0` (`1` rép.) | `S1` (`cv = 0,10`, `12` rép.) | `S2` (`cv = 0,30`, `12` rép.) | `S3` (fallo `CUL`, `1` rép.) |
| --- | --- | --- | --- | --- |
| `ilimitado` (`—`) | `44.059,850 s`; espera `0` (`0 / 0 / 0`); res. `—` | `44.135,565 s`; espera `0` (`0 / 0 / 0`) | `44.834,286 s`; espera `0` (`0 / 0 / 0`); `CIG` IC95 `9.332,613 ± 388,399 s` (`4,16 %`) | `44.059,850 s`; espera `0` (`0 / 0 / 0`) |
| `H-RES-01` (`116`) | `44.059,850 s` (`== ilimitado`); espera `0` | `44.135,565 s` (`== ilimitado`); espera `0` | `44.834,286 s` (`== ilimitado`); espera `0`; mismo IC95 `CIG` (`4,16 %`) | `44.059,850 s` (`== ilimitado`); espera `0` |
| `dedicado_86` (`86`) | `44.059,850 s`; espera `0` | `44.379,735 s` (`+244,170 s`); espera `9.877,331 s` (`893,3` dem.; `17,869 / 0,282 / 0,140 s/pza`) | `45.126,239 s` (`+291,954 s`, IC95 `[-548,543, +1.132,450]`); espera `16.381,940 s` (`1.314,4` dem.; `28,863 / 1,084 / 1,910 s/pza`) | `44.059,850 s`; espera `0` (`0` dem.) |
| `polivalente_72` (`72`) | `44.059,850 s`; espera `0` | `44.025,675 s` (`-109,890 s`); espera `7.241,317 s` (`1.192,5` dem.; `13,401 / 0,011 / 0,000 s/pza`) | `45.076,159 s` (`+241,874 s`, IC95 `[-573,450, +1.057,197]`); espera `10.423,616 s` (`1.500,3` dem.; `19,288 / 0,014 / 0,001 s/pza`); cuello IC95 `CIG` (`4,24 %`) | `44.059,850 s`; espera `31,282 s` (`20` dem.; `0,058 / 0 / 0 s/pza`) |

En `ilimitado`, el campo JSON de reserva humana guarda `0,0` por homogeneidad
numérica porque no se activa el modelo de fases; en la tabla se indica «—»
para no confundirlo con trabajo humano nulo. El desglose completo por perfil,
escenario, familia y réplica se consulta en
`data/fabricacion/resultados/contraste-personal-estocastico.json#/perfiles`
mediante `scripts/buscar_contexto.py --leer` (concretando `--pointer` por
perfil o escenario, p. ej. `/perfiles/dedicado_86/escenarios/S2`).

Hallazgos verificados y alcance estadístico del contraste:

- **Equivalencia de `R0` y `H-RES-01`:** en `R0`, los cuatro perfiles repiten
  exactamente el determinista (`44.059,850 s` y cero espera de personal).
  `H-RES-01` (`116` puestos) coincide con `ilimitado` en los cuatro escenarios
  (`R0`, `S1`, `S2` y `S3`) con cero espera de personal en todas las réplicas.
- **Contención bajo variabilidad (`S1` y `S2`):** `dedicado_86` acumula
  `9.877,331 s` de espera media por petición en `S1` (`893,3` demoras) y
  `16.381,940 s` en `S2` (`1.314,4` demoras), concentradas en culata
  (`17,869` y `28,863 s/pza` con `21` operarios para `45` CNC) y más moderadas
  en tapa (`0,282` / `1,084 s/pza`) y cigüeñal (`0,140` / `1,910 s/pza`). En
  `S2`, sus intervalos IC95 de *makespan* frente a `ilimitado` incluyen el cero
  (`+291,954 s`, IC95 `[-548,543, +1.132,450]`) tras absorber las colas dentro de
  las bandas operativas. Con `polivalente_72` (desplazamiento nulo e igual
  habilitación dentro de cada familia), la espera media baja a `7.241,317 s` en
  `S1` y `10.423,616 s` en `S2`, prácticamente anulada en tapa (`0,011` y
  `0,014 s/pza`) y cigüeñal (`0,000` y `0,001 s/pza`), concentrándose en los `37`
  operarios de culata (`13,401` y `19,288 s/pza`), y su *makespan* también cruza
  el cero respecto a `ilimitado` (`+241,874 s`, IC95 `[-573,450, +1.057,197]`).
- **Alcance del emparejamiento por semilla:** las réplicas comparten semilla
  por índice sobre el flujo global `rng_ciclos` del motor, sin sincronización
  por operación o familia. En `H-RES-01` el orden de eventos coincide con
  `ilimitado`, pero en `dedicado_86` y `polivalente_72` la primera demora de
  personal desincroniza las extracciones posteriores incluso en familias con
  espera despreciable. Por ello, las diferencias emparejadas deben leerse junto
  con `espera_personal_*` y no como diferencias con reducción óptima de varianza.
- **Respuesta al fallo explícito `S3`:** los cuatro perfiles terminan las 540
  piezas por familia en `44.059,850 s`, con `2.684,874 s` de reparación en
  `centro_culata`, absorción idéntica de `CUL` en `ilimitado`, `H-RES-01` y
  `dedicado_86` (`9.500,809 s`, retorno de ritmo a `7.200,279 s`, déficit `0`),
  donde **`dedicado_86` absorbe la parada sin ninguna espera de personal
  (`0,0 s`)** y `polivalente_72` acumula `31,282 s` (`20` demoras,
  `+0,092 s/pza` en estancia media de culata y absorción desplazada a
  `13.382,944 s`).

Este contraste compara perfiles bajo hipótesis de sensibilidad (`cv = 0,10`,
`0,30` y fallo explícito `S3`); **no elige una plantilla industrial ni cierra
la nómina**, ni modela desplazamientos en polivalencia, relevos de turno ni
laboratorio compartido.

#### Contraste continuo de 18.000 entradas por familia en `U-45-COM`

Tras verificar la campaña larga sin contención de personal, el mismo protocolo
continuo de **18.000 entradas por familia** (`54.000` piezas, `U-45-COM` con
`CUL-01` dedicado `8+19+18` y `TAP-01 E1`, `3` mantenedores y `LeyFallo` operativa)
se aplica a los perfiles de cobertura continua en
`data/fabricacion/resultados/contraste-personal-estocastico-largo.json`
(`12` réplicas por escenario estocástico con piloto de `8` y semilla `20261116`,
`R0_nominal`, `A996_base` y `A980_ZF`):

| Escenario (`U-45-COM`, `[9k,18k)`) | Perfil (`puestos`) | Carga operarios | Espera personal `[9k,18k)` (s) / demoras | Caudal `CUL/TAP/CIG` (pz/h) | $\Delta$ estancia `CUL` vs `ilimitado` (s) | Eventos máx. / tiempo répl. |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `R0_nominal` (`1` répl.) | `ilimitado` (`—`) | `—` | `0,0` / `0` | `53,805 / 53,805 / 53,805` | `0,0` | `455.100` / `18,14 s` |
| `R0_nominal` (`1` répl.) | `H-RES-01` (`116`) | `81,14 %` | `0,0` / `0` | `53,805 / 53,805 / 53,805` | `0,0` | `497.850` / `37,70 s` |
| `R0_nominal` (`1` répl.) | `dedicado_86` (`86`) | `60,90 %` | `0,0` / `0` | `53,805 / 53,805 / 53,805` | `0,0` | `2.249.350` / `80,25 s` |
| `R0_nominal` (`1` répl.) | `polivalente_72` (`72`) | `72,75 %` | `1.560,5` / `500` | `53,805 / 53,805 / 53,805` | `0,0` | `2.249.350` / `82,34 s` |
| `A996_base` (`12` répl.) | `ilimitado` (`—`) | `—` | `0,0` / `0` | `53,810 / 53,806 / 53,836` | `0,0` | `455.730` / `10,70 s` |
| `A996_base` (`12` répl.) | `dedicado_86` (`86`) | `60,91 %` | `96.230,2` / `8.996,3` | `53,810 / 53,806 / 53,837` | `+27,88` (`IC95 [23,19, 32,56]`) | `2.506.970` / `47,28 s` |
| `A996_base` (`12` répl.) | `polivalente_72` (`72`) | `72,75 %` | `76.165,8` / `14.961,3` | `53,810 / 53,808 / 53,832` | `+14,19` (`IC95 [10,52, 17,86]`) | `2.506.983` / `46,72 s` |
| `A980_ZF` (`12` répl.) | `ilimitado` (`—`) | `—` | `0,0` / `0` | `53,795 / 53,815 / 53,844` | `0,0` | `457.095` / `10,06 s` |
| `A980_ZF` (`12` répl.) | `dedicado_86` (`86`) | `60,91 %` | `108.653,4` / `10.449,6` | `53,794 / 53,818 / 53,838` | `+48,48` (`IC95 [-12,91, 109,87]`) | `2.508.348` / `43,50 s` |
| `A980_ZF` (`12` répl.) | `polivalente_72` (`72`) | `72,75 %` | `129.576,4` / `21.309,7` | `53,796 / 53,827 / 53,835` | `-2,87` (`IC95 [-56,57, 50,82]`) | `2.508.354` / `44,99 s` |

- **Equivalencia y efecto sobre el caudal:** `H-RES-01` coincide exactamente con `ilimitado` tanto en `R0_nominal` como en la réplica `0` de `A996_base` (cero espera de personal). Tanto `dedicado_86` (`8.761,2–8.761,8 h-persona` en `[9k,18k)`, carga `60,91 %`) como `polivalente_72` (carga `72,75 %`) conservan intacto el caudal del segundo ciclo (`~53,80–53,84 pz/h`, diferencias de duración total cuyo `IC95` cruza el cero respecto a `ilimitado`, manteniendo la desincronización CRN tras la primera espera), absorbiendo la contención en esperas de atención (concentradas principalmente en `CUL`, con `+14–28 s/pza` en `A996_base`, y `1.560,5 s` ya presentes en `polivalente_72` bajo `R0_nominal` al repetirse preparaciones).
- **Coste computacional de activar el personal:** el desglose por fases eleva los eventos por réplica de `455.100–457.095` (`ilimitado`) a `2.249.350–2.508.354` (`~4,9–5,5×`) y el tiempo por réplica en `~4,3–4,5×` (`~46,1 MB` pico Python en `R0`), por lo que el contraste se lanza con `limite_eventos = 5.000.000` explícito y sin trazas por fase (`registrar_traza=False`, `conservar_intervalos=False`).
- **Casos que permanecen limitados a `540` entradas:** la campaña de variabilidad `S1/S2/S3` (`cv = 0,10 / 0,30` y parada explícita en [`campana.py`](../scripts/simulacion_estocastica/campana.py) y `contraste-personal-estocastico.json`), los ensayos de parada puntual y la matriz histórica de parques en `contraste-disponibilidad-estocastica.json` se conservan en `540` entradas por familia como antecedentes reproducibles.

Lanzamiento empleado para publicar el contraste:

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_personal_estocastico.py --modo largo --procesos 4
```

`--procesos` distribuye las réplicas ya definidas. El diseño fija 12 por perfil
de la comparación estocástica y cada índice obtiene su flujo con `flujos_rango`.
La precisión estadística depende del número de réplicas y de su dispersión. En
el MSI Vector 16 HX AI con Intel Core Ultra 9 275HX, una pasada con un pool por
perfil, hasta 4 procesos y sin `tracemalloc` tardó 187,2 s. La pasada supervisada
con pool compartido se interrumpió al medir 86,9 °C en la zona térmica ACPI
`\_TZ.THRM`, por encima del umbral de parada de 80 °C adoptado para el ensayo.
La comparación de tiempos se cerró con una sola pasada completa. La campaña
conserva el despacho y el reloj de fallo originales.

### Ensayos de servicios y límites del cierre

El ensayo de mantenimiento reutiliza el fallo explícito S3: una reparación
de **2.684,874 s**. Una persona cubre ese evento sin espera. **H-MANT-01**
duplica el evento simultáneamente en otra unidad del mismo recurso: con una
persona hay **2.684,874 s de espera**; con dos, cero. Los dos casos conservan
**5.369,748 s de reparación activa total**. El mínimo se refiere al criterio
elegido de cero espera en esos eventos, no a mantener el caudal: el vaciado
global no cambia en este ensayo. No se deducen tasas de fallo de `A = 0,85`,
ni se dimensionan prevención o especialidades. Se ejecuta con el motor
estocástico existente, separado de la limitación de personal de producción.

**H-TRANS-01** hace explícita una sensibilidad de servicio: demanda congelada
de los 21 enlaces entre pasos de las rutas, una misión por cuatro salidas del
mismo enlace, solicitada al salir la cuarta. Las 540 piezas por familia
producen **2.835 misiones hipotéticas**. Cuatro piezas es un parámetro de ensayo,
no la unidad de carga seleccionada ni una capacidad física acreditada. Cada
servicio retiene un medio y un conductor hasta terminar, incluido su retorno.
Con servicios totales hipotéticos de 30, 60 y 120 s, los picos para cero espera
son respectivamente **17, 18 y 25 pares medio–conductor**. Las ráfagas de salida,
no solo la carga media, explican esos picos. El ensayo verifica las asignaciones
con el [motor de servicios](../scripts/simulacion_estocastica/personal.py).
Incluye enlaces entre amarres del mismo recurso y divide las 36 salidas
simultáneas del horno en nueve solicitudes de cuatro. Ambas son reglas de
esta demanda hipotética; no acreditan nueve carretillas en el horno ni
recorridos físicos entre centros.

Estos valores no seleccionan flota. No hay distancias, capacidad física de
contenedores ni entregas que retroalimenten producción; tampoco se incluyen
recepción, expedición o residuos. El bastidor de almacén no se convierte por
ello en unidad de transferencia entre máquinas. **No se suman producción,
mantenimiento y transporte de estos ensayos para anunciar un total de planta.**

Quedan resueltos el mecanismo de personas limitadas en modo determinista y
estocástico, la cobertura conservadora de las operaciones modeladas (`116` puestos `H-RES-01` / `112` pico concurrente `R0`), el
contraste estocástico de perfiles candidatos (`116`, `86` y `72` frente a
personal ilimitado) y los ensayos de contención de servicios. El cierre de una
plantilla industrial eficiente necesita el método humano por tarea (incluidos
los `1.500 s` de controles de culata), las auditorías de laboratorio
adicionales, la fiabilidad, los desplazamientos físicos, la logística y los
relevos. La investigación no proporciona sus valores para estas piezas;
cerrarlos requeriría definir nuevos métodos y parámetros de proceso. La
configuración industrial conjunta permanece incompleta. La envolvente del
edificio social [`SUP-08` (base conservadora `96 + 12` = `108` puestos de taller por turno)](distribucion-planta.md#programa-e-implantación-de-tres-plantas-en-sup-08-240000-m²-construidos)
conserva `+10` puestos de holgura bajo el perfil `dedicado_86`, y el aparcamiento
cribado (`278–334` plazas) absorbe tanto la base `86 + 12` como la cota
`H-RES-01` (`116 + 12` → `318` plazas); cualquier ajuste ulterior de nómina oficial
se trata en [`plans/intenciones-plantilla-sup08-aparcamiento.md`](../plans/intenciones-plantilla-sup08-aparcamiento.md).

## Reproducción

Desde la raíz, los cuatro cálculos y el generador del catálogo publican sus
resultados en SQLite. Regenera el catálogo antes de los contrastes de fases
y ejecuta el contraste determinista antes del estocástico. Los contrastes y
la cobertura publicada usan la ventana de 540 entradas por familia.
Para reproducir la campaña base, usa
`python -m simulacion_estocastica.campana` con el lanzador. El módulo
`python -m simulacion_estocastica` ejecuta la demostración sintética.

```powershell
.\scripts\uv.ps1 run --locked python scripts/dimensionar_plantilla.py
.\scripts\uv.ps1 run --locked python scripts/dimensionar_cobertura.py
.\scripts\uv.ps1 run --locked python scripts/catalogar_fases_atencion.py
.\scripts\uv.ps1 run --locked python scripts/contrastar_fases_atencion.py
.\scripts\uv.ps1 run --locked python scripts/contrastar_personal_estocastico.py
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /cargas/0
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /plantilla_entrada
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --leer data/fabricacion/resultados/contraste-personal-estocastico.json --pointer /diseno_s2
.\scripts\uv.ps1 run --locked pytest tests/test_dimensionar_plantilla.py -q
.\scripts\uv.ps1 run --locked pytest tests/test_dimensionar_cobertura.py tests/test_personal.py tests/test_personal_planta.py tests/test_catalogar_fases_atencion.py tests/test_contrastar_fases_atencion.py -q
.\scripts\uv.ps1 run --locked pytest tests/test_motor_estocastico_personal.py tests/test_contrastar_personal_estocastico.py -q
.\scripts\uv.ps1 run --locked python scripts/gestionar_datos.py verificar
```
