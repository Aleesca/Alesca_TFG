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
(§3.3.1–3.3.2). La iteración del estudio no equivale a cambiar continuamente de
terreno una vez implantada la planta.

Como criterio de este encargo, se vuelve únicamente a una entrada que impida
calcular personal. El transporte queda sin dimensionar si faltan recorridos; esa
ausencia no impide publicar las cargas manuales de las operaciones. Una futura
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
| Viajes, unidades de carga y recorridos | Dimensionar medios y conductores | Sin matriz de transporte |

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

Las **303.461 entradas por familia** ya incorporan la hipótesis de calidad y la
reserva del programa de 300.000 buenas. Todas reciben la ruta completa: no se
divide otra vez por rendimiento. La disponibilidad de máquina `A = 0,85` no
entra en el denominador humano. La fracción manual `f = 0,85`, preexistente en
tapa, se calcula una sola vez y tiene otro significado; para cigüeñal se muestra
solo como sensibilidad, sin adoptarla. El caso `f = 1` permite ver la carga sin
ese descuento. No se añaden otros suplementos de fatiga, absentismo o velocidad.

Al llevar estas pérdidas a eventos de calendario o descansos habrá que conciliar
qué cubre `f`, evitando descontar lo mismo de nuevo. Tampoco se infiere una
plantilla de mantenimiento a partir de `A`.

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
| Tapa, E0 activo preliminar | 760,994602 | 64.147,829 | 11,3737 → 12 | 13,3809 → 14 |
| Tapa, E1 alternativo sin activar | 580,994602 | 48.974,779 | 8,6835 → 9 | 10,2158 → 11 |
| Cigüeñal, ruta vigente de estudio | 434,000000 | 36.583,909 | 6,4865 → 7 | 7,6312 → 8, solo sensibilidad |
| Culata, reserva de ciclo de estudio | 2.170,000000 | 182.919,547 | 32,4325 → 33 | 38,1559 → 39, solo sensibilidad |

Los valores enteros son **cotas parciales por carga**, no dotaciones adoptadas
por turno. No se suman para publicar una plantilla de planta.

**Tapa.** E0 suma `90 + 324 + 191,9946015524 + 20 + 135 s/entrada`
de recepción, centro, desbarbado, lavado y control. Se usa la precisión del
desglose de desbarbado, no su resumen redondeado a 191,995. E1 sustituye solo los
324 s del centro por 144 s y sigue siendo una alternativa sin activar. Los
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

## Roles y plantilla formal de entrada

La salida `/plantilla_entrada` fija `lista_para_simular = false`. Cada fila de
`recursos` contiene identificador, familias, personas simultáneas por turno,
calendario, habilitaciones, asignación de operaciones, fases ordenadas, medios
físicos cuando proceda, estado y requisito pendiente. Los campos sin dato son
`null`, y cada fila conserva el motivo; el motor no debe consumirlos como una
configuración de personal limitada.

| Función de flujo | Frontera y regla | Dotación simultánea |
| --- | --- | --- |
| Producción de culata | Recepción, centros, banco, lavado y control con reserva de estudio | ND |
| Producción de tapa | Incluye TAP-R una vez, centros, banco, lavado y control | ND; cotas calculadas arriba |
| Producción de cigüeñal | Incluye OP-10, mecanizado, tratamientos, lavado y control | ND; cotas calculadas arriba |
| Metrología y auditoría compartidas | Separar equipo y persona, muestreo y controles ya incluidos | ND |
| Mantenimiento | Reparación activa por especialidad, desplazamiento y calendario de cobertura | ND |
| Manutención | Conductores y medios físicos separados; no convertir flota en personas | ND |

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
tiempo disponible`, seguida de comprobación de colas y bloqueo; la flota no se
deduce del número de máquinas. El motor actual retrasa cada pieza con un
escalar entre operaciones: no representa una misión por cesta, distancias,
viaje vacío ni transporte de recepción/expedición. Convertirlo en logística
de planta exige esas entradas; no se diseña ahora la nave para rellenarlas.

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
vigencia legal: `coste-laboral.json#/provincias/0/fuentes/1` recoge 1.748 h para
Palencia y `comparacion-criterios.json#/parcelas/1/evidencia_criterios/13/medida`
recoge 1.752 h para Teruel, ambos en `data/emplazamiento/`. Para la apertura
común dan respectivamente **3,2265 y 3,2192 equivalentes anuales por puesto
simultáneo**, sin ausencias adicionales. Son conversiones condicionadas, no
selección de provincia ni nómina cerrada. No se redondea cada puesto antes de
sumar una cobertura agrupable. La nómina total sigue ND porque la dotación
simultánea y la jornada aplicable al caso no están cerradas.

