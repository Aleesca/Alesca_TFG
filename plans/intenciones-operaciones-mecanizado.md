# Definición preliminar de operaciones y amarres

## Objetivo y cierre

Completar para la culata y el cigüeñal una propuesta de operaciones,
recursos, casos de comprobación y tiempos que permita continuar el TFG.
El resultado es un estudio de ingeniería, con hipótesis identificadas; no
certifica una instalación ni sustituye las comprobaciones necesarias para
adoptar condiciones y tiempos en el modelo de planta. El alcance general
está en el [contexto de fabricación](../docs/contexto-fabricacion.md).

Para cerrar este encargo se elige una propuesta concreta por operación y
montaje, se definen sus controles y se estima el tiempo de la ruta completa.
Cuando no exista un dato específico, se puede emplear un supuesto razonado,
una herramienta funcional definida por dimensiones o un dato de referencia
con sus límites. Se identifica su procedencia y se distingue del dato medido.
Para los casos mecánicos se describen las comprobaciones y se proponen sus
entradas; los datos y modelos que deban concretarse antes de resolverlos pueden
quedar pendientes, identificados sin presentar el amarre como capaz.

Una comprobación posterior, una prueba física o una incertidumbre no bloquea
por sí sola la entrega académica. Si condiciona una conclusión, se expresa
qué se ha supuesto y qué habría que comprobar. Una hipótesis no convierte en
viable una trayectoria que se sabe que colisiona ni acredita una capacidad
que no se ha calculado. Si no se encuentra una solución para una función,
se elige la mejor propuesta de estudio justificable, se señala la limitación
y se conserva la consecuencia para la ruta y sus tiempos.

No se cambian los materiales, requisitos, tratamientos ni fronteras acordadas
para facilitar el cierre. Cualquier cambio de estos requiere plantear al
usuario la alternativa y su consecuencia antes de aplicarlo.

## Base y forma de trabajo

