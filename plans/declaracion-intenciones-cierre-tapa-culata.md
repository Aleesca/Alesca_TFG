# Declaración de intenciones para cerrar el estudio de fabricación de la tapa de culata

## Propósito y base de trabajo cerrada

Obtener una definición de fabricación coherente y reproducible para el TFG:
requisitos de estudio, operaciones, herramientas, amarre, recorridos, tiempos,
control, capacidad y reserva espacial de la tapa. El resultado debe permitir
explicar cómo se fabricaría y con qué recursos se atendería la demanda.
La cualificación industrial en taller requiere pruebas que este estudio
digital no puede sustituir.

Este documento ordena el trabajo de fabricación que sigue pendiente.
No encarga redactar ni modificar la memoria en LaTeX.

La demanda es **300.000 piezas buenas/año de cada familia**: culata, tapa de
culata y cigüeñal. Se conserva el calendario canónico; no se reabren los
escenarios de 240.000 y 360.000 piezas.

La extrapolación binomial del recuento Toyota y su reserva estadística ya
están adoptadas y aplicadas: **303.461 entradas por familia, 910.383 en total**.
El método, el criterio de riesgo y los límites de transferencia están en
[rendimiento de producción](../docs/rendimiento-produccion.md) y en
`scripts/modelo_rechazo_produccion.py`. Esta decisión se considera cerrada
para continuar el estudio. No reabrir la búsqueda de una media industrial
ni sustituir el modelo sin una nueva decisión del alumno.

Conservar separados rechazo, disponibilidad, velocidad y tiempo manual.
No duplicar la reserva estadística ni multiplicar el rendimiento de ruta
por sí mismo en cada operación. Se mantiene el presupuesto conservador de
procesar todas las entradas en todas las etapas. Los vacíos del flujo de
terminado se ligan a entregas buenas y retorno, no al rechazo interno.

## 1. Fijar los requisitos de aceptación

Faltan tolerancias de los siete taladros Ø10, su posición, planitud y posición
del plano de junta, rugosidad, aristas y limpieza. Sin estos requisitos no se
puede justificar cuánto mecanizar, con qué instrumento liberar la pieza ni
cuánto control necesita. Fijar prescripciones funcionales de estudio en el
documento dueño, justificadas y rotuladas como decisiones del TFG; no atribuir
tolerancias OEM inexistentes. Ratificar con fuentes cuando haga falta.
Mantener las superficies conservadas sin mecanizar según la definición
técnica. El resultado será una especificación que permita elegir operación,
instrumento, frecuencia de control y criterio de liberación.

## 2. Resolver herramientas, amarre y recorridos

La revisión detectó una referencia axial incorrecta en la pose de la fresa.
Repetir el cálculo con el datum corregido: el CRP identificado está en
z = −63,00506062604 mm y el frente preciso del sólido en −63,57109373048873 mm;
comprobar cuál corresponde al plano de corte antes de colocar la herramienta.
La colisión muestreada en R90 justifica mantener R100 como recorrido de
estudio, pero no valida la pasada axial ni el conjunto completo.

El STEP de la primera barra está aproximadamente a Ø6, no reglado a Ø8.
Un desplazamiento conservador del cabezal no constituye ese reglaje.
Reconstruir los montajes reales Ø8, Ø9,6 y Ø10, incluyendo la segunda barra
CXS-06-08, y añadir portafresa, husillo y cuerpos del útil relevantes.
Comprobar en Fusion entradas, salidas, rápidos, rectas, arco, barrido de la
huella y envolvente de giro; conservar cálculos reproducibles de las 63
muestras anteriores y de la cobertura. Las muestras sin intersección no
demuestran por sí solas ausencia de colisión en todo el recorrido.

Verificar mantenimiento de referencias A/B/C al trasladar el apriete,
accesibilidad y sujeción bajo fuerzas de corte. Las reacciones positivas de
precarga no prueban rigidez ni estabilidad durante mecanizado. Si el útil
obliga a demasiadas intervenciones o no permite acceso seguro, revisar la
estrategia antes de seguir afinando tiempos.

## 3. Consolidar condiciones de corte y ciclo repetitivo

Los datos de mandrinado procedentes de ISO M no están ratificados para
aluminio ISO N. Contrastar la combinación exacta en CoroPlus ToolGuide y
Tool Library; si no resulta adecuada o no dispone de datos aplicables,
evaluar otra solución que cumpla los requisitos definidos.

