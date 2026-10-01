# Criterios de redacción y decisiones pendientes

## Criterio narrativo

La memoria debe explicar qué problema se aborda, por qué es relevante, cómo se
representa, cómo se comprueba y qué evidencia permite responder a los objetivos.
Cada bloque preparará el siguiente y las decisiones metodológicas importantes se
justificarán con evidencia o bibliografía.

## Separación de contenidos

- Los conocimientos externos y alternativas de la literatura pertenecen al
  estado del arte.
- La caracterización, los supuestos y las elecciones propias pertenecen a
  metodología.
- Los resultados describen observaciones obtenidas; la discusión las interpreta.
- Las conclusiones responden a los objetivos sin introducir evidencia nueva.
- El trabajo futuro no se presentará como capacidad demostrada.

## Criterios específicos del estado del arte

- El capítulo seguirá la arquitectura acordada en el
  [índice detallado](indice_detallado_memoria.md) y el seguimiento del
  [plan operativo del estado del arte](../../plans/redaccion-estado-del-arte.md).
- Los apartados 2.1–2.4 se redactarán con profundidad técnica proporcionada,
  se revisarán internamente como un bloque y se presentarán juntos al autor.
- Las fuentes se consultarán y se comprobará qué afirmación respalda cada una.
  Se distinguirán los preprints de las versiones revisadas o publicadas; la
  bibliografía no verificada no se incorporará como evidencia.
- Los apartados 2.5 y 2.6 se redactarán sin esperar a los resultados del TFG.
  Se identificarán en el PDF como borradores sujetos a revisión futura por el
  autor, se evitarán afirmaciones de novedad no demostradas y se distinguirán
  decisiones confirmadas de orientaciones provisionales y cuestiones abiertas.

## Seguimiento editorial del estado del arte

El 2026-10-01 se redactaron los seis apartados y se revisaron internamente
2.1–2.4 como conjunto: progresión de fabricación a evaluación, terminología,
alcance, citas, transiciones y distinción de evidencia industrial y simulada.
Su presentación conjunta al autor no equivale a una aprobación: el estado
**revisado con el usuario** queda pendiente de sus observaciones.

2.5–2.6 contienen texto y la indicación visible «Borrador sujeto a revisión
futura por el autor». Su revisión no exige esperar a resultados. Siguen abiertas
la pregunta verificable, las alternativas, los indicadores y los umbrales de
DEC-001 a DEC-006; el texto distingue esas cuestiones del alcance confirmado.

Las limitaciones de consulta se conservan en el
[plan de fuentes](plan_fuentes.md) y en
[citas pendientes](citas_pendientes_redaccion.md). La declaración de uso de IA
deberá considerar la asistencia efectiva en búsqueda, síntesis y redacción de
este capítulo, sin resolver aquí la política y el formato pendientes.

## Decisiones que deben justificarse

- frontera del sistema y nivel de detalle del modelo;
- procedencia, calidad y transformación de los datos;
- distribuciones y supuestos usados para representar variabilidad;
- reglas de colas, prioridades, lotes, transporte y disponibilidad;
- duración de ejecución, calentamiento, réplicas y semillas;
- verificación y validación del modelo;
- escenario base, factores y alternativas comparadas;
- indicadores y criterios usados para valorar capacidad y layout;
- tratamiento de incertidumbre, sensibilidad y limitaciones;
- procedencia de cada tabla, figura y resultado.

## Decisiones autorales pendientes

| ID | Decisión | Impacto | Estado |
|---|---|---|---|
| DEC-001 | Hipótesis o pregunta central verificable. | Objetivos, experimento y conclusiones. | Parcialmente orientada: diseño integral como objetivo general y resiliencia y buffers como foco provisional; pregunta o hipótesis verificable pendiente ([criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md)). |
| DEC-002 | Objetivos específicos y exclusiones. | Índice y criterios de aceptación académica. | Parcialmente orientada: mecanizado y control de calidad limitados a culata y cigüeñal, con bloque motor excluido; componentes comprados, montaje y ensayo final se mantienen en la frontera general. El detalle de procesos y los límites adicionales siguen pendientes ([frontera](../../docs/frontera-de-trabajo.md), [criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md)). |
| DEC-003 | Datos industriales disponibles y condiciones de uso. | Modelo, validación y reproducibilidad. | Parcialmente orientada: motor genérico sin marca ni modelo comercial y planta hipotética confirmados; JATO se consultará como referencia de fabricantes y contexto sectorial, sin vincular esa consulta a la identificación del motor simulado. La demanda, las fuentes aplicables al caso y las condiciones de uso siguen pendientes ([criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md) y [criterio de datos](../../docs/criterio-datos-caso.md)). |
| DEC-004 | Alternativas de capacidad y layout que se compararán. | Diseño experimental y resultados. | Parcialmente orientada: cálculo nominal con validación mediante simulación de eventos discretos y comparación de alternativas físicamente viables; alternativas y método concreto pendientes ([criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md)). |
| DEC-005 | Herramienta y versión del simulador. | Metodología y reproducción. | Parcialmente orientada: Python será principal y Simio opcional; biblioteca y versiones pendientes ([criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md)). |
| DEC-006 | Protocolo experimental y métricas definitivas. | Validez de resultados. | Parcialmente orientada: requisitos antes de compromisos, recuperación por ritmo y cola y verificación determinista, extrema y visual; KPI definitivos, umbrales, réplicas, semillas y presupuesto pendientes ([criterio inicial](../../docs/criterio-inicial-modelado-evaluacion.md)). |
| DEC-007 | Incluir un anejo de código en la entrega final. | Trazabilidad de la implementación y reproducibilidad. | Confirmada por el usuario el 2026-09-25. El anejo incorporará el código fuente que construya y ejecute el modelo, defina escenarios y calcule indicadores, identificado con sus rutas y revisión Git. |

Las propuestas que pueden informar estas decisiones se consultarán por hito en
el [plan de organización](../../plans/organizacion-tfg-planta-motorizacion.md).

## Formato y terminología

- Se mantiene la clase `article` y la plantilla visual mientras cumplan los
  requisitos confirmados.
- Los términos se introducen primero en español; los acrónimos se definen en su
  primera aparición y se registran en el glosario.
- Los símbolos y unidades recurrentes se incorporan a su lista al introducirlos.
- Las referencias internas usarán etiquetas estables.
- El estilo bibliográfico de la memoria es IEEE. Las citas se numeran por orden
  de primera aparición y las citas múltiples se enumeran sin comprimir
  intervalos (`[1], [2], [3]`, no `[1]--[3]`). Las entradas verificadas se
  mantienen en `refs.bib` y se generan con `IEEEtran`; los tipos documentales y
  sus patrones se consultan en el
  [extracto operativo de la guía IEEE](../../.agents/skills/redactar-latex-academico/references/patrones-referencias-ieee.md).
- Los fragmentos de código se limitarán a los que expliquen una decisión técnica
  relevante; el detalle reproducible se desplazará a los anejos.
- El anejo de código es obligatorio en la entrega final. Los listados se
  incorporarán desde los archivos fuente versionados e identificarán la revisión
  que produjo los resultados, evitando copias que puedan desalinearse del código
  ejecutable.
- La declaración de uso de IA generativa será un apartado no numerado antes de
  la introducción, dentro de la paginación arábiga del cuerpo; su contenido se
  regirá por
  [`REQ-004`](requisitos_reglamento.md) y por el uso efectivo que deba declararse.
