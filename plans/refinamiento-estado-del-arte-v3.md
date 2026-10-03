# Plan independiente de refinamiento V3 del estado del arte

**Estado:** plan acordado en chat, guardado y pendiente de implementación.

**Fecha:** 2026-10-03.

Este documento conserva el plan elaborado en el chat a partir de las
observaciones del autor y sus respuestas durante la planificación. Se guarda
por su petición expresa «guarde el plan sin implementar en plans». Esa petición
autoriza guardar el documento; la implementación requiere una orden posterior.

## Resumen

Revisar íntegramente el [capítulo 2](../TFG_Memoria/sections/02_estado_arte.tex), tomando [Errores_redaccion_EA.md](../Errores_redaccion_EA.md) como entrada autoral. El objetivo es conseguir una exposición académica natural, clara y proporcionada, con un convenio coherente de puntuación.

La revisión parte del texto actual y conserva la arquitectura de 2.1–2.5, los fundamentos técnicos, las ecuaciones, las citas y las condiciones necesarias para interpretar la evidencia.

El [refinamiento anterior](refinamiento-estado-del-arte.md) y el
[refinamiento V2](refinamiento-estado-del-arte-v2.md) conservan su historial y sus
cierres. Este plan continúa desde su resultado y no los sustituye.

## Criterios editoriales

- **Claridad:** identificar los procesos, magnitudes y relaciones que explica cada frase. Revisar los referentes de pronombres y expresiones como «su número», «ese valor» o «estas condiciones». Repetir un término cuando sea necesario para evitar ambigüedades.
- **Comparaciones:** explicar el ensayo en frío y el ensayo en caliente por separado, nombrando cada procedimiento. Aplicar este criterio cuando referencias como «los primeros» y «los segundos» dificulten seguir otras comparaciones.
- **Naturalidad y extensión:** emplear español de España, verbos directos y términos concretos. Retirar comentarios vacíos, cautelas redundantes y desarrollos innecesarios; distribuir los párrafos según sus ideas, sin imponer cuotas de palabras o líneas.
- **Terminología:** revisar «documenta», «cómputo» y expresiones similares según lo que realmente quieran comunicar. Preferir transporte, manipulación o almacenamiento frente a «manutención» cuando describan con precisión la operación. Mantener estables los términos técnicos que aporten claridad.
- **Explicaciones matemáticas:** conservar significado y cálculo cuando ayuden a entender un indicador. Identificar las cantidades que se suman, multiplican o dividen y el divisor correspondiente.

El convenio de incisos será:

- **Paréntesis:** siglas, denominaciones inglesas y datos auxiliares breves.
- **Rayas:** incisos explicativos ocasionales, como el de inducción y nitruración.
- **Explicaciones extensas o esenciales:** integrarlas en la oración principal o desarrollarlas en otra frase. Aplicar el convenio a la prosa respetando fórmulas y rótulos de paneles.

## Secuencia de implementación

1. **Registrar el punto de partida.** Identificar este plan y la orden posterior de implementación en el [registro de ejecución previsto](ejecucion/refinamiento-estado-del-arte-v3.md). Registrar el SHA-256 del plan antes de implementar y compararlo al cerrar. Conservar los cambios previos y los planes históricos.

2. **Revisar el capítulo por subsecciones.** Atender las observaciones y detectar problemas equivalentes en introducciones, transiciones, tablas, pies y explicaciones de figuras. Cada observación tendrá una intervención y una comprobación localizables en el seguimiento.

3. **Resolver los pasajes señalados:**
   - En 2.1.1, describir Highland Park con claridad y retirar la cautela confusa, conservando los límites de interpretación de la fotografía.
   - En 2.2.2 y 2.3.5, aplicar el convenio de incisos según su función.
   - En 2.2.4, separar la explicación de ambos ensayos y retirar la frase redundante sobre su obligatoriedad y equivalencia.
   - En la explicación de la figura 2.6, relacionar la capacidad del buffer con su llenado, vaciado y las esperas de las estaciones vecinas.
   - En 2.3.4, explicar los promedios por pieza y por tiempo con magnitudes y referentes explícitos.
   - En la figura 2.9, explicar cómo se proponen, comprueban y evalúan configuraciones y cómo los indicadores orientan nuevas propuestas. Ajustar localmente el espacio del rótulo de retorno del diagrama `FIG-008`, conservando su flujo y significado.

4. **Actualizar las pautas académicas.** Incorporar el criterio en su [registro editorial propietario](../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md) y ajustar incrementalmente la guía, la skill académica y las referencias desde el `AGENTS.md` local. Conservar los bloques literales del corpus y aclarar su uso como observaciones descriptivas: las imperfecciones, coloquialismos o muletillas no serán recursos que deban añadirse artificialmente.

5. **Releer 2.1–2.5 como conjunto.** Comprobar continuidad, precisión y equilibrio de extensión después de las correcciones locales.

## Verificación y aceptación

- Todas las observaciones tendrán una respuesta verificable, incluidas las dos correcciones autorales surgidas al valorar las muestras.
- Cada párrafo permitirá reconocer qué explica y cómo se relacionan sus afirmaciones. Las operaciones matemáticas y las comparaciones tendrán referentes inequívocos.
- Las reformulaciones conservarán el sentido técnico y el respaldo bibliográfico. Cualquier posible cambio de significado se contrastará con las fuentes existentes.
- La memoria compilará mediante el procedimiento canónico de `latexmk`, con citas y referencias resueltas y sin desbordamientos nuevos. Se inspeccionará el PDF, especialmente la figura 2.9 y los bloques redistribuidos.
- La entrega incluirá el diff revisado, ejemplos representativos de antes y después, verificaciones y pendientes reales. Las pautas modificadas tendrán enlaces coherentes y la skill se validará.

## Supuestos y continuidad

El plan acordado en el chat queda conservado en este archivo. Tras la orden de implementar, la ejecución continuará sin un nuevo piloto intermedio; los avances y evidencias se registrarán fuera del plan. El archivo permanecerá íntegramente en lectura durante la ejecución y su integridad se comprobará mediante el SHA-256 registrado al inicio.

El alcance comprende el capítulo 2 y las pautas académicas locales. Se mantienen las decisiones del TFG y los cierres históricos. Si aparece una necesidad que cambie el alcance, la estrategia o la aceptación, se registrará su impacto y se detendrá la implementación conforme al gobierno del repositorio.
