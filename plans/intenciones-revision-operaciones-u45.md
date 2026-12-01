# Intenciones de revisión de producción y operaciones de U-45-COM

Quiero incorporar a la rama `feat/production-operations-u45` las correcciones
detectadas en la revisión de la PR #7 antes de sacarla de borrador, y dejar
acotada la campaña siguiente para acreditar la capacidad física de `U-45-COM`.
Mantengo el trabajo en español operativo y sin redactar memoria en `TFG_Memoria/`.

## 1. Correcciones previas para sacar la PR #7 de borrador

Quiero corregir las afirmaciones y trazados que hoy inducen a error:

- Retirar la conclusión de que el cigüeñal limita el escenario `A996_base` y
  retirar la extrapolación que convierte `53,757 pz/h` y `259,4 pz` en
  `302.929` brutas y `532` pendientes. Separar el caudal de régimen (en ventana
  conmensurable o segundo ciclo, acompañado de la pendiente OLS del WIP) de la
  pérdida de transición, y dejar explícito que `--lavado base` y
  `--lavado dedicado` no comparten números aleatorios por familia.
  [Averías con lavado dedicado](../docs/criterio-modelado-evaluacion.md#averías-con-lavado-dedicado)
- Corregir la referencia del cruce `CR-U-COM-04` para que siga la ruta real
  `OP-100 → OP-110 → WIP-CIG-3 → OP-120` en la documentación y en el cálculo
  del encaje comercial.
  [Operación de los cruces](../docs/distribucion-planta.md#operación-de-los-cruces-en-u-45-com) ·
  [Cálculo de encaje](../scripts/calcular_encaje_comercial.py)
- Explicitar que el dimensionado vigente de `ALM-PT` (`1.607` bastidores por
  familia) y la caja de `44.151,20 m²` responden a la sensibilidad de
  expedición continua en agosto como reserva robusta, mientras la regla
  adoptada para el estudio es suspender recepción y expedición.
  [Almacenamiento y cierre de agosto](../docs/definicion-emplazamiento.md#almacenamiento)

## 2. Ajuste de métricas y coherencia en la misma PR

Quiero afinar el piloto y cerrar los desajustes menores dentro de esta misma
entrega:

- En el cálculo de rearranque de [piloto_integrado_u45.py](../scripts/piloto_integrado_u45.py),
  usar `vaciado_desde_corte_h` por familia en lugar del vaciado global de
  planta, aplicar una sola regla entera coherente (`round` o `floor`) entre
  texto y tabla, separar el rendimiento puntual `η` de la cota `1 − p_U` que
  sustenta `303.461`, y dejar constancia de las `304` muestras destructivas
  anuales de metalografía de cigüeñal.
  [Vaciado y rearranque](../docs/criterio-modelado-evaluacion.md#vaciado-y-rearranque-con-lavado-dedicado)
- Retirar los tiempos de `132–133 h` de `_absorcion_banda` y sustituirlos por
  una medición de recuperación sobre la salida de proceso (antes de la
  retención de `SUP-03`) y sobre la salida liberada en cortes alineados al lote
  de liberación (`20` piezas en culata y cigüeñal, `4` en tapa), exigiendo
  permanencia sostenida más el saldo final al corte de llegadas.
  [Recuperación de paradas aisladas](../docs/criterio-modelado-evaluacion.md#recuperación-de-paradas-aisladas)
- Alinear el bloque `estabilidad` del ensayo nominal de `18.000` piezas con el
  segundo ciclo documentado (`184 / 256 / 328 h`), recoger la correspondencia
  entre los recintos de fin de ruta (`Q-CUL`, `Q-TAP`, `Q-CIG-FIN`) y los
  códigos de las rutas (`Q-TAP-1..3`, `Q3`, `REJ`), aclarar la hipótesis de
  lote único de `OP-120` en `SUP-03` frente a las tres unidades del DES, y
  anotar en la tabla de plantilla que la fila heredada del ensayo corto de
  turno no corresponde al piloto integrado `38+2`.
  [Retención de auditorías](../docs/distribucion-planta.md#retención-de-auditorías) ·
  [Calidad y retornos](../docs/rutas-fabricacion.md#esperas-calidad-y-retornos-comunes) ·
  [Dotación de turno](../docs/dimensionado-plantilla.md#cobertura-real-por-turno-sobre-u-45-comercial)

## 3. Campaña siguiente para acreditar físicamente U-45-COM

Una vez cerrados los dos bloques anteriores, quiero abordar la acreditación
física de capacidad y cobertura en una campaña específica (en la misma rama si
sigue abierta o en una PR posterior):

- Separar los flujos aleatorios por familia y recurso en el piloto para
  conservar números aleatorios comunes (CRN), acotar físicamente en el modelo
  las colas hoy abiertas (`CUL-03`, `TAP-02` y `OP-60/110`) con bloqueo
  propagado, y resolver el encaje geométrico de `Q-CIG-FIN` (`4 × 4 m`).
  [Plazas de espera](../docs/distribucion-planta.md#plazas-de-espera-con-lavado-dedicado)
- Eliminar el bloqueo de cabeza de cola en `_despachar_personal` antes de las
  pausas, revisar la distancia media de mantenimiento ponderando por las `79`
  máquinas (`115,48 m` frente a `118,94 m`) y contrastar en `A980_ZF` el
  preventivo y las especialidades dentro de la misma cola.
  [Cobertura de mantenimiento](../docs/dimensionado-plantilla.md#cobertura-de-mantenimiento-por-turno) ·
  [Cobertura de turno](../scripts/simular_cobertura_turno_u45.py)
