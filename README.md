# Alesca TFG

Repositorio del Trabajo de Fin de Grado sobre el diseño y la optimización de
la capacidad y la distribución en planta para el mecanizado y montaje de motores
mediante simulación de eventos discretos.

## Puntos de entrada

- [`ESTADO.md`](ESTADO.md): fotografía operativa y siguientes pasos.
- [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md): catálogo y reglas de las
  especificaciones funcionales.
- [`TFG_Memoria/README.md`](TFG_Memoria/README.md): organización y flujo de
  trabajo de la memoria LaTeX.
- [`plans/`](plans/): planes de implantación y evolución del proyecto.
- [`.agents/skills/`](.agents/skills/): flujos reutilizables adaptados al
  gobierno, la documentación y las herramientas del TFG.

## Organización del trabajo

La secuencia de trabajo se recoge en el
[plan de planta de motorización](plans/organizacion-tfg-planta-motorizacion.md).
El avance depende de la evidencia de aceptación de seis hitos: alineación y
aprobación, trazador mínimo completo, caso base completo, alternativas integradas,
robustez y contraste, y cierre reproducible. No hay un calendario fijo aprobado.

| Directorio | Responsabilidad |
|---|---|
| `plans/` | Secuencia de trabajo y propuestas pendientes de aprobación. |
| `docs/` | Decisiones metodológicas aprobadas, con evidencia de aprobación. |
| `specs/` | Contratos de capacidades funcionales estables y su evolución. |
| `data/` | Entradas, procedencia y estado de datos y supuestos. |
| `src/` | Lógica comprobable necesaria para reproducir los resultados. |
| `tests/` | Verificaciones de los modelos y sus comportamientos. |
| `notebooks/` | Exploración; la lógica necesaria para reproducir resultados pasa a `src/`. |
| `results/` | Resultados vinculados a datos, configuración y ejecución reproducible. |
| `TFG_Memoria/` | Narración académica sustentada por evidencia y registros editoriales. |
| `.agents/skills/` | Instrucciones especializadas para las tareas recurrentes del proyecto. |

La cadena propuesta abarca caso, emplazamiento, producto, demanda, procesos,
capacidad, distribución en planta, manutención, simulación y evaluación económica.
Su alcance académico queda pendiente de revisión con los tutores. Los cuatro
documentos externos mencionados en el plan son contexto no aprobado; no se
presuponen disponibles ni sustituyen las decisiones vigentes del repositorio.
