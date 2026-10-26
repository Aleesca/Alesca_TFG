# Rutas preliminares de culata y cigüeñal

Estas rutas desarrollan los bloques de la [organización espacial](distribucion-planta.md).
Son recorridos funcionales candidatos, sin tiempos, dotación de equipos,
capacidades de espera ni dimensiones de puestos. Cada bloque puede contener
varias operaciones y amarres; una flecha no representa un transportador elegido.

## Base del caso

La [frontera de trabajo](frontera-de-trabajo.md) mantiene el mecanizado y el
control de ambas familias con sus auxiliares. Montaje y ensayo del motor
quedan fuera de esta fase; la salida conserva una interfaz futura con ellos.

El [documento del caso](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md),
apartados de materiales y tratamientos, registra las decisiones del usuario:

- **Culata:** cuerpo de AlSi7MgCu0.5 T5 fundido por gravedad y recibido en esa
  condición. Se mecanizan cuerpo y alojamientos; no se instalan asientos,
  guías, válvulas, levas, tapa ni colector. Fundición y condición térmica de
  entrada pertenecen al proveedor.
- **Cigüeñal:** preforma forjada de 42CrMo4 +QT recibida del proveedor.
  Inducción localizada dentro de planta después del mecanizado previo y
  antes del rectificado final, con controles asociados. Nitrocarburizado y
  rolado quedan fuera del BASE. No se añade un horno para obtener el +QT.

Los identificadores CUL y CIG remiten a los bloques de
[producción preliminar](../data/emplazamiento/produccion-preliminar.json).
Ese archivo registra una línea final dedicada de lavado individual para
culata y otra por lotes para cigüeñal. No se transfieren aquí sus referencias
de máquinas como equipos seleccionados ni sus hipótesis como capacidad probada.

**Estado de las secuencias:** se conservan las funciones aceptadas. El orden
interno de mecanizados, la situación de controles intermedios y las posiciones
de espera son propuestas revisables. No se ha analizado de nuevo la geometría
CAD ni se deducen de ella superficies, galerías o tolerancias que falten.

## Culata

```mermaid
flowchart TD
    R[Recepción: identificación y comprobación de preforma] --> A{¿Entrada liberada?}
    A -- Sí --> S[Almacén de preformas de culata]
    A -- No o pendiente --> Q[Retención de recepción]
    Q -. Solo tras aceptación .-> S
    S --> C[CUL-01: referencias, amarres y mecanizado del cuerpo]
    C --> D[CUL-02: desbarbado, integrado o dedicado]
    D --> W[Espera candidata antes del lavado]
    W --> L[CUL-03: lavado individual, aclarado y secado]
    L --> K[CUL-04: control de liberación e identificación]
    K --> B{¿Conforme y liberada?}
    B -- Sí --> P[Protección y bastidor de producto terminado]
    P --> E[Almacén de terminado y expedición]
    B -- No o pendiente --> N[Retención de calidad junto a detección]
    N --> J[Decisión de calidad: aceptar, recuperar o rechazar]
    J -. Recuperación autorizada .-> U[Punto de reincorporación y controles por definir]
    J -. Aceptación documentada sin recuperación .-> B
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

Los controles intermedios que se definan dentro de CUL-01 pueden derivar
material a retención antes del lavado; el diagrama no impone esperar al final
para detectar una desviación. El retorno discontinuo representa una posibilidad
sujeta a decisión, sin tasa de recuperación ni autorización automática.

| Bloque o interfaz | Operaciones candidatas y precedencia | Control o dato pendiente |
| --- | --- | --- |
| Recepción y preformas | Identificar lote, material, condición de entrega y estado; abastecer solo material liberado | Criterios de aceptación de la preforma, documentación de proveedor y características que se verifican a la recepción |
| CUL-01 | Establecer referencias y amarres; mecanizar caras, alojamientos, taladros y pasos según el plano que se defina | Desglose y orden de caras/amarres, sobrematerial, accesos, tolerancias y controles durante el mecanizado; no se prescribe un número de centros |
| CUL-02 | Eliminar rebabas producidas antes de liberar el cuerpo; puede integrarse en mecanizado o lavado si el proceso lo permite | Características críticas, acceso a conductos y comprobación de rebabas; una función integrada no crea otra estación por defecto |
| CUL-03 | Lavado individual final, aclarado y secado después de las operaciones que generen contaminación | Especificación de limpieza y secado, método de verificación, útil y equipo compatible; lavados intermedios solo si el proceso los necesita |
| CUL-04 | Verificar requisitos definidos para el cuerpo, identificar y liberar; colocar en bastidor sin perder protección | Plan de control dimensional y de limpieza; si se requiere estanqueidad del cuerpo, definir superficies de sellado, prueba y medios antes de añadir estación |
| Salida | Proteger, almacenar por estado y preparar expedición o futura entrega | Conservación, embalaje, identificación y condición de entrega a la etapa externa que instalará asientos y guías |

Una comprobación de estanqueidad no se da por definida por aparecer en una
línea industrial de referencia. Tampoco se añaden mecanizados posteriores
al montaje de asientos y guías dentro de esta planta: esa instalación está
fuera de su frontera y su interfaz de entrega sigue por especificar.

## Cigüeñal

```mermaid
flowchart TD
    R[Recepción: identificación de forjado y condición +QT] --> A{¿Entrada liberada?}
    A -- Sí --> S[Almacén de preformas de cigüeñal]
    A -- No o pendiente --> Q[Retención de recepción]
    Q -. Solo tras aceptación .-> S
    S --> C[CIG-01: referencias, centrado y extremos]
    C --> M[CIG-02: torneado o fresado y taladrado de aceite]
    M --> D[Desbarbado local; limpieza previa si procede]
    D --> I[CIG-03: inducción localizada y temple; refrigeración y controles]
    I --> H{¿Apto para acabado?}
    H -- Sí --> G[CIG-04: rectificado final y control pertinente]
    G --> B[CIG-05: medida de desequilibrio y corrección autorizada]
    B --> F[Espera candidata de formación de lote]
    F --> L[CIG-06: lavado por lotes, aclarado y secado]
    L --> K[CIG-07: control de liberación e identificación]
    K --> V{¿Conforme y liberado?}
    V -- Sí --> P[Protección, bastidor, almacén de terminado y expedición]
    H -- No o pendiente --> N[Retención de calidad]
    V -- No o pendiente --> N
    N --> J[Decisión de calidad y destino autorizado]
    J -. Recuperación autorizada .-> U[Punto de reincorporación según defecto y capa residual]
    J -. Aceptación documentada .-> T[Continuación por el punto habilitado de la ruta]
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

