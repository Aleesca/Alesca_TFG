# Intenciones para definir la geometría de las tres preformas

Quiero saber qué aspecto y qué dimensiones tiene cada pieza **cuando la recibimos del proveedor,
antes de nuestro primer corte**. Si la culata ya trae un conducto, quiero poder explicar cómo se
formó. Si un agujero lo hacemos nosotros, quiero encontrar material en ese punto del bruto. Y si
una zona llega prácticamente acabada de fundición o de forja, quiero conservarla y justificarlo.

Esta revisión desarrolla la parte geométrica del [plan general](intenciones-almacenes-preformas-mecanizado.md).
Se limita a los tres sólidos de recepción y a su compatibilidad con la entrega y los primeros
amarres. La organización del almacén, las animaciones y los efectos del corte quedan en el otro plan.

## Cómo decidir qué incluir en el bruto

Partir de los [pares de STEP vigentes](../data/cad/README.md) y de las
[fichas de las piezas](../docs/definicion-tecnica-piezas.md). Distinguir tres estados en cada familia.

1. **Al salir del molde o de la estampa.** Identificar la dirección de apertura, la partición,
   los machos o pasadores, los radios y las salidas que explican la forma. Localizar el metal
   de alimentación y la rebaba que habrá que retirar.
2. **Al recibir la pieza.** Precisar qué se ha eliminado, limpiado, tratado o mecanizado fuera
   de la planta. Incluir en el STEP de recepción lo que siga presente y afecte a la geometría,
   al apoyo o al acceso de la herramienta. Justificar cualquier premecanizado del proveedor.
3. **Al entregar la pieza.** Relacionar cada diferencia con la [operación que elimina ese material](../docs/rutas-fabricacion.md).
   Si la ruta no explica una diferencia, dejar identificada la laguna antes de cambiar el sólido.

Quiero una relación por zonas que recoja la función conocida, la sección o cota de entrada y de
entrega, la referencia de medida, el proceso que genera la forma, quién lo realiza y la fuente o
el supuesto que lo respalda. Agrupar rasgos repetidos solo si comparten geometría y proceso.
Los vídeos del plan general ayudan a distinguir etapas. Para fijar radios, ángulos, tolerancias y
sobremateriales hacen falta referencias dimensionales o hipótesis de estudio explícitas.

## Culata · Qué huecos puede traer la fundición

Comparar [PF-CUL-J](../data/cad/estudio/preforma-culata-juntas.step) con
[CUL-E-02](../data/cad/estudio/culata-radios-estudio.step). Se estudia aluminio AlSi7MgCu0.5 T5
fundido por gravedad. La coquilla metálica con machos es la hipótesis de partida.

- **Empezar por `CUL-5` y `CUL-6`.** Las 43 paredes cilíndricas de `CUL-5` conservan eje y diámetro
  nominal en ambos modelos. Reconstruir los huecos por continuidad, bocas y fondos. Una pared
  cilíndrica puede ser solo un tramo de un agujero. Distinguir pasos, fijaciones y conductos
  únicamente cuando se conozca su función.
- **Seccionar el conducto longitudinal de Ø6 mm.** Su pared abarca 539,4 mm en ambos STEP y hay
  material en los dos extremos del eje. Dibujar los cruces laterales y comprobar dónde podría
  sujetarse un macho y por dónde se evacuaría la arena. Si se estudia el taladrado, mostrar el
  acceso de la broca y cómo se resolvería la abertura que dejaría. Mantener abierta la función
  del conducto mientras falte evidencia.
