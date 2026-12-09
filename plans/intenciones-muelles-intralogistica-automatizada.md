# Cierre pendiente: AutoTURN y revisión final de muelles e intralogística en `U-45`

## Estado ya cerrado y verificado (no reabrir)

Quedan completados y comprometidos en la rama `costes/muelles-intralogistica-agv` los bloques de cálculo, documentación operativa, pruebas y almacén SQLite (`faa451a`, `0b9addd`, `63c740a`, `477` pruebas de `pytest` y `ruff check` en verde):

- Marco preservado para el futuro **Bloque 4.3** en [costes de fabricación](../docs/costes-fabricacion.md) (su ejecución y valoración económica siguen expresamente fuera de esta unidad, igual que cualquier `.tex` de `TFG_Memoria/`).
- DES estocástico de muelles con cola finita (`2 IN + 2 OUT`, `2` vs. `4` plazas de espera) y flota AGV/AMR (`18` activos + `5` *standby* = `23` físicos, `2` conductores residuales/turno), reconciliados con plantilla (`87` personas/turno), preventivo (`4.844,0 h/año` fuera de turno), aparcamiento (`204/274`), `SUP-08` (`87/108`), costes (`4.1`, Bloque 2, `4.2a`) y `data/almacen/datos.sqlite.gz`.
- En el dibujo original [tarancon-autoturn-piloto.dwg](../data/emplazamiento/resultados/tarancon-autoturn-piloto.dwg): los `4` muelles (`OUT-1`, `OUT-2`, `IN-1`, `IN-2`) están alineados perpendicularmente a la fachada (`x = -77 m`), las curvas antiguas del muelle único anterior están apagadas y ya están guardadas las salidas del articulado convencional `MdF 2016` (`16,50 m`) en los `4` muelles y la salida del `Custom EMS Fliegl-Schmitz 390` en `OUT-1`.

## Trabajo pendiente para cerrar la unidad

1. **Cerrar los barridos AutoTURN en [tarancon-autoturn-piloto.dwg](../data/emplazamiento/resultados/tarancon-autoturn-piloto.dwg)** (trabajando directamente sobre ese archivo original guardado, sin copias DWG auxiliares y sin detenerse por actividad externa del usuario en el equipo):
   - **Dúo-tráiler *custom* (`Custom Duo Krone Schmitz 390`, `32,10 m`, `4` partes; nunca el de biblioteca MdF):** alargar la línea de eje de apoyo en `OUT-1` (p. ej. de `x = -115` a `-75,5`, frente a los `19,5 m` actuales que dejaban el eje delantero en `x = -108 m` fuera del trazo) para que AutoTURN enganche el vehículo perpendicular al muelle y genere su salida en capa propia de ventana exclusiva (`U45_AT_VENTANA_DUO_CUSTOM`).
   - **Atraque en retroceso:** comprobar si puede cerrarse en AutoTURN (nota: esta versión solo expone `Forward Line Path` y exige arrastre interactivo sobre el vehículo para marcha atrás, sin botón en línea de comandos) o dejar documentado el límite exacto de la comprobación para el acceso, el cruce del vial PCI (`x = -116 m`) y las `4` plazas de espera ocupadas.
   - **Criterio de representación y legibilidad en CAD:** no repetir siluetas de camiones a lo largo de la trayectoria (satura y confunde la lectura de los barridos). Dejar únicamente la silueta del camión colocada junto al muelle y añadir identificadores claros sobre cada trayectoria (desde el muelle del que parte hasta el final del recorrido) para distinguir sin ambigüedad a qué muelle y vehículo pertenece cada envolvente.
   - **Extracción de envolventes y actualización documental:** extraer las cotas y holguras reales (`x/y`, margen respecto a playa de `32 m` en `x = -109 m`, patio en `-112 m`, vial PCI en `-116 m`, `4` plazas de espera y vehículos atracados adyacentes) de las capas guardadas (`OUT-1`, `OUT-2`, `IN-1`, `IN-2`, `Custom EMS Fliegl-Schmitz 390` y `Custom Duo Krone Schmitz 390`) e incorporarlas en [distribución en planta](../docs/distribucion-planta.md) (y en [definición de emplazamiento](../docs/definicion-emplazamiento.md) / [especificación de parcela](../specs/especificacion-parcela.md) solo si procede), reflejando las restricciones operativas de ventana exclusiva para EMS y dúo-tráiler.

2. **Revisión final multi-modelo:**
   - Ejecutar la revisión independiente acordada con **GPT-6.2 Sol High**, **Gemini 4 Neon High** y **Grok 4.7 xhigh** sobre el conjunto cerrado (muelles DES, intralogística AGV/AMR, reconciliación de plantilla/costes y comprobación AutoTURN).
   - Aplicar los ajustes menores que procedan y volver a verificar `pytest`, `ruff` y la integridad de `data/almacen/datos.sqlite.gz`.

3. **Cierre limpio:**
   - Registrar los commits finales siguiendo `crear-commits-pequenos` (sin `push` salvo autorización) y retirar este archivo de `plans/` una vez completado el cierre.
