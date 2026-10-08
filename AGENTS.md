# Gobierno del repositorio

## Propósito y ámbito

Este documento establece las reglas operativas para trabajar en todo el
repositorio. Su objetivo es que cualquier persona o agente pueda continuar el
trabajo existente, localizar la intención funcional vigente y mantener
coherentes la implementación, las pruebas y la documentación.

Antes de actuar, se deben consultar las instrucciones aplicables y los
documentos propietarios del ámbito afectado. Para cambios de capacidades
funcionales, el punto de entrada es [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md).

## Jerarquía documental

Las instrucciones se aplican en este orden de prevalencia, sin usar la fecha de
los archivos para resolver conflictos:

1. Instrucciones externas de mayor autoridad aplicables a la tarea.
2. El `AGENTS.md` aplicable más cercano al archivo o directorio afectado.
3. Este `AGENTS.md` raíz.
4. La especificación funcional vigente propietaria de la capacidad afectada.
5. La documentación general del repositorio.

Un futuro `AGENTS.md` anidado puede concretar reglas para su ámbito. Puede
prevalecer sobre una regla raíz por ser más específico, pero no puede debilitar
ni contradecir una regla declarada aquí como **invariante global**. Si dos
instrucciones del mismo nivel resultan incompatibles, se debe detener el cambio,
hacer explícita la contradicción y solicitar una decisión; no se elegirá por la
antigüedad o novedad del archivo.

Las especificaciones expresan la intención y los requisitos funcionales. El
código, las pruebas y los artefactos describen lo que está implementado y
comprobado. Los planes propietarios conservan el trabajo acordado y las
decisiones sobre su ejecución; su seguimiento se mantiene por separado cuando
están cerrados. Una divergencia entre intención e implementación
debe hacerse explícita; no autoriza a alterar silenciosamente una especificación
ni a presentar la implementación actual como intención funcional.

## Enrutamiento por dominio

Antes de seleccionar una skill, identificar el dominio de cada tarea por la
función del entregable, con independencia de su carpeta o extensión:

- **Operativo:** gobierno, especificaciones, planes de trabajo, instrucciones
  de agentes, seguimiento y documentación operativa del repositorio. Su
  redacción corresponde a
  [`redactar-documentacion-proyecto`](.agents/skills/redactar-documentacion-proyecto/SKILL.md),
  también cuando el documento esté en `TFG_Memoria/` o use LaTeX.
- **Académico:** texto destinado a la memoria, sus figuras, tablas, ecuaciones
  y bibliografía, y registros de apoyo directamente asociados a fuentes, citas
  y criterios editoriales de la memoria. Su redacción corresponde a
  [`redactar-latex-academico`](.agents/skills/redactar-latex-academico/SKILL.md),
  también cuando un registro de apoyo use Markdown.

Una tarea operativa no puede invocar la skill académica para producir planes,
especificaciones, instrucciones o seguimiento. Una tarea académica no puede
invocar la skill operativa para redactar el contenido de la memoria, sus
artefactos o el apoyo académico descrito arriba.

Se pueden consultar documentos del otro dominio como fuentes sin adoptar su
skill para la tarea asignada. Las solicitudes mixtas se dividen en actuaciones
con su dominio y skill correspondientes. Si una asignación resulta
incompatible, se debe reenrutar antes de ejecutarla.

## Invariante global: continuidad e incremento

> **ANTE CUALQUIER MODIFICACIÓN, ESTÁ PROHIBIDO REINICIAR LA TAREA, RECREAR LA
> ESPECIFICACIÓN COMPLETA O SUSTITUIRLA POR OTRA PARA EVITAR ACTUALIZARLA. SE
> DEBE PARTIR DEL ESTADO REAL DEL REPOSITORIO Y AJUSTAR INCREMENTALMENTE LA SPEC
> PROPIETARIA EXISTENTE, CONSERVANDO SU TRAZABILIDAD.**

Esta regla es una invariante global y también obliga a los futuros
`AGENTS.md` anidados. Solo se crea una spec cuando aparece una capacidad
funcional genuinamente nueva y ninguna spec vigente es propietaria de ella. Una
corrección, ampliación o cambio de una capacidad ya descrita no constituye una
capacidad nueva.

## Invariante global: separación de planificación e implementación

Toda tarea distingue las fases de **planificación** e **implementación**, aunque
ambas ocurran en el mismo chat. Esta invariante rige todo el repositorio y sus
skills de desarrollo, documentación y redacción académica. Su protección es
normativa; no exige un mecanismo técnico de bloqueo.

