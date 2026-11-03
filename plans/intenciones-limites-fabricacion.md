# Cierre de los límites esenciales de las operaciones

## Objetivo y alcance

Revisar las propuestas de culata y cigüeñal que todavía condicionan la ruta:
acceso y tiempo de los laterales, montaje excéntrico, desbarbado y control
interior, receta térmica y tiempo adicional de revenido. Obtener soluciones
de estudio mejor fundamentadas y actualizar sus consecuencias en los tiempos,
sin presentar hipótesis como capacidades comprobadas.

Este archivo planifica el trabajo pendiente; no acredita su ejecución.
La documentación dueña sigue siendo [rutas-fabricacion.md](../docs/rutas-fabricacion.md),
con los límites de adopción del [contexto de fabricación](../docs/contexto-fabricacion.md).
No se pretende cualificar una instalación industrial ni exigir ensayos físicos
inaccesibles para completar una propuesta académica. Una dependencia externa
puede conservarse, pero debe indicar qué conclusión impide y cómo afecta a la ruta.

## Base de trabajo

Reutilizar antes de medir o buscar de nuevo:

- [Operaciones y supuestos](../data/fabricacion/operaciones-estudio.json),
  [tiempos calculados](../data/fabricacion/tiempos-ruta-estudio.json) y
  [script de ruta](../scripts/calcular_ruta_completa.py).
- [Casos de amarre y protocolo](../data/fabricacion/casos-comprobacion-amarres.json),
  [diseño de estudio](../docs/diseno-fabricacion-estudio.md) y
  [rigidez de amarres](../docs/rigidez-amarres.md).