Calidad deberá fijar el punto autorizado de reincorporación y las
comprobaciones que se repiten. Una pieza retenida tras el control final no
vuelve obligatoriamente al control de inducción: su reincorporación depende
de la decisión documentada. Los controles intermedios
de CIG-01, CIG-02, CIG-04 y CIG-05 pueden detener el avance sin esperar al final.

| Bloque o interfaz | Operaciones candidatas y precedencia | Control o dato pendiente |
| --- | --- | --- |
| Recepción y preformas | Comprobar identidad, condición +QT y documentación del forjado; liberar antes de abastecer | Estado del bruto, sobrematerial, defectos admisibles y trazabilidad de suministro |
| CIG-01 | Preparar referencias, centros y extremos necesarios para los amarres posteriores | Superficies de referencia, secuencia de extremos y control; no se deducen solo de una longitud nominal |
| CIG-02 | Desbaste/conformado por torneado o fresado; taladrado de aceite y desbarbado local antes del acabado | Trayectorias, orden entre mecanizados y taladros, accesibilidad, limpieza de galerías y controles; son funciones distintas, sin sumar capacidades como un único recurso |
| CIG-03 | Inducción y temple localizados después del mecanizado previo y antes del rectificado final; refrigeración y controles asociados | Zonas, receta, limpieza previa, eventual revenido, dureza/capa, fisuras y deformación; método y frecuencia de ensayos, sin suponer que todo ensayo se realiza sobre cada pieza |
| CIG-04 | Rectificar las superficies funcionales definidas; conservar capa residual y controlar el resultado | Sobrematerial tras inducción, referencias, superficies, tolerancias, muelas y control; no se añaden enderezado o superacabado como operaciones aprobadas |
| CIG-05 | Medir desequilibrio; corregir solo en zonas y límites permitidos; volver a verificar cuando haya corrección | Tolerancia, apoyo y amarre, método de corrección, virutas y comprobaciones posteriores; medida y corrección pueden estar integradas |
| CIG-06 | Agrupar piezas para el lavado final por lotes, aclarar, secar y descargar hacia el control | Formación de lote, unidades de carga, limpieza de galerías, secado y protección; no confundir espera de lote con duración del lavado |
| CIG-07 y salida | Control de liberación, identificación, protección y bastidor; almacén de terminado y expedición | Plan final dimensional, de limpieza y demás requisitos; no duplicar controles de inducción o rectificado ya integrados |

El lavado final se propone después de la corrección de equilibrado para no
considerar limpia una pieza sobre la que aún se retira material. Debe
comprobarse que la condición previa permita medir y corregir; si exige una
limpieza intermedia, esta tendrá su propia función y no sustituirá sin
justificación el lavado final. No se adopta como universal la secuencia
completa de un fabricante.

## Esperas, calidad y retornos comunes

