# Ejecución: simplificación de las citas LaTeX

## Acuerdo en chat y orden autorizada

El mensaje del autor del 2026-10-03 que comienza «hay una complejidad en
main.tex y en todos los archivos .tex» pide prescindir de comandos
especializados como `\fuenteapartir` y usar `\cite`, manteniendo aparte los
criterios de gestión de las fuentes. Ese mensaje delimita y autoriza este
retoque; no se crea un plan adicional ni se reabre el
[plan histórico de atribuciones](../unificacion-atribucion-figuras-tablas.md).

El cambio comprende retirar los comandos de atribución del preámbulo,
sustituir sus llamadas por texto explícito y `\cite` en todos los `.tex`
afectados, ajustar la [convención editorial vigente](../../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md#atribución-de-figuras-y-tablas)
y compilar. La aceptación exige conservar claves, créditos, licencias,
comentarios, títulos de los índices y resultado visible del PDF.

## Estado

Cerrado conforme.

Se retiran las tres macros de atribución y el auxiliar de puntuación de
`preamble.sty`, y se sustituyen las diez llamadas del estado del arte por
texto explícito y `\cite`. `main.tex` y los demás `.tex` no contenían llamadas
de atribución que sustituir. La convención editorial incorpora los ejemplos
directos y mantiene las reglas de procedencia.

## Incidencias y conservación del trabajo

- Al comenzar había cambios sin commit en
  `TFG_Memoria/sections/02_estado_arte.tex` y
  `plans/ejecucion/refinamiento-estado-del-arte-v3.md`. Se conserva ese trabajo.
- Los planes históricos y las fichas de figuras se mantienen íntegros. Sus
  ejemplos de comandos pertenecen al sistema anterior; el criterio vigente
  se conserva en el registro editorial enlazado arriba.
- El acuerdo está en el mensaje del autor, por lo que no tiene un archivo
  de plan cuyo SHA-256 deba compararse.

## Verificaciones

- Compilación previa del estado real del repositorio: correcta, 41 páginas.
- Compilación canónica final con
  `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` desde
  `TFG_Memoria/`: correcta, 41 páginas, sin errores, advertencias,
  desbordamientos ni referencias ausentes.
- Las diez sustituciones coinciden exactamente con la expansión textual de
  los comandos anteriores; se conservan las claves, los comentarios y los
  cambios previos del capítulo.
- Texto completo extraído del PDF con `pdftotext -layout`, bibliografía
  `.bbl` e índices `.lof` y `.lot`: idénticos antes y después.
- Las 41 páginas renderizadas con `pdftoppm -r 60 -png` tienen imágenes
  idénticas antes y después. Inspección visual adicional del pie con licencia
  de Highland Park y de la tabla de procesos, sin diferencias de maquetación.
- Ninguno de los `.tex` ni del preámbulo conserva llamadas o definiciones de
  los comandos retirados. La documentación histórica se mantiene íntegra.
- Revisión del diff y `git diff --check`: correctos. Respecto al comienzo,
  solo cambian el preámbulo, los pies del capítulo y el criterio editorial,
  además de este registro nuevo. Los trece planes, las fichas, `refs.bib` y
  el registro de ejecución previamente modificado conservan su SHA-256
  inicial.
