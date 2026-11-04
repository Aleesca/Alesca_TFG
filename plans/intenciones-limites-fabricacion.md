# Cierre de los límites esenciales de las operaciones

## Objetivo y alcance

Revisar las propuestas de cigüeñal que todavía condicionan la ruta:
montaje excéntrico, desbarbado y control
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
  [mediciones guardadas](../data/fabricacion/mediciones-cad-operaciones-fusion.json)
  y [acceso de la broca](../data/fabricacion/acceso-conjunto-corodrill-861-fusion.json).
- [Soluciones de procesos posteriores](../data/fabricacion/soluciones-procesos-posteriores.json)
  y [envolvente de punta](../data/fabricacion/envolvente-punta-120-fusion.json).

Los CAD de estudio ya tienen comprobación de identidad guardada. Al volver a
usarlos, comprobar documento, cuerpo y revisión mediante MCP Fusion, con
originales sin modificar; no repetir medidas suficientes ni trasladar índices
de caras entre importaciones. Usar ToolGuide y Tool Library para contrastar
herramientas y conjuntos cuando la alternativa cambie, conservando las
consultas válidas y distinguiendo catálogo, transferencia y compatibilidad.
Las búsquedas ratificadoras siguen las autorizaciones aplicables y AGENTS.md.

## Intenciones y criterios de cierre

### 1. Concretar el montaje y la máquina para muñequillas excéntricas

