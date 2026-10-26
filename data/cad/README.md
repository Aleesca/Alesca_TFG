# Exportaciones CAD iniciales

El usuario incorporó el 2026-09-29 estas exportaciones STEP de culata y
cigüeñal, generadas desde Autodesk Fusion según sus cabeceras:

| Archivo | Pieza identificada por el nombre del archivo |
|---|---|
| [`Culata.step`](Culata.step) | Culata |
| [`Ciguenal.step`](Ciguenal.step) | Cigüeñal |

Se conservan como material inicial para el caso base. Su incorporación inicial no
supone que las geometrías estén validadas. El uso como cuerpos finales y las
medidas disponibles se detallan a continuación. Las revisiones editables de
entrega están en [entrega/](entrega/README.md). Las preformas nominales y
P-CIG-5-C del [diseño de estudio](../../docs/diseno-fabricacion-estudio.md)
se guardan aparte en [estudio/](estudio/).

El [criterio metodológico confirmado](../../docs/criterio-inicial-modelado-evaluacion.md#modelos-cad-de-culata-y-cigüeñal)
define su función en el estudio.

## Uso confirmado en la recogida de emplazamiento

El 2026-10-13 el usuario confirma que representan las piezas finales y que
se estudian solo los cuerpos «Culata» y «Ciguenal v1». Los componentes del
ensamblaje de culata no se agregan como familias de fabricación. La decisión,
materiales propuestos, medidas, métodos y límites se conservan en el
[registro propietario del caso](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#cad-de-referencia-y-contraste-de-materiales-bmwtoyota).

Las [envolventes por producto](envolventes-productos.json) conservan las
cotas medidas, el método y las huellas de los STEP y de las mediciones en
Git. Sirven para cribado geométrico y no incluyen bruto, útiles o apoyos.
No añaden datums, tolerancias o una reparación del modelo.

El contraste del 2026-10-15 añade una
[estimación nominal de masa del cigüeñal](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#estimación-nominal-de-masa-del-cigüeñal)
y el [volumen de culata en Fusion](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#volumen-de-culata-en-fusion),
separados de una validación industrial. No se
reparan los STEP, se cambia su material ni se guarda el documento temporal
de Fusion. La [masa preliminar de culata](../../results/emplazamiento/componentes/masa-culata-nominal.json)
es de 14,20 kg, calculada con ese volumen y la densidad de referencia de
2.660 kg/m³ aceptada por el usuario. La ficha de densidad no acredita la
identidad exacta del grado BMW en condición T5. Las masas de los brutos
de estudio se calculan sobre los sólidos de [estudio/](estudio/), sin
atribuirlas a un lote industrial.

La [definición técnica de piezas](../../docs/definicion-tecnica-piezas.md)
amplía la identificación de superficies mediante el MCP de Fusion y propone
referencias y requisitos por función. Sus cotas nominales no añaden
tolerancias de aceptación ni acreditan la conformidad UNE de un lote.