Durante la planificación se definen y revisan alcance, estrategia, secuencia,
dependencias, entregables y criterios de aceptación en el documento propietario
existente. El plan puede ser un archivo del repositorio o un mensaje acordado
en el chat; no se exige crear un archivo de planificación para cada retoque.

La orden del usuario de implementar **cierra y autoriza el plan presentado**.
Permite empezar sin una segunda confirmación. Desde ese momento:

- El plan permanece íntegramente en lectura, incluidas casillas, estados,
  enlaces, anotaciones y decisiones. El estado que figure en él describe el
  momento de su preparación; el estado de ejecución se registra fuera.
- Se permiten elecciones locales necesarias para ejecutar lo acordado, siempre
  que no cambien alcance, estrategia, secuencia, dependencias, entregables ni
  criterios de aceptación.
- Si un hallazgo exige alguno de esos cambios, se registra su descripción e
  impacto en el seguimiento, se conserva el trabajo realizado y **se detiene
  toda la implementación**. No se modifica el plan, la spec ni otros requisitos
  para acomodar el resultado, ni se continúa con otras partes de la ejecución.
- Solo una instrucción explícita del usuario para volver a planificar reabre
  la fase deliberativa. Se revisa incrementalmente el mismo documento
  propietario, preservando su trazabilidad. La reapertura no autoriza ejecutar:
  tras revisar el plan se requiere una nueva orden de implementación.

Los planes históricos y el trabajo en curso se conservan, sin migrarlos. Esta
invariante prevalece sobre instrucciones anteriores que permitan modificar un
plan durante la implementación.

### Registro de ejecución y cierre

Para publicar o actualizar releases, utiliza GitHub como registro propietario
de las notas, la etiqueta, la revisión y el estado de publicación. Comunica el
cierre en el chat con el enlace a la release y la confirmación de esos datos.
Este recorrido constituye el seguimiento y cierre completos de la publicación.

El seguimiento de las implementaciones en el repositorio se mantiene en
`plans/ejecucion/<nombre-del-plan>.md`, con enlace al plan, referencia a la orden
autorizada, estado, incidencias y verificaciones.
Para un acuerdo en chat se usa un nombre estable de la tarea y se identifica
el mensaje autorizado. Si hay ejecuciones anteriores en ese registro, se
conservan y se añade la nueva ejecución.

Para un plan guardado en archivo, se registra su SHA-256 antes de implementar
y se compara al cerrar. Una discrepancia se registra como incidencia, detiene
la ejecución y no permite cerrarla como conforme. Para un plan acordado en
chat, el registro identifica el mensaje que se autorizó.

Las fuentes, decisiones, supuestos y evidencias siguen en sus registros
especializados y se enlazan desde el seguimiento, sin duplicarlas. Un registro
editorial o técnico que actúe como plan cerrado queda protegido íntegramente;
sus incidencias y avances se registran fuera durante la ejecución.

## Redacción de respuestas y explicaciones

En las respuestas del chat, presentar directamente el resultado, la decisión
o la información solicitada. Explicar las relaciones que el lector necesita
comprender y ajustar el nivel técnico y la estructura al propósito. Evitar
elogios de trámite, introducciones genéricas y cierres que repiten lo ya dicho
sin aportar información.

Revisar las fórmulas de relleno en su contexto, conservando precisión, alcance
y matices. La naturalidad no exige palabras prohibidas, frases de longitud fija
ni defectos deliberados. Para los entregables del repositorio, aplicar los
criterios de la skill propietaria conforme al enrutamiento por dominio.

## Flujo de trabajo obligatorio

1. Inspeccionar el estado de Git y los cambios existentes para no sobrescribir
   trabajo en curso.
2. Delimitar el ámbito de la tarea y consultar sus documentos propietarios y
   artefactos afectados. Buscar primero las secciones pertinentes y ampliar la
   lectura cuando existan dependencias, dudas o contradicciones. No releer
   documentos ya consultados en la misma tarea si no han cambiado.
3. Si se afecta una capacidad funcional, consultar
   [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md), localizar su única spec
   propietaria y leerla completa antes de modificarla. Las tareas editoriales o
   de gobierno documental se rigen por sus documentos propietarios.
