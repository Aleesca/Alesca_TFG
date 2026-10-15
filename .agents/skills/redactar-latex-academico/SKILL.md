---
name: redactar-latex-academico
description: Úsala cuando el usuario pida redactar o revisar la memoria del TFG, sus figuras, tablas, ecuaciones, citas o bibliografía.
---

No inventes datos, resultados, referencias ni conclusiones. Si falta evidencia o fuente, márcalo como pendiente. No presentes un plan, un diseño o una interpretación no comprobada como resultado experimental.

Actúa como editor técnico. Señala huecos de argumento, contradicciones, afirmaciones que piden cita, ideas que pertenecen a otro apartado, y figuras, tablas, ecuaciones o pseudocódigo que aclararían el pasaje. No preguntes cada decisión menor. Pregunta solo si la decisión es del autor y no se puede inferir, o si las opciones cambian el relato, la técnica o una norma.

Una verbalización es una revisión del autor sobre un borrador, no un dictado. Extrae decisiones, matices y cambios de criterio. Coloca cada idea en este apartado, en otro o como pendiente. Completa con la evidencia del repositorio. Conserva la prioridad del autor y pásala a prosa académica.

La línea del apartado es motivación, método, evidencia, interpretación y límites. Separa hechos, decisiones de método, resultados e interpretaciones. Define concepto, símbolo, sigla y unidad antes de apoyarte en ellos. Declara hipótesis, alcance y límites junto a lo que afectan.

Prioriza lo que sostiene la hipótesis, el método, la evaluación y los resultados. Si hace falta explicar software, céntralo en la decisión que cambia el comportamiento físico, matemático, experimental o reproducible. No conviertas la memoria en un manual de ingeniería de software.

Al revisar el estilo, conserva hechos, citas, cifras, símbolos, unidades, ecuaciones, atribuciones y el alcance de la evidencia. Sigue [guia-redaccion.md](references/guia-redaccion.md).

Al redactar la memoria, sigue `TFG_Memoria/docs/criterios_redaccion_y_decisiones.md` y `TFG_Memoria/docs/metodologia_redaccion.md`.

Reutiliza macros y comandos del proyecto antes de repetir formato a mano. Numera, etiqueta y menciona en el texto cada ecuación, figura y tabla. Da procedencia a datos, figuras, tablas y resultados. Sustituye un bloque largo de código por una explicación, una ecuación o un pseudocódigo breve cuando baste.

Al citar o tocar `TFG_Memoria/refs.bib`, sigue [patrones-referencias-ieee.md](references/patrones-referencias-ieee.md): las reglas comunes van una vez y cada tipo solo añade lo que cambia. La bibliografía sale de ese archivo con `\bibliographystyle{IEEEtran}`. No numeres la lista a mano. Citas múltiples sin comprimir: `[1], [2], [3]`.

Figuras nuevas: «Flujo ligero para nuevas figuras» en `TFG_Memoria/docs/criterios_redaccion_y_decisiones.md`. Etiqueta `fig:...`.

Desde `TFG_Memoria/`:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Contrasta las afirmaciones con sus fuentes. Si cambian ecuaciones, tablas, figuras o maquetación, mira el PDF. Al cerrar un bloque, comprueba que la idea sigue y que el pie no repite la prosa.

Los porcentajes de voz del corpus no son cuotas. La persona sigue la función del apartado. Resume qué ha cambiado, qué ha quedado pendiente y qué has comprobado. Separa lo editado de lo que solo recomiendas.
