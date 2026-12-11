# Intenciones para estimar el coste eléctrico de planta

Quiero cuantificar el **Bloque 3 — Energía** del estudio de
[costes de fabricación](../docs/costes-fabricacion.md) para el escenario
vigente `V300000`, sin editar `TFG_Memoria/`.

Quiero partir, sin reabrirlos, del escenario `V300000`, de la implantación
`U-45` en `I-12` y de los censos de potencias y estados ya publicados en los
bloques 4.2a, 4.3 y 4.2b. La búsqueda de fuentes públicas con Codex
`gpt-6-luna` (`medium`) y Exa queda autorizada para la tarifa industrial
española vigente, sin solicitudes de presupuesto externas.

Este encargo cubre solo lo siguiente:

- **Coste eléctrico anual de planta**, en `€/año`, como bloque de recurso
  propio y contabilizado una sola vez, sobre esos censos y sobre los servicios
  generales eléctricos de `U-45` y `SUP-08`.
- **Cobertura por grupo:** CNC, maquinaria especial y auxiliares, recarga de
  manutención y servicios de nave. Cada carga sin potencia utilizable para la
  suma queda nombrada con su efecto sobre la cobertura.
- **Tarifa** industrial española vigente, registrada como referencia pública
  directa: emisor, localizador, vigencia, fecha de consulta, valor, unidad y
  condiciones.
- **Cada carga que entra en el total** tiene factor de carga, factor de
  simultaneidad, cos φ, horas activas al año, `kWh/año` y `€/kWh` en uno de
  los tres niveles de trazabilidad, con su límite de validez.
- **Consumo** en `kWh/año` por grupo de cargas y como total del alcance
  cuantificado, con la incertidumbre declarada.
- **Potencia de acometida, potencia de componentes y demanda** permanecen
  diferenciadas. La acometida del resultado es la ya identificada en el censo
  de 4.2a. La calefacción, los husillos, la cortadora, los componentes
  desglosados y la hipótesis de punto de la manutención conservan el límite
  con el que se publicaron.
- El `€/año` es el de esa tarifa sobre el consumo cuantificado.

Quedan para sus bloques el Nivel 3 de preformas, los precios de las clases que
4.2b dejó fuera del CAPEX, los complementos de inversión del 4.2a, el Bloque
4.4, el reparto por uso, la subactividad y el cierre del coste de fabricación.
Al cerrar el entregable, retirar este archivo de `plans/`.
