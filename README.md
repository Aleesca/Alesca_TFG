# Alesca TFG

Repositorio del Trabajo de Fin de Grado sobre el diseño y la optimización de
la capacidad y la distribución en planta para el mecanizado y montaje de motores
mediante simulación de eventos discretos.

## Puntos de entrada

- [`AGENTS.md`](AGENTS.md): reglas de trabajo y consulta del contexto por ámbito.
- [Plan de organización](plans/organizacion-tfg-planta-motorizacion.md): hitos,
  propuestas y decisiones pendientes del trabajo técnico.
- [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md): catálogo y reglas de las
  especificaciones funcionales.
- [`TFG_Memoria/README.md`](TFG_Memoria/README.md): organización y flujo de
  trabajo de la memoria LaTeX.
- [`plans/`](plans/): planes de implantación y evolución del proyecto.
- [`references/propuestas-pendientes/`](references/propuestas-pendientes/README.md):
  cinco fuentes de contexto conservadas como propuestas originales.
- [`.agents/skills/`](.agents/skills/): flujos reutilizables adaptados al
  gobierno, la documentación y las herramientas del TFG.

## Organización del trabajo

La secuencia de trabajo se recoge en el
[plan de planta de motorización](plans/organizacion-tfg-planta-motorizacion.md).
El avance depende de la evidencia de aceptación de seis hitos: alineación y
confirmación del usuario, trazador mínimo completo, caso base completo,
alternativas integradas, robustez y contraste, y cierre reproducible.
Completar la preparación o confirmar el primer hito no inicia el trabajo técnico:
este requiere una orden explícita del usuario.

| Directorio | Responsabilidad |
|---|---|
| `plans/` | Secuencia de trabajo y registro de propuestas y decisiones del usuario. |
| `docs/` | Decisiones metodológicas confirmadas por el usuario, con su evidencia. |
| `references/propuestas-pendientes/` | Documentos originales de contexto, sin autoridad normativa. |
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
El alcance concreto, los métodos y sus umbrales siguen pospuestos hasta el hito
que los necesite; entonces se resolverán en el
[plan propietario](plans/organizacion-tfg-planta-motorizacion.md). Los cuatro
documentos del paquete inicial y la declaración de intenciones posterior están
disponibles, pero no sustituyen las decisiones vigentes del repositorio.
