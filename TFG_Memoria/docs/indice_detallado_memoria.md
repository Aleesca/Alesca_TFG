# Índice detallado de la memoria

## Estado y criterio de uso

Este documento fija una arquitectura inicial para redactar la memoria como un
estudio técnico experimental de simulación. Los títulos numerados deben
mantenerse sincronizados con el PDF. Los contenidos descritos son funciones
narrativas previstas, no afirmaciones de que el trabajo ya se haya realizado.

El objetivo general y una orientación inicial de modelado y evaluación están
confirmados. La hipótesis, los objetivos específicos, los datos disponibles y
el protocolo experimental definitivo siguen pendientes. Al acordarlos se
actualizará este documento de forma incremental, sin rehacerlo desde cero.

## Título

**Español:** Diseño y optimización de la capacidad y la distribución en planta
para el mecanizado y montaje de motores mediante simulación de eventos discretos.

**Inglés:** Design and Optimization of Capacity and Plant Layout for Machining
and Assembly of Engines Using Discrete-Event Simulation.

## Cuestión central pendiente

Debe formularse con el usuario una pregunta verificable que relacione las
decisiones de capacidad y layout con indicadores medibles del sistema simulado.
El [criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md) fija el
diseño integral de la planta como objetivo general y la resiliencia y los
buffers como foco provisional. No se adoptará una hipótesis concreta hasta
conocer los datos, las alternativas y los criterios de éxito.

## Fronteras entre bloques

- La declaración de uso de IA generativa precede a la introducción y comparte
  con el cuerpo la numeración arábiga de páginas.
- La introducción formula el problema, los objetivos y el alcance sin anticipar
  resultados.
- El estado del arte presenta conocimientos externos y alternativas
  bibliográficas; las decisiones propias pertenecen a metodología.
- La metodología fija el sistema estudiado, el modelo y las reglas
  experimentales antes de observar los resultados.
- Resultados presenta evidencia; discusión la interpreta y explicita sus límites.
- Las conclusiones responden a los objetivos y separan lo demostrado del trabajo
  futuro.

## Declaración de uso de IA generativa

**Función narrativa.** Declarar de forma transparente el uso efectivo de
herramientas de IA generativa durante el trabajo, conforme a la política y al
formato que resulten aplicables.

**Ubicación confirmada.** Apartado no numerado, inmediatamente antes de la
introducción y dentro de la misma numeración arábiga de páginas que el cuerpo.

**Pendiente.** Confirmar la política aplicable, las indicaciones de los tutores
y el contenido definitivo a partir del uso realmente realizado.

# 1. Introducción

## 1.1 Motivación

**Función narrativa.** Presentar el problema de capacidad y distribución en el
contexto del mecanizado y montaje de motores, explicar por qué necesita un
análisis cuantitativo y justificar el uso de simulación.

**Orientación confirmada.** El caso representará una planta hipotética para un
motor genérico, sin marca ni modelo comercial, reales o inventados. Quedan
pendientes sus características técnicas, el contexto concreto, la necesidad
que se formulará y los destinatarios de las decisiones.

## 1.2 Objetivos y alcance

**Función narrativa.** Traducir el problema en un objetivo general, objetivos
específicos verificables y límites explícitos.

**Orientación confirmada.** Se estudiará integralmente una planta de
motorización con la [frontera general](../../docs/frontera-de-trabajo.md) ya
acordada. Quedan pendientes la hipótesis o pregunta central, los objetivos
específicos, las alternativas, el horizonte y las exclusiones detalladas.

## 1.3 Estructura del documento

**Función narrativa.** Explicar la progresión desde los antecedentes y el modelo
hasta la evidencia, la discusión y las conclusiones.

# 2. Estado del arte

**Secuencia argumental acordada.** La evolución de la fabricación explica la
cadena productiva actual; esta plantea decisiones de capacidad, distribución y
flujo que requieren métodos de evaluación. La comparación de esos métodos
conduce a una síntesis crítica y al posicionamiento del TFG. Los apartados
siguientes son una guía de redacción, no afirmaciones históricas ni una lista
de tecnologías ya seleccionadas para el caso.

## 2.1 Origen y evolución de la fabricación de motores

**Función narrativa.** Explicar cómo los cambios en la fabricación del motor de
combustión interna fueron modificando los procesos, los recursos, el control de
calidad y la organización de las plantas. La historia se seleccionará por su
capacidad para explicar el problema productivo actual, sin extenderse a la
historia general del automóvil ni a la evolución termodinámica del motor.

