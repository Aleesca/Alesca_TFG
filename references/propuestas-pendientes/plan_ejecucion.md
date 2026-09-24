# Plan de ejecución del TFG de planta de motorización

Versión documental: 1.1 · Fecha: 2026-09-21 · Horizonte: un semestre de 18 semanas.

**Título:** Diseño y optimización de la capacidad y la distribución en planta para el mecanizado y montaje de motores de combustión mediante simulación de eventos discretos.

Este plan desarrolla la [propuesta vigente para el tutor](propuesta_tfg_planta_motorizacion.md) y aplica la [especificación metodológica](especificacion_metodologica.md), que prevalece en decisiones técnicas. Las ocho fases están pendientes de ejecución. La preparación de la documentación no acredita la realización del prototipo, la obtención de datos, la revisión del tutor ni la validación de modelos.

## Organización y dependencias

El estudiante mantendrá los datos, modelos y registro de decisiones; el tutor revisará alcance e ingeniería de procesos en los hitos indicados. Un agente posterior deberá leer primero la especificación, comprobar los artefactos existentes y continuar desde el último hito con evidencia, sin asumir que una fecha prevista equivale a trabajo completado.

| Fase | Semanas | Dependencia principal | Hito |
| --- | --- | --- | --- |
| 1. Prototipo trazador | 1–2 | Especificación | Un KPI de extremo a extremo con datos sintéticos |
| 2. Caso de estudio | 3–4 | Contrato de datos inicial | Caso y escenarios congelados para ingeniería |
| 3. Ingeniería de procesos | 5–7 | Producto y frontera del caso | Rutas revisadas por el tutor |
| 4. Estaciones y capacidad | 8–9 | Rutas y recursos compatibles | Alternativas nominales verificadas |
| 5. Layout y manutención | 10–11 | Capacidad y huellas de recursos | Diseños completos geométricamente viables |
| 6. Criba estocástica en Python | 12–13 | Diseños y parámetros versionados | Ganador provisional o dos empatados |
| 7. Modelo avanzado en Simio | 14–16 | Finalistas y contrato estable | Contraste y modelo detallado verificados |
| 8. Experimentos y cierre | 17–18 | Modelos verificados | Conclusión y paquete reproducible |

Al cerrar cada fase se registrarán entradas, versiones, entregables, comprobaciones, decisiones pendientes y fecha de revisión. Las correcciones de fases anteriores se versionarán y se repetirán solo las comprobaciones afectadas. La redacción de la memoria y el archivo de fuentes acompañarán a todo el semestre.

## Fase 1 — Prototipo trazador (semanas 1–2)

**Propósito:** comprobar pronto que operaciones, estaciones, layout, buffer y simulación pueden intercambiar datos y producir un indicador reproducible.

**Entradas:** especificación y un caso sintético mínimo expresamente etiquetado. No depende de JATO ni de haber consultado `Trabajo_procesos`.

**Trabajo:** en la semana 1 se fijarán esquema inicial, unidades e identificadores y se preparará una ruta pequeña con precedencias, recursos elegibles, coordenadas y un buffer. En la semana 2 se conectará a una simulación Python mínima, se exportarán ejecuciones y KPI y se repetirá una corrida desde el manifiesto. El diseño podrá ser fijo; todavía no necesita optimización completa.

**Entregables:** paquete CSV/JSON de prueba, lector con validaciones esenciales, simulación mínima y guía breve para reproducir producción aceptada u otro KPI definido de extremo a extremo.

**Aceptación:** claves y unidades válidas, ruta acíclica, balance manual coincidente y mismo resultado determinista al repetir. Un cambio de entrada debe propagarse hasta el KPI esperado. Ningún dato sintético se presentará como dato industrial.

**Salida y contingencia:** congelar contrato v0.1 y registrar lagunas. Si falla el intercambio, reducir el número de operaciones hasta resolverlo, conservando todos los eslabones del recorrido. Comprobar tempranamente acceso y licencia de Simio; registrar cualquier impedimento para la fase 7.

## Fase 2 — Caso de estudio (semanas 3–4)

**Propósito:** definir qué motor fabrica la planta, cuánto produce, dónde se ubica y qué compra.

**Entradas:** contrato inicial y fuentes accesibles, incluida la dependencia futura de JATO.

**Trabajo:** en la semana 3 se seleccionará el motor representativo y se documentará la derivación del volumen central y la lista de materiales. Se construirán la shortlist de 3–5 ubicaciones y los criterios AHP. En la semana 4 se calcularán prioridades, consistencia y sensibilidad de pesos, y se fijarán frontera *make-or-buy*, calendario y escenarios bajo/base/alto.

**Entregables:** ficha del caso, matrices y ranking AHP, sensibilidad, escenarios de demanda y registro de procedencia de parámetros. Se explicará la asignación de demanda a la planta, sin equiparar automáticamente ventas de mercado y capacidad necesaria.

**Aceptación:** ranking consistente conforme a la especificación, datos etiquetados por procedencia y escenarios base, bajo y alto trazables. En ausencia de banda de demanda se utilizará 80/100/120 %. Se documentará la decisión de emplazamiento si el ranking cambia al variar pesos.