- [Base CAD de operaciones](../data/cad/README.md#base-para-las-operaciones-de-mecanizado),
  [mediciones guardadas](../data/fabricacion/mediciones-cad-operaciones-fusion.json),
  [acceso parcial lateral](../data/fabricacion/acceso-parcial-fresa-esferica-laterales.json)
  y [acceso de la broca](../data/fabricacion/acceso-conjunto-corodrill-861-fusion.json).
- [Soluciones de procesos posteriores](../data/fabricacion/soluciones-procesos-posteriores.json)
  y [envolvente de punta](../data/fabricacion/envolvente-punta-120-fusion.json).

Los cuatro CAD ya tienen comprobación de identidad guardada. Al volver a
usarlos, comprobar documento, cuerpo y revisión mediante MCP Fusion, con
originales sin modificar; no repetir medidas suficientes ni trasladar índices
de caras entre importaciones. Usar ToolGuide y Tool Library para contrastar
herramientas y conjuntos cuando la alternativa cambie, conservando las
consultas válidas y distinguiendo catálogo, transferencia y compatibilidad.
Las búsquedas ratificadoras siguen las autorizaciones aplicables y AGENTS.md.

## Intenciones y criterios de cierre

### 1. Resolver el recorrido de los dos laterales de culata

Desarrollo incorporado como propuesta académica condicionada en
[rutas-fabricacion.md](../docs/rutas-fabricacion.md), con CNC parcial y
continuación EDM conformada, rebajes R6 y destino explícito de adyacentes.
Los [tiempos de la alternativa](../data/fabricacion/tiempos-laterales-desarrollados.json)
y los [casos de amarre](../data/fabricacion/casos-comprobacion-amarres.json)
conservan las hipótesis, el tiempo EDM paramétrico y las dependencias de
adopción. No se presenta el rectangular de referencia como trayectoria ni
el cierre nominal como liberación industrial. Las demás intenciones de
este documento permanecen fuera del encargo de laterales.

### 2. Concretar el montaje y la máquina para muñequillas excéntricas

Desarrollar la propuesta de doble plato excéntrico sincronizado conservando
los extremos y referencias existentes. Representar la preforma y los estados
de cada pasada, la excentricidad, el contrapesado, las lunetas y sus cambios,
la transmisión de par y la liberación de las superficies en corte.

Comprobar el giro completo, las aproximaciones y las envolventes de pieza,
utillaje y herramienta. Estimar las acciones de corte e inercia con masa y
distribución coherentes con cada estado; relacionar las rpm con esas acciones,
la sujeción y el par disponible. No atribuir al torno comparador funciones
excéntricas que no estén demostradas.

Cerrar con máquina comercial contrastada o especificación funcional
justificada, montaje y secuencia utilizables, límites de velocidad y tiempos
revisados. Los casos CIG-EXT, CIG-TOR y CIG-EXC deben representar los montajes
elegidos; no se sustituyen por el caso entre V. Si el concepto falla, formular
una alternativa de proceso sin cambiar los requisitos de pieza.

### 3. Fundamentar el desbarbado, la limpieza y el control interior

Revisar UT-CIG-DEB-01 y el piloto corto ya propuestos antes de sustituirlos.
Concretar área y fuerza efectiva del talón, presión admisible justificada,
resistencia y recepción del filo, entrada excéntrica, barrido y retirada en
las cuatro redes y en toda la ventana de diámetro. La fuerza del muelle en
libre no equivale a la carga de contacto del talón.

Definir qué observa la óptica desde cada boca, foco, contraste, cobertura y
umbral de detección; distinguir cálculo geométrico de evidencia de detección.
Relacionar probetas, inspección y extracción de residuos sin asumir que un
filtro limpio demuestra ausencia de rebaba adherida. Precisar purga,
limpieza de conos, secado y controles anteriores a inducción.

Si el especial no resulta justificable, comparar las alternativas existentes
con las mismas restricciones de acceso y limpieza. COFA-X no cubre por sí
solo el extremo inferior de diámetro; una piedra nominal Ø5 no se supone
introducible por Ø4,95; AFM exige resolver flujo, medio retenido y limpieza.
No añadir tercera boca ni tapón.

Cerrar con método seleccionado, equipo o herramienta funcional, secuencia,
controles y tiempo por red/pieza fundamentados. Explicitar la demostración
externa que aún se necesite y mantener la retención antes de inducción
mientras no exista fundamento para liberar. No repetir la comprobación
completa de conductos salvo que cambie la geometría o se identifique un error.

### 4. Concretar la receta térmica y el término de tiempo R

Revisar las hipótesis existentes de calentamiento, giro, temple,
refrigeración y control, con atención al acceso de inductores y al cambio
de apoyos. Justificar las duraciones añadidas de temple y enfriamiento;
no deducir manipulación segura, HRC o d450 de un tiempo supuesto.

Determinar con fundamento técnico si la receta necesita revenido y, en ese
caso, proponer condiciones, recurso, unidad de carga y duración coherentes
con la inducción localizada y el estado +QT recibido. No fijar R=0 por falta
de datos ni añadir un horno de obtención del +QT. Conservar materiales,
tratamientos y requisitos vigentes; cualquier alternativa que los cambie
debe plantearse al usuario antes de aplicarla.

Relacionar distorsión y retirada local prevista con la reserva de
rectificado, el control de daño térmico y la capa final requerida.
Cerrar con una receta preliminar fundamentada y tiempos desglosados, o
con escenarios térmicos acotados cuya dependencia externa quede identificada.
Si no hay base para acotar R, conservar la expresión parametrizada y explicar
por qué no existe todavía un tiempo completo adoptable.

### 5. Comprobar los amarres afectados y actualizar la ruta completa

Revisar las cargas y contactos de los casos afectados por las soluciones
anteriores, incluidos la transferencia de referencias de culata, el talón
del desbarbador y los apoyos de inducción y rectificado. Resolver con el
modelo más sencillo suficiente equilibrio, separación, deslizamiento,
presión y transmisión de esfuerzos. No confundir esos resultados con
deformación ni con error de pieza tras descarga.

Donde la deformación exija FEM, dejar definido el estado intermedio,
material, contactos, cargas, salidas, cuota de error y comprobaciones de
equilibrio, refinamiento y sensibilidad, según el protocolo existente.
Este plan no encarga ejecutar FEM ni generar mallas; una comprobación
elástica no resuelta se mantiene como limitación, sin declarar capaz el útil.

Actualizar solo las operaciones y casos que cambien, conservando el
fundamento válido. Recalcular la ruta de ambas piezas con corte,
aproximaciones, cambios, manipulación, control y preparación separados.
Revisar si las nuevas secuencias permiten compartir preparaciones y explicitar
esa agrupación; no descontar tiempos por simultaneidad sin definirla.
Separar residencia de pieza, ocupación de recurso, lote, formación de lote
y cualquier término aún parametrizado. Los factores generales de sensibilidad
no cubren una colisión ni sustituyen una entrada ausente.

## Dependencias, entrega y límites

Las intenciones 1 a 4 pueden desarrollarse independientemente. La definición
del método de control interior condiciona la liberación a inducción; la
receta térmica condiciona la reserva y el rectificado. La intención 5 sigue
las propuestas elegidas y debe preceder a cualquier adopción en planta.

Incorporar conclusiones en las fichas de `docs/rutas-fabricacion.md`, datos
y procedencia una sola vez en `data/fabricacion/`, y cálculos en los scripts
correspondientes. Mantener nominales y requisitos en su documento dueño.
Los PDF nuevos se incorporan mediante el gestor de fuentes, no en `data/`.
Ejecutar Python con `scripts/uv.ps1` o `scripts/uv.sh` y `--locked`.

Comprobar cobertura de operaciones y casos, coherencia de entradas y
resultados, sumas, unidades, preparaciones, ocupación por lote,
reproducibilidad y enlaces. No trasladar cifras al modelo de planta mientras
una comprobación esencial impida su adopción. No editar la memoria `.tex`,
generar CAM de producción ni iniciar simulación de planta.

Retirar este plan cuando sus intenciones queden incorporadas en los
documentos, datos y cálculos dueños. El cierre debe distinguir lo comprobado,
la propuesta condicionada y las dependencias externas restantes; no basta
repetir la lista de faltantes ni prometer una validación industrial futura.
