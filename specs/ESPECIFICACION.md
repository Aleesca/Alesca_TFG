# Colección de especificaciones funcionales

## Propósito

Esta portada organiza las especificaciones funcionales del proyecto. Sirve como catálogo y punto de entrada para localizar la intención funcional vigente y los requisitos técnicos de cada capacidad.

La colección se rige por las directrices de [`AGENTS.md`](../AGENTS.md).

## Principios de organización

- Cada capacidad funcional estable tiene una única spec propietaria.
- Las specs se separan por capacidad técnica, no por herramientas, tareas o fases.
- Los cambios de una capacidad existente se incorporan incrementalmente a su spec propietaria.
- Una spec nueva corresponde exclusivamente a una capacidad funcional genuinamente nueva.
- Las specs expresan la intención funcional y los requisitos; el código y las pruebas verifican la implementación real.

## Catálogo de especificaciones

| ID | Nombre | Alcance | Estado | Archivo |
|---|---|---|---|---|
| SPEC-001 | Evaluación reproducible de emplazamientos mediante AHP e indicadores | Modelo de entradas y evaluación AHP de espacios industriales físicos (naves en compra/alquiler y parcelas), ponderaciones, consistencia, admisibilidad, puntuaciones y análisis de sensibilidad. | Vigente | [SPEC-001-evaluacion-emplazamientos-ahp.md](SPEC-001-evaluacion-emplazamientos-ahp.md) |

## Identificación y estructura

Los archivos siguen la convención `SPEC-NNN-nombre.md`, donde `NNN` es un identificador secuencial de tres cifras y `nombre` es un descriptor breve en minúsculas con guiones.

Cada especificación contiene:
1. **Identificación y estado:** ID, nombre descriptivo y estado (`Borrador`, `Vigente`, `Obsoleta`).
2. **Propósito:** objetivo y resultado funcional que persigue la capacidad.
3. **Alcance y límites:** fronteras funcionales y requisitos cubiertos.
4. **Comportamiento esperado:** reglas de cálculo, lógica y respuestas verificables del sistema.
5. **Criterios de aceptación:** condiciones observables de conformidad.
6. **Dependencias:** entradas de datos, módulos y condiciones técnicas necesarias.
