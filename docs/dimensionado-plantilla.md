# Dimensionado de la plantilla de la simulación

El cálculo distingue **carga de trabajo**, **dotación simultánea por turno**
y **plantilla total en nómina**. La referencia automática de `U-45` requiere
**90 puestos simultáneos**, con [80 puestos directos](#cobertura-real-por-turno-sobre-u-45-comercial)
y diez indirectos tras la [automatización intralogística](intralogistica-automatizada.md),
el [refuerzo de mantenimiento](#refuerzo-adoptado-para-el-plazo-cov4) y el reparto
`4+3` en cigüeñal.
La [cobertura de pausas](#relevistas-de-pausa) añade 35 personas por turno
en la propuesta por zonas.
El [cuadrante anual por rol](#cuadrante-anual-por-rol) comprueba la nómina de partida
día a día sobre los 235 días productivos de Tarancón en 2025.

Para estudiar el encaje de la plantilla ampliada, el
[cálculo conjunto](../scripts/plantilla/conciliar_estructura_u45.py)
combina los [mandos](mandos-turno.md), la [ingeniería](ingenieria-planta.md)
y los [servicios generales](servicios-planta.md). En su salida, cada clave de
`/casos` indica la carga de ingeniería, los mandos por turno y la modalidad
de limpieza. El [contraste de presencia](../scripts/distribucion_planta/conciliar_dotacion_p07.py)
parte de `base_10_externa` y
`base_10_propia` con los mismos espacios de trabajo y descanso.
Los escenarios de seis mandos permiten comprobar cuánto depende la
ocupación de la supervisión elegida.

Las puntas se calculan por separado. De 09:00 a 13:00 pueden coincidir
oficinas, visitas y taller. De 14:00 a 16:00 sigue el personal de oficina
con el turno de tarde. Por la noche se mantienen limpieza y vigilancia.
El [encaje en planta](distribucion-planta.md#encaje-de-la-plantilla-ampliada)
estudia por separado el intercambio y el refuerzo temporal de arranque.
Las contratas de intervención puntual requieren comprobar su coincidencia.

**Conciliación por turno.** En la salida del contraste, bajo
`casos/<flota>/<limpieza>`, se retiran los titulares y relevistas de
conducción de P02 y se incorpora cada grupo de P05 una sola vez. Las claves
`competencias_p02_sin_conductores` y `competencias_manutencion` identifican
quién puede dar el relevo. Los diez mandos se añaden al taller. El coordinador
ya está incluido. Se contrasta la nómina con la demanda de taquillas de P07
sumando oficinas y excluyendo la limpieza contratada. Vigilancia, visitas y
personal de la contrata cuentan para presencia, fuera de la nómina propia.

Para presupuestar las retráctiles tripuladas se comparte el relevo entre ENT y
PT, cuyo [recorrido cabe](costes-manutencion.md). Con limpieza externa se
requieren 95 titulares de taller y 37 relevistas por turno, más diez mandos,
y 530 personas en nómina incluida la oficina
(`tripulado_3_residuales_4_almacen/externa`). Los aforos de mañana,
tarde y noche de `aforo_por_turno` coinciden con P07 en ambas modalidades
de limpieza. La contrata presta el servicio previsto con dos personas por
la mañana y una por la tarde y por la noche. Su plantilla real se desconoce.

El cuadrante de titulares y los calendarios de relevistas y mandos comprueban
por separado turnos, descansos y disponibilidad de días para vacaciones.
El encaje numérico no asigna las fechas de disfrute ni prueba que haya un
sustituto habilitado ante cada baja. Tampoco asigna las entregas de cada
competencia a los ocho grupos de acceso. Una ausencia de relevista puede
afectar sucesivamente a todos los puestos de su secuencia.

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
cigüeñal y culata) se conserva como reserva en la cota de carga. En el
[piloto cubierto](criterio-modelado-evaluacion.md#cobertura-continua-y-alcance-de-la-comparación)
se imputan las fases y desplazamientos reales del modelo. No se aplica otro
15 % al turno ni se descuentan los 40 minutos (`10+20+10`) de pausa del puesto atendido.

## Descanso y rotación dentro del turno

Para el taller de mecanizado de Tarancón se toma el
[Convenio del Metal de Cuenca 2025–2028, art. 26](https://www.asprometal.es/convenios_colectivos/16/582-ConvenioCuenca2025-2028.pdf#page=7).
En jornada continuada de más de seis horas establece 15 minutos de descanso
para adultos. El máximo anual de trabajo efectivo es de 1.774 horas hasta
2027 y de 1.770 en 2028. El [Estatuto de los Trabajadores, arts. 34.4 y 36.5](https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430#a34)
remite el cómputo efectivo al convenio o contrato y exige adaptar el ritmo
de trabajo, en particular al organizar los descansos. El art. 26 no declara
efectiva la pausa. El estudio presupone pactar **40 minutos computables**
dentro de las ocho horas, en tres pausas de **10 + 20 + 10 minutos**, y
carga el turno completo al límite anual. Ninguna pausa cae en los primeros
ni en los últimos 40 minutos del turno. Es una decisión de estudio por
ergonomía. El solape presencial se contabiliza aparte para quienes lo realizan.

El reparto sigue la práctica de automoción. El [XX Convenio de SEAT, arts. 104 y 106](https://www.boe.es/buscar/doc.php?id=BOE-A-2022-15862)
fija 40 minutos por jornada de ocho horas en dos periodos de 10 y uno de 20.
Los excluye de los primeros y últimos 40 minutos de presencia y, con relevo,
admite excepcionalmente dos de 20. El [IX Convenio de Volkswagen Navarra, arts. 99 y 103](https://volkswagen.industria.ccoo.es/a2d687a4aef1845df935977b1c53d432000060.pdf)
usa el mismo 10 + 10 + 20 y limita a 6 + 1 personas el grupo de rotación. En el
[convenio de Stellantis Zaragoza, art. 45](https://www.stellantis.com/content/dam/stellantis-corporate/public-disclosures/es/saragoza/15_Convenio_Colectivo_2023-2027_VDEF_NUEVO_ART_45.pdf)
un «pausero» cubre cuatro pausas que suman 35 minutos. El [convenio de Renault España 2026–2028](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-17751)
distingue presencia y trabajo real en su art. 11. Esos acuerdos ilustran
cómo organizar la continuidad. No obligan en Tarancón.

La [NTP 916 del INSST, apdo. 3](https://www.insst.es/documents/94886/7823945/916w.pdf/f558c864-1df9-4e42-ad11-7db78b6a7a35?version=1.1&t=1727337282106&download=true)
recomienda no acumular los descansos al principio ni al final de la jornada.
Con repetitividad prefiere pausas cortas y frecuentes, como la UNE-EN ISO
10075-2 que cita. La [evaluación de tareas repetitivas del INSST](https://www.insst.es/documents/94886/509319/Tareas+repetitivas+2_evaluacion.pdf/5a8f09f0-6ebf-406d-be55-36ca53c4e18d)
con OCRA considera aceptables 10 minutos de recuperación por hora. Tres
pausas cubren más horas que una sola, pero no todas. Para acreditar la
recuperación hace falta la exposición de cada puesto. Se desconoce si el
ciclo automático la aporta.

La [Ley de Prevención, arts. 15 y 16](https://www.boe.es/buscar/act.php?id=BOE-A-1995-24292#a15)
obliga a evaluar el riesgo y a reducir la monotonía y la repetición.
El [RD 487/1997, art. 3 y anexo](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8670#a3)
prioriza evitar la manipulación manual de cargas. El peso de la pieza
no permite deducir la fuerza que soporta quien guía una cuna asistida.
El [INSST](https://www.insst.es/materias/riesgos/riesgos-ergonomicos/carga-fisica/trabajos-repetitivos)
orienta la evaluación de la repetición. Para cada mano faltan las acciones
por minuto, fuerza de agarre y empuje, ángulos y tiempo en postura,
duración acumulada y recuperación efectiva durante el turno.

Como referencias técnicas, el catálogo AENORmas identifica como vigentes
[UNE-EN 1005-5:2007](https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/?title=1005-5&activeTab=tabs.standards&searchMode=catalog)
para la manipulación repetitiva de alta frecuencia en máquinas e
[ISO 11228-3:2026](https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/?title=11228-3&activeTab=tabs.standards&searchMode=catalog)
para movimientos y esfuerzos repetitivos de las extremidades superiores.
La consulta de catálogo confirma edición y objeto; la aplicación cuantitativa
del método con datos medidos de exposición queda fuera del alcance digital del
TFG (véase el alcance cerrado al final de [Exposición por operación](#exposición-por-operación)).

### Exposición por operación

La tabla identifica qué observar en las [rutas de fabricación](rutas-fabricacion.md).
Las cargas son hipótesis para el diseño del puesto. La duración del ciclo
automático solo permite recuperar si la persona no atiende otra máquina
ni mantiene una postura forzada.

| Operación | Ritmo, esfuerzo y postura que deben comprobarse | Recuperación o cambio que se debe contrastar |
|---|---|---|
| CUL-R, TAP-R y OP-10 | Lotes de recepción, alcance al bastidor, empuje de cuna y agarre de calibres en los controles | Separar manipulación y registro, medir la concentración de llegadas |
| CUL-01, bruto, A y cierres | Cambios de amarre e inversión, alcance de hombro y flexión de tronco al posicionar, llamadas de varias máquinas | Comprobar la asistencia al giro y las llamadas durante el ciclo |
| CUL-02 | Desbarbado por pieza, presión de herramienta, desviación de muñeca y cuello inclinado | Alternar con inspección asistida si permite soltar la herramienta y apoyar el antebrazo |
| CUL-03 | Carga y descarga sucesivas de cuatro cámaras, empuje, alcance y giro hacia la cuna | Comprobar coincidencias entre cámaras y conservar ambos puestos |
| CUL-04 | Inspección por pieza, pinza fina, atención visual y cuello fijo | Alternar postura y distancia visual, comprobar el apoyo de la pieza |
| TAP-01 | Posicionamiento en útil y comprobación de cada amarre, alcance repetido entre centros | Distinguir cambio automático de herramienta y tiempo realmente libre |
| TAP-02 | Rascado del contorno y bocas, presión y repetición de mano y antebrazo | Priorizar útil de sujeción y alternar con registro sin agarre sostenido |
| TAP-03 | Cesta de cuatro, esfuerzo al empujar y alcance al fondo, trabajo por ráfagas | Verificar masa de la cesta cargada y ayuda de transferencia |
| TAP-04 | Calibrado, identificación y protección por pieza, pinza y flexión cervical | El paso desde desbarbado puede mantener la carga de muñeca |
| OP-20, OP-60 y OP-110 | Cambios de garras, referencias y controles en centros compartidos, fuerza de fijación y giro de tronco | Cambiar de programa de taladrado mantiene el mismo gesto |
| OP-30/40/50 y OP-100 | Amarre continuo en el primer centro y nuevo apoyo en extremos, alcance sobre luneta y pinzas | Medir las intervenciones por amarre, sin contar tres cargas por el ciclo continuo |
| OP-70 y OP-80 | Útil de inducción y cestas de horno, empuje, calor y vigilancia por lote | Exigir relevo térmico habilitado y evaluar calor y recuperación fuera de la zona |
| OP-90/95 | Colocación, verificación de acabado y eventual repaso, precisión de manos y cuello | Registrar frecuencia de repaso y posibilidad de apoyo durante la medición |
| OP-120 | Desbarbado, lavado e inspección con boroscopio, agarre y fijación visual repetidos | Separar manejo de herramienta y observación con apoyo |
| OP-130 | Posicionamiento en rodillos y correcciones variables, empuje y alcance | Comprobar asistencia y frecuencia de corrección |
| OP-140 | Control, marcaje y protección por pieza, repetición de mano y postura de pie | Alternar con trazabilidad si cambia la postura y libera la mano |
| Laboratorio y verificación | Muestreo e inspección, precisión, pinza y visión próxima | No encadenar dos controles equivalentes como recuperación |
| Mantenimiento y utillaje | Averías y cambios, pares de apriete, cargas y acceso en posturas restringidas | Distinguir intervención segura, disponibilidad de guardia y pausa libre |
| Conducción y coordinación | Vibración y giro cervical en maniobras, marcha y atención a avisos en coordinación | Descargar la responsabilidad antes de abandonar el servicio |

Se propone ensayar bloques de 40–50 minutos solo entre personas habilitadas.
Por ejemplo, en culata se contrastaría el paso de desbarbado a inspección
apoyada y en tapa el de rascado a registro. La tarea receptora debe tener
trabajo disponible y descargar el grupo muscular expuesto. En cigüeñal se
mantiene la competencia térmica y no se cambia a mitad de una maniobra.
Una rotación exige entregar ambos puestos antes del intercambio. Si exige
un tercero ya ocupado en una pausa, se aplaza. El cuadrante no acredita
esas rotaciones adicionales ni las cuenta como descanso. **Alcance cerrado:**
el TFG fija el régimen `10+20+10` (`40 min/turno`) y esta propuesta de bloques
de `40–50 min`; la evaluación cuantitativa según `UNE-EN 1005-5`,
`ISO 11228-3` u `OCRA` exige medición física en puesto y queda explícitamente
fuera del alcance digital.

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
adoptan la cobertura calculada abajo (`41` directos de producción + `2`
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

El [ensayo inicial por turno](../scripts/plantilla/simular_cobertura_turno_u45.py)
se conserva en `cobertura-turno-u45.json#/simulaciones_directos`.
La dotación adoptada se contrasta en [saturación y calendario completo](criterio-modelado-evaluacion.md#cómo-se-contrasta-el-reparto).

El [reparto por turno](../scripts/plantilla/reparto_u45.py) mantiene `80` puestos
directos. Asigna `41` a producción de culata, `2` a lavado, `8` a recepción
común de aluminio, `13` a tapa y `16` a cuatro zonas de cigüeñal. La recepción
se imputa por mitades a culata y tapa para calcular la nómina.
En cigüeñal se asignan cuatro personas a una zona que atiende el torno `OP-20` y
los tres centros `OP-60/110`, siete a `OP-10/120/130/140`, tres a
`OP-30–50/100` y dos a `OP-70/80/90`. La dotación
indirecta está en `cobertura-turno-u45.json#/resumen_plantilla_turno` y la
conciliación de conductores en `#/intralogistica_conciliada`.

El estudio cubre producción, calidad, mantenimiento, manutención, utillaje
y coordinación de turno. Ingeniería, administración (`P2/P3`), visitas y
limpieza quedan fuera de la nómina de taller. La garita y la recepción de
camiones tampoco entran en esa nómina: se contratan como servicio y se valoran en los
[costes complementarios](costes-fabricacion.md#costes-complementarios-del-cierre).

#### Zona unida de `OP-20` y `OP-60/110`

El cigüeñal limita el plazo por personal, porque sus
[máquinas admiten más](criterio-modelado-evaluacion.md#margen-anual-por-familia).
Con dos personas en cada puesto, la segunda de `OP-20` (un solo torno) no añade
capacidad y `OP-60/110` va justa. Juntas, las cuatro suben la media saturada de cigüeñal de `56,33` a
`57,99 pz/h` (mínimo de `56,05` a `57,36`) con cobertura continua, del reparto
de partida al vigente
(`ensayo-capacidad-reparto-continua-u45.json#/casos/{actual,propuesto}`). No cambian
los puestos ni la nómina. Las
otras uniones ensayadas dieron menos y traer un puesto fijo de culata subía el
riesgo con bajas.

El criterio es aprovechar lo que limita antes de ampliar (Goldratt,
[*The 5 Focusing Steps of the Theory of Constraints*](https://northriverpress.com/wp-content/uploads/2018/01/Free-download-5FS.pdf),
North River Press, pp. 4–5). Birgersson y Eriksson (2022, Universidad de Skövde,
[Volvo Penta](https://www.diva-portal.org/smash/get/diva2:1677187/FULLTEXT01.pdf),
pp. 2 y 72) simulan un `+12 %` con los operarios existentes, sumando varias
mejoras en un montaje manual, y el cuello cambia de sitio; Borikar e Inamdar
(2013, [*IJIERD* 4(1)](https://iaeme.com/MasterAdmin/Journal_uploads/IJIERD/VOLUME_4_ISSUE_1/30420130401005.pdf),
p. 39) quitan en una línea de cigüeñales un operario (de 7 a 6) sin bajar de
`121` piezas por turno. No se ha encontrado un caso medido en planta igual a
este.

#### Ausencias y sustituciones por competencia

El [ensayo saturado de ausencias](../scripts/simulacion/ensayar_ausencias_u45.py)
mide la capacidad con averías, buffers finitos y relevo de lavado activado
(`data/fabricacion/resultados/ensayo-ausencias-u45.json`, claves
`/tolerancia_individual_bajas` y `/casos`). Retira personal de cada grupo y
combina pérdidas en aluminio y en las zonas de cigüeñal. Una dotación efectiva
sostiene la admisión si todas las semillas y familias alcanzan `54,5 pz/h`.
La reserva del `1 %` sobre la media se registra aparte.

Sin sustitución entre grupos, `CUL` y recepción admiten hasta dos bajas
cada uno. La combinación de ambas pérdidas conserva la admisión sin alcanzar
la reserva (`/casos/CUL=2,recepcion_comun=2`). Tapa y lavado necesitan cubrir
la primera baja, al igual que las tres zonas de cigüeñal distintas de la unida.
La unida conserva la admisión y la reserva con una baja y las pierde con dos
(`/casos/CIG_OP20_60_110=1` y `=2`). Una sustitución aislada desde ella deja la
misma dotación efectiva que una baja en esa zona.

El cuadrante de partida aplica primero las reservas del rol con la competencia del
puesto. Después puede pasar personal habilitado de `CUL` a lavado y reasignar
en ambos sentidos entre `CUL` y `REC-AL` o entre `REC-AL` y `TAP`; en cobertura
continua, las pausas de `CUL-03` las cubren relevistas dedicados y `CUL` solo
respalda las ausencias de lavado. En cigüeñal, si las cuatro
personas de la zona unida están presentes, una puede sustituir una baja en otra
zona. Todo el personal de cigüeñal se habilita en `OP-20` y `OP-60/110`; la zona
térmica sigue restringida a cinco personas por equipo. En `OP-20` eso pasa de
`15` a las `52` personas de cigüeñal de la nómina ampliada, `37` más
(`cuadrante-anual-u45.json#/escenarios/cov4_3_ausencias_ampliadas_neta_7_71pct/roles/ciguenal`).
Cada sustitución
reduce en uno la dotación del puesto que cede a la persona. Las coberturas
que dan la misma dotación efectiva consultan el mismo resultado del ensayo.
Se comprueba el conjunto de pérdidas en aluminio y, por separado, el de
cigüeñal. Una combinación sin un contraste favorable se cuenta como riesgo.

Una zona de cigüeñal con más bajas que su tolerancia individual puede recibir
a personal de `CUL`, con estas condiciones:

- Se cede como máximo a dos personas por turno.
- Cada cesión suma una baja en `CUL`. Solo se aplica si aluminio sigue
  sosteniendo la admisión a `54,5 pz/h` en el ensayo de capacidad con esa baja.
- No se cede a quien cubre lavado ni recepción, y se mantiene el relevo de
  lavado.
- Hacen falta 15 personas de culata habilitadas en cigüeñal, cinco por equipo
  (`cuadrante-anual-u45.json#/absentismo_y_polivalencia/matriz_minima_polivalencia/directos_acero/1`).
  Salen de la nómina de culata: no cambian la nómina ni la dotación.

El modelo no limita esa cesión por zona: también cubre `OP-70/80/90`, que
exigiría habilitarlas además en la térmica. Con seis o más por equipo solo se
gana un turno de los `705` en una de las tres semillas, y con una sola cesión por
turno quedan más turnos sin admisión, así que se mantienen cinco por equipo y
dos cesiones.

La formación en `OP-20` y en cigüeñal se estima como gasto inicial único en los
[costes complementarios](costes-fabricacion.md#costes-complementarios-del-cierre), fuera
del coste anual. No hay horas publicadas para habilitar en esta línea; las fija la
empresa. Las horas propias
caben entre el máximo por persona del cuadrante con la nómina ampliada (`1.648 h`,
`#/verificacion_nominativa_por_escenario/cov4_3_ausencias_ampliadas_neta_7_71pct`)
y las `1.774 h` ya pagadas. Para un curso externo solo hay como referencia el
módulo máximo bonificable de `13 €` por participante y hora (presencial, nivel
superior) de la
[Orden TAS/2307/2007, art. 12](https://www.boe.es/buscar/act.php?id=BOE-A-2007-14591),
que no es un precio. Como precedente,
Hopp, Tekin y Van Oyen (2004), «Benefits of Skill Chaining in Serial Production
Lines with Cross-Trained Workers», *Management Science* 50(1), 83–98
([doi:10.1287/mnsc.1030.0166](https://doi.org/10.1287/mnsc.1030.0166)),
estudian modelos sencillos de líneas en serie con trabajo en curso limitado y
ven potencial en formar por zonas solapadas. No tratan bajas ni esta planta.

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
subzonas**: con recorridos enteros culata queda un `0,08 %` por debajo.

La zona unida obliga a recorrer unos `31 m` entre el torno y los centros: es la
mitad que usa el modelo, y la distancia real entre ambos es de `62 m`. Con
cobertura continua, [`ensayar_personal_ciguenal_u45.py`](../scripts/simulacion/ensayar_personal_ciguenal_u45.py)
(`personal-ciguenal-u45.json#/contraste_recorridos` y `#/caudales`) **corrige la
afirmación anterior** de que con todos los recorridos a distancia entera no se
llega a `54,5 pz/h`: los `54,36` de media (`53,96` de mínimo) correspondían al
régimen anterior de ocho oleadas de pausa de `20 min` (commit `3407ea8e`). Con
cobertura continua (`98 %`, recorridos enteros `"planta"`), el reparto vigente
`4+2` alcanza `55,69` de media (`55,31` de mínimo), mientras que a media distancia
reproduce los `57,99 pz/h` (`57,36` de mínimo).

**Decisión en cigüeñal tras la prueba conjunta (`4+3` seleccionado; tornos alternados).**
El ensayo saturado con recorridos enteros (`personal-ciguenal-u45.json#/caudales/matriz`)
evaluó `3+3` como propuesta sin contratar, y la
[prueba conjunta anual](criterio-modelado-evaluacion.md#prueba-conjunta-22-años-simulados)
(`prueba-conjunta-u45.json#/eleccion`) fijó la selección final:

- **Reparto seleccionado (`4+3`, `+1` puesto/turno):** bajo las condiciones
  conjuntas (recorridos enteros, bajas `7,71 %` con competencia térmica,
  preventivo que para máquina y retrabajo `2 %`), tanto `4+2` como `3+3`
  incumplen al `98,0 %` por falta de atención en cigüeñal (principalmente
  `OP-30–50/100`), mientras que **`4+3`** (`4` en `OP-20/60/110` y `3` en
  `OP-30–50/100`) cumple las seis trayectorias (`99,6 %` y `98,0 %`) por encima
  de la cota semanal de `20,9 h`. Al `99,6 %` (disponibilidad normal), `3+3`
  también cumple sin contratar (`35,22–47,41 h`), pero no cubre el caso exigente
  del `98,0 %`. Contratar el puesto adicional eleva la nómina de cigüeñal de
  `52` a `56` personas con el `7,71 %` de ausencias (`+85.382,04 €/año` por `3`
  titulares base en tarifa `6_I` de `28.460,68 €/año`, y **`+113.842,72 €/año`**
  por las `+4` personas enteras en nómina), ya incorporado a [`reparto_u45.py`](../scripts/plantilla/reparto_u45.py)
  y al [cierre presupuestario P08](costes-fabricacion.md#cierre-conjunto-de-u-45-para-v300000)
  (`121.261.167,81 €/año` y `530` personas propias; el contraste emparejado CRN
  en `prueba-conjunta-u45.json#/contraste_crn` confirma `+30,49 h` de ganancia
  media al `98,0 %` y `+6,18 h` de resto mínimo sobre `20,9 h`).
- **Tornos `OP-20-1` y `OP-20-RES` alternados por semanas** (uno produciendo y
  otro preparado, criterio `50:50` de [Plant](https://www.plant.ca/features/155631)
  para equipos con reserva), manteniendo la entrada en servicio del torno de
  reserva en menos de `8 h`. En `3+3` operar dos tornos a la vez caía a
  `48,50 pz/h` de mínimo; con `4+3` un torno rinde `58,00 pz/h` de mínimo frente
  a `57,21 pz/h` con dos.
- **Bajas, cesiones, competencia y relevos (`personal-ciguenal-u45.json#/caudales/bajas` y `#/bajas_y_relevos`):**
  se exige que **quien cambia de zona tenga la competencia del puesto** (incluida
  la habilitación térmica en `OP-70/80/90`, que la regla previa no filtraba; al
  exigirla en `4+2`, los turnos sin admisión suben del `4,79 %` previo al
  `9,93 %` en planta y del `2,28 %` al `7,51 %` en cigüeñal). En el contraste
  de `3+3`, `OP-20/60/110` necesita siempre al menos `3` presentes (con `2+3`
  cae a `37,68 pz/h`), y habilitar el tercer relevista también en `OP-30–50/100`
  reduce el hueco de relevo en ambas zonas al `0,29 %` (`9,33 %` planta /
  `6,82 %` cigüeñal sin admisión). Con **`4+3`** (`#/bajas_y_relevos/4+3`, con
  cota conservadora en bajas) **mejora la admisión de titulares** (`8,49 %`
  planta y `5,91 %` cigüeñal sin admisión; ambas zonas toleran una baja a la
  vez), pero los `3` relevistas/turno (`11` en nómina, `35` en planta) quedan
  ocupados sin relevista libre, dejando el **hueco de relevo en ambas zonas en
  el `6,28 %`** (mejor que el `7,00 %` de `4+2`, pero por encima del `0,29 %`
  de `3+3`).

**Efecto en el año y reparto del trabajo (análisis sobre la base `4+2` congelada).** El año completo con todos los recorridos a
distancia entera sí cumple, con un margen mínimo de `12,94 h`
(`fase2-huecos-u45.json#/casos/recorridos_planta_s20263021`). El peor año coincide con
la mayor cola de cigüeñal de las seis simulaciones de recorridos, mientras que
doblar solo `OP-20` y `OP-60/110` no resta margen. El punto sensible en `4+2` es
`OP-30–50/100`, donde dos personas atendían puestos separados `25 m`.

**Acude la persona libre más cercana.** Es la regla del modelo: las peticiones se atienden
por orden de llegada y cada persona se queda donde termina. Se probó la alternativa de
fijar una persona en `OP-30/40/50` y otra en `OP-100`, con ayuda solo si el puesto propio
no tiene peticiones o falta la compañera, y **se descarta**. Los tres años incumplen, con
hasta `30,07 h` de retraso (`cierre-limitaciones-u45.json#/casos/asignacion_fija_s20263021`).
Como cada persona vuelve a su puesto después de ayudar, anda más: un 7 % en una ventana de
unas 630 h repetida en memoria con las tres semillas, sin guardarla en el almacén.

La zona se organiza con la misma regla tanto en la base `4+2` como con las `3` personas de `4+3`:

- Todas las personas de la zona están habilitadas en los dos puestos y la regla consta en su
  [trabajo estandarizado](https://www.lean.org/lexicon-terms/standardized-work/), junto al
  takt ([MIT](https://ocw.mit.edu/courses/2-854-introduction-to-manufacturing-systems-fall-2016/c6e9d8ffd83375296f821a04e599e55b_MIT2_854F16_ToyotaProdSys.pdf),
  diap. 22). Separarlas crearía
  [islas aisladas](https://www.lean.org/lexicon-terms/isolated-islands/), en las que nadie
  puede ayudar a otro.
- Una revisión de estos modelos
  ([Stecke y Aronson, 1983](https://hdl.handle.net/2027.42/36162), §4.4.2) recoge que
  atender la máquina más cercana es la regla que más máquinas mantiene en marcha y que dos
  personas en común rinden más que cada una con las suyas. Advierte de que el trayecto
  puede restar parte de la ventaja. El modelo es más prudente: envía a la persona más
  cercana, pero respeta el orden de las peticiones.
- Cada máquina avisa de su petición con una señal visible desde el otro puesto. Al atender
  varias máquinas, las tareas de una hacen esperar a otra
  ([Modern Machine Shop](https://www.mmsonline.com/columns/multiple-machine-operationinterference)).

Se mantiene el supuesto de la mitad de la distancia para el año nominal y las `12,94 h`
como resultado desfavorable.

Los núcleos de aseo ahorran trayecto, pero su efecto sobre el caudal no se distingue en la
ventana del ensayo de capacidad.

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

**Preventivo dentro del turno.** Se mantiene aunque pare la máquina. Con todas sus
horas de proceso como paradas, los tres años con menos margen conservan entre
`31,20` y `39,60 h` (`fase2-huecos-u45.json#/casos`, claves `preventivo_*`). En el
ensayo la avería tiene prioridad sobre el preventivo.

Es un preventivo electromecánico, y lo hacen los técnicos de `cov4` con formación
cruzada. El mecánico aprende a desconectar y conectar un motor, y el eléctrico, a
desmontar acoplamientos, como describe
[Reliable Plant](https://www.reliableplant.com/Read/13917/multi-skill-maintenance).
Esa fuente avisa de que la habilidad se pierde si no se practica. Cada técnico
necesita habilitación para las tareas eléctricas y para el bloqueo y etiquetado de
energías (LOTO) antes de intervenir. Limpieza, engrase e inspección básica siguen en
manos del operario, según el mantenimiento autónomo del
[TPM](https://www.leanproduction.com/tpm/).

#### Cobertura de mantenimiento por turno

El reparto asigna mecánico/hidráulico, eléctrico/CNC-PLC y polivalente (con
escalado OEM para inducción, PLC de seguridad e intervenciones de dos personas).
El [ensayo de cobertura](../scripts/plantilla/simular_cobertura_turno_u45.py)
(`buscar_contexto.py --leer data/fabricacion/resultados/cobertura-turno-u45.json --pointer /mantenimiento`)
modela `79` máquinas (`192,5 s` ida/vuelta desde `SUP-01`, `115,48 m`
ponderados) y estima el preventivo sobre **`109` activos** (`79` máquinas,
`28` AGV/AMR físicos y `2` equipos tripulados residuales, excluyendo el
preventivo autónomo de nivel 1 y TUS/CFD). Resultan **`4.223,5 h/año`** en
turno L–V y **`4.944,0 h/año`** fuera de turno, `9.167,5 h/año` en total.
Los tiempos por vehículo son una hipótesis de cobertura. El correctivo de
la simulación se limita a las máquinas; las tareas reales de reparación de los
vehículos y el alcance de apoyo del proveedor no se han consultado a
fabricantes y quedan fuera del alcance digital del TFG.

- **Cola común (`3` intercambiables + preventivo L–V *ex post*):** `A996_base`
  (`1.631,1 h/año` corr., `34,60 %` uso, `0,09 min` espera) y `A980_ZF`
  (`8.106,9 h/año` corr., `72,87 %` uso, `6,07 min` espera).
- **Con especialidades y preventivo L–V en la misma cola (CRN, repartos
  mec./eléc. `50/50`, `70/30`, `100/0`):** `A996_base` cumple el `100,00 %` del
  preventivo con esperas medias de `2,60–5,43 min`. En `A980_ZF`, el correctivo
  (`1,44` puestos) rebasa los `1,29` puestos efectivos de una especialidad y
  provoca diferimiento del `12,58–45,45 %` bajo `correctivo_prioritario_np`
  (`22,18–65,83 min` de espera media) o divergencia (`1.321` fallos pendientes en `100/0`) bajo
  `preventivo_protegido`.

**Preventivo compartido y apoyo externo.** Si mecánico y eléctrico también
hacen preventivo cuando no tienen correctivo, con cobertura continua de las
pausas `10+20+10` mediante los `2` relevistas de mantenimiento de P02 (capaces
de cubrir hasta `6` titulares/turno), las `4.223,5 h` se ejecutan enteras. El
apoyo externo se ensaya como sensibilidad: repara lo que sigue en cola a `1 h` o
`4 h`. Resultados de `A980_ZF` para repartos mec./eléc. `50/50`, `70/30` y
`100/0`:

Con el preventivo compartido las `4.223,5 h` se ejecutan enteras (`0 h`
diferidas) y la espera media de `A980_ZF` es de `25,33 / 30,51 / 57,37 min`
(`96,79 / 96,58 / 95,45 %` de disponibilidad), frente a `22,18 / 28,80 /
65,83 min` si solo el polivalente absorbe el correctivo (que difiere hasta
`1.919,4 h` de preventivo). El apoyo externo a `1 h` baja la espera a
`16,42 / 17,89 / 23,38 min` con hasta `1.125,6 h` externas; a `4 h` apenas
cambia (`70,3 h` como máximo). Claves:
`#/mantenimiento/contraste_misma_cola_especialidades_preventivo/escenarios/A980_ZF/<política>/<reparto>`
y `#/mantenimiento/apoyo_externo_correctivo/escenarios/A980_ZF/respuesta_<1|4>_h/<reparto>`.

No quedan averías pendientes al cierre. La disponibilidad
resultante es `MTTF / (MTTF + espera + desplazamiento + reparación)`. La
reparación activa ya está en el `98,0 %` de entrada y el preventivo en turno no
se suma como parada. En `A996_base` (entrada `99,6 %`) las tres políticas
cumplen el preventivo y quedan en `99,49–99,53 %`.

Los tres mantenedores se sostienen para `A996_base` (con preventivo mayor fuera
de turno). Las `4.944,0 h/año` fuera de turno no entran en esta cola y se ejecutan
en fines de semana, festivos y cierre de agosto vía Bloque 4.4 para no rebasar las
`80 h/año` de horas extra por trabajador (`ET art. 35.2`).

**Conciliación de calendario y refuerzo para `>= 98 %` (`#/mantenimiento/conciliacion_y_refuerzo_disponibilidad`).**
En `705` turnos (`5.640 h` productivas y `3.120 h` no productivas al año), con
cobertura continua los `3` técnicos internos suman **`16.920,0 h` brutas y
netas** (`0,0 h` descontadas por pausas). Con `4.223,5 h` de preventivo
interno L–V, `A996_base` consume `5.854,6 h` (`34,60 %`, `160,3 h` de
desplazamiento) y `A980_ZF` consume `12.330,4 h` (`72,87 %`; `7.561,6 h` de
reparación activa más `545,3 h` de desplazamiento). En `A980_ZF`:

- **Límite matemático del supuesto de desplazamiento:** si los `3,21 min` de ida
  y vuelta se suman sobre los `45,0 min` de `MTTR` contractual, el techo con
  espera nula es **`97,86 %`** (`97,882 %` muestral); ningún refuerzo alcanza
  `98,00 %` sin incluir ese trayecto en el `MTTR` de entrada o mejorar `MTTF`/`MTTR`.
- **Bajo `MTTR = 45 min` total (homogéneo con `MotorEstocastico`, techo `98,00 %`):**
  solo alcanzan `~98,0 %` en todos los repartos (`50/50`, `70/30` y `100/0`)
  `5` técnicos (`1+1+3`) con el preventivo L–V trasladado al Bloque 4.4
  (`97,99–98,01 %`) y `6` técnicos (`1+1+4`) con preventivo interno
  (`98,00–98,02 %`). Con `4` técnicos (`1+1+2`) y traslado se queda en
  `97,81–97,96 %`, y con `3` técnicos y externo a `1 h` en `97,08–97,38 %`
  (`#/mantenimiento/conciliacion_y_refuerzo_disponibilidad/refuerzo_para_98pct/<opción>/con_mttr_45m_incluye_desp_pct`).

**Sensibilidad del régimen de pausas (`#/mantenimiento/comparativa_regimen_pausas_a980`).**
Sin relevistas y con las tres pausas `10+20+10` (`40 min/turno`, `1.410,0 h/año`
descontadas para `3` técnicos; capacidad neta `15.510,0 h`, ocupación `37,75 %`
en `A996_base` y `79,50 %` en `A980_ZF`), una pausa que llega durante una
reparación se aplaza hasta acabarla y se disfruta entera. El preventivo compartido sigue en `0 h`
diferidas y `A980_ZF` baja a `96,37 / 96,10 / 94,23 %` (`35,29 / 41,77 / 87,40 min`
de espera media). Tampoco cambian las opciones mínimas hacia `~98,0 %`: `1+1+3`
con preventivo trasladado (`97,97–98,00 %`) y `1+1+4` con preventivo interno
(`97,98–98,01 %`). El antecedente de una pausa de `20 min` queda en la misma
clave (`antecedente_sin_relevistas_20min`).

Si el cierre de simulación exige sostener `98 %` bajo `A980_ZF`, el refuerzo mínimo
acreditable es **`+2` polivalentes/turno trasladando las `4.223,5 h` de preventivo
al Bloque 4.4**, o **`+3` polivalentes/turno manteniendo el preventivo interno**. Las
tasas empíricas de fallos por especialidad y los plazos contractuales de apoyo
OEM no se han consultado a proveedores y quedan fuera del alcance digital del TFG.

#### Refuerzo adoptado para el plazo (`cov4`)

El [corte anual](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
mantiene cuatro técnicos por turno, un mecánico, un eléctrico y dos
polivalentes, con el preventivo dentro del turno.
La nómina y las taquillas se concilian con el
[cuadrante nominativo](#cuadrante-anual-por-rol) en las claves `/escenarios/cov4`
y `/escenarios/cov4_<ausencia>`. La demanda de
[aparcamiento operativo](../scripts/distribucion_planta/calcular_aparcamiento_operativo.py)
está en `data/distribucion-planta/resultados/aparcamiento-operativo-u45.json`.

#### Manutención

La [intralogística automatizada](intralogistica-automatizada.md) asigna los
flujos repetitivos de almacén `5N` y suministro a línea a `28` AGV/AMR físicos
(`23` activos y `5` en reserva). La nómina de manutención recoge una bolsa
polivalente de **`3` conductores residuales/turno** para los muelles, los
retornables, los residuos, los consumibles y las incidencias. El antecedente
tripulado tenía `19`. Las salidas base de `dimensionar_plantilla.py` y del
cuadrante conservan dos; el [cierre P08](costes-fabricacion.md#cierre-conjunto-de-u-45-para-v300000)
sustituye ese grupo completo por el adoptado.

##### Dos frente a tres conductores

El [contraste](../scripts/plantilla/contrastar_conductores_residuales.py)
(`conductores-residuales-u45.json`, `24` réplicas de `235` jornadas, mismos
camiones para ambas dotaciones) usa el DES aislado de muelles `2 IN + 2 OUT`
([`dimensionar_muelles_des_u45.py`](../scripts/simulacion/dimensionar_muelles_des_u45.py)),
que modela una pausa propia escalonada de `20 min` por conductor (independiente
del régimen de cobertura continua del taller y de las retráctiles de almacén en
[`colas_almacen_u45.py`](../scripts/plantilla/colas_almacen_u45.py), que sí
aplican `10+20+10 min` con relevo compartido).

**Tiempo de cada cita.** Los `39/29 min` de manipulación usados hasta ahora eran
un supuesto sin desglose. Se sustituyen por la descarga de `22` bastidores llenos
y la carga de otros tantos vacíos, con los tiempos por palé medidos en
[Burdzik, Cieśla y Sładkowski (2014)](https://doi.org/10.7307/ptt.v26i4.1356)
para un semirremolque de `13,6 m` (`33` palés: `30,4 min` de descarga y
`38,4 min` de carga) y el recorrido adicional hasta los acopios de `OP-IN` a
`1,5 m/s`. Resultan `70` y `46 min` (`#/citas_manipulacion_min`). La fuente mide
europalés de `181 kg`, no bastidores de hasta `1.000 kg`, por lo que el tiempo
real puede ser mayor. `S-01` y `S-02` se atienden tras cada camión de salida.

**Se adoptan `3` conductores por turno** (`#/decision`). El criterio era no pasar
del `80 %` de uso en el estrés combinado `S4`:

- Con dos, el uso llega al `100 %` y la cola de tareas auxiliares crece sin
  límite. Con tres queda en el `68,5 %`, el p95 de espera de camión es de
  `36,1 min` y los desvíos no llegan al `0,01 %` (`#/escenarios/S4_estres_combinado/intercambio_1a1`).
- La decisión se mantiene con los acopios pegados a la rampa (`86,2 %` con dos),
  sin la bolsa de `1.500 h` (`87,3 %`), con `15 s` de inspección por vacío y con
  `26` bastidores por camión en una recuperación (`73,6 %` con tres). Solo con la
  cita supuesta de `55/45 min` bastarían dos (`71,9 %`).
- El tercero cuesta `+117.322,80 €/año` de nómina con ausencias (`+4` personas) y
  una contrapesada de `20.400 €`.
- Aun con tres, el p95 de las tareas auxiliares en `S4` es de `27,1 min`. No se
  cumpliría una respuesta inferior a `10 min` si alguna cuarentena la exigiera.
  Con `360 min/jornada` de carga extra el uso sube al `76,8 %`.

La bolsa de `1.500 h/año` y las horas de `S-01/S-02` son hipótesis, igual que los
`15 s` de inspección; `S-01/S-02` solo cuentan `2,0 m` de recorrido, porque los acopios de
`OP-OUT` no se han replanteado. El modelo no incluye cruces ni compatibilidad de equipos.

**Un grupo único no ahorra un puesto.** Juntar a los `3` conductores residuales con los `4`
de las retráctiles y dejar `6` llevaría el uso en `S4` al `85,8 %` con tiempos humanos un
`25 %` mayores, y por encima del `90 %` en la recuperación tras un corte, sin contar los
desplazamientos entre muelles y almacenes. El tope es el `85 %`
(cargas de `#/escenarios` y `salvaguardas-retractiles-u45.json#/retractiles`).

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
festivos en agosto y días libres fuera de agosto) quedan fuera de la jornada
efectiva y la pausa está dentro de la presencia de `8 h`. La nómina por rol
incluye el relevo presencial antes de redondear a personas enteras. `SUP-08`
usa esa misma regla para dimensionar taquillas.

**Semana de domingo a viernes y festivos.** Cada día productivo empieza a las
22 h de la víspera con su noche. La planta cierra del viernes a las 22 h al
domingo a las 22 h y cada festivo desde las 22 h de la víspera hasta las 22 h
del festivo. El primer turno del año empieza el 1 de enero a las 22 h y el
último acaba el 30 de diciembre a la misma hora.

- *Respaldo.* Es la semana de los convenios de automoción consultados:
  [Ford España](https://www.boe.es/eli/es/res/2022/09/22/%281%29) (art. 18, años
  2022 a 2024),
  [Iveco Madrid](https://www.bandomovil.com/userFiles/5p/5paphConvenioColectivoIvecoEspaaS.L.CentrodetrabajodeMadrid20242025digital.pdf)
  (art. 22),
  [Gestamp Vigo](https://www.convenioscolectivos.net/wp-content/uploads/2023/01/gestampvigo.pdf)
  e [IAC](https://bop.dpz.es/BOPZ/obtenerContenidoEdicto.do?idEdicto=848702&numBop=265&fechaPub=s%E1bado%2016%20de%20noviembre%20de%202024).
  Son casos concretos, no una estadística del sector. El corte de los festivos
  es el del [convenio de Edscha Burgos](http://bopbur.diputaciondeburgos.es/sites/default/files/private/publicado/bopbur-2026-183/bopbur-2026-183-anuncio-202603980.pdf).
  La ley española no fija qué noche se para.
- *Alternativa descartada.* Reabrir a las 6 h del día siguiente quitaría 8 noches
  (`64 h`), más que el margen de cualquiera de los 59 años de la
  [campaña](criterio-modelado-evaluacion.md#decisión-sobre-una-campaña-de-fiabilidad).
- *Retribución.* El convenio aplicable obliga a un
  [plus de domingos y festivos](costes-fabricacion.md#costes-complementarios-del-cierre).
- *Muelles.* Las [citas](../scripts/distribucion_planta/comprobar_jornada_muelles_u45.py)
  se cuentan desde la apertura, así que su cálculo no cambia. Los camiones
  entran desde el domingo a las 22 h, según el
  [horario adoptado](distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com).
- *Vestuarios, comedor y recepción.* Los relevos siguen a las 6, 14 y 22 h y los
  servicios diurnos, de lunes a viernes. En la apertura no hay turno saliente ni
  en el cierre entrante, de modo que no aparece una punta nueva.
- *Preventivo externo.* El fin de semana sigue dando 48 h seguidas, con el sábado
  completo. Debe acabar a tiempo para abrir el domingo a las 22 h.

**Verificación día a día (`persona × fecha × turno`, `#/verificacion_nominativa_por_escenario`).**
La asignación cubre los `705` turnos con **`0` incumplimientos** en la base,
con tres conductores y en `cov4`. La verificación comprueba competencia en los
relevos, cobertura de pausas, jornada máxima de `1.774 h`, vacaciones y
descansos diario y semanal de al menos `12 h` y `36 h`.

La sustitución entre titulares de `/pausa_indirectos` permite mantener una
competencia disponible, pero reduce los puestos simultáneos. En el escenario
de cobertura continua se sustituye por relevistas adicionales.

**Absentismo del `7,71 %` y matriz mínima de polivalencia (`#/absentismo_y_polivalencia`).**
Las `100` réplicas del cuadrante sortean la ausencia de cada titular y reserva
por día y puesto. Las reservas cubren un turno compatible por día, hasta
`1.774 h` por persona y fuera de su bloque libre más largo. El modelo supone
bajas diarias independientes; las
[largas y las de causa común](#ausencias-fuera-del-sorteo-independiente) se
ensayan aparte.

El riesgo directo mide turnos cuya dotación efectiva carece de respaldo
en el ensayo de capacidad. El bloqueo indirecto mide falta de competencias.
En `cov4`, dos mantenedores presentes pueden cubrir mecánica y eléctrica
con ayuda de los polivalentes. El generador conserva las bajas por especialidad
para simular la capacidad de reparación de cada turno y su efecto en el plazo.

Con `316` personas en `cov4` (ya bajo `4+3`, recorridos enteros y exigencia de
competencia térmica), la cobertura entre grupos reduce del `47,749 %`
al `8,146 %` la proporción de turnos en riesgo directo tras aplicar reservas,
con `0,708 %` de bloqueo indirecto
(`/absentismo_y_polivalencia/cov4/cuadrante_absentismo_con_reserva`). Con la
misma cobertura, el `21,191 %` de los turnos queda por debajo de la referencia
del `1 %`. La cesión de `CUL` a cigüeñal está incluida en esa cobertura
(`.../con_matriz_minima_polivalencia/turnos_riesgo_directos_pct` y
`.../turnos_fuera_reserva_comparacion_pct`). El [contraste anual con bajas](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
mide cómo influyen la secuencia de pérdidas y la recuperación entre turnos en
el plazo.

### Mando durante el turno

El [encargado de producción de Ford en Valencia](https://www.careers.ford.com/en/job/valencia/process-coach-encargado-de-produccion/48560/101993475888)
coordina arranques, cambios de turno e incidencias con los servicios técnicos.
En la [planta de motores de Windsor](https://www.careers.ford.com/en/job/windsor/team-manager-production/48560/102948735248)
Ford atribuye al responsable de producción el seguimiento de estándares y el
desarrollo del equipo. Ninguna de las dos descripciones fija un tamaño de grupo.
El [Lean Enterprise Institute](https://www.lean.org/lexicon-terms/team-leader/)
describe en Toyota un líder de apoyo por cada cinco a ocho trabajadores,
sin puesto productivo fijo, que puede sustituir a operarios y atender paradas.
Su función carece de autoridad disciplinaria. Es el primero en acudir a un aviso de
parada ([The Systems Thinker](https://thesystemsthinker.com/wp-content/uploads/pdfs/210105pk.pdf)).
Cuatro equipos, unas 20 personas, dependen de un
[jefe de grupo](https://www.lean.org/lexicon-terms/group-leader/). Por tanto, el reparto de U-45
por cada diez personas es una hipótesis para comparar con la división física.

El [XX Convenio de SEAT, arts. 94 y 106](https://www.boe.es/buscar/doc.php?id=BOE-A-2022-15862)
distingue entre operarios, portavoz y supervisor. Ajusta el tamaño del equipo
a las tareas y contabiliza el tiempo que dedica el portavoz a su función.
Los [relevos para mantener la instalación en marcha](#descanso-y-rotación-dentro-del-turno)
se acuerdan por separado. Asignar esa cobertura al supervisor de U-45
exigiría identificar quién atiende los avisos mientras ocupa la máquina.

Los convenios españoles que sí acotan el tamaño del grupo describen otra
función. En el [XVIII Convenio de Ford España, art. 37](https://www.boe.es/buscar/doc.php?id=BOE-A-2022-16164)
el jefe de equipo mantiene su puesto y controla de 3 a 15 operarios bajo
un supervisor. En [Renault España, art. 52.K](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-17751)
realiza trabajo manual y dirige de 3 a 8 personas. El
[XV Convenio de Stellantis Zaragoza, art. 45, p. 41 del PDF](https://www.stellantis.com/content/dam/stellantis-corporate/public-disclosures/es/saragoza/15_Convenio_Colectivo_2023-2027_VDEF_NUEVO_ART_45.pdf)
prevé que la pausa la cubra el pausero o quien releva dentro del equipo.
En U-45 se mantiene el relevo específico mientras se compara la supervisión
dedicada. Aplicar una jefatura productiva exigiría medir qué parte del ciclo
queda libre para dirigir al equipo.

El coordinador de la plantilla de partida ejerce la jefatura general en
mañana, tarde y noche. El [organigrama por secciones](mandos-turno.md)
compara los puestos adicionales. En el cambio de turno, quien entrega la
jefatura comunica las paradas, los lotes retenidos, las sustituciones en
curso y las maniobras pendientes. Quien recibe confirma qué responsable
atiende cada aviso abierto.

Durante la pausa del coordinador, el relevista de utillaje y coordinación
asume esa autoridad tras la entrega. La sustitución recíproca del
[cuadrante de partida](../scripts/plantilla/cuadrante_anual_u45.py)
y el líder de célula previsto en la
[matriz de polivalencia](../scripts/plantilla/programacion_turnos_u45.py)
no aportan dos reservas adicionales. Si falta el titular y su sustituto ya
dirige el turno, hace falta otra persona habilitada y libre para relevarlo.

Ante dos avisos simultáneos, cada sección asegura su puesto y comunica el
alcance a jefatura. Si ambas precisan al mismo especialista, jefatura da
prioridad al riesgo para las personas, después a la contención del producto
afectado y por último al plazo. La segunda intervención espera con la
operación afectada detenida si no puede continuar en condiciones seguras.
Calidad conserva la decisión sobre la liberación del lote.

### Relevistas de pausa

Se mantienen separadas las zonas de cigüeñal y la recepción de aluminio
(véase la [polivalencia ampliada](#polivalencia-ampliada-descartada)). El
[cálculo de relevistas](../scripts/plantilla/dimensionar_relevistas_u45.py)
guarda los dos escenarios en
`data/fabricacion/resultados/relevistas-pausa-u45.json`. La referencia
`#/zonas_separadas/totales` requiere **35 relevistas por turno** además de los
90 titulares, con las tres pausas de la
[sección anterior](#descanso-y-rotación-dentro-del-turno). Con la reserva del
7,71 % se añaden **126 personas en nómina** a las 316 de partida. Es una
dotación suficiente bajo los supuestos siguientes, sin demostrar que sea la
mínima posible.

El reparto se consulta en `#/zonas_separadas/grupos/<grupo>`. Cada grupo
indica los relevistas simultáneos en `relevistas_por_turno` y la contratación
adicional en `nomina_reserva_ausencias/personas_nomina`.

- **Aluminio.** Tres relevistas en recepción, quince en culata y lavado y
  cinco en tapa. Requieren respectivamente 11, 52 y 18 personas contratadas.
  Los dos lavados se asignan a relevistas distintos habilitados para las
  cámaras. No se toma a un titular de culata para cubrirlos.
- **Cigüeñal.** Dos relevistas en OP-20/60/110, tres en OP-10/120/130/140
  y uno en cada una de las otras dos zonas, con 7, 11, 4 y 4 personas
  contratadas. El de OP-70/80/90 debe poder asumir la inducción y el horno,
  incluida la gestión de alarmas y de cestas.
- **Servicios.** Dos relevistas y siete personas contratadas en
  mantenimiento. Un relevista y cuatro personas en conductores, en calidad
  y en utillaje con coordinación.
  Se exige autorización para los vehículos, competencia mecánica y eléctrica
  en mantenimiento, habilitación de laboratorio y verificación en calidad
  y capacidad delegada para coordinar el turno en la última pareja.
  Los dos conductores titulares corresponden al antecedente automático.
  El [contraste de manutención](costes-manutencion.md) sustituye únicamente
  ese grupo según la flota elegida.

**Cobertura de manutención en los tres turnos.** En la salida del
[cálculo por alternativa](../scripts/plantilla/costes_manutencion_u45.py),
`casos/<alternativa>/grupos` identifica la secuencia de pausas y los
cuadrantes de relevistas. Los recuentos anuales siguientes indican nómina
sin ausencias y con la reserva del 7,71 % incluida, respectivamente.

| Competencia | Titulares por turno | Relevistas por turno | Nómina titulares | Nómina relevistas |
|---|---:|---:|---:|---:|
| Muelles y auxiliares, antecedente | 2 | 1 | 7 → 7 | 4 → 4 |
| Muelles y auxiliares, adoptado | 3 | 1 | 10 → 11 | 4 → 4 |
| Retráctiles de entrada y terminado, equipo compartido | 4 | 2 | 13 → 14 | 7 → 7 |

Se elige una de las dos primeras filas. Solo si se tripulan las retráctiles
se añade la tercera. Un relevista puede cubrir como máximo tres titulares
y la franja de 344 min no admite cuatro (416 min), por lo que el relevo de
almacén exige dos relevistas por turno; el recorrido entre ENT y PT se mide en
`relevistas-pausa-u45.json#/relevo_almacenes` y cabe en el tiempo reservado,
de modo que se comparte. El relevo de muelles exige habilitación para contrapesada
y el de almacén para retráctil en altura. Los puestos
1 y 2 corresponden a ENT y los puestos 3 y 4 a PT. El redondeo puede absorber
la reserva sin aumentar la nómina. No supone presencia de otro conductor
durante una baja. El aforo de P04 corresponde a la primera fila sin
conductores de almacén; P07 y P08 usan la segunda y la tercera.

**Secuencia.** Cada fila de `secuencia_min_desde_inicio` identifica puesto,
relevista y minutos desde el inicio del turno. Los números de puesto dentro
del grupo son ordinales, independientes de los códigos de operación de la ruta.
Cada salida reserva dos minutos para
llegar desde la zona, dos de entrega previa, cuatro para que el titular
llegue a SUP-08, la pausa, cuatro de vuelta, dos para devolver el puesto
y dos de retorno del sustituto. La marcha del titular se toma del
[relevo escalonado](distribucion-planta.md#relevo-escalonado). El recorrido
local y ambas entregas son hipótesis. En `grupos/<grupo>/recorridos` se
compara el mayor trayecto entre dos titulares de un mismo relevista con los
cuatro minutos de viaje y su holgura. Se usa la distancia completa entre
centroides de las zonas del modelo, sin el factor de subzona contigua, y en
ningún grupo supera lo reservado. Se comprueba lote, estado de ciclo,
alarmas y retenciones antes de autorizar la salida. Si una maniobra no se
puede transferir, el titular sigue hasta dejarla en condición segura.

Cada relevista hace una ronda por pausa: releva sucesivamente a sus
titulares y después toma su propia pausa, sin que nadie lo cubra. Con 16
minutos fijos por salida, en la franja de las pausas caben **tres titulares
por relevista** (`hipotesis/capacidad_titulares_por_relevista`). El tiempo
que sobra a cada relevista se reparte como holgura al final de cada bloque
(`grupos/<grupo>/holgura_por_bloque_relevista_min`). Así sus rondas ocupan
toda la franja. Esa holgura absorbe un retraso en la entrega o una salida
imprevista breve. En las ternas completas es de uno a tres minutos.

Los relevistas entran desfasados respecto del cambio de turno de los
titulares (`hipotesis/desfases_relevistas_min`), de forma cíclica entre
todos los grupos. Así no coinciden con ellos en vestuarios, duchas, tornos
y aparcamiento. Sus rondas quedan dentro de la franja de los titulares a
los que sirven y fuera de los 40 minutos extremos de su propio turno. Entre
dos pausas de un mismo titular pasan como mucho 125 minutos
(`totales/intervalo_max_entre_pausas_min`). En `punta_sup08` se publica
cuántas personas coinciden en pausa como máximo, comparadas con las plazas
por sentada del comedor. Dos salidas simultáneas necesitan dos personas
habilitadas. Si solo hay una, la segunda salida se retrasa.

**Cuadrante y límites.** Se usa el mismo calendario por competencia que para
los titulares. Los siete solapes de diez minutos entre turnos permanecen
en la nómina de partida. Los relevistas no tienen un puesto en entrega
al cambio de turno. Las vacaciones se comprueban en el calendario y no se
descuentan otra vez de la jornada. La reserva se aplica una vez a los
puestos adicionales, sin utilizar para pausas a las reservas existentes.
En `cuadrante_adicional` se verifican turnos completos, jornada, descansos
y días libres suficientes para vacaciones por grupo. Falta asignar las fechas
de disfrute individuales. La programación nominal no deja intervalos sin
cubrir.

**Baja de un relevista.** El titular no sale hasta que el sustituto está en
el puesto. Si falta un relevista, lo cubre primero una persona de su grupo
en día libre. Si no hay, lo cubre una reserva de titulares de la misma
sección habilitada para todos los puestos del grupo, siempre que ese día no
cubra ya a un titular. El sorteo es conjunto para titulares y relevistas,
con la tasa del 7,71 % (`bajas_relevistas`), pero cada población (titulares y
cada grupo de relevistas) tiene su generador con semilla fija, de modo que añadir
personas a un grupo no cambia las bajas de los demás. Con la nómina de partida todos
los grupos tienen turnos con hueco en las réplicas
(`bajas_relevistas/grupos/<grupo>/con_reserva_titulares`): del 1,9 % al
25,9 % de los turnos según el grupo, con más de una cuarta parte en culata y
lavado, y el 50,6 % de los turnos de la planta con algún hueco
(`bajas_relevistas/totales`). Las reservas de titulares casi se agotan con sus
propias bajas. En esos turnos hay que retrasar pausas y no se cumple la
cobertura continua.

**Quién más puede cubrir.** El [ensayo de huecos](../scripts/plantilla/cubrir_huecos_relevistas_u45.py)
(`huecos-relevistas-u45.json`) fija como objetivo, hipótesis de estudio, que
ningún grupo tenga hueco en más del 5 % de los turnos (hipótesis mantenida tras
subir el riesgo directo al `8,146 %` bajo recorridos enteros y competencia
térmica en `cuadrante-anual-u45.json#/absentismo_y_polivalencia/cov4/cuadrante_absentismo_con_reserva`).
Se contrastan también el 10 % y el 1 %. Con las mismas réplicas se compara:

- **Habilitaciones cruzadas sin personal** (`#/solo_cruces`). Entre grupos
  contiguos (REC-AL con culata y con tapa; zonas consecutivas de cigüeñal,
  sin la térmica), 8 personas habilitadas por sentido bajan culata y lavado del
  25,9 % al 20,7 %. No bastan: reparten una reserva que ya está casi agotada.
- **Reserva propia** (`#/objetivos/5.0/reserva_propia`). Para el 5 % hacen
  falta 9 personas más (257.967,10 €/año).
- **Mixta** (`#/objetivos/5.0/mixta_8_por_sentido`). Con 8 habilitadas por
  sentido y personas adicionales solo donde no basta el cruce, bastan 7
  (1 en recepción, 4 en culata y lavado, 1 en tapa y 1 en mantenimiento):
  201.046 €/año. Las 58 habilitaciones efectivas (8 por sentido, o la nómina
  del grupo de origen si es menor) cuestan 14.212–17.267 € una sola vez
  (22,9 h por persona a 10,7–13 €/h de los
  [costes complementarios](costes-fabricacion.md#costes-complementarios-del-cierre);
  no acredita el dominio del puesto). Con 4 por sentido serían 9 personas
  (257.967 €/año).

**Posición en el cierre P08.** La reserva mixta (`+7` personas,
`201.046 €/año`, al igual que las `+4` personas de reserva de mandos,
`129.462 €/año`, en [mandos de turno](mandos-turno.md#bajas-cesiones-y-atención-entre-zonas))
queda documentada como **opción de refuerzo/sensibilidad fuera de la nómina
base cerrada de P08 (`530` personas propias; `509` en la alternativa automática
no adoptada)**, sin contradecir el total de P08. Con ella
ningún grupo pasa del `4,2 %` de turnos con hueco, pero el `25,9 %` de los
turnos de la planta conserva algún hueco, porque once grupos suman sus
probabilidades. Para el 10 % bastan 2 personas (56.921 €/año) y para el 1 %
hacen falta 27 (783.480,48 €/año; `#/objetivos/{10.0,1.0}`). Son resultados de una
búsqueda heurística (parte de la menor reserva común y de la adoptada, reajusta
con la simulación conjunta y retira de una en una), no un mínimo global
demostrado. La propuesta **no está
incorporada** a las 126 personas de reserva ni al cierre P08: supone 7 personas
más (un `5,5 %` sobre `totales/incremento_coste_anual_reserva_eur`) y permanece
como sensibilidad documentada fuera de la base presupuestada.

En el ensayo conjunto vigente (`4+3`, recorridos enteros y competencia térmica),
el `44,5 %` de los turnos tiene alguna cesión y el `8,49 %` no sostiene la
admisión (`personal-ciguenal-u45.json#/bajas_y_relevos/4+3`, frente al `9,93 %`
de `4+2` bajo la misma regla; el `4,79 %` previo sin filtro térmico queda
superado). Hay un hueco de relevista en un grupo cuyas bajas cambian con la cesión
(porque cede o recibe) en el `14,0 %` de los turnos con la nómina de partida y
en el `5,6 %` con la propuesta (`cesion_con_hueco_en_grupo_implicado_pct` en
`#/base/totales` y `#/ausencias_fuera_del_modelo/referencia`).

El [contraste de capacidad y plazo](criterio-modelado-evaluacion.md#cobertura-continua-y-alcance-de-la-comparación)
cubre el taller con las bajas de producción y mantenimiento. El coste
adicional figura en `totales/incremento_coste_anual_reserva_eur`, con el
[encuadre central de 2026](../scripts/fabricacion/calcular_costes_laboral.py),
y se incorpora una sola vez al [cierre P08](costes-fabricacion.md#cierre-conjunto-de-u-45-para-v300000).
Como contraste, `alternativa_2x20` recoge dos pausas de 20 minutos: caben
cuatro titulares por relevista, con 26 relevistas por turno y 406 personas
en nómina por zonas, pero hasta 160 minutos entre pausas.

La [simulación de cobertura por turno](../scripts/plantilla/simular_cobertura_turno_u45.py)
usa el régimen `10+20+10` (`40 min/turno`) y cobertura continua en
`/mantenimiento` (con los `2` relevistas de P02), y propaga las reglas de
`/reglas_turno` a `validacion-sup08.json`, `dimensionado-plantilla.json` y al
reparto informativo de `costes-consolidados-v300000.json`. `/simulaciones_directos`,
`/ausencias_y_sustituciones` y `/recorridos` del mismo JSON conservan el ensayo
histórico de ocho oleadas (`PAUSA_S`, `20 min`); el motor productivo vigente
(`piloto_integrado_u45.py` y `medir_cola_ocupacion_u45.py`) ejecuta únicamente
cobertura continua sin oleadas de pausa de operarios, y el campo
`/reglas_turno/regimen_pausas` distingue ambos alcances por sección. No cambia la nómina
ni los totales, porque el refuerzo adoptado procede del corte anual.

#### Ausencias fuera del sorteo independiente

El sorteo (`programacion_turnos_u45.Ausencias`) admite bajas largas y un
episodio de causa común. No hay datos de duración ni de magnitud, así que
son sensibilidades de estudio sobre las mismas 100 réplicas, con la reserva
mixta propuesta (`huecos-relevistas-u45.json#/ausencias_fuera_del_modelo`):

- **Bajas largas.** La IT es el 82,9 % de las horas de ausencia ampliada del
  ETCL (113,4 de 136,8 h por persona;
  `costes-laboral-v300000.json#/contraste_etcl_no_adoptado/tabla_6044_industria_espana_2025/sumas_anuales_h`).
  Como cota, esa parte se concentra en bajas de 30 o de 90 días abiertos, y
  la tasa marginal del 7,71 % por persona y día (también sobre los días
  trabajados) se conserva exacta. Con 30 días los turnos en riesgo directo de
  titulares suben del 4,63 % al 4,75 %, y hace falta 1 titular más por rol
  directo para volver al objetivo (3 personas, 85.382 €/año); con 90 días bajan
  al 4,12 %, porque las bajas se concentran, y no hace falta ninguno
  (`#/largas_*/titulares_necesarios`). En los relevistas el mayor porcentaje de
  turnos con hueco pasa del 4,2 % al 4,2–4,9 % y la reserva necesaria sigue
  en 7 personas.
- **Causa común.** Un episodio al año de cinco días abiertos (15 turnos, el
  2,1 % del año) con un 10 % o un 25 % de ausencia añadida. Los turnos en
  riesgo directo suben al 6,2 % y al 6,5 %, y hacen falta 1 o 2 titulares más
  por rol directo (85.382 o 170.764 €/año). Los relevistas necesitan 7 u 8
  personas.
- **Calidad, manutención y coordinación.** El caudal no las recoge. Con la
  reserva propuesta, algún puesto queda sin cubrir en el 6,4 %, el 8,7 % y el
  6,1 % de los turnos (en el 1,9 % hay dos o más servicios a la vez) y la
  pareja entera falta en el 0,22 %, el 0,30 % y el 0,19 %
  (`#/referencia/servicios_bloqueados_pct`). Si cada turno bloqueado
  parase la producción las 8 h, cota superior sin dato del efecto real, se
  perderían 39,8 h al año: por debajo del mínimo de las tres semillas de
  contraste (`49,32 h`) pero por encima del mínimo de la campaña de 59 años en
  cobertura continua (`35,24 h`, con `2/59` semillas por debajo de `39,8 h` en
  `fiabilidad-plazo-cobertura-continua-u45.json#/bloque_a_nominal_59`); con
  bajas largas o con el episodio del 10 % serían 31–43 h, y 59,9 h con el del
  25 %, por encima. Se queda en una cota: acoplar estos roles al caudal exige
  modelar su efecto.

Plazo (`plazo-ausencias-u45.json#/casos`, [script](../scripts/simulacion/ensayar_plazo_ausencias_u45.py)):
las mismas tres semillas y el 70 % mecánico del
[corte anual](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos),
con bajas distintas. Las doce trayectorias liberan todos los cupos
(`deficit_liberadas == 0`) y cumplen el criterio (`cumple`); lo que varía es el
margen. Con bajas de 30 días es de 51,1–53,2 h, como con bajas independientes.
Con 90 días dos semillas conservan 50,4–52,9 h y la tercera baja a 16,7 h
(`largas_90_dias_s20261130`, frente a 52,8 h con bajas independientes) por el
retraso de flujo, sin dejar cupos sin liberar. Un episodio del 10 % deja
46,9–50,4 h, con 336 piezas en `ALM-ENT` en una semilla; uno del 25 % deja
6,2–30,2 h con la espera de `ALM-ENT` entre 1.020 y 1.632 piezas, frente a las
300 netas. Tres semillas no dan una probabilidad. El efecto de los titulares
adicionales no se ha repetido en el simulador anual.

La reserva propuesta absorbe el sorteo independiente y las bajas largas: los
relevistas quedan por debajo del 5 % de turnos con hueco (hasta el 4,9 % con 90
días) y el riesgo directo solo supera el objetivo con 30 días (4,75 % frente al
4,63 %). Con un episodio del 10 % los huecos de relevista siguen en el 5,0 %
como máximo, pero el riesgo directo sube al 6,2 % y `ALM-ENT` no cabe en una
semilla; con el del 25 % se superan el 5 % de huecos (6,0 % en culata y
lavado), el riesgo directo (6,5 %) y lo que absorbe `ALM-ENT`, y el margen baja
a 6,2 h, lo que exigiría refuerzo o un plan de contingencia.

#### Polivalencia ampliada descartada

En `#/polivalencia_ampliada/totales` bastarían **32 relevistas por turno y
426 personas en nómina**. Para eso un mismo relevista tendría que cubrir
recepción, culata y lavado, y otro las cuatro zonas de cigüeñal. Ahorra unos
0,34 M€/año (`totales/incremento_coste_anual_reserva_eur`), y los recorridos
cabrían en lo reservado (`grupos/<grupo>/recorridos`). No se adopta porque
empeora la cobertura:

- Ningún titular del cuadrante tiene a la vez CUL, LAV y REC-AL. La reserva
  de titulares no puede cubrir a ese relevista, y su grupo queda con más
  turnos con hueco que culata y lavado por separado
  (`bajas_relevistas/grupos/culata_lavado_recepcion`).
- En cigüeñal solo 15 titulares llevan además la competencia térmica de
  OP-70/80. El grupo único tiene más turnos con hueco que cualquiera de las
  cuatro zonas por separado (`bajas_relevistas/grupos/cig_todas_zonas`).
- Exigiría 72 habilitaciones más. Con las horas medias por habilitación de los
  [costes complementarios](costes-fabricacion.md#costes-complementarios-del-cierre)
  serían 17.600–21.400 € únicos. Esa media no acredita el dominio del puesto.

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

El cuadrante necesita el coste laboral, la validación de `SUP-08` y las
dotaciones del [ensayo de bajas](../scripts/simulacion/ensayar_ausencias_u45.py).
Este último se repite al cambiar la capacidad o el reparto. Desde la raíz, regenerar el catálogo antes de los contrastes de fases y
ejecutar el contraste determinista antes del estocástico (`python -m
simulacion_estocastica.campana` y `python -m simulacion_estocastica` para la
campaña base y la demo sintética):

```powershell
.\scripts\uv.ps1 run --locked python scripts/plantilla/simular_cobertura_turno_u45.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/dimensionar_plantilla.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/cuadrante_anual_u45.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/dimensionar_relevistas_u45.py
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
