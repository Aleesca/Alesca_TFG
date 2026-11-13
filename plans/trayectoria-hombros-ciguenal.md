# Definir la generación de los hombros de las muñequillas

## Objetivo y alcance

Definir y justificar, con los medios digitales del TFG, una herramienta y una
secuencia de mecanizado que formen los dos hombros y el acuerdo de cada una de
las cuatro muñequillas. La solución debe partir del material disponible,
conservar la geometría de entrega y la reserva necesaria para inducción y
rectificado, y poder incorporarse a la ruta y al balance de estudio.

Trabajar sobre M1 → M4 → M2 → M3 y sus ocho hombros. Analizar los apoyos
principales o la transición CIG-02E solo en la medida en que condicionen el
acceso, las referencias o el cambio de operación. No modificar la geometría
de entrega ni redactar la memoria como parte de este encargo.

## Punto de partida

La [ruta de fabricación](../docs/rutas-fabricacion.md#desarrollo-pendiente-del-montaje-excéntrico-cig-02m)
reúne la secuencia y sus límites. Los modelos de entrada, estados y objetivo
están en `data/cad/estudio/`; las rutas `.json` siguientes son identificadores
del almacén canónico, no archivos que deban recrearse:

- `data/fabricacion/resultados/sombras-hombros-estados.json`: en H0 hay
  222,011449 mm³ en cada una de las ocho sombras y los estados ideales las
  eliminan progresivamente hasta H4. Eso no describe por sí mismo el corte.
- `data/fabricacion/resultados/ascenso-hombros-ciguenal.json`: en las poses
  muestreadas la plaquita intersecta el estado previsto 0,004563 mm³ a
  32,7438°. La resta de posiciones discretas de la plaquita completa en un
  hombro deja 218,186188 mm³ de sombra; no equivale al barrido continuo del
  filo activo ni cuantifica por sí sola todo el material que podría retirar.
- `data/fabricacion/geometria-montaje-excentrico-fusion.json`: contiene la
  geometría de estudio, las poses y los límites del montaje. Confrontar sus
  condiciones con los STEP actuales; no reutilizar índices de caras ni
  presentar resultados de otra geometría como si se hubieran recalculado.

El cilindro de muñequilla se premecaniza hasta Ø60,6 mm para conservar una
reserva radial nominal de 0,30 mm hasta Ø60,0. El rectificado de estudio no
tiene asignada la retirada de la sombra ni la generación completa del hombro.
Las comprobaciones anteriores delimitan un problema geométrico; no obligan
a conservar la trayectoria o herramienta que lo originó.

## Intenciones de trabajo

1. **Definir el material y el perfil que debe entregar cada operación.** En
   Fusion, contrastar los STEP actuales de entrada y objetivo con los estados
   sucesivos. Separar la sombra ya identificada, el material restante junto a
   la cara del hombro y la reserva del acuerdo. Determinar qué superficies y
   sobreespesores debe dejar el premecanizado, incluidos los acuerdos, para
   que el acabado pueda obtener la forma final. Registrar por hombro los
   volúmenes o perfiles relevantes y las tolerancias numéricas utilizadas.

2. **Proponer alternativas de corte.** Evaluar primero si el conjunto actual
   puede resolver el perfil mediante una secuencia o orientación distinta.
   Si no lo consigue, estudiar herramientas comerciales, portaherramientas o
   una operación complementaria apropiados para el acceso; usar CoroPlus
   ToolGuide y Tool Library cuando aporten datos de la referencia considerada.
   Comparar su geometría, sentido de corte, radios, alcance, compatibilidad
   con M-R1 y condiciones de trabajo. No dar por equivalente una plaquita de
   otro radio, calidad o asiento sin comprobarlo. Consultar al usuario si desea
   buscar fuentes que ratifiquen las decisiones operativas que se planteen.

3. **Construir y comprobar la trayectoria elegida.** Modelar la entrada, las
   pasadas, los enlaces, el retroceso y los cambios de orientación o de
   herramienta. En Fusion, contrastar el material intermedio con el barrido
   del filo activo y comprobar por separado plaquita, portaherramientas,
   pieza, anillos y estación. Demostrar qué material se retira y qué queda,
   sin invadir la geometría que deba conservarse. Distinguir claramente un
   barrido continuo de un muestreo discreto y acotar los huecos y tolerancias
   del método. Extender la comprobación a los dos lados de las cuatro
   muñequillas y a la secuencia completa, sin presumir simetría.

4. **Integrar la solución en el proceso.** Precisar qué parte ejecuta CIG-02M
   y cuál corresponde, si procede, a otra operación; verificar que inducción
   y rectificado reciben el material y las referencias previstos. Recalcular
   corte, auxiliares, cambios y preparación afectados sin contar dos veces
   recorridos ya incluidos; propagar los efectos al recuento de puestos y a la
   implantación solo donde corresponda. Identificar hipótesis de herramienta,
   máquina y tiempos como datos de estudio.

5. **Cerrar la decisión.** Comprobar la coherencia entre CAD, cálculos,
   resultados y documentos dueños. Registrar la solución o, si ninguna
   alternativa resulta compatible, el impedimento concreto y la evidencia que
   lo sustenta. Actualizar `docs/rutas-fabricacion.md` y los demás documentos o
   datos afectados; retirar este plan cuando su contenido esté incorporado.

## Forma de trabajo y resultado esperado

Completar una intención o unidad coherente antes de pasar a la siguiente. Para
cada tarea principal, iniciar una ronda nueva de los modelos solicitados por
el usuario para revisión técnica y búsqueda; no reutilizar un subagente de la
tarea anterior. Contrastar sus aportaciones con los datos del proyecto y usar
el MCP de Fusion para la geometría del cigüeñal. Ajustar la profundidad de las
comprobaciones a las capacidades del TFG: una hipótesis bien identificada o
un límite concreto pueden formar parte de la solución de estudio.

El resultado será una trayectoria y herramienta justificadas con sus estados
de material y tiempos, o una conclusión precisa de por qué las alternativas
analizadas no resuelven la geometría. No atribuir a una comprobación digital
más alcance del que tiene ni convertir la ausencia de ensayos de taller en un
requisito automático para completar el TFG.
