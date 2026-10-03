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
