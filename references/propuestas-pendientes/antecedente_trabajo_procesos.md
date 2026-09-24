# Antecedente: *Planificación de procesos. Trabajo de campo*

**Estado:** nota interna de trazabilidad para el TFG vigente · Consulta realizada el 21 de septiembre de 2026.

Esta nota reúne dentro de `tfg_planta_motorizacion` la información útil del trabajo académico de referencia. Su finalidad es explicar el origen del nuevo TFG y separar con claridad los hechos históricos de los datos y decisiones del caso nuevo. La [especificación metodológica](especificacion_metodologica.md) continúa siendo la fuente de verdad técnica.

## Fuente consultada

La consulta se realizó conforme a `nlm-skill` sobre:

- cuaderno de NotebookLM: `Trabajo_procesos` (`4af3bc20-3f14-46b7-9b39-0c9d8c55f208`);
- fuente única: `Trabajo_Planificacion_de_Procesos.pdf` (`cbafc727-306d-458f-b0d3-179b667307eb`);
- documento: *Planificación de procesos. Trabajo de campo*, Grado en Ingeniería Mecánica, junio de 2025.

NotebookLM se utilizó para localizar y contrastar pasajes del PDF. Sus respuestas no constituyen una fuente industrial independiente ni sustituyen la revisión del documento original cuando se cite en la memoria final.

## Contenido verificado del antecedente

| Aspecto | Contenido del trabajo de 2025 | Localización indicada por la fuente |
| --- | --- | --- |
| Alcance | Planificación de una empresa siderometalúrgica de mecanizado por arranque de viruta: emplazamiento, nave, recursos, flujos, tiempos y costes por pieza | Introducción, página 10, y capítulo 2 |
| Productos | Dos componentes mecánicos aislados: apoyo móvil y soporte de rodamiento | Apartados 5.1 y 5.2, páginas 58 y 60 |
| Emplazamiento y layout | Comparación ponderada de ubicaciones, selección de Igeltzera y distribución híbrida proceso–producto por células | Apartado 2.4 y apartados 3.1–3.2.1 |
| Recursos y transporte | Sierra, taladradoras, centros de mecanizado, tornos y carretillas; cálculo analítico de movimientos y tiempos | Apartados 3.2.2 y 6.2 |
| Tiempos y costes | Tiempos productivos e improductivos, herramientas, carga/descarga, transporte, inspección y costes horarios y unitarios | Capítulos 4, 6 y 8 |
| Asignación dinámica | Una taladradora y un torno centrales debían apoyar alternativamente dos líneas ante demanda, mantenimiento o averías | Apartado 3.2.3, páginas 37–38 |
| Revisión posterior | La asignación dinámica se sustituyó por líneas fijas por producto | Apartado 7.2, páginas 92–93 |

El motivo declarado para sustituir la asignación dinámica fue que la propuesta inicial no incorporaba los cambios de herramienta, sus reglajes ni los cambios de utillaje. El documento señala que esos factores aumentarían considerablemente el tiempo de producción. Esta limitación es la conexión principal con el TFG vigente: una alternativa flexible solo puede evaluarse si representa las consecuencias operativas que provoca.

El antecedente también permite identificar otros límites. Se restringe al mecanizado de piezas sueltas, no incluye una estructura de producto de motor ni montaje y ensayo final, utiliza cálculos analíticos y tablas estáticas en lugar de simulación de eventos discretos y no fundamenta sus asignaciones mediante un modelo de optimización matemática. Los propios autores dejan dudas sobre algunos tiempos y costes y reconocen decisiones apoyadas en criterio técnico no sistematizado.

## Mapa de integración

### Contenido que se conserva como motivación

- La visión conjunta de emplazamiento, layout, procesos, recursos, flujos, tiempos y costes.
- La necesidad de comprobar el efecto real de compartir equipos.
- La influencia de herramientas, reglajes, utillajes y transporte sobre la capacidad.
- La conveniencia de contrastar cálculos nominales con el comportamiento dinámico del sistema.

### Principios compatibles con el nuevo TFG

- Toda alternativa operación–máquina necesita compatibilidad técnica demostrada.
- Los tiempos improductivos y los movimientos internos forman parte del proceso.
- Las decisiones de capacidad y layout deben trabajar sobre las mismas rutas y flujos.
- Los parámetros y costes deben conservar su procedencia y sus unidades.

### Contenido que no se transfiere

- El apoyo móvil y el soporte de rodamiento como productos del caso.
- Sus demandas, máquinas, dimensiones de nave, tiempos, tarifas y costes.
- La configuración concreta de líneas y carretillas.
- El problema posterior de un proveedor multiproducto por pedidos y plazos.
- El retraso de pedidos como objetivo principal.
- CP-SAT, GA+VNS y los benchmarks de taller flexible de la reformulación posterior.
- El calendario de doce semanas de aquella reformulación.

## Relación con el TFG vigente

El nuevo trabajo no completa el antiguo modelo de secuenciación. Amplía la escala desde dos piezas aisladas hasta una planta *greenfield* que mecaniza bloque, culata y cigüeñal, incorpora componentes comprados, monta el motor y realiza su ensayo final. Integra dimensionamiento, layout, buffers, manutención, incertidumbre, simulación de eventos discretos y evaluación mediante cumplimiento de demanda y TCO anual relevante.

La asignación y la secuenciación solo se modelarán cuando sean necesarias para evaluar recursos compartidos. No constituyen el tema central ni determinan por anticipado el método de dimensionamiento.
