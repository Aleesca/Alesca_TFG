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

La [separación de planificación e implementación](../../../AGENTS.md#invariante-global-separación-de-planificación-e-implementación)
rige este flujo: la orden de implementar cierra el plan presentado sin otra
confirmación. En ejecución, el plan queda íntegramente en lectura y el
seguimiento va en `plans/ejecucion/<nombre-del-plan>.md`.

## Elegir el siguiente artefacto

- Si falta aclarar intención, alcance o resultado esperado, registra esa
  definición en el plan o documento propietario pertinente durante la
  planificación. Si la carencia aparece en ejecución y exige cambiar el acuerdo,
  registra la incidencia y detén toda la implementación. No crees por defecto
  un `definition.md` ni un PRD separado.
- Si la petición es un documento, una investigación o una propuesta, produce el
  entregable adecuado cuando su propósito esté claro. Una preparación temporal
  que no sea un plan cerrado puede retirarse cuando el entregable absorba toda
  su función.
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
Durante la planificación, actualiza el plan propietario existente si el trabajo
ya forma parte de él. Si se necesita un plan específico, organízalo por recorridos
verificables de extremo a extremo, con dependencias, aceptación y comprobación
proporcionadas.
Señala qué partes pueden ejecutarse en paralelo cuando sean independientes.

No fijes una cantidad de fases, archivos o tareas por adelantado. El plan puede
ser un archivo o un mensaje acordado en chat. Una vez cerrado, conserva también
sus casillas y estados; registra el avance y el cierre en el seguimiento de
ejecución, sin condensar ni reescribir el plan.

## Ejecutar y cerrar

Implementa desde el estado real del repositorio y conserva el trabajo ajeno.
Registra la orden autorizada y el SHA-256 inicial del plan si es un archivo, o
identifica el mensaje autorizado si está en el chat. Aplica las decisiones
resueltas en planificación y verifica los criterios de aceptación con las
comprobaciones pertinentes.

Una decisión funcional nueva o un hallazgo que cambie alcance, estrategia,
secuencia, dependencias, entregables o aceptación exige registrar su descripción
e impacto, conservar el trabajo y detener toda la implementación. No ajustes
el plan, la spec ni otros requisitos para acomodar el resultado. Solo el usuario
puede reabrir explícitamente la planificación; se revisan incrementalmente los
documentos propietarios y se requiere una nueva orden de implementar.

Al cerrar, revisa conjuntamente:

- spec y registro de cambios;
- implementación y pruebas;
- datos, configuración, ejecución y resultados afectados;
- documentación y memoria que consuman esa evidencia;
- catálogo cuando cambie su metainformación conforme a lo acordado;
- registro de ejecución e integridad del plan cerrado, comparando su SHA-256
  con el inicial si es un archivo.

El resultado debe permitir relacionar la decisión funcional con su evidencia
sin duplicar la misma explicación en varios documentos.
