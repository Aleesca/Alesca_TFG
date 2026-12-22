# Intenciones para cerrar el circuito de vacíos de preforma y muelles en U-45

Tras trasladar los `603` bastidores vacíos de terminado a `ALM-PT`, adoptar el reparto
asimétrico `180/188/130` de preformas adicionales en `ALM-ENT` (`632.846,16 €` de
existencias) y acordar por consenso sacar los `~75.867` bastidores vacíos/año de
preforma de `ALM-ENT 5N` hacia un carril de retorno en suelo en `OP-IN` con `1+3`
retráctiles, faltan las comprobaciones digitales que confirmen si bastan `2`
conductores residuales o hace falta el `3.º`, si el carril encaja en `OP-IN` y cómo
responde `1+3` ante doble avería y cortes.

## Base y límites

- Se mantienen sin reabrir: el reparto `4+3` en cigüeñal (`80` directos/turno, cierre
  P08 de `121.041.576,14 €/año` y `526` personas propias), el traslado de `603` vacíos
  de terminado a `ALM-PT` (condicionado a la parada conjunta de agosto), la reserva
  adicional `180/188/130` en `ALM-ENT` (`1.237/1.276` huecos con envíos firmes) y el
  descarte de `2+3` retráctiles en `5N`.
- No se edita `TFG_Memoria/`.
- No se lanzan nuevos años completos del DES de producción sin aprobación expresa; las
  comprobaciones de este plan se limitan al DES de muelles, conductores residuales,
  colas de almacén (`720 h`), tráfico AGV y replanteo geométrico.
- Los bastidores de preforma siguen sin diseño ni placa de apilado certificados: todo
  apilado en suelo queda condicionado a la placa del fabricante (`1` altura hasta
  certificar, `≤ 3` alturas según NTP 1112) y se prohíbe mover pilas de `3–5`
  bastidores como bloque con horquilla salvo diseño y útil certificados (HSE HSG246).

## 1. Muelles y conductores residuales (`2` frente a `3`)

En `S4_estres_combinado`, los `2` conductores residuales trabajan hoy al `72,54 %`
(`auxiliar_p95 = 42,97 min`), pero el DES de muelles ([`dimensionar_muelles_des_u45.py`](../scripts/simulacion/dimensionar_muelles_des_u45.py))
no acredita el intercambio completo `1:1` de vacíos de preforma en `IN` ni la descarga de
vacíos de cliente trasladados a `OUT`.

Quiero:

1. Reasignar `S-02` (vacíos de cliente) del flujo `IN` al flujo `OUT` / `ALM-PT` y
   añadir al atraque `IN` el tiempo real de carga `1:1` de vacíos de preforma e
   inspección (incluyendo la sensibilidad de `26` bastidores en recuperación).
2. Re-simular el DES de muelles y [`contrastar_conductores_residuales.py`](../scripts/plantilla/contrastar_conductores_residuales.py)
   en `S1`–`S4` con `2` y `3` conductores residuales.
3. Aplicar el criterio vigente sin ambigüedad:
   - Si en `S4` con `2` conductores la utilización supera el **`80 %`** (o si aparecen
     desvíos/colas inaceptables en muelles), **activar el 3.º conductor residual**
     (`+20.400 €` contrapesada y `+117.322,80 €/año` en nómina con absentismo) y
     actualizar P08 y los documentos dueños.
   - Si se mantiene `<= 80 %` sin desvíos, conservar `2` conductores y dejar el 3.º
     como sensibilidad ligada a exigir `auxiliar_p95 < 10 min`.

## 2. Encaje del carril de retorno en `OP-IN` y retorno AGV

`OP-IN` dispone de `42,0 × 12,0 m = 504 m²`, pero `balance_detallado_acopios_verificado`
está en `false` y el retorno cargado de vacíos de preforma por AGV (`L-04/05/06`) hacia
la cabecera Este de `OP-IN` (`TRUNK-MID1`, brecha `0,40 m`) solo está acotado
analíticamente.

Quiero:

1. Comprobar el replanteo geométrico dentro de `OP-IN` (`504 m²`) con `81` posiciones
   nominales (`102` con retraso de `90 min`) a `1` altura —y como sensibilidad a `2–3`
   alturas si se certifica apilado—, junto a los dos frentes de descarga de `26`
   llenos, pasillos de contrapesada, puesto de inspección/dañados y segregación
   peatonal.
2. Verificar en [`dimensionar_intralogistica_u45.py`](../scripts/simulacion/dimensionar_intralogistica_u45.py)
   y [`simular_trafico_u45.py`](../scripts/distribucion_planta/simular_trafico_u45.py)
   el retorno de vacíos de preforma por AGV desde `CUL-01`, `TAP-01` y `WIP-CIG-1` a la
   cabecera Este de `OP-IN`, comprobando que sigue bastando la flota actual (`3` Al +
   `4` Fe) sin congestión en `TRUNK-MID1` ni uso del paso de carretilla de `2,0 m`.
3. Si el carril de `1` altura no cabe en `OP-IN`, cuantificar qué parte pasa al
   polígono `2` (`~380 m²` libres al norte de `ALM-ENT`) y su impacto en recorridos.

## 3. Salvaguardas operativas de `1+3` retráctiles

Con `1+3`, `ALM-ENT` queda con una sola retráctil (espera máxima `2,8–3,1 h` en
coincidencia de averías) y un corte de `48 h` acumula `~654` vacíos sin recogida.

Quiero:

1. Modelar en [`colas_almacen_u45.py`](../scripts/plantilla/colas_almacen_u45.py) la
   **regla de respaldo cruzado `ALM-PT → ALM-ENT`** (`120 s` de traslado) únicamente
   cuando coinciden avería en `ALM-ENT` y reserva ocupada en `ALM-PT`, y comprobar
   cuánto baja la espera máxima en `ALM-ENT` (objetivo: evitar paradas de suministro a
   líneas sin superar el `85 %` en `ALM-PT`).
2. Verificar el **desbordamiento en cortes de `24–48 h`** hacia el polígono `2` y los
   huecos `5N` liberados por el consumo de `ALM-ENT`, comprobando la carga de la
   retráctil de `ALM-ENT` durante la recuperación posterior al corte.

## Limitaciones que se mantienen declaradas

- Diseño, tara real y placa de apilado del bastidor de preforma (pendiente de
  fabricante).
- Efecto de los nuevos niveles `180/188/130` en un año completo del DES de producción
  (solo se evaluará si se aprueban años simulados adicionales).
- Coste de señalización, defensas y acondicionamiento físico de la cabecera Este de
  `OP-IN` y de los bastidores metálicos adicionales (sin tarifa pública comparable).

## Orden y retirada

1. Bloque 1 (muelles y conductores residuales) y actualización de P08 si se activa el
   3.º conductor, en su commit.
2. Bloque 2 (replanteo `OP-IN` y tráfico AGV), en su commit.
3. Bloque 3 (respaldo cruzado y desbordamiento `1+3`), en su commit.
4. Retirar este archivo cuando los resultados estén integrados en sus documentos dueños
   ([`distribucion-planta.md`](../docs/distribucion-planta.md),
   [`servicio-manutencion.md`](../docs/servicio-manutencion.md),
   [`intralogistica-automatizada.md`](../docs/intralogistica-automatizada.md) y
   [`costes-fabricacion.md`](../docs/costes-fabricacion.md)).
