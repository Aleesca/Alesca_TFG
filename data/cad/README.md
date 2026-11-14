# Diseños CAD del proyecto

## Base para las operaciones de mecanizado

Para definir las operaciones de cigüeñal, el usuario ha aclarado que el
objetivo válido es el original [Ciguenal.step](Ciguenal.step). La preforma
de estudio lo contiene según la diferencia booleana en Fusion. Las revisiones
P-CIG-5-B y P-CIG-5-C son antecedentes distintos y sus operaciones y tiempos
no se trasladan automáticamente al original, especialmente en conductos.
La culata mantiene el par de estudio definido en
[diseno-fabricacion-estudio.md](../../docs/diseno-fabricacion-estudio.md).

| Pieza y función | Diseño | STEP de intercambio | Fusion editable |
| --- | --- | --- | --- |
| Culata: entrada de material | PF-CUL-02 | [preforma-culata-estudio.step](estudio/preforma-culata-estudio.step) | [preforma-culata-estudio.f3d](estudio/preforma-culata-estudio.f3d) |
| Culata: objetivo final | CUL-E-02, revisión 1 de estudio | [culata-radios-estudio.step](estudio/culata-radios-estudio.step) | [culata-radios-estudio.f3d](estudio/culata-radios-estudio.f3d) |
| Cigüeñal: entrada de material | PF-CIG-02 | [preforma-ciguenal-estudio.step](estudio/preforma-ciguenal-estudio.step) | [preforma-ciguenal-estudio.f3d](estudio/preforma-ciguenal-estudio.f3d) |
| Cigüeñal: objetivo final | Original indicado por el usuario | [Ciguenal.step](Ciguenal.step) | No se asigna una copia editable equivalente |

