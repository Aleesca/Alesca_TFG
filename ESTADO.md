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

El usuario ha dado comienzo al TFG por el trabajo académico del estado del
arte. El repositorio cuenta con el armazón general, el gobierno documental y un
sistema editorial modular. El capítulo 2 está redactado con fuentes
consultadas: las observaciones del autor se han integrado mediante el
[plan de refinamiento independiente](plans/refinamiento-estado-del-arte.md).
El refinamiento de 2.1–2.5 está cerrado por instrucción expresa del autor,
que confirma que no queda revisión suya pendiente. El posicionamiento 2.5
explica el encaje con la literatura, sin nota de borrador ni inventario de
decisiones personales.
El desarrollo técnico y la definición de capacidades
funcionales aún no han comenzado.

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
  diseño y simulación de la planta, enfoques contemporáneos y posicionamiento.
  La síntesis crítica ya se ha retirado; 2.5 se conserva como posicionamiento
  bibliográfico. El texto y los registros editoriales incorporan los ajustes
  confirmados y su evidencia de verificación.
- Plan operativo de redacción del estado del arte en
  [`plans/redaccion-estado-del-arte.md`](plans/redaccion-estado-del-arte.md):
  ejecutado en su preparación, búsqueda y redacción de los cinco
  apartados vigentes. El [capítulo 2](TFG_Memoria/sections/02_estado_arte.tex)
  incorpora
  22 referencias consultadas y citadas, siete ecuaciones con sus supuestos y
  una tabla bibliográfica de siete filas. El refinamiento de 2.1–2.5 está
  cerrado por instrucción del autor; se retira la nota de borrador de 2.5.
- [Plan de refinamiento del estado del arte](plans/refinamiento-estado-del-arte.md)
  ejecutado por orden del autor: 2.5 conserva su función bibliográfica;
  se separan las decisiones propias, se mejora la redacción, se contrastan
  y reformulan las filas de la tabla 2.1, separando limpieza y control, y
  se explican verificación y validación en 2.3.5. Se precisa la exclusión
  de perturbaciones en Mohanavelu (2.4.1) y se actualiza el respaldo de Little.
  Las siglas se introducen una vez con el nombre inglés en cursiva y se usan
  solas después. Los registros se sincronizan y las ubicaciones futuras de
  decisiones propias quedan documentadas sin desarrollar nuevos capítulos.
- Bibliografía IEEE, lista de cinco acrónimos definidos y lista de símbolos
  activadas con contenido real. Las fuentes y límites de consulta se registran
  en el [plan de fuentes](TFG_Memoria/docs/plan_fuentes.md); Choi y Kritzinger
  se usan solo para afirmaciones de sus resúmenes. Little se respalda ahora
  con las secciones 27.7–27.10 de Harchol-Balter: edición de Cambridge de 2023,
  PDF de autora fechado en 2024. Se conserva la trazabilidad de la referencia
  de 1961 en el plan de fuentes. Las citas múltiples usan corchetes individuales
  sin intervalos. Las citas del capítulo muestran solo el número de referencia,
  sin localizadores de sección; estos se conservan en el plan de fuentes.
  Las menciones de trabajos con tres o más autores usan el primer apellido
  seguido de *et al.* en cursiva.
  No se atribuyen al caso parámetros ni rendimientos ajenos.
- Verificación editorial del 2026-10-01: compilación canónica correcta, sin
  advertencias, citas o referencias cruzadas sin resolver ni desbordamientos.
  La primera ejecución del refinamiento produjo un PDF de 33 páginas,
  inspeccionado visualmente, con los cinco enlaces de abreviaturas comprobados.
  En el cierre posterior se unifica la sangría de primera línea de 0,5 cm en
  todos los párrafos del cuerpo, incluidos los posteriores a títulos, y se
  retira la nota de borrador. Esta actualización se verifica mediante fuentes
  y compilación, sin inspeccionar el PDF por indicación del autor.
- Anejo de código confirmado como obligatorio para la entrega final. Su
  esqueleto incorporará los listados desde el código fuente versionado y los
  relacionará con la revisión que produzca las ejecuciones reproducibles.
- Criterio editorial del resumen fijado en menos de 300 palabras.

## Trabajo en curso

