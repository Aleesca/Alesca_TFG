# Intenciones para revisar el encaje espacial I/U de las tres familias

Una vez cerrado el balance conjunto de referencia (`124` puestos condicionados)
y la arquitectura de apoyos compartidos en
[distribucion-planta.md](../docs/distribucion-planta.md) y
[rutas-fabricacion.md](../docs/rutas-fabricacion.md), el paso inmediato
superior consiste en **revisar el programa espacial completo de las tres
familias y contrastar en igualdad de programa las alternativas de distribución
en `I` y en `U`**.

Con los presupuestos parciales ya registrados (`3.072 m²` de `CUL-01`, `512 m²`
de `TAP-01`, `116,5 m²` de `TAP-02..04`, `7.023,96 m²` de almacén de producto
terminado y `2.999,22 m²` de preformas y vacíos, antes de añadir `CUL-02..04`,
los `30` puestos del cigüeñal, las zonas de operación, los apoyos `SUP-01..08`
y los pasillos troncales), los esquemas históricos de dos familias
(`10.831,46 m²`) y las cajas provisionales de `12.000 m²` no acreditan cabida.
Resolver este bloque es requisito previo tanto para obtener las distancias y
flujos de transporte que exige la simulación comparativa como para reevaluar
posteriormente el encaje en las candidaturas de emplazamiento.

## Qué se quiere lograr

1. **Completar el programa espacial de las tres familias sin duplicar
   superficies:**
   - Partir del parque de referencia vigente (`94` puestos de culata y tapa con
     la recepción común contada una sola vez, más `30` de cigüeñal; `TAP-01` en
     escenario `E0` y `OP-95` fuera de las `30` como reserva condicional).
   - Asignar con criterio homogéneo y trazable huellas unitarias de estudio
     (cuerpo, acceso, carga y bandas locales de servicio, sin duplicar pasillos
     troncales ni atribuir comparadores comerciales como máquina seleccionada) a
     los puestos que todavía carecen de envolvente (`CUL-02`, `CUL-03`,
     `CUL-04`, recepciones y `OP-10..OP-140`).
   - Integrar los almacenes presupuestados para tres familias y las reservas de
     los apoyos compartidos y dedicados (`SUP-01..SUP-08`), respetando las
     reglas ya fijadas: segregación estricta aluminio–acero, extracción de
     `SUP-03` dedicada por corriente (manteniendo `SUP-03` como reserva
     condicionada), filtración dedicada de aceite y lodos CBN en `OP-90`,
     lavados dedicados por familia, central de fluidos sin seleccionar,
     cuarentenas junto a los puntos de detección y bloque de personal/oficinas
     con acceso peatonal separado.
2. **Comprobar la suficiencia de la envolvente de la nave:**
   - Contrastar la superficie total y las proporciones exigidas por el programa
     completo de tres familias (producción, almacenes, operaciones de entrada y
     salida, apoyos, buffers/WIP, cuarentena y circulación troncal) frente a
     las cajas provisionales de ensayo (`120 × 100 m` y `150 × 80 m`,
     `12.000 m²`).
   - Determinar de forma verificable si esas cajas bastan o si procede ajustar
     las dimensiones y relación de aspecto de la envolvente común —sin omitir
     funciones, bandas de servicio ni segregaciones para forzar una caja
     previa— y dejar explícitas las consecuencias sobre la fase posterior de
     emplazamiento.
3. **Definir y contrastar en igualdad de programa las alternativas `I` y `U`:**
   - Situar puestos, apoyos, buffers candidatos de desacoplamiento, puntos de
     muestreo y retención de calidad, recogida segregada de virutas/residuos,
     accesos diferenciados (mercancías, servicio y personal/visitas) e interfaz
     futura de montaje en una implantación en **`I`** (avance entrada–salida) y
     en una implantación en **`U`** (retorno hacia un mismo frente logístico).
   - Evaluar en ambas alternativas recorridos, accesibilidad de mantenimiento y
     retirada de equipos, separación peatón–manutención, segregación de
     corrientes limpias/sucias y aluminio/acero, e identificación explícita de
     cualquier cruce inevitable y su tratamiento, sin atribuir superioridad
     logística o económica sin medición comparable.
