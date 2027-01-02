# PlantaSim

Simulador 3D de la planta de mecanizado e intralogística en NVIDIA Omniverse. Dibuja la nave y el patio con trazado de rayos RTX y reproduce tanto una [jornada entera](#jornada) (24 h con almacenes, muelles y camiones) como el segundo turno de 8 h.

**Nueva simulación** ejecuta el [motor del TFG](../src/simulador/motor.py) a través del [exportador](../scripts/simulacion/exportar_turno.py). Puedes repetir la **Referencia reproducible**, introducir una avería en una máquina o elegir **A996_base**. Laboratorio y mantenimiento usan semillas fijas. A996_base añade la variabilidad de ciclo y los fallos en reloj operativo del contraste de disponibilidad, con la réplica cero de los flujos del piloto. Las tres cadencias se introducen en segundos por pieza. Cada familia recibe las llegadas necesarias para cubrir el horizonte nominal, incluido el margen posterior. Cancelar durante el cálculo detiene el árbol de procesos y conserva el paquete abierto. Cada ejecución se guarda por su huella en `build/plantasim/recursos/<runId>.jsonl.gz`. Solo la preparación de recursos con `--referencia` publica también los accesos iniciales de turno y jornada y los pasillos de la implantación. **Abrir turno** comprueba la huella y exige el mismo modelo de planta.

El paquete v3 separa la ventana visible de la corrida. Los acumulados por estación se restan entre cortes anteriores a los eventos de cada extremo. El WIP se integra por tiempo y su máximo se toma después de agrupar cambios simultáneos. El tiempo de paso incluye el recorrido completo de quienes salen durante la ventana, aunque entraran antes. En Resultados, «–» indica que falta el dato o que no hubo salidas. Los archivos v1 y v2 se leen sin convertirlos.

El contraste con la ley de Little se limita a familias con salidas, inventario sin deriva en cada mitad e igual número de salidas en ambas mitades. Este filtro conservador no demuestra estacionariedad. Se muestra el WIP implícito por caudal y paso medio junto a la media integrada y la deriva. Un guion indica que el contraste no está disponible.

En **Análisis**, las secciones **Resumen**, **Gráficas** y **Puestos** agrupan las tarjetas de familia (paso medio, mediana, P90/P95, WIP y contraste de Little), la energía parcial estimada, el Gantt interactivo (cuello cambiante, personal y laboratorio), las gráficas nativas del turno y el balance de pérdidas por línea, grupo y puesto. Pasa el ratón sobre una familia, grupo o puesto para ver los minutos acumulados por estado. La parada programada se presenta aparte de la reparación correctiva, aunque el corte del núcleo sume ambas. Pulsa un tramo del reparto de un puesto para ir a su primer intervalo, o una barra de la pista temporal para ir al instante elegido. El selector de personal y laboratorio lleva al puesto atendido o a metrología. No asigna los ensayos a una máquina de fabricación.

En **Planta → Mapas 3D** (y en el selector de la barra de estado), puedes superponer sobre la nave abierta el porcentaje de trabajo en la ventana, los minutos de bloqueo, la espera de personal o el mapa diferencial **B − A**. Si la nave estaba cerrada, activar un mapa la abre automáticamente. La escala de color va de cero al 100 % para utilización y de cero al máximo observado para minutos.

En **Planta → Mapa B − A** (o **Simulación → Comparar B − A**), la ejecución abierta es B. Elige un paquete A con la misma geometría y los mismos cortes. La barra de estado permite alternar diferencias de uso en puntos porcentuales y diferencias de bloqueo o espera en minutos. Rojo indica un aumento y azul una disminución. Es la diferencia entre dos trazas individuales. Los intervalos de confianza pertenecen a la campaña.

### Energía parcial estimada

El [balance de ventana](../scripts/simulacion/energia_plantasim.py) aplica las hipótesis de [costes de fabricación](../docs/costes-fabricacion.md) y el [inventario de equipos](../docs/inventario-equipos-comerciales.md). OP-80 cuenta una vez el intervalo térmico de cada cesta. El secado de CUL-03 se resta del comparable de lavado, con suelo cero para el resto. Los centros, tornos y rectificadoras extrapolan la potencia del CNC de referencia en ocupación y reposo durante el resto de la ventana, incluso en paradas. Los extremos combinan la banda de lavado y los servicios auxiliares sobre CNC. No son intervalos estadísticos. El denominador suma las piezas conformes que salen en las tres familias. La cobertura por grupo y los equipos excluidos figuran en `energia_parcial.cobertura`. No incluye transporte, demanda instantánea ni consumos medidos de la instalación.

### Clasificación y salida física

El exportador admite `--desecho-cada 10 12 15` como ejemplo de ensayo periódico para CIG, CUL y TAP respectivamente. Cero desactiva el descarte de una familia. El contador de conformes y los rechazos cambian a la salida física. Una pieza ya clasificada sigue en el WIP mientras viaja. La descomposición del paso incluye todas las salidas físicas. El ensayo se limita al turno porque la reconstrucción de expediciones de la jornada no distingue material rechazado.

### Causas registradas

El núcleo conserva los intervalos de restricción en `causas`. Una fila de puesto explica la espera de asignación, mantenimiento, retención, plaza de salida o cola siguiente. La ficha muestra el motivo, el recurso requerido y la condición de liberación mientras dure. Una fila de cola describe la disponibilidad de transporte y la admisión en destino. Si se desconoce qué entidad concreta impide avanzar, el campo correspondiente queda a nulo. La simultaneidad de dos esperas no demuestra causalidad.

### Cuello cambiante

La pista «Cuello cambiante» aplica el criterio retrospectivo de [Roser, Nakano y Tanaka](https://www.allaboutlean.com/wp-content/uploads/2014/05/2002_Roser_ISS-Detecting-Shifting-Bottlenecks_Preprint.pdf). Cada máquina paralela compite por separado. El trabajo, el reglaje y la intervención efectiva mantienen la actividad. El bloqueo, el tiempo libre y las esperas de personal o técnico la interrumpen. Se comparan las duraciones completas antes de recortar al turno. El naranja señala una sola unidad y el amarillo el solapamiento de líderes, incluidos empates. El salto abre la primera unidad en orden de recurso y número. Los periodos completos y todas las unidades del relevo quedan en `resumen_motor.ventana.actividad`. Es un diagnóstico retrospectivo, sin atribución de aumento de caudal.

## Campañas emparejadas

La pestaña **Experimentos** integra en la propia aplicación dos secciones: **Comparador A/B** (tarjetas de cambio con IC 95 %, tabla estadística, manifiesto y las cinco gráficas nativas: valores por réplica, diferencias e intervalo, distribución de cambios, reparto 100 % por familia y diagrama SMORE) y **Editor A/B** (escenarios A y B agrupados por bloques de ingeniería o en JSON, con plantillas y validación inmediata), además del lanzamiento/cancelación de pares y la exportación directa en CSV y PNG.

Cada escenario describe diferencias sobre `planta.entradas()` con la ley `A996_base`. Para comparar la planta actual con un polivalente adicional, usa `{}` en A y `{"tecnicos":{"poli":3}}` en B. La [lista de parámetros admitidos](../scripts/simulacion/escenarios_plantasim.py) restringe plazas, colas y retenciones a la capacidad instalada. Las alternativas con distinta dotación o composición técnica se evalúan numéricamente. La agenda de la escena mantiene un mecánico, un electricista y dos polivalentes.

```powershell
./scripts/uv.ps1 run --locked --group geometria python scripts/simulacion/campana_plantasim.py A.json B.json --replicas 12
./scripts/uv.ps1 run --locked --group geometria python scripts/simulacion/exportar_turno.py --escenario A.json --replica 0
```

El primer comando mide el segundo turno. Repetirlo con las mismas entradas y revisión recupera los pares completos de `build/plantasim/campanas`. El segundo regenera una réplica con traza. La réplica empieza en cero. Los intervalos t del 95 % se calculan sobre B menos A. Varían los flujos de ciclos y averías por réplica, emparejados por familia y recurso o por unidad. Los intervalos son condicionales a las semillas fijas de laboratorio y mantenimiento. Una misma semilla no garantiza que dos trayectorias consuman cada sorteo en el mismo instante.

## Manejo

- **Tema.** PlantaSim arranca en **Tema oscuro**. En la pestaña **Presentación** puedes elegir **Claro** u **Oscuro** para la sesión. El cambio conserva la cámara, el puesto, el instante del turno y la disposición de los paneles.
- **Cabecera.** La barra de título de la aplicación sustituye a la de Windows. Arrastra su zona libre para mover la ventana o acoplarla a un borde, y haz doble clic en ella para maximizarla. Cada pestaña abre una cinta con las órdenes de una tarea: **Planta** reúne las vistas de nave, del puesto elegido y los mapas 3D; **Logística** los almacenes, el patio, el inventario y las marcas; **Recinto** el laboratorio, los fluidos, el taller, el exterior y las oficinas; **Simulación** la ejecución de casos puntuales, la comparación B − A, la apertura de archivos y la comprobación de contactos; **Análisis** el resumen, las gráficas del turno, el Gantt y el balance de puestos; **Experimentos** el comparador A/B y el editor de escenarios; y **Presentación** las capturas y el tema. Pulsa la pestaña abierta para plegar la cinta. **Archivo** abre y guarda turnos, exporta el balance y la escena USD, y copia el código de ejecución. A la derecha de la cinta está la producción de cada familia.
- **Paneles.** La lista de puestos y la ficha llevan arriba, en su lado exterior, un icono que las pliega. Queda una franja estrecha con el icono para volver a abrirlas. Al pasar el ratón por el borde interior se resalta la línea y el cursor cambia a una flecha doble. Arrastra el borde para ajustar el ancho. En el tema oscuro, los paneles tienen fondo negro. En el claro son blancos y la barra de título sigue oscura. Los colores de estado y la iluminación de la nave se mantienen en ambos temas.
- **Cámara.** En **Planta** y **Cenital**, arrastra con el botón izquierdo para girar en horizontal o cambiar la inclinación. Desde la vertical, arrastra hacia arriba para inclinar la vista. El botón derecho desplaza el encuadre y la rueda cambia el zoom. Vuelve a pulsar la vista para recuperar el encuadre inicial.

- **Puestos.** La lista de la izquierda reúne los 117 por línea. Pulsa el nombre de una línea para plegarla; junto a él se ven sus alertas aunque esté plegada. El buscador admite el nombre o el código de bloque, y **Solo alertas** deja los puestos en parada, bloqueo o espera de personal. También puedes pulsar una máquina en la planta. El número de cada puesto es la unidad del motor más uno y sigue el orden del [plano comercial](../src/distribucion_elegida.py).
- **Vistas.** **Planta** y **Cenital** muestran la nave cerrada. **Abrir nave** retira la envolvente y muestra los rótulos sin perder el ángulo de giro. Vuelve a pulsarlo para recuperar el exterior. **Puesto** acerca la máquina seleccionada en la lista o en el plano. Si vuelves a pulsar **Puesto**, pasas a la siguiente. **Pieza** enseña lo que se trabaja en ella. En **Puesto**, **Ver interior** retira la carcasa de la máquina elegida, incluidas las lavadoras y el horno. Los bancos abiertos carecen de carcasa. Empieza apagado, con la máquina cerrada como en planta. En **Edificio**, elige un piso de SUP-08 para verlo desde arriba o pulsa **Subir** o **Bajar** para recorrer la escalera en primera persona. El recorrido dura cinco segundos por tramo, también con la simulación en pausa. Pulsa un piso para interrumpirlo. La escalera es una propuesta de recorrido sobre el mobiliario del prototipo. Las catorce figuras administrativas teclean, leen, paran o se reúnen en la segunda planta. Son decorativas y quedan fuera del recuento de operarios.
- **Estados.** Cada uno tiene color y forma. El suelo y la baliza de la máquina repiten el color, y la baliza crece en las alertas. La barra inferior cuenta los puestos de cada estado. Pulsa uno para dejar en la lista solo los suyos y repítelo para quitar el filtro.
- **Resultados.** Esta pestaña cambia la escena por el resumen del turno o de la jornada completa, sin depender de la hora que marque el reloj. Arriba van las piezas acabadas, los rechazos, las piezas en curso y el tiempo medio de paso de cada familia. Debajo, cada grupo de máquinas iguales reparte su tiempo entre los estados. Pulsa un grupo para ver sus puestos y un puesto para ir a él. **Más ocupados** ordena cada línea por el tiempo que trabaja y **Tabla CSV** guarda el reparto de los 117.
  - **Trabajando** suma automático y manual, en media de las máquinas del grupo. **Cola media** es el número medio de piezas que esperan máquina.
  - **Posible cuello** señala el grupo de cada familia que más trabaja. Como en el [método de Roser, Nakano y Tanaka](https://www.informs-sim.org/wsc01papers/126.PDF), la espera de personal y el bloqueo no cuentan como actividad. A diferencia de él, aquí tampoco cuentan las paradas y se comparan porcentajes, no la duración de los periodos activos. Es un indicio: contrástalo con la cola y con los bloqueos de los puestos anteriores.
- **Tiempo.** La pista muestra el turno del puesto elegido. Los triángulos marcan las averías de toda la planta, y las flechas dobles saltan a la anterior o a la siguiente y eligen su puesto. Los botones de los extremos llevan al principio y al final. Pulsa una fase de la derecha para ir a su inicio.
- **Buscador de órdenes.** Pulsa `S`, como en Fusion, o la lupa de la cabecera. Escribe parte del nombre de la orden, de su pestaña o de su descripción, con o sin tildes. Elige con las flechas y ejecuta con Intro, o pulsa la orden. Escape lo cierra. Las órdenes que no se pueden usar en la vista actual salen atenuadas.
- **Teclado.** Espacio reproduce o pausa, `/` busca un puesto, `S` busca una orden y las flechas izquierda y derecha mueven un minuto, o un segundo en **Pieza**. Con mayúsculas avanzan diez veces más.

Los textos de la interfaz están en [`nombres.mts`](nombres.mts), los de cada puesto y los colores de estado en [`informe.mts`](informe.mts) los tramos y averías de la línea de tiempo en [`linea.mts`](linea.mts) y el cálculo de **Resultados** en [`resultados.mts`](resultados.mts).

## Máquinas

Los 117 puestos usan los 16 modelos de [maquinaria 3D](../data/maquinaria-3d/README.md) a escala 1, más el torno de reserva y las dos plumas de las fresadoras, que se dibujan parados. Solo el Haas ST-30L parte de CAD del fabricante. Las demás son reconstrucciones, y la WIDMA es una referencia geométrica, no la máquina elegida.

- [`implantacion.json`](implantacion.json) guarda la posición, el giro y el contorno de cada máquina, leídos del [plano de implantación](../data/maquinaria-3d/planta-maquinaria.dwg). Las plumas de cambio de fresa no están en ese plano como equipo y su sitio sale de la [distribución en planta](../docs/distribucion-planta.md). Qué máquina corresponde a cada unidad del motor lo fija [`calcular_recorridos_a_pie.py`](../scripts/distribucion_planta/calcular_recorridos_a_pie.py).
- [`maquinas.json`](maquinas.json) es la ficha de cada modelo. Dice qué nodo se mueve, en qué eje, cuánto y qué lo manda. También indica la pieza, la dotación y el amarre de cada operación. Las cotas están en milímetros con Z hacia arriba, como en Fusion.
- [`poses.mts`](poses.mts) calcula la posición de cada parte y la postura de quien atiende el puesto a partir del historial, sin gráficos. El mismo instante da siempre la misma vista.
- [`tareas.mts`](tareas.mts) reparte cada fase en gestos con su duración. Un solo reparto mueve a la persona, la puerta, el amarre, la pieza y el equipo de elevación. La ficha asigna un gesto a cada fase en `tareas` y guarda los sitios y los puntos de contacto en `puesto`.
- [`oficinas.mts`](oficinas.mts) sienta a las figuras de oficina, cada una con su ritmo.
- [`proceso.mts`](proceso.mts) dice qué superficie se trabaja en cada instante, dónde está el útil y cuánto ha girado la pieza en la culata y el cigüeñal. **Pieza** y las máquinas lo leen de ahí. [`ejes.mts`](ejes.mts) guarda el ciclo de TAP-01 y el lavado, y [`esquemas.mts`](esquemas.mts) dibuja el equipo sin CAD.

El campo `fuente` de cada movimiento dice de dónde sale su carrera. Si es `null`, la carrera es ilustrativa: ocurre con los ejes durante el corte, los giros de pieza y tambor y la puerta de la MecWash. Los giros arrancan y paran con rampa. El campo `utiles` da el punto de corte de cada carro, `radio_mm` si es redondo y `alcance_mm` si comparte guías con otro. `estorba_mm` es la zona de trabajo en la que se retira una luneta fija, y `carcasa`, los nodos que **Ver interior** oculta. `step_grados` es el giro de la pieza montada respecto a su STEP. La vista no acredita holguras ni colisiones.

El soporte de piezas, el pórtico que carga los cigüeñales, la pluma que lleva el marco de la culata, el doble brazo del cambio de herramienta, las herramientas y los útiles de mano son esquemas sin CAD. `suelo_mm` guarda lo que el pórtico, la pluma y el soporte apoyan en el suelo. [`comprobar_medios_carga.py`](../scripts/distribucion_planta/comprobar_medios_carga.py) comprueba con esas cotas que caben en la [distribución en planta](../docs/distribucion-planta.md#pórticos-plumas-ligeras-y-soportes-de-piezas).

Los bastidores de entrada, los bancos de recepción y la carga de la Schenck y de los primeros amarres Lagun usan las [preformas adoptadas](../docs/definicion-preformas.md). Se sustituyen al montar la escena sin modificar los originales de Fusion. En la Schenck la carga vertical es ilustrativa y la carcasa oculta el interior. Al abrir una máquina con el asiento del STEP definido, la pieza sigue el nodo de Fusion con las capas de mecanizado de la vista **Pieza**. Los demás puestos conservan el modelo de presentación. Para verlo está **Pieza**. El horno enseña siempre la [cesta](../data/maquinaria-3d/cesta-revenido/README.md) completa, aunque el lote sea menor. Es una propuesta propia sin validar. La LPW enseña un solo cigüeñal, que es el lote del motor.

En la nave abierta se distinguen los dos [núcleos de aseos del taller](../docs/distribucion-planta.md#núcleos-de-aseos-de-taller) y las zonas de espera de material. Las guías y los topes ilustran el uso del espacio. Su número no determina la capacidad ni la ocupación de los buffers.

Los rótulos exteriores de los muelles toman el identificador de cada puerta de la jornada. Los abrigos, los perfiles y las guías se inspiran en [la instalación de BMW en Staffanstorp](https://www.loading-systems.com/markets-solutions/automotive/bmw). El cajeado de los topes conserva la cara de atraque. La señal luminosa sigue indicando la ocupación simulada del muelle.

Los cuatro alzados comparten un remate grafito, paneles metálicos de junta vista y un zócalo de hormigón. Sobre los muelles queda un paño libre de nervios para identificar cada puerta desde el patio.

La vista **Entrada** mira desde el aparcamiento al acceso acristalado. Las dos plantas superiores se agrupan tras un muro cortina con lamas verticales, inspirado en [Wittenstein](https://www.henn.com/en/project/wittenstein-innovation-factory) y [EMAG](https://neugebauer-roesch.de/projekt/unternehmenszentrale-emag/). El pórtico rotulado mantiene dos metros de paño ciego a ambos lados del hueco. La modulación de los huecos, las carpinterías y los peldaños de acceso son una propuesta visual. Al cambiar [el modelo del edificio](modelos.py) hay que regenerar el edificio y el patio juntos con Blender.

Las jardineras recorren todo el frente del aparcamiento, con cortes en los pasos y en el acceso principal, y conservan las plazas. El prado, los setos y los árboles ocupan la parcela libre de firmes, barridos, vial de bomberos y ampliación. La vegetación es ilustrativa. [La preparación de recursos](recursos.ps1) descarga los modelos USD y las texturas de Poly Haven (CC0) de [árbol](https://polyhaven.com/a/tree_small_02), [arbusto](https://polyhaven.com/a/wild_rooibos_bush), [hierba](https://polyhaven.com/a/grass_medium_01) y [gazania](https://polyhaven.com/a/flower_gazania). [El descargador](vegetacion.ps1) verifica los SHA-256 del [catálogo](vegetacion.json) y reutiliza los archivos locales. El visor funciona sin conexión una vez preparados los recursos.

[`cierre_parcela.py`](../scripts/distribucion_planta/cierre_parcela.py) traza el cierre, la portería y la conexión con calle París sobre el contorno de la parcela. El cierre tiene un murete de 0,5 m y 2,5 m de altura total, con verja de barrotes hacia la calle y [malla plegada de catálogo](https://moreda.com/wp-content/uploads/2021/12/Panel-Hercules-plus.pdf) en los linderos. No se ha localizado la ordenanza de cierres de Tarancón. La altura y la verja siguen como referencia la de [Argés](https://arges.es/documentos/urbanismo/REGULACI%C3%93N%20CERRAMIENTOS%20EN%20EL%20SUELO%20URBANO%20(EXCEPTO%20EN%20LA%20ZONA%20SUA).pdf), otro municipio de Castilla-La Mancha. La boca de camiones, con sus bordillos y su vado, sigue los [planos 10 y 11](../docs/distribucion-planta.md#planos-de-implantación-y-maniobras). La puerta peatonal y el portón de turismos son ilustrativos.

La vista **Portería** enseña la garita de 4 × 2,4 m y las dos barreras de 6 m [valoradas en los costes](../docs/costes-fabricacion.md#costes-complementarios-del-cierre). Cada barrera sube al acercarse un camión y baja cuando ha pasado entero. El vial tiene un carril de entrada y otro de salida, con el contorno del plano de maniobras. Su ancho cubre el barrido del articulado, el EMS y el dúo-tráiler. El tiempo de registro se supone despreciable, así que los camiones cruzan sin detenerse. Los portones se dibujan abiertos.

El [catálogo de planta](../data/cad/estudio/nave.glb.gz) reúne el edificio, las oficinas y el almacén del prototipo local de motorización. Proceden de `buildFactory.ts` y de `src/scene/models`. Los pilares siguen la [retícula supuesta](../docs/distribucion-planta.md#retícula-de-pilares). La ocupación de los almacenes es ilustrativa. Los AGV de taller usan el modelo [PUDU MP2000](../data/maquinaria-3d/pudu-mp2000/README.md); los de célula, el [PUDU T300](../data/maquinaria-3d/pudu-t300/README.md), y el del horno, la contrapesada [MaxMover CB D 2000](../data/maquinaria-3d/maxmover-cb-d-2000/README.md). Su carga es genérica, salvo la cesta del horno.

[`vehiculos.mts`](vehiculos.mts) calcula dónde está cada vehículo. Los AGV van y vuelven por un camino corto entre accesos del [grafo de pasillos](../scripts/distribucion_planta/_encaje_iu_grafo.py) durante el intervalo de cada misión, y se paran a recoger y a depositar. La vista no resuelve los cruces entre vehículos, y un AGV sin misión no se dibuja.

La carretilla del horno se ve todo el turno y hace la [maniobra de carga del carro](../docs/intralogistica-automatizada.md#carga-del-carro-de-op-80). El motor solo fija cuándo está lista cada cesta y cuándo empieza la carga. El resto de la agenda es del simulador: anda, gira, eleva, deja la cesta antes de la carga y vuelve a su cargador si le da tiempo. Si llega justa, abrevia sin pasar de 2 m/s. El motor carga el horno justo después de descargarlo o cuando llega otra cesta. Por eso entre dos cestas la puerta queda abierta y el carro, fuera, aunque en planta convendría cerrarla.

Las flotas sin identificador individual conservan la identidad de la misión. La exportación requiere que todas las piezas hayan salido y que el escenario no tenga desechos sin identificar.

## Personas

Las personas son personajes con piel, ropa y cara de la biblioteca [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), con licencia MIT. [`personajes.py`](personajes.py) descarga una versión fija y los adapta en Blender: tiñe la ropa, pone los guantes, la gorra y las gafas, quita los rótulos y deja un esqueleto reducido. También ajusta la gorra a cada cabeza y suaviza cómo sigue la ropa a las articulaciones. La licencia se guarda junto a los modelos, en `build/plantasim/recursos/personas`.

[`personas.mts`](personas.mts) calcula la postura en cada instante con las medidas del cuerpo que lleva cada persona, de hombre o de mujer. El codo y la rodilla salen por trigonometría a partir de dónde están la mano y el pie. Si algo queda lejos, adelanta el hombro, se inclina y mueve la cadera, y el brazo no se estira. Al moverse da pasos y el pie de apoyo no resbala; si el cuerpo gira, pivota con él. Cada mano toma lo que toca según lo que es: empuña un tirador o una pistola, sostiene la pieza, sujeta el comparador, pulsa o teclea. En Omniverse, [`personajes.py`](kit/exts/plantasim.simulador/plantasim/simulador/personajes.py) completa las clavículas, la torsión de las mangas y los dedos, y mueve la piel.

[`personajes.mts`](personajes.mts) da a cada persona su personaje y la ropa de su equipo, que conserva todo el turno aunque cambie de tarea:

| Equipo | Ropa |
| --- | --- |
| Mecanizado y bancos de culata y tapa | Uniforme azul marino |
| Recepción y bancos de cigüeñal | Uniforme claro y gorra azul |
| Lavado de culata y tratamiento del cigüeñal | Uniforme gris y guantes de cuero |
| Carretillas y transpaleta de residuos | Chaleco de alta visibilidad y casco |
| Laboratorio | Uniforme blanco, gorra y guantes azules |
| Utillaje, mantenimiento y fluidos | Uniforme verde |
| Oficinas | Ropa de calle |

Los colores y las prendas son una propuesta visual. No indican qué equipos de protección exige cada puesto. Hay cinco personajes por uniforme de taller, así que algunas caras se repiten. La cara no gesticula, la ropa se deforma con el cuerpo sin simular la tela, así que con el codo muy plegado queda un pliegue marcado, y los dedos se cierran según el tipo de agarre, sin ajustarse a la forma exacta de cada objeto.

Cada fase manual tiene la secuencia de su tarea. En las fresadoras la persona abre, sopla, carga, amarra, comprueba, cierra y da marcha. En los bancos pasa la pieza del apoyo libre al de trabajo, mide o rebaba y la devuelve. En las lavadoras de culata y tapa saca la cesta, la llena y la mete. Las forjas del cigüeñal nunca van a pulso. En las máquinas las lleva el pórtico y la persona solo las guía, y en los bancos se mueven con el polipasto. Al horno entran en su carro. Si el motor cobra una preparación entre dos ciclos, la persona la hace en el panel.

En **Puesto** aparece el nombre del gesto. El orden y los segundos de cada gesto son una propuesta de método que cabe en la fase del motor. No están cronometrados en un taller. Las manos no pasan de 3 m/s y el pórtico no supera las velocidades ni las aceleraciones del [Güdel ZP-4](../docs/distribucion-planta.md#pórticos-plumas-ligeras-y-soportes-de-piezas) con 800 N. Si la fase es más corta que sus gestos, se comprimen todos a la vez. Una avería congela la secuencia. La pieza que iba en las manos vuelve a su último apoyo y la del pórtico queda colgada. Al reanudar, el gesto sigue donde estaba.

En las fresadoras la mesa y el cabezal siguen en **Puesto** la receta de TAP-01 y, en la culata, las mismas superficies que **Pieza**, con el amarre indexado en A. El doble brazo cambia la herramienta en 2 s y el resto de la fase espera.

Cada persona es la misma todo el turno. Al acabar una tarea se aparta junto al puesto y sale cuando la llaman, así que llega justo al empezar la siguiente. [`personal.mts`](personal.mts) lo calcula con los eventos del turno. [`exportar_a_pie.py`](../scripts/simulacion/exportar_a_pie.py) guarda los caminos. Parten del suelo que usa el [motor](../scripts/distribucion_planta/calcular_recorridos_a_pie.py), rodean los pórticos, las plumas, las mesas y el carro del horno cuando está fuera, y van por el borde del pasillo. El carril de los vehículos se cruza de frente y lejos de los sitios donde para un AGV. Ese recorrido es algo más largo que el cobrado, así que la figura anda un poco más deprisa que los 1,2 m/s del motor para llegar a tiempo. Antes de su primera tarea espera en el puesto que le toca, porque el turno guardado no dice de dónde viene.

El puesto al que va indica **En camino**. Si un viaje obliga a pasar de 2 m/s, por ejemplo en un turno guardado antes de cobrar los tiempos a pie, la figura desaparece del origen y vuelve a verse en el destino. A partir de 30× no se dibuja la zancada. El recuento de operarios trabajando no incluye a quien espera o camina.

Quien va a pie [deja pasar a los vehículos](../docs/intralogistica-automatizada.md#navegación-y-adaptaciones-sobre-el-plano). Espera en el borde y recupera el tiempo andando más deprisa, sin pasar de 2 m/s, porque la hora de llegada es la del motor. Si no queda tiempo para esperar, cruza igual y la figura puede rozar el vehículo. Los vehículos no se paran por las personas, tampoco en los pasos protegidos donde ellas tendrían prioridad.

El orden de los gestos, las posturas y la ropa se inspiran en vídeos de fábricas:

| Vídeo | Momento | Qué se ve |
| --- | --- | --- |
| [Toyota Alabama](https://www.youtube.com/watch?v=wm7HxVq9OMI) | 00:20–00:30 | Gorra, gafas y guantes claros. Una mano va al gancho y la otra guía el cigüeñal hasta sus cunas |
| | 03:40 | Conductor de un tren logístico con chaleco de alta visibilidad |
| [BPM](https://www.youtube.com/watch?v=UQfmKAotG6Q) | 00:09–00:39 | Uniforme azul marino. Se inclina al enganchar y lleva la carga suspendida a la altura del pecho con una mano en el mando |
| [Honda](https://www.youtube.com/watch?v=jiiaHCMVZjA) | 05:40 | Chaqueta clara y gafas. Una mano fija la base y la otra mide, con la cabeza baja |
| | 06:19–06:27 | Balancín guiado con las dos manos y la mirada en la cesta |
| [Nitto Kohki](https://www.youtube.com/watch?v=mkK6V5fd5jk) | 00:03–00:21 | Guantes de punto. La derecha lleva la lima y la izquierda estabiliza |
| [Medición de cilindros](https://www.youtube.com/watch?v=VXiN1lNZ7TY) | 03:18 y 07:12 | Se inclina hacia un lado para leer el reloj comparador. Es un taller divulgativo |

También se han mirado el [pórtico de una línea de cigüeñales](https://www.youtube.com/watch?v=NGjrOxdThHw) de NSH para BMW y el [cambio con doble brazo](https://www.youtube.com/watch?v=vHsW3LM633U) de Haas. Casi todos son promocionales y están montados, así que no respaldan ningún tiempo. En ninguno se ve entero un ciclo manual de carga de una fresadora ni la carga de una lavadora: esos gestos son una propuesta. En esas líneas cargan sobre todo robots y pórticos; aquí cargan personas porque así lo asigna el motor.

## Salas de apoyo

La pestaña **Servicios** enseña los tres recintos de la fachada norte, con una jornada o con el turno suelto. La barra inferior dice qué hace cada persona de la sala. Se dibujan sin techo para verlos desde arriba.

| Vista | Recinto | Contenido |
| --- | --- | --- |
| **Metrología** | `SUP-03` | [ZEISS CONTURA](../data/maquinaria-3d/zeiss-contura-7106/README.md), rugosímetro, mármol, patrones y estante de atemperado |
| **Limpieza técnica** | `SUP-03` | Dos cabinas [Pall PCCL](../data/maquinaria-3d/pall-pccl/README.md), una para aluminio y otra para acero, análisis de membranas, metalografía y dureza |
| **Fluidos** | `SUP-05-06` | Tres circuitos (taladrina de aluminio, taladrina de acero y aceite de CBN) con depósitos, filtro de banda, bombas y centrífuga [KNOLL CA 100](../data/maquinaria-3d/knoll-ca-100/README.md) dentro de su cubeto. Al lado, compresores y sala eléctrica |
| **Residuos** | `SUP-05-06` | Una calle de contenedores por aleación, lodos y residuos peligrosos |
| **Utillaje** | `SUP-04` | Preajuste de herramientas, control y almacén de utillajes |
| **Mantenimiento** | `SUP-04` | Taller, banco eléctrico, repuestos y panel de bloqueo |

Qué sale del motor y qué es ilustrativo:

- **Del motor:** los ensayos del laboratorio, con su equipo, el tiempo que atiende el técnico y el que la máquina sigue sola; la recogida de muestras; las averías y paradas preventivas de máquina con la especialidad que las atiende (`mec`, `elec` o `poli`), y los bloques generales de mantenimiento preventivo. El técnico lleva la muestra en su carro, la carga y la retira, y la CONTURA palpa hasta que acaba el ensayo.
- **Ilustrativo:** las demás tareas y sus tiempos, el puesto concreto de los bloques preventivos generales, la hora de los viajes de viruta, la distribución interior y los equipos sin modelo. Los viajes siguen la frecuencia y el camino de la [intralogística](../docs/intralogistica-automatizada.md) para los flujos `W-01`, `W-02` y `W-03A`, pero quien lleva la transpaleta no ocupa a nadie en el motor. El contenedor lleno se vacía 45 minutos después de llegar. La centrífuga es el equipo de ejemplo del proyecto, repetido en los tres circuitos.

[`recintos.mts`](recintos.mts) contiene las salas, sus caminos y los puestos de trabajo, con el equipo sin CAD en [`equipos.mts`](equipos.mts) y los rótulos en [`letras.mts`](letras.mts). [`agenda.mts`](agenda.mts) encadena las tareas de las nueve personas del turno, [`gestos.mts`](gestos.mts) mueve sus manos y [`servicios.mts`](servicios.mts) coloca personas, equipos, muestras y contenedores en cada instante. La forma de andar y de ceder el paso, en [`andar.mts`](andar.mts), es la misma que en el resto de la planta.

## Pieza

**Pieza** enseña lo que ocurre en el puesto seleccionado con el mismo reloj del turno. Puedes parar, retroceder o saltar a una fase sin perder la correspondencia con el motor. Un puesto libre conserva la última pieza que trabajó. En TAP-01, la tapa se ve desde que llega al útil hasta que la retiran.

En **Pieza** se ve la operación del puesto seleccionado. La tapa y la culata llevan los utillajes CAD del proyecto. En la tapa se mueven los brazos de apriete con las mismas órdenes que en **Puesto**. En la culata se muestra el amarre de cada operación con su indexado, sin animar el cambio de montaje. En CUL-01.3 el propio útil tapa parte de la cara, y hay que girar la cámara para verla. El plato, el contrapunto, la luneta y el inductor del cigüeñal son ilustrativos. La rotación visible de los útiles pequeños facilita seguir el corte y no indica las revoluciones programadas.

Los encuadres toman como referencia el [planeado de culata de Sandvik](https://www.youtube.com/watch?v=-uPs9-e111Q&t=33s), el [trabajo perimetral sobre la tapa](https://www.youtube.com/watch?v=_cMs68MwBfI&t=46s) y la [línea de cigüeñales de Niles-Simmons](https://www.youtube.com/watch?v=NGjrOxdThHw&t=187s). En el cigüeñal se distinguen los platos opuestos del fresado y el [rectificado](https://www.youtube.com/watch?v=a3xdmD5zTx8&t=53s) del montaje con contrapunto. Para las [galerías de aceite](https://www.youtube.com/watch?v=Cj-oD0r2Zg4) la vista se eleva y el eje gira para presentar la entrada de cada taladro. La inclinación sale del CAD. En las entradas axiales ilustrativas se reserva el principio y el final de cada intervalo para aproximar y retirar la herramienta. Los vídeos orientan la representación, sin cambiar la ruta ni los tiempos del motor.

En TAP-01 se reproduce el ciclo completo, con los tres mandrinados, los cambios de herramienta, los relevos de aprietes y el planeado con arco R80. Las trayectorias salen de `recorrido_tap01` en el [cálculo del ciclo](../scripts/fabricacion/calcular_ciclo_tapa.py). El [programa de Fusion Manufacture](../scripts/definicion_piezas/fusion/generar_cam_tap01.py) las genera como operaciones CAM y contrasta el NC con ellas. Cada fase del motor dura más que sus movimientos. La herramienta espera esa diferencia en el punto de cambio. La retirada del sobrematerial se aproxima por celdas de 0,8 mm a partir de la [escena de Blender](../data/cad/estudio/TAP-01-R80.blend). Si cambia el planeado, hay que actualizar la escena y su mapa de contactos. Las posiciones y la carrera de los aprietes proceden del [útil de estudio](../scripts/fabricacion/amarres/util_tap01.py). Cada apriete nuevo sujeta antes de soltar el anterior, y su momento dentro de la fase es ilustrativo.

En OP-110, gira la vista hacia la brida y acerca la cámara para seguir la broca.
La [carrera programada](../scripts/fabricacion/calcular_taladrado_brida_ciguenal.py)
incluye la punta y la salida adicional. Las caras ya están refrentadas. Cada agujero conserva
su material hasta que le toca. El fondo se aproxima mediante 32 coronas concéntricas.
La punta abre primero el centro y el diámetro completo sale después. Al retirar la herramienta
el agujero sigue abierto. Para resaltar en verde las caras en curso, inicia el visor con
`$env:PLANTASIM_CORTE_VERDE = '1'` en PowerShell.

En las demás operaciones, [`exportar_piezas.py`](../scripts/simulacion/exportar_piezas.py) agrupa las caras de los STEP según la operación que las trabaja. El color distingue la superficie bruta, la semiacabada, la acabada y la que está en curso. El tiempo de corte de la fase se reparte por igual entre las superficies. Ese reparto, el orden de las pasadas y el giro del cigüeñal son ilustrativos. La culata usa los diámetros de herramienta de las [rutas de fabricación](../docs/rutas-fabricacion.md). Las muelas y los útiles de torno del cigüeñal son esquemáticos. Al iniciar el corte de culata y el torneado se pasa a la malla de entrega con [capas de material](reservas.mts) sobre las caras mecanizadas. Se retiran por triángulos, según el avance de cada pasada. Los apoyos y las muñequillas conservan la reserva de rectificado al pasar por el temple y el revenido. Las guías y las cuatro galerías se abren con un frente ilustrativo. El cigüeñal usa el [sólido con las galerías rectas](../data/cad/README.md), así que las bocas y las paredes son caras del STEP. Hasta OP-60 las cierra un núcleo a ras de la reserva de rectificado. Los dos puntos de centrado aparecen al terminar OP-15, sobre el eje de masas calculado para la forja nominal. El desvío propio de cada forja no se dibuja porque no se simula pieza a pieza; su cota está en `equilibrado-ciguenal.json#/variacion_de_forma_grado_E`. El refrentado de OP-50 se lleva la boca del punto y el fondo queda en la pieza terminada. La aproximación por normales no reproduce los enlaces entre caras ni cada radio de acuerdo. Durante el taladrado se muestra viruta en las guías, las galerías y la brida. El retorno de refrigerante por la boca de las galerías y el chorro en la brida son ilustrativos. En TAP-01 la primera pasada parte de los pasos cónicos de fundición, aproximados por capas de 0,5 mm. La vista no comprueba colisiones.

### Límites del movimiento en las máquinas

El útil de cada máquina toca la misma superficie que en **Pieza** y en el mismo instante. En las muñequillas sigue la órbita de la pieza. Las velocidades en vacío, los tiempos de entrada y de traslado entre estaciones y las vueltas por segundo son ilustrativos. Estas diferencias vienen del CAD o de datos que faltan.

- **Cubiertas.** Los fuelles y las cubiertas telescópicas no se pliegan, y los carros los atraviesan. En la Komatsu y la Junker sí se recogen.
- **Culata.** Las herramientas que se montan en los cambios intermedios no están definidas y se nombran como mandrinado.
- **Haas, OP-20 y OP-100.** El portaherramientas es un esquema. El CAD solo trae la torreta.
- **Komatsu, OP-30 a OP-50.** Cada corona trabaja los apoyos y muñequillas que alcanza. En OP-50 ninguna llega a la brida ni a la punta de la nariz, y ahí espera abierta. Se supone que la luneta suelta, corre por las guías y vuelve a sujetar. En la carga se abren las garras y el arco de la luneta, y los cabezales retroceden por sus guías. El arco se cierra cuando la pinza ya ha salido. Esas carreras son ilustrativas.
- **WIDMA, OP-60 y OP-110.** La broca del CAD es la de las galerías y sirve también para la brida. Se ocultan en OP-110 el plato, el contrapunto y la luneta, porque el plato del CAD tapa la brida, así que la pieza aparece sin amarre.
- **Inductoheat, OP-70.** La primera estación templa las muñequillas y la segunda los apoyos, y el pórtico pasa la pieza de una a otra. Las dos puertas se solapan al abrirse, así que se abren por turnos. Los dedos de la pinza son más estrechos que en las demás máquinas para caber entre los inductores. La pieza no gira.
- **LPW, OP-120.** Lava un cigüeñal por ciclo, centrado en una [cuna de diseño propio](../data/maquinaria-3d/lpw-powerjet-1400/README.md) que lo apoya por los dos apoyos extremos.
- **Junker, OP-90.** La muela del CAD tiene 500 mm de diámetro. En **Pieza** se reduce a 150 mm para dejar ver la superficie. Mientras trabaja el apoyo central, la luneta abre los brazos y se retira 99 mm por su eje. En la carga hace lo mismo, las garras se abren, el cabezal y el contrapunto retroceden y los brazos de medición se levantan. La luneta y los brazos vuelven cuando la pinza ya ha salido. Esas carreras son ilustrativas.
- **CEMB, OP-130.** La pieza gira sobre los rodillos. No se dibuja el taladro corrector. Su posición y profundidad dependen del desequilibrio de cada pieza, que no se simula.

## Reconstrucción

Para recompilar los módulos TypeScript sin regenerar los modelos, ejecuta `pnpm --dir visor install --frozen-lockfile` y `pnpm --dir visor build`. El compilador escribe los módulos `.mjs` junto a los fuentes `.mts`. Con `pnpm --dir visor test` se compila y se ejecutan las pruebas sobre los recursos guardados.

Los modelos, la jornada y el turno se preparan en `build/plantasim/recursos`. Este comando necesita Git, uv, Node 26, pnpm, Blender 5.3 y conexión para descargar los personajes la primera vez, y termina con las pruebas del visor

```powershell
./visor/recursos.ps1
```

Usa `-Blender` para indicar otra ruta al ejecutable. El número de versión se mantiene alineado entre [`package.json`](package.json), [`plantasim.kit`](kit/plantasim.kit) y [`extension.toml`](kit/exts/plantasim.simulador/config/extension.toml) (comprobado en CI por [`test_version_visor.py`](../tests/simulacion/test_version_visor.py)) y aparece en el título de la ventana al abrir con `omniverse.ps1`. Para recalcular hacen falta el repositorio, uv y el almacén local. El paquete comprimido contiene dos líneas JSON, una con los metadatos y otra con el modelo y los eventos en segundos absolutos. Cada tabla empieza por sus nombres de columna. El CSV resume el turno completo y la captura y el vídeo recogen la vista 3D.

### Modelos de máquina

`recursos.ps1` usa los GLB guardados en `data/maquinaria-3d/glb` y no necesita Fusion ni AutoCAD. Si cambia un modelo o el campo `separar` de su ficha

1. ejecuta [`exportar_step_fusion.py`](../scripts/simulacion/exportar_step_fusion.py) dentro de Fusion
2. convierte los STEP con [`exportar_maquinas.py`](../scripts/simulacion/exportar_maquinas.py)
3. simplifica las mallas con [`aligerar.mts`](aligerar.mts), que admite 6 mm de error y retira la tornillería menor

```powershell
./scripts/uv.ps1 run --locked --extra cad --group geometria python scripts/simulacion/exportar_maquinas.py (Get-ChildItem build/maquinas/step/*.step)
pnpm --dir visor build
node visor/aligerar.mjs
```

Si cambia el plano, [`extraer_implantacion.py`](../scripts/simulacion/extraer_implantacion.py) vuelve a leerlo con la consola de AutoCAD 2027. Después hay que repetir `calcular_recorridos_a_pie.py`.

El patio de [`patio.json`](patio.json) sale del [plano de maniobras](../data/emplazamiento/resultados/tarancon-implantacion-maniobras.dwg) de I-12 con [`extraer_patio.py`](../scripts/simulacion/extraer_patio.py). [`recorridos_camion.py`](../scripts/distribucion_planta/recorridos_camion.py) reproduce sus barridos y añade los enlaces que el plano no dibuja, que son ilustrativos. [`modelos.py`](modelos.py) modela en Blender las carretillas, las estanterías, los bastidores, las puertas, el edificio y el patio. Son modelos propios sin CAD de fabricante.

La tractora, el semirremolque y los turismos se leen de `visor/modelos-locales/vehiculos.usdc`. Git ignora esa carpeta: los modelos y sus texturas se quedan en este equipo. Si falta el archivo, la aplicación avisa y dibuja la planta sin esos vehículos.

El modelo tiene 3,73 m de batalla y el vehículo de estudio 3,60 m. Las poses siguen siendo las del estudio, así que la rueda delantera queda 13 cm adelantada.

## Omniverse

**Ctrl+B** alterna el panel izquierdo. Al volver a abrir un panel se conserva el ancho elegido durante la sesión.

El visor adapta el detalle al encuadre, incluso al mover la cámara en pausa. Cuando la vista abarca 35 m o más de altura a la distancia del puesto, o el puesto queda fuera de campo, se omite la animación de sus mecanismos y se conserva una postura por fase manual. Los estados y el reloj siguen avanzando. El personal de oficinas deja las manos quietas a esa distancia. Las personas fuera de campo conservan su última posición y se recolocan cuando la cámara las enfoca. Los camiones fuera de campo se ocultan junto con su carga. Desde el interior con fachada se muestran los atracados cuya puerta está abierta y en el encuadre. La exportación USD y la comprobación de posiciones mantienen el detalle completo.

Prepara los recursos una vez y abre la aplicación con

```powershell
./visor/recursos.ps1
./visor/omniverse.ps1
```

Se abre con la jornada. **Segundo turno**, en **Simulación**, cambia al turno de 8 h, y `-Archivo` arranca con otro paquete.

Para acelerar el movimiento de las instancias, cierra el visor y ejecuta [`./visor/matrices.ps1`](matrices.ps1) con las herramientas de C++ para x64 de Visual Studio instaladas. Usa el SDK y las dependencias de la compilación de Kit. Si cambias de instalación, pasa la misma carpeta con `-Kit` a ambos scripts y vuelve a compilar.

Al arrancar, `omniverse.ps1` carga `build/plantasim/nativo/_matrices.pyd` si existe. [`matrices.cpp`](matrices.cpp) escribe en Fabric las matrices que han cambiado y convierte los giros de las articulaciones en cuaterniones. Si ya tenías el módulo anterior, vuelve a ejecutar `./visor/matrices.ps1` para activar la conversión en C++. Sin el módulo o con `-SinNativo`, Python realiza ambas tareas.

Para contrastar ambas rutas con el modelo, ejecuta `./visor/omniverse.ps1 -Comprobar` y `./visor/omniverse.ps1 -Comprobar -SinNativo`. Con la conversión nativa activa, la comprobación también compara los giros de los personajes visibles con los que calcula NumPy.

Hacen falta una tarjeta RTX, Node 26, pnpm, ffmpeg para los vídeos y Kit en `C:\Omniverse\kit-app-template\_build\windows-x86_64\release`, o su carpeta en `-Kit`. El botón izquierdo gira la cámara, el derecho la desplaza y la rueda la acerca. **Archivo** guarda además la escena USD del instante que se ve, que se abre en USD Composer y no lleva movimiento. El edificio, el patio, las estanterías, los vehículos, la iluminación y la señalización van en capas aparte, en archivos que hay que conservar junto al principal. Los modelos siguen en este equipo, así que la escena no se abre en otro sin ellos.

La navegación usa RTX Real-Time 2.0 con DLSS. **Guardar imagen de presentación** cambia a trazado de caminos y espera a que la imagen converja. Ese modo solo sirve con la escena quieta: durante una maniobra se llena de ruido.

Las poses, los estados y los textos se calculan en Node sobre un grafo Three.js sin ventana y se sincronizan hacia Omniverse:

- [`gemelo.mts`](gemelo.mts) corre en Node sin ventana. Abre el turno, coloca la planta en el instante pedido y responde a la aplicación.
- [`espejo.mts`](espejo.mts) compara la escena con la anterior y envía solo lo que ha cambiado.
- [`logistica3d.mts`](logistica3d.mts) coloca los bastidores, las carretillas, los camiones y las puertas de muelle. [`logistica.mts`](logistica.mts) guarda dónde está cada bastidor, [`carretillas.mts`](carretillas.mts) mueve las de almacén y muelle y [`patio.mts`](patio.mts), los camiones. Envían el nombre del modelo y su pose, y [`logistica.py`](kit/exts/plantasim.simulador/plantasim/simulador/logistica.py) lo carga de su archivo con los materiales OmniPBR de [`superficies.py`](kit/exts/plantasim.simulador/plantasim/simulador/superficies.py).
- [`kit/`](kit) contiene la aplicación (`plantasim.kit`) y la extensión de Omniverse (`plantasim.simulador`). [`escena.py`](kit/exts/plantasim.simulador/plantasim/simulador/escena.py) construye la escena USD y escribe el movimiento en Fabric, porque escribirlo en USD reduce a la mitad los fotogramas. La escena está en metros con Y hacia arriba y cada máquina conserva sus milímetros con Z hacia arriba.

### Fluidez en RTX

Ejecuta `./visor/omniverse.ps1 -Fluidez` para reproducir la planta completa sin ventana
con la velocidad inicial de la vista. Guarda en `build/plantasim/omniverse/fluidez.json`
el tiempo desde el inicio de la extensión hasta el primer cuadro de planta, la resolución
y el modo de RTX. Separa los primeros 60 cuadros de los 300 siguientes. Informa de los
cuadros por segundo, los cambios de simulación observados por segundo y los intervalos
entre cuadros (percentil 95 y máximo). Incluye el trabajo de CPU y GPU. No mide la
interfaz interactiva ni vacía las cachés del controlador.

### Jornada

El [exportador](../scripts/simulacion/exportar_turno.py) guarda con `--jornada` un día productivo, de las 22 h a las 22 h siguientes. Reúne en una sola historia las misiones del motor, una réplica de los [muelles](../scripts/simulacion/dimensionar_muelles_des.py) y los traslados de almacén. [`jornada_logistica.py`](../scripts/simulacion/jornada_logistica.py) sigue cada bastidor con su nombre desde el arranque de la planta, así que a las 22 h las cargas en marcha y los camiones atracados están donde los dejó el día anterior.

- **Vistas.** **Recepción**, **Expedición**, **Pasillo**, **Patio**, **Aparcamiento**, **Entrada** y **Portería** admiten **Inventario**, en la pestaña **Logística**. El panel empieza oculto y conserva tu elección al cambiar de vista. Muestra los bastidores de cada familia, los huecos ordinarios sin ocupante (excluye transferencias, reservas de vacíos y cuarentena), los próximos camiones y, si la hay, la primera falta de material, de sitio o de pedido. Recibidos y expedidos cuentan desde las 22 h.
- **Bastidores.** Pulsa uno para ver su familia, sus piezas, su estado, su lugar, el criterio de asignación y su próximo traslado. Las flechas dobles de la barra de tiempo recorren su historia y **Acercar** lleva la cámara hasta él.
- **Camiones.** Púlsalos en el patio o en el panel. La ficha lleva la cita, la puerta y la carga pendiente, y los botones de tiempo recorren las fases de la visita.
- **Marcas.** **Cambios** y **Calidad**, en **Logística**, señalan los huecos con movimiento en la última hora, sin contar nada anterior a las 22 h, o el estado de calidad de cada bastidor.
- **Colores de estado.** Esta opción de **Presentación** esconde la peana y la baliza de cada máquina para ver la planta sin colores de diagnóstico.

La jornada usa filas preferentes para que se pueda localizar cada familia y conserva una
reserva para puntas desiguales. De sur a norte, culata, tapa y cigüeñal disponen de un par de
filas cada una en entrada y tres en terminado. El cuarto par de entrada y la primera columna
de terminado se comparten cuando se agota el sector propio, salvo las plazas de vacíos.
En terminado, la fila norte del primer par de cada familia se reserva para sus vacíos,
excepto la última columna. Dentro del sector priman la
proximidad a las dos transferencias y los niveles bajos. Sale primero el bastidor disponible
más antiguo de la familia y estado pedidos. Los vacíos de terminado conservan su familia.
La preforma pendiente de recepción ocupa sitio y queda bloqueada hasta su liberación.
La última columna de terminado se dedica por familia a no aptos, sin desbordamiento al
stock ordinario. Las transferencias son de tránsito. Esta zonificación de la reconstrucción
no sustituye el circuito de retirada de Calidad ni dimensiona una cuarentena anual.

[Mecalux](https://www.mecalux.es/blog/como-organizar-un-almacen) describe la ubicación mixta.
El [manual de proveedores de JAC Products, p. 21](https://www.jacproducts.com/sites/default/files/2023-01/FD_700392-Supplier_Quality_Assurance_Manual_SQAM.pdf#page=21)
ilustra la identificación y separación del material no conforme en automoción. La elección de
filas es propia. Se supone en cada nivel la misma base de bastidor y la envolvente de diseño de
[manutención](../docs/intralogistica-automatizada.md), con apoyos de pieza dedicados por material.
Compartir hueco exige que solo apoye el bastidor. El [inventario](../docs/inventario-equipos-comerciales.md#estanterías-y-manutención)
recoge el larguero y el bastidor de catálogo que cubren esa carga. La placa residual de la retráctil
es un [límite declarado](../docs/distribucion-planta.md#límites-fuera-del-alcance-digital-y-sin-consulta-externa).

[Comparar almacenes](../scripts/simulacion/comparar_almacenes.py) repite las mismas misiones
con cercanía libre, filas preferentes y filas fijas en terminado. Descuenta pilares y puntos
de intercambio, incluidos los contiguos. Cuenta los intentos sin sitio una vez por depósito
desde el arranque. Durante el día compara piezas por hora de toma, avisos y metros con
bastidor por el camino corto entre ejes de pasillo. No incluye esperas, desvíos de tráfico
ni recorrido sin bastidor. El modelo mantiene los ciclos de cada interfaz.

Los tiempos no tienen todos el mismo origen, y el paquete lo anota en `procedencia`.

| Movimiento | De dónde salen las horas |
| --- | --- |
| AGV con carga | Registradas por el motor |
| Retráctiles | Calculadas con el ciclo publicado de cada almacén |
| Contrapesadas | Repartidas dentro de la manipulación que da el modelo de muelles |
| AGV que devuelve vacíos | Sin registro. Se dibuja sobre el AGV que vuelve a marcha nominal (ilustrativo) |

Entre la toma y la entrega, el camino, los giros y la elevación son ilustrativos. Los camiones convencionales reproducen los barridos del [plano de maniobras](../data/emplazamiento/resultados/tarancon-implantacion-maniobras.dwg) con enlaces ilustrativos. El que llega espera fuera del recinto mientras otro sale.

En la jornada normal, pulsa **Retroceso** en la pestaña **Logística** y elige el EMS o el dúo-tráiler. El visor se detiene al inicio de la marcha atrás, con la cámara cenital sobre `OUT-1` y la velocidad a 1×. Pulsa **Reproducir** para ver la maniobra. Esta vista refuerza la luz ambiente por la noche hasta que cambies de vista. El menú solo ofrece los retrocesos presentes en la jornada abierta.

Las visitas directas a `OUT-1` con `OUT-2` libre se representan como EMS (25,36 m) o dúo-tráiler (32,10 m). El dúo necesita el patio libre mientras maniobra. Cuando ya está atracado, otro camión puede salir de `IN-2` por una variante ilustrativa que prolonga 6 m la recta antes de girar para librar la tractora. La carga viaja en el semirremolque trasero y se conservan las citas y los tiempos del DES.

En [los recorridos del patio](../scripts/distribucion_planta/recorridos_camion.py), ambos conjuntos dan una vuelta amplia antes de retroceder. El EMS enlaza la curva con la recta final en un solo retroceso. La referencia de movimiento es el [retroceso de un B-double](https://www.youtube.com/watch?v=5TFjR1BaaCk). El dúo frena y avanza para enderezarse antes de volver a retroceder, como en el [atraque de un conjunto de 32 m a partir de 1 min 53 s](https://www.youtube.com/watch?v=cSbOKoWmQbA&t=113s). El avance de 3 m, el giro de 5° y la pausa de 1,5 s al invertir son supuestos de animación. Los vídeos no permiten medirlos. La [prueba de geometría](../tests/distribucion_planta/test_geometria_logistica.py) comprueba el barrido de los módulos frente a la nave y los otros muelles. Estas rutas son ilustrativas y no acreditan la viabilidad de la maniobra en planta.

En los remolques de 26 plazas (bastidores de 4 entradas), la contrapesada los apoya en la banda libre del pasillo para cambiar de cara de toma, sin girar el bastidor sobre la horquilla.

Las horas del motor no cambian, salvo la de un bastidor terminado que no encuentra sitio en la transferencia. Ese espera cargado y lo reintenta cada minuto. Si a una misión le falta material o un pedido no se completa, queda en `avisos`. En la jornada de referencia pueden aparecer avisos de falta de material en `OP-IN` cuando un camión de entrada llega tarde tras el hueco nocturno (21 h a 00 h) mientras el motor retira preformas de forma continua y los pedidos siguen el consumo de línea con ocho horas de aviso; los avisos se conservan sin añadir existencias ni desplazar misiones.

Cada almacén mantiene los cuatro huecos de suelo `P&D` del diseño (dos por interfaz). En `ALM-PT`, los vacíos se acercan tres minutos antes de la llegada del AGV (y solo uno de los dos reservados de taller admite vacíos) para aliviar la congestión. En la reconstrucción, los doce huecos de nivel 1 contiguos por almacén quedan excluidos del almacenamiento general y se emplean como desbordamiento operativo cuando los reservados no bastan; el diseño de planta y los cálculos de capacidad no cambian.

El conductor de un camión que espera sitio o pedido hace mientras tanto los traslados pendientes del almacén de terminado. Si el suelo de recepción no tiene accesible ningún bastidor de la familia del viaje, el AGV se lleva el más antiguo y la ficha del bastidor anota la familia de la misión. Las 14 calles de llenos se mantienen mezcladas: los cambios de familia se deben casi siempre a falta temporal de existencias de esa familia entre camiones, y separar calles por familia fragmenta el suelo y deja camiones esperando sitio en el muelle sin reducir esas excepciones en la jornada.

[`existencias.mts`](existencias.mts) prepara las fichas, el panel y las marcas.

### Ambientación

[`exterior.py`](kit/exts/plantasim.simulador/plantasim/simulador/exterior.py) coloca el sol según la fecha, la hora y la orientación de la nave, y enciende las farolas y los proyectores al caer. El motor no registra coches. La ocupación del aparcamiento sale de la plantilla y el reparto modal de su [dimensionado](../scripts/distribucion_planta/calcular_aparcamiento_operativo.py), pero la plaza de cada uno y su hora de llegada son inventadas. En el relevo coinciden los dos turnos. Los coches aparecen y desaparecen en su plaza, sin circular. Quien conduce una carretilla se dibuja mientras trabaja y falta en las paradas de más de dos minutos.

[`planta.mdl`](kit/exts/plantasim.simulador/data/planta.mdl) añade hormigón al suelo y relieve a la pintura de las máquinas sin cambiar su color. Los materiales son de aspecto y no salen de fichas técnicas.

### Contactos

**Revisar contactos**, en **Simulación**, recorre los dos minutos siguientes a paso de 0,1 s y busca con PhysX qué se toca. Cada entrada de la lista lleva a su instante. [`contactos.mts`](contactos.mts) prepara cajas simplificadas de carretillas, AGV, bastidores, camiones, pilares, estanterías, puertas y rampas de muelle, y [`contactos.py`](kit/exts/plantasim.simulador/plantasim/simulador/contactos.py) las mueve con las poses ya calculadas y consulta solapes y barridos. Cada revisión empieza de cero.

Un contacto no cambia ningún horario. Cada retráctil y cada contrapesada tiene una plaza de espera propia (ilustrativa; las contrapesadas siguen sin estacionamiento asignado en la [intralogística](../docs/intralogistica-automatizada.md)) y las retráctiles eligen el pasillo transversal libre cuando cambian de pasillo, de modo que no hay carretillas paradas unas dentro de otras. Los cruces que quedan en movimiento tienen dos causas: (1) entre carretillas en pasillos o huecos `P&D` compartidos, cuando la jornada despacha tareas solapadas sin margen para esperar entre toma y entrega; y (2) entre AGV o de AGV con carretillas, porque las horas de los AGV salen del motor de planta, que no aplica las reservas de cantón y nodo del estudio separado de [tráfico dinámico](../scripts/distribucion_planta/simular_trafico.py) (retener un AGV en el visor falsearía su entrega, y llevar esas reservas al motor exigiría modificarlo y repetir las simulaciones anuales). Quedan fuera las máquinas del taller, la carretilla del horno, las personas, los apoyos entre cada equipo y la carga que mueve, y los bastidores de un camión en marcha. La revisión no acredita seguridad, estabilidad de la carga ni holguras reales.

### Comprobación

```powershell
./visor/omniverse.ps1 -Comprobar
```

Recorre 31 instantes de la jornada en desorden, lee de Omniverse la posición final de cada nodo y [`contrastar_omniverse.mts`](contrastar_omniverse.mts) la compara con las poses, la implantación y los modelos. Mira las máquinas con sus puertas, ejes, amarres y piezas, dónde está cada persona, si sus manos tocan lo que deben y las figuras de oficina. También los AGV, las carretillas, los camiones, el bastidor de cada hueco y los que van en marcha. En **Pieza** cuenta los triángulos de cada superficie, salvo en TAP-01. Falla si algo difiere más de 0,02 mm.

### Vídeo

La opción del menú graba la vista actual. Sin abrir la ventana, este comando graba la jornada completa a 120 veces su velocidad con un recorrido por la nave

```powershell
./visor/omniverse.ps1 -Video build/plantasim/omniverse/turno.mp4
```

A esa velocidad pasan 4 s entre dos fotogramas y una puerta puede abrirse de golpe. Para ver una carga a velocidad real, elige un puesto por su índice en `modelo.unidades` y un tramo en segundos del paquete

```powershell
./visor/omniverse.ps1 -Video build/plantasim/omniverse/lagun.mp4 -Archivo build/plantasim/recursos/turno.jsonl.gz -Vista foco -Puesto 29 -Velocidad 1 -Desde 28951 -Hasta 28981
```

El vídeo lleva la hora y los colores de estado. El recorrido de la cámara está en [`recorrido.mts`](recorrido.mts). El controlador 616.87 con el que se ha probado no figura en la lista de versiones validadas por NVIDIA.