**Recorrido previsto.** Primeras formas de fabricación; normalización de piezas
y producción en serie; mecanizado y líneas especializadas; control numérico y
automatización; flexibilidad y control de calidad integrado. En cada transición
se documentarán la necesidad que la impulsó, el cambio técnico, su efecto en
capacidad y distribución, y la limitación que permaneció. Los hitos, fechas y
relaciones causales concretos requerirán fuentes verificadas.

## 2.2 Tecnologías actuales de fabricación y montaje de motores

**Función narrativa.** Mostrar la cadena industrial que transforma componentes
en un motor terminado y las tecnologías relevantes para cada etapa. La frontera
general confirmada comprende el mecanizado y control de calidad de culata y
cigüeñal, componentes comprados, montaje y ensayo final; el bloque motor queda
excluido del alcance operativo. Las rutas y operaciones exactas dependerán del
motor que se seleccione.

**Recorrido previsto.** Obtención de piezas en bruto cuando sea relevante;
mecanizado de culata y cigüeñal; lavado, medición y controles de calidad;
incorporación de componentes comprados; montaje; comprobaciones y ensayo final.
Para cada etapa se explicarán entradas y salidas, recursos, controles,
tecnologías empleadas y efecto potencial sobre capacidad, flujo, espacio o
transporte. Se estudiarán solo tecnologías cuya pertinencia pueda sostenerse
para esta frontera, como mecanizado automatizado, metrología, manutención,
trazabilidad o monitorización.

**Límite.** Este apartado describe posibilidades y prácticas respaldadas por
fuentes. La selección de equipos, tiempos, rutas y parámetros de la planta
hipotética pertenece a metodología.

## 2.3 Diseño y evaluación de la planta de motorización

**Función narrativa.** Presentar los fundamentos y métodos necesarios para
pasar del proceso productivo a decisiones de capacidad y distribución: demanda
y capacidad nominal, recursos y cuellos de botella, configuración de layout,
distancias e intralogística, buffers, variabilidad, averías y mantenimiento.
También se explicará la simulación de eventos discretos mediante entidades,
eventos, colas, recursos y reloj de simulación, junto con los principios de
verificación, validación y análisis de salidas.

**Criterio de detalle.** Cada concepto o ecuación debe permitir comprender una
decisión, un supuesto, una comprobación o un indicador que reaparezca en el
trabajo. Se distinguirá el dimensionamiento nominal de la evaluación dinámica
de un sistema con interacciones y variabilidad.

## 2.4 Enfoques actuales para el diseño y simulación de plantas

**Función narrativa.** Comparar trabajos y enfoques contemporáneos que
relacionen capacidad, distribución, intralogística y comportamiento dinámico.
Las líneas sobre simulación integrada, optimización basada en simulación,
resiliencia, modelos conectados a datos o gemelos digitales se incorporarán
solo si la revisión demuestra su pertinencia para la pregunta del TFG.

**Comparación común.** Para cada enfoque se registrarán problema y escala,
decisiones que permite estudiar, datos necesarios, evidencia de validación,
ventajas, límites y grado de madurez. Se distinguirán prácticas consolidadas
de propuestas emergentes; la novedad por sí sola no justifica su adopción.

## 2.5 Síntesis crítica de la literatura

**Función narrativa.** Reunir en una comparación verificable los enfoques
revisados y explicitar qué necesidades del caso quedan suficientemente
cubiertas, cuáles siguen abiertas y bajo qué condiciones. Una matriz podrá
comparar alcance productivo, capacidad y layout, transporte, calidad y
reproceso, averías y buffers, datos, verificación y validación, indicadores y
reproducibilidad. Solo se usarán dimensiones que resulten pertinentes para la
pregunta finalmente acordada.

## 2.6 Posicionamiento del trabajo

**Función narrativa.** Derivar de la síntesis qué parte del problema abordará
este TFG, con qué combinación de enfoques y criterios de evaluación, qué
aportación se espera y cuáles son sus límites. El posicionamiento no repetirá
la «Estructura del documento» de la introducción ni atribuirá resultados aún
no obtenidos.

