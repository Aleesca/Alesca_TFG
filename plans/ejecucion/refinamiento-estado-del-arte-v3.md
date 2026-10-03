# Registro de ejecución — Refinamiento V3 del estado del arte

## Plan propietario

[`plans/refinamiento-estado-del-arte-v3.md`](../../plans/refinamiento-estado-del-arte-v3.md)

**SHA-256 del plan al inicio:**
`e64494a78801570b86c0b703556faa665f996dfa4766f1c55e2fe31381385100`

**SHA-256 del plan al cierre:**
`e64494a78801570b86c0b703556faa665f996dfa4766f1c55e2fe31381385100` (coincidente, integridad verificada).

**Orden autorizada:** Mensaje del usuario del 2026-10-03 solicitando
implementar el plan guardado.

## Estado

Cerrado conforme.

## Ejecución

### Paso 1 — Registrar el punto de partida

- [x] Plan identificado y SHA-256 registrado.
- [x] Planes históricos conservados (`refinamiento-estado-del-arte.md` y `refinamiento-estado-del-arte-v2.md`).

### Paso 2 — Revisar el capítulo por subsecciones

- [x] Inspección completa de 2.1 a 2.5 detectando expresiones robotizadas, términos forzados y desequilibrios de párrafo.
- [x] Sustitución sistemática de «manutención» por términos precisos en español estándar («transporte», «manipulación» o «almacenamiento») en todas sus apariciones en el capítulo.
- [x] Eliminación de repeticiones de «documenta» (sustituido por «muestra», «describe», «detalla», «recoge») y «cómputo» (sustituido por «cálculo empírico»).
- [x] Eliminación de repeticiones en la tabla 2.1 (cabecera «Operaciones y recursos descritos» y título «Procesos descritos e implicaciones...»).
- [x] Reequilibrio de párrafos densos (partición coherente en 2.3.2 de transporte/AGV y en 2.3.3 de ley de Little y límites temporales).

### Paso 3 — Resolver los pasajes señalados

- [x] **2.1.1 (Highland Park) y 2.1.2 (Sistemas reconfigurables):** Redacción directa y positiva de lo que refleja la fotografía, eliminando la cautela rebuscada («sin que de ella pueda deducirse...») y conservando los límites objetivos de interpretación. Eliminación de la mención descontextualizada a la «inspección integrada» y reescritura centrada en la arquitectura de etapas paralelas, el desvío de flujo ante paradas locales y el compromiso técnico con la fiabilidad del transporte compartido. Corrección de la coma incorrecta entre sujeto y verbo («Esta trayectoria histórica evidencia»).
- [x] **2.2.1 (Mecanizado de culata, asientos y guías):** Reescritura técnica rigurosa del mecanizado de culata, eliminando la cacofonía «planeado del plano» y sustituyéndola por «fresado de la cara de junta». Descomposición de la oración densa de 71 palabras en oraciones breves y articuladas con conectores («Por un lado... Por otro lado...»). Acotación estricta de las afirmaciones al respaldo documental efectivo de Sandvik Coromant (zonas exigentes en cara de junta para estanqueidad frente a combustión, asientos y guías para tolerancias geométricas y alineación, y taladrado/roscado de fijaciones y conductos como condicionantes del utillaje), suprimiendo detalles no sustentados por la fuente (casquillos sinterizados, pasada única micrométrica y comparativa de desgaste/velocidad). Supresión del párrafo de modelado para simulación por constituir una intrusión metodológica impropia del capítulo 2 (estado del arte). Corrección de la duplicación «productivos productivos» en la introducción de la sección.
- [x] **2.2.2 (Inducción y nitruración):** Aplicación de rayas explicativas (`---como la inducción o la nitruración en apoyos y muñequillas---`) en lugar de paréntesis, y restauración del contraste entre preforma forjada en bruto y preforma premecanizada o con tratamiento térmico.
- [x] **2.2.4 (Ensayos final de línea):** Explicación separada y por sus nombres del ensayo en frío (accionamiento externo, par resistente, presiones) y del ensayo en caliente (arranque, funcionamiento, vibración, temperatura), suprimiendo la oración redundante y robotizada sobre obligatoriedad y equivalencia.
- [x] **Figura 2.6 (Buffer y paradas):** Explicación clara y funcional relacionando la capacidad del buffer con la absorción durante llenado (descarga continuada aguas arriba) y vaciado (alimentación continua aguas abajo), y la propagación de bloqueos y falta de material cuando se rebasa la capacidad.
- [x] **2.3.4 (Estadísticas DES):** Explicación natural de la media continua ponderada en el tiempo (área bajo la curva escalonada dividida por el horizonte) frente a la media observacional discreta por pieza, con magnitudes concretas.
- [x] **2.4.2 y Figura 2.9 (FIG-008):** Redacción completamente desrobotizada del ciclo iterativo de búsqueda y evaluación mediante simulación; ajuste de la anchura de texto del rótulo inferior del retorno en `FIG-008.tex` de 5 cm a 4,2 cm para equilibrar el espaciado derecho.

