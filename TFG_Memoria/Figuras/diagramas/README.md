# Fuentes reproducibles de diagramas

Los diagramas se mantienen preferentemente como fuentes TikZ o como scripts
reproducibles cuando proceden de datos. Nunca se conservará solo la exportación
incluida en la memoria.

Cada recurso usará un identificador `FIG-xxx` y una ficha Markdown creada desde
`PLANTILLA.md`:

```text
FIG-001.md
FIG-001.tex
FIG-001.pdf
```

Si se genera con Python, la fuente será `FIG-xxx.py` y la ficha indicará los
datos y el comando exactos. Las exportaciones deben ser legibles al tamaño de
inclusión, emplear etiquetas en español y no depender solo del color.
