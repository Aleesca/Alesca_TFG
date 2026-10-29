# Intenciones para resolver los bloqueos de proceso más urgentes

## Objetivo

Avanzar en la definición preliminar de desbarbado, limpieza, inducción,
rectificado y equilibrado, y resolver el acceso al acabado de las cajas de
asiento. La prioridad es la liberación de los conductos del cigüeñal, porque
condiciona la continuación hacia inducción. La culata puede estudiarse en
paralelo. Este encargo concreta esas prioridades del
[plan general de operaciones](intenciones-operaciones-mecanizado.md); no lo
sustituye ni declara cerrados sus casos de amarre y tiempos.

La entrega debe distinguir la definición suficiente para el estudio de la
cualificación de una pieza física. No presentar una máquina de referencia,
una simulación geométrica o un dato de catálogo como ensayo realizado.

## Punto de partida y reglas

Usar las [rutas](../docs/rutas-fabricacion.md), el
[diseño de estudio](../docs/diseno-fabricacion-estudio.md), las
[decisiones existentes](../data/fabricacion/decisiones-cierre-operaciones-2026-10-28.json)
y la [base CAD de operaciones](../data/cad/README.md#base-para-las-operaciones-de-mecanizado).
Conservar el material, las tolerancias y la frontera de proceso acordados:
el cigüeñal tiene cuatro redes con dos bocas funcionales, sin acceso auxiliar
ni tapón; el montaje de guías y asientos queda fuera de planta. No modificar
estas condiciones para cerrar una selección de herramienta.

Antes de reutilizar un resultado derivado, comprobar sus huellas con
`scripts/consultar_json.py vigencia ARCHIVO` y resolver las diferencias que
afecten a la conclusión. Usar Fusion mediante su MCP para analizar geometría
de la culata o del cigüeñal: identificar documento, cuerpo y revisión; partir
de las mediciones existentes y repetir solo lo que no cubran. No sobrescribir
los originales. Python se ejecuta con `scripts/uv.ps1` o `scripts/uv.sh` y
`--locked`.

Las búsquedas ya autorizadas sobre estas operaciones pueden completar las
fuentes existentes. Ante nuevas decisiones operativas, consultar al usuario
si desea buscar fuentes que las ratifiquen, sin repetir una autorización ya
concedida. Guardar las fuentes y los pasajes utilizados conforme a las
instrucciones del repositorio. No contactar a fabricantes ni enviarles modelos
sin instrucción expresa del usuario.

## Intenciones prioritarias

### 1. Completar la comprobación de los conductos

Retomar la envolvente tolerada de P-CIG-5-C desde los resultados y límites
registrados en la ruta y la decisión existente. Aclarar las partes aún no
demostradas: el lazo completo de cada boca sobre la cara finita y las
consecuencias geométricas de las intersecciones exteriores identificadas.
Cubrir diámetro, entrada, dirección y profundidad con la punta fija a 140°,
según la decisión ya tomada; no sustituir el intervalo por una comprobación
nominal. Definir y ejecutar las comprobaciones geométricas que falten cuando
la geometría y el método lo permitan.

**Resultado:** para cada red, una conclusión trazable sobre comunicación,
bocas, fondos e interferencias relevantes, con condiciones cubiertas,
criterios, incertidumbre y límites. Si una parte no puede demostrarse,
identificar la geometría y la evidencia concreta que falta; no declarar
liberada la red por tener comunicación nominal.

### 2. Definir desbarbado y comprobación interior

Comparar las soluciones para la intersección oblicua de Ø4,95–5,05 mm y las
dos bocas existentes. Partir de [las fuentes y candidatos registrados](../data/emplazamiento/fuentes/planificacion-procesos/desbarbado-conductos/cita-permitida-2026-10-28.json):
COFA-X, CBD a medida y la sonda VJ-3. Resolver la discrepancia documental
sobre el diámetro mínimo de COFA-X antes de atribuirle cobertura; examinar
otras alternativas si las fuentes justifican su aplicabilidad. Comparar
acceso, recorrido, retirada de rebabas, residuos, efecto sobre las aristas y
posibilidad de comprobarlos. No extrapolar desde un caso de mayor diámetro.

Comprobar la maniobra y el campo de visión de una sonda candidata por ambas
bocas y formular una prueba representativa con defectos conocidos, enfoque y
cobertura de las cuatro intersecciones. La cabida del diámetro de la sonda no
demuestra visibilidad ni detección. Precisar cómo se evacuan y comprueban los
residuos después del desbarbado y antes del tratamiento.

**Resultado:** una secuencia y un candidato fundamentados para el estudio,
con sus límites, datos de herramienta y método de inspección, o una petición
técnica concreta al fabricante preparada para revisión. Definir qué probar en
una pieza o probeta y qué resultado habilitaría la liberación. Mantener la
retención antes de inducción hasta que la arista, la intersección y los
residuos puedan comprobarse; no atribuir una cualificación no realizada.

### 3. Resolver el acabado de las cajas de asiento

Partir de las consultas de [ToolGuide](../data/emplazamiento/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json)
para Ø31 y Ø35. Desarrollar la apertura, la reserva para acabado, el
mandrinado de pared y el fondo anular en el mismo sistema de referencias que
la guía. La consulta de acabado sin exigencia de hombro es solo candidata;
los valores de sobremetal y los tiempos de catálogo no son condiciones
adoptadas. Confrontar la punta R0,2 de las plaquitas propuestas con el R0,08
exterior del diseño, el llano y los accesos reales.

Obtener la geometría del conjunto comercial y del portaherramientas, o
declarar qué dimensión falta, y comprobar en Fusion entrada, recorrido,
colisiones y alcance para las dos familias y el amarre propuesto. Investigar
una herramienta o secuencia alternativa que pueda producir pared, fondo y
radios sin alterar la pieza. La unión interior R0,02 es otra transición, no
un límite inferior de tolerancia del R0,08.

**Resultado:** secuencia y herramientas candidatas con evidencia de acceso
y de cobertura de las superficies, requisitos de ajuste y control de
Ø, coaxialidad, fondo y Ra; si no hay solución acreditable, dejar definido el
dato o contraste de fabricante que la bloquea. No adoptar una herramienta
solo porque ToolGuide devuelve resultados.

## Operaciones posteriores

Una vez precisadas las entradas anteriores, desarrollar para inducción,
rectificado, equilibrado y lavado lo necesario para un proceso preliminar:
estado de entrada, secuencia, recurso candidato, preparación, controles,
aceptación y dependencias. Aprovechar las referencias existentes sin
confundir capacidad publicada con compatibilidad o ciclo de esta pieza.

- **Inducción:** establecer zonas y apoyos, variables de receta y temple,
  eventual revenido, controles y plan de cualificación para 54–58 HRC y
  d450 final ≥2,0 mm. La capa previa del estudio es un presupuesto geométrico,
  no una predicción de tratamiento.
- **Rectificado:** definir referencias tras tratamiento, secuencia de apoyos
  y muñequillas, muela candidata, refrigeración y control de daño y capa;
  respetar la reserva y los requisitos del diseño. Estimar condiciones y
  tiempo solo con una base identificada.
- **Equilibrado:** verificar rotor, apoyo, capacidad e incertidumbre del
  equipo; relacionar planos de medida con las zonas cribadas de corrección,
  su autorización y nueva medida. Mantener la distinción entre equilibrado
  del rotor desnudo y del motor montado.
- **Lavado de ambas piezas:** definir carga, acceso a pasos, limpieza,
  aclarado, drenaje, secado y verificación por extracción y partículas.
  Separar el prelavado que pudiera necesitar el proceso del lavado final y
  distinguir ciclo de pieza, lote y ocupación de equipo. No convertir el caso
  de otra pieza ni su intervalo en una capacidad validada para esta planta.

Proponer estimaciones preliminares de tiempo únicamente donde existan
entradas suficientes, con desglose, hipótesis e incertidumbre. Cuando no las
haya, identificar qué dato o prueba permitiría estimar y continuar con las
operaciones independientes; no asignar un tiempo ficticio.

## Entrega y cierre

Incorporar decisiones y secuencias a [rutas-fabricacion.md](../docs/rutas-fabricacion.md),
mantener requisitos en su documento dueño y guardar mediciones, fuentes y
cálculos en sus ubicaciones existentes. Actualizar los casos afectados sin
duplicar trazas ni cambiar huellas históricas sin recalcular.

El encargo queda cerrado cuando cada prioridad tenga una conclusión
sustentada, una alternativa y criterio de comprobación ejecutable, y los
procesos posteriores tengan una definición y estimación preliminares o un
impedimento concreto con la acción necesaria para resolverlo. Una cualificación
física que no pueda hacerse aquí queda identificada como tal; no se finge una
liberación para terminar el documento. Si resolverla exige cambiar un
requisito o una frontera acordada, presentar la alternativa y consultar al
usuario antes de modificarla. Retirar este archivo cuando el trabajo esté
incorporado a sus documentos y datos dueños.

No editar la memoria ni generar programas CAM de producción o ejecutar FEM
como parte de este encargo.