La entrada adoptada para el mecanizado lateral de culata es
[preforma-culata-juntas.step](estudio/preforma-culata-juntas.step) limita la
reserva lateral al sellado definido y a las huellas de referencia necesarias.
[junta-admision-estudio.step](estudio/junta-admision-estudio.step) concreta
la interfaz conjugada nominal; no añade una familia fabricada en planta.
Su geometría, contención y reimportación están en
interfaces-laterales-culata.json (`data/fabricacion/interfaces-laterales-culata.json`).
La variante lateral anterior, `estudio/preforma-culata-laterales.step`, se
retiró del árbol. Sus ensayos quedan en
comprobacion-desahogo-lateral-culata.json (`data/fabricacion/comprobacion-desahogo-lateral-culata.json`),
acceso-junta-lateral-culata.json (`data/fabricacion/acceso-junta-lateral-culata.json`)
y
cepillado-junta-lateral-culata.json (`data/fabricacion/cepillado-junta-lateral-culata.json`).
PF-CUL-J conserva las demás reservas, según la
[definición técnica](../../docs/definicion-tecnica-piezas.md#interfaces-laterales-del-estudio).

La tapa de culata no entra en esos pares. Su entrega sigue en
[Tapa Culata.step](<CAD%20-%20Piezas/Tapa%20Culata.step>) y su entrada de
estudio está en
[preforma-tapa-culata-estudio.step](estudio/preforma-tapa-culata-estudio.step):
la junta queda 1,5 mm por fuera y los taladros de fijación, a Ø7 mm. No hay
F3D de esa entrada. La pieza que apoya en la culata es la entrega. La ficha
está en la
[definición técnica de las piezas](../../docs/definicion-tecnica-piezas.md).

El F3D conserva la copia de trabajo de Fusion y el STEP permite intercambiar
su geometría; tener ambos formatos no constituye una duplicación sin función.
Cada operación debe representar el estado de material que realmente mecaniza.
Los dos extremos del proceso no sustituyen automáticamente sus estados
intermedios, que se definirán cuando la operación los necesite.

Los cinco estados hipotéticos de entrada CIG-02M y tras cada muñequilla
están medidos en
`estados_hipoteticos` (`data/fabricacion/geometria-montaje-excentrico-fusion.json`).
Sus STEP y su F3D se retiraron del árbol. Esa medida conserva los extremos
y enlaces de la preforma: no constituye preparación vigente ni sustituye
los originales. La limitación y transferencia se explican en
[la ruta](../../docs/rutas-fabricacion.md#desarrollo-pendiente-del-montaje-excéntrico-cig-02m).

Los archivos y sus comprobaciones están identificados en
estudio-fabricacion-fusion.json (`data/definicion-piezas/resultados/estudio-fabricacion-fusion.json`)
y, para CUL-E-02, en
radios-culata-fusion.json (`data/definicion-piezas/resultados/radios-culata-fusion.json`).

## Originales y revisiones anteriores

Los STEP de la raíz respaldan las mediciones iniciales y de emplazamiento;
el original del cigüeñal es también el objetivo de fabricación indicado.
Los de [entrega/](entrega/) son las revisiones anteriores CUL-E-01
y P-CIG-5-B; sus F3D se utilizaron para construir los diseños de estudio.
Se conservan por esas dependencias y no sustituyen al original del cigüeñal.

Las mallas de culata existentes se generaron sobre
`entrega/culata-entrega.step`, correspondiente a CUL-E-01. No acreditan por
sí mismas un resultado sobre CUL-E-02. Cambiar el archivo de referencia no
traslada las comprobaciones, identificadores de caras ni resultados entre
revisiones.

## Corrección y herramientas de estudio

[ciguenal-equilibrado.step](estudio/ciguenal-equilibrado.step) es la copia
corregida elegida para el CAD nominal; su geometría y límites están en
equilibrado-estudio.json (`data/fabricacion/equilibrado-estudio.json`).

Los dos STEP de [herramientas/](herramientas/) contienen los perfiladores
propios de las cajas. Su definición y comprobaciones están en
perfilador-cajas.json (`data/fabricacion/perfilador-cajas.json`).

Los cuatro STEP de [edm-laterales/](herramientas/edm-laterales/) son
electrodos propios: principal conformado R6 y rincón oblicuo para cada
lado. Sus firmas y volúmenes vigentes están en
electrodos-laterales-fusion.json (`data/fabricacion/electrodos-laterales-fusion.json`).
El frente R6 y la cobertura de adyacentes están en
cobertura-adyacentes-laterales-fusion.json (`data/fabricacion/cobertura-adyacentes-laterales-fusion.json`);
el montaje y la reserva objetivo, en
montaje-edm-laterales-fusion.json (`data/fabricacion/montaje-edm-laterales-fusion.json`)
y
reserva-objetivo-laterales-fusion.json (`data/fabricacion/reserva-objetivo-laterales-fusion.json`).
Los scripts de captura se retiraron. Son geometrías funcionales de estudio,
sin receta EDM acreditada.

El [DWG HAIMER 77.160.06](herramientas/haimer/77-160-06.dwg) es el plano
descargado por el usuario de la ficha oficial de la alargadera Mini Shrink.
Se conserva con su referencia comercial. Las cotas rotuladas y las medidas
de su geometría se distinguen en `verificacion_montaje` de
recorrido-alb225-fusion.json (`data/fabricacion/recorrido-alb225-fusion.json`);
el dibujo no acredita por sí solo una longitud mínima de agarre.

## Componentes del conjunto original

Los archivos de `CAD - Piezas/` conservan componentes y conjuntos de referencia;
no son las revisiones objetivo para mecanizar culata y cigüeñal. La culata
suelta, su tapa y la junta intervienen en las comprobaciones de cierre.
Los componentes ajenos a la frontera de fabricación se conservan como
originales de referencia, sin añadir familias al estudio de planta.
Los CATProduct requieren sus componentes externos y no se presentan como
ensamblajes autónomos completos.

Para el cigüeñal original se usa únicamente [Ciguenal.step](Ciguenal.step).
La exportación de `CAD - Piezas/` repetía exactamente su sección STEP `DATA`,
con diferencias de cabecera, y carecía de referencias propias.

## Incorporación de las exportaciones iniciales

El usuario incorporó el 2026-09-29 estas exportaciones STEP de culata y
cigüeñal, generadas desde Autodesk Fusion según sus cabeceras:

| Archivo | Pieza identificada por el nombre del archivo |
|---|---|
| [`Culata.step`](Culata.step) | Culata |
| [`Ciguenal.step`](Ciguenal.step) | Cigüeñal |

Se conservan como material inicial del caso. Su incorporación no supone que
las geometrías estén validadas. Su uso como cuerpos finales en la recogida de
emplazamiento se detalla a continuación y no sustituye la base de operaciones
indicada al inicio.

El [criterio metodológico confirmado](../../docs/criterio-inicial-modelado-evaluacion.md#modelos-cad-de-culata-y-cigüeñal)
define su función en el estudio.

## Uso confirmado en la recogida de emplazamiento

El 2026-10-13 el usuario confirma que representan las piezas finales y que
se estudian solo los cuerpos «Culata» y «Ciguenal v1». Los componentes del
ensamblaje de culata no se agregan como familias de fabricación. La decisión,
materiales propuestos, medidas, métodos y límites se conservan en el
[registro propietario del caso](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#cad-de-referencia-y-contraste-de-materiales-bmwtoyota).

Las envolventes por producto (`data/cad/envolventes-productos.json`) conservan las
cotas medidas, el método y las huellas de los STEP y de las mediciones en
Git. Sirven para cribado geométrico y no incluyen bruto, útiles o apoyos.
No añaden datums, tolerancias o una reparación del modelo.

El contraste del 2026-10-15 añade una
[estimación nominal de masa del cigüeñal](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#estimación-nominal-de-masa-del-cigüeñal)
y el [volumen de culata en Fusion](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#volumen-de-culata-en-fusion),
separados de una validación industrial. No se
reparan los STEP, se cambia su material ni se guarda el documento temporal
de Fusion. La masa preliminar de culata (`data/emplazamiento/resultados/componentes/masa-culata-nominal.json`)
es de 14,20 kg, calculada con ese volumen y la densidad de referencia de
2.660 kg/m³ aceptada por el usuario. La ficha de densidad no acredita la
identidad exacta del grado BMW en condición T5. Las masas de los brutos
de estudio se calculan sobre los sólidos de [estudio/](estudio/), sin
atribuirlas a un lote industrial.

La [definición técnica de piezas](../../docs/definicion-tecnica-piezas.md)
amplía la identificación de superficies mediante el MCP de Fusion y propone
referencias y requisitos por función. Sus cotas nominales no añaden
tolerancias de aceptación ni acreditan la conformidad UNE de un lote.

Los registros de componentes en el [almacén SQLite](../../docs/almacen-datos.md)
conservan el diagnóstico de volumen, la lectura de Fusion, las masas y las
hipótesis de embalaje, lavado y cribado de equipos. Incluyen entradas,
métodos, fórmulas, límites y huellas de las consultas y cálculos puntuales;
sus nueve scripts auxiliares se retiraron del conjunto de trabajo.
Las huellas de código identifican esas ejecuciones históricas, cuyo código
puede recuperarse en Git. No se reinterpretan como una comprobación de
archivos actuales ni se actualizan para aparentar una nueva ejecución.

Los sondeos puntuales de conductos y equilibrado nominal se conservan en
conductos-y-equilibrado-nominal.json (`data/fabricacion/conductos-y-equilibrado-nominal.json`).
Los diseños nativos y los STEP conservan la geometría de estudio. Los scripts
que construyeron o midieron las copias se retiraron del conjunto de trabajo;
sus huellas registran las ejecuciones históricas y el código está en Git.