**Salida y contingencia:** caso v1 para ingeniería y revisión de alcance con el tutor. Si falta demanda central verificable, proponer un escenario explícito para revisión y limitar las conclusiones; no atribuirlo a JATO. Una carencia de fuente no se ocultará con valores de los antecedentes.

## Fase 3 — Ingeniería de procesos (semanas 5–7)

**Propósito:** establecer las alternativas técnicas sobre las que podrá decidir la optimización.

**Entradas:** motor, lista de materiales y frontera definidos; fuentes técnicas por operación. La [nota del trabajo de referencia](antecedente_trabajo_procesos.md), contrastada mediante `nlm-skill` el 2026-09-21, aporta el antecedente y sus limitaciones, pero no datos para las rutas del motor.

**Trabajo:** semana 5, rutas de bloque y culata; semana 6, cigüeñal, montaje y ensayo; semana 7, integración y revisión. Para cada ruta se identificarán precedencias, alternativas compatibles, tiempos y preparaciones, inspección, requerimientos de recursos y puntos de desacoplamiento. Se documentará qué exige equipo dedicado y qué admite uso compartido o paralelo. Si compartir exige cambios de herramienta, reglajes o cambios de utillaje, estos se incorporarán antes de comparar la alternativa.

**Entregables:** tablas de operaciones, precedencias y compatibilidad, fichas de recursos, balances de materiales y lista de supuestos o lagunas de evidencia.

**Aceptación:** grafos acíclicos, cantidades consistentes con la lista de materiales y cada alternativa operación–máquina sustentada. La revisión del tutor quedará registrada con observaciones y resolución; no se marcará aceptada por una revisión automática.

**Salida y contingencia:** rutas v1 revisadas. Si faltan tiempos fiables, etiquetarlos como escenarios y estudiar rangos; si falta evidencia de compatibilidad, excluir la alternativa hasta resolverla. Reducir detalle de operaciones secundarias solo con justificación y registro del efecto.

## Fase 4 — Estaciones y capacidad (semanas 8–9)

**Propósito:** generar alternativas nominalmente factibles de estaciones y recursos.

**Entradas:** rutas revisadas, calendario, demanda, tiempos, preparaciones y límites de recursos.

**Trabajo:** semana 8, cálculo de takt y cotas manuales de capacidad, definición del método de dimensionamiento y asignación y construcción de una referencia factible con reglas documentadas; semana 9, asignación a estaciones, recursos paralelos, redundancia y buffers candidatos. La secuenciación se incluirá únicamente cuando sea necesaria para representar recursos compartidos. Registrar formulación, parámetros, criterio de parada, presupuesto de cálculo y función económica nominal.

**Entregables:** formulación, casos pequeños comprobables a mano, diseños identificados y resultados del método elegido. Cada diseño conservará asignación, cantidades de equipos y costes nominales.

**Aceptación:** restricciones y compatibilidad verificadas de forma independiente, capacidad nominal suficiente para el escenario objetivo y concordancia con casos pequeños. No se confundirá factibilidad nominal con servicio estocástico ni se afirmará optimalidad sin una prueba proporcionada por el método elegido.

**Salida y contingencia:** conjunto acotado de candidatos para layout. Si ninguno es factible, distinguir contradicción de datos, límites demasiado estrechos y búsqueda no concluida antes de ampliar recursos o revisar supuestos.

## Fase 5 — Layout y manutención (semanas 10–11)

**Propósito:** convertir las asignaciones en configuraciones físicas y logísticas comparables.

**Entradas:** candidatos de capacidad, huellas de recursos, flujos de materiales, restricciones de acceso y alternativas de transporte.

**Trabajo:** semana 10, SLP y layout de bloques con metaheurística restringida; semana 11, detalle de áreas críticas, posiciones y capacidades discretas de buffers y configuraciones híbridas de transportadores, AGV/AMR y trenes logísticos. Elegir y justificar la metaheurística concreta y su presupuesto antes de comparar resultados. Mantener coherencia entre ambos niveles geométricos.

**Entregables:** layouts versionados, red de recorridos, flujos-distancias, capacidades y reglas de manutención, partidas de inversión y operación diferenciadoras.

**Aceptación:** ausencia de solapes, pasillos y accesos respetados, recorridos transitables y distancia/coste de flujo calculables. Buffers y equipos de transporte deberán caber físicamente y pertenecer a alternativas definidas.

**Salida y contingencia:** diseños completos para simulación. Un detalle inviable obliga a revisar bloques o capacidad; no se corregirá solo en la animación. Si el número de combinaciones es excesivo, acotar candidatos con criterios previos y registrar qué se descarta.

## Fase 6 — Criba estocástica en Python (semanas 12–13)

**Propósito:** filtrar diseños por cumplimiento de demanda y ordenar los viables por TCO anual relevante.

**Entradas:** diseños completos, distribuciones de proceso, MTBF/MTTR y transporte, calendario y costes versionados.

