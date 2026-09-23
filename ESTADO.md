# Estado operativo del proyecto

Fecha de actualización: **2026-09-23**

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

- Organización del trabajo en seis hitos dependientes de evidencia, con reparto
  de responsabilidades por directorio y reglas de trazabilidad incorporadas.
- Registro de revisión preparado en el
  [plan de planta de motorización](plans/organizacion-tfg-planta-motorizacion.md),
  sin atribuir aprobación a las propuestas externas.
- Flujos de trabajo del agente adaptados al TFG para definir capacidades,
  redactar documentación, revisar la arquitectura de información y preparar
  commits pequeños. El flujo funcional reutiliza el catálogo y el plan vigentes,
  sin introducir PRD ni planes paralelos por defecto.

## Trabajo en curso

La organización documental del plan está implantada. El hito 1, alineación y
aprobación, sigue pendiente de revisión con los tutores: no existe todavía una
base aprobada. Los hitos 2 a 6 no han comenzado.

No hay una capacidad funcional en implementación ni una spec funcional abierta.
El catálogo aún no contiene `SPEC-001`. La hipótesis, los objetivos específicos y
el protocolo experimental siguen pendientes; el índice y las decisiones
editoriales se actualizarán incrementalmente cuando se acuerden.

## Próximos pasos

1. Identificar y revisar con los tutores los cuatro documentos externos y
   registrar cada propuesta y su resolución en el plan, con evidencia.
2. Acordar alcance, objetivos, exclusiones y metodología, resolver contradicciones
   y sincronizar las decisiones aprobadas, el índice y los registros autorales.
3. Si se confirma el comienzo propuesto, delimitar la primera capacidad como el
   recorrido reproducible desde un caso versionado hasta sus KPI y crear
   `SPEC-001` conforme al catálogo antes del desarrollo.
4. Continuar con los hitos de trazador mínimo, caso base, alternativas integradas,
   robustez y cierre reproducible, sujetos a sus criterios de aceptación.
5. Confirmar los requisitos formales de entrega y completar
   `TFG_Memoria/docs/requisitos_reglamento.md` con sus fuentes oficiales.

## Bloqueos o inconsistencias

- No se han identificado bloqueos técnicos activos.
- Los cuatro documentos externos no están identificados ni disponibles en el
  plan; su contenido y aprobación no se han verificado. Esto impide cerrar el
  hito de alineación, pero no la organización documental.
- No se han recopilado datos ni iniciado modelos, experimentos o redacción de
  memoria como parte de esta reorganización.
- Los requisitos formales detallados de la memoria todavía deben contrastarse
  con la normativa vigente de la EIIIA y con las indicaciones de los tutores.

## Decisiones pendientes

- Confirmar con los tutores la hipótesis, los objetivos específicos, los límites
  del estudio y el protocolo experimental.
- Confirmar si la entrega requiere declaración específica de uso de IA y el
  formato definitivo de los anejos.
- Definir el alcance y el estado inicial de la primera capacidad funcional antes
  de asignar `SPEC-001`.
- Confirmar la cadena propuesta completa, incluida selección del caso,
  emplazamiento, manutención y evaluación económica, sin asumir aprobación.
- Confirmar el trazador como primera capacidad y su contrato mínimo; CSV/JSON
  es candidato y los informes JATO son posibles entradas, no datos disponibles.