### Paso 4 — Actualizar las pautas académicas

- [x] Actualización de [`TFG_Memoria/docs/criterios_redaccion_y_decisiones.md`](../../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md) con el convenio de incisos (paréntesis vs. rayas vs. prosa integrada), naturalidad léxica, explicaciones matemáticas claras, equilibrio de párrafos y carácter descriptivo del corpus.
- [x] Actualización de la skill [`.agents/skills/redactar-latex-academico/SKILL.md`](../../.agents/skills/redactar-latex-academico/SKILL.md) aclarando que los patrones del corpus son descriptivos de textos reales y no recursos normativos para forzar imperfecciones.
- [x] Actualización de la guía [`.agents/skills/redactar-latex-academico/references/guia-redaccion.md`](../../.agents/skills/redactar-latex-academico/references/guia-redaccion.md) incorporando las pautas de claridad léxica, convenio de incisos y naturaleza descriptiva del corpus.
- [x] Actualización de [`TFG_Memoria/AGENTS.md`](../../TFG_Memoria/AGENTS.md) vinculando los nuevos criterios y el convenio de incisos.

### Paso 5 — Releer 2.1–2.5 como conjunto

- [x] Lectura integral de 2.1–2.5 verificando continuidad discursiva, precisión técnica y proporción equilibrada de los párrafos.

## Incidencias

Ninguna. Todas las observaciones autorales de `Errores_redaccion_EA.md` y los comentarios específicos en revisión han sido atendidos sin desviaciones de alcance.

## Verificaciones

1. **Compilación canónica:**
   `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`
   Resultado: Código de salida 0, sin errores, sin advertencias de desbordamiento (0 overfull/underfull) y con todas las referencias y citas bibliográficas resueltas.
2. **Inspección visual de páginas renderizadas a PNG (150 dpi):**
   - Página 15 (Highland Park): prosa fluida y natural.
   - Página 19 (Cigüeñal y tratamientos): incisos entre rayas y contraste bien articulado.
   - Página 22 (Tabla 2.1 y ensayos): cabecera precisa sin repetición de «documentados».
   - Página 26 (Buffer y paradas): explicación física clara sin abstracciones confusas.
   - Página 30 (Estadísticas DES): cálculo de medias continuas y discretas transparente y didáctico.
   - Páginas 34 y 35 (Figura 2.9 y diagrama FIG-008): explicación humana y natural del ciclo iterativo de búsqueda y simulación; rótulo de retorno con espaciado derecho corregido.
3. **Integridad del plan:**
   SHA-256 inicial y final idénticos (`e64494a78801570b86c0b703556faa665f996dfa4766f1c55e2fe31381385100`).

## Ejecución posterior — Correcciones de la revisión del 2026-10-03

### Acuerdo en chat y orden autorizada

La respuesta de análisis de este chat propone retirar la afirmación sobre el
incremento del tiempo de ocupación por medición integrada, acotar la síntesis
sobre búsqueda y simulación a los estudios examinados y separar los retoques
posteriores del cierre V3 ya registrado. El autor autoriza esas tres
correcciones con el mensaje «hazlo estos cambios ya y retira la afirmación del
primer punto si no viene en el paper no se pone».

Ese acuerdo en chat es el plan de esta corrección; no se reabre ni se modifica
el plan V3. No hay un archivo de plan nuevo cuyo SHA-256 deba compararse.
La aceptación comprende corregir ambos pasajes, conservar el cierre anterior
y los cambios previos, y comprobar compilación, referencias y maquetación.

### Estado

Cerrado conforme.

### Retoques posteriores que ya existían al comenzar

