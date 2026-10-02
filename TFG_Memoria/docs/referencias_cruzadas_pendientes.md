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

## Figuras incorporadas el 2026-10-01

`fig:configuraciones-conexiones`, `fig:zonas-mecanizado-culata`,
`fig:mecanizado-medicion-ciguenal`, `fig:recorrido-transferencia`,
`fig:estados-buffer`, `fig:eventos-estado-des`, `fig:verificacion-validacion` y
`fig:busqueda-evaluacion-configuraciones` tienen figura y llamada explicativa
mediante `\figref` en el capítulo 2. Corresponden a FIG-001–FIG-008 y se
resuelven como figuras 2.1–2.8. FIG-004 enlaza además con
`eq:tiempo-transferencia`. Compilación e índice comprobados; no quedan destinos
visuales inexistentes ni referencias a resultados futuros. La sustitución de
FIG-002 por dos vistas conserva la etiqueta y el número 2.2; se actualizan
llamada y pie, con la atribución `enginetechEHF121Image`.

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

## Fotografía histórica FIG-009 — 2026-10-01

La incorporación en 2.1.1 usa `fig:fabricacion-motores-highland-park`, con
llamada mediante `\figref`, título breve de índice y pie que cita
`henryFord1913EngineDepartment`. La etiqueta prevista inicialmente para Mack
Avenue, `fig:primera-fabrica-ford`, no llegó a integrarse: no hay referencias
hacia ese candidato descartado. FIG-009 precede a FIG-001 y pasa a ser la
figura 2.1; FIG-001–FIG-008 se desplazan a 2.2–2.9. Sus etiquetas semánticas se
conservan, por lo que las llamadas se actualizan por compilación. Las
numeraciones y páginas del cierre previo son antecedentes de esa versión.

Llamada, pie e índice comprobados en la versión revisada: figura 2.1 en página
arábiga 4, cita [2], compilación sin referencias ausentes. El archivo de
imagen versionado tiene 724 × 454 px frente a los 750 × 500 px publicados; no
se conserva localmente la fuente y se desconoce la transformación. La ficha y
el plan de figuras registran esta limitación; las demás páginas y números se
mantienen según la evidencia de compilación disponible.

## Refinamiento visual de FIG-007 — 2026-10-01

Se conserva `fig:verificacion-validacion`; la reestilización no modifica su
llamada, procedencia ni relaciones. En la paginación vigente, FIG-009 es 2.1,
FIG-001–FIG-006 son 2.2–2.7, FIG-007 es 2.8 y FIG-008 es 2.9. La Figura 2.8
mantiene sus referencias a validez conceptual, verificación y validez
operacional; la adecuación de los datos sigue vinculada a las tres
representaciones. Tras señalar el autor la pérdida de explicabilidad, se
recuperan la disposición triangular original, las tres conexiones
discontinuas de doble extremo y la leyenda de tipos de línea. Las cajas de
comprobación son rótulos integrados en esas aristas, no nodos aislados. Se
restaura «Verificación de la implementación» y se mantienen los datos en un
rectángulo malva central. La ficha corrige la anterior declaración de
conservación de relaciones y documenta las nueve conexiones recuperadas.
Compilación e inspección visual cerradas: PDF de 38 páginas, figura en la
página arábiga 16, sin advertencias ni referencias ausentes.

## Revisión estilística — 2026-10-02

La edición conserva las 22 etiquetas del capítulo, las nueve llamadas a
figuras y la referencia a la tabla. Los cinco destinos de abreviaturas y sus
enlaces están comprobados en el PDF; permanecen en sus primeras apariciones.
No se añaden destinos ni se trasladan decisiones a capítulos futuros. La
compilación final no presenta referencias sin resolver; capítulo 2 en páginas
arábigas 3–20 del PDF de 38 páginas. La numeración y las ubicaciones vigentes
se mantienen en el [plan de figuras](plan_figuras_diagramas.md).
