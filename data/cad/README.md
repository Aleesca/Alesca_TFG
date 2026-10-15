# Exportaciones CAD iniciales

El usuario incorporó el 2026-09-29 estas exportaciones STEP de culata y
cigüeñal, generadas desde Autodesk Fusion según sus cabeceras:

| Archivo | Pieza identificada por el nombre del archivo |
|---|---|
| [`Culata.step`](Culata.step) | Culata |
| [`Ciguenal.step`](Ciguenal.step) | Cigüeñal |

Se conservan como material inicial para el caso base. Su incorporación inicial no
supone que las geometrías estén validadas ni que representen ya la preforma y la
pieza final requeridas. En esta carpeta todavía no constan los archivos
editables, las cotas con su procedencia, los parámetros derivados ni una revisión
identificada del caso.

Al abordar el hito 3 se revisarán estos archivos conforme al
[recorrido CAD del plan](../../plans/organizacion-tfg-planta-motorizacion.md#carril-a-decisión-operativa-de-cad)
y al [criterio metodológico confirmado](../../docs/criterio-inicial-modelado-evaluacion.md#modelos-cad-de-culata-y-cigüeñal).

## Uso confirmado en la recogida de emplazamiento

El 2026-10-13 el usuario confirma que representan las piezas finales y que
se estudian solo los cuerpos «Culata» y «Ciguenal v1». Los componentes del
ensamblaje de culata no se agregan como familias de fabricación. La decisión,
materiales propuestos, medidas, métodos y límites se conservan en el
[registro propietario del caso](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#cad-de-referencia-y-contraste-de-materiales-bmwtoyota).

La extracción BREP posterior conserva ambos STEP. La culata falla la
validación estándar y exacta; el cigüeñal pasa la estándar y falla la exacta
adicional. Las envolventes sirven para cribado con esas condiciones y los
volúmenes permanecen como diagnóstico, sin masa validada. Esta lectura no
añade un modelo editable, bruto, datums, tolerancias o reparación geométrica.
La trazabilidad de la ejecución está en el
[seguimiento](../../plans/ejecucion/recogida-datos-emplazamiento.md#continuación-hasta-agotar-las-cuestiones-previstas).

El contraste del 2026-10-15 añade una
[estimación nominal de masa del cigüeñal](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#estimación-nominal-de-masa-del-cigüeñal)
y el [volumen de culata en Fusion](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#volumen-de-culata-en-fusion),
separados de los campos históricos y de una validación industrial. No se
reparan los STEP, se cambia su material ni se guarda el documento temporal
de Fusion. La masa del bruto y la de la culata siguen pendientes.