**Trabajo:** semana 12, completar SimPy, inicialización estabilizada y medición de un año, políticas de fallos, bloqueo y transporte; semana 13, ejecutar la criba con semillas comunes y flujos separados. Definir antes de correr los KPI principales, métodos de intervalos, tamaños de lote, tolerancias absolutas excepcionales y presupuesto máximo.

**Entregables:** modelo agregado, manifiestos, resultados por réplica, intervalos al 95 %, ranking por servicio y TCO e informe de alternativas descartadas. Conservar también la referencia de la fase 4.

**Aceptación:** al menos 30 réplicas por diseño y escenario evaluado y semianchura relativa ≤ 5 % para los indicadores principales, con las excepciones documentadas en la especificación. Comprobar conservación y extremos: sin fallos, buffer nulo/amplio, fallo crítico, transporte degradado y capacidad insuficiente.

**Salida y contingencia:** ganador provisional o dos alternativas empatadas, con regla de empate documentada. Si se agota presupuesto sin precisión, declarar comparación inconclusa. Si ninguna cumple empíricamente el 95 %, informar el incumplimiento y registrar cualquier iteración de diseño; no seleccionar el más barato como si cumpliera.

## Fase 7 — Modelo avanzado en Simio (semanas 14–16)

**Propósito:** verificar los finalistas con mayor detalle dinámico y representación 3D.

**Entradas:** finalistas, contrato CSV/JSON estable, modelo Python y acceso operativo a Simio.

**Trabajo:** semana 14, importación y caso reducido determinista común; semana 15, detalle de recursos, buffers y manutención con animación 3D; semana 16, verificación dinámica, contraste estocástico y resolución de discrepancias. Registrar toda diferencia de abstracción y volver a cribar si cambia la selección.

**Entregables:** modelo Simio del ganador o los dos empatados, informe de importación, contraste con Python y trazas de eventos de casos reducidos.

**Aceptación:** misma producción en el caso determinista y desviación máxima del 1 % en los tiempos agregados acordados, con el tratamiento de ceros de la especificación. El modelo detallado deberá superar balances y escenarios extremos. La coincidencia visual no será evidencia suficiente.

**Salida y contingencia:** modelos verificados para experimentación final. Si Simio no está disponible, dejar explícitamente pendiente este hito y acordar una revisión de alcance; Python por sí solo no se presentará como cumplimiento de esta fase. Si el contraste falla, investigar semántica y datos antes de aumentar réplicas.

## Fase 8 — Experimentos y cierre (semanas 17–18)

**Propósito:** justificar la selección, sus límites y la reproducibilidad del estudio.

**Entradas:** modelos verificados, finalistas y matriz experimental fijada antes de ejecutar.

**Trabajo:** semana 17, evaluación final con semillas reservadas y sensibilidad de demanda al 80/100/120 %, MTBF y MTTR a 0,5/1/1,5 del valor base y capacidades de buffers. Separar cambios aislados e interacciones seleccionadas. Semana 18, interpretar resultados, cerrar costes y límites, preparar memoria y comprobar el paquete de reproducción.

**Entregables:** resultados por réplica y agregados, intervalos, comparación con referencia, análisis de sensibilidad, diseño final y guía de reproducción con versiones y hashes.

**Aceptación:** mínimo de 100 réplicas en el modelo final y precisión principal de semianchura relativa ≤ 5 %, o excepción/inconclusión documentada. Informar servicio empírico y evidencia sobre la probabilidad real por separado. La decisión final justificará servicio y TCO, o declarará formalmente que ninguna alternativa cumple dentro del conjunto estudiado.

**Cierre:** revisión del tutor, archivos de datos/modelos accesibles y ejecución de una reproducción desde el manifiesto. No declarar optimalidad global a partir de la metaheurística, certificación industrial a partir de la simulación ni evidencia de una planta real a partir de escenarios.

## Riesgos y control del alcance

| Riesgo | Respuesta prevista | Fase donde se resuelve |
| --- | --- | --- |
| JATO no aporta demanda central o banda utilizable | Documentar derivación o escenario; aplicar banda 80/100/120 % cuando falte | 2 |
| Evidencia de proceso incompleta | Etiquetar hipótesis; excluir compatibilidades no justificadas | 3 |
| Explosión de alternativas | Acotar discretizaciones y candidatos antes de comparar; conservar trazabilidad | 4–6 |
| TCO dominado por costes hipotéticos | Sensibilidad y límites explícitos; no atribuir cifras a una fábrica | 5–8 |
| Falta de licencia/acceso Simio | Detectar en fase 1; resolver antes de fase 7 o registrar revisión del alcance | 1 y 7 |
| Falta de precisión o servicio | Ampliar réplicas dentro del presupuesto; declarar inconclusión o incumplimiento | 6–8 |

Las simplificaciones mantendrán la cadena completa de decisiones, la procedencia y la verificación. Los cambios que alteren las decisiones arquitectónicas requerirán actualizar primero la especificación y dejar constancia de su revisión; no se introducirán silenciosamente para cumplir el calendario.
