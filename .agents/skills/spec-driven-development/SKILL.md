---
name: spec-driven-development
description: Define, update and plan functional capabilities in this TFG before implementation. Use when a capability is new, changes behavior or acceptance criteria, or still has material unresolved requirements.
---

# Desarrollo guiado por especificaciones del TFG

Convierte una necesidad funcional en el siguiente artefacto útil y mantiene
alineadas la intención, la implementación y la evidencia. No impone una cadena
de documentos cuando la tarea ya está suficientemente definida.

## Referencias obligatorias

Antes de cambiar una capacidad funcional:

1. Lee el `AGENTS.md` aplicable e inspecciona el estado de Git.
2. Consulta `specs/ESPECIFICACION.md`, localiza la única spec propietaria y
   léela completa.
3. Contrasta la intención con el código, las pruebas, los datos, los resultados
   y los planes afectados.

Las reglas del catálogo prevalecen sobre cualquier estructura genérica propuesta
por esta skill.

La planificación y ejecución se rigen por [AGENTS.md](../../../AGENTS.md):
la orden de implementar autoriza la ejecución del trabajo acordado en el chat
o en un archivo transitorio `TASK.md`.

## Elegir el siguiente artefacto

- Si falta aclarar intención o alcance, conviene precisar la definición durante
  la fase de planificación directamente en el chat.
- Si la petición introduce o modifica comportamiento técnico, se actualiza
  la spec propietaria correspondiente en `specs/`.
- Se crea una spec nueva únicamente para una capacidad técnica genuinamente nueva.
  Una ampliación o ajuste de comportamiento se incorpora incrementalmente en la
  spec existente.

## Definir y planificar

La spec describe el comportamiento observable y los criterios de aceptación
necesarios para construir y verificar la capacidad.

El alcance se planifica directamente en el diálogo del chat. Cuando una tarea
extensa requiera estructuración temporal en disco, se utiliza un único archivo
`TASK.md` en la raíz del repositorio.

## Ejecutar y cerrar

La implementación parte del estado real del repositorio y se ciñe estrictamente
a lo acordado, sin intervenir en áreas no solicitadas.

Al cerrar, se revisa conjuntamente:
- La spec propietaria y los requisitos vigentes.
- La implementación y sus pruebas automatizadas asociadas.
- Los artefactos de resultados o memoria directamente involucrados.

Al completar la entrega, se retira el archivo `TASK.md` de la raíz del
repositorio, delegando el registro cronológico a Git.

El resultado debe permitir relacionar la decisión funcional con su evidencia
sin duplicar la misma explicación en varios documentos.