El cierre de estudio de las áreas A–F está en
[la ruta](../docs/rutas-fabricacion.md#desarrollo-pendiente-del-montaje-excéntrico-cig-02m),
en `geometria-montaje-excentrico-fusion.json` y en
`comprobacion-montaje-excentrico.json`. Conserva los extremos y las
referencias, no cambia los requisitos de pieza y no cualifica máquina,
taller ni el caso elástico.

El contraste comercial del 2026-11-04 está en la ruta. HELLER RFK,
NILES-SIMMONS N20/N30 CM y el fresado en duro quedan por debajo del relevo
de 497,1 mm o no publican la corredera excéntrica de este conjunto. Ninguna
ficha selecciona la máquina. La especificación funcional queda en el cierre
del área E: entre platos ≥900 mm, volteo sobre bancada ≥520 mm y sobre
carro ≥380 mm. No se atribuye al torno comparador.

Sigue abierto el FEM de CIG-EXC. Este plan no lo ejecuta. Antes de
seleccionar máquina, la propuesta de proveedor identifica agarres sin
centros, retirada de huellas, soportes, cargas, sincronismo, envolvente y
curva de par. Los casos CIG-EXT, CIG-TOR y CIG-EXC no se sustituyen por el
caso entre V. Si el concepto falla en esa cualificación, se formula una
alternativa de proceso sin cambiar los requisitos de pieza.

### 2. Fundamentar el desbarbado, la limpieza y el control interior

El método de estudio está en `desbarbado_inspeccion_evacuacion` de
[soluciones de procesos posteriores](../data/fabricacion/soluciones-procesos-posteriores.json),
en CIG-02D, en CIG-DEB y en la ficha de la ruta. UT-CIG-DEB-01 y el piloto
corto se mantienen. El estudio pide un muelle de 40 N constantes en
0,275 mm de retracción. Guía, rozamiento y apoyo del talón no están
definidos, así que esa cifra no es la fuerza de contacto. El calibre y la
probeta juzgarán pared y filo. La entrada retiene el filo, el corte es al
retroceder y la carrera de 4,2 mm cubre las cuatro redes en Ø4,95 y Ø5,05.
La óptica acepta una silueta de 0,15 mm si hay contraste. Una rebaba
adherida fuera de esa silueta no queda detectada en la pieza. Cada sentido
de purga se acepta con 0,385 L recogidos en 10 s, y
el secado con papel seco tras 5 s de aire. La probeta de preparación, el
volumen recogido, la silueta de cada pieza y el papel seco siguen siendo
la condición de entrada a inducción. Este trabajo no los ejecuta. Los 40 s de aire ya
están en el banco, 1014,133 s por pieza. No se añade tercera boca ni tapón.
COFA-X, la piedra Ø5 y AFM siguen fuera del tiempo base. No repetir la
comprobación completa de conductos salvo que cambie la geometría o se
identifique un error.

### 3. Receta térmica y término de tiempo R

La receta vigente está en `induccion` de
[soluciones de procesos posteriores](../data/fabricacion/soluciones-procesos-posteriores.json).
Lo que ese registro fija no se reabre aquí.

El cálculo sigue siendo una pared plana a 10 kHz, 3,587 MW/m² y 13,102 s
por muñón. No cubre acuerdo, boca ni muñón vecino, y no predice HRC ni
d450. Los 17 acuerdos del sólido miden 1,500 mm y el plongée no entra en
ellos. La pieza no pasa a rectificado si la retirada sale de 0,15–0,45 mm.
La profundidad austenizada no acredita d450. No se añade un horno de
obtención del +QT. La probeta física queda fuera de este trabajo. Los
9×10 s de temple y los 180 s de enfriamiento siguen como hipótesis de
tiempo.

El temple de estudio es polímero en agua, con inicio antes de 0,5 s. La
hipótesis de baño del cigüeñal de ejemplo es PAG al 5–10 % y presión de
ducha 0,45±0,05 MPa. Salir en 54–58 HRC no omite el revenido. R sigue
siendo carga, calentamiento, permanencia, enfriamiento y descarga. La
permanencia de ejemplo es de al menos 3.600 s a temperatura, dentro de
150–180 °C en aire. Ovako publica esa banda y no publica permanencia. Ni
0 s ni 7.200 s liberan el ciclo.

El cigüeñal de estudio es de coche. BAZ-2 y FAST-NG publican hasta 0,7 m
y 30 kg, y la caja mide 726,7 mm. La FLEX 1.5 queda descartada: es máquina
de camión, autobús y agricultura. GH y ROCHO QZCH150 siguen como
comparadores. Ninguna ficha selecciona la máquina.

Las búsquedas de temperatura del baño, caudal volumétrico y calentamiento
y enfriamiento de horno dentro de R están cerradas en negativo para las
páginas abiertas. Los parámetros siguen sin cifra; el alcance y las
fuentes están en [la ruta de fabricación](../docs/rutas-fabricacion.md#datos-del-baño-y-del-horno).

### 4. Comprobar los amarres afectados y actualizar la ruta de cigüeñal

Revisar las cargas y contactos de los casos afectados por las soluciones
anteriores. En CIG-DEB el estudio pide 40 N constantes en el talón, sin
área ni presión de contacto y sin mecanismo que produzca esa fuerza.
Siguen abiertos el montaje excéntrico, en lo que la intención 1 deja
fuera de este plan, y los apoyos de inducción y rectificado. La inducción
no tiene máquina seleccionada, así que el apoyo se comprueba sobre el
útil funcional. Resolver con el
modelo más sencillo suficiente equilibrio, separación, deslizamiento,
presión y transmisión de esfuerzos. No confundir esos resultados con
deformación ni con error de pieza tras descarga.

Donde la deformación exija FEM, dejar definido el estado intermedio,
material, contactos, cargas, salidas, cuota de error y comprobaciones de
equilibrio, refinamiento y sensibilidad, según el protocolo existente.
Este plan no encarga ejecutar FEM ni generar mallas; una comprobación
elástica no resuelta se mantiene como limitación, sin declarar capaz el útil.

Actualizar solo las operaciones y casos que cambien, conservando el
fundamento válido. Recalcular la ruta de cigüeñal con corte,
aproximaciones, cambios, manipulación, control y preparación separados.
Revisar si las nuevas secuencias permiten compartir preparaciones y explicitar
esa agrupación; no descontar tiempos por simultaneidad sin definirla.
Separar residencia de pieza, ocupación de recurso, lote, formación de lote
y cualquier término aún parametrizado. Los factores generales de sensibilidad
no cubren una colisión ni sustituyen una entrada ausente.

## Dependencias, entrega y límites

Las intenciones 1 a 3 pueden desarrollarse independientemente. El contraste
comercial del torno excéntrico ya está en la ruta y no selecciona máquina.
La definición del método de control interior condiciona la liberación a
inducción; este trabajo no ejecuta esa probeta. La receta térmica
condiciona la reserva y el rectificado. Las búsquedas de datos de baño y
horno de la intención 3 están resueltas en negativo, con sus límites en
[la ruta de fabricación](../docs/rutas-fabricacion.md#datos-del-baño-y-del-horno).
La intención 4 sigue las propuestas elegidas y debe preceder a cualquier
adopción en planta.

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
