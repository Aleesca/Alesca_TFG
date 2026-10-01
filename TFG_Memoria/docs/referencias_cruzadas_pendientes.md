# Referencias cruzadas pendientes

## Uso

Se registran aquí relaciones narrativas cuyo destino todavía no tiene una
etiqueta LaTeX estable. Cuando ambos extremos existan se creará la referencia
con una etiqueta semántica y se retirará la fila.

| ID | Origen | Destino previsto | Relación | Estado |
|---|---|---|---|---|
| — | — | No hay referencias cruzadas pendientes. | — | — |

## Relaciones incorporadas el 2026-10-01

El capítulo 2 utiliza las etiquetas existentes de sus cinco apartados vigentes
para conectar sus fundamentos. Tras el refinamiento, 2.5 explica el encaje
bibliográfico y se retira su remisión a `subsec:sistema-productivo`: ya no
introduce un inventario de elecciones del caso. Esa etiqueta permanece en el
esqueleto de metodología. La tabla
`tab:cadena-motorizacion` se menciona desde el texto. Las ecuaciones conservan
etiquetas `eq:` para posteriores referencias. No se introducen referencias a
resultados futuros. La retirada autoral de la síntesis crítica el 2026-10-01
elimina `subsec:sintesis-critica-literatura` y `tab:comparacion-enfoques`, sin
dejar referencias hacia esos destinos. La etiqueta
`subsec:posicionamiento-trabajo` se mantiene; su número pasa a 2.5.

## Ubicaciones narrativas de decisiones propias

Las decisiones retiradas del capítulo 2 siguen en sus documentos propietarios.
No se copiaron a los esqueletos de introducción y metodología ni se cambió su
estado de confirmación. Las etiquetas de destino existen, pero su contenido
todavía debe redactarse con evidencia cuando corresponda.

| Contenido | Documento propietario | Destino narrativo | Seguimiento |
|---|---|---|---|
| Planta hipotética, motor genérico y frontera de culata, cigüeñal, montaje y ensayo. | [Frontera de trabajo](../../docs/frontera-de-trabajo.md) y [criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md). | Introducción: `subsec:motivacion` y `subsec:objetivos-alcance`; detalle en `subsec:sistema-productivo`. | Redacción pendiente; características técnicas y límites detallados aún por definir. |
| Procedencia de datos, supuestos y límites del caso hipotético. | [Criterio de datos](../../docs/criterio-datos-caso.md). | Metodología: `subsec:sistema-productivo`. | Redacción pendiente de datos concretos; no hay recopilación realizada. |
| Python principal, Simio opcional, detalle selectivo y réplicas con aleatoriedad controlada. | [Criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md). | Metodología: `subsec:modelo-simulacion`. | Redacción pendiente; biblioteca, versiones y parámetros sin fijar. |
| Geometría CAD representativa, revisión y transferencia de parámetros. | [Plan de organización, hito 3](../../plans/organizacion-tfg-planta-motorizacion.md). | Metodología: `subsec:sistema-productivo` y `subsec:modelo-simulacion`. | Redacción pendiente de modelos y parámetros comprobados. |
| Resiliencia y buffers como foco provisional, recuperación de ritmo y acumulación, requisitos y compromisos. | [Criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md). | Introducción para la pregunta; metodología: `subsec:diseno-experimental`. | Pregunta, alternativas, indicadores y umbrales pendientes; no se promete contribución demostrada. |

## Convenciones

- Se usarán prefijos estables: `sec:`, `subsec:`, `fig:`, `tab:`, `eq:` y
  `anejo:`.
- No se usarán números escritos manualmente para remitir a secciones, figuras,
  tablas o ecuaciones.
- Las referencias hacia resultados futuros permanecerán registradas hasta que
  el resultado exista y sea verificable.
