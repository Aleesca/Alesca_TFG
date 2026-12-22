# Intenciones para resolver las limitaciones abiertas de U-45

Tras incorporar las conclusiones de los 29 años de sensibilidad
(`fase2-huecos-u45.json` y `averias-preagosto-u45.json`) y el contraste con la
práctica industrial en los documentos dueños, quedan limitaciones concretas que
aún no están resueltas en costes, en simulación o en condiciones operativas. Este
archivo las reúne en un único sitio para decidir qué se resuelve antes de pasar
a la memoria y qué queda como condición de compra o implantación.

## Base y límites

- Se parte del estado vigente en [criterio de modelado](../docs/criterio-modelado-evaluacion.md),
  [distribución en planta](../docs/distribucion-planta.md),
  [plantilla](../docs/dimensionado-plantilla.md),
  [emplazamiento](../docs/definicion-emplazamiento.md),
  [diseño de fabricación](../docs/diseno-fabricacion-estudio.md) y
  [costes](../docs/costes-fabricacion.md).
- No se edita `TFG_Memoria/` ni se sobrescriben registros congelados.
- Ninguna simulación anual nueva se lanza sin visto bueno previo sobre su lista
  cerrada de casos.
- Donde no haya tarifa de proveedor o validación física, se cierra el requisito
  técnico o la cota admisible sin inventar precios ni datos.

## Fase 1. Cierres de diseño y costes

### 1.1 Incorporar `OP-20-RES` a la base de costes y confirmar su efecto

`OP-20-RES` ya está adoptado porque `12,10 h` de margen en `24 h` pre-agosto
(`averias-preagosto-u45.json`) no cubren la cota de las 53 paradas semanales
(`20,9 h`), pero [costes](../docs/costes-fabricacion.md) y
[diseño de fabricación](../docs/diseno-fabricacion-estudio.md) siguen
excluyéndolo de la inversión base (`104.995,00 €` / `12.599,40 €/año`, más
`27.959,76–28.880,15 €` / `3.355,17–3.465,62 €/año` en complementos).

Quiero:

1. Decidir si `OP-20-RES` entra en la base de inversión con o sin el paquete de
   complementos (`SRP-2`, luneta hidráulica y extractor).
2. Actualizar el cálculo de costes consolidados y los documentos dueños para
   eliminar la discrepancia entre decisión técnica y base económica.
3. Con visto bueno, simular **1 año** de confirmación con `OP-20-RES` activo en
   avería larga (`48 h` / pre-agosto) para cerrar la evidencia numérica.

### 1.2 Acotar la contingencia de `TAP-03` (repuestos propios y lavado alternativo)

En `TAP-03`, los `15,85 h` pre-agosto cubren la cota semanal (`4,6 h`) siempre
que la reparación no supere `24 h`, pero los fabricantes no firman SLA de
resolución `<= 24 h`. La solución adoptada exige repuestos críticos en planta y
un lavado alternativo si una avería excede `24 h`, ambos aún sin definir ni
valorar.

Quiero:

1. Fijar la lista mínima de repuestos críticos en planta (bomba, resistencias
   calefactoras, válvulas, sensores/PLC) coherente con la arquitectura de
   `TAP-03`.
2. Definir y acotar la contingencia de lavado alternativo (lavado externo o
   equipo auxiliar) como requisito de implantación y, si hay referencia de
   mercado verificable, estimar su orden de coste sin inventar tarifas.

## Fase 2. Comprobaciones de simulación pendientes (requieren visto bueno)

### 2.1 Revisar la cola de `TAP` y la autonomía real en los 12 años de reposición

Los 12 años guardados en `reposicion-cobertura-continua-u45.json` midieron solo
el tramo `TAP/1/1` sin `centro_tapa`, y el nuevo balance por consumo real
(`reposicion-consumo-real-u45.json`) reutiliza esas trayectorias (cuyo pico de
cigüeñal era `28 bast.`, frente a `94 bast.` en `referencia_s20263041`).

Al contar la cola (`contar_cola=True`), la autonomía sin parar líneas baja de
`26` a **`23 h`** con camiones retenidos y de `24` a **`18 h`** con entregas
canceladas, y en dos cortes de `48 h` el margen queda prácticamente sin holgura.

