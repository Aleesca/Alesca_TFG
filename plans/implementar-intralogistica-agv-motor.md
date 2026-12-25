# Plan técnico para implementar intralogística AGV/AMR en el motor anual

Este plan desarrolla
[intenciones-intralogistica-agv-motor.md](intenciones-intralogistica-agv-motor.md)
a partir de los conceptos revisados en Fase 1 (Egbelu y Tanchoco, Johnson,
Le-Anh y De Koster, Schmaler et al., McHaney, Selmair et al., Colling et al.,
Dilefeld et al., VDI 2510 / 4451-7 / 3633) y del consenso del Council A sobre el
código real del repositorio.

## Diagnóstico previo verificado en el código

1. **Error de escala en recarga:** [motor.py:989](../src/simulador/motor.py)
   fija `umbral = medios * duracion * (1 - p) / p`, mientras
   [transporte.cpp:280](../src/simulador/nucleo/transporte.cpp) acumula trabajo
   de toda la flota y para un solo vehículo. Con `p = 0,10`, la fracción real es
   `1 / (9N + 1)`: `1,82 %` (`N = 6`, Al y célula) y `1,56 %` (`N = 7`, Fe).
2. **Contenido real de `retorno_s`:**
   [contrastar_manutencion_comercial_iu.py:340](../scripts/simulacion/contrastar_manutencion_comercial_iu.py)
   incluye en `retorno_s` la recogida, traslado y depósito de portapiezas y
   bastidores vacíos (`CIRCUITOS`, `PILA_VACIOS`). Sustituir `q.retorno` por una
   matriz OD borraría trabajo obligatorio; sumar ambos duplicaría recorridos.
3. **Holgura estrecha en Aluminio y misiones de frontera:** `TALLER_AL_HORIZ`
   (`6` activos) tiene `0,283` vehículos equivalentes de holgura (`~7,1 s/viaje`),
   y un cribado con posiciones reales satura Al bajo la regla actual de carga más
   antigua (`97,9 %` sin recarga bajo carga más cercana; cota inferior óptima
   `77,8 %`). Además faltan `L-01` (`0,296` veh.) y `L-03A` (`0,196` veh.) en
   la cadena anual, y [dimensionar_intralogistica.py:623](../scripts/simulacion/dimensionar_intralogistica.py)
   aún declara `Fe = 6` (`23` total) frente a `7` activos adoptados.
4. **Tráfico acotado:** `trafico-dinamico.json#/escenarios/alterno_vacios_completo`
   da retención media en origen de `2,01 s` (Al), `1,21 s` (Fe) y `0,95 s`
   (térmico), aunque P95 llega a `63–78 s` en `L-05` y `C-05`, y `TRUNK-CIG-M`
   carece hoy de tope de capacidad en [simular_trafico.py](../scripts/distribucion_planta/simular_trafico.py).

## Fase 1. Correcciones base de recarga, misiones de frontera y flota

1. Corregir el umbral agregado en [motor.py](../src/simulador/motor.py) (quitar
   el factor `medios` mientras se mantenga compatibilidad con el modo sin
   posiciones) y añadir test unitario en `tests/simulador/` que verifique que la
   fracción de tiempo en recarga converge a `p` con `N = 1, 6, 7`.
2. Reconciliar las misiones de frontera `L-01` y `L-03A` en la cadena anual (o
   documentar con precisión su separación en recepción si ya se contabilizan
   aparte) y corregir el conteo `Fe = 7` en
   [dimensionar_intralogistica.py](../scripts/simulacion/dimensionar_intralogistica.py).
3. Revisar el contraste dedicado frente a pool de
   [piloto_integrado.py](../scripts/simulacion/piloto_integrado.py) (l. 993) y
   `riesgo_18` una vez corregida la escala de recarga.

## Fase 2. Posición individual, vacío inter-origen y recarga por vehículo (Al y Fe)

### 2.1 Datos reutilizados del repositorio (sin inventar entradas)

Reutilizar `build_aisle_graph_and_distances()`, `marcha_agv_s()`, `CIRCUITOS` y
`PILA_VACIOS` de `U-45`, manteniendo un único criterio geométrico entre el grafo
comercial y el simulador de tráfico.

### 2.2 Cambios en Python

- [contrastar_manutencion_comercial_iu.py](../scripts/simulacion/contrastar_manutencion_comercial_iu.py):
  descomponer `retorno_s` de cada tramo Al y Fe en:
  1. tiempo obligatorio de devolución de portapiezas/vacíos y frecuencia de pila;
  2. nodo físico donde queda realmente libre el vehículo tras la última entrega o
     devolución obligatoria;
  3. retorno puro al origen, que se retira cuando hay matriz de aproximación.
- [planta.py](../src/simulador/planta.py): conservar `id_od` (l. 258), normalizar
  los sufijos `:entrada` / `:salida` y el desdoble `OP-60` / `OP-110`, y generar
  las matrices OD de tiempos en vacío `t_vacio(nodo_fin, nodo_origen)` solo para
  `Al` y `Fe` (`CUL01_CELDA` y `termico` quedan sin matriz).
