# Encaje geométrico preliminar en Magaz

La intención y sus límites vigentes están en las
[intenciones](../docs/intenciones-encaje-magaz.md); el informe de resultados,
fuentes y método es el documento dueño del análisis:
[`docs/encaje-magaz.md`](../docs/encaje-magaz.md).

## Contrato

`scripts/calcular_encaje_magaz.py` consume
`data/emplazamiento/encaje-magaz.json` y genera JSON, SVG, PDF y PNG en
`results/emplazamiento/encaje-magaz.*`. Debe comprobar la identificación,
proyección y continuidad de los tres GML; distinguir sus áreas declaradas del
área cartográfica; aplicar como hipótesis 10 m a frentes viarios, incluido el
testero, y 5 m al lindero occidental; y registrar los límites de fuente y
condiciones aún no ratificadas.

La salida debe permitir revisar una cota superior de rectángulo en cualquier
orientación, la contención y separación geométrica de nave y reservas, las
distancias a linderos, el balance de superficies sin duplicados y las huellas
de los insumos. Una cota inferior al mínimo de nave descarta únicamente un
rectángulo único bajo esas hipótesis; no descarta una huella adaptada ni
selecciona la variante representada.

Las comprobaciones y los archivos no deben presentarse como validación de
agrupación legal, derechos de edificación, maniobras de vehículos pesados,
distribución útil, aparcamiento normativo o cumplimiento integral. La lista
actualizada de pendientes está en el informe.