Quiero:

1. Decidir si se acepta la autonomía reducida (`23 h` / `18 h`) como requisito
   contractual al proveedor de preformas o si hay que revisar el nivel de
   reposición en `ALM-ENT`.
2. Decidir si se relanzan los **12 años** de reposición (~24 min) con
   [comprobar_reposicion_u45.py](../scripts/simulacion/comprobar_reposicion_u45.py)
   ya corregido (`centro_tapa` + consumo real) —o una selección acotada sobre
   las semillas críticas— para verificar la ocupación conjunta real y la
   autonomía con las colas mayores observadas en Fase 2.

### 2.2 Validar o cerrar la asignación fija en `OP-30/40/50` y `OP-100`

En `recorridos_planta`, el margen cae a `12,94 h` en `s20263021` por el tiempo
de desplazamiento de los 2 operarios de `OP-30/50/100` (`15 → 26 %` del turno).
Fijar 1 persona en `OP-30/40/50` y 1 en `OP-100` (con respaldo mutuo) redujo el
bloqueo de `OP-20` un `23–26 %` en ventana corta (`700 h`), pero no está
implementado en el motor ni probado en año completo.

Quiero:

1. Decidir si basta dejarlo como consigna operativa condicionada (en
   [dimensionado-plantilla.md](../docs/dimensionado-plantilla.md)) o si conviene
   añadir la asignación fija al motor y simular los **3 años** de
   `recorridos_planta` para cuantificar la recuperación anual de margen.

## Fase 3. Condiciones operativas de almacenes y trazabilidad documental

### 3.1 Cierre de agosto en `ALM-PT` bajo calendario del cliente

Con el calendario de Valladolid, `214 bast./familia` cubren los 29 años
simulados y `325 bast./familia` cubren también una avería temprana de `24 h`,
**solo si el cliente no recoge del 1 al 21 de agosto**. Si el cliente exige
entregas durante el cierre (como recogen ZF y Autoneum), los `1.406 bast.` de
acopio previo más `214` de protección llenan casi por completo los `1.620`
huecos/familia de `ALM-PT`, y `325` ya no caben.

Quiero:

1. Definir el escenario único de agosto para la planta: pactar parada conjunta de
   expediciones en agosto o prever almacén externo (3PL) durante el cierre si el
   cliente mantiene recogidas.
2. Comprobar que [emplazamiento](../docs/definicion-emplazamiento.md) y
   [criterio de modelado](../docs/criterio-modelado-evaluacion.md) reflejan sin
   ambigüedad esa condición.

### 3.2 Campa de remolques y almacén externo ante *frozen horizon* en `ALM-ENT`

Si una avería de `24–48 h` ocurre con envíos ya firmes o en tránsito (`2–10 días`
en manuales OEM/Tier-1), el exceso estimado es de `~3` remolques (`24 h`) a
`~7` remolques (`48 h`), mientras el patio tiene `2` plazas de espera de pesados
(`4` en la variante recomendada).

Quiero:

1. Reevaluar la necesidad de pulmón externo una vez incorporado `OP-20-RES`
   (que elimina la parada larga de `48 h` en cigüeñal): comprobar si las `4`
   plazas de pesados de la variante recomendada bastan para absorber `~3`
   remolques en una contingencia de `24 h` (p. ej. `TAP-03`), o si sigue siendo
   necesario prever almacén externo.

### 3.3 Verificación de fuentes de Lean/Standardized Work

Las páginas de `lean.org` citadas en [dimensionado-plantilla.md](../docs/dimensionado-plantilla.md)
devolvieron error `403` al comprobarlas automáticamente.

Quiero:

1. Sustituirlas o respaldarlas con bibliografía primaria accesible y verificada
   antes de trasladar las citas a `TFG_Memoria/`.

## Fuera de alcance

Repetir la campaña de 59 o 299 años, rediseñar el layout de las 79 máquinas,
solicitar ofertas reales a proveedores, realizar validaciones físicas en planta
y redactar capítulos en `TFG_Memoria/`.

## Cierre

Cada decisión cerrada se incorporará a su documento dueño y al almacén SQLite
cuando lleve cálculo asociado. Este archivo se retirará al quedar resueltas o
aceptadas expresamente todas las limitaciones anteriores.
