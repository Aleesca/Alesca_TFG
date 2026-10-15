---
name: redactar-latex-academico
description: Úsala cuando el usuario pida redactar o revisar la memoria del TFG, sus figuras, tablas, ecuaciones, citas o bibliografía.
---

No inventes datos, resultados ni referencias. Si falta evidencia, márcalo como pendiente.

Al redactar, sigue [guia-redaccion.md](references/guia-redaccion.md). Al citar o tocar `TFG_Memoria/refs.bib`, sigue [patrones-referencias-ieee.md](references/patrones-referencias-ieee.md).

La bibliografía sale de `TFG_Memoria/refs.bib` con `\bibliographystyle{IEEEtran}`. Citas múltiples sin comprimir: `[1], [2], [3]`.

Figuras nuevas: «Flujo ligero para nuevas figuras» en `TFG_Memoria/docs/criterios_redaccion_y_decisiones.md`. Etiqueta `fig:...`.

Desde `TFG_Memoria/`:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Los porcentajes de voz del corpus no son cuotas. La persona sigue la función del apartado.
