# Plan: Reajuste de la gobernanza documental

> Fuente: solicitud de reorganización documental del proyecto.

## Ajuste vigente — 2026-10-02

Por decisión del usuario se retira `ESTADO.md` y su consulta y actualización
obligatorias para reducir la duplicación y el contexto procesado en cada tarea.
No se crea otro resumen global. Git conserva el historial de ediciones; cada
documento propietario conserva la información vigente de su ámbito.

La consulta parte de las instrucciones aplicables y de los documentos afectados,
buscando las secciones pertinentes y ampliando la lectura ante dependencias o
contradicciones. Para un cambio funcional se sigue leyendo completa la spec
propietaria. Los requisitos, decisiones, supuestos, fuentes y evidencia mantienen
sus registros; los retoques menores que no los alteren quedan en Git.

Los pendientes técnicos ya están en el plan de organización, los datos CAD en
su README y las decisiones académicas en los registros de la memoria. La
justificación pendiente de «P-F» se conserva en los criterios editoriales.
Las instrucciones raíz y locales, las skills y los enlaces operativos se
ajustan al mismo criterio. La retirada no inicia el desarrollo técnico ni
introduce una capacidad funcional.

Las secciones siguientes conservan el diseño inicial como antecedente. Sus
indicaciones sobre crear o mantener `ESTADO.md` quedan sustituidas por este ajuste.

## Resumen

Crear un sistema documental vivo compuesto por:

- `AGENTS.md`: reglas operativas, jerarquía y resolución de conflictos.
- `specs/ESPECIFICACION.md`: portada, índice y dinámica de la colección de especificaciones.
- `ESTADO.md`: fotografía operativa del proyecto.
- Las modificaciones futuras partirán siempre del estado actual y ajustarán incrementalmente las specs existentes; no se reiniciará la tarea ni se reescribirá una especificación completa.

No habrá cambios en código, APIs, dependencias ni archivos LaTeX.

## Decisiones documentales

- **Jerarquía normativa**: instrucciones externas de mayor autoridad → `AGENTS.md` aplicable más cercano → `AGENTS.md` raíz → spec funcional vigente → documentación general.
- **Especialización**: futuros `AGENTS.md` anidados podrán concretar reglas dentro de su ámbito, pero no debilitar las reglas marcadas como invariantes globales.
- **Estado real**: código y pruebas describen lo implementado; si contradicen `ESTADO.md`, se corregirá la fotografía sin reinterpretar silenciosamente las specs.
- **Organización de specs**: una spec por capacidad funcional estable, identificada como `SPEC-NNN-nombre.md`; no se organizarán por tecnología, fase temporal o persona.
- **Estados de una spec**: `Borrador`, `Vigente` u `Obsoleta`. Una spec obsoleta indicará cuál la sustituye.
- **Trazabilidad**: cada spec incluirá un registro breve de cambios con fecha, resumen y motivo, además del historial Git.
- **Nueva spec**: solo se permitirá cuando aparezca una capacidad funcional nueva sin una spec propietaria. Las correcciones, ampliaciones o cambios de una capacidad existente modificarán su spec actual.

## Fase 1: Gobierno del repositorio

**Historia cubierta**: cualquier agente puede determinar qué instrucciones aplicar y cómo continuar un trabajo existente.

### Qué construir

Crear `AGENTS.md` en la raíz con:

- Propósito, ámbito y jerarquía documental.
- Reglas de prevalencia y tratamiento de contradicciones.
- Obligación de inspeccionar el estado y los cambios existentes antes de actuar.
- Flujo de consulta de `ESTADO.md` y de la spec aplicable.
- Regla global e invariante, formulada de manera destacada: ante una modificación no se creará de nuevo una spec completa ni se reiniciará la tarea; se continuará desde el estado actual y se ajustarán incrementalmente las specs existentes.
- Excepción explícita para capacidades genuinamente nuevas.
- Obligación de actualizar spec, pruebas/documentación afectada y `ESTADO.md` cuando corresponda.

### Criterios de aceptación

