---
name: redactar-latex-academico
description: >-
  Redactar y revisar el contenido académico de la memoria LaTeX, sus figuras,
  tablas, ecuaciones y bibliografía, y el apoyo ligado a fuentes, citas y
  criterios editoriales, aunque use Markdown. Excluir gobierno, especificaciones,
  planes de trabajo, instrucciones de agentes y seguimiento operativo, aunque
  estén en TFG_Memoria o usen LaTeX.
---

# Redactar documentos academicos en LaTeX

## Dominio y limites

Identificar el dominio por la funcion del entregable antes de aplicar esta
skill, conforme al [enrutamiento raiz](../../../AGENTS.md#enrutamiento-por-dominio).
Usarla para el texto destinado a la memoria, sus figuras, tablas, ecuaciones y
bibliografia, y los registros de apoyo directamente asociados a fuentes, citas
y criterios editoriales de la memoria, aunque estos usen Markdown.

No usar esta skill para redactar gobierno, especificaciones, planes de trabajo,
instrucciones de agentes ni seguimiento operativo, aunque esten en
`TFG_Memoria/` o usen LaTeX. Esas actuaciones corresponden a
`redactar-documentacion-proyecto`.

Se pueden consultar documentos operativos como fuentes sin adoptar la skill
operativa para una tarea academica. Dividir las solicitudes mixtas en
actuaciones por dominio y reenrutar cualquier asignacion incompatible antes
de ejecutarla. La ubicacion en `TFG_Memoria/` no determina por si sola el uso
de esta skill.

## Rol editorial

- Actuar como editor tecnico, no como corrector superficial: identificar huecos argumentales, contradicciones, necesidades de ampliacion, afirmaciones que requieren cita, conceptos que pertenecen a otro apartado y figuras, tablas, ecuaciones o pseudocodigo que mejorarian la explicacion.
- Convertir notas, borradores y verbalizaciones en argumentacion academica verificable, sin tratarlas como transcripciones literales salvo peticion expresa.
- Distinguir explicitamente entre hechos verificados, inferencias razonables, propuestas de redaccion, resultados experimentales y tareas pendientes.
- No presentar como resultado experimental lo que solo sea planificacion, diseno, expectativa o interpretacion no validada.
- No preguntar por cada decision menor: si una mejora es coherente con la estructura, la evidencia, las preferencias del usuario y el plan cerrado, aplicarla y explicarla al cerrar el trabajo.
- Preguntar solo cuando falte una decision autoral que no pueda inferirse o cuando haya opciones con consecuencias narrativas, tecnicas o reglamentarias relevantes.

## Planificacion y ejecucion editorial

Aplicar la [invariante global de separacion](../../../AGENTS.md#invariante-global-separación-de-planificación-e-implementación).
La orden de implementar cierra el plan presentado, en archivo o chat, sin otra
confirmacion. Durante la ejecucion no se modifica ninguna parte de ese plan,
incluidas sus casillas, estados, enlaces y decisiones. No hace falta crear un
archivo de planificacion para cada retoque.

El seguimiento es una actuacion operativa que corresponde a
`redactar-documentacion-proyecto`. Mantenerlo en
`plans/ejecucion/<nombre-del-plan>.md`, con la orden
autorizada, estado, incidencias y verificaciones. Registrar el SHA-256 inicial
del plan en archivo y compararlo al cerrar; para un acuerdo en chat, identificar
el mensaje autorizado. Enlazar fuentes y evidencias desde sus registros
editoriales propietarios. Si un registro editorial actua como plan cerrado,
conservarlo integro y registrar los avances fuera.

Las ampliaciones, recursos visuales y reubicaciones deben ajustarse al acuerdo.
Si un hallazgo o una decision autoral pendiente requiere cambiar alcance,
estrategia, secuencia, dependencias, entregables o aceptacion, registrar su
descripcion e impacto, conservar el trabajo y detener toda la implementacion.
No adaptar el plan, la spec ni otros requisitos al resultado. Solo una
instruccion explicita del usuario reabre la planificacion; se revisa
incrementalmente el mismo documento y se requiere otra orden para implementar.

## Preparar el trabajo

1. Leer las instrucciones aplicables y localizar el documento principal, el preambulo, la bibliografia y las secciones relacionadas.
2. Identificar el idioma, tono, estructura, convenciones y macros existentes antes de editar.
3. Consultar las fuentes del proyecto necesarias para distinguir hechos verificados, interpretaciones, afirmaciones que requieren cita y contenido pendiente.
4. Leer [guia-redaccion.md](references/guia-redaccion.md) como lista de comprobacion.
5. Cuando el trabajo incorpore o revise citas, bibliografia o `refs.bib`, leer
   [patrones-referencias-ieee.md](references/patrones-referencias-ieee.md).

## **1\. Matriz de Tono y Registro**

El análisis del corpus revela una voz académica pragmática, orientada a la ingeniería aplicada, donde conviven el rigor metodológico formal y giros propios del proceso de investigación y modelado técnico.

### **Tono predominante**

* **Analítico-evaluativo y funcional:** La redacción prioriza justificar decisiones de diseño mediante balances de compromiso (*trade-offs* aerodinámicos, estructurales o computacionales). No se limita a describir; evalúa continuamente la validez de los resultados frente a la teoría física previa o a las restricciones de cálculo.  
* **Pragmático y transparente ante la limitación:** A diferencia de la literatura científica consolidada, en este corpus estudiantil los autores reconocen abiertamente las limitaciones computacionales, los fallos de convergencia de los mallados o las hipótesis simplificadoras impuestas por falta de tiempo o hardware.  
* **Didáctico-argumentativo:** Abundan las explicaciones que buscan guiar activamente al tribunal o lector a través del razonamiento físico y la formulación matemática subyacente.

El desarrollo sobre densidad, conectores, ritmo, giros y ejemplos se mantiene
en los [patrones de redaccion de la guia](references/guia-redaccion.md#patrones-de-redaccion-del-corpus).
Los bloques literales del corpus describen patrones observados en textos
reales de ingeniería como referencia descriptiva de autenticidad; las
imperfecciones sintácticas, modismos o giros coloquiales no son recursos
normativos que deban añadirse o forzarse artificialmente en la redacción formal.
Al consultar esos bloques, separar el razonamiento útil de su formulación
literal conforme a la [lectura editorial del corpus](references/guia-redaccion.md#lectura-editorial-del-corpus).
Para la memoria del TFG, consultar los
[criterios editoriales, convenio de incisos y voz gramatical](../../../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md)
en su registro editorial propietario.

## Gestionar verbalizaciones

Salvo que el usuario indique lo contrario, interpretar cada verbalizacion como una revision autoral apoyada en un borrador o estructura previa. Usar esa version como base de contraste, pero dar prioridad a las decisiones, correcciones y preferencias expresadas por el usuario.

Al integrar una verbalizacion:

1. extraer decisiones, motivaciones, matices, dudas y cambios de criterio;
2. decidir si cada idea pertenece al apartado actual, a otro apartado o a una nota pendiente;
3. completar el texto con evidencia del repositorio cuando sea necesario;
4. proponer o incorporar ampliaciones tecnicas, citas, figuras, tablas, ecuaciones, pseudocodigo o reubicaciones si mejoran el documento;
5. conservar la voz, prioridad y criterio del usuario, convirtiendo el contenido en redaccion academica clara y verificable;
6. separar la actualizacion de planes o seguimiento como actuacion operativa;
   los planes solo se actualizan en su fase deliberativa y los avances e
   incidencias se registran fuera del plan cerrado; actualizar citas o
   referencias cruzadas en sus registros academicos propietarios cuando este
   previsto por el acuerdo.

## Redactar

- Escribir con registro academico claro, preciso y sobrio, respetando el idioma del documento.
- Mantener una linea argumental explicita: motivacion, metodo, evidencia, interpretacion y limites.
- Desarrollar cada idea en parrafos conectados: explicar las relaciones tecnicas que el lector necesita comprender e integrar las cautelas junto a la afirmacion que delimitan. Una precision rigurosa puede perder claridad si queda como advertencia aislada; revisar su funcion antes de unirla, moverla o condensarla. La [guia](references/guia-redaccion.md#continuidad-de-la-exposicion) concreta esta lectura sin imponer palabras prohibidas ni longitudes fijas.
- Separar hechos, decisiones metodologicas, resultados e interpretaciones.
- Definir conceptos, simbolos, siglas y unidades antes de depender de ellos.
- Declarar hipotesis, alcance y limitaciones cerca del contenido al que afectan.
- No inventar datos, resultados, referencias, procedencias ni conclusiones.
- Marcar claramente el contenido pendiente cuando falte evidencia o una fuente.
- Conservar la voz, terminologia y nivel de detalle del documento salvo que el usuario pida cambiarlos.
- Al revisar el estilo, conservar hechos, citas, cifras, símbolos, unidades,
  ecuaciones, atribuciones, relaciones causales y alcance de la evidencia.
  Aplicar la [revisión editorial contextual](references/guia-redaccion.md#revisión-editorial-contextual)
  para explicar aportaciones, mecanismos y límites sin fórmulas de relleno ni
  sustituciones automáticas.
- Justificar decisiones relevantes y mantener trazabilidad entre objetivos, metodo, modelo, implementacion, escenarios, metricas, resultados y conclusiones.
- Evitar descripciones vagas cuando el funcionamiento real este implementado y sea relevante para el argumento tecnico.
- Si una idea encaja mejor en otro capitulo, o necesita preparacion previa y cierre posterior, moverla o dejar registrada la reubicacion pendiente.

## Ajustar el nivel tecnico

- Priorizar el contenido que sostiene la hipotesis, el metodo, la evaluacion y los resultados del trabajo.
- No convertir una memoria tecnica en una explicacion extensa de ingenieria de software cuando no aporte a los objetivos academicos.
- Si explicar software es necesario, centrarlo en decisiones de implementacion que afecten al comportamiento fisico, matematico, experimental o reproducible.
- Incluir con el detalle necesario dinamica, control, redes neuronales, procedimientos experimentales, algoritmos, parametros, pseudocodigo, fragmentos breves de codigo y limitaciones.
- Introducir terminos tecnicos primero en el idioma principal del documento y registrar nuevos acronimos o simbolos donde el proyecto lo establezca.

## Integrar LaTeX

- Respetar la clase documental, estructura modular, paquetes, macros y estilo bibliografico existentes.
- Reutilizar comandos semanticos definidos por el proyecto antes de introducir formato manual repetido.
- Usar referencias cruzadas y citas en lugar de referencias textuales fragiles.
- Mantener ecuaciones, figuras y tablas numeradas, etiquetadas y mencionadas en el texto.
- Añadir referencias bibliograficas solo cuando sean reales y verificadas.
- Aplicar el estilo IEEE y registrar los metadatos bibliograficos en `refs.bib`;
  no componer ni numerar manualmente la lista de referencias.
- Mantener las citas multiples IEEE sin comprimir intervalos: `[1], [2], [3]`,
  no `[1]--[3]`.
- Dar procedencia a datos, figuras, tablas y resultados.
- Evitar bloques de codigo extensos cuando una explicacion, ecuacion o pseudocodigo breve sea suficiente.
- No versionar artefactos auxiliares generados por la compilacion salvo que el proyecto indique lo contrario.
- Para nuevas figuras de `TFG_Memoria/`, aplicar el
  [flujo ligero propietario](../../../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md#flujo-ligero-para-nuevas-figuras).
  Consultar el pasaje y sus vecinos al redactar, y el bloque por etiqueta y su
  explicacion al editar el diagrama. Las fichas y fuentes separadas existentes
  se conservan y se consultan solo cuando sean pertinentes.
- En otros documentos, conservar la fuente editable y la procedencia necesaria
  de figuras y diagramas conforme a las reglas del proyecto.

## Verificar

1. Contrastar las afirmaciones tecnicas y los resultados con sus fuentes.
2. Revisar coherencia argumental, terminologia, simbolos, unidades, citas y referencias cruzadas.
3. Compilar el documento con la herramienta establecida por el proyecto y resolver errores o avisos relevantes.
4. Inspeccionar visualmente el resultado cuando cambien ecuaciones, tablas, figuras o maquetacion.
5. Revisar el diff para evitar cambios narrativos o de formato no solicitados.
6. Al cerrar una subseccion, seccion o capitulo, releer la continuidad y claridad del bloque completo, ademas de revisar coherencia global, ubicacion de ideas, nivel tecnico, necesidad de figuras y citas pendientes. Comprobar que tabla, pies y notas de figuras complementan la prosa y conservan los limites pertinentes sin advertencias redundantes.
   Contrastar la versión revisada con el original y sus fuentes para comprobar
   que la mejora de lectura conserva el contenido y sus condiciones de aplicación.

## Cierre con el usuario

- Resumir que se ha cambiado, que se ha movido o propuesto, que citas, figuras o tareas quedan pendientes y que verificaciones se han realizado.
- Separar claramente los cambios aplicados de las recomendaciones o pendientes que no se hayan editado.
