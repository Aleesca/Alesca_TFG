# Plan de figuras, tablas y diagramas

## Principios

- Cada recurso visual debe responder a una pregunta concreta y estar mencionado
  en el texto.
- Los diagramas conservarán una fuente editable; las gráficas conservarán el
  script y la procedencia de sus datos.
- El significado no dependerá solo del color y las etiquetas estarán en español.
- Las unidades, escalas, leyendas y condiciones experimentales serán explícitas.
- No se creará una figura decorativa ni se presentará una expectativa como
  resultado.

## Convención `FIG-xxx`

Los diagramas explicativos se identificarán secuencialmente. Cada uno tendrá
una ficha `FIG-xxx.md` basada en `Figuras/diagramas/PLANTILLA.md` y, según su
naturaleza, una fuente `FIG-xxx.tex`, `FIG-xxx.py` u otro formato editable
justificado. La exportación PDF no sustituye a la fuente.

## Inventario

| ID | Apartado | Pregunta que responde | Tipo y fuente | Estado |
|---|---|---|---|---|
| — | — | No hay figuras aprobadas todavía. | — | — |

## Tablas del estado del arte

La tabla vigente es una síntesis bibliográfica, no un resultado de ejecuciones. Su
fuente editable es `../sections/02_estado_arte.tex`, se genera con la
compilación canónica y lleva citas en las filas. No se asigna `FIG-xxx`,
reservado para diagramas explicativos.

| Etiqueta | Apartado y pregunta | Procedencia y límites | Verificación |
|---|---|---|---|
| `tab:cadena-motorizacion` | 2.2: ¿qué recursos y consecuencias de flujo corresponden a cada etapa? | Elaboración propia a partir de fuentes técnicas; siete filas de procesos documentados; las implicaciones describen capacidad y flujo como interpretación de ingeniería, sin una ruta universal ni parámetros del caso. | Fuentes recontrastadas e inspección del PDF el 2026-10-01: tabla completa en la página arábiga 7, encabezados, índice, citas y referencia desde el texto. |

La tabla `tab:comparacion-enfoques` se retira junto con la síntesis crítica
por decisión del autor del 2026-10-01; no se reubica en 2.4.

El título vigente es «Procesos documentados e implicaciones para la capacidad
y el flujo». Limpieza y control se separan por sus recursos y transferencias,
sin añadir procesos ajenos a 2.2. El contraste por fila se conserva en
[plan de fuentes](plan_fuentes.md).

No se ha añadido un diagrama de ruta: la selección y las precedencias del caso
siguen pendientes y un esquema podría sugerir que ya están confirmadas.

## Gráficas y tablas de resultados

Cada recurso derivado de una ejecución debe registrar:

1. escenario, configuración, réplicas y semillas;
2. datos de entrada y revisión Git de procedencia;
3. script y comando de generación;
4. transformaciones o agregaciones aplicadas;
5. mensaje que puede sostener y limitaciones;
6. inspección visual al tamaño final del PDF.

Los atlas o tablas extensas se desplazarán a anejos si interrumpen la narración
principal.
