# Intenciones para estimar el coste de preformas y pieza bruta

Quiero cuantificar el bloque de preformas o pieza bruta del estudio de
[costes de fabricación](../docs/costes-fabricacion.md), para las tres familias
y el único programa vigente, `V300000`. El trabajo se hará directamente en
`main`, sin abrir una PR, y sin editar `TFG_Memoria/`.

Quiero partir de las preformas, materiales y masas brutas establecidos en la
[definición técnica de piezas](../docs/definicion-tecnica-piezas.md) y el
[diseño de fabricación](../docs/diseno-fabricacion-estudio.md): culata, tapa de
culata y cigüeñal. Para cada familia se considerarán las condiciones de
suministro, conformado, tratamiento e inspección allí fijadas.

Quiero delegar la búsqueda de referencias públicas en Codex `gpt-6-luna` con
razonamiento `medium` y el plugin de Exa, dando prioridad a España y Europa. Si
se incorporan documentos PDF públicos, quiero seguir el procedimiento del
[gestor de fuentes](../docs/gestion-fuentes.md).

Quiero distinguir el precio del metal base del de la preforma conformada, que
puede incluir el proceso de fabricación, tratamiento, inspección y utillajes.
Cuando no haya un precio directo equivalente, quiero estudiar una estimación
orientativa documentada, con intervalo y valor adoptado cuando la evidencia lo
permita. Deben quedar identificados las fuentes, los comparables, sus
diferencias, los ajustes, el volumen de lote, los utillajes, el flete y los
límites de la estimación. Una cotización de metal base por sí sola no representa
el coste de una preforma terminada.

Quiero respetar la frontera del marco de costes: excluir el transporte externo,
indicando cuándo una fuente no permite separarlo; no añadir una merma externa
del proveedor a las `303.461` entradas por familia; y mantener la viruta y la
chatarra como crédito no modelado. Las `304` muestras destructivas de cigüeñal
ya están contenidas en esas entradas.

Quiero guardar las fuentes, hipótesis y cálculos en el almacén de datos del
proyecto y actualizar el documento de costes con los resultados por familia en
`€/preforma`, `€/año` y `€/pieza buena`, siempre que existan datos suficientes.
Las estimaciones deben ser reproducibles y no presentarse como ofertas
comerciales vinculantes. Si falta evidencia, quiero que se indique la limitación
en vez de completar el resultado sin respaldo.

Cuando el trabajo esté incorporado, quiero retirar este archivo de `plans/`.
