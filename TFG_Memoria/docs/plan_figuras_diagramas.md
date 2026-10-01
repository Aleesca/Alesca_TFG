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

Estas tablas son síntesis bibliográficas, no resultados de ejecuciones. Su
fuente editable es `../sections/02_estado_arte.tex`, se generan con la
compilación canónica y llevan citas en las filas. No se asigna `FIG-xxx`,
reservado para diagramas explicativos.

| Etiqueta | Apartado y pregunta | Procedencia y límites | Verificación |
|---|---|---|---|
| `tab:cadena-motorizacion` | 2.2: ¿qué recursos y consecuencias de flujo corresponden a cada etapa? | Elaboración propia a partir de fuentes técnicas; las implicaciones son inferencias de diseño, sin tiempos o equipos del caso. | Verificada en el PDF el 2026-10-01: legibilidad, filas, encabezados, índice y referencia desde el texto. |
| `tab:comparacion-enfoques` | 2.5: ¿qué decisiones, comprobaciones y límites tienen los estudios consultados? | Cinco trabajos completos; distinción entre validación del modelo y evidencia de implantación. No mide madurez sectorial. | Verificada en el PDF el 2026-10-01: columnas, filas, encabezados y nota visible de borrador. |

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
