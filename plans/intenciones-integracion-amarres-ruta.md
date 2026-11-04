# Integración de amarres y tiempos de la ruta de fabricación

## Objetivo y alcance

Integrar las soluciones de fabricación ya desarrolladas, comprobar los
amarres afectados y obtener una ruta coherente y reproducible con corte,
auxiliares, preparaciones y ocupación por lote. Este archivo desarrolla la
intención final de [intenciones-limites-fabricacion.md](intenciones-limites-fabricacion.md).
Planifica trabajo pendiente; no acredita su ejecución ni adopta capacidades
de planta.

Partir de las soluciones vigentes de laterales de culata, montaje excéntrico,
conductos y tratamiento térmico. Sus documentos y datos dueños determinan
qué está comprobado, qué es propuesta y qué depende de cualificación.
No reabrir decisiones resueltas ni reproducir pendientes antiguos como si
siguieran vigentes. Revisar una solución solo cuando la integración revele
una incompatibilidad concreta, indicando su efecto sobre la ruta.

El desarrollo mecánico se concentra en los casos todavía afectados del
cigüeñal. Comprobar también la coherencia de la ruta completa de ambas
piezas y conservar la alternativa vigente de culata con sus términos
condicionados, sin volver a desarrollar sus laterales.

Conservar requisitos, material y tratamientos vigentes. Quedan fuera la
memoria `.tex`, el CAM de producción, la ejecución de FEM, la generación de
mallas y la simulación de planta. Una propuesta académica puede conservar
dependencias externas concretas sin atribuirse una cualificación industrial.

## Base de trabajo

Reutilizar antes de medir o calcular de nuevo:

- [Ruta de fabricación](../docs/rutas-fabricacion.md),
  [contexto](../docs/contexto-fabricacion.md) y
  [diseño de estudio](../docs/diseno-fabricacion-estudio.md).
- [Operaciones y supuestos](../data/fabricacion/operaciones-estudio.json),
  [casos de comprobación](../data/fabricacion/casos-comprobacion-amarres.json)
  y [protocolo de rigidez](../docs/rigidez-amarres.md).
- [Soluciones de procesos posteriores](../data/fabricacion/soluciones-procesos-posteriores.json),
  su [generador](../scripts/calcular_soluciones_procesos_posteriores.py),
  [script de ruta](../scripts/calcular_ruta_completa.py) y
  [resultados de ruta](../data/fabricacion/tiempos-ruta-estudio.json).