Las siguientes anotaciones estaban mezcladas con las casillas del cierre
anterior. Se conservan aquí como registro del trabajo previo a esta orden;
no amplían sus verificaciones ni atribuyen a aquellos retoques una autorización
histórica que no estaba identificada. Las afirmaciones sobre tiempo de
ocupación y alcance de la síntesis se corrigen en esta ejecución.

- [x] **2.1.1 (Highland Park) y 2.1.2 (Sistemas reconfigurables):** Redacción directa y positiva de lo que refleja la fotografía, eliminando la cautela rebuscada («sin que de ella pueda deducirse...») y conservando los límites objetivos de interpretación. Eliminación de la mención descontextualizada a la «inspección integrada» y reescritura centrada en la arquitectura de etapas paralelas, el desvío de flujo ante paradas locales y el compromiso técnico con la fiabilidad del transporte compartido. Corrección de la coma incorrecta entre sujeto y verbo. Sustitución de giros retóricos («trayectoria histórica / evolutiva») y formulaciones impropias («coordinar pulmones») por una síntesis directa y precisa («La evolución de estos sistemas productivos muestra...»), sustentada en conceptos canónicos (disposición de conexiones, fiabilidad del transporte y dimensionamiento de almacenes intermedios para absorber perturbaciones) y con transición fluida hacia los procesos de la sección 2.2. Reescritura de la definición de sistemas de fabricación reconfigurables (Koren y Shpitalni) eliminando el texto marcado en rojo y fórmulas robotizadas («plantearon una alternativa intermedia: diseñar la instalación para que...»), presentándola en prosa directa y funcional vinculada a la topología de la línea.
- [x] **2.2.2 (Cigüeñal, tratamientos, acabado y medición):** Aplicación de rayas explicativas (`---como la inducción o la nitruración en apoyos y muñequillas---`) en lugar de paréntesis, restauración del contraste entre preformas y eliminación de la repetición «condición... condiciona». Supresión de frases vacías y citas superfluas sobre estaciones de inspección genéricas. Formulación directa y concisa: el rectificado interactúa de forma directa con la medición en proceso (Marposs FENAR) para regular el avance de máquina hasta la cota requerida, contrastando la eliminación de transferencias con la ocupación de tiempo de ciclo y enlazando de forma natural con la figura 2.4.
- [x] **2.2.3 (Limpieza, calidad y trazabilidad):** Eliminación del calco anglicista «firmas de par frente a ángulo» (propio del atornillado en montaje) y reescritura natural centrada en los controles tras el desengrase de componentes individuales (estanqueidad y ensayos de inserción de casquillos/retenes según Sciemetric). Vinculación directa con la trazabilidad unitaria y el impacto en planta de los retornos por retrabajo o descarte, ajustando la extensión para cerrar limpiamente al pie de página.
- [x] **2.2.4 (Ensayos final de línea y tabla 2.1):** Explicación separada y por sus nombres del ensayo en frío (accionamiento externo, par resistente, presiones) y del ensayo en caliente (arranque, funcionamiento, vibración, temperatura), suprimiendo la oración redundante y robotizada sobre obligatoriedad y equivalencia. Reescritura de la llamada a la tabla 2.1 en prosa continua y directa («La tabla 2.1 resume las etapas analizadas en la fabricación y el montaje del motor...»), eliminando fórmulas retóricas («A modo de síntesis»), justificaciones obvias y declaraciones robotizadas sobre fuentes citadas e «interpretación de ingeniería de sus dependencias».
- [x] **2.3 (Introducción a diseño y evaluación de la planta):** Reescritura completa del párrafo introductorio eliminando generalidades abstractas («la cadena anterior debe transformarse...», «descartar insuficiencias evidentes», «frontera de análisis e indicadores comunes»). Estructuración técnica articulada en dos niveles: el cálculo estático/nominal frente a la demanda (*takt time*, máquinas mínimas) y la necesidad de simulación de eventos discretos para abordar la variabilidad dinámica (averías, transporte, bloqueos, desabastecimientos y dimensionamiento de almacenes intermedios y reglas de control según Miller y Pegden).
- [x] **2.3.3 (Desacoplo, buffers y disponibilidad):** Explicación clara y funcional relacionando la capacidad del buffer con la absorción durante llenado (descarga continuada aguas arriba) y vaciado (alimentación continua aguas abajo), y la propagación de bloqueos y falta de material cuando se rebasa la capacidad (Figura 2.6). En la formulación de disponibilidad intrínseca a largo plazo, sustitución del calco ambiguo «Esta razón» por el término matemático propio en español «Este cociente».
- [x] **2.4 (Introducción a enfoques actuales):** Sustitución de la fórmula pomposa («principales contribuciones contemporáneas») por una presentación directa de los «últimos avances en estos campos» y del alcance de sus comprobaciones empíricas.
- [x] **2.4.2 y Figura 2.9 (FIG-008):** Reescritura del párrafo sobre búsqueda y simulación, sustituyendo oraciones abstractas y yuxtapuestas por una explicación clara de la complejidad combinatoria en la asignación de buffers, la evaluación dinámica mediante simulación, la limitación impuesta por el presupuesto computacional y la naturaleza de la solución como compromiso de diseño frente a un óptimo global no garantizable. Redacción completamente desrobotizada del ciclo iterativo de búsqueda y evaluación mediante simulación; ajuste de la anchura de texto del rótulo inferior del retorno en `FIG-008.tex` de 5 cm a 4,2 cm para equilibrar el espaciado derecho.
- [x] **2.4.3 (Cálculo de cargas e intralogística con AGV):** Unificación del cierre del apartado de Papa y Panico, eliminando la duplicación interna inmediata entre exclusión de averías/despacho dinámico y limitación bajo perturbaciones/estrategias de despacho. Redacción concisa y equilibrada entre la aportación del cálculo dinámico y la asunción de un régimen determinista sin paradas por avería.