4. **Derivar las entradas espaciales para intralogística y simulación:**
   - Extraer de los esquemas `I` y `U` las distancias origen–destino y flujos
     comparables entre recepción, preformas, operaciones de cada familia,
     muestreo hacia `SUP-03`, cuarentena, residuos/virutas, producto terminado y
     expedición.
   - Delimitar las unidades de transferencia entre puestos (sin equipararlas
     automáticamente al bastidor de almacén), las frecuencias de viaje base y
     los puntos candidatos de buffer discreto que alimentarán la simulación
     comparativa posterior.
5. **Actualizar documentos dueños y vistas de referencia:**
   - Reflejar el programa espacial de tres familias, el contraste `I`/`U` y las
     distancias derivadas en [distribucion-planta.md](../docs/distribucion-planta.md)
     y sus registros y esquemas de soporte, acotando explícitamente los
     antecedentes históricos de dos familias y distinguiendo dato registrado,
     derivación, hipótesis de diseño adoptada y reserva condicionada.

## Decisiones operativas y consultas al usuario

Varias definiciones espaciales de este bloque —como las huellas de estudio de
los puestos sin envolvente, el tratamiento de la envolvente de nave si el
programa supera los `12.000 m²`, los criterios de pasillos/buffers y las
unidades de transferencia— exigen decisiones de diseño que no pueden deducirse
solo de los registros actuales ni inventarse. **Queda constancia expresa de
que, al ejecutar estas intenciones, siempre que sea necesario formular
preguntas al usuario para fijar decisiones operativas, adoptar hipótesis de
diseño o confirmar si procede buscar fuentes que las respalden, se le
consultará mediante la skill `grilling`.**

Entre las decisiones que pueden requerir contraste con el usuario al iniciar la
ejecución figuran:

- Criterio y procedencia para fijar las huellas locales faltantes (`CUL-02..04`,
  recepciones y `OP-10..OP-140`), la reserva espacial de `OP-95` (hueco
  previsto frente a fuera del dibujo base) y el desglose de reservas de los
  apoyos `SUP-01..SUP-08` y buffers WIP/cuarentena.
- Actuación en caso de que el programa de tres familias exceda los `12.000 m²`
  (redimensionar la envolvente común en una planta, revisar las hipótesis de
  almacenamiento o proponer nuevas cajas comparables para `I` y `U`).
- Criterios de arquitectura espacial en `I` frente a `U` (frentes logísticos y
  peatonales, disposición interior o perimetral de apoyos en `U` y ubicación de
  retenciones de calidad y recogida de residuos).
- Criterio de unidades de carga/transferencia entre estaciones y ancho de
  pasillos troncales para derivar recorridos, viajes y distancias comparables.

## Límites y fuera de alcance

- Reabrir las decisiones cerradas del balance conjunto y apoyos (`124` puestos,
  `TAP-01` en `E0`, extracción dedicada por corriente sin número de equipos,
  `SUP-03` como reserva y lotes de auditoría sin cifra), salvo que una
  restricción geométrica verificada obligue a plantearlo al usuario.
- Cerrar la selección de parcela o rehacer todavía el encaje urbanístico y las
  maniobras exteriores de tráiler/EMS/dúo-tráiler en las cuatro candidaturas de
  [definicion-emplazamiento.md](../docs/definicion-emplazamiento.md) (paso
  posterior apoyado en la envolvente resultante).
- Ejecutar la campaña de simulación estocástica comparativa (`I` frente a `U`,
  transporte, leyes generales de fallo `LeyFallo`, relevos, colas de `SUP-03` o
  dimensionado definitivo de buffers), cerrar la plantilla en nómina, realizar
  la valoración económica o editar `TFG_Memoria/`.

## Resultado esperado

Un programa espacial coherente de las tres familias, la comprobación
verificable de la envolvente de nave y dos implantaciones comparables en `I` y
en `U` con sus recorridos, cruces y matriz de distancias origen–destino,
registrados en los documentos dueños, que desbloqueen tanto la **integración
logística y comparación dinámica en simulación** como la **revisión del encaje
en las candidaturas de emplazamiento**.

## Referencias

- [Distribución en planta](../docs/distribucion-planta.md)
- [Rutas de fabricación](../docs/rutas-fabricacion.md)
- [Criterio de modelado y evaluación](../docs/criterio-inicial-modelado-evaluacion.md)
- [Definición del emplazamiento](../docs/definicion-emplazamiento.md)
- [Dimensionado de plantilla](../docs/dimensionado-plantilla.md)
