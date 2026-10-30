# Revisiones anteriores de entrega

Estos archivos conservan CUL-E-01, revisión geométrica 2, y P-CIG-5-B,
revisión geométrica 2. Para las operaciones de mecanizado se usan los
[pares de preforma y objetivo de estudio](../README.md#base-para-las-operaciones-de-mecanizado):
PF-CUL-02 con CUL-E-02 y PF-CIG-02 con P-CIG-5-C. El nombre de esta carpeta
no convierte sus archivos en los objetivos finales de la fase actual.

Se conservan como fuentes de reconstrucción y referencia de mediciones y
cálculos anteriores, incluidas las mallas de CUL-E-01.

Copias de diseño creadas mediante el MCP de Fusion a partir de Culata v2,
revisión 2, y Ciguenal v1, revisión 1. Cada archivo contiene un solo cuerpo
sólido. La geometría y las condiciones están en los documentos dueños:
[definición técnica](../../../docs/definicion-tecnica-piezas.md) y
[fabricabilidad](../../../docs/preformas-fabricabilidad.md).

| Pieza | Fusion editable | STEP | Geometría de estudio |
|---|---|---|---|
| Culata | [culata-entrega.f3d](culata-entrega.f3d) | [culata-entrega.step](culata-entrega.step) | Ocho alojamientos Ø6 y ocho cajas Ø31/Ø35 con fondos anulares; ajustes y conjugados pendientes. |
| Cigüeñal | [ciguenal-entrega.f3d](ciguenal-entrega.f3d) | [ciguenal-entrega.step](ciguenal-entrega.step) | Cuatro redes separadas de dos taladros ciegos intersectantes Ø5 de comparación. |

Los documentos de nube se llaman «Culata entrega» y «Ciguenal entrega».
Sus identificadores y versiones, las huellas de los archivos y la comprobación
por reimportación están en el [manifiesto](../../../results/definicion-piezas/revision-entrega-fusion.json).
Fusion y STEP se han reimportado: en ambos sentidos, la diferencia booleana
respecto al cuerpo de trabajo es vacía. Esta equivalencia geométrica no
acredita una tolerancia ni la aptitud industrial de las piezas.

El [script de diseño](../../../scripts/fusion_diseno_entrega.py) reconstruye
las copias mediante el MCP con escritura, usando los documentos originales
indicados abiertos. Sustituye el contenido de las copias «… entrega», las
guarda y vuelve a exportarlas. Los valores de estudio no son dimensiones
comerciales ni ajustes; cualquier cambio requiere repetir las comprobaciones.

`fusion_diseno_entrega.py` importa funciones de
`fusion_interfaces_piezas.py`. Ambos se conservan para reconstruir esta
revisión; los F3D de esta carpeta son, además, entradas del constructor
`fusion_estudio_fabricacion.py`. Conservar el STEP de intercambio no
sustituye esas funciones ni acredita una secuencia de construcción
paramétrica en el archivo nativo.