La organización documental está implantada y el trabajo académico ha comenzado
con el estado del arte. Sus cinco apartados ya tienen texto y fuentes; la
revisión del autor ha definido ajustes para 2.1–2.4 y el refinamiento de 2.5,
que se conserva para posicionar el trabajo sin detallar decisiones personales.
El plan independiente está ejecutado, verificado y cerrado; el autor confirma
que no queda revisión suya pendiente. La frontera
operativa quedó delimitada el 2026-09-26 a culata y cigüeñal, excluyendo el
bloque motor; el 2026-10-01 se confirmó que el motor será genérico y no se
identificarán fabricante, marca ni modelo comercial. El hito 1, alineación y
confirmación del usuario, sigue abierto: la frontera general, el criterio
alternativo de datos, la incorporación de CAD al hito 3 y la preparación MCP
separada están registradas. La pregunta verificable, las características
técnicas del motor genérico, la base y el valor de la demanda, los datos, los
parámetros, la biblioteca, los umbrales y el protocolo definitivo siguen
pendientes hasta el hito que los necesite. Los hitos 2 a 6 no han comenzado; la
validación e integración de las exportaciones CAD en el caso y el desarrollo
técnico esperan una orden expresa del usuario. Fusion está instalado; Simio no
aparece instalado en este equipo.

No hay una capacidad funcional en implementación ni una spec funcional abierta.
El catálogo aún no contiene `SPEC-001`. La redacción del estado del arte no
introduce por sí misma una capacidad funcional. Antes del desarrollo técnico
queda decidir si se inicia el trazador reproducible desde un caso versionado
hasta sus KPI y, si se confirma, delimitar su capacidad y spec propietaria. El
objetivo general está orientado hacia el diseño integral de la planta limitada
operativamente a culata y cigüeñal, con resiliencia y buffers como foco
provisional; la hipótesis, los objetivos específicos y el protocolo experimental
siguen pendientes.

## Próximos pasos

1. Ampliar el examen de Choi y Kritzinger solo tras consultar sus textos completos,
   si resulta pertinente para la pregunta definitiva. Incorporar las decisiones
   propias en introducción y metodología cuando se redacten esos bloques.
2. Mantener el registro de propuestas como referencia y resolver cada detalle
   técnico solo cuando el hito correspondiente lo necesite.
3. Antes del primer desarrollo técnico, decidir si el trazador reproducible
   desde un caso versionado hasta sus KPI será la primera capacidad funcional;
   si se confirma, delimitarla y crear su spec conforme al catálogo.

## Bloqueos o inconsistencias

- No se han identificado bloqueos técnicos activos.
- Los documentos de contexto se han leído y catalogado, pero la mayoría de sus
  elecciones técnicas concretas no están confirmadas. La nota del antecedente
  remite a un PDF que habrá que contrastar antes de usar sus afirmaciones en la
  memoria.
- No se han recopilado datos del caso ni iniciado modelos de simulación o
  experimentos. El estado del arte ya está redactado, con límites de consulta
  identificados y refinamiento cerrado. Las exportaciones CAD iniciales
  todavía no se han validado para el caso base.
- La sigla «P-F» heredada queda pendiente de justificar; su marcador suelto se
  ha retirado del cuerpo y de la lista de abreviaturas. La lista activa contiene
  únicamente CNC, WIP, DES, AGV y RTLS, definidos y utilizados.

## Decisiones pendientes

- Confirmar con el usuario la pregunta o hipótesis, los objetivos específicos,
  los límites detallados del estudio y el protocolo experimental, partiendo del
  [criterio inicial confirmado](docs/criterio-inicial-modelado-evaluacion.md).
- Completar la declaración de uso de IA generativa conforme al uso efectivo y
  dar contenido a los anejos cuando exista evidencia que incorporar.
- Decidir, antes del desarrollo técnico, si se inicia el trazador reproducible
  como primera capacidad funcional; si se confirma, delimitar su alcance y
  preparar la spec propietaria antes de asignar `SPEC-001`.
- Revisar la cadena propuesta completa en los hitos pertinentes, incluida
  selección del caso, emplazamiento, manutención y evaluación económica.
- Comprobar en una sesión nueva de Codex que el MCP de Fusion aparece como
  herramienta nativa. Revisar las exportaciones STEP iniciales y resolver los
  formatos de exportación definitivos y el contrato de parámetros CAD al
  preparar el caso base del hito 3.
