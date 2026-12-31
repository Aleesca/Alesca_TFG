# Preformas y mecanizado en PlantaSim

La asignación de almacenes está incorporada en la [jornada](../visor/README.md).
La [definición de las preformas](../docs/definicion-preformas.md) y su impacto en planta
quedaron integrados en #91. Sigue pendiente confirmar la brida adaptadora A2-6/A8 del CSC-260.

## 3. Qué debe cambiar al mecanizar *(pendiente)*

Los [bastidores del visor](../visor/kit/exts/plantasim.simulador/plantasim/simulador/logistica.py)
cambian de modelo según el circuito y reutilizan la misma pieza por familia. En la vista **Pieza**,
el [exportador](../scripts/simulacion/exportar_piezas.py) agrupa caras de los sólidos finales y el
[visor](../visor/pieza.mts) colorea el avance. [TAP-01](../visor/tapa.mts) ya aproxima la retirada
de material en los orificios y la junta, pero todavía sobre la geometría anterior de la tapa.

Quiero usar los brutos de recepción ya adoptados en el camión, el almacén y la carga de la primera
máquina (incluyendo `OP-15` en cigüeñal y la sustitución en bancos, amarres Lagun y `TAP-01`).
Como primera prueba, seguir uno de los diez taladros de brida de `OP-110` desde la cara ya
refrentada. Debe verse cómo penetra la punta, cuándo atraviesa la cara opuesta y cómo queda
abierto el agujero al retirar la broca. Al retroceder y volver al mismo instante debe quedar
la misma geometría. Después, extenderlo al resto de operaciones, conservando el sobrematerial
entre desbaste y acabado. Dejar el verde como ayuda opcional y distinguir la piel de fundición
o forja de las superficies recién cortadas. Añadir viruta y refrigerante donde proceda.

Si cambia el suministro o la ruta, revisar masas, amarres, herramientas, tiempos, capacidad y
costes antes de adoptar el cambio. Si solo cambia la representación, comprobar que se conservan
los eventos del motor y que el visor sigue siendo fluido. Las comprobaciones son digitales.
Los vídeos orientan la revisión y no acreditan el suministro concreto del TFG.
