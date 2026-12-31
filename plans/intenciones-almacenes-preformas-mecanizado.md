# Preformas y mecanizado en PlantaSim

La asignación de almacenes está incorporada en la [jornada](../visor/README.md).
La [definición de las preformas](../docs/definicion-preformas.md) y su impacto en planta
quedaron integrados en #91. Sigue pendiente confirmar la brida adaptadora A2-6/A8 del CSC-260.

## Detalles pendientes de la sección 3

La [representación de mecanizado](../visor/README.md) sustituye las mallas al montar la escena.
Para disponer de las mismas piezas fuera de PlantaSim quedan por actualizar los conjuntos
nativos de presentación de bancos, amarres Lagun y TAP-01. Revisar apoyos y contactos antes
de sustituir las referencias en los originales.

- Completar los puntos de centrado de OP-15 y la retirada de equilibrado de OP-130 con el
  eje y las correcciones de cada pieza. La centradora actual representa la carga en la envolvente.
- Resolver en sólidos intermedios los acuerdos y las bocas de las galerías rectas de OP-60.
  El STEP de entrega conserva los conductos anteriores y las capas ilustrativas no corrigen esa
  topología. Completar la continuidad en puestos sin asiento STEP y en las transferencias.
- Contrastar la fluidez de la escena completa en Kit con RTX, incluida la primera carga.
  La prueba de actualización del gemelo en Node no mide el tiempo de dibujo de la GPU.

Si cambia el suministro o la ruta, revisar masas, amarres, herramientas, tiempos, capacidad
y costes antes de adoptar el cambio. Las comprobaciones son digitales.
