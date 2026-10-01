# Estado operativo del proyecto

Fecha de actualización: **2026-10-01**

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
armazón general, del gobierno documental, de un sistema editorial modular y de
cinco fuentes de contexto originales. Se está puliendo el flujo previo
al desarrollo; la definición de capacidades funcionales y el TFG técnico aún
no han comenzado.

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
- Estilo bibliográfico IEEE confirmado e integrado en el flujo académico: la
  skill de redacción LaTeX utiliza un extracto operativo de las directrices y
  patrones por tipo documental de la guía aportada; la configuración de citas
  evita comprimir secuencias numéricas en intervalos.
- Inclusión confirmada de un apartado no numerado «Declaración de uso de IA
  generativa» inmediatamente antes de la introducción y dentro de la misma
  paginación arábiga que el cuerpo. La estructura está incorporada en
  `TFG_Memoria/main.tex`; su redacción definitiva sigue pendiente de la política
  aplicable, las indicaciones de los tutores y el uso efectivo que deba
  declararse.
- Compilación canónica de la memoria con `latexmk` y exclusión de auxiliares
  generados.
- Gobierno documental raíz en [`AGENTS.md`](AGENTS.md).
- Portada, catálogo y reglas de evolución incremental de las especificaciones en
  [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md).

- Organización del trabajo en seis hitos dependientes de evidencia, con reparto
  de responsabilidades por directorio y reglas de trazabilidad incorporadas.
- Los cuatro documentos antes situados en `contexto_proyecto/` y la declaración
  de intenciones posterior se han conservado íntegros en
  [`references/propuestas-pendientes/`](references/propuestas-pendientes/README.md).
  El [plan de planta de motorización](plans/organizacion-tfg-planta-motorizacion.md)
  identifica sus aportaciones y registra su estado sin convertirlas en reglas.
- Flujo previo al desarrollo confirmado por el usuario: seis hitos por
  evidencia, decisiones revisadas por bloques con estados propuesta,
  confirmada, descartada o pospuesta, y comienzo técnico solo por orden expresa.
- [Frontera de trabajo general](docs/frontera-de-trabajo.md) confirmada para
  una planta hipotética de un motor genérico sin marca ni modelo comercial,
  real o inventado: mecanizado y controles de calidad de culata y cigüeñal; el
  bloque motor queda fuera del alcance. Se mantienen
  componentes comprados, montaje y ensayo final.
- [Criterio inicial de datos](docs/criterio-datos-caso.md) confirmado: si faltan
  JATO o datos industriales utilizables, podrán emplearse fuentes públicas y
  supuestos explícitos con procedencia y límites registrados. El usuario prevé
  consultar JATO como referencia sobre fabricantes y contexto del sector; la
  posible aplicación de sus datos a la demanda del caso sigue pendiente.
- [Criterio inicial de modelado y evaluación](docs/criterio-inicial-modelado-evaluacion.md)
  confirmado: diseño integral de una planta de motorización, con mecanizado y
  control de calidad de culata y cigüeñal, resiliencia y buffers como foco
  provisional; motor genérico y planta hipotética; Python como
  plataforma principal para simulación de eventos discretos y réplicas
  Montecarlo; detalle selectivo, verificación
  previa y comparación mediante requisitos y compromisos.
- Decisión metodológica CAD confirmada el 2026-09-26: el caso base incluirá
  preforma y pieza final representativas de culata y cigüeñal, con parámetros y
  dimensiones trazables; Simio queda condicionado a licencia y utilidad. El
  [plan](plans/organizacion-tfg-planta-motorizacion.md) ya define el recorrido
  operativo de modelado, revisión, extracción y transferencia a Python para el
  futuro hito 3, sin dar aún por validados modelos del caso ni crear una skill CAD.
- El usuario ha aportado dos [exportaciones STEP iniciales de culata y
  cigüeñal](data/cad/README.md), conservadas en `data/cad/` para su revisión en
  el hito 3. Su estado geométrico, cotas y procedencia siguen pendientes de
  comprobar; todavía no constan allí los archivos editables ni los parámetros
  derivados.
- Preparación técnica MCP confirmada como tarea separada: probar el MCP oficial
  local de Fusion con Codex antes del modelado del caso. Su dirección local está
  registrada en `.codex/config.toml`, configuración local excluida de Git.
  Fusion lo tiene activado y una conexión MCP local verificó descubrimiento de herramientas,
  creación y edición paramétrica, inspección y exportación STEP de una pieza
  temporal. Queda comprobar que Codex lo cargue como herramienta nativa después
  de recargar su configuración; esta tarea aún no lo muestra en su lista.