Partir de las [rutas](../docs/rutas-fabricacion.md), el
[diseño de estudio](../docs/diseno-fabricacion-estudio.md), los
[casos de amarre](../data/fabricacion/casos-comprobacion-amarres.json) y
las [mediciones de Fusion](../data/fabricacion/mediciones-cad-operaciones-fusion.json).
Reutilizar las consultas y cálculos existentes con sus límites; no repetir
mediciones o búsquedas que ya respondan a la decisión. Seleccionar los cuatro
archivos de la [base CAD de operaciones](../data/cad/README.md#base-para-las-operaciones-de-mecanizado),
comprobando cuerpo y revisión en Fusion, sin modificar los originales. Las
mallas de la culata anterior no representan por sí solas la entrega de estudio.

Resolver las intenciones siguientes en orden de dependencia, avanzando en
paralelo en lo independiente. Cada una termina cuando deja una propuesta
utilizable en el estudio y explica sus límites; no exige eliminar todas las
incertidumbres. Antes de una decisión operativa se consulta al usuario si
quiere buscar fuentes que la ratifiquen, conforme a las instrucciones del
repositorio; no repetir las búsquedas o decisiones ya autorizadas.

## Intenciones

1. **Transferencia de referencias de la culata.** Definir las superficies y
   contactos para pasar del plano inferior a los cierres, laterales y ocho
   conjuntos de guía y caja. Usar las huellas y cotas ya obtenidas en Fusion,
   indicando qué retirada local y qué condición de montaje se suponen en los
   estados intermedios. Si un apoyo propuesto no sirve, elegir otro y comprobar
   la geometría necesaria para la propuesta. No atribuir función por apariencia
   a CUL-5 ni CUL-6: mantener justificada su exclusión del mecanizado de entrega
   y los controles y limpieza que correspondan.

2. **Conductos del cigüeñal.** Utilizar la comprobación geométrica disponible
   para diámetro, entrada, dirección y profundidad. El criterio aceptado por
   el usuario es geométrico: comunicación y ausencia de salidas adicionales,
   sin declarar resistencia ni fijar un espesor funcional mínimo. Informar la
   distancia disponible y la incertidumbre o, si esta no puede cuantificarse,
   identificarlo sin inventar un valor. Para la punta de broca, emplear la
   hipótesis conservadora justificada más adecuada al estudio y expresar el
   intervalo que cubre; 140° es nominal, no una tolerancia de fabricante
   demostrada. No exigir una medición física del ángulo que el usuario no puede
   realizar. No repetir la comprobación completa salvo que la nueva decisión o
   un error identificado lo exijan.

3. **Desbarbado, limpieza y comprobación interior.** Comparar los candidatos
   ya investigados y seleccionar una propuesta preliminar para las dos bocas y
   el cruce oblicuo, describiendo equipo o herramienta funcional, acceso,
   secuencia, limpieza y control propuesto. El mínimo publicado de COFA-X no
   cubre por sí solo todo el intervalo Ø4,95–5,05 mm; AFM también tiene límites
   de aplicación y limpieza. No atribuir a ninguno una validación que no tiene.
   Una propuesta condicionada permite definir el estudio y estimar su tiempo;
   se mantiene la retención antes de inducción hasta que haya fundamento para
   liberar la pieza. No añadir una tercera boca ni un tapón.

4. **Herramientas y condiciones.** Elegir para cada operación una herramienta,
   portaherramientas y máquina candidata, comercial cuando exista una referencia
   adecuada o funcional mediante dimensiones y prestaciones cuando no. Usar
   ToolGuide y Tool Library como fuentes de candidatos, no como prueba de
   compatibilidad o resultado de pieza. Apoyarse en las hipótesis de suministro
   existentes, sin convertir durezas nominales de catálogo en mediciones ni
   trasladar sin justificación propiedades de barra a forja. Definir condiciones
   iniciales de corte con fuente o cálculo y explicar los supuestos relevantes.
   Tener en cuenta las interferencias ya encontradas al elegir una alternativa;
   una comprobación parcial de acceso no demuestra el barrido completo.

5. **Casos de comprobación de amarres.** Relacionar todas las operaciones con
   un caso o una agrupación justificada. Para cada caso describir pieza y estado,
   referencias, apoyos, aprietes, cargas y posiciones de estudio, magnitudes
   que se evaluarán y criterio de aceptación. Usar estimaciones y supuestos de
   ingeniería para las entradas de las que no se dispone de medida, señalando
   las componentes y datos esenciales aún no determinados. Distinguir
   equilibrio, contacto y deformación; relacionar esta última con la
   característica tras la descarga. Cuando se prevea FEM, indicar su propósito,
   condiciones de contorno, salidas y comprobaciones de equilibrio, contacto,
   refinamiento y sensibilidad. No es necesario resolverlo ni cerrar todas sus
   entradas físicas en este encargo; no declarar capaz el útil.

6. **Tiempos de la ruta completa.** Dar para cada operación una estimación
   preliminar o un intervalo de escenario con sus componentes y base. Combinar
   datos de herramienta y recorridos con hipótesis de aproximación,
   manipulación, control, cambios y preparación cuando no haya un dato
   específico; explicar cuáles son supuestos y la sensibilidad dominante.
   Cubrir también desbarbado, inducción, rectificado, equilibrado y lavado.
   Separar tiempo por pieza, ocupación de recurso y preparación o ciclo por
   lote; respetar precedencias y simultaneidad al obtener los totales. Si una
   operación no permite una cifra defendible, no inventarla: identificar el
   componente ausente y entregar un escenario condicionado, sin presentar el
   subtotal como ciclo completo.

## Herramientas y entrega

Usar el MCP de Fusion para la geometría de ambas piezas y CoroPlus ToolGuide
y Tool Library para contrastar herramientas y conjuntos, aprovechando las
consultas ya guardadas. Si la integración de torneado no permite importar un
conjunto, definirlo manualmente con sus dimensiones y fuente. No confundir
complemento instalado, sesión activa y transferencia operativa. Si falta una
función o sesión, conservar el resultado disponible y su límite; no inventar
una consulta. Usar fuentes técnicas y cálculos reproducibles; Python se ejecuta
con `scripts/uv.ps1` o `scripts/uv.sh` y `--locked`.

Incorporar las fichas a [rutas-fabricacion.md](../docs/rutas-fabricacion.md),
sin crear otra secuencia paralela. Requisitos y nominales permanecen en su
documento dueño. Guardar una sola vez en `data/fabricacion/` o
`data/emplazamiento/fuentes/` los datos nuevos y su procedencia, y enlazarlos
desde las fichas. Conservar los antecedentes necesarios para entender las
decisiones y no repetir verificaciones ya realizadas.

La entrega debe permitir seguir el recorrido completo de ambas piezas y
distinguir, para cada operación, la propuesta, los supuestos, la estimación
de tiempo y las comprobaciones que condicionan su adopción. Los casos y los
tiempos no se presentan como resultados industriales ni se trasladan al
modelo de planta antes de cumplir el
[contexto de fabricación](../docs/contexto-fabricacion.md). Una lista de
faltantes no sustituye la propuesta; tampoco se oculta una limitación esencial.

## Fuera de este encargo

No ejecutar FEM ni crear mallas. Comprobar los medios disponibles cuando se
prevea FEM, sin atribuirles funciones o licencias no verificadas ni prescribir
el uso de mallas anteriores. No generar CAM de producción, diseñar el motor
en servicio, atribuir ensayos o cualificación industrial, iniciar la
simulación de planta ni editar la memoria. Retirar este plan cuando su
encargo se haya incorporado a los documentos y datos correspondientes.
