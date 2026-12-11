# Intenciones para estimar el coste de la maquinaria especial y auxiliares

Quiero cuantificar el **Bloque 4.2b — Maquinaria especial y auxiliares** del
estudio de [costes de fabricación](../docs/costes-fabricacion.md) para el
escenario vigente `V300000`, sin editar `TFG_Memoria/`.

Quiero partir, sin reabrirlos, del escenario `V300000`, de la implantación
`U-45` en `I-12`, de las cantidades del
[inventario de equipos comerciales](../docs/inventario-equipos-comerciales.md)
y de la base ya cerrada del Bloque 4.2a y del cierre parcial del Bloque 4.3.
La búsqueda de fuentes públicas con Codex `gpt-6-luna` (`medium`) y Exa queda
autorizada para sostener comparables de Nivel 2/3, sin solicitudes de
presupuesto externas.

Este encargo cubre solo lo siguiente:

- **Parque de `28` máquinas** que la base del 4.2a no valora: `4` lavadoras
  `CUL-03`, `1` lavadora `TAP-03`, `4` turn-mill `OP-30–50`, `3` taladros de
  aceite `OP-60/110`, `2` inducciones `OP-70`, `3` hornos `OP-80`, `4`
  rectificadoras `OP-90`, `2` acabados `OP-100`, `3` lavadoras de galerías
  `OP-120` y `2` equilibradoras `OP-130`. `OP-95` entra solo como sensibilidad
  condicional por `PC-CIG-6`, fuera de la base.
- **Utillajes de proceso y auxiliares** que el corte con el 4.2a deja aquí:
  utillajes de proceso, metrología `SUP-03` (por dimensionar), equipamiento de
  `SUP-04` y filtración `SUP-05-06` (reserva conceptual). El personal de
  `SUP-04` permanece en el Bloque 2. Donde la cantidad no está cerrada, el
  supuesto queda explícito y el diseño técnico no se reabre.
- **Trazabilidad de cada comparable:** fuente, valor original, criterio,
  diferencias, ajustes reproducibles, intervalo y límites de validez.
- **Anualización:** CAPEX con el coeficiente de la tabla LIS que corresponda a
  cada activo, y sensibilidades coherentes con el 4.2a. El desglose por familia
  se hace donde la máquina es de una sola familia; lo compartido permanece en
  bolsa de planta.
- **Censo de potencias** de ese parque (`kW` y el estado que publique la ficha)
  como entrada del Bloque 3, con los parámetros propios de Energía en `null`.

Quedan para sus bloques las preformas, los opcionales del 4.2a, la factura
eléctrica, el mantenimiento y los consumibles del 4.4, el reparto por uso, los
muelles y la manutención AGV. Al cerrar el entregable, retirar este archivo de
`plans/`.
