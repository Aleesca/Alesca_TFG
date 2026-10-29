# Intenciones para definir operaciones y casos de comprobación

## Para qué

Cerrar la definición preliminar de las operaciones de culata y cigüeñal y
los casos necesarios para comprobar sus amarres antes de adoptar condiciones
y tiempos en la simulación. El alcance y la evidencia exigible están en el
[contexto de fabricación](../docs/contexto-fabricacion.md).

El resultado debe permitir ejecutar comprobaciones concretas y revisar las
operaciones que no cumplan. Cerrar este encargo significa terminar esa
definición y su estimación preliminar de tiempos; la adopción de condiciones
para la planta exige después superar las comprobaciones que correspondan.
Este encargo no declara los útiles capaces ni reanuda el mallado o los
solvers anteriores.

## Base de trabajo

Se parte de las [rutas](../docs/rutas-fabricacion.md), el
[diseño de estudio](../docs/diseno-fabricacion-estudio.md) y los
[cálculos de rigidez](../docs/rigidez-amarres.md). Se mantienen los materiales,
tratamientos y fronteras de proceso documentados. Los útiles sin adoptar son
candidatos que revisar, no soluciones de partida ya demostradas.

Los STEP y F3D que se usarán son los cuatro diseños de la
[base CAD de operaciones](../data/cad/README.md#base-para-las-operaciones-de-mecanizado):
preforma y objetivo final de cada pieza. No seleccionar una revisión por su
nombre de archivo o por el documento activo en Fusion. Las mallas de la
culata anterior no se atribuyen al objetivo de estudio con radios.

Antes de usar resultados derivados se comprueban sus huellas con
`scripts/consultar_json.py vigencia ARCHIVO`. Una discrepancia se revisa antes
de reutilizar la cifra; no se actualiza una huella sin ejecutar su cálculo.

## Intenciones para resolver lo que falta

El punto de partida está en las
[mediciones de Fusion](../data/fabricacion/mediciones-cad-operaciones-fusion.json)
y en los [casos de comprobación](../data/fabricacion/casos-comprobacion-amarres.json).
Estos registros distinguen comprobación geométrica de capacidad del amarre.
Se revisan sus entradas antes de reutilizarlos; no se repiten mediciones ya
suficientes salvo cambio de geometría o duda concreta sobre su alcance.

1. **Resolver la transferencia de referencias de culata.** Identificar por
   función las caras de cierre superior y su relación con el plano inferior,
   los laterales y los ocho conjuntos de guía y caja. Una cota o una caja
   envolvente no identifican esa función. Completar `CUL-APOYO-CIERRES` con
   caras, puntos, normales, huellas completas y espacio exterior para el
   apoyo. Relacionar los contactos con el estado real de la pieza en cada
   transferencia. Si esas caras no permiten el montaje, proponer otra
   localización concreta y comprobar su geometría antes de usarla en la ruta.
   CUL-5 y CUL-6 no recibirán operaciones por su aspecto: identificar su
   función cuando sea necesaria o mantener su exclusión del mecanizado de
   entrega, justificando qué controles y limpieza siguen correspondiendo.
2. **Demostrar los conductos del cigüeñal con sus tolerancias.** Partir de
   las bocas e intersecciones nominales registradas y estudiar las variaciones
   de diámetro, entrada, dirección y profundidad que exige la ruta. Definir
   el método para cubrir la envolvente tolerada, sus extremos y posibles
   combinaciones críticas; un muestreo nominal no prueba el intervalo.
   Registrar comunicación, salida y ligamentos relevantes con criterios del
   documento dueño. Una tolerancia o requisito ausente se identifica y se
   consulta, sin inventar un valor para completar el cálculo.
3. **Definir desbarbado, limpieza y comprobación interior.** Seleccionar un
   método aplicable a las bocas e intersecciones concretas, con acceso,
   herramienta o equipo, secuencia y forma de comprobar retirada de rebabas
   y residuos. La [cita de desbarbado](../data/emplazamiento/fuentes/planificacion-procesos/desbarbado-conductos/cita-permitida-2026-10-28.json)
   conserva candidatos y límites; no demuestra una solución adoptada.
   Exigir evidencia que cubra el diámetro tolerado y la intersección oblicua,
   o proponer una alternativa justificada. Precisar qué permite definir el
   proceso académico y qué requeriría cualificación física, sin atribuir
   ensayos realizados. Mantener el punto de retención antes de inducción
   mientras la liberación siga sin fundamento suficiente.
4. **Pasar de categorías de catálogo a candidatos de corte justificables.**
   Resolver qué condición e intervalo de material sustentan cada selección.
   Las [citas de corte](../data/emplazamiento/fuentes/planificacion-procesos/corte-recomendaciones/cita-permitida-2026-10-28.json)
   no acreditan la dureza de suministro. Si falta el dato de lote, estudiar
   si un intervalo documentado y una hipótesis explícita permiten una
   estimación preliminar, conservando su sensibilidad y límite de uso.
   No exigir un certificado inexistente como única vía ni convertir la
   dureza nominal de catálogo en un dato medido. Completar herramientas,
   portaherramientas, parámetros y límites de máquina antes de derivar cargas.
5. **Completar la cobertura mecánica de todas las operaciones.** Usar los
   cinco casos existentes como punto de partida, no como prueba de que toda
   la ruta está cubierta. Relacionar cada operación y amarre con un caso o
   justificar su agrupación. Completar cargas, precargas, contactos,
   posiciones críticas, propiedades, incertidumbre, salidas y aceptación.
   Las geometrías aceptadas del apoyo inferior y de las V no sustituyen
   equilibrio, presión, flexión, torsión, ovalización ni deformación local.
   Dejar los cálculos posteriores preparados para ejecutarse sin decisiones
   físicas esenciales pendientes; no ejecutarlos como parte de este plan.
6. **Obtener tiempos preliminares de la ruta completa.** Estimar mecanizado,
   desbarbado, inducción, rectificado, equilibrado, lavado, controles y
   manipulación según las funciones que correspondan a cada pieza. Separar
   tiempo de pieza, ocupación de recurso y preparación o ciclo por lote;
   distinguir operaciones simultáneas de las secuenciales. Documentar bases,
   incertidumbres y dependencias de comprobación. Los tiempos condicionados
   se entregan como estimaciones candidatas y no como entradas adoptadas de
   la simulación.

Las intenciones se resuelven en ese orden de dependencia, permitiendo avanzar
en operaciones independientes. Ante una decisión operativa, consultar al
usuario si se deben buscar fuentes que la ratifiquen. Una consulta debe
plantear la alternativa concreta, la evidencia disponible y la consecuencia
para el cierre; no repetir preguntas sobre decisiones ya autorizadas.

## Herramientas que se quieren usar

- **Autodesk Fusion mediante su MCP:** identificar preforma, entrega y estados
  relevantes, superficies, referencias y accesos. Comprobar cuerpo y revisión
  antes de medir. No sobrescribir los originales ni cambiar geometría como
  parte de una consulta.
- **CoroPlus ToolGuide:** consultar herramientas y condiciones de corte para
  los materiales y operaciones del caso. Guardar selección de material,
  condición, parámetros introducidos, recomendaciones y fuente.
- **CoroPlus Tool Library con Fusion:** contrastar conjuntos de herramienta y
  portaherramientas. Comprobar acceso y compatibilidad de la integración;
  para torneado no dar por hecha la importación. Si hace falta definición
  manual, conservar dimensiones y referencia del fabricante y comprobarla
  en Fusion.
- **Fuentes técnicas de fabricante y cálculos reproducibles en Python:**
  completar datos y estimar fuerzas, potencia y tiempos. Python se ejecuta con
  `scripts/uv.ps1` o `scripts/uv.sh` y `--locked`.

Al empezar se comprueban conexiones, sesión y funciones disponibles. El inicio
de sesión o una verificación los completa el usuario. No se confunde un
complemento instalado con una sesión operativa. Si falta acceso, se declara
qué dato impide obtener; no se inventa una consulta ni se da por terminado el
trabajo dependiente. Las fuentes públicas pueden completar una ficha cuando
proporcionen la evidencia necesaria y su procedencia quede registrada.

## Orden del trabajo

1. **Relacionar operaciones y CAD.** Recorrer las dos rutas completas,
   distinguir operación, amarre y bloque de proceso, e identificar superficies,
   precedencias, referencias, material inicial y requisito de salida. Registrar
   mediciones nuevas con documento, cuerpo y revisión de Fusion.
2. **Elegir candidatos de proceso.** Proponer clase de máquina, herramienta,
   plaquita cuando corresponda, portaherramientas y condiciones de corte.
   Comprobar material, dureza usada, dimensiones, recorridos, velocidades,
   potencia y acceso. Una variante de catálogo no acredita la dureza del
   suministro. Sin equivalencia exacta, justificar el intervalo de mecanizado
   o identificar el dato que impide seleccionar.
3. **Definir sujeción y cargas.** Vincular apoyos y aprietes con el estado
   de la pieza y el corte. Estimar fuerzas y momentos a partir de los candidatos
   de proceso, conservando incertidumbre y procedencia. Contrastar hipótesis
   anteriores, sin cambiarlas silenciosamente ni reducir cargas para cumplir.
4. **Cerrar los casos de comprobación.** Para cada amarre definir estado de
   pieza, contactos, precarga y corte, posiciones y sentidos críticos, magnitudes
   de salida, presupuesto de error y criterio de aceptación. Separar lo que
   resuelve un modelo sencillo de lo que necesita FEM. Justificar cualquier
   agrupación de operaciones o estaciones; no extender un caso por semejanza.
5. **Preparar la estimación de tiempos.** Desglosar corte, auxiliares, cambios
   de herramienta, carga, descarga, control y preparación por lote. Identificar
   condiciones sujetas al resultado de las comprobaciones e incertidumbres
   que puedan cambiar el ciclo o el recurso necesario.

Las fichas recogerán ambas piezas. En culata, los casos cubrirán planos y
referencias, guías y cajas, deformación local y contacto. En cigüeñal, flexión,
torsión, posición de ejes y fase, ovalización y configuración de apoyos. Deben
relacionar deformación bajo mecanizado y descarga con la característica que
se compara, no limitarse a un desplazamiento máximo.

## Qué se entrega y cuándo queda definido

Las fichas se incorporan a [rutas-fabricacion.md](../docs/rutas-fabricacion.md),
sin crear un segundo relato de la secuencia. Requisitos y nominales siguen
en su documento dueño. Los nuevos datos numéricos y fuentes se guardan una
sola vez en `data/fabricacion/` y `data/emplazamiento/fuentes/`; las fichas los
enlazan. Las salidas derivadas conservan entradas y huellas del cálculo.

La revisión final comprobará lo siguiente:

- Cada operación de ambas rutas tiene una ficha con identificador, bloque,
  superficies y requisitos enlazados, estado de entrada y salida,
  precedencias, referencias, amarre, máquina candidata, herramienta,
  portaherramientas, condiciones y controles. Se justifica qué campos no
  corresponden en operaciones auxiliares o tratamientos. Una función excluida tiene
  motivo explícito y no reaparece como operación supuesta en los tiempos.
- Los cierres de culata y las envolventes de conductos tienen una conclusión
  sustentada. El desbarbado y la comprobación interior tienen una propuesta
  aplicable y evidencia suficiente para el nivel de definición del estudio.
  No basta cambiar un bloqueo de nombre ni dejarlo como nota al pie.
- Cada amarre tiene casos ejecutables o una agrupación justificada: entradas
  numéricas con unidades y procedencia, geometría y estado, cargas y sentidos,
  contactos y precarga, método, magnitudes de salida, presupuesto de error y
  criterio de aceptación. Cuando corresponda FEM, quedan definidos modelo,
  comprobación de equilibrio, contacto, refinamiento y sensibilidad, con
  medios disponibles comprobados; su solución sigue fuera de este encargo.
- Cada operación tiene un tiempo preliminar reproducible o una estimación
  documentada con sus componentes, base por pieza o lote e incertidumbre.
  Los totales respetan precedencias, simultaneidad y ocupación de recursos,
  y permiten identificar qué comprobación condiciona cada cifra.
- Las fichas, mediciones, casos y cálculos se enlazan sin duplicar valores ni
  contradecir requisitos. Las salidas recalculadas conservan entradas y
  huellas. Se distingue en cada conclusión lo verificado, lo propuesto y lo
  pendiente de comprobación antes de adoptar condiciones para la planta.

La definición queda cerrada cuando se cumplen esos puntos. Una lista de
faltantes es un diagnóstico, no ese cierre. Los resultados mecánicos aún no
calculados pueden quedar para el encargo siguiente si sus casos están
completamente definidos; un dato esencial ausente no puede trasladarse como
si fuera únicamente un cálculo pendiente.

Si un dato inaccesible impide definir un caso necesario, se propone una
reformulación concreta y se consulta al usuario antes de alterar material,
requisitos o frontera acordados. No se trasladará esa dependencia como una
operación válida al modelo de planta.

## Fuera de este encargo

No se ejecuta FEM ni se crean nuevas mallas. Si un caso requiere FEM, se deja
definido para el siguiente cálculo con entradas, salidas y criterio de
aceptación, y se comprueban los medios para resolverlo. ANSYS y CalculiX se
consideran entonces según funciones, licencia y memoria disponibles; no se
prescribe continuar con las mallas existentes.

No se genera un programa de producción CAM, no se diseña el motor en servicio
ni se atribuyen ensayos físicos o cualificación industrial. No se inicia la
simulación de planta ni se edita la memoria. Este archivo se retira cuando su
encargo esté incorporado a los documentos y datos que lo cumplen.
