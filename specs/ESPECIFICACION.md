# Colección de especificaciones funcionales

## Propósito

Esta portada organiza las especificaciones funcionales del proyecto. No es una
especificación monolítica ni contiene requisitos propios de una capacidad: sirve
como catálogo, convención de mantenimiento y punto de entrada para localizar la
intención funcional vigente.

La colección se rige también por [`AGENTS.md`](../AGENTS.md). La implementación
se comprueba en los artefactos afectados; el trabajo pendiente se consulta en
su plan propietario y el avance de una ejecución autorizada en
`plans/ejecucion/<nombre-del-plan>.md`, sin duplicarlos aquí.

## Planificación e implementación

La [invariante global de separación](../AGENTS.md#invariante-global-separación-de-planificación-e-implementación)
rige también el mantenimiento de specs. La intención funcional y las decisiones
necesarias se resuelven durante la planificación. La orden del usuario de
implementar cierra el plan presentado, en archivo o chat, sin una confirmación
adicional; se ejecuta lo acordado y se conserva íntegro el plan.

Si un hallazgo exige cambiar alcance, estrategia, secuencia, dependencias,
entregables o aceptación, se registra su descripción e impacto en el seguimiento,
se conserva el trabajo y se detiene toda la implementación. No se adapta el
plan, la spec ni otros requisitos al resultado. Solo una instrucción explícita
del usuario reabre la planificación; los documentos propietarios se revisan
incrementalmente y se necesita una nueva orden de implementar.

El registro de ejecución identifica la orden autorizada, el estado, las
incidencias y las verificaciones. Para un plan en archivo registra su SHA-256
inicial y lo compara al cerrar; para un plan en chat identifica el mensaje
autorizado. Las evidencias permanecen en sus registros propietarios y se
enlazan desde el seguimiento.

## Principios de organización

- Cada capacidad funcional estable tiene una única spec propietaria.
- Las specs se separan por capacidad, no por tecnología, fase temporal, tarea o
  persona responsable.
- Los cambios de una capacidad existente se incorporan incrementalmente a su
  spec propietaria y a su registro de cambios.
- Una spec nueva solo corresponde a una capacidad funcional genuinamente nueva
  que no pertenezca al alcance de ninguna spec vigente.
- El código y las pruebas muestran la realidad implementada; las specs vigentes
  expresan la intención funcional. Una divergencia debe hacerse explícita y
  resolverse, no ocultarse modificando uno de los dos lados sin trazabilidad.

## Catálogo

Última actualización del catálogo: **2026-10-13**.

| ID | Nombre | Alcance | Estado | Archivo | Última actualización |
|---|---|---|---|---|---|
| SPEC-001 | Evaluación reproducible de emplazamientos mediante AHP e indicadores | Libro de entradas y evaluación AHP de espacios industriales físicos (naves en compra/alquiler y parcelas), pesos, consistencia, admisibilidad, puntuaciones y sensibilidad; sin simulación productiva. | Vigente | [SPEC-001-evaluacion-emplazamientos-ahp.md](SPEC-001-evaluacion-emplazamientos-ahp.md) | 2026-10-13 |

## Identificación y estados

Los archivos siguen la convención `SPEC-NNN-nombre.md`, donde `NNN` es un número
secuencial de tres cifras y `nombre` es breve, estable y escrito en minúsculas
con guiones. Los identificadores asignados no se reutilizan. Para crear una spec
se toma el número posterior al mayor identificador histórico del catálogo,
incluidas las specs obsoletas.

Cada spec tendrá uno de estos estados:

- **Borrador**: la intención aún está en definición y no constituye el contrato
  funcional vigente.
- **Vigente**: es la referencia funcional aplicable a su capacidad.
- **Obsoleta**: ya no es aplicable. Debe conservarse y señalar de forma explícita
  el identificador y el enlace de la spec que la sustituye.

No puede haber dos specs vigentes propietarias de la misma capacidad.

## Estructura obligatoria de una spec

Toda spec debe contener, como mínimo, las secciones siguientes:

1. **Identificación**: ID, nombre, estado, fecha de última actualización y, si
   está obsoleta, spec que la sustituye.
2. **Propósito**: problema y resultado funcional que persigue.
3. **Alcance y exclusiones**: límites inequívocos de la capacidad.
4. **Comportamiento esperado**: reglas y respuestas observables, sin depender
   innecesariamente de detalles de implementación.
5. **Criterios de aceptación**: condiciones verificables de conformidad.
6. **Decisiones y restricciones**: elecciones vigentes, límites y justificación
   relevante.
7. **Dependencias**: otras capacidades, datos o condiciones necesarias.
8. **Registro de cambios**: tabla cronológica con fecha ISO (`AAAA-MM-DD`),
   resumen y motivo del cambio.

El registro de cambios complementa el historial Git; no lo sustituye. Debe
explicar la evolución funcional, no enumerar ediciones puramente tipográficas.

## Localizar la spec propietaria

Antes de modificar una capacidad funcional:

1. Definir la capacidad funcional afectada desde el punto de vista del usuario
   o del sistema, no desde el archivo o la tecnología que se editará.
2. Buscarla por ID, nombre y alcance en el catálogo.
3. Leer las specs candidatas, incluidas sus exclusiones y dependencias.
4. Seleccionar una sola spec propietaria y resolver allí el ajuste incremental
   durante la planificación.
5. Si hay solapamiento, aclarar los límites de las specs existentes antes de
   continuar; no se crea una spec para esquivar el conflicto.

Si los artefactos contradicen la spec localizada, se hace explícita la
divergencia antes de resolverla; la implementación no redefine por sí sola los
requisitos.

## Modificar una capacidad existente

Una corrección, ampliación, restricción o cambio de comportamiento de una
capacidad existente se procesa así:

1. Editar las secciones afectadas de la misma spec, sin reescribirla desde cero.
2. Mantener coherentes alcance, comportamiento, decisiones, dependencias y
   criterios de aceptación.
3. Añadir una entrada fechada al registro de cambios con el resumen y el motivo.
4. Actualizar la fila del catálogo si cambian nombre, alcance, estado, archivo o
   fecha de actualización.
5. Tras la orden de implementar, sincronizar implementación, pruebas y
   documentos propietarios conforme a lo acordado. Los avances y el cierre se
   registran fuera del plan cerrado; los registros especializados se actualizan
   solo si no actúan como ese plan.

Los pasos 1–4 resuelven el cambio de intención en planificación. Una decisión
funcional nueva durante la ejecución exige detenerla y aplicar la regla de
reapertura anterior.

Por ejemplo, variar una regla de cálculo de una capacidad ya catalogada conduce
a editar su spec vigente y registrar el cambio; no a asignar otro `SPEC-NNN`.

## Crear una capacidad nueva

Solo se crea una spec si, tras revisar el catálogo y los alcances existentes, la
capacidad nueva no tiene propietaria. Su definición se resuelve durante la
planificación. En ese caso:

1. Asignar el siguiente ID secuencial no reutilizado (`SPEC-001` inicialmente).
2. Crear el archivo con la estructura obligatoria y estado `Borrador` o
   `Vigente`, según el grado real de definición.
3. Incorporarlo al catálogo con enlace relativo y fecha de actualización.
4. Revisar dependencias y límites con las demás specs para evitar duplicidades.

La introducción de una biblioteca, un módulo o una fase de trabajo no justifica
por sí sola una spec nueva: debe existir una capacidad funcional diferenciada.

## Sustituir una spec

Una spec solo se sustituye cuando una reorganización funcional introduce una o
varias capacidades genuinamente nuevas y la capacidad anterior deja de existir
como tal. La spec anterior no se elimina: se marca como `Obsoleta`, enlaza la
spec sucesora y registra la fecha y el motivo. El catálogo conserva ambas filas
y señala con claridad cuál está vigente. Un cambio dentro de los límites de la
capacidad actual se resuelve mediante actualización incremental y nunca mediante
sustitución.