- **Revisar las superficies que sí se cortan.** Contrastar los ocho pasos de guía de Ø3 a Ø6 mm,
  las cajas de asiento, los apoyos parciales de distribución y los planos inferior y de cierre.
  En los laterales, comprobar la reserva sobre toda la huella de las juntas y los discos de apoyo
  B de la [definición lateral adoptada](../docs/diseno-fabricacion-estudio.md#definición-lateral-adoptada-para-la-culata).
  Evitar que una modificación local cierre una comunicación o invada una pared próxima.

## Tapa de culata · Cómo quedan los siete pasos y la junta

Comparar la [preforma inyectada](../data/cad/estudio/preforma-tapa-culata-estudio.step) con la
[tapa de entrega](../data/cad/CAD%20-%20Piezas/Tapa%20Culata.step). Se parte de aluminio
EN AC-46000-D-F inyectado a alta presión.

- Situar la partición y la dirección de extracción respecto de la junta, los nervios y las
  orejetas. Identificar dónde se recortaría el canal de alimentación y si el borde residual
  afectaría a las superficies de apoyo.
- Seccionar los siete pasos que hoy se representan como cilindros de Ø7 mm. Justificar si se
  forman con pasadores, se abren en el recorte o requieren otra preparación. Si hay conicidad,
  definir los diámetros en ambas bocas y comprobar la reserva radial en el lado más desfavorable,
  incluyendo el descentramiento. Verificar que se puede llegar a Ø10 mm con la secuencia prevista.
- Comprobar la reserva axial nominal de 1,5 mm sobre las nueve caras de junta. Revisar espesor
  restante, alabeo y localización con el [presupuesto de reservas de la tapa](../scripts/fabricacion/calcular_reservas_tapa.py).
  Distinguir la cara de apoyo bruta de la que deja el planeado.

## Cigüeñal · Qué deja la estampa y qué crea la herramienta

Comparar el [forjado 42CrMo4 +QT](../data/cad/estudio/preforma-ciguenal-reservas-axiales.step) con
el [cigüeñal de referencia](../data/cad/Ciguenal.step) teniendo en cuenta la concesión de las galerías.

- Proponer la partición de la estampa y revisar la banda de recorte, las salidas y los radios
  de transición en brazos y contrapesos. Justificar qué superficies conservan la piel de forja.
  Comprobar en particular las zonas que hoy se dejan sin reserva.
- Contrastar en sección los cinco apoyos, las cuatro muñequillas excéntricas, los hombros, la
  brida, la nariz y el cono con el [presupuesto de reservas del cigüeñal](../scripts/fabricacion/calcular_reservas_ciguenal.py).
  Separar reserva radial, axial y normal al perfil. Verificar el primer amarre sobre los apoyos
  brutos y la creación de las tres pistas de `OP-20` sin introducir centros en los extremos.
- Conservar material macizo donde se abren las cuatro galerías rectas de `OP-60` y los diez
  agujeros de brida de `OP-110`. Al comprobar el material retirado, usar la
  [ruta de las galerías](../docs/rutas-fabricacion.md#restricción-de-las-galerías). El STEP original
  conserva otro trazado y su diferencia con el bruto no reproduce por sí sola el corte aprobado.

## Cuándo considerar definida cada preforma

Quiero poder abrir el STEP de recepción junto a su objetivo, en milímetros y con las mismas
referencias, y comprobar en secciones dónde sobra material, dónde se conserva la forma y dónde
faltaría material. Si el sólido actual se sostiene, conservarlo. Si requiere cambios, identificar
la revisión propuesta y las zonas afectadas antes de sustituir la referencia vigente.

- Reimportar cada STEP y comprobar que contiene un único sólido válido. Contrastar la entrega
  con el bruto en ambos sentidos para detectar material ausente y localizar el que se retirará.
- Comprobar las reservas locales en las condiciones desfavorables de recepción y amarre según
  el [criterio de diseño](../docs/diseno-fabricacion-estudio.md#criterio-para-dimensionar-las-reservas).
  Un volumen total de material suficiente puede ocultar una falta local.
- Dejar por familia las secciones de control, el origen de las cotas, la correspondencia con
  las operaciones y las dudas que impidan aceptar una zona. Si la solución exige cambiar la
  entrega, el suministro o la ruta, señalar la decisión y sus consecuencias para el plan general.

Las comprobaciones son digitales. La geometría de estudio no acredita la capacidad de un proveedor
ni incluye el diseño constructivo completo del molde, los machos o la estampa.
