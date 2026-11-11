# Rendimiento de fabricación para el programa de producción

La demanda vigente es de **300.000 piezas buenas al año de cada familia**:
culata, tapa de culata y cigüeñal. Las entradas aún no están fijadas.
Los escenarios de 240.000 y 360.000 eran demandas alternativas de salida,
no cantidades de entrada obtenidas de un rendimiento. Se retiran del
programa activo por decisión del alumno.

El rendimiento que necesita el cálculo es la fracción de preformas
admitidas a la ruta interna que acaba como piezas buenas liberadas.
Hay que distinguirlo del rechazo del proveedor, del rendimiento a primera
pasada, del retrabajo y de disponibilidad o rendimiento de velocidad del
OEE. Si existen retrabajos, su carga debe contabilizarse además de la
fracción final de piezas buenas. No se adopta rendimiento 1 ni 0,98.

La investigación no permite todavía fijar una media transferible a estas
tres rutas. El registro canónico de fuentes y límites es
`data/fabricacion/fuentes/rendimiento-produccion.json`.

Se contrastaron, entre otros, estos dos casos primarios:

- El [caso de culata LPDC publicado en Integrasi, vol. 9 n.º 1 (2024)](https://jurnal.um-palembang.ac.id/integrasi/article/view/7816)
  presenta rechazo por un defecto de llenado de 0,98 % antes y 0,64 %
  después de la mejora. Es un defecto particular de fundición; no son
  tasas totales de rechazo del mecanizado interno ni dos observaciones
  independientes de una población industrial comparable.
- El [estudio industrial HPDC publicado el 22 de julio de 2025](https://link.springer.com/article/10.1007/s40962-025-01702-8)
  incluye colada y operaciones posteriores. Publica scrap medio de cadena
  del 11,2 % y un conjunto de 124.128 registros de calidad posteriores,
  condicionado por los controles y la selección del proceso. La frontera
  y la población no equivalen a preformas admitidas a nuestra ruta interna.

Promediar esos porcentajes mezclaría un defecto específico, el suministro
y la cadena completa. Tampoco se considera media industrial una cifra de
objetivo de mejora, una aceptación de experimento sin denominador claro
o una media entre un periodo anterior y otro posterior a una intervención.

Para adoptar un rendimiento hacen falta datos comparables de entradas,
salidas buenas, rechazo y retrabajo de la ruta o un proxy cuya transferencia
se justifique. Cuando se disponga de varias observaciones comparables, la
media se calculará como total de buenas dividido por total de entradas si
se conocen las poblaciones, conservando periodos y condiciones. Hasta
entonces la media y los rendimientos por familia permanecen vacíos.

Los ciclos y módulos unitarios del estudio siguen disponibles. Los
nominales sin pérdidas son límites inferiores de carga, no una estimación
de éxito 100 %. La dotación, la cobertura de preformas y las superficies
que dependan del rechazo no se cierran antes de justificar ese dato.