**Orientación actual.** El trabajo estudia una planta hipotética para un motor
genérico sin marca ni modelo comercial, con mecanizado, calidad, montaje y
ensayo; relacionará el cálculo nominal, alternativas físicamente viables de
capacidad y layout y evaluación mediante simulación de eventos discretos. La
resiliencia y los buffers son un foco provisional. La pregunta verificable,
las alternativas, los indicadores definitivos y cualquier necesidad
bibliográfica específica siguen pendientes de confirmación y evidencia.

**Guía para empezar a redactar.** Preparar cada subsección conforme a la
[metodología de redacción](metodologia_redaccion.md), localizar primero las
necesidades en el [plan de fuentes](plan_fuentes.md) y registrar afirmaciones
sin respaldo en [citas pendientes](citas_pendientes_redaccion.md). Las memorias
ajenas consultadas para diseñar este esquema son ejemplos de arquitectura,
no fuentes técnicas del capítulo.

**Plan de trabajo.** La preparación, búsqueda, redacción y revisión de estos
seis apartados se organizan en el
[plan operativo del estado del arte](../../plans/redaccion-estado-del-arte.md).
Los apartados 2.1–2.4 se presentarán juntos para revisión del autor. La síntesis
crítica y el posicionamiento se redactarán con una nota visible de borrador
sujeto a revisión futura.

# 3. Metodología

## 3.1 Caracterización del sistema productivo

**Función narrativa.** Definir la frontera del sistema real que se representará.

**Orientación confirmada.** El sistema será una red sincronizada de extremo a
extremo con detalle selectivo, calidad configurable e intralogística ligada al
layout. Siguen por confirmar producto, rutas, operaciones, recursos, turnos,
calendarios, tiempos, parámetros, reglas, fuentes, limpieza y supuestos.

## 3.2 Modelo de simulación de eventos discretos

**Función narrativa.** Explicar cómo la caracterización se transforma en un
modelo ejecutable y qué comprobaciones sostienen su credibilidad.

**Orientación confirmada.** Se empleará simulación de eventos discretos en
Python con réplicas Montecarlo;
Simio será opcional y las distribuciones se elegirán por fenómeno y evidencia.
Siguen por confirmar biblioteca, versiones, entidades, eventos, lógica,
inicialización, calentamiento, horizonte, parámetros, validación y limitaciones.

## 3.3 Diseño experimental para capacidad y distribución en planta

**Función narrativa.** Fijar antes de ejecutar qué alternativas se compararán y
con qué reglas se evaluarán.

**Orientación confirmada.** Casos deterministas, extremos y revisión visual
precederán a la experimentación estocástica. Se filtrará primero por requisitos
y después se compararán compromisos. Siguen por confirmar escenario base,
factores, niveles, réplicas, semillas, respuestas, umbrales y sensibilidad.

# 4. Resultados y discusión

## 4.1 Cobertura y validez de las ejecuciones

Comprobará configuraciones, réplicas, semillas, terminaciones, datos de salida y
comparabilidad antes de presentar indicadores de rendimiento.

## 4.2 Escenario base

Caracterizará el comportamiento del sistema de referencia con los indicadores
definidos previamente.

## 4.3 Alternativas de capacidad

Presentará las comparaciones asociadas a cambios de recursos o disponibilidad
que finalmente formen parte del experimento.

## 4.4 Alternativas de distribución en planta

Presentará las comparaciones de layout que hayan sido definidas y ejecutadas.

## 4.5 Discusión y limitaciones

Interpretará la evidencia respecto a los objetivos, distinguirá efectos
observados de inferencias y expondrá limitaciones de datos, modelo y diseño
experimental.

# 5. Conclusiones y trabajo futuro

## 5.1 Conclusiones

Responderá a cada objetivo usando exclusivamente resultados verificados e
identificará respuestas negativas o incertidumbres cuando existan.

## 5.2 Trabajo futuro

Recogerá extensiones justificadas sin presentarlas como capacidades o resultados
del trabajo realizado.

# Anejos

- **Datos y supuestos:** procedencia, transformaciones y detalle que interrumpiría
  la narración principal.
- **Reproducibilidad:** configuraciones, comandos y trazabilidad de ejecuciones.
- **Layouts y resultados detallados:** planos, tablas extensas y evidencia de
  apoyo cuando existan.
- **Código del modelo:** anejo obligatorio en la entrega final. Reunirá los
  archivos fuente necesarios para construir y ejecutar el modelo, definir los
  escenarios y calcular los indicadores. Cada listado identificará su ruta
  relativa y la revisión Git correspondiente; se incluirá desde los archivos
  versionados para que no exista una copia divergente en la memoria.
