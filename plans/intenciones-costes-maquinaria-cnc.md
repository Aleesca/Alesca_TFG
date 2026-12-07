# Intenciones para estimar el coste de la maquinaria CNC general

Quiero cuantificar el **Bloque 4.2a — Maquinaria CNC general** del estudio de
[costes de fabricación](../docs/costes-fabricacion.md) para el escenario vigente
`V300000`, trabajando en la rama `costes/maquinaria-cnc` para abrir su PR contra
`main` cuando esté completo y verificado, sin editar `TFG_Memoria/`.

Quiero partir sin reabrirlos de los requisitos y cantidades vigentes en
[distribución en planta](../docs/distribucion-planta.md),
[rutas de fabricación](../docs/rutas-fabricacion.md) e
[inventario de equipos comerciales](../docs/inventario-equipos-comerciales.md),
respetando las reglas del marco de costes. La búsqueda de fuentes públicas con
Codex `gpt-6-luna` (`medium`) y Exa queda ya autorizada para el hilo de
ejecución.

Decisiones específicas para este entregable:

- **Retirada previa de `Haas VF-4SS`:** queda fuera de la base, del inventario y
  de las sensibilidades por incumplir la envolvente vigente (`Y`/`Z`). Antes de
  valorar, seleccionar el nuevo comparador compatible en EUR (comprobando su
  encaje en `U-45`) y sustituir/eliminar `VF-4SS` en
  [inventario de equipos comerciales](../docs/inventario-equipos-comerciales.md),
  [distribución en planta](../docs/distribucion-planta.md),
  [rutas de fabricación](../docs/rutas-fabricacion.md) y la nota de
  [`calcular_encaje_espacial_iu.py`](../scripts/distribucion_planta/calcular_encaje_espacial_iu.py).
- **Configuración y regla de talla de las `51` máquinas:** `13` VMC de 3 ejes
  (`8 CUL-BRUTO` + `5 TAP-01`, sin exigir `18.000 rpm`), `37` VMC `3+1`
  (`19 CUL-A` + `18 CUL-CIERRES` con eje A, puente y contrapunto; sin 5.º eje) y
  `1` torno de bancada larga `OP-20-1` con contrapunto/luneta. Sin preseleccionar
  marca, tomar el menor escalón EUR que cubra `CUL-01`: si además cubre `Y ≥ 700
  mm`, usar plataforma única para los `50` VMC; si no, dos tallas (`45` + `5`)
  sin sobredimensionar `CUL-01`.
- **Frontera CAPEX y dueños únicos:** solo equipos **nuevos** con opciones OEM
  obligatorias, descuento por flota `0 %` en base y sin porcentajes inventados.
  Entrega, descarga, instalación y puesta en marcha van en partida separada de
  `4.2a` (`RFQ` si falta tarifa publicada). `WIPS` fuera de base salvo serie
  indivisible; `TSC` en `18 CUL-CIERRES` solo si la ruta de `CUL-01.5G` lo exige
  expresamente (si no, sensibilidad con tarifa publicada). Dueños fuera de
  `4.2a`: portaherramientas iniciales reutilizables en **Bloque `4.4`**;
  utillajes dedicados y pórtico de `OP-20` en **`4.2b` / `RFQ`**; `SUP-05-06` en
  **`4.2b`**.
- **Valoración, anualización y sensibilidades:** prioridad a tarifas EUR
  (catálogos UE y PCSP/TED; USD solo como contraste al cambio BCE indicando
  exclusiones); si falta tarifa de una opción obligatoria, publicar piso
  valorado + línea `RFQ`. Amortización lineal base en coeficiente máximo LIS
  (`Maquinaria` verificado en BOE). Sensibilidades: período máximo LIS
  (`18 años`), multi-turno `RD 634/2015 art. 4.2` como escenario único sobre el
  calendario vigente de tres turnos previa verificación literal en BOE,
  `OP-20-RES`, contraste de talla / 4.º eje en `CUL-BRUTO`, y —solo si existe
  tarifa o evidencia pública— `TSC` y descuento por flota.
- **Salida por familia y censo eléctrico (`Bloque 3`):** imputación directa por
  familia (`CAPEX`, `€/año` y `€/pieza buena` sobre `300.000`, advirtiendo
  alcance parcial en cigüeñal) y total `4.2a`, sin cociente sobre `900.000`. En
  el censo en SQLite, separar potencia de husillo y de acometida (`kW`/`kVA`)
  con periféricos incluidos, capturar aire comprimido solo si figura en la misma
  guía OEM, registrar `OP-20-RES` con `unidades_base: 0` (no sumable) y dejar en
  `null` los parámetros propios de Energía. Seguir el patrón reproducible
  vigente y retirar este archivo de `plans/` al cerrar el entregable.
