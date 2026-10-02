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

## Elegir el siguiente artefacto

- Si falta aclarar intención, alcance o resultado esperado, registra esa
  definición en el plan o documento propietario pertinente. No crees por defecto
  un `definition.md` ni un PRD separado.
- Si la petición es un documento, una investigación o una propuesta, produce el
  entregable adecuado cuando su propósito esté claro. Una preparación temporal
  puede retirarse cuando el entregable absorba toda su función.
- Si la petición introduce o modifica comportamiento técnico, trabaja sobre la
  spec propietaria antes de implementar.
- Crea una spec nueva únicamente para una capacidad genuinamente nueva sin
  propietaria. Una corrección, ampliación o restricción actualiza de forma
  incremental la spec existente y su registro de cambios.

La revisión de propuestas se rige por el plan propietario: el usuario confirma,
descarta o pospone cada decisión. La autorización para preparar el repositorio
no equivale a una orden de comenzar el desarrollo técnico.

## Definir y planificar

La spec debe conservar la estructura exigida por el catálogo y concretar el
comportamiento observable y los criterios de aceptación necesarios para poder
construir y verificar la capacidad. Incluye decisiones de implementación solo
cuando formen parte estable del contrato o de sus restricciones.

Usa un plan o una lista de tareas cuando ayuden a ordenar trabajo sustancial.
Actualiza el plan propietario existente si el trabajo ya forma parte de él. Si
se necesita un plan específico, organízalo por recorridos verificables de
extremo a extremo, con dependencias, aceptación y comprobación proporcionadas.
Señala qué partes pueden ejecutarse en paralelo cuando sean independientes.

No fijes una cantidad de fases, archivos o tareas por adelantado. Los planes y
las tareas son artefactos de trabajo; al completarlos, actualiza su estado o
condénsalos según las reglas del repositorio en lugar de dejarlos como trabajo
activo.

## Ejecutar y cerrar

Implementa desde el estado real del repositorio y conserva el trabajo ajeno.
Cuando aparezca una decisión funcional nueva, actualiza primero la spec y
después los artefactos dependientes. Verifica los criterios de aceptación con
las comprobaciones pertinentes.

Al cerrar, revisa conjuntamente:

- spec y registro de cambios;
- implementación y pruebas;
- datos, configuración, ejecución y resultados afectados;
- documentación y memoria que consuman esa evidencia;
- catálogo y planes propietarios cuando cambie su información.

El resultado debe permitir relacionar la decisión funcional con su evidencia
sin duplicar la misma explicación en varios documentos.
