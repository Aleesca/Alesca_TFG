# Dimensionado de la plantilla de la simulación

El cálculo distingue **carga de trabajo**, **dotación simultánea por turno**
y **plantilla total en nómina**. Para `U-45` se adopta una
[dotación operativa simulada](#cobertura-real-por-turno-sobre-u-45-comercial)
de **101 personas por turno (78 directos y 23 indirectos)**. La nómina anual
queda pendiente del emplazamiento y del convenio aplicable. Los campos
pendientes se representan con `null`.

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

La [cobertura por turno](#cobertura-real-por-turno-sobre-u-45-comercial)
incorpora desplazamientos y pausas, y concilia los conductores de línea con
los de muelles, almacenes y residuos. El [piloto por ventanas](criterio-modelado-evaluacion.md#piloto-integrado-por-ventanas-y-capacidad-anual)
prueba la dotación con relevo explícito y las tres familias en producción.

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
| Preparaciones por grupo y participación humana | Imputar una vez cada reglaje y su atención | [Desglose de estudio](rutas-fabricacion.md#desglose-del-método-humano-controles-de-culata-reglajes-y-op-20) |
| Desplazamientos, habilitaciones y reglas de reparto | Dimensionar grupos compartidos | Hipótesis del [ensayo por turno](#cobertura-real-por-turno-sobre-u-45-comercial) |
| Calendarios, descansos y relevos | Convertir carga en cobertura real por turno | Pausas y relevos simulados. Jornada individual y cuadrante anual pendientes |
| Fallos y reparación activa por especialidad | Dimensionar mantenedores y sus esperas | Sin parámetros de planta trazables |
| Viajes, unidades de carga y recorridos | Dimensionar medios y conductores | [Contraste de manutención entre estaciones](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales) y conciliación de conductores por turno |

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

Las dos [configuraciones del contraste preliminar](distribucion-planta.md#comparación-de-centros-compartidos-y-dedicados-en-cul-01-antecedente-preliminar-a--085)
conservan 270 s de manipulación por entrada, 720 s de reserva íntegra
de controles y 150 s de reserva íntegra de reglajes. Se presupone que
la persona queda disponible durante los otros 1.544,874 s de ciclo CNC.
El [desglose del método humano](rutas-fabricacion.md#desglose-del-método-humano-controles-de-culata-reglajes-y-op-20)
estima la intervención en controles y reglajes con hipótesis por tarea.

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

El [ensayo DES de turno](../scripts/simular_cobertura_turno_u45.py) (`data/fabricacion/resultados/cobertura-turno-u45.json`) usa `540` entradas por familia, desplazamientos a `1,2 m/s` estimados sobre la geometría de `U-45` comercial y pausas de `20 min` en `8` oleadas por turno de `8 h`. Agrupa los `45` centros de culata en un recurso común. El solape de `10 min` figura como dato de salida y el ensayo carece de un evento de relevo. La referencia sin pausas ni desplazamientos da `44.059,85 s` de duración y `0,0 s` de espera.

| Perfil directo simulado en `U-45` | Directos/turno | Caudal `CUL` / `TAP` / `CIG` (pz/h, obj. `53,805`) | Espera media (s/pz) | Desplazamiento (h-persona) | Total con `23` indirectos |
| --- | ---: | --- | ---: | ---: | ---: |
| `polivalente_72_turno_real` (sin correturnos) | `72` | `49,67` / `55,30` / `58,40` (incumple `CUL`) | `209,5` | `50,86` | `95` |
| **`polivalente_78_con_relevo_pausas` (adoptado; ensayo corto con 40 `CUL` polivalentes)** | **`78`** | **`54,20` / `55,31` / `58,38` (cumple 3 familias)** | **`100,7`** | **`32,05`** | **`101` (`<= 108` `SUP-08`)** |
| `dedicado_86_turno_real` | `86` | `53,33` / `53,19` / `56,73` | `70,0` | `14,64` | `109` |
| `dedicado_91_con_relevo_pausas` (sensibilidad) | `91` | `53,56` / `53,18` / `56,65` | `46,1` | `12,40` | `114` (`+6` sobre `108`) |

*Nota sobre la tabla:* la fila `polivalente_78_con_relevo_pausas` hereda las métricas del ensayo corto de turno (`540` entradas/familia, `CUL-01` agrupado y `40` operarios polivalentes en `CUL` sin dedicación a lavado) y no corresponde al piloto integrado `38+2` (`8+19+18` dedicado, manutención finita, laboratorio `SUP-03` y `2` de esas `40` personas asignadas a `CUL-03`; [ajuste de lavado](criterio-modelado-evaluacion.md#ajuste-de-operación-de-cul-03)).

- **Producción directa adoptada (`78` personas/turno):** `8` en recepción común `REC-AL` (repartidos `4` a culata y `4` a tapa en el contrato por familia), `40` en `CUL`, `13` en `TAP` y `17` en `CIG`. El ensayo de turno usa polivalencia intrafamilia y `+6` correturnos de pausa y desplazamiento. El [piloto integrado](criterio-modelado-evaluacion.md#ajuste-de-operación-de-cul-03) asigna dos de las 40 personas de culata a `CUL-03`.
- **Intralogística conciliada (`16` conductores/turno en base; `15` en mínima):** los `13` pares de línea (`3` Al + `3` Fe + `1` térmico + `6` `CUL-01`) cubren el flujo productivo interno. De los `4` indirectos preliminares de muelles/intralogística de `SUP-08`, se consolidan **`3` conductores dedicados** (`2` muelles/`ALM-MP`/`ALM-PT` + `1` retirada segregada de residuos Al/Fe y consumibles) y la cuarta plaza se absorbe con la capacidad libre del conductor térmico de línea (`6,33 %` de uso en `OP-80`), evitando la suma bruta `13 + 4 = 17`.
- **Mantenimiento (`3` mantenedores/turno):** `1` mecánico/hidráulico + `1` eléctrico/CNC-PLC + `1` polivalente preventivo/correctivo sobre las `79` máquinas electromecánicas del ensayo. La [comprobación de cobertura](#cobertura-de-mantenimiento-por-turno) distingue la carga agregada de la respuesta por especialidad.
- **Calidad (`2` personas/turno) y utillaje/coordinación (`2` personas/turno):** `1` técnico de laboratorio `SUP-03` (`58,4 %` de uso en 3 turnos) + `1` verificador de calidad en planta; `1` técnico de utillaje/preajuste `SUP-04` + `1` coordinador de turno.

| Función de flujo | Frontera y regla | Dotación simultánea por turno |
| --- | --- | ---: |
| Producción de culata (`produccion_culata`) | `38` polivalentes `CUL` + `2` de `CUL-03` + `4` de `REC-AL` | **`44`** |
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
cobertura. `LeyFallo` admite reloj de pared y reloj operativo. El
[contraste de disponibilidad](criterio-modelado-evaluacion.md#contraste-monte-carlo-sobre-reloj-nominal-con-leyfallo-operativa)
usa el operativo. Se comparan dotaciones por espera de reparación y
recuperación del flujo, con umbrales de aceptación industrial pendientes.
[NIST Simantha](https://www.nist.gov/services-resources/software/simantha-simulation-manufacturing)
proporciona un precedente de simulación con mantenedor y políticas alternativas,
no parámetros de fiabilidad transferibles a esta planta.

#### Correctivo y preventivo

Aplicar preventivo según el manual y las consecuencias de cada modo de
fallo. Incluye lubricación y filtros de CNC, revisión de bombas, boquillas
y circuitos de lavado, y revisión de refrigeración, sensores y protecciones
de los equipos térmicos. Mantener capacidad de correctivo en cada turno.
Una pérdida de seguridad, de control de calidad o de capacidad crítica sin
alternativa exige parar o aislar lo afectado y atender la avería de inmediato.
Un fallo con efecto controlado puede diferirse a una ventana confirmada,
con límite, responsable y registro. Operar deliberadamente hasta fallo se
reserva para funciones auxiliares con efecto aceptable y reposición
disponible, como una señalización redundante sin función de seguridad ni
efecto en el proceso. La criticidad se comprueba por función y modo de fallo.

Los temas 1, 3 y 6 del cuaderno
[`Mantenimiento_industrial`](https://notebooklm.google.com/notebook/f29cc3ed-8d92-4c94-9564-3bacad9978e1)
apoyan la distinción entre correctivo inmediato y diferido, la selección
según criticidad y la reserva de tiempo ante incidencias. El contraste de
fabricantes muestra que el alcance depende del equipo. EMAG incluye ejes NC,
husillos y automatización en sus servicios, y Ecoclean ofrece formación
específica de operación, servicio y mantenimiento en lavado.
[EMAG, mantenimiento de máquinas](https://www.emag.com/products-services/after-sales-service/technical-services/maintenance/) ·
[Ecoclean, recursos y formación](https://ecoclean-group.net/news/downloads/).

#### Cobertura de mantenimiento por turno

El mecánico/hidráulico cubre transmisiones, husillos, circuitos de fluido y
neumática. El eléctrico/CNC-PLC cubre potencia, accionamientos, sensores,
automatización y diagnóstico del control. El polivalente ejecuta el preventivo
programado y apoya averías dentro de su competencia acreditada. Acordar el
escalado para electrónica de potencia de inducción, seguridad de equipos
térmicos, PLC de seguridad y otras intervenciones que requieran formación o
asistencia de fabricante. La respuesta inicial y el escalado deben estar
cubiertos en los tres turnos. El inventario de tareas debe incluir también
los medios de manutención. El cálculo de `79` máquinas toma el parque de
proceso como población de fallos.

El [ensayo de cobertura](../scripts/simular_cobertura_turno_u45.py) supone
79 máquinas electromecánicas de proceso, tres mantenedores y
`192,5 s` de viaje de ida y vuelta (recorrido medio ponderado por las `79`
máquinas de `115,48 m` desde `SUP-01`, frente a `118,94 m` sin ponderar). El
preventivo técnico se estima *bottom-up* por familia sobre **`95` activos**
(`79` máquinas + `16` medios de manutención eléctrica), excluyendo el
mantenimiento autónomo diario de nivel 1 (operarios directos) y el análisis
térmico/TUS/CFD de `OP-70`/`OP-80` (fuera del alcance del TFG): **`4.013,5 h/año`**
en turno productivo L–V (`0,7116` puestos; `3.773,5 h` proceso + `240,0 h`
manutención) más **`4.664,0 h/año`** fuera de turno (sábados, parada de agosto
y campañas OEM/`FEM 4.004`), para un total de **`8.677,5 h/año`** (`1,54`
puestos equivalentes; desglose completo en
`cobertura-turno-u45.json#/mantenimiento/plan_preventivo_estimado`).

En la línea base de cola común (`3` mantenedores intercambiables para el
correctivo, sumando el preventivo L–V *ex post*):

| Escenario | Correctivo (h/año) | Preventivo L–V (h/año) | Uso medio en turno L–V | Espera media en cola correctiva |
| --- | ---: | ---: | ---: | ---: |
| `A996_base` | 1.631,1 | 4.013,5 | 33,36 % | 0,09 min |
| `A980_ZF` | 8.106,9 | 4.013,5 | 71,63 % | 6,07 min |

Al introducir las especialidades (`1` mecánico + `1` eléctrico/CNC + `1`
polivalente) y el preventivo L–V (`4.013,5 h/año`, `4` bloques/turno) dentro de
la **misma cola** con números aleatorios comunes (CRN) y sensibilidad
paramétrica de reparto mecánico/eléctrico (`50/50`, `70/30`, `100/0`),
`A996_base` sostiene `100,00 %` de cumplimiento preventivo con esperas medias de
`2,46–5,15 min` en ambas políticas. En `A980_ZF`, en cambio, la cola común
(`6,07 min`) oculta congestión severa:

| Política en `A980_ZF` | Reparto mec/elec | Espera media corr. (min) | Espera p95 corr. (min) | Preventivo L–V ejecutado (%) | Preventivo diferido (h/año) | Fallos pendientes al cierre |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `correctivo_prioritario_np` | `50/50` | 21,92 | 85,56 | 91,73 % | 331,9 | 0 |
| `correctivo_prioritario_np` | `70/30` | 27,71 | 107,26 | 85,63 % | 576,9 | 0 |
| `correctivo_prioritario_np` | `100/0` | 64,17 | 204,35 | 57,19 % | 1.718,3 | 0 |
| `preventivo_protegido` | `50/50` | 45,84 | 192,96 | 100,00 % | 0,0 | 0 |
| `preventivo_protegido` | `70/30` | 94,39 | 391,62 | 100,00 % | 0,0 | 0 |
| `preventivo_protegido` | `100/0` | 17.551,54 | 33.796,83 | 100,00 % | 0,0 | 1.051 (diverge) |

Los tres puestos se mantienen como dotación de estudio para `A996_base`, con el
preventivo mayor planificado fuera de turno (`4.664,0 h/año`). En `A980_ZF`, el
correctivo equivale a **`1,44` puestos** frente a **`1,29` puestos**
disponibles para una especialidad si el polivalente protege sus `0,71` puestos
de preventivo L–V (`1,00` especialista + `0,29` margen), provocando diferimiento
de preventivo (`8,3–42,8 %`) cuando prima el correctivo o divergencia de cola
(`1.051` averías pendientes) si se concentra en una especialidad protegiendo el
preventivo. Los repartos `50/50–100/0` y las horas preventivas por familia son
estimaciones de proyecto; siguen pendientes los fallos y viajes reales por
especialidad, las intervenciones que exigen dos personas, la pausabilidad y los
plazos de apoyo OEM.

#### Manutención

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
sumar una cobertura agrupable. La nómina total requiere la jornada, las
ausencias y el cuadrante aplicables a la dotación por turno.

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

`H-RES-01` reserva una persona por puesto durante el ciclo y la preparación,
incluidos los tramos automáticos. Con 116 puestos instalados y un pico de
112 en `R0`, reproduce el determinista de 540 entradas por familia sin
esperas de atención y con WIP final nulo. Los resultados y la asignación
están en `data/fabricacion/resultados/cobertura-plantilla.json`.

El [motor con personal](../scripts/simulacion_estocastica/personal_planta.py)
retiene la máquina mientras espera persona. Cuando se aporta un desglose de
fases que concilia con el ciclo original, la persona queda libre en automático.

### Contraste con las fases del catálogo

Con el tiempo desatendido explícito, 86 personas en grupos dedicados y 72
con polivalencia idealizada reproducen el nominal sin colas. Quitar una persona
del centro de culata al perfil de 86 introduce demoras sin retrasar el vaciado.
El perfil de 72 supone desplazamiento nulo e igual habilitación intrafamilia.
Consulta asignaciones, cargas y demoras en
`data/fabricacion/resultados/contraste-fases-atencion.json#/escenarios`.

La espera se mide por petición y por pieza. Una petición puede afectar a
varias piezas de una cesta. Para conciliar la estancia se separan el tiempo
en recurso, la espera de personal, la avería y la espera fuera de recurso.

### Contraste estocástico de perfiles candidatos

La ventana de 540 entradas compara `ilimitado`, `H-RES-01`, `dedicado_86` y
`polivalente_72` en nominal, con variabilidad de ciclo y ante una parada de
culata. Un factor de ciclo escala todas las fases de una operación. El fallo
libera al operario y la máquina solicita la atención pendiente tras reparar.

`H-RES-01` reproduce `ilimitado` sin esperas. Con variabilidad, los perfiles de
86 y 72 acumulan esperas principalmente en culata. Los intervalos de diferencia
de duración en `S2` incluyen cero. La primera demora puede desincronizar el
flujo aleatorio entre perfiles aunque compartan semilla. Tras un piloto de
ocho réplicas, el diseño añade réplicas hasta que se alcanza la meta de
semiamplitud del 5 % en las doce combinaciones perfil–familia o el tope del
productor. Los intervalos son marginales. Consulta
`data/fabricacion/resultados/contraste-personal-estocastico.json#/diseno_s2`
y `#/perfiles`, por ejemplo `/perfiles/dedicado_86/escenarios/S2`.

#### Contraste continuo de 18.000 entradas por familia en `U-45-COM`

La [campaña larga de disponibilidad](criterio-modelado-evaluacion.md#campaña-larga-continua-de-18000-entradas-por-familia-en-u-45-com)
se amplía con fases de atención. Con cobertura continua, los perfiles de 86 y
72 mantienen caudales cercanos a `53,8 pz/h` en el segundo ciclo. A `99,6 %`
añaden unos 28 y 14 s por pieza de estancia de culata, respectivamente.
El perfil de 72 ya registra demoras en nominal al repetirse preparaciones.
El [ensayo por turno](#cobertura-real-por-turno-sobre-u-45-comercial) estudia
por separado el perfil de 78 directos con pausas y desplazamientos.

Consulta `data/fabricacion/resultados/contraste-personal-estocastico-largo.json#/escenarios`.
En el [productor](../scripts/contrastar_personal_estocastico.py), `--modo largo`
elige este horizonte y `--procesos` distribuye las réplicas ya definidas.
La campaña con fases admite hasta cinco millones de eventos por réplica.

### Ensayos de servicios y límites del cierre

`H-MANT-01` solapa dos reparaciones del mismo recurso. El mínimo de dos
mantenedores se refiere a cero espera para esos eventos. `H-TRANS-01` agrupa
salidas de cuatro en una demanda congelada. Con servicios de 30, 60 y 120 s,
los mínimos para cero espera son 17, 18 y 25 pares. El ensayo ilustra el
efecto de las ráfagas sin distancias ni realimentación sobre producción.
Ambos usan el [motor de servicios](../scripts/simulacion_estocastica/personal.py).
Los mínimos de estos ensayos aislados no se suman a la plantilla operativa.

La [cobertura por turno](#cobertura-real-por-turno-sobre-u-45-comercial) alimenta
la [validación de SUP-08](distribucion-planta.md#validación-de-aforos-aparatos-y-relevo-de-sup-08)
y el [aparcamiento](../specs/especificacion-parcela.md#implantación-exterior).
El [piloto integrado por ventanas](criterio-modelado-evaluacion.md#piloto-integrado-por-ventanas-y-capacidad-anual)
registra las colas, los máximos de ocupación y la respuesta a las averías.
Queda pendiente la nómina anual.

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
