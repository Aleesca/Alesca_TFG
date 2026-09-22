# Índice detallado de la memoria

## Estado y criterio de uso

Este documento fija una arquitectura inicial para redactar la memoria como un
estudio técnico experimental de simulación. Los títulos numerados deben
mantenerse sincronizados con el PDF. Los contenidos descritos son funciones
narrativas previstas, no afirmaciones de que el trabajo ya se haya realizado.

La hipótesis, los objetivos específicos, los datos disponibles y el protocolo
experimental están pendientes de confirmación con los tutores. Al acordarlos se
actualizará este documento de forma incremental, sin rehacerlo desde cero.

## Título

**Español:** Diseño y optimización de la capacidad y la distribución en planta
para el mecanizado y montaje de motores mediante simulación de eventos discretos.

**Inglés:** Design and Optimization of Capacity and Plant Layout for Machining
and Assembly of Engines Using Discrete-Event Simulation.

## Cuestión central pendiente

Debe formularse con los tutores una pregunta verificable que relacione las
decisiones de capacidad y layout con indicadores medibles del sistema simulado.
No se adoptará una hipótesis concreta hasta conocer los datos, las alternativas
que se compararán y los criterios de éxito.

## Fronteras entre bloques

- La introducción formula el problema, los objetivos y el alcance sin anticipar
  resultados.
- El estado del arte presenta conocimientos externos y alternativas
  bibliográficas; las decisiones propias pertenecen a metodología.
- La metodología fija el sistema estudiado, el modelo y las reglas
  experimentales antes de observar los resultados.
- Resultados presenta evidencia; discusión la interpreta y explicita sus límites.
- Las conclusiones responden a los objetivos y separan lo demostrado del trabajo
  futuro.

# 1. Introducción

## 1.1 Motivación

**Función narrativa.** Presentar el problema de capacidad y distribución en el
contexto del mecanizado y montaje de motores, explicar por qué necesita un
análisis cuantitativo y justificar el uso de simulación.

**Pendiente.** Confirmar contexto industrial, necesidad concreta y destinatarios
de las decisiones.

## 1.2 Objetivos y alcance

**Función narrativa.** Traducir el problema en un objetivo general, objetivos
específicos verificables y límites explícitos.

**Pendiente.** Acordar hipótesis o pregunta central, alternativas de layout,
decisiones de capacidad, horizonte temporal y exclusiones.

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

**Contenido por confirmar.** Familias de producto, rutas, operaciones, recursos,
turnos, calendarios, tiempos, fallos, buffers, transporte, reglas de prioridad,
fuentes de datos, limpieza y supuestos.

## 3.2 Modelo de simulación de eventos discretos

**Función narrativa.** Explicar cómo la caracterización se transforma en un
modelo ejecutable y qué comprobaciones sostienen su credibilidad.

**Contenido por confirmar.** Entidades, eventos, estados, recursos, lógica,
inicialización, calentamiento, horizonte, aleatoriedad, verificación, validación,
trazabilidad de configuraciones y limitaciones.

## 3.3 Diseño experimental para capacidad y distribución en planta

**Función narrativa.** Fijar antes de ejecutar qué alternativas se compararán y
con qué reglas se evaluarán.

**Contenido por confirmar.** Escenario base, factores, niveles, escenarios,
réplicas, semillas, respuestas, comparaciones, criterios de inclusión y análisis
de sensibilidad.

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
