# Estado operativo del proyecto

Fecha de actualización: **2026-09-21**

Esta página es una fotografía reemplazable del estado actual, no una bitácora.
El historial se conserva en Git y, para la evolución funcional, en el registro
de cambios de cada spec. El catálogo vigente está en
[`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md).

## Objetivo del TFG

Diseñar y optimizar la capacidad y la distribución en planta para el mecanizado
y montaje de motores mediante simulación de eventos discretos, conforme al
título actualmente mostrado en la portada de la memoria.

## Fase actual

Preparación y estructuración inicial del proyecto. El repositorio dispone del
armazón de trabajo y acaba de incorporar su sistema de gobernanza documental;
la definición de capacidades funcionales y su desarrollo todavía no han
comenzado.

## Trabajo completado

- Estructura base de directorios para fuentes, datos, cuadernos, pruebas,
  resultados, documentación y planes.
- Entorno de proyecto Python declarado con Python 3.14, `pyproject.toml` y
  `requirements.txt`; actualmente no hay dependencias de ejecución declaradas.
- Plantilla LaTeX del TFG, recursos gráficos, bibliografía base y PDF generado.
- Gobierno documental raíz en [`AGENTS.md`](AGENTS.md).
- Portada, catálogo y reglas de evolución incremental de las especificaciones en
  [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md).

## Trabajo en curso

No hay una capacidad funcional en implementación ni una spec funcional abierta.
El catálogo está preparado, pero aún no contiene `SPEC-001`.

## Próximos pasos

1. Acordar y delimitar la primera capacidad funcional del proyecto.
2. Confirmar que no tiene una spec propietaria y, si es genuinamente nueva,
   crear `SPEC-001` como borrador o spec vigente según su grado de definición.
3. Desarrollar esa capacidad de forma trazable junto con sus pruebas y la
   documentación pertinente.
4. Resolver la discrepancia del título español en la memoria LaTeX.

## Bloqueos o inconsistencias

- No se han identificado bloqueos técnicos activos.
- La portada de `TFG_Template/main.tex` contiene el nuevo título sobre diseño y
  optimización de capacidad y distribución en planta mediante simulación de
  eventos discretos. La ficha de resumen del mismo archivo conserva el título
  español anterior: «Planificación y optimización del flujo de procesos
  productivos mediante investigación operativa». Esta inconsistencia queda
  registrada, pero su corrección está fuera del reajuste documental actual.

## Decisiones pendientes

- Confirmar la redacción española definitiva y unificar el título en la portada
  y la ficha de resumen de la memoria.
- Definir el alcance y el estado inicial de la primera capacidad funcional antes
  de asignar `SPEC-001`.
