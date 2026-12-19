# P07 · Encaje de la plantilla y la manutención en U-45

Quiero comprobar si podemos conservar la [distribución en planta](../docs/distribucion-planta.md)
con la plantilla de P02–P05 y las adaptaciones de P06. Localizar primero
los puntos donde falte capacidad y estudiar el cambio mínimo necesario.

1. Reconstruir las puntas de presencia por turno, incluyendo relevistas, mandos,
   personal diurno, externos y visitas. Comparar el relevo escalonado con la
   coincidencia de turnos y justificar qué punta condiciona cada espacio.
2. Revisar [SUP-08](../scripts/distribucion_planta/validar_sup08.py) por planta.
   Distribuir ingeniería, administración, despachos, reuniones y recepción.
   Comprobar vestuarios, duchas, aseos, taquillas, comedor y accesos. Distinguir
   la plantilla que necesita taquilla propia de quienes coinciden físicamente.
3. Revisar el [aparcamiento y los accesos exteriores](../specs/especificacion-parcela.md),
   incluidos la garita, el recorrido de visitas y la espera de camiones.
4. Superponer recorridos peatonales, vehículos tripulados y autónomos.
   Verificar giros, cruces, zonas de transferencia, estacionamiento de reservas,
   recarga y espacio para las adaptaciones de P06.

Quiero identificar por zona la capacidad disponible, la demanda y el margen
o déficit. Si hay conflictos, comparar escalonamiento, redistribución interior
y ampliación según proceda. Si cambian las distancias o los recorridos,
devolverlos al cálculo de relevos y manutención antes de cerrar las superficies
y valorar las obras en P08.
