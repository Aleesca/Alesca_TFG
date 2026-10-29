# Intenciones para definir operaciones y casos de comprobación

## Para qué

Cerrar la definición preliminar de las operaciones de culata y cigüeñal y
los casos necesarios para comprobar sus amarres antes de adoptar condiciones
y tiempos en la simulación. El alcance y la evidencia exigible están en el
[contexto de fabricación](../docs/contexto-fabricacion.md).

El resultado debe permitir ejecutar comprobaciones concretas y revisar las
operaciones que no cumplan. Este encargo no declara los útiles capaces ni
reanuda el mallado o los solvers anteriores.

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

La definición queda cerrada cuando cada operación tiene una ficha coherente
con el CAD y el proceso propuesto, cada amarre tiene casos y criterios
ejecutables, y se distinguen tiempos estimados y condiciones no adoptadas.
Una lista de faltantes es un diagnóstico, no ese cierre.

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
