# Dimensionado de la plantilla de la simulación

El cálculo distingue **carga de trabajo**, **dotación simultánea por turno**
y **plantilla total en nómina**. La dotación por turno suma los
[puestos directos](#cobertura-real-por-turno), con `16` en cigüeñal,
y los indirectos tras la
[automatización intralogística](intralogistica-automatizada.md) y el
[refuerzo de mantenimiento](#refuerzo-adoptado-para-el-plazo). La referencia
presupuestaria adoptada mantiene las retráctiles tripuladas y se desarrolla en el
[coste industrial de planta](costes-fabricacion.md#coste-industrial-de-planta-para-v300000).
La [cobertura de pausas](#relevistas-de-pausa) añade relevistas por zonas.
El [cuadrante anual por rol](#cuadrante-anual-por-rol) comprueba la nómina de partida
día a día sobre los 235 días productivos de Tarancón en 2025.

Para estudiar el encaje de la plantilla ampliada, el
[cálculo conjunto](../scripts/plantilla/conciliar_estructura.py)
combina los [mandos](mandos-turno.md), la [ingeniería](ingenieria-planta.md)
y los [servicios generales](servicios-planta.md). En su salida, cada clave de
`/casos` indica la carga de ingeniería, los mandos por turno y la modalidad
de limpieza. El [contraste de presencia](../scripts/distribucion_planta/conciliar_presencia_nomina.py)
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
conducción de la plantilla de taller y se incorpora cada grupo de manutención una sola vez. Las claves
`competencias_p02_sin_conductores` y `competencias_manutencion` identifican
quién puede dar el relevo. Los diez mandos se añaden al taller. El coordinador
ya está incluido. Se contrasta la nómina con la demanda de taquillas del [encaje en planta](distribucion-planta.md#encaje-de-la-plantilla-ampliada)
sumando oficinas y excluyendo la limpieza contratada. Vigilancia, visitas y
personal de la contrata cuentan para presencia, fuera de la nómina propia.

Para presupuestar las retráctiles tripuladas se comparte el relevo entre ENT y
PT, cuyo [recorrido cabe](costes-manutencion.md). La dotación y la nómina del caso
con limpieza externa están en `almacen_tripulado/externa`. Los
aforos de mañana, tarde y noche de `aforo_por_turno` coinciden con ese encaje en ambas
modalidades de limpieza. La contrata presta el servicio previsto con dos
personas por la mañana y una por la tarde y por la noche. Su plantilla real se
desconoce.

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

## Dónde se consultan los resultados

Este documento recoge el método, los supuestos, las decisiones y las reglas. Los
resultados están en `data/fabricacion/resultados/`, dentro del
[almacén SQLite](almacen-datos.md), y cambian al repetir cada cálculo.

| Cálculo | Script | Registro |
| --- | --- | --- |
| Cargas y plantilla de entrada | [`dimensionar_plantilla.py`](../scripts/plantilla/dimensionar_plantilla.py) | `dimensionado-plantilla.json` |
| Dotación por turno y plan de preventivo | [`cobertura_turno.py`](../scripts/plantilla/cobertura_turno.py) | `cobertura-turno.json` |
| Ausencias por competencia | [`ensayar_ausencias.py`](../scripts/simulacion/ensayar_ausencias.py) | `ensayo-ausencias.json` |
| Personal de cigüeñal | [`ensayar_personal_ciguenal.py`](../scripts/simulacion/ensayar_personal_ciguenal.py) | `personal-ciguenal.json` |
| Prueba conjunta | [`ensayar_prueba_conjunta.py`](../scripts/simulacion/ensayar_prueba_conjunta.py) | `prueba-conjunta.json` |
| Años con averías largas y preventivo | [`ensayar_averias_y_preventivo.py`](../scripts/simulacion/ensayar_averias_y_preventivo.py) | `fase2-huecos.json` y `cierre-limitaciones.json` |
| Conductores residuales | [`contrastar_conductores_residuales.py`](../scripts/plantilla/contrastar_conductores_residuales.py) | `conductores-residuales.json` |
| Cuadrante y polivalencia | [`cuadrante_anual.py`](../scripts/plantilla/cuadrante_anual.py) | `cuadrante-anual.json` |
| Relevistas de pausa | [`dimensionar_relevistas.py`](../scripts/plantilla/dimensionar_relevistas.py) | `relevistas-pausa.json` |
| Huecos de relevista | [`cubrir_huecos_relevistas.py`](../scripts/plantilla/cubrir_huecos_relevistas.py) | `huecos-relevistas.json` |
| Plazo con ausencias | [`ensayar_plazo_ausencias.py`](../scripts/simulacion/ensayar_plazo_ausencias.py) | `plazo-ausencias.json` |
| Cobertura sobre las rutas y contrastes | [`dimensionar_cobertura.py`](../scripts/plantilla/dimensionar_cobertura.py) y [`contrastar_fases_atencion.py`](../scripts/plantilla/contrastar_fases_atencion.py) | `cobertura-plantilla.json` y `contraste-fases-atencion.json` |

## Dependencia del emplazamiento

El dimensionado por turno usa la apertura de **5.640 h/año** y el programa de
entradas de las tres familias ([rendimiento](rendimiento-produccion.md)). Los desplazamientos y la
atención compartida requieren la geometría del layout; el calendario individual y
las ausencias dependen del emplazamiento
([UNIDO, caps. V, VI y VIII](https://www.unido.org/sites/default/files/files/2021-02/manual_for_the_preparation_of_industrial_feasibility_studies.pdf);
[NIST, §3.3.1–3.3.2](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=918224);
[VDI 5200 Blatt 1](https://www.vdi.de/mitgliedschaft/vdi-richtlinien/details/vdi-5200-blatt-1-factory-planning-planning-procedures)).
La iteración entre líneas, cobertura compartida por turno y validación espacial
realimenta `SUP-08` y el aparcamiento sin reabrir la localización tras implantar.
La [cobertura por turno](#cobertura-real-por-turno)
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
| Desplazamientos, habilitaciones y reparto | Dimensionar grupos compartidos | Hipótesis del [ensayo por turno](#cobertura-real-por-turno) |
| Calendarios, descansos y relevos | Convertir carga en cobertura por turno | Pausas simuladas y [cuadrante nominativo día a día](#cuadrante-anual-por-rol), también con cuatro mantenedores por turno (`235` días Tarancón `2025`) |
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
entradas de cada familia ya incorporan `η = 0,9906` y la reserva binomial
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

Las cargas por bloque están en SQLite
(`buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /cargas`,
con orígenes `balance-tapa.json`, `ruta-tiempos-ciguenal.json` y
`tiempos-ruta-estudio.json`). El tiempo humano por entrada que las alimenta es:

- **Tapa (`E1` activo ATC):** `90 + 144 + 191,994602 + 20 + 135 s`.
  Los `20 s` de lavado ya son por pieza; la preparación de campaña queda fuera
  por no separar su parte humana.
- **Cigüeñal:** `434 s/entrada` en 14 filas. Incluye `15 s` de atención en
  `OP-80` (cesta de `36`, con `10 s` como sensibilidad) y `30 s` en `OP-140`;
  `OP-95` y preparaciones quedan fuera.
- **Culata:** **`2.260 s-persona/entrada`** de reserva de ciclo más **`300
  s-persona/entrada`** de reglajes amortizados, con `1.500 s` de controles
  íntegramente reservados ([catálogo de fases](rutas-fabricacion.md#catálogo-de-fases-de-atención)).

Las cargas son cotas parciales, no dotaciones por turno. La dotación que rige es
la de la [cobertura por turno](#cobertura-real-por-turno).
`dedicado` y `polivalente_74` son perfiles de contraste
([contraste simétrico](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)).

### Atención en centros dedicados de CUL-01

Los `45` centros `CUL-01` (`8 + 19 + 18` en `CUL-BRUTO`, `CUL-A` y `CUL-CIERRES`)
adoptan la cobertura del reparto por turno, con dos personas
dedicadas a `CUL-03` y los [traspasos en cuna](distribucion-planta.md#traspasos-entre-amarres-de-cul-01)
en la dotación de manutención.

## Roles y plantilla formal de entrada

La salida `/plantilla_entrada` de `dimensionado-plantilla.json` reúne los campos
operativos desde `cobertura-turno.json` y `metodo-humano-sup03.json`. Los
campos de nómina anual (`personas`, `jornada_anual_individual_h`,
`ausencia_no_incluida_en_jornada`) quedan sin valor: la nómina se calcula en el
[cuadrante anual](#cuadrante-anual-por-rol).

### Cobertura real por turno

La dotación adoptada se contrasta en [saturación y calendario completo](criterio-modelado-evaluacion.md#cómo-se-contrasta-el-reparto).

El [reparto por turno](../scripts/plantilla/reparto.py) fija los puestos
directos de cada grupo: producción de culata, lavado, recepción
común de aluminio, tapa y las cinco zonas de cigüeñal (`OP-20/60/110`,
`OP-10/120/130/140`, `OP-30–50`, `OP-90/100` y `OP-70/80`). La recepción
se imputa por mitades a culata y tapa para calcular la nómina. La dotación
indirecta está en `cobertura-turno.json#/resumen_plantilla_turno` y la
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
capacidad y `OP-60/110` va justa. Por eso se unen las dos zonas: con los mismos
puestos y la misma nómina sube la capacidad de cigüeñal. La del reparto adoptado está en
`capacidad-cobertura-continua-p08.json`. Las otras uniones ensayadas dieron menos y traer un
puesto fijo de culata subía el riesgo con bajas.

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

El [ensayo saturado de ausencias](../scripts/simulacion/ensayar_ausencias.py)
mide la capacidad con averías, buffers finitos y relevo de lavado activado
(`data/fabricacion/resultados/ensayo-ausencias.json`, claves
`/tolerancia_individual_bajas` y `/casos`) sobre `20` semillas comunes (igual que
[`ensayar_personal_ciguenal.py`](../scripts/simulacion/ensayar_personal_ciguenal.py)).
Retira personal de cada grupo y combina pérdidas en aluminio y en las zonas de cigüeñal.
Una dotación efectiva sostiene la admisión si el **límite inferior del intervalo de
confianza al `95 %` de la media** (`t` de Student, `IC95_inf`) alcanza `54,5 pz/h` en las
tres familias. Se sustituye así el criterio anterior de la peor semilla (con `3` semillas),
que resultaba inestable al crecer el tamaño muestral y hacía saltar falsamente el riesgo de
turnos por ruido de cola en `OP-20/60/110` sin cambios en la ruta de cigüeñal.
La reserva del `1 %` sobre la media se registra aparte.

Sin sustitución entre grupos, cada uno tolera un número distinto de bajas, que
el ensayo mide grupo a grupo y en combinación. El cuadrante usa esas
tolerancias.

El cuadrante de partida aplica primero las reservas del rol con la competencia del
puesto. Después puede pasar personal habilitado de `CUL` a lavado y reasignar
en ambos sentidos entre `CUL` y `REC-AL` o entre `REC-AL` y `TAP`; en cobertura
continua, las pausas de `CUL-03` las cubren relevistas dedicados y `CUL` solo
respalda las ausencias de lavado. En cigüeñal, `OP-20/60/110` y `OP-90/100` ceden una
persona a otra zona si están completas. Con una baja, `OP-30–50` se queda sin nadie, así que
esa cesión es la primera. Todo el personal de cigüeñal se habilita en `OP-20` y `OP-60/110`; la zona
térmica sigue restringida a cinco personas por equipo. La habilitación en `OP-20`
se amplía así a todo el personal de cigüeñal
(`cuadrante-anual.json#/escenarios/cov4_3_ausencias_ampliadas_neta_7_71pct/roles/ciguenal`).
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
  (`cuadrante-anual.json#/absentismo_y_polivalencia/matriz_minima_polivalencia/directos_acero/1`).
  Salen de la nómina de culata: no cambian la nómina ni la dotación.

Esas personas no van a `OP-70/80`, que exige además la habilitación térmica. Subir a seis o más por equipo apenas
mejora y limitar a una cesión por turno deja más turnos sin admisión, así que se
mantienen cinco por equipo y dos cesiones.

**Relevistas que ocupan un puesto.** Si tras las reservas y las cesiones a una zona de
cigüeñal le faltan más personas de las que tolera, su relevista de pausa ocupa el puesto desde
el principio del turno. Ya está en la planta y habilitado en esa zona, que en `OP-70/80` es lo
que más cuesta encontrar. Por debajo de esa tolerancia sigue dando relevos. Es la función del
relevista en Toyota, cubrir los imprevistos además de las pausas
([Shinka](https://shinkamanagement.com/team-leader-toyota)), y el
[convenio de SEAT](https://seat.ugtficapp.cat/wp-content/uploads/Docus/20%20CONVENIO%20COLECTIVO.html/20%20CONVENIO%20COLECTIVO.html)
(arts. 104 y 106) prevé desplazar las pausas para no parar la producción.

- Nadie pierde su pausa. Quien se queda sin relevo la toma por turnos con sus compañeros y el
  año simulado descuenta esa ausencia, con el camino de ida y vuelta, seguida y no en tres veces.
- El relevista también puede faltar. Se sortea con la misma tasa que los titulares, sin contar
  con su reserva (`cubrir_puestos_ciguenal` en el
  [cálculo de relevistas](../scripts/plantilla/dimensionar_relevistas.py)).
- No se modela que falte un relevista en un turno sin bajas que cubrir. El
  [cuadrante de relevistas](#relevistas-de-pausa) limita esos huecos.
- Los mandos no se cuentan como cobertura. En Toyota el jefe de equipo ocupa el puesto de quien
  falta ([LEI](https://www.lean.org/the-lean-post/articles/is-a-lean-team-leader-a-manager)),
  pero no tiene puesto fijo y lleva de cuatro a seis personas, que no es el
  [reparto de mandos](#mando-durante-el-turno) de esta planta.
- En mantenimiento no se cambia nada: con la disponibilidad base, sus bajas apenas alargan el año.
- Las bajas largas se cubren igual que las cortas. No se ha encontrado un plazo publicado a partir
  del cual las plantas contratan un sustituto, así que no se supone ninguno.

La formación en `OP-20` y en cigüeñal se estima como gasto inicial único en los
[costes complementarios](costes-fabricacion.md#costes-complementarios-del-cierre), fuera
del coste anual. No hay horas publicadas para habilitar en esta línea; las fija la
empresa. Las horas propias caben en el margen entre las horas por persona del
cuadrante con la nómina ampliada
(`#/verificacion_nominativa_por_escenario/cov4_3_ausencias_ampliadas_neta_7_71pct`)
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

En la planta simulada, cada viaje cuesta el camino a pie más corto entre los sitios del operario de
las dos máquinas, a `1,2 m/s`
([`calcular_recorridos_a_pie.py`](../scripts/distribucion_planta/calcular_recorridos_a_pie.py),
`recorridos-a-pie.json`). El sitio de cada máquina sale del plano de implantación, el mismo que usa el
[visor](../visor/README.md). El viaje de los mantenedores sigue siendo uno medio desde `SUP-01`.

**Por dónde se anda.** Por los pasillos, entre los bancos de un bloque y por el frente de las máquinas,
rodeando máquinas y bloques y con `1 m` de paso, la anchura mínima de un pasillo según el
[RD 486/1997](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8669), anexo I.A.5. Cuando el plano
separa dos bloques contiguos `0,2 m` o menos, es holgura de dibujo y se cruza. El suelo libre que
el plano no rotula no cuenta como paso, aunque acorte. Entre `CUL-04` y `CUL-01` lo ocupa un cargador de
vehículos. La norma no prohíbe pisar suelo sin marcar, pero en planta se anda por rutas marcadas y no
se cruzan zonas de acopio
([protocolo de GM](https://www.gm.com/content/dam/company/img/us/en/gmcom/facility/Visitor_Protocol_Guide.pdf),
que se dirige a visitas). No se modelan esperas ni cruces con vehículos.

Para la salida al aseo se supone un trayecto por
persona y turno según las
[rutas del encaje](distribucion-planta.md#núcleos-de-aseos-de-taller), sin tiempo
de uso (`validacion-sup08.json#/cobertura_salidas_aseo`).

**Decisión en culata: cuatro cuadrillas de máquinas contiguas.** Las `41` personas de culata se
reparten así ([`reparto.py`](../scripts/plantilla/reparto.py)):

| Cuadrilla | Máquinas | Personas |
| --- | --- | ---: |
| Norte | `CUL-01-BRUTO` y los cinco centros de `CUL-01-A` más próximos | 7 |
| Sur | Los otros catorce centros de `CUL-01-A` | 8 |
| Cierres | `CUL-01-CIERRES` | 9 |
| Acabado | Bancos `CUL-02` y control `CUL-04` | 17 |

- **Por qué se dividen.** Si las `41` atienden en común todas las máquinas, cruzan la línea entera de
  una petición a otra y ese camino impide sostener la admisión. Con las mismas personas y un tramo
  corto para cada una, sí se sostiene. En las plantas de mecanizado consultadas cada persona tiene
  [sus máquinas asignadas y la célula se dispone para andar poco](https://www.mmsonline.com/articles/evolving-the-surface-grinder).
- **Por qué no tramos menores.** Al partir una cuadrilla en dos, la línea no rinde más y una baja
  pesa más en el tramo pequeño.
- **Si falta alguien, el coordinador reequilibra al empezar el turno.** La primera persona que falte
  sale de Cierres, la segunda de Acabado, la tercera de Norte y la cuarta de Sur, y vuelta a empezar.
  Se deja para el final Sur, que es donde más se nota una falta. Vale también para quien se cede a
  cigüeñal, a lavado o a recepción. Por eso las `41` siguen habilitadas en todas las máquinas de culata, como en la
  [ayuda entre zonas solapadas](https://doi.org/10.1287/mnsc.1030.0166), y el cuadrante las sigue
  contando como un solo grupo.
- **Lo que no recoge el modelo.** Dentro del turno nadie cambia de cuadrilla, aunque otra acumule
  cola, así que el modelo es prudente en eso.

**Decisión en cigüeñal: cinco zonas y tornos alternados.** Los `18` puestos se reparten así (ampliados en `+2` respecto al diseño anterior para sostener la admisión tras incorporar `OP-15` y los `+8 s` de `OP-30` sin añadir máquinas):

| Zona | Personas |
| --- | ---: |
| `OP-15/20/60/110` (`CIG_OP20_60_110`) | 5 |
| `OP-10/120/130/140` | 7 |
| `OP-30–50` | 2 |
| `OP-90/100` | 2 |
| `OP-70/80` | 2 |

- **Por qué `OP-90` sale de la zona térmica.** El rectificado no exige la habilitación
  térmica, y al compartir personas `OP-70` esperaba a que alguien acabara en `OP-90`. Separadas,
  deja de esperar con los mismos puestos.
- **Por qué `OP-30–50` va aparte con dos personas.** Las peticiones se atienden por orden de llegada.
  Con los `+8 s` añadidos en `OP-30` por la reserva axial de hombros y cuatro `GPM320` en `39,2 m`,
  una sola persona no sostiene la admisión (`ensayo-ausencias.json`); dos personas eliminan las
  esperas de atención y además retiran la antigua «isla aislada».
- **Sin personas de más.** El
  [ensayo de personal](../scripts/simulacion/ensayar_personal_ciguenal.py)
  (`personal-ciguenal.json#/caudales/matriz`) compara el reparto elegido (`5+2`, personas en
  `OP-15/20/60/110` y `OP-90/100`) con `4+3` y con `5+3`. `5+2` sostiene la admisión sin
  requerir una persona adicional por turno.
- **Una persona fija en `OP-90` y otra en `OP-100`.** Una sola para las dos tendría que ir y
  volver entre máquinas separadas y la línea se hundiría, así que hacen falta dos aunque
  su carga manual sea baja. Cada una atiende su operación y solo cubre la otra si su compañera
  está de baja o en una pausa sin relevista. Es lo habitual en las plantas de mecanizado
  consultadas: cada persona tiene
  [sus máquinas asignadas y la célula se dispone para andar poco](https://www.mmsonline.com/articles/evolving-the-surface-grinder),
  aunque [pueda ir donde haga falta](https://www.mmsonline.com/articles/a-production-line-takes-shape). El
  [ensayo emparejado](../scripts/simulacion/ensayar_cargadores_puestos_fijos.py)
  (`cargadores-puestos-fijos.json#/resumen` y `#/detalle`) mantiene el plazo con las mismas
  personas y con mucho menos camino. A cambio, `OP-90` espera más a su operario y `OP-100` menos.
  La planta base del modelo ya las atiende así.
- **Qué se pierde con el puesto fijo.** Con la línea saturada, dos personas en común sacan algo más
  de caudal que cada una en su máquina (`cargadores-puestos-fijos.json#/plena_carga_cig_pz_h`). La
  planta elegida sigue por encima de la admisión, pero con una baja sin cubrir en `OP-20/60/110`
  ninguna de las dos formas la alcanza. De eso se encargan las cesiones y el relevista.
- **Con retraso, se ayudan y luego cada una vuelve a su máquina.** Es la ayuda mutua que describe
  Ohno en Toyota ([*Toyota Production System*](https://doi.org/10.4324/9780429273018), 1988,
  p. 25). La señal es la cola de piezas ante una de las dos máquinas: un estudio de
  [reparto de trabajo entre operarios](https://doi.org/10.1287/msom.2.1.49.23263) concluye que
  decidir por la cola quién entra en una máquina compartida mejora la productividad cuando los
  tiempos varían. El coordinador de turno fija el nivel de cola que la activa y la ordena en los
  casos dudosos. No se ha encontrado un valor publicado, así que se ajusta en planta. El modelo no
  incluye esta ayuda: mantiene los puestos fijos también con retraso y no cuenta con ese caudal de
  más.
- **Se cambian el puesto cada semana.** Las dos están habilitadas en ambas máquinas y tienen que
  poder cubrirse, así que alternan `OP-90` y `OP-100` por semanas para no perder práctica en
  ninguna. El periodo es una regla propia, sin fuente, y el modelo no lo distingue porque supone
  el mismo ritmo en las dos personas.
- **Por qué no se añade a nadie en `OP-90/100`.** Lo que esas máquinas esperan cabe en su holgura.
  Las que van justas son `OP-20`, `OP-30–50` y `OP-60/110`. Con la base, sin bajas el margen se
  acerca al de una planta sin averías ni preventivo, así que tampoco se cambian el orden de
  atención, las `16` plazas entre `OP-20` y `OP-30–50` ni las campañas de `48` piezas de
  `OP-60/110`.
- **Bajas.** Lo que aguanta cada zona está en
  `personal-ciguenal.json#/bajas_y_relevos/*/tolerancia_individual_bajas`. El margen del año lo
  consumen unos pocos turnos en los que una zona se queda vacía, casi siempre `OP-70/80`, porque
  casi nadie más tiene la competencia térmica. Se cubren con las cesiones y con
  [su relevista](#ausencias-y-sustituciones-por-competencia), y se exige que **quien cambia de
  zona tenga la competencia del puesto**.
- **Tornos `OP-20-1` y `OP-20-RES` alternados por semanas** (uno produciendo y
  otro preparado, criterio `50:50` de [Plant](https://www.plant.ca/features/155631)
  para equipos con reserva), con la entrada en servicio del torno de
  reserva en menos de `8 h`. Un solo torno rinde más que dos a la vez con las mismas personas.

La [prueba conjunta anual](criterio-modelado-evaluacion.md#prueba-conjunta) compara este
reparto con `3+3` y `4+3`.

**Acude la persona libre más cercana.** Las peticiones se atienden por orden de llegada y cada
persona se queda donde termina. Es la regla de todas las zonas salvo `OP-90/100`, donde cada
persona tiene su puesto. Quien empieza las fases manuales seguidas de una pieza las acaba antes de
atender otra máquina.

**Quien descarga carga antes de irse.** En las máquinas de ciclo automático, si la pieza siguiente ya
espera ahí, la persona la carga en la misma visita aunque haya una petición más antigua. Así se trabaja
al llevar varias máquinas: el servicio de cada una es
[descargar y cargar al acabar el ciclo, y luego se anda a la siguiente](https://kaizen-ju.com/storage/images/files/file_17263202405g9Vt.pdf)
(Groover, *Work Systems*, «Machine clusters»). En los bancos manuales las peticiones van por orden,
porque ahí la fuente no se aplica. Nadie deja su puesto fijo, y quien cubría uno ajeno
vuelve al suyo al terminar la descarga si ya ha vuelto su titular. La regla alarga la espera de las demás
máquinas de la zona, así que en `OP-70/80` se vigila la más larga: una pieza templada tiene
[plazo para el revenido](rutas-fabricacion.md).

La zona se organiza así:

- Todas las personas de una zona están habilitadas en todos sus puestos y la regla consta en su
  [trabajo estandarizado](https://www.lean.org/lexicon-terms/standardized-work/), junto al
  takt ([MIT](https://ocw.mit.edu/courses/2-854-introduction-to-manufacturing-systems-fall-2016/c6e9d8ffd83375296f821a04e599e55b_MIT2_854F16_ToyotaProdSys.pdf),
  diap. 22).
- Una revisión de estos modelos
  ([Stecke y Aronson, 1983](https://hdl.handle.net/2027.42/36162), §4.4.2) recoge que
  atender la máquina más cercana es la regla que más máquinas mantiene en marcha y que dos
  personas en común rinden más que cada una con las suyas. Advierte de que el trayecto
  puede restar parte de la ventaja. Entre `OP-90` y `OP-100` la ventaja se mantiene con la línea
  saturada, pero al ritmo de la admisión no hace falta y solo se anda más, por lo que ahí se
  prefiere el puesto fijo. En las demás zonas el modelo es más prudente que esa regla: envía a la
  persona más cercana, pero respeta el orden de las peticiones.
- Cada máquina avisa de su petición con una señal visible desde el otro puesto. Al atender
  varias máquinas, las tareas de una hacen esperar a otra
  ([Modern Machine Shop](https://www.mmsonline.com/columns/multiple-machine-operationinterference)).

Los núcleos de aseo ahorran trayecto, pero su efecto sobre el caudal no se distingue en la
ventana del ensayo de capacidad.

Si la salida exige relevo, un desplazamiento por turno (`705` turnos/año, sin el
tiempo de uso, que no está medido) ocupa al sustituto en lavado, tratamiento
térmico, laboratorio, taladrado y utillaje. El tiempo por puesto, con y sin
núcleos de taller, está en
`data/distribucion-planta/resultados/validacion-sup08.json#/cobertura_salidas_aseo`.

### Mantenedores y manutención

En el [motor actual](../src/simulador/motor.py),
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

**Preventivo dentro del turno.** Se mantiene y la avería tiene prioridad. Todas las horas de
las máquinas de proceso se cuentan como parada, que es el caso desfavorable, porque los fabricantes
no dicen qué tareas admiten la máquina en marcha ni cuánto duran. Comprobar niveles o fugas puede hacerse
produciendo; vaciar depósitos, ajustar la geometría o abrir hornos y lavadoras exige parar y
consignar ([Haas](https://haascnc.com/content/dam/haascnc/en/service/manual/supplement/english---umc-operator%27s-manual-supplement---2020.pdf),
[Bio-Circle](https://bio-circle.be/docs/htw-ii/htw-ii-max-eco-handleiding-en.pdf),
[Nabertherm](https://nabertherm.com/sites/default/files/noindex/2023-05/M01.1071_English_2022-09.pdf)).

En automoción lo habitual es llevar esas paradas al fin de semana o a turnos sin producción
([GM Toluca, 1995](https://informs-sim.org/wsc95papers/1995_0133.pdf), pp. 882 y 883;
[Honda Canadá](https://www.mromagazine.com/features/maximum-uptime);
[Toyota](https://fm-college.com/wp-content/uploads/2021/02/PM-Imp-at-Toyota-LT.pdf)). Aquí no se
trasladan más horas de las que ya van fuera de turno: con la planta base, no parar las máquinas en
turno apenas cambia el margen (`fase2-huecos.json#/casos`, claves `sin_preventivo_*` frente a
`referencia_*`) y habría que pagar más contrata. Esa comparación
[conserva el preventivo y la tasa de averías](criterio-modelado-evaluacion.md#averías-largas-preventivo-y-retrabajos).
Sigue siendo la primera palanca si la disponibilidad medida baja del `99 %`
([revisión mensual](criterio-modelado-evaluacion.md#refuerzo-de-mantenimiento-adoptado) y
[caso medio al `99 %`](criterio-modelado-evaluacion.md#averías-por-tipo)), y su respuesta en el
suelo contractual del `98 %`, donde no asegura el plazo todos los años, se evalúa en
`averias-por-tipo.json#/escenarios/A980_medidas_preventivo` (`cov4_vent`, separando las paradas
preventivas y la espera organizativa de la disponibilidad técnica `VDI 3423`) y en
`traslado-vacios-alm-pt.json#/reposicion/sensibilidad_a980_medidas_preventivo`.

Es un preventivo electromecánico: las listas de los fabricantes mezclan en la misma
orden tareas mecánicas y eléctricas
([Haas](https://haascnc.com/content/dam/haascnc/service/pm-/PreventiveMaintenanceList_2021updated.pdf),
[SMS Elotherm](https://www.sms-elotherm.com/es/servicio/inspeccion-y-mantenimiento),
[STUDER](https://cdn.studer.com/fileadmin/content_live_2019/www.studer.com/01_pdf/06_customer_care/STUDER_Flyer-Wartung_mit_System_A4_EN.pdf),
[Ecoclean](https://ecoclean-group.us/fileadmin/pdf/ECOCLEAN/SEUS_Service_Training/EN/SEUS_Flyer_Service_Maintenance_EN_2025-04.pdf)).
Por eso todo preventivo, pare o no la máquina, va primero a los dos polivalentes
de cada turno. Los respalda el eléctrico, el menos cargado de averías con el reparto
`70/30`, y el mecánico queda libre para las averías más frecuentes. El correctivo
conserva la prioridad (`ORDEN_TECNICOS` en el [motor](../src/simulador/motor.py)). La máquina
para al acabar su ciclo y cuando ya hay técnico, no antes. Las guías
de indicadores reparten las horas por tipo de mantenimiento y no por oficio
([SMRP](https://smrp.org/learning-resources/smrp-library/best-practices-metrics-guidelines)):
no hay datos publicados del reparto por oficio, y es una limitación del modelo.

**Reparto de las horas del plan.** Las horas anuales están en
`cobertura-turno.json#/mantenimiento/plan_preventivo_estimado` y el año simulado trata cada partida
de una forma:

| Partida | Clave del plan | En el año simulado |
|---|---|---|
| Máquinas, en turno | `horas_proceso_lv_anuales` | Para la máquina y ocupa a un técnico (`disponibilidad_desglose/preventivo_fijado_h`) |
| Vehículos, en turno | `horas_lv_anuales` menos la anterior | Solo ocupa a un técnico (`preventivo_ejecutado_h`) |
| Máquinas, fuera de turno | `horas_proceso_fuera_turno_anuales` | Sin eventos; lo hace la contrata |
| Vehículos, fuera de turno | `horas_fuera_turno_anuales` menos la anterior | Sin eventos; lo hace la contrata |

En `sin_preventivo_*` la primera partida pasa a ocupar solo a los técnicos, en los mismos bloques
generales que la de vehículos, por lo que se suma a `preventivo_ejecutado_h`.

**Perfiles y reparto con proveedores.** El perfil dominante en plantas de mecanizado de
automoción en España es el electromecánico polivalente de turno, para centros CNC, tornos,
rectificadoras, hornos y auxiliares
([VYNE HR](https://vynehr.com/candidatos/empleos/6aa41516fd588484f80e7835/),
[Human Simbio](https://humansimbio.es/electromecanico-de-maquina-herramienta-1824/)).
También se pide un técnico propio de AGV
([Adecco](https://www.adecco.com/es-es/ofertas-trabajo/tecnico-a-de-mantenimiento-y-reparacion-de-agvs-pamplona-iruna-navarra/298d0e9ac249ec6ecc5180a21f822fd3)).

La planta hace la rutina, la primera intervención y la consignación. El fabricante o una
contrata se encargan de:

- la electrónica de potencia y el preventivo anual de la inducción
  ([GH Induction](https://ghinduction.com/es-es/productos-y-servicios/servicios/servicios-soporte/),
  [SMS Elotherm](https://www.sms-elotherm.com/es/servicio/inspeccion-y-mantenimiento));
- la calibración acreditada de la CMM
  ([Hexagon](https://hexagon.com/es/support-success/manufacturing-intelligence/metrology-support/system-maintenance/calibration-and-certification),
  [ZEISS](https://zeiss.co.uk/metrology/services/metrology-care.html));
- los termopares y la calibración de hornos
  ([SECO/WARWICK](https://www.secowarwick.com/en/professional-technical-services/maintenance));
- la geometría y los husillos de las rectificadoras
  ([STUDER](https://www.studer.com/en/customer-care/services/prevention/));
- el software y la navegación de los AGV
  ([AGVs Autocar](https://agvsautocar.com/servicios/)).

El reparto exacto en una planta española no está publicado: es una inferencia. Tampoco hay un
ratio publicado de técnicos por máquina. La plantilla se dimensiona por carga de trabajo, y los
ratios de planificador y supervisor son genéricos
([Reliable](https://reliamag.com/topics/guides/maintenance-staffing-ratios)). Un caso separa
los técnicos de turno, para el correctivo, de un equipo de jornada para lo planificado
([Reliable Plant](http://www.reliableplant.com/Read/32684/the-right-schedule-makes-a-difference));
no es de automoción. IATF 16949 §8.5.1.5 exige TPM con preventivo y predictivo, sin fijar
plantilla.

**Habilitaciones.** Ninguna norma localizada exige un título concreto: es requisito de empresa, con
[Mecatrónica Industrial y Automatización y Robótica Industrial](https://todofp.es/que-estudiar/familias-profesionales/instalacion-mantenimiento/mecatronica-industrial.html)
como referencia de FP. Rigen estas:

- [RD 614/2001](https://www.boe.es/buscar/act.php?id=BOE-A-2001-11881): trabajador autorizado
  o cualificado ante el riesgo eléctrico.
- [RD 1215/1997](https://www.boe.es/buscar/doc.php?id=BOE-A-1997-17824): personal capacitado para
  el mantenimiento con riesgo y formación específica para carretillas, sin carné oficial.
- [NTP 1117](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/32-serie-ntp-numeros-1101-a-1135-ano-2018/ntp-1.117-consignacion-de-maquinas):
  consignación de máquinas.
- [REBT](https://www.boe.es/buscar/act.php?id=BOE-A-2002-18099): las modificaciones de la
  instalación eléctrica las hace una empresa instaladora.
- [RD 115/2017](https://www.boe.es/buscar/act.php?id=BOE-A-2017-1679), sustituido por el
  [RD 1066/2026](https://www.boe.es/buscar/act.php?id=BOE-A-2026-24928) desde el 2027-01-02:
  personal certificado para los circuitos con gases fluorados.

Los cuatro mantenedores de cada turno necesitan formación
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
El [cálculo de cobertura](../scripts/plantilla/cobertura_turno.py)
(`cobertura-turno.json#/mantenimiento`) estima el preventivo sobre máquinas y
vehículos, excluyendo el preventivo autónomo de nivel 1 y TUS/CFD. Los tiempos
por vehículo son una hipótesis de cobertura. El correctivo de la planta
simulada se limita en la base a las máquinas; el de los vehículos entra en los escenarios de
[averías por tipo](criterio-modelado-evaluacion.md#averías-por-tipo). Las tareas reales de reparación de los vehículos y el
alcance de apoyo del proveedor no se han consultado a fabricantes y quedan fuera
del alcance digital del TFG.

El año simulado resuelve la cola de averías por especialidad, con el
desplazamiento integrado en la reparación, y cuenta como parada de máquina el
preventivo en turno. El trabajo fuera de turno se ejecuta en fines de semana,
festivos y cierre de agosto en la partida de mantenimiento externo para no rebasar las `80 h/año` de
horas extra por trabajador (`ET art. 35.2`). Las tasas empíricas de fallos por
especialidad y los plazos contractuales de apoyo OEM no se han consultado a
proveedores y quedan fuera del alcance digital del TFG. La dotación que rige es
la del refuerzo que sigue.

#### Refuerzo adoptado para el plazo

Son cuatro mantenedores por turno. Los registros y scripts identifican esta
dotación con la clave `cov4`.

El [corte anual](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
mantiene cuatro técnicos por turno, un mecánico, un eléctrico y dos
polivalentes, con el preventivo dentro del turno. El cuarto técnico se conserva
como [seguro operativo de arranque](criterio-modelado-evaluacion.md#refuerzo-de-mantenimiento-adoptado)
que reduce el atraso y la espera de mantenimiento ante una planta degradada (sin
garantizar el plazo al `98 %` con averías de `4 h`), revisable tras el primer año
de datos reales. La nómina y las taquillas se concilian con el
[cuadrante nominativo](#cuadrante-anual-por-rol) en las claves `/escenarios/cov4`
y `/escenarios/cov4_<ausencia>`. La demanda de
[aparcamiento operativo](../scripts/distribucion_planta/calcular_aparcamiento_operativo.py)
está en `data/distribucion-planta/resultados/aparcamiento-operativo.json`.

#### Manutención

La [intralogística automatizada](intralogistica-automatizada.md) asigna los
flujos repetitivos de almacén `5N` y suministro a línea a AGV/AMR en la
referencia automática. La nómina de manutención recoge una bolsa polivalente de
**`3` conductores residuales/turno** para los muelles, los retornables, los
residuos, los consumibles y las incidencias. La cobertura por turno lee ese
número de `conductores-residuales.json#/decision` y lo pasa a la plantilla,
el coste laboral, el cuadrante y los cierres.

##### Dos frente a tres conductores

El [contraste](../scripts/plantilla/contrastar_conductores_residuales.py)
(`conductores-residuales.json`, `24` réplicas de `235` jornadas, mismos
camiones para ambas dotaciones) usa el DES aislado de muelles `2 IN + 2 OUT`
([`dimensionar_muelles_des.py`](../scripts/simulacion/dimensionar_muelles_des.py)),
que modela una pausa propia escalonada de `20 min` por conductor (independiente
del régimen de cobertura continua del taller y de las retráctiles de almacén en
[`colas_almacen.py`](../scripts/plantilla/colas_almacen.py), que sí
aplican `10+20+10 min` con relevo compartido).

**Tiempo de cada cita.** La descarga de `22` bastidores llenos y la carga de otros
tantos vacíos (y el intercambio inverso en salida) se calculan con los tiempos
por palé medidos en
[Burdzik, Cieśla y Sładkowski (2014)](https://doi.org/10.7307/ptt.v26i4.1356)
para un semirremolque de `13,6 m` (`33` palés: `30,4 min` de descarga y
`38,4 min` de carga) y el recorrido adicional hasta los acopios en suelo de
`OP-IN` y `OP-OUT` a `1,5 m/s` (`replanteo-op-in.json`,
`conductores-residuales.json#/citas_manipulacion_min`). La fuente mide
europalés de `181 kg`, no bastidores de hasta `1.000 kg`, por lo que el tiempo
real puede ser mayor. `S-01` y `S-02` se atienden tras cada camión de salida.

**Se adoptan `3` conductores por turno** (`#/decision`), condicionados al modelo
base de `S-01/S-02` a `2,0 m`. El criterio era no pasar del `80 %` de uso en el
[escenario de estrés combinado de muelles (`S4`)](distribucion-planta.md#jornada-punta-del-frente-oeste):

- Con dos, el uso llega a la saturación y la cola de tareas auxiliares crece sin
  límite. Con tres se cumple el criterio en la base
  (`#/escenarios/S4_estres_combinado/intercambio_1a1`), con acopios en rampa y
  sin la bolsa de `1.500 h`.
- Con el replanteo de `OP-OUT`, el margen en `S4` queda ajustado: las
  sensibilidades de `15 s` de inspección por vacío en `IN` y `OUT`, recuperación
  a `26` bastidores en `IN`, cargas extra de `180/360 min/jornada` y el
  recorrido interior de `S-01/S-02` en `OP-OUT` (`s01_s02_con_recorrido_op_out`)
  superan el umbral del `80 %` (`#/decision/uso_s4_pct`). Solo con la cita
  supuesta de `55/45 min` bastarían dos.
- El tercero añade nómina y una contrapesada, incluidas en la base de
  [costes](costes-fabricacion.md#coste-industrial-de-planta-para-v300000).
- Aun con tres, las tareas auxiliares en `S4` no cumplirían una respuesta inferior
  a `10 min` si alguna cuarentena la exigiera.

La bolsa de `1.500 h/año` y las horas de `S-01/S-02` son hipótesis, igual que los
`15 s` de inspección; en la base, `S-01/S-02` siguen contando `2,0 m` de paso
directo entre `ALM-PT` y `OP-OUT`, y el efecto de incorporar el recorrido interior
medido en `replanteo-op-in.json#/op_out/recorridos_desde_paso_alm_pt_m` queda
cuantificado en `#/escenarios/S4_estres_combinado/s01_s02_con_recorrido_op_out`
(si se integra en el caso base sin ciclo doble `S-01/S-02`, habría que revisar
el criterio o ampliar dotación). El modelo no incluye cruces ni compatibilidad de
equipos, y los balances dependientes de los tiempos de muelle
(`comprobar_reposicion.py`, `comprobar_salvaguardas_retractiles.py`) quedan
pendientes de re-ejecución al cierre.

**Un grupo único no ahorra un puesto.** Juntar a los `3` conductores residuales con los `4`
de las retráctiles y dejar `6` superaría el tope de uso del `85 %` en `S4` con
tiempos humanos un `25 %` mayores y en la recuperación tras un corte, sin contar
los desplazamientos entre muelles y almacenes
(cargas de `#/escenarios` y `salvaguardas-retractiles.json#/retractiles`).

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

El [cuadrante](../scripts/plantilla/cuadrante_anual.py) y su programación
nominativa ([`programacion_turnos.py`](../scripts/plantilla/programacion_turnos.py),
resultado en `cuadrante-anual.json`) toman el calendario `2025` de Tarancón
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
- *Alternativa descartada.* Reabrir a las 6 h del día siguiente quitaría noches,
  más que el margen de los años de la
  [campaña](criterio-modelado-evaluacion.md#decisión-sobre-una-campaña-de-fiabilidad).
- *Retribución.* El convenio aplicable obliga a un
  [plus de domingos y festivos](costes-fabricacion.md#costes-complementarios-del-cierre).
- *Muelles.* Las [citas](../scripts/distribucion_planta/comprobar_jornada_muelles.py)
  se cuentan desde la apertura, así que su cálculo no cambia. Los camiones
  entran desde el domingo a las 22 h, según el
  [horario adoptado](distribucion-planta.md#jornada-punta-del-frente-oeste).
- *Vestuarios, comedor y recepción.* Los relevos siguen a las 6, 14 y 22 h y los
  servicios diurnos, de lunes a viernes. En la apertura no hay turno saliente ni
  en el cierre entrante, de modo que no aparece una punta nueva.
- *Preventivo externo.* El fin de semana sigue dando 48 h seguidas, con el sábado
  completo. Debe acabar a tiempo para abrir el domingo a las 22 h.

**Verificación día a día (`persona × fecha × turno`, `#/verificacion_nominativa_por_escenario`).**
La asignación cubre los `705` turnos sin incumplimientos en la base
y con cuatro mantenedores por turno. La verificación comprueba competencia en los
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
Con cuatro mantenedores por turno, dos presentes pueden cubrir mecánica y eléctrica
con ayuda de los polivalentes. El generador conserva las bajas por especialidad
para simular la capacidad de reparación de cada turno y su efecto en el plazo.

Con la reserva aplicada, la cobertura entre grupos reduce la proporción de turnos
en riesgo directo y deja un bloqueo indirecto residual
(`/absentismo_y_polivalencia/cov4/cuadrante_absentismo_con_reserva`). La
referencia de comparación es el `1 %` de los turnos. La cesión de `CUL` a
cigüeñal está incluida en esa cobertura
(`.../con_matriz_minima_polivalencia/turnos_riesgo_directos_pct` y
`.../turnos_fuera_reserva_comparacion_pct`). El [contraste anual con bajas](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
mide cómo influyen la secuencia de pérdidas y la recuperación entre turnos en
el plazo.

El riesgo directo cambia a saltos, porque cada dotación cuenta como suficiente o
insuficiente según si el límite inferior del intervalo de confianza al `95 %` de la
media (`IC95_inf` sobre `20` semillas) alcanza `54,5 pz/h`. El porcentaje de riesgo
directo no mide cuánta producción se pierde; eso lo da el contraste anual.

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
[jefe de grupo](https://www.lean.org/lexicon-terms/group-leader/). Por tanto, el reparto
por cada diez personas es una hipótesis para comparar con la división física.

El [XX Convenio de SEAT, arts. 94 y 106](https://www.boe.es/buscar/doc.php?id=BOE-A-2022-15862)
distingue entre operarios, portavoz y supervisor. Ajusta el tamaño del equipo
a las tareas y contabiliza el tiempo que dedica el portavoz a su función.
Los [relevos para mantener la instalación en marcha](#descanso-y-rotación-dentro-del-turno)
se acuerdan por separado. Asignar esa cobertura al supervisor
exigiría identificar quién atiende los avisos mientras ocupa la máquina.

Los convenios españoles que sí acotan el tamaño del grupo describen otra
función. En el [XVIII Convenio de Ford España, art. 37](https://www.boe.es/buscar/doc.php?id=BOE-A-2022-16164)
el jefe de equipo mantiene su puesto y controla de 3 a 15 operarios bajo
un supervisor. En [Renault España, art. 52.K](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-17751)
realiza trabajo manual y dirige de 3 a 8 personas. El
[XV Convenio de Stellantis Zaragoza, art. 45, p. 41 del PDF](https://www.stellantis.com/content/dam/stellantis-corporate/public-disclosures/es/saragoza/15_Convenio_Colectivo_2023-2027_VDEF_NUEVO_ART_45.pdf)
prevé que la pausa la cubra el pausero o quien releva dentro del equipo.
Se mantiene el relevo específico mientras se compara la supervisión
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
[cuadrante de partida](../scripts/plantilla/cuadrante_anual.py)
y el líder de célula previsto en la
[matriz de polivalencia](../scripts/plantilla/programacion_turnos.py)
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
[cálculo de relevistas](../scripts/plantilla/dimensionar_relevistas.py)
guarda los dos escenarios en
`data/fabricacion/resultados/relevistas-pausa.json`. La referencia
`#/zonas_separadas/totales` da los relevistas por turno que se suman a los
titulares, con las tres pausas de la
[sección anterior](#descanso-y-rotación-dentro-del-turno) y la reserva del
7,71 % en nómina. Es una dotación suficiente bajo los supuestos siguientes, sin
demostrar que sea la mínima posible.

El reparto se consulta en `#/zonas_separadas/grupos/<grupo>`. Cada grupo
indica los relevistas simultáneos en `relevistas_por_turno` y la contratación
adicional en `nomina_reserva_ausencias/personas_nomina`.

- **Aluminio.** Los dos puestos de lavado se asignan a relevistas distintos
  habilitados para las cámaras. No se toma a un titular de culata para cubrirlos.
- **Cigüeñal.** Cada zona tiene sus relevistas, salvo `OP-30–50` y `OP-90/100`, contiguas y
  con tres puestos en total, que comparten uno habilitado en las dos. El de OP-70/80 debe poder asumir
  la inducción y el horno, incluida la gestión de alarmas y de cestas.
- **Servicios.** Mantenimiento, conductores, calidad y utillaje con coordinación
  tienen relevistas propios.
  Se exige autorización para los vehículos, competencia mecánica y eléctrica
  en mantenimiento, habilitación de laboratorio y verificación en calidad
  y capacidad delegada para coordinar el turno en la última pareja.
  El grupo de conductores es el de muelles y auxiliares; el
  [contraste de manutención](costes-manutencion.md) añade el de almacén si las
  retráctiles son tripuladas.

**Cobertura de manutención en los tres turnos.** En la salida del
[cálculo por alternativa](../scripts/plantilla/costes_manutencion.py),
`casos/<alternativa>/grupos` identifica la secuencia de pausas y los
cuadrantes de relevistas y la nómina.

| Competencia | Titulares por turno | Relevistas por turno |
|---|---:|---:|
| Muelles y auxiliares | 3 | 1 |
| Retráctiles de entrada y terminado, equipo compartido | 4 | 2 |

La segunda fila solo se añade si se tripulan las retráctiles. Un relevista
puede cubrir como máximo tres titulares y la franja de 344 min no admite cuatro (416 min), por lo que el relevo de
almacén exige dos relevistas por turno; el recorrido entre ENT y PT se mide en
`relevistas-pausa.json#/relevo_almacenes` y cabe en el tiempo reservado,
de modo que se comparte. El relevo de muelles exige habilitación para contrapesada
y el de almacén para retráctil en altura. Los puestos
1 y 2 corresponden a ENT y los puestos 3 y 4 a PT. El redondeo puede absorber
la reserva sin aumentar la nómina. No supone presencia de otro conductor
durante una baja. El aforo del [cálculo conjunto de estructura](../scripts/plantilla/conciliar_estructura.py) corresponde a la primera fila, sin
conductores de almacén; el encaje en planta y la planta completa de referencia usan las dos.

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
cuatro minutos de viaje y su holgura. Se usa el camino a pie más largo entre
las máquinas de sus zonas y, en los almacenes, la distancia entre centros. En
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
imprevista breve.

Los relevistas entran desfasados respecto del cambio de turno de los
titulares (`hipotesis/desfases_relevistas_min`), de forma cíclica entre
todos los grupos. Así no coinciden con ellos en vestuarios, duchas, tornos
y aparcamiento. Sus rondas quedan dentro de la franja de los titulares a
los que sirven y fuera de los 40 minutos extremos de su propio turno. El
intervalo máximo entre dos pausas de un mismo titular está en
`totales/intervalo_max_entre_pausas_min`. En `punta_sup08` se publica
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
los grupos tienen turnos con hueco en las réplicas, sobre todo culata y lavado
(`bajas_relevistas/grupos/<grupo>/con_reserva_titulares` y
`bajas_relevistas/totales`). Las reservas de titulares casi se agotan con sus
propias bajas. En esos turnos hay que retrasar pausas y no se cumple la
cobertura continua.

**Quién más puede cubrir.** El [ensayo de huecos](../scripts/plantilla/cubrir_huecos_relevistas.py)
(`huecos-relevistas.json`) fija como objetivo, hipótesis de estudio, que
ningún grupo tenga hueco en más del 5 % de los turnos. Se contrastan también el
10 % y el 1 %. Con las mismas réplicas se compara:

- **Habilitaciones cruzadas sin personal** (`#/solo_cruces`). Entre grupos
  contiguos (REC-AL con culata y con tapa; zonas consecutivas de cigüeñal,
  sin la térmica). No bastan: reparten una reserva que ya está casi agotada.
- **Reserva propia** (`#/objetivos/5.0/reserva_propia`). Solo personas adicionales.
- **Mixta** (`#/objetivos/5.0/mixta_8_por_sentido`). Con 8 habilitadas por
  sentido y personas adicionales solo donde no basta el cruce, hacen falta menos
  personas. Las habilitaciones son un
  gasto único estimado con los
  [costes complementarios](costes-fabricacion.md#costes-complementarios-del-cierre),
  que no acredita el dominio del puesto.

**Posición en el coste industrial de planta.** La reserva mixta (igual que la reserva de mandos en
[mandos de turno](mandos-turno.md#bajas-cesiones-y-atención-entre-zonas))
queda documentada como **opción de refuerzo/sensibilidad fuera de la nómina
base**. No elimina todos los turnos de la planta con algún hueco,
porque once grupos suman sus probabilidades. Los objetivos del 10 % y el 1 %
están en `#/objetivos/{10.0,1.0}`. Son resultados de una búsqueda heurística
(parte de la menor reserva común y de la adoptada, reajusta con la simulación
conjunta y retira de una en una), no un mínimo global demostrado. La propuesta
**no está incorporada** a la reserva de relevistas ni al coste industrial de planta.

Con el reparto vigente y competencia térmica,
las cesiones entre zonas y los huecos de relevista en los grupos implicados están
en `personal-ciguenal.json#/bajas_y_relevos/4+2` y en
`cesion_con_hueco_en_grupo_implicado_pct` (`#/base/totales` y
`#/ausencias_fuera_del_modelo/referencia` de `huecos-relevistas.json`). Los dos registros miden
la situación antes de que un [relevista ocupe un puesto](#ausencias-y-sustituciones-por-competencia):
dan más turnos sin admisión de los que quedan y no cuentan las pausas que ese relevista deja sin cubrir.

El [contraste de capacidad y plazo](criterio-modelado-evaluacion.md#cobertura-continua-y-alcance-de-la-comparación)
cubre el taller con las bajas de producción y mantenimiento. El coste
adicional figura en `totales/incremento_coste_anual_reserva_eur`, con el
[encuadre central de 2026](../scripts/fabricacion/calcular_costes_laboral.py),
y se incorpora una sola vez al [coste industrial de planta](costes-fabricacion.md#coste-industrial-de-planta-para-v300000).
Como contraste, `alternativa_2x20` recoge dos pausas de 20 minutos: caben
cuatro titulares por relevista, pero pasa más tiempo entre pausas.

La [dotación por turno](../scripts/plantilla/cobertura_turno.py)
fija el régimen `10+20+10` (`40 min/turno`) en `/reglas_turno` y lo propaga a
`validacion-sup08.json`, `dimensionado-plantilla.json` y al reparto informativo de
`costes-consolidados-v300000.json`. El motor productivo ejecuta cobertura continua.

#### Ausencias fuera del sorteo independiente

El sorteo (`programacion_turnos.Ausencias`) admite bajas largas y un
episodio de causa común. No hay datos de duración ni de magnitud, así que
son sensibilidades de estudio sobre las mismas 100 réplicas, con la reserva
mixta propuesta (`huecos-relevistas.json#/ausencias_fuera_del_modelo`):

- **Bajas largas.** La IT es el 82,9 % de las horas de ausencia ampliada del
  ETCL (113,4 de 136,8 h por persona;
  `costes-laboral-v300000.json#/contraste_etcl_no_adoptado/tabla_6044_industria_espana_2025/sumas_anuales_h`).
  Como cota, esa parte se concentra en bajas de 30 o de 90 días abiertos, y
  la tasa marginal del 7,71 % por persona y día (también sobre los días
  trabajados) se conserva exacta (`#/largas_*/titulares_necesarios`).
- **Causa común.** Un episodio al año de cinco días abiertos (15 turnos) con un
  10 % o un 25 % de ausencia añadida. Exige titulares adicionales en los roles
  directos.
- **Calidad, manutención y coordinación.** El caudal no las recoge. El registro
  da los turnos con algún puesto sin cubrir (`#/referencia/servicios_bloqueados_pct`).
  Como cota superior sin dato del efecto real, se supone que cada turno bloqueado
  para la producción 8 h y se compara con el margen de la campaña
  (`fiabilidad-plazo-cobertura-continua.json#/bloque_a_nominal_59`). Se queda
  en una cota: acoplar estos roles al caudal exige modelar su efecto.

Plazo (`plazo-ausencias.json#/casos`, [script](../scripts/simulacion/ensayar_plazo_ausencias.py)):
tres semillas y el 70 % mecánico del
[corte anual](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos),
con bajas largas y con episodios de causa común. Todas las trayectorias liberan
los cupos; lo que varía es el margen y la espera en `ALM-ENT`. Tres semillas no
dan una probabilidad. El efecto de los titulares adicionales no se ha repetido en
el simulador anual.

La reserva propuesta absorbe el sorteo independiente y, en general, las bajas
largas. Con episodios de causa común sube el riesgo directo, y el mayor de los
ensayados desborda además `ALM-ENT` y el objetivo de huecos, lo que exigiría
refuerzo o un plan de contingencia.

#### Polivalencia ampliada descartada

`#/polivalencia_ampliada/totales` calcula una alternativa con menos relevistas:
un mismo relevista cubriría recepción, culata y lavado, y otro las cinco zonas
de cigüeñal. Ahorra coste y los recorridos cabrían en lo reservado
(`grupos/<grupo>/recorridos`). No se adopta porque empeora la cobertura:

- Ningún titular del cuadrante tiene a la vez CUL, LAV y REC-AL. La reserva
  de titulares no puede cubrir a ese relevista, y su grupo queda con más
  turnos con hueco que culata y lavado por separado
  (`bajas_relevistas/grupos/culata_lavado_recepcion`).
- En cigüeñal solo parte de los titulares lleva además la competencia térmica de
  OP-70/80. El grupo único tiene más turnos con hueco que cualquiera de las
  cinco zonas por separado (`bajas_relevistas/grupos/cig_todas_zonas`).
- Exigiría más habilitaciones, con su coste único según los
  [costes complementarios](costes-fabricacion.md#costes-complementarios-del-cierre).

## Integración especificada y ensayo controlado

`/integracion_motor_productivo` está integrado en el [motor](../src/simulador/motor.py).
La planta simulada lo usa con los recorridos entre máquinas y los relevistas de
pausa. Se aplican cuatro reglas contractuales:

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
automático, sin validar por sí solo las rutas de planta ni sustituir las `540`
entradas.

## Cobertura conservadora ejecutada sobre las rutas

`H-RES-01` (`116` puestos instalados) reproduce el determinista de `540` entradas
sin esperas ni WIP final
(`data/fabricacion/resultados/cobertura-plantilla.json#/contraste`). En el
[motor](../src/simulador/motor.py), cuando las fases concilian con el ciclo, la
persona queda libre en automático.

### Contraste con las fases del catálogo

Con tiempo desatendido explícito (`contraste-fases-atencion.json#/escenarios`)
se comparan `dedicado` y `polivalente_74` con el nominal de `540` entradas y se
ensaya retirar una persona en `CUL-01`.

### Ensayos de servicios y límites del cierre

En la [cobertura conservadora](../scripts/plantilla/dimensionar_cobertura.py),
`H-MANT-01` (dos fallos solapados) y `H-TRANS-01` (ráfagas de `4` piezas, demanda
congelada, servicios de `30`, `60` y `120 s`) dan cotas aisladas de mantenedores y
pares de traslado (`cobertura-plantilla.json`) que no se suman a la plantilla
operativa. La [cobertura por turno](#cobertura-real-por-turno)
alimenta la [validación de SUP-08](distribucion-planta.md#validación-de-aforos-aparatos-y-relevo-de-sup-08)
y el [aparcamiento](../specs/especificacion-parcela.md#implantación-exterior).

## Reproducción

El cuadrante necesita el coste laboral, la validación de `SUP-08` y las
dotaciones del [ensayo de bajas](../scripts/simulacion/ensayar_ausencias.py).
Este último se repite al cambiar la capacidad o el reparto. Desde la raíz, regenerar el catálogo antes de los contrastes de fases:

```powershell
.\scripts\uv.ps1 run --locked python scripts/plantilla/contrastar_conductores_residuales.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/cobertura_turno.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/dimensionar_plantilla.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/cuadrante_anual.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/dimensionar_relevistas.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/dimensionar_cobertura.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/catalogar_fases_atencion.py
.\scripts\uv.ps1 run --locked python scripts/plantilla/contrastar_fases_atencion.py
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /cargas/0
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/resultados/dimensionado-plantilla.json --pointer /plantilla_entrada
.\scripts\uv.ps1 run --locked pytest tests/plantilla -q
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py verificar
```