### Actuaciones de esta corrección

- Se recupera íntegro el registro de cierre V3 de `HEAD` y se separan las
  ampliaciones posteriores en esta entrada, identificada por su orden actual.
- En 2.2.2 se retira la frase que atribuye a la medición integrada un aumento
  del tiempo de ocupación. Se conserva la descripción documentada de la
  medición durante el rectificado y su cita.
- En 2.4.2 se sustituye la generalización sobre inexistencia de soluciones
  analíticas por una síntesis expresamente referida a El Ahmadi y El Abbadi y
  a Urnauer y sus coautores, conservando la diferencia entre comparar
  alternativas y demostrar optimalidad global.
- El contraste y los límites de las fuentes se mantienen en el
  [registro bibliográfico propietario](../../TFG_Memoria/docs/plan_fuentes.md#contraste-de-las-correcciones-autorales-del-2026-10-03).

### Incidencias y conservación del trabajo

Al comenzar había cambios sin commit en el capítulo, el preámbulo, la
convención editorial y los registros de ejecución. Se conserva ese trabajo,
incluidos los ajustes de pies presentes al inicio de esta orden. El cierre
histórico de V3 se conserva literalmente; las fuentes y evidencias nuevas
se enlazan desde sus registros propietarios.

### Verificaciones

- Compilación canónica desde `TFG_Memoria/` con
  `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`: código de
  salida 0, 41 páginas, sin avisos, desbordamientos ni referencias ausentes.
- Inspección visual de las páginas físicas 19, 33 y 34, renderizadas a
  120 dpi: pasajes corregidos y figura 2.9 legibles, sin defectos de
  maquetación.
- Texto extraído del PDF: retiradas tanto la afirmación de incremento del
  tiempo de ocupación como la generalización de inexistencia de soluciones
  analíticas cerradas.
- Comparación con el inicio de esta orden: el capítulo solo cambia en los
  dos pasajes autorizados; se conservan sus etiquetas y claves bibliográficas.
  El preámbulo, la convención de atribución y el registro de simplificación
  de citas conservan sus SHA-256 iniciales.
- El bloque del cierre histórico V3 coincide byte a byte con el conservado
  en `HEAD`; las nueve anotaciones posteriores se mantienen fuera de él.
- Diff revisado, enlaces locales comprobados y `git diff --check` correcto.

SHA-256 del plan V3 al comenzar esta corrección:
`e64494a78801570b86c0b703556faa665f996dfa4766f1c55e2fe31381385100`.

SHA-256 del plan V3 al cerrar esta corrección:
`e64494a78801570b86c0b703556faa665f996dfa4766f1c55e2fe31381385100`
(coincidente; plan conservado íntegro).