4. Determinar la fase: en planificación, ajustar los documentos propietarios;
   en implementación, identificar el plan cerrado por la orden del usuario y
   abrir el seguimiento en el destino establecido en
   [registro de ejecución y cierre](#registro-de-ejecución-y-cierre), incluido
   el SHA-256 del plan si es un archivo.
5. Continuar desde el estado actual y efectuar el cambio mínimo acordado.
   Aplicar la invariante de separación ante cualquier desvío.
6. Verificar el comportamiento con las pruebas o comprobaciones pertinentes.
7. Actualizar de forma conjunta, cuando corresponda y dentro de lo acordado:
   - la spec propietaria y su registro de cambios, si el cambio de intención
     funcional se ha resuelto en planificación;
   - las pruebas y la documentación afectadas;
   - el catálogo de specs, si cambia su metainformación;
   - los registros especializados que no sean planes cerrados;
   - el seguimiento en su registro propietario para avances, bloqueos,
     incidencias y cierre.
8. Revisar el diff completo, comprobar la integridad del plan cerrado y dejar
   explícita cualquier contradicción o trabajo pendiente que no pueda
   resolverse dentro del alcance autorizado.

Cuando una capacidad funcional no tenga spec propietaria, se debe decidir primero
si el trabajo introduce una capacidad nueva. Solo en ese caso se asignará el siguiente
identificador disponible conforme a la portada de especificaciones. Si la
capacidad ya existe pero aún no está documentada, se debe registrar la
inconsistencia y solicitar una decisión antes de crear archivos; no se asumirá
que la ausencia documental convierte la capacidad en nueva.

## Consulta y mantenimiento del contexto

Cada información se mantiene en su documento propietario y se enlaza desde los
demás. El historial de ediciones se conserva en Git. No se mantiene una
fotografía global paralela ni se reconstruye todo el historial para cada tarea;
se consultan los antecedentes relevantes cuando sean necesarios.

Las decisiones, supuestos, fuentes, criterios de aceptación y evidencia de
resultados conservan sus registros especializados. Un ajuste puramente
tipográfico o de estilo no exige entradas en esos registros ni sincronizaciones
adicionales si no altera esa información; el seguimiento de un plan cerrado
se mantiene en su registro de ejecución.

## Entorno Python y dependencias

Gestiona las dependencias del repositorio con uv mediante
`scripts/uv.ps1` en PowerShell o `bash scripts/uv.sh` en CachyOS. Decláralas con
`add`, ejecuta comandos con `run --locked` y sincroniza el entorno con
`sync --locked`; conserva `uv.lock` como referencia compartida.

## Organización y trazabilidad del trabajo

La secuencia organizativa está en
[`plans/organizacion-tfg-planta-motorizacion.md`](plans/organizacion-tfg-planta-motorizacion.md).
Los hitos se cierran por evidencia de aceptación, no por fechas ni por completar
una disciplina aislada.

- Los documentos conservados en `references/propuestas-pendientes/` son
  contexto provisional. Sus declaraciones de vigencia o autoridad no prevalecen
  sobre este repositorio. Cada decisión se registra y resuelve por separado en
  el plan propietario, bajo el criterio del usuario. Una revisión académica
  posterior puede aportar información, pero no constituye una puerta de avance.
- Las propuestas y su resolución se mantienen en `plans/` durante la
  planificación; los avances de implementación, en `plans/ejecucion/`.
  `docs/` recoge
  únicamente decisiones metodológicas confirmadas por el usuario, con su
  evidencia. Los registros editoriales de `TFG_Memoria/docs/` conservan su
  función y sus reglas locales.
- La preparación arquitectónica y la confirmación de propuestas no inician el
  desarrollo del TFG. Este solo comienza por orden explícita del usuario.
  Antes del primer desarrollo se delimitará la capacidad del recorrido
  reproducible desde un caso versionado hasta sus KPI, si el usuario confirma
  ese comienzo, siguiendo el catálogo; hasta entonces no se crea `SPEC-001`.
- El contrato CSV/JSON sigue siendo candidato. Si el usuario confirma el
  trazador como primera capacidad, se delimitará entonces el contrato mínimo
  necesario para identificar datos, unidades, procedencia y ejecuciones.
- Un dato sin fuente se registra como supuesto o necesidad pendiente. No se
  presupone la disponibilidad de informes JATO ni de información por solicitar.
- La lógica necesaria para reproducir resultados reside en código comprobable;
  los cuadernos se reservan para exploración.
- Cada resultado debe enlazar con sus datos, configuración y ejecución. Cada
  hito debe entregar un recorrido revisable conforme a su aceptación.
- Un cambio de alcance o metodología se resuelve en planificación, actualizando
  primero los documentos propietarios. Si aparece durante la implementación,
  se detiene toda la ejecución hasta que el usuario reabra la planificación;
  los artefactos dependientes se ajustan tras una nueva orden de implementar.
- La evaluación distingue cumplimiento, incumplimiento e inconclusión. La
  ausencia de una alternativa satisfactoria es una conclusión válida y no obliga
  a seleccionar la menos deficiente.
