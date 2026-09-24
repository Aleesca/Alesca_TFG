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

**Orientación confirmada.** El caso se apoyará en un producto real y una planta
hipotética. Quedan pendientes el contexto concreto, la necesidad que se
formulará y los destinatarios de las decisiones.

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

## 2.1 Sistemas productivos de mecanizado y montaje

**Función narrativa.** Introducir solo los conceptos de procesos, recursos,
flujos, variabilidad y restricciones necesarios para comprender el caso.

## 2.2 Simulación de eventos discretos

**Función narrativa.** Presentar entidades, eventos, colas, recursos, relojes de
simulación y principios de verificación y validación desde fuentes académicas.

## 2.3 Planificación de capacidad

**Función narrativa.** Situar indicadores y métodos para analizar utilización,
cuellos de botella, producción, tiempos de flujo y trabajo en curso.

## 2.4 Distribución en planta

**Función narrativa.** Presentar criterios de layout, relaciones entre áreas,
movimientos y restricciones que resulten aplicables al caso confirmado.

## 2.5 Posicionamiento del trabajo

**Función narrativa.** Delimitar qué aporta el TFG frente a los enfoques
revisados, sin atribuir resultados todavía no obtenidos.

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

# Anejos previstos

- **Datos y supuestos:** procedencia, transformaciones y detalle que interrumpiría
  la narración principal.
- **Reproducibilidad:** configuraciones, comandos y trazabilidad de ejecuciones.
- **Layouts y resultados detallados:** planos, tablas extensas y evidencia de
  apoyo cuando existan.