- Flujos de trabajo del agente adaptados al TFG para definir capacidades,
  redactar documentación, revisar la arquitectura de información y preparar
  commits pequeños. El flujo funcional reutiliza el catálogo y el plan vigentes,
  sin introducir PRD ni planes paralelos por defecto.
- Arquitectura del estado del arte acordada y registrada en el
  [índice de la memoria](TFG_Memoria/docs/indice_detallado_memoria.md): evolución
  de la fabricación del motor, tecnologías actuales de fabricación y montaje,
  diseño y simulación de la planta, enfoques contemporáneos, síntesis crítica y
  posicionamiento. El esqueleto LaTeX y el plan de fuentes reflejan esta guía.
- Anejo de código confirmado como obligatorio para la entrega final. Su
  esqueleto incorporará los listados desde el código fuente versionado y los
  relacionará con la revisión que produzca las ejecuciones reproducibles.
- Criterio editorial del resumen fijado en menos de 300 palabras.

## Trabajo en curso

La organización documental está implantada. La frontera operativa quedó
delimitada el 2026-09-26 a culata y cigüeñal, excluyendo el bloque motor; el
2026-10-01 se confirmó que el motor será genérico y no se identificarán
fabricante, marca ni modelo comercial. El hito 1, alineación y confirmación del
usuario, sigue abierto: la frontera general, el criterio alternativo de datos,
la incorporación de CAD al hito 3 y la preparación MCP separada están
registradas. La pregunta verificable, las características técnicas del motor
genérico, la base y el valor de la demanda, los datos, los parámetros, la
biblioteca, los umbrales y el protocolo definitivo siguen pendientes hasta el
hito que los necesite. Los hitos 2 a 6 no
han comenzado; la validación e integración de las exportaciones CAD en el
caso y el desarrollo técnico esperan una orden expresa del usuario. Fusion está
instalado; Simio no aparece instalado en este equipo.

No hay una capacidad funcional en implementación ni una spec funcional abierta.
El catálogo aún no contiene `SPEC-001`. El objetivo general está orientado hacia
el diseño integral de la planta limitada operativamente a culata y cigüeñal,
con resiliencia y buffers como foco provisional; la hipótesis, los objetivos
específicos y el protocolo experimental siguen pendientes.

## Próximos pasos

1. Mantener el registro de propuestas como referencia y resolver cada detalle
   técnico solo cuando el hito correspondiente lo necesite.
2. Al recibir una orden expresa de inicio, revisar las decisiones mínimas para
   el primer desarrollo, cerrar el hito 1 si su base es suficiente y delimitar
   la primera capacidad antes de crear `SPEC-001` conforme al catálogo.

## Bloqueos o inconsistencias

- No se han identificado bloqueos técnicos activos.
- Los documentos de contexto se han leído y catalogado, pero la mayoría de sus
  elecciones técnicas concretas no están confirmadas. La nota del antecedente
  remite a un PDF que habrá que contrastar antes de usar sus afirmaciones en la
  memoria.
- No se han recopilado datos del caso ni iniciado modelos de simulación,
  experimentos o redacción de capítulos de la memoria como parte de esta
  preparación. Las exportaciones CAD iniciales aún no se han validado para el
  caso base.
- La sigla «P-F» heredada queda pendiente de justificar; su marcador suelto se
  ha retirado del cuerpo y la lista de abreviaturas no se mostrará hasta que
  contenga entradas definidas y utilizadas.

## Decisiones pendientes

- Confirmar con el usuario la pregunta o hipótesis, los objetivos específicos,
  los límites detallados del estudio y el protocolo experimental, partiendo del
  [criterio inicial confirmado](docs/criterio-inicial-modelado-evaluacion.md).
- Completar la declaración de uso de IA generativa conforme al uso efectivo y
  dar contenido a los anejos cuando exista evidencia que incorporar.
- Definir el alcance y el estado inicial de la primera capacidad funcional antes
  de asignar `SPEC-001`.
- Revisar la cadena propuesta completa en los hitos pertinentes, incluida
  selección del caso, emplazamiento, manutención y evaluación económica.
- Antes del primer desarrollo, confirmar el trazador como primera capacidad y
  su contrato mínimo; CSV/JSON es candidato y los informes JATO son posibles
  entradas, no datos disponibles.
- Comprobar en una sesión nueva de Codex que el MCP de Fusion aparece como
  herramienta nativa. Revisar las exportaciones STEP iniciales y resolver los
  formatos de exportación definitivos y el contrato de parámetros CAD al
  preparar el caso base del hito 3.