- [ ] La jerarquía permite resolver conflictos sin recurrir a la fecha del archivo.
- [ ] Se diferencia entre reglas normativas y descripción del estado implementado.
- [ ] Los futuros `AGENTS.md` anidados tienen límites claros.
- [ ] La prohibición de rehacer specs o reiniciar tareas aparece como invariante inequívoca.

## Fase 2: Sistema vivo de especificaciones

**Historia cubierta**: las especificaciones se organizan lógicamente y evolucionan sin duplicarse.

### Qué construir

Crear `specs/ESPECIFICACION.md` como portada e índice de la colección, no como especificación funcional monolítica. Incluirá:

- Propósito y principios de organización.
- Tabla catálogo con ID, nombre, alcance, estado, archivo y última actualización.
- Convención `SPEC-NNN-nombre.md`, comenzando por `SPEC-001`.
- Plantilla lógica obligatoria para futuras specs: identificación, propósito, alcance y exclusiones, comportamiento esperado, criterios de aceptación, decisiones y restricciones, dependencias y registro de cambios.
- Flujo para localizar la spec propietaria antes de modificar el proyecto.
- Procedimiento de actualización incremental y criterio estricto para crear una spec nueva.
- Regla para marcar specs obsoletas sin borrar su trazabilidad.

Inicialmente, el catálogo indicará que todavía no existen specs funcionales.

### Criterios de aceptación

- [ ] La portada explica cómo organizar y mantener la colección sin entrar en detalles de programación.
- [ ] Una capacidad existente tiene una única spec propietaria.
- [ ] El procedimiento distingue inequívocamente entre modificar y crear.
- [ ] Los enlaces y estados previstos permiten ampliar la colección sin reorganizarla.

## Fase 3: Estado operativo enlazado

**Historia cubierta**: una persona o agente puede retomar el proyecto sin reconstruir su contexto.

### Qué construir

Crear `ESTADO.md` como fotografía reemplazable, no como bitácora, con:

- Fecha de actualización.
- Objetivo del TFG.
- Fase actual.
- Trabajo completado.
- Trabajo en curso.
- Próximos pasos.
- Bloqueos o inconsistencias.
- Decisiones pendientes.
- Enlace a `specs/ESPECIFICACION.md`.

El estado inicial reflejará el armazón actual: estructura base, entorno Python y plantilla LaTeX existentes; gobernanza documental recién incorporada y ausencia de specs funcionales. Registrará como pendiente que la portada LaTeX contiene el nuevo título, mientras la ficha de resumen conserva el título español anterior, sin corregirlo en este cambio.

### Criterios de aceptación

- [ ] El documento permite conocer el siguiente paso sin revisar todo el historial Git.
- [ ] No duplica el catálogo ni los requisitos de las specs.
- [ ] Se actualiza sustituyendo la fotografía anterior cuando cambia el estado relevante.
- [ ] La inconsistencia actual del título queda registrada como pendiente.

## Verificación

- Comprobar que todos los enlaces Markdown entre los tres documentos resuelven.
- Simular un cambio de una capacidad existente: debe conducir a editar su misma spec y añadir una entrada de cambios.
- Simular una capacidad genuinamente nueva: debe conducir a asignar el siguiente `SPEC-NNN` y registrarlo en la portada.
- Simular un conflicto entre reglas raíz y anidadas: prevalece la regla más específica salvo invariantes globales.
- Simular un `ESTADO.md` desactualizado frente al repositorio: se corrige el estado sin alterar silenciosamente la intención funcional.
- Confirmar mediante Git que solo se añaden el plan y los tres artefactos documentales previstos.

## Supuestos

- Toda la documentación nueva se redactará en español.
- `AGENTS.md` aplicará a todo el repositorio.
- `ESTADO.md` será una instantánea operativa; Git y los registros de cada spec conservarán el historial.
- No se creará todavía `SPEC-001`: primero se establece la colección y su gobierno.
- La corrección del título dentro de la plantilla LaTeX queda fuera de este reajuste.