| Punto candidato | Motivo funcional | Regla propuesta y pendiente |
| --- | --- | --- |
| Recepción pendiente | Documentación, identificación o inspección sin resolver | Retener separado de preformas liberadas; la devolución al proveedor se decide fuera del flujo disponible |
| Entrada de cada familia | Abastecimiento y desacoplamiento de la logística | Posiciones identificadas por familia; capacidad y prioridad por definir |
| Entre bloques | Diferencias de ciclo, transferencia, avería o control | Dibujar posiciones cuando se conozcan operaciones; no crear un buffer obligatorio tras cada máquina |
| Antes y después de inducción | Disponibilidad del proceso, condición térmica y autorización para acabar | Tiempo y condiciones de manipulación por especificar; no fijar una espera de enfriamiento arbitraria |
| Antes y después del lavado | Disponibilidad del lavado, formación de lote en cigüeñal y recepción de la descarga | Distinguir pieza sucia de limpia y proteger la salida; tamaños de espera sin dimensionar |
| Retención de calidad | Resultado no conforme o pendiente de decisión | Identificación, bloqueo del consumo/expedición y decisión documentada; posiciones locales o recinto común según defecto y manutención |
| Producto terminado | Pieza liberada pendiente de pedido o entrega | Conservar protección y estado; sin mezclar pendiente de control con disponible |

La recuperación solo se dibuja como posibilidad. Faltan catálogo de defectos,
criterios de aceptación, operaciones permitidas y verificación posterior; no
hay porcentajes de rechazo, tiempos de decisión ni rutas de reparación adoptados.
Una corrección de desequilibrio prevista dentro del proceso se distingue de
la recuperación de una pieza retenida. El rechazo se segrega y recibe un
destino autorizado; no se trata automáticamente como viruta de mecanizado.

## Fuentes y límites

Las decisiones de materiales y tratamientos se consultan en el documento del
caso; los bloques y lavados aceptados, en producción preliminar. Aquí no se
recalculan sus magnitudes: se utilizan sus funciones y decisiones del caso,
sin presentar sus hipótesis numéricas como capacidad o encaje acreditados.

Los precedentes de JLR y GROB y su alcance están en el
[catálogo inicial](../data/emplazamiento/fuentes/distribucion-planta/fuentes.json).
Respaldan estudiar mecanizado, lavado y control dentro de cada familia, pero
no transfieren geometría, ciclo ni estaciones al caso. En particular, la
instalación de asientos/guías del ejemplo GROB queda fuera de nuestra ruta.

Se contrastan además cuatro fuentes primarias, abiertas el 2026-10-26. Las
copias, citas y localizadores se conservan en
[rutas-fuentes.json](../data/emplazamiento/fuentes/distribucion-planta/rutas-fuentes.json).

| Fuente y pasaje | Aportación al recorrido | Límite de la aplicación |
| --- | --- | --- |
| [Menon, Machine Shop](https://www.menon.in/machinshop.html), Features | Declara líneas de culata, taladrado robotizado y lavado, además de carga/descarga automatizada | La página reúne culatas y bloques; no permite asignar todos sus taladros a nuestra culata ni copiar sus capacidades |
| [IIC, Cylinder Head Manufacturing and Assembly](https://www.oemsupplier.com/project/cylinder-head-manufacturing-and-assembly/), recepción, mecanizado, inspección y limpieza | Describe recepción e identificación de fundiciones, varias operaciones de mecanizado, verificación y limpieza de culatas | Incluye ensamblaje y pruebas de otra frontera; no obliga a instalar componentes ni a reproducir su plan de inspección |
| [ALFING, Crankshafts for large engines](https://mafade.alfing.de/en/products/crankshafts/crankshafts-for-large-engines), Mechanical processing y Finishing and assembly | Enumera fresado, torneado, taladrado profundo, desbarbado, rectificado y equilibrado; describe lavado y comprobación de suciedad residual | Son cigüeñales grandes y procesos variables; no se transfieren tamaño, máquinas, dentado o montaje de accesorios al caso |
| [AVL Schrick, The theory behind our expertise](https://www.avl.com/en/locations/avl-schrick-performance-components/theory-behind-our-expertise), Crankshafts | Sitúa tratamiento térmico, incluida inducción, antes de acabados como rectificado y desbarbado | Refuerza una precedencia ya elegida; no acredita la receta del caso ni obliga a incorporar nitruración |

Estas evidencias respaldan las familias de operaciones y la precedencia
tratamiento–acabado. La propuesta de posición relativa de los apoyos y la
comparación I/U siguen siendo razonamientos del diseño; las fuentes no
demuestran su optimalidad. Tampoco cierran el orden de los mecanizados o las
recuperaciones de calidad que continúan pendientes.
