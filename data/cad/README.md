# Diseños CAD del proyecto

## Base para las operaciones de mecanizado

El original [Ciguenal.step](Ciguenal.step) conserva la referencia geométrica.
La ruta aplica la [concesión CIG-5](../../docs/definicion-tecnica-piezas.md#concesión-geométrica-aprobada-para-fabricación-cig-5)
en las galerías. El [diseño de estudio](../../docs/diseno-fabricacion-estudio.md)
recoge las preformas y las comprobaciones de fabricación.

| Pieza y función | Diseño | STEP de intercambio | Fusion editable |
| --- | --- | --- | --- |
| Culata: entrada de material | PF-CUL-J, revisión 2 | [preforma-culata.step](estudio/preforma-culata.step) | [preforma-culata.f3d](estudio/preforma-culata.f3d) |
| Culata: objetivo final | CUL-E-02, revisión 1 de estudio | [culata-radios-estudio.step](estudio/culata-radios-estudio.step) | [culata-radios-estudio.f3d](estudio/culata-radios-estudio.f3d) |
| Cigüeñal: entrada nominal de estudio | Forjado con salida en brazos y reserva en hombros | [preforma-ciguenal.step](estudio/preforma-ciguenal.step) | [preforma-ciguenal.f3d](estudio/preforma-ciguenal.f3d) |
| Tapa: entrada nominal de estudio | PF-TAP-01 | [preforma-tapa-culata.step](estudio/preforma-tapa-culata.step) | [preforma-tapa-culata.f3d](estudio/preforma-tapa-culata.f3d) |
| Cigüeñal: referencia de la ruta | Original con concesión CIG-5 en la ruta | [Ciguenal.step](Ciguenal.step) | Sin revisión de entrega derivada |
| Cigüeñal: galerías rectas | Original con la concesión CIG-5 aplicada, para PlantaSim | [ciguenal-galerias-rectas.step](estudio/ciguenal-galerias-rectas.step) | [ciguenal-galerias-rectas.f3d](estudio/ciguenal-galerias-rectas.f3d) |

Los tres F3D de entrada son sólidos de edición directa importados de los STEP
de la tabla. Si se [reconstruyen las preformas](../../scripts/definicion_piezas/fusion/construir_preformas_fusion.py),
hay que renovar esas copias. La forja se recibe antes de [OP-15](../../docs/definicion-preformas.md#centrado-por-masas-en-op-15).
La centradora determina el eje de cada pieza, por lo que la entrada no lleva los puntos de torno.

El sólido con galerías rectas sale de borrar en Fusion las 24 caras de las redes curvas y taladrar las cuatro
rectas Ø5. Las demás caras coinciden con las del original. No incluye la rotura de aristas de las bocas ni
sustituye a `Ciguenal.step` en los cálculos.

PF-CUL-02 se conserva como antecedente en
[STEP](estudio/preforma-culata-estudio.step) y [F3D](estudio/preforma-culata-estudio.f3d).

Las tres entradas se construyen a partir de las anteriores, que se conservan porque de ellas parten la
construcción y los cálculos de amarre, CAM y cobertura:
[preforma-culata-juntas.step](estudio/preforma-culata-juntas.step),
[preforma-tapa-culata-estudio.step](estudio/preforma-tapa-culata-estudio.step) y
[preforma-ciguenal-reservas-axiales.step](estudio/preforma-ciguenal-reservas-axiales.step), que a su vez
deriva de [preforma-ciguenal-estudio.step](estudio/preforma-ciguenal-estudio.step).
En [TAP-01-R80.blend](estudio/TAP-01-R80.blend), la escena **Recepción** muestra la
preforma teselada desde Fusion. **Avance R80** conserva el planeado posterior al
mandrinado y su mapa de tiempos. Las escenas comparten cámara y posición de la pieza.

La [definición de las preformas](../../docs/definicion-preformas.md) explica qué cambia en cada una, y sus
secciones de control están en [anejo_figuras/preformas](anejo_figuras/preformas/).

La reserva lateral de culata procede de
[preforma-culata-juntas.step](estudio/preforma-culata-juntas.step), que limita
la reserva lateral al sellado definido y a las huellas de referencia necesarias.
[junta-admision-estudio.step](estudio/junta-admision-estudio.step) concreta
la interfaz conjugada nominal; no añade una familia fabricada en planta.
Su geometría, contención y reimportación están en
interfaces-laterales-culata.json (`data/fabricacion/interfaces-laterales-culata.json`),
y sus ensayos laterales asociados en
comprobacion-desahogo-lateral-culata.json (`data/fabricacion/comprobacion-desahogo-lateral-culata.json`),
acceso-junta-lateral-culata.json (`data/fabricacion/acceso-junta-lateral-culata.json`)
y cepillado-junta-lateral-culata.json (`data/fabricacion/cepillado-junta-lateral-culata.json`).
PF-CUL-J conserva las demás reservas, según la
[definición técnica](../../docs/definicion-tecnica-piezas.md#interfaces-laterales-del-estudio).

La tapa de culata no entra en esos pares. Su entrega sigue en
[Tapa Culata.step](<CAD%20-%20Piezas/Tapa%20Culata.step>) y su entrada de
estudio está en
[preforma-tapa-culata.step](estudio/preforma-tapa-culata.step):
la junta queda 1,5 mm por fuera y los taladros de fijación son cónicos. No hay
F3D de esa entrada. La pieza que apoya en la culata es la entrega. La ficha
está en la
[definición técnica de las piezas](../../docs/definicion-tecnica-piezas.md).

En los pares con ambos formatos, el F3D conserva la copia de trabajo de Fusion
y el STEP permite intercambiar su geometría; tener ambos no constituye una
duplicación sin función. Cada operación debe representar el estado de material
que realmente mecaniza. Los dos extremos del proceso no sustituyen
automáticamente sus estados intermedios, que se definirán cuando la operación
los necesite.

Los archivos de estudio de culata y sus comprobaciones están identificados en
estudio-fabricacion-fusion.json (`data/definicion-piezas/resultados/estudio-fabricacion-fusion.json`)
y, para CUL-E-02, en
radios-culata-fusion.json (`data/definicion-piezas/resultados/radios-culata-fusion.json`).

## Originales y entrega de culata

Los STEP de la raíz respaldan las mediciones iniciales y de emplazamiento.
En [entrega/](entrega/) se conserva únicamente la
revisión anterior de culata CUL-E-01
([culata-entrega.step](entrega/culata-entrega.step) y
[culata-entrega.f3d](entrega/culata-entrega.f3d)), cuyo F3D sirvió de base para
construir los diseños de estudio de culata.

## Herramientas de estudio

En [herramientas/](herramientas/) se conservan los perfiladores propios de las
cajas (`perfilador-cajas-31.step` y `perfilador-cajas-35.step`), cuya
definición y comprobaciones están en
perfilador-cajas.json (`data/fabricacion/perfilador-cajas.json`), junto con
las herramientas virtuales de tapa (`tapa-mandrinado.stp`, `tapa-planeado.stp`
y `aviso-sandvik.txt`).

Los cuatro STEP de [edm-laterales/](herramientas/edm-laterales/) son
electrodos propios de culata: principal conformado R6 y rincón oblicuo para
cada lado. Sus firmas y volúmenes vigentes están en
electrodos-laterales-fusion.json (`data/fabricacion/electrodos-laterales-fusion.json`).
El frente R6 y la cobertura de adyacentes están en
cobertura-adyacentes-laterales-fusion.json (`data/fabricacion/cobertura-adyacentes-laterales-fusion.json`);
el montaje y la reserva objetivo, en
montaje-edm-laterales-fusion.json (`data/fabricacion/montaje-edm-laterales-fusion.json`)
y
reserva-objetivo-laterales-fusion.json (`data/fabricacion/reserva-objetivo-laterales-fusion.json`).
Son geometrías funcionales de estudio, sin receta EDM acreditada.

El [DWG HAIMER 77.160.06](herramientas/haimer/77-160-06.dwg) es el plano
descargado por el usuario de la ficha oficial de la alargadera Mini Shrink.
Se conserva con su referencia comercial. Las cotas rotuladas y las medidas
de su geometría se distinguen en `verificacion_montaje` de
recorrido-alb225-fusion.json (`data/fabricacion/recorrido-alb225-fusion.json`);
el dibujo no acredita por sí solo una longitud mínima de agarre.

## Componentes del conjunto original

Los archivos de `CAD - Piezas/` conservan componentes y conjuntos de referencia;
no son las revisiones objetivo para mecanizar culata ni el cigüeñal. La culata
suelta, su tapa y la junta intervienen en las comprobaciones de cierre.
Los componentes ajenos a la frontera de fabricación se conservan como
originales de referencia, sin añadir familias al estudio de planta.
Los CATProduct requieren sus componentes externos y no se presentan como
ensamblajes autónomos completos.

Para las mediciones de la pieza de referencia se usa [Ciguenal.step](Ciguenal.step).

## Incorporación de las exportaciones iniciales

El usuario incorporó el 2026-09-29 estas exportaciones STEP de culata y
cigüeñal, generadas desde Autodesk Fusion según sus cabeceras:

| Archivo | Pieza identificada por el nombre del archivo |
|---|---|
| [`Culata.step`](Culata.step) | Culata |
| [`Ciguenal.step`](Ciguenal.step) | Cigüeñal |

Se conservan como material inicial del caso. Se usaron como geometrías finales
de referencia en la recogida de emplazamiento, según la sección siguiente.

El [criterio metodológico confirmado](../../docs/criterio-modelado-evaluacion.md#modelos-cad-de-culata-cigüeñal-y-tapa-de-culata)
define su función en el estudio.

## Uso confirmado en la recogida de emplazamiento

El 2026-10-13 el usuario acotó esa recogida de datos a las piezas finales
«Culata» y «Ciguenal v1». La tapa se incorporó después como familia de
mecanizado, con su propia [ficha técnica](../../docs/definicion-tecnica-piezas.md#ficha-de-tapa-de-culata).
La decisión inicial, los materiales propuestos, las medidas, los métodos y
los límites se conservan en el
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
de estudio de culata se calculan sobre los sólidos de [estudio/](estudio/), sin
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