- [Base CAD](../data/cad/README.md#base-para-las-operaciones-de-mecanizado)
  y evidencias geométricas, mecánicas y temporales enlazadas desde las
  fichas actuales de cada operación.

La ruta conserva escenarios y términos con distinto alcance. La integración
debe comprobar qué alternativa consume cada resultado antes de sumar cifras.
Un cálculo nominal, una especificación funcional o un criterio de ensayo
no equivalen a una capacidad demostrada. El equilibrio del amarre tampoco
demuestra deformación admisible ni error de pieza tras descarga.

## Intenciones de desarrollo

### 1. Fijar la secuencia y los estados que realmente se integran

Relacionar cada operación con pieza, estado de entrada y salida, recurso,
herramienta, montaje, referencias, control y resultado temporal. Identificar
cuál es la alternativa vigente y cuáles se conservan solo como comparación.
No sumar operaciones de alternativas excluyentes ni antecedentes ya incluidos.

Comprobar que cada operación recibe la geometría, reservas, superficies de
apoyo y referencias que necesita. Revisar las transferencias entre extremos,
apoyos, muñequillas, conductos, inducción y rectificado, incluidos los
cambios de apoyo y las superficies que deben quedar libres.

Localizar incompatibilidades entre estados, secuencias o resultados de
generadores. Resolver las correcciones acotadas y actualizar sus consecuencias
en la misma unidad de trabajo. Si la resolución exige desarrollo considerable,
delimitar el problema y su efecto sin ampliar el encargo ni dar por integrada
la operación afectada.

### 2. Comprobar los amarres afectados con cargas coherentes

Revisar CIG-EXT, CIG-TOR, CIG-EXC, CIG-DEB, CIG-TERM y CIG-RECT según la
solución vigente y modificar solo lo que haya cambiado o siga sin comprobar.
Los casos entre V no sustituyen a los de torneado y excentricidad. En culata,
conservar los subcasos desarrollados y revisar únicamente las transferencias
que la secuencia integrada altere.

Para cada caso afectado, fijar estado intermedio, contactos, precargas,
apoyos activos, posiciones críticas y acciones de corte, inercia, manipulación
o dilatación pertinentes. Distinguir cargas calculadas, hipótesis y datos
de proveedor; no mezclar valores de herramientas o estados distintos.
Aplicar fuerzas y momentos en un mismo sistema, sin duplicar el par de una
fuerza aplicada fuera del eje.

Resolver con el modelo más sencillo suficiente equilibrio, separación,
deslizamiento, presión de contacto y transmisión de esfuerzos. Justificar
fricción, área efectiva y resistencia admisible cuando se utilicen. Revisar
ambos sentidos de carga y las configuraciones de cambio, sin aumentar
aprietes solo para aparentar cumplimiento.

Conservar como pendiente el contacto del talón de UT-CIG-DEB-01 mientras
no estén definidos mecanismo, guía y rozamiento: la fuerza solicitada al
muelle no es por sí sola una fuerza de contacto demostrada. Comprobar los
apoyos de inducción sobre el útil funcional si no hay máquina seleccionada,
incluyendo libertad de dilatación y cambios de apoyo. No heredar capacidad
del montaje de torneado para ese estado térmico.

Reutilizar geometría suficiente. Si hace falta ampliarla, usar MCP Fusion,
comprobar documento, cuerpo y revisión y mantener los originales sin modificar.
No trasladar índices de caras entre importaciones. Las búsquedas ratificadoras
seguirán las autorizaciones aplicables y AGENTS.md.

### 3. Delimitar las comprobaciones elásticas pendientes

Separar las conclusiones de equilibrio y contacto de las de rigidez,
distorsión y error tras descarga. No extender la validez de un caso histórico
a nuevos estados, apoyos o cargas sin comprobar su correspondencia.

Donde se necesite FEM, definir el caso conforme al protocolo existente:
geometría y estado intermedio, material, contactos y fricción, precargas,
cargas, secuencia de aplicación y descarga, salidas y cuota de error de la
característica afectada. Precisar las comprobaciones de equilibrio,
refinamiento y sensibilidad necesarias para interpretar un futuro resultado.

Este encargo no ejecuta FEM ni genera mallas. Indicar qué conclusión impide
cada comprobación pendiente y qué operación queda condicionada. No declarar
capaz un útil por haber preparado su caso de análisis.

### 4. Reconciliar corte, auxiliares, preparaciones y controles

Revisar las entradas temporales de las operaciones modificadas contra sus
recorridos, pasadas y secuencias vigentes. Separar corte o tratamiento,
aproximaciones, enlaces, cambios de herramienta, orientación y apoyo,
manipulación, inspección, limpieza, secado y transferencia.

Comprobar que los auxiliares añadidos por los desarrollos anteriores figuran
una sola vez. Identificar los incluidos en un ciclo publicado o calculado,
y los que se añaden fuera de él. No trasladar un tiempo de catálogo a una
operación distinta ni absorber una entrada ausente en un factor general.

Separar controles por pieza, preparación, probetas y comprobaciones
periódicas. Justificar su frecuencia y su ocupación de recurso o conservarlas
parametrizadas. Un criterio de aceptación pendiente de ensayo no es un
control ejecutado y su tiempo no se supone nulo.

Evaluar preparaciones compartidas solo cuando la secuencia permita conservar
referencias, útiles y condiciones. Explicitar la agrupación y las operaciones
que la consumen antes de descontar tiempos. Mantener identificadas las
preparaciones independientes que se conserven como hipótesis.

### 5. Integrar recursos, lotes y términos condicionados

Definir para cada operación residencia de pieza, ocupación de recurso,
capacidad de carga y tamaño de lote utilizado. Distinguir tiempo de un
lote de ocupación equivalente por pieza, preparación amortizada y espera
para formar el lote. No dividir la residencia individual por el número
de piezas procesadas simultáneamente.

Describir recursos y secuencia antes de descontar simultaneidad. Separar
trabajo de recursos auxiliares de residencia de la pieza cuando puedan
transcurrir en paralelo; sin esa definición, conservar el cálculo secuencial.
No dimensionar colas, buffers ni disponibilidad mediante tiempos inventados.

Tomar R y los escenarios térmicos de su cálculo dueño vigente. Conservar
sus componentes y condiciones de carga sin volver a resolver la receta.
Mantener también los términos condicionados de la alternativa de culata.
Si un término ya está calculado, incorporarlo con sus hipótesis; si sigue
abierto, conservarlo explícito sin sustituirlo por cero.

Separar duración calculada de la operación y retenciones de calidad. La
liberación de conductos antes de inducción y la aceptación térmica antes de
rectificado mantienen sus condiciones. Un subtotal temporal no elimina
esas retenciones ni implica que se hayan medido sus duraciones.

### 6. Recalcular y reconciliar documentos, datos y resultados

Actualizar entradas y generadores afectados, regenerar sus resultados en
orden de dependencia y recalcular las rutas de ambas piezas. Conservar
las alternativas separadas e identificar qué operaciones sustituyen, para
que la referencia anterior no se sume a la solución desarrollada.

Comprobar cobertura de operaciones y casos, unidades, sumas, frecuencias de
control, tamaños de lote y preparaciones. Verificar la reproducibilidad y
la correspondencia entre resultados y fichas de la ruta, incluidos los
subtotales conocidos y sus términos adicionales.

Incorporar conclusiones en `docs/rutas-fabricacion.md`, datos y procedencia
una sola vez en `data/fabricacion/`, y cálculos en los scripts correspondientes.
Actualizar las definiciones de amarre y sus límites en los documentos
dueños. Conservar los requisitos en su fuente vigente y retirar referencias
operativas que hayan quedado sustituidas, manteniendo los antecedentes
necesarios para interpretar resultados.

## Entrega y criterios de cierre

El resultado debe permitir seguir cada operación desde su estado de pieza
y amarre hasta su tiempo y recurso, e interpretar qué total se puede
calcular y qué conclusión sigue condicionada. Ejecutar Python con
`scripts/uv.ps1` o `scripts/uv.sh` y `--locked`. Los PDF nuevos, si hacen
falta, se incorporan mediante el gestor de fuentes externas.

La intención queda satisfecha cuando:

- La secuencia integrada utiliza estados, referencias y alternativas
  compatibles, sin duplicar operaciones ni reabrir decisiones resueltas.
- Los casos afectados tienen comprobaciones mecánicas suficientes para las
  conclusiones que se presentan, con límites elásticos explícitos.
- Cada FEM necesario queda especificado y asociado a su consecuencia,
  sin atribuirse resultados que este encargo no calcula.
- Corte, auxiliares, controles y preparaciones se reconcilian con las fichas
  y los resultados se reproducen desde las entradas vigentes.
- Residencia, recurso, lote, formación de lote, esperas y términos
  parametrizados se distinguen en los totales de ambas piezas.
- Las dependencias externas indican qué demostración falta, qué conclusión
  impide y cómo afecta a la ruta, sus tiempos o su adopción.

No basta repetir faltantes ni prometer una validación industrial futura.
No transferir cifras al modelo de planta mientras una comprobación esencial
impida su adopción. Retirar este archivo cuando sus intenciones queden
satisfechas e incorporadas en los documentos, datos y cálculos dueños.