## Integración especificada y ensayo controlado

La salida `/integracion_motor_productivo` conserva el contrato completo de
extensión. Las fases y pools por recurso están implementados en el modo
determinista; quedan fuera de ese modo las averías y los relevos individuales.
El contrato completo exige:

1. Descomponer cada suboperación en fases ordenadas con duración, base pieza o
   lote, frecuencia, recursos retenidos y fuente o hipótesis identificada. La
   suma conciliará con el ciclo existente y las preparaciones por grupo; el
   manual ya incluido no se añadirá sobre `proceso_s`.
2. Adquirir persona habilitada y equipo cuando la fase lo requiera. La espera
   de persona se contará aparte del trabajo y declarará si retiene máquina.
   El tramo automático liberará a la persona. No se concentrarán los 324 s de
   tapa al inicio para inventar un cronograma.
3. Definir calendarios, relevos, asignaciones, prioridad y desempate, bloqueo,
   interrupción por avería y liberación de recursos. Una persona no ejecutará
   dos fases a la vez; un fallo invalidará los eventos anteriores afectados.
4. Publicar trabajo humano activo, espera de atención, cola, retención de
   máquina, caudal y WIP. Sin activar recursos humanos conservará la referencia
   actual; con entradas incompletas rechazará el modo limitado.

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

La comparación futura de plantilla mantendrá entradas, parque, calendario,
buffers y reglas comunes al variar solo la dotación. Una espera positiva por sí
sola no identifica el cuello: se contrastará su efecto en caudal o vaciado y la
respuesta a añadir persona frente a añadir máquina. No se afirma un umbral
industrial a partir de este ensayo.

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

La cobertura continua de los **124 puestos de referencia** reproduce la
ventana de **540 entradas por familia**, con **540 terminadas de cada una**,
sin WIP al acabar, **38.643,837624 s de vaciado** y **cero espera de atención**.
Las preparaciones y los ciclos concilian con el determinista original; las
trazas conservan tiempos y unidades, salvo redondeo flotante. El pico de
intervalos reservados coincide con el parque de cada recurso: siete personas
en recepción común, 71 en los recursos propios de culata, 16 en los de tapa y
30 en los de cigüeñal. No se suman a estas reservas las cargas manuales
calculadas en los apartados anteriores.

Ese pico es el mínimo para reproducir **esos intervalos reservados sin
demora**, con pools dedicados y H-RES-01. No es el mínimo que conserva el caudal,
el mínimo de trabajo manual ni una plantilla económica: incluye presencia
durante operaciones automáticas. Tampoco acredita cobertura anual ni tareas
ausentes de las rutas. El objetivo de este caso es proporcionar una entrada
ejecutable y una referencia conservadora para posteriores alternativas.

La cobertura se expresa en tiempo abierto neto, con presencia continua. No se
aplican otra vez disponibilidad, calidad ni `f = 0,85`. Para trasladarla a
turnos reales habría que garantizar relevos y pausas sin romper esa cobertura.
La jornada individual y el cuadrante siguen sin adoptarse; **124 no es nómina**.

### Contraste con las fases del catálogo

El [contraste determinista](../scripts/contrastar_fases_atencion.py) publica
`data/fabricacion/resultados/contraste-fases-atencion.json`. Usa TAP-01 E0,
540 entradas por familia, el parque vigente y el intervalo de 56,871888 s.
El adaptador aplica el residuo de redondeo de TAP-01 al último tramo
automático en el reloj del motor. El catálogo conserva su precisión original.

