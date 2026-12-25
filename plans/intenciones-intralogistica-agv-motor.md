# Intenciones para modelar la intralogística AGV/AMR en el motor anual

Hoy el motor DES anual ([transporte.cpp](../src/simulador/nucleo/transporte.cpp))
trata cada subflota como un contador de medios sin posición individual, cobra el
retorno al propio origen sin desplazamiento en vacío entre orígenes distintos,
arrastra un error de escala en el proxy de recarga y deja fuera el tráfico de
pasillos y las averías de vehículos. Tras el análisis del council, quiero
quedarme con la solución técnicamente más correcta y proporcionada para este TFG,
sin inflar el modelo hacia simulación 3D ni introducir parámetros inventados.

La especificación técnica de cambios, datos reutilizados y pruebas está en
[implementar-intralogistica-agv-motor.md](implementar-intralogistica-agv-motor.md).

## Base y límites

- Se parte del layout `U-45` comercial y de la flota definida en
  [intralogística automatizada](../docs/intralogistica-automatizada.md),
  reutilizando las distancias del grafo ortogonal y las curvas cinemáticas ya
  existentes en el repositorio sin inventar geometrías ni tasas de fabricante.
- No se modela cinemática 3D, planificación multi-agente en rejilla (MAPF),
  curvas electroquímicas SoC ni gestión de cargadores sin datos de consumo y
  ubicación.
- No se introducen cantones `claim/release` dentro del motor C++ anual salvo que
  el contraste desacoplado de tráfico demuestre que cambian alguna decisión de
  flota o plazo.
- Ninguna campaña de `59` semillas se lanza sin mi visto bueno previo.

## Qué quiero conseguir

### 1. Corregir las inconsistencias actuales de flota y recarga

1. Corregir el error de escala del proxy de recarga en `motor.py` /
   `transporte.cpp`, donde el `10 %` nominal solo producía `~1,6–1,8 %` de
   recarga efectiva en las subflotas de varios vehículos.
2. Reconciliar las misiones de frontera que hoy faltan en la cadena anual (`L-01`
   y `L-03A`) y la cifra de activos de hierro en `dimensionar_intralogistica.py`
   (`7` activos adoptados frente a `6` heredados).

### 2. Incorporar posición individual, vacío inter-origen y recarga por vehículo en Al y Fe

1. Separar en los tramos de `TALLER_AL_HORIZ` y `TALLER_FE_HORIZ` la devolución
   obligatoria de portapiezas/bastidores vacíos (trabajo logístico real que debe
   conservarse) del regreso puro al origen, para no eliminar trabajo ni contarlo
   dos veces.
2. Dotar a cada vehículo de Al y Fe de posición individual (`nodo_actual`) y
   aproximación en vacío entre orígenes distintos usando la matriz de tiempos
   del propio grafo de `U-45`, con una regla de despacho defendible (vehículo o
   carga más cercana con tope de espera, contrastada frente a zonificación
   culata/tapa).
3. Pasar a recarga individual por vehículo (`600 s` cada `5.400 s` de trabajo,
   con arranque escalonado) y medir el máximo de recargas simultáneas como dato
   de diseño para cargadores, sin romper la comprobación de vaciado de planta.
4. Mantener `CUL01_CELDA` (fuera del grafo de nave, con sus enlaces locales ya
   calibrados) y `TERMICO_OP80` (un único vehículo de baja ocupación) sin matriz
   de nave.
5. Comprobar en semillas emparejadas si `TALLER_AL_HORIZ` sostiene el plazo y
   los buffers con `6` activos o si, con el vacío real y la recarga corregida,
   hace falta pasar a `7` activos (y actualizar la reserva `N+1` y costes si
   cambia el parque).

### 3. Mantener el tráfico desacoplado y las averías AGV como sensibilidad

1. Reejecutar el simulador de tráfico desacoplado
   ([simular_trafico.py](../scripts/distribucion_planta/simular_trafico.py))
   incorporando los nuevos recorridos en vacío y fijando un límite real de
   capacidad en `TRUNK-CIG-M` (hoy ilimitado), exportando retenciones en origen
   por flujo para evaluarlas como sensibilidad en el año simulado.
2. Evaluar las averías de AGV y la activación de la reserva física `N+1` como
   sensibilidad declarada (baja explícita de `24 h` con y sin reserva), sin
   presentar tasas de literatura como fiabilidad real de fabricante ni apilar
   márgenes dos veces.

## Cierre

Una vez verificada la decisión de flota (`6` frente a `7` activos en Aluminio) y
actualizados [intralogística automatizada](../docs/intralogistica-automatizada.md),
[criterio de modelado](../docs/criterio-modelado-evaluacion.md) y los costes si
cambia el parque, los resultados se integrarán en la campaña final coordinada
con [intenciones-coherencia-simulacion-anual.md](intenciones-coherencia-simulacion-anual.md)
y este archivo se retirará.
