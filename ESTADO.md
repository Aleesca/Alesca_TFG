# Estado operativo del proyecto

Fecha de actualización: **2026-09-22**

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
armazón general, del gobierno documental y de un sistema editorial modular para
desarrollar la memoria de forma incremental y trazable. La definición de
capacidades funcionales y su desarrollo todavía no han comenzado.

## Trabajo completado

- Estructura base de directorios para fuentes, datos, cuadernos, pruebas,
  resultados, documentación y planes.
- Entorno de proyecto Python declarado con Python 3.14, `pyproject.toml` y
  `requirements.txt`; actualmente no hay dependencias de ejecución declaradas.
- Plantilla LaTeX trasladada a `TFG_Memoria/`, modularizada en preliminares,
  bloques académicos y esqueletos de anejos.
- Flujo editorial de la memoria con instrucciones locales, índice detallado,
  metodología de redacción y registros separados para requisitos, fuentes,
  citas, figuras y referencias cruzadas.
- Compilación canónica de la memoria con `latexmk` y exclusión de auxiliares
  generados.
- Gobierno documental raíz en [`AGENTS.md`](AGENTS.md).
- Portada, catálogo y reglas de evolución incremental de las especificaciones en
  [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md).

## Trabajo en curso

No hay una capacidad funcional en implementación ni una spec funcional abierta.
El catálogo está preparado, pero aún no contiene `SPEC-001`. En la memoria
quedan pendientes las decisiones autorales necesarias para fijar la hipótesis,
los objetivos específicos y el protocolo experimental.

## Próximos pasos

1. Acordar con los tutores la hipótesis, los objetivos y el alcance experimental
   que gobernarán el índice detallado de la memoria.
2. Acordar y delimitar la primera capacidad funcional del simulador.
3. Confirmar que no tiene una spec propietaria y, si es genuinamente nueva,
   crear `SPEC-001` como borrador o spec vigente según su grado de definición.
4. Desarrollar esa capacidad de forma trazable junto con sus pruebas y la
   documentación pertinente.
5. Confirmar los requisitos formales de entrega y completar
   `TFG_Memoria/docs/requisitos_reglamento.md` con sus fuentes oficiales.

## Bloqueos o inconsistencias

- No se han identificado bloqueos técnicos activos.
- Los requisitos formales detallados de la memoria todavía deben contrastarse
  con la normativa vigente de la EIIIA y con las indicaciones de los tutores.

## Decisiones pendientes

- Confirmar con los tutores la hipótesis, los objetivos específicos, los límites
  del estudio y el protocolo experimental.
- Confirmar si la entrega requiere declaración específica de uso de IA y el
  formato definitivo de los anejos.
- Definir el alcance y el estado inicial de la primera capacidad funcional antes
  de asignar `SPEC-001`.
