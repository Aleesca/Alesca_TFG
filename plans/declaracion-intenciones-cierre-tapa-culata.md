# Declaración de intenciones para cerrar el estudio de fabricación de la tapa de culata

## Objetivo y alcance

Obtener una definición de fabricación coherente y reproducible para el TFG:
requisitos de estudio, operaciones, herramientas, amarre, recorridos, tiempos,
control, capacidad y reserva espacial de la tapa. El resultado debe permitir
explicar cómo se fabricaría y con qué recursos se atendería la demanda.
La cualificación industrial en taller requiere pruebas que este estudio
digital no puede sustituir.

Este documento sustituye al plan anterior de validaciones pendientes.
La hipótesis de calidad ya está adoptada y aplicada al presupuesto por
decisión del alumno. No encarga redactar ni modificar la memoria en LaTeX.

La demanda es **300.000 piezas buenas/año de cada familia**: culata, tapa de
culata y cigüeñal. Se conserva el calendario canónico; no se reabren los
escenarios de 240.000 y 360.000 piezas.

## 1. Adoptar expresamente la hipótesis de diseño

Se adopta **η = 17.277/17.441** como estimación común de rendimiento final,
con reserva estadística de planificación, por decisión del alumno.
Se extrapola el recuento de calidad del caso Toyota como diseño propio;
no es una media industrial obtenida de las fuentes. La investigación y sus
límites se conservan en [rendimiento de producción](../docs/rendimiento-produccion.md).

Definir η como piezas buenas liberadas entre preformas admitidas a la ruta
interna. El 0,94 % restante representa rechazo interno final en el modelo;
no incluye rechazo del proveedor ni acredita una tasa de retrabajo. La ruta
vigente no incorpora reparación: si se introduce, presupuestar su carga.
No multiplicar 0,9906 por sí mismo en cada operación: es un rendimiento de ruta.
Si se desconoce dónde aparece el rechazo, declarar cómo se distribuye la
carga; procesar todas las entradas en todas las etapas puede usarse como
presupuesto conservador, sin presentarlo como flujo medido.

La extrapolación puntual requiere 302.848 entradas por familia. El modelo
binomial documentado en [rendimiento de producción](../docs/rendimiento-produccion.md)
eleva el presupuesto a **303.461 por familia, 910.383 en total**. Incluye
613 entradas adicionales por familia sobre la estimación puntual.
Mantener independientes la disponibilidad de máquina y la
fracción de tiempo manual utilizable; las hipótesis anteriores de 0,85 para
ambas deben identificarse por separado y no llamarse rendimiento de calidad
ni OEE medido.

El OEE combina disponibilidad A, rendimiento de velocidad P y calidad Q:
`OEE = A × P × Q`, con fronteras compatibles. El η de ruta permite calcular
preformas; no equivale automáticamente a Q de un equipo ni a buenas a la
primera cuando existe retrabajo. El rechazo no absorbe paradas ni microparadas:
esas pérdidas se presupuestan aparte, evitando duplicarlas entre factores
y tiempos del ciclo. Una Q alta no demuestra por sí sola costes excesivos.
No se adoptan el OEE, A o P del estudio Toyota. El 96 % de respaldo queda
sustituido por esta hipótesis de calidad autorizada.

Actualizar de forma conjunta los datos canónicos, productores de cálculo y
documentos dueños de las tres familias. Los vacíos del flujo de terminado
dependen de entregas buenas y calendario de retorno, no se incrementan
automáticamente con el rechazo interno. Calcular desde cantidades sin
redondear y aplicar el techo en el nivel correspondiente.

**Salida de esta fase:** decisión declarada y un único balance coherente de
demanda, entradas y pérdidas. Conservar una sensibilidad del rendimiento a
demanda fija si sirve para explicar la fragilidad de la dotación; sus valores
serán ensayos de diseño, no nuevas demandas ni tasas observadas.

## 2. Resolver los principales problemas de la tapa

### Requisitos de aceptación sin cerrar

Faltan tolerancias de los siete taladros Ø10, su posición, planitud y posición
del plano de junta, rugosidad, aristas y limpieza. Sin estos requisitos no se
puede justificar cuánto mecanizar, con qué instrumento liberar la pieza ni
cuánto control necesita. Fijar prescripciones funcionales de estudio en el
documento dueño, justificadas y rotuladas como decisiones del TFG; no atribuir
tolerancias OEM inexistentes. Ratificar con fuentes cuando haga falta.

### Herramientas, amarre y recorridos incompletamente comprobados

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

### Condiciones de corte y ciclo todavía presupuestados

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
las hipótesis que necesitarían cronometraje o ensayo.

### Operaciones finales y control pendientes de validar

Vincular desbarbado, lavado y control a los requisitos adoptados. Comprobar
acceso a las catorce bocas de taladro y al contorno de junta; no dañar las
superficies terminadas ni conservadas. Revisar cesta de cuatro tapas,
exposición a chorros, química, aclarado, drenaje y secado, y el método de
extracción para verificar limpieza. El presupuesto de lavado de 210 s por
cesta no demuestra eficacia ni capacidad real.

Elegir instrumentos, frecuencias y tiempos acordes con las tolerancias;
la inspección visual no acredita conformidad dimensional ni estanqueidad.
Mantener retención de no conformes junto a la detección. Definir protección
de junta y embalaje que eviten daño y recontaminación.

## 3. Recalcular capacidad e integrar la reserva espacial

Una vez estabilizada la ruta, recalcular máquinas, carga manual, preparaciones
y operaciones auxiliares con 300.000 buenas y la hipótesis de rendimiento
adoptada y su reserva estadística. El presupuesto recalculado mantiene
ocho centros de tapa y 512 m²; su suficiencia sigue condicionada al ciclo
y las comprobaciones mecánicas pendientes.

Contrastar los módulos funcionales con máquina y útil completos. Verificar el
retornable propuesto de doce tapas, separadores, tara, altura y estantería.
Aplicar rendimientos coherentes a las entradas de las tres familias y
comprobar segregación de almacén por posición o por columna vertical.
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
Separar expresamente las comprobaciones digitales completadas de ensayos de
corte, rigidez, lavado y cronometraje aún necesarios en taller. Si falta una
prueba que pueda cambiar la solución, su cierre seguirá condicionado.
Retirar este plan cuando el trabajo esté incorporado en sus archivos dueños.