- [motor.py](../src/simulador/motor.py): añadir en `Tramo` el nodo final real y
  la periodicidad de devolución de pila; aceptar en `Opciones` la matriz de
  aproximación por subflota, la política de despacho y el parámetro opcional de
  recarga individual escalonada (`600 s` cada `5.400 s` de trabajo). Subir
  `_VERSION_FORMATO` de forma coordinada con el plan de coherencia anual.

### 2.3 Cambios en C++ (`src/simulador/nucleo/`)

- [motor.hpp](../src/simulador/nucleo/motor.hpp) y
  [caso.cpp](../src/simulador/nucleo/caso.cpp):
  - añadir `struct Vehiculo { int nodo; double trabajo_recarga; bool ocupado; bool en_recarga; bool averiado; }`
    dentro de cada `Flota`, y `int vehiculo` en `Viaje`;
  - serializar la matriz OD de vacío y el tope de espera de despacho.
- [transporte.cpp](../src/simulador/nucleo/transporte.cpp):
  - en `despachar_cargas`: si la flota tiene matriz de vacío, emparejar carga y
    vehículo libre priorizando la aproximación más corta (vehículo/carga más
    cercana) con salvaguarda de antigüedad máxima para evitar inanición;
  - sumar `t_vacio(v.nodo, q.origen)` **antes** de `RECOGER` (sin reservar el
    origen antes de recoger, conservando reserva de destino y enfriamiento
    independiente);
  - al terminar la entrega y la devolución obligatoria que corresponda, actualizar
    `v.nodo = nodo_final` y evaluar recarga individual (`v.trabajo_recarga >= umbral`)
    con arranque inicial escalonado entre los `N` vehículos para evitar
    sincronización artificial;
  - cuando la flota no tiene matriz, conservar bit a bit la ruta actual.
- [calendario.cpp](../src/simulador/nucleo/calendario.cpp) y
  [medida.cpp](../src/simulador/nucleo/medida.cpp):
  - separar en `planta_vacia()` los vehículos en misión de los averiados (y
    controlar que una recarga no bloquee falsamente el cierre si no quedan piezas);
  - exponer métricas desglosadas por subflota: tiempo cargado, tiempo de
    devolución obligatoria, tiempo de aproximación vacía, tiempo en recarga,
    tiempo en avería y **máximo de recargas simultáneas** (para orientar el
    número de cargadores sin inventar curvas SoC).

## Fase 3. Tráfico desacoplado y sensibilidad de averías AGV

1. **Tráfico desacoplado ([simular_trafico.py](../scripts/distribucion_planta/simular_trafico.py)):**
   - añadir límite real de capacidad a `TRUNK-CIG-M` (máx. `2` en paralelo);
   - incorporar los recorridos reales de aproximación vacía extraídos de la Fase 2
     y exportar `retencion_en_origen` por flujo (no solo por subflota);
   - evaluar una sensibilidad anual inyectando exclusivamente la `retencion_en_origen`
     media por flujo (nunca la espera de vehículo ni el P95 constante). Solo si
     esta sensibilidad cambia una decisión de flota o plazo se valorará incorporar
     reservas atómicas de ventanas en conflictos críticos dentro de C++.
2. **Averías y reserva `N+1` (sensibilidad declarada):**
   - ensayar bajas explícitas de `24 h` por subflota (y cota `flota - 1` sin
     reserva) reutilizando el escenario ya documentado y respetando la regla de
     márgenes sin apilar (`intralogistica-automatizada.md`);
   - no extrapolar los `120 s` de activación de `ALM_5N` a las demás subflotas ni
     presentar `A_tec = 98 %` / `MTTR = 1.500 s` como dato de fabricante.

## Estrategia experimental y criterios de decisión

1. **Regresión bit a bit:** con matriz desactivada, las pruebas actuales de
   `tests/simulador/` y `tests/simulacion/` deben dar idéntico resultado.
2. **Verificación unitaria:** conservación de piezas/plazas, ausencia de doble
   cómputo con `CIRCUITOS`, fracción real de recarga (`10 %`), escalonamiento y
   cierre limpio de `planta_vacia()`.
3. **Cribado en semillas emparejadas (con visto bueno):** correr `s20263054` y
   un lote corto de semillas (`5–10`) comparando:
   - regla actual sin matriz vs posición + aproximación vacía + recarga `10 %`;
   - despacho *carga más cercana con tope de espera* vs zonificación `3+3`
     culata/tapa;
   - `Al = 6` activos frente a `Al = 7` activos (nota: usar la reserva física
     como 7.º activo elimina el `N+1`; mantenerlo exigiría `8` físicos y
     actualizar costes e implantación).
4. **Integración en campaña final:** fijada la decisión de flota y despacho con
   visto bueno del usuario, ejecutar la campaña final de `59` semillas junto con
   el Bloque 3.4 de
   [corregir-coherencia-simulacion-anual.md](corregir-coherencia-simulacion-anual.md).
5. **Límites que se declaran fuera del alcance:** cantones dinámicos en pasillos
   (si tráfico desacoplado no cambia decisiones), curvas SoC electroquímicas,
   colas de cargadores, MAPF 3D y tasas empíricas de averías de fabricante.
