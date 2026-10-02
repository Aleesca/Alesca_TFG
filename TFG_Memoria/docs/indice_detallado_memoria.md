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
conduce al posicionamiento del trabajo en 2.5, que relaciona el problema con la
literatura sin desarrollar las decisiones metodológicas propias. Los apartados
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
excluido del alcance operativo. Las rutas y operaciones exactas dependerán de las
características técnicas que se definan para el motor genérico.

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

## 2.5 Posicionamiento del trabajo

**Función narrativa.** Explicar el encaje del trabajo con los enfoques
revisados y los límites de la evidencia pertinentes para el problema. Puede
mencionar el problema y el alcance en lo necesario para comprender esa
relación, sin repetir los objetivos ni detallar herramientas, parámetros,
protocolo, preferencias personales o cuestiones pendientes del proyecto.

**Refinamiento confirmado el 2026-10-01.** El autor precisa que se conserva
el apartado y se retiran las decisiones personales del estado del arte.
Los objetivos y el alcance se desarrollan en introducción; las elecciones
del caso, en metodología. Las decisiones confirmadas permanecen en sus
documentos propietarios. Por instrucción posterior del autor se retira la
nota de borrador y se cierra la revisión autoral pendiente. No se atribuyen
resultados ni novedad demostrada sin evidencia.
Los ajustes se aplicaron el 2026-10-01 conforme al
[plan de refinamiento](../../plans/refinamiento-estado-del-arte.md). El texto
resultante queda cerrado por instrucción expresa del autor.

**Guía para empezar a redactar.** Preparar cada subsección conforme a la
[metodología de redacción](metodologia_redaccion.md), localizar primero las
necesidades en el [plan de fuentes](plan_fuentes.md) y registrar afirmaciones
sin respaldo en [citas pendientes](citas_pendientes_redaccion.md). Las memorias
ajenas consultadas para diseñar este esquema son ejemplos de arquitectura,
no fuentes técnicas del capítulo.

**Plan de trabajo.** El
[plan operativo inicial](../../plans/redaccion-estado-del-arte.md) conserva la
preparación y la entrega del capítulo. El
[plan independiente de refinamiento](../../plans/refinamiento-estado-del-arte.md)
recoge las observaciones aceptadas, incluida la separación de decisiones
personales conservando 2.5, y registra los cambios aplicados y su verificación.
Los apartados 2.1–2.5 se han releído como conjunto; el autor confirma que no
queda revisión suya pendiente.
La síntesis crítica ya se retiró por decisión del autor del 2026-10-01;
la comparación de enfoques de 2.4 se conserva.

**Revisión estilística del 2026-10-02.** Ejecutada por orden del autor sobre
2.1–2.5, sin cambiar los títulos ni la función de los apartados. El
[criterio de continuidad y claridad](criterios_redaccion_y_decisiones.md#continuidad-y-claridad-de-la-exposición)
guía los enlaces entre ideas y la integración de las cautelas. Su contraste y
verificación se registran en el mismo plan de refinamiento; el cierre autoral
anterior conserva su fecha y alcance.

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
