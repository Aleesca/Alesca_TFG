# Contexto de la fase de definición de fabricación

Este documento fija el propósito y el nivel de detalle de la fase. Las
[fichas de operación y escenarios de ruta](rutas-fabricacion.md#fichas-de-operación-y-escenario-de-ruta-completa)
concretan las propuestas, casos y tiempos condicionados; no autorizan su
adopción en planta ni reanudar los cálculos anteriores.

## Propósito y límites

El TFG estudia una planta hipotética para un motor genérico mediante
planificación de procesos, capacidad y distribución en planta, con evaluación
mediante simulación de eventos discretos y réplicas Montecarlo. La
[frontera](frontera-de-trabajo.md) y el
[criterio de modelado](criterio-inicial-modelado-evaluacion.md) conservan el
alcance general y sus delimitaciones por fase.

Esta fase debe obtener operaciones, recursos y tiempos técnicamente
justificados para culata y cigüeñal. El CAD representa la geometría; no
determina por sí solo la duración ni demuestra la capacidad del proceso.
No se dispone de datos empresariales que permitan presentar el caso como
una planta real validada. Se emplearán fuentes técnicas, derivaciones y
supuestos identificados conforme al [criterio de datos](criterio-datos-caso.md).

El carácter académico no permite adoptar un amarre que las comprobaciones
no sostengan. Tampoco obliga a estudiar servicio del motor, fatiga o combustión,
ni a diseñar constructivamente todos los útiles para justificar el flujo.
La cualificación física, la repetibilidad y la capacidad estadística industrial
quedan fuera de lo que puede demostrar este caso; no son resultados prometidos
para una etapa posterior del TFG. Montecarlo no convierte supuestos en medidas
ni sus intervalos estadísticos cubren automáticamente el error de las entradas.

## Definir, comprobar y adoptar

Primero se propone la operación: superficie, estado de pieza, herramienta,
condiciones de corte, referencias y amarre. Con ella se estiman las cargas y
se comprueban acceso, estabilidad, contacto y deformación relevante. Solo
después se adoptan condiciones y tiempos para el modelo de planta.

No se puede cerrar el FEM antes de definir las operaciones que originan sus
cargas. Tampoco se puede trasladar al modelo de planta una operación cuya
viabilidad dependa de una comprobación esencial sin resolver. Si falla, se
revisa el proceso o el amarre. Si depende decisivamente de un dato inaccesible,
se reformula la solución o se limita expresamente la conclusión; no se
presenta como una operación cerrada.

Cada operación necesita superficie y requisitos, material y estado,
referencias, sujeción, máquina candidata, herramienta y portaherramientas,
condiciones de corte y procedencia de los datos. Su tiempo distinguirá corte,
aproximaciones, cambios, manipulación, control y preparación por lote. Las
propiedades o durezas de catálogo no son propiedades medidas del suministro.

## Alcance del cierre nominal de culata

Para el cierre de fabricación de culata rige el alcance confirmado por el
usuario: geometría, operaciones, amarre conceptual, controles y tiempos
estimados para dimensionar y alimentar la simulación de eventos discretos.
No se desarrollan estudios de cargas, rigidez o estructurales ni FEM como
condición para ese cierre. Los apartados mecánicos siguientes conservan
criterios de otros estudios; no reabren las tareas de culata.

## Comprobaciones mecánicas y mallado

Todos los amarres necesitan comprobar localización, acceso, equilibrio,
mantenimiento del contacto, transmisión de esfuerzos y presiones admisibles.
Se usará el modelo más sencillo que represente la respuesta necesaria y
permita decidir con margen. El FEM se justifica donde ese modelo no resuelva
la deformación que condiciona la operación; no por disponer de un CAD.

En culata se considerarán la deformación global de planos y referencias,
la respuesta local de guías, cajas y fondos, y los contactos de apoyo y
apriete. En cigüeñal, la flexión y torsión que afectan a ejes, excentricidad
y fase, la ovalización local y la configuración de apoyos y transmisión de
par. Una estación no representa automáticamente las demás.

Cuando se necesite FEM, el modelo global conservará la pieza completa y su
rigidez relevante, con refinamiento dirigido a superficies medidas y contactos.
Cualquier simplificación debe justificarse. Se representará el estado de
material realmente mecanizado; la entrega no sustituye por defecto a la
preforma ni a los estados intermedios. Las magnitudes deben relacionarse con
el error de mecanizado y la descarga, no solo con el desplazamiento máximo.

Antes de mallar se definirán cargas, material, contactos, magnitudes de salida,
presupuesto de error y criterio de aceptación. La cuota del 20 % usada en los
cálculos existentes es una elección del estudio, no una exigencia universal.
No se modifica una cuota o una carga solo para que el resultado cumpla.

Un resultado requiere solución terminada, equilibrio, contactos físicamente
coherentes y estabilidad de las magnitudes relevantes al refinar donde se
miden. No se fija un tamaño por analogía con otra pieza ni se confunde
convergencia del solver con independencia de malla. Se comprobará también
la sensibilidad a entradas inciertas: más elementos no resuelven la falta de
datos del modelo físico.

## Herramientas y medios

Autodesk Fusion será la referencia geométrica. El análisis de las piezas se
hará mediante su MCP, comprobando documento, cuerpo y revisión. Los archivos
de entrada y objetivo de ambas piezas se eligen en la
[base CAD de operaciones](../data/cad/README.md#base-para-las-operaciones-de-mecanizado);
los originales y las revisiones anteriores de entrega no la sustituyen. CoroPlus
ToolGuide aportará candidatos y recomendaciones de corte; Tool Library,
referencias y conjuntos para contrastar su acceso en Fusion.

Las condiciones iniciales de corte se proponen en las fichas como hipótesis
de estudio; su adopción sigue condicionada a las comprobaciones. Las únicas durezas de catálogo que pueden citarse junto a los materiales, y solo con su frase de límite, están en la [cita permitida del 2026-10-28](../data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/cita-permitida-2026-10-28.json): 330 HB es la nominal de P2.5.Z.HT y no es la del 42CrMo4 recibido +QT; 90 HB es la nominal de N1.3.C.AG y no es la de la culata T5. La página no nombra esas aleaciones ni el temple T5. El ensayo de fresa de roscar a 310 HB no entra en las fichas. Los valores kc1 de catálogo no son la fuerza de corte del caso. 311 HB no es la dureza de suministro.

El complemento CoroPlus Tool Library 1.2.2 está instalado y existe una
[consulta anterior](preformas-fabricabilidad.md#consulta-de-coroplus).
La sesión, conexión y funciones necesarias se comprobarán al ejecutar. La
documentación del complemento indica que las herramientas de torneado no
están soportadas en esa integración: no se presupone su transferencia
automática. La consulta de catálogo y una definición manual del
conjunto siguen siendo vías que comprobar.

Para un FEM justificado se comprobarán licencia, memoria y funciones del
solver antes de construir un modelo grande. CalculiX ya está instalado;
su disponibilidad no garantiza que cualquier modelo sea resoluble. No se
presupone aceleración por GPU ni acceso a módulos, software o datos de pago.
La comprobación local del 2 de noviembre de 2026 encontró CalculiX 2.22 en la
ruta indicada en el [registro de resultados](../results/definicion-piezas/README.md)
y los ejecutables de Ansys Student v261 y Workbench en `C:/Program Files/ANSYS Inc/ANSYS Student/v261`.
El equipo informó de unos 31,4 GiB de memoria física total y 12,6 GiB libres
en ese instante; la memoria libre cambia. La consulta de disponibilidad de
licencia de Ansys devolvió que la acción STATUS no está admitida, por lo que
no acredita licencia activa ni funciones disponibles. No se ejecutó el solver
ni se han verificado el contacto, los límites de tamaño o la memoria necesaria
de los modelos que se definan.

## Documentos de trabajo

- [Diseño de estudio](diseno-fabricacion-estudio.md): nominales, materiales,
  reservas, requisitos y contactos; no se copian aquí sus cifras.
- [Rutas de fabricación](rutas-fabricacion.md): secuencias, operaciones y
  transferencias que se desarrollarán en las fichas.
- [Rigidez de amarres](rigidez-amarres.md): modelos, resultados y límites de
  las comprobaciones existentes; no acredita útiles adoptados.

No hay una solución elástica acreditada de culata que cierre las cuotas del
caso sólido. Las advertencias de los modelos simplificados no se ocultan ni
se convierten en prueba de imposibilidad de fabricación.

Las acciones escritas en resultados anteriores pertenecen al cálculo que las
generó; no son un encargo de ejecución. Las operaciones y casos están propuestos
en las fichas enlazadas al inicio, con sus límites y comprobaciones pendientes.

## Fundamento consultado

- [Sargent, 2013, §3.2](https://informs-sim.org/wsc13papers/includes/files/027.pdf):
  adecuación al propósito y precisión requerida;
  PDF en el cuaderno C7 del almacén externo de fuentes.
- [Lee y Haynes, NIST, 1987](https://www.nist.gov/publications/finite-element-analysis-flexible-fixturing-system):
  fuerzas, áreas y condiciones de contacto en utillajes;
  [fuente conservada](../data/fabricacion/fuentes/cierre-diseno/nist-flexible-fixturing.html).
- [Guía de convergencia de Mechanical](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/wb_sim/ds_Convergence.html):
  refinamiento ligado a resultados seleccionados;
  [HTML conservado](../data/fabricacion/fuentes/planificacion-procesos/ansys-convergencia-adaptativa.html).
- [Complemento CoroPlus para Fusion](https://apps.autodesk.com/FUSION/en/Detail/HelpDoc?appId=5686383698852266117&appLang=en&os=Win64):
  integración y limitación para torneado;
  [HTML conservado](../data/fabricacion/fuentes/planificacion-procesos/coroplus-integracion-fusion.html).