| Escenario | Puestos | Reserva total, h-persona | Espera total por petición, s |
| --- | ---: | ---: | ---: |
| H-RES-01 | 124 | 966,300 | 0 |
| Fases con grupos dedicados | 96 | 554,499 | 0 |
| Fases, una persona menos en el centro de culata | 95 | 554,499 | 73,017 |
| Fases con polivalencia dentro de cada familia | 89 | 554,499 | 0 |

Los cuatro casos completan las 540 piezas de cada familia y vacían a los
38.643,838 s. Al entrar la última pieza han terminado 464 culatas, 519 tapas
y 392 cigüeñales. Con 95 puestos se demoran 26 peticiones de personal. Los
96 puestos se obtienen calculando el pico por recurso y
repitiendo la simulación con esa asignación. Los cuatro grupos que bajan son
el centro de culata (48 a 26), la lavadora de culata (5 a 3), el turn-mill
de amarre continuo (4 a 2) y el horno de revenido (3 a 1). La sensibilidad de
89 conserva un grupo de recepción común de siete, con otros 47, 16 y 19
para culata, tapa y cigüeñal. La reducción adicional se concentra en el
cigüeñal, cuyo grupo baja de 26 personas dedicadas a 19 que pueden atender
los distintos puestos de acero. Culata y tapa conservan sus totales. La
sensibilidad supone habilitación completa dentro de familia y desplazamiento
nulo. Las cifras corresponden a esta ventana y sus hipótesis.

La cota por carga al takt es el techo del trabajo por entrada dividido por el
intervalo efectivo de la ventana (56,871888 s, con disponibilidad 0,85). La
cota anual usa 5.640 h de apertura sin aplicar esa disponibilidad. Para
`OP-10`, `OP-120` y `OP-140` la cota al takt resulta 2, 2 y 2 personas para
el ciclo, 3, 2 y 2 con preparación, y los picos dedicados observados son
3, 3 y 2. Cada fase solicita una persona. Los picos superiores a la cota
surgen de peticiones coincidentes de piezas distintas.

La espera de personal se publica por petición y por pieza. En una cesta,
una petición puede afectar a todas las piezas. Para conciliar la estancia,
el contraste separa la espera de personal del agregado `sobre_recurso`.
La cola fuera del recurso conserva su métrica y la formación de cesta se
identifica dentro de esa espera. La integración estocástica deberá mantener
estas identidades, resolver habilitaciones, relevos e interrupciones e invalidar
los eventos afectados al parar o liberar recursos. Deberá distinguir también
la ocupación de laboratorio, su atención efectiva y la retención por calidad.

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

Quedan resueltos el mecanismo de personas limitadas, la cobertura conservadora
de las operaciones modeladas y los ensayos de contención de servicios.
El cierre de una plantilla industrial eficiente necesita el método humano por
tarea, las auditorías de laboratorio adicionales, la fiabilidad, la logística
y los relevos. La investigación no proporciona sus valores para estas piezas;
cerrarlos requeriría definir nuevos métodos y parámetros de proceso. La
configuración industrial conjunta permanece incompleta. No se abre otro plan
ni se elige emplazamiento para ocultar esa limitación.

## Reproducción

Desde la raíz, sin crear archivos JSON físicos:
La salida publicada fija 540 entradas por familia para mantener comparables
los tres ensayos; otra ventana no puede sobrescribirla con bloques omitidos.

```powershell
.\scripts\uv.ps1 run --locked python scripts/dimensionar_plantilla.py
.\scripts\uv.ps1 run --locked python scripts/dimensionar_cobertura.py
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /cargas/0
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /plantilla_entrada
.\scripts\uv.ps1 run --locked pytest tests/test_dimensionar_plantilla.py -q
.\scripts\uv.ps1 run --locked pytest tests/test_dimensionar_cobertura.py tests/test_personal.py tests/test_personal_planta.py -q
.\scripts\uv.ps1 run --locked python scripts/gestionar_datos.py verificar
```