Consolidar el planeado en un punto coherente de velocidad, revoluciones,
avance y profundidad; 6.260 mm/min sigue siendo un valor adoptado de estudio.
Recalcular el ciclo después de fijar montajes y recorridos. El presupuesto
actual es 442,072 s más 1,2 s por preparación amortizada: no es un tiempo
medido. Comprobar manipulación, reglajes, cambios de herramienta, palpado,
rápidos y preparación sin duplicar tareas. Guardar lo calculado y distinguir
las hipótesis que necesitarían cronometraje o ensayo. El ciclo debe regresar
al estado necesario para la pieza siguiente. Separar ocupación de máquina,
trabajo manual y preparación por campaña.

## 4. Cerrar operaciones finales, control y salida

Vincular desbarbado, lavado y control a los requisitos adoptados. Comprobar
acceso a las catorce bocas de taladro y al contorno de junta; no dañar las
superficies terminadas ni conservadas. Revisar cesta de cuatro tapas,
exposición a chorros, química, aclarado, drenaje y secado, y el método de
extracción para verificar limpieza. El presupuesto de lavado de 210 s por
cesta no demuestra eficacia ni capacidad real.

Elegir instrumentos, frecuencias y tiempos acordes con las tolerancias;
la inspección visual no acredita conformidad dimensional ni estanqueidad.
Mantener retención de no conformes junto a la detección. Definir protección
de junta y embalaje que eviten daño y recontaminación. La ruta vigente no
incluye reparación: si se introduce, presupuestar su carga por separado.

## 5. Actualizar capacidad, logística y reserva espacial

Una vez estabilizada la ruta, recalcular máquinas, carga manual, preparaciones
y operaciones auxiliares con 300.000 buenas y la hipótesis de rendimiento
adoptada y su reserva estadística. El presupuesto recalculado mantiene
ocho centros de tapa y 512 m²; su suficiencia sigue condicionada al ciclo
y las comprobaciones mecánicas pendientes. El margen de ciclo vigente es
de 11,703 s/pieza. Identificar cuello de botella y margen tras los cambios;
distinguir máquinas, puestos equivalentes y personal, sin dar por demostrada
la atención simultánea de varios centros.

Contrastar los módulos funcionales con máquina y útil completos. Verificar el
retornable propuesto de doce tapas, separadores, tara, altura y estantería.
Aplicar rendimientos coherentes a las entradas de las tres familias y
comprobar segregación de almacén por posición o por columna vertical. La
cobertura de entrada calculada requiere 1.251 posiciones; se presupuesta
la disposición de 1.260 posiciones y 2.999,22 m², pendiente de encaje físico.
Recepción, laboratorio, herramientas, fluidos, residuos y WIP necesitan sus
cargas marginales; compartir función no acredita capacidad disponible.

Trasladar la reserva al documento de planta sin declarar apta una parcela
hasta redibujar los bloques de tres familias y sus accesos. Los encajes
históricos de dos familias no prueban la cabida del programa ampliado.

## Forma de ejecución y criterio de cierre

Ejecutar con GPT-6.1 Sol medium; usar navegador integrado para CoroPlus y
AENORmas cuando sea necesario, y el MCP de Fusion para las comprobaciones
geométricas. Las búsquedas necesarias están autorizadas y se encauzan por
GPT-6 Luna medium con Exa. Después del trabajo, solicitar revisión y juicio
de valor a Grok 4.7 extrahigh y Gemini 4 Argon medium, con el resultado concreto
y los archivos necesarios.

Incorporar cada decisión en los documentos dueños:
[requisitos de piezas](../docs/definicion-tecnica-piezas.md),
[estudio de fabricación](../docs/diseno-fabricacion-estudio.md),
[rutas](../docs/rutas-fabricacion.md) y
[distribución en planta](../docs/distribucion-planta.md), con datos y fuentes
en el almacén canónico. Mantener scripts reproducibles y comprobaciones
adecuadas; crear commits por decisiones coherentes.

Se podrá cerrar el estudio académico cuando exista una cadena trazable de
requisito → operación → herramienta/amarre → recorrido → tiempo → control →
capacidad y espacio, sin contradicciones que invaliden la solución elegida.
Cuando no existan ensayos de corte, rigidez, lavado o cronometraje, justificar
la hipótesis de proyecto, declarar su efecto y señalar la comprobación de
taller necesaria. No exigir una cualificación industrial completa para
terminar el TFG ni presentar hipótesis como prestaciones probadas. Si una
incertidumbre impide sostener la viabilidad de la propuesta, resolverla o
mantener expresamente condicionado ese aspecto del cierre.
Retirar este plan cuando el trabajo esté incorporado en sus archivos dueños.
