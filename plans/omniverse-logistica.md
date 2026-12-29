# Una jornada de la planta U-45 en Omniverse

Propuesta para que Kit sea la aplicación principal. El primer recorrido debe permitir seguir un bastidor desde el remolque hasta su hueco, ver cómo sale otro hacia el taller y comprobar cómo un camión se lleva producto terminado. Al volver atrás, cada carga tiene que estar en el mismo sitio que en la primera reproducción.

## Qué conservar y qué cambiar

La [aplicación de Kit](../visor/README.md#omniverse) ya usa RTX. [Node](../visor/gemelo.mjs) evalúa el turno y los gestos, [el espejo](../visor/espejo.mjs) envía las diferencias y [la extensión](../visor/kit/exts/u45.simulador/u45/simulador/escena.py) actualiza las transformaciones en Fabric. Conservar ese recorrido para máquinas, personas y piezas permite concentrar el trabajo en la logística y el acabado visual.

Separar la preparación de datos y modelos de la [compilación de Windows](../visor/compilar.ps1). Hoy Kit lee de `build/u45/app/ui`. Debe poder arrancar, recalcular y exportar sin compilar WebView2. Mantener el visor ligero como referencia mientras se comprueban búsqueda, selección, avisos, averías, vistas de pieza y oficinas, guardado, reapertura, balance, imagen y vídeo. Eliminarlo exigiría decidir si se renuncia a abrir la planta en equipos sin RTX.

El [almacén actual](../visor/nave.mjs#L198) es una malla fija con ocupación ilustrativa. El espejo omite las mallas con mapa de color y no transmite coordenadas de textura. La escena usa `UsdPreviewSurface`, un cielo y una luz direccional. Cambiar solo el modo RTX dejaría esas limitaciones.

## Primero, una jornada que cuadre

1. **Reloj.** Ampliar el [exportador](../scripts/simulacion/exportar_turno.py) y el [lector](../visor/turno.mjs) con una versión de paquete para 24 h. Conservar la lectura de los turnos de 8 h y su huella. El día productivo va de las 22 h a las 22 h siguientes según el [horario de muelles](../docs/distribucion-planta.md#L1086). Usar segundos absolutos, un origen de calendario común y ventanas `[inicio, fin)`. Convertir los minutos de muelles una sola vez. Mostrar el cambio de fecha también en la barra y el vídeo. Ampliar las llegadas del piloto para cubrir la ventana tras el calentamiento y vaciar después para conciliar las piezas.
2. **Apertura.** Reconstruir el estado inmediatamente anterior al primer evento de la ventana a partir de la misma ejecución. Incluir bastidores llenos, parciales y vacíos, material retenido, cargas en tránsito, vehículos en espera o atracados y pedidos pendientes. Una reserva objetivo o un mínimo anual no determinan dónde estaba cada carga a las 22 h. Si solo hay saldos agregados, identificar como ilustrativa la distribución en huecos.
3. **Una sola historia.** El exportador reúne las misiones del taller, una réplica identificada de muelles, la reposición y las expediciones de la misma jornada y escenario. Guardar origen, semilla cuando proceda y versión. Conservar cada bastidor por identificador, familia, contenido y cantidad de piezas. Cada transferencia registra instante, orden de desempate, origen, destino, vehículo y misión o cita. Separar la ubicación física del estado de calidad y de la reserva comercial.

| Movimiento | Fuente y momento del cambio |
| --- | --- |
| Camión de entrada → OP-IN | Usar la descarga efectiva y las calles de [recepción](../scripts/distribucion_planta/replantear_op_in.py). Conservar la devolución de vacíos de preforma. |
| OP-IN → ALM-ENT → recepción de línea | Reutilizar las [misiones del taller](../src/simulador/planta.py) y sus listas de piezas. En `recogida_s` la carga pasa al vehículo y en `entrega_s` al destino. Identificar cuándo queda disponible. |
| Último puesto → ALM-PT | Las misiones desde CUL-04, TAP-04 y OP-140 depositan la carga en la interfaz del almacén. Distinguir las piezas expedibles de las retenidas o destinadas a muestra. |
| ALM-PT → OP-OUT → camión | Preparar el pedido S-01 y descontarlo de cada ubicación cuando sale de ella. Registrar aparte los retornables del cliente S-02 en la zona de vacíos de ALM-PT. |

El punto delicado es unir dos escalas de tiempo. El piloto admite piezas al ritmo de producción y ya genera viajes desde OP-IN. La [reposición](../scripts/simulacion/comprobar_reposicion.py) utiliza colas horarias y el [balance de entregas](../scripts/simulacion/comprobar_entregas_cliente.py) comprueba citas con producción agregada. Para reproducir la jornada, vincular cada retirada a material disponible y cada expedición a un pedido completo. Un viaje ya registrado se reutiliza una sola vez. La retirada física de un hueco y el consumo que activa la reposición pueden ocurrir en momentos distintos.

Para el primer ensayo, elegir una jornada interior a la semana productiva y conservar el día anterior para reconstruir las cargas que cruzan el corte. Contrastar las cantidades de cada cita con la [regla de reposición y los vacíos](../docs/distribucion-planta.md#L752). Si la cantidad autorizada difiere de la prevista por el modelo de muelles, actualizar el servicio y volver a calcular la agenda antes de emparejar los viajes. Las [colas de retráctiles](../scripts/plantilla/colas_almacen.py) permiten contrastar la capacidad de servicio, pero hace falta identificar qué carga atiende cada maniobra. Registrar por separado lo calculado, lo interpolado y lo que carezca de traza.

Si falta material, espacio o tiempo, señalar la primera incompatibilidad con familia, cita y misión. Si se quiere que la falta de material detenga una máquina, hay que introducir esa restricción en la simulación y recalcular. El reproductor debe conservar los tiempos registrados. Cuando solo se conoce la duración total de un servicio, identificar como ilustrativo el reparto de movimientos individuales dentro de ese intervalo.

## Qué se vería en pantalla

**Almacenes.** Generar estanterías de cinco niveles a partir del [encaje comercial](../scripts/distribucion_planta/calcular_encaje_comercial.py) y comprobarlas sobre la implantación elegida. Identificar cada hueco por almacén, pasillo, lado, columna y nivel. Reservar las posiciones de transferencia entre vehículos y retráctiles. Seguir el mismo bastidor sobre las horquillas, en la mesa y en el hueco, sin dibujar a la vez la carga genérica del AGV. Representar las tres familias con sus preformas y piezas terminadas, y mantener visibles las plazas libres y los bastidores vacíos.

**Muelles.** Exportar del [simulador de muelles](../scripts/simulacion/dimensionar_muelles_des.py) la llegada, la admisión, los cambios de espera, el inicio de maniobra, el atraque, la manipulación, el cierre y la salida efectiva. Registrar la plaza y el inicio real de salida cuando el modelo los asigne. Estar listo para salir puede preceder a la autorización de maniobra. Mostrar IN-1, IN-2, OUT-1 y OUT-2, las cuatro esperas de la implantación y las que habilite el escenario. Respetar una maniobra simultánea en la playa y la prioridad de las salidas.

**Patio.** Usar las poses de tractora y semirremolque del [cálculo de maniobras](../scripts/distribucion_planta/comprobar_maniobras.py) con la salida hacia el sur. Alinear los ejes de las puertas con el [plano de I-12](../data/emplazamiento/resultados/tarancon-implantacion-maniobras.dwg) antes de combinar coordenadas. Comprobar el retroceso para cada puerta. El enlace hasta la calle y los tramos de espera que no tengan trayectoria calculada se mostrarían como ilustrativos. Animar articulación, dirección, rodadura, luces, puerta y rampa en su fase.

**Aparcamiento.** Instanciar turismos en las plazas del plano y respetar los pasos, zonas de transferencia y viales. El [dimensionado](../scripts/distribucion_planta/calcular_aparcamiento_operativo.py) permite plantear la ocupación durante el relevo. Sin registros individuales, el reparto de coches y sus horas serían ambientación.

**Manejo.** Añadir vistas de recepción, expedición, pasillo y patio. Al seleccionar un bastidor, mostrar familia, piezas, estado, ubicación y siguiente traslado. Al elegir un camión, mostrar cita, puerta y carga pendiente. Ofrecer un salto al siguiente movimiento y un resumen por familia con existencias, huecos libres, cargas en tránsito y expediciones. Recuperar el estado desde cortes periódicos y aplicar los eventos posteriores en orden para poder retroceder. Si la reserva amortigua las oscilaciones del día, resaltar los huecos que cambiaron durante la última hora sin exagerar el llenado.

## Acabado visual y física

Crear capas OpenUSD de edificio, patio, estanterías, vehículos, iluminación y señalización. Kit cargaría los modelos detallados directamente y recibiría de Node los identificadores, las poses y los cambios de estado. Así se conservan las texturas sin trasladar cada material por el espejo. Mantener metros con Y vertical y una sola conversión desde las coordenadas del plano. Usar geometría compartida para las repeticiones y detalle cercano solo donde lo necesite la cámara.

| Elemento | Primer cambio visible | Comprobación |
| --- | --- | --- |
| Nave y patio | Cubierta ocultable, lucernarios, luminarias, luz exterior según la hora y exposición ajustada al pasar por el muelle. | Comparar el mismo plano de día y de noche. Evitar interiores negros y chapa blanca sin detalle. |
| Superficies | [Materiales PBR](https://docs.omniverse.nvidia.com/materials-and-rendering/latest/templates/OmniPBR.html) con textura a escala, rugosidad y relieve. Empezar por pavimento, acero pintado, neumáticos, vidrio y piezas mecanizadas. | Distinguir acero, aluminio y goma con luz rasante. Dejar los colores de diagnóstico en una capa conmutable. |
| Existencias | [Instancias USD](https://docs.omniverse.nvidia.com/usd/latest/learn-openusd/independent/modularity-guide/instancing.html) por tramos de estantería con identificadores de hueco. Mantener aparte los bastidores que se mueven. | Retirar una carga de una posición intermedia sin desplazar las demás. La nube actual del espejo solo enseña las primeras posiciones. |
| Vehículos y personal | Asociar cada modelo al vehículo o, si falta el identificador, a su misión. Dar a los operarios cuerpos articulados con las manos y pies guiados por las poses actuales. | Comprobar enganche, contacto con el suelo, horquillas y agarres al cambiar de cámara y al retroceder. |

Probar [RTX Real-Time 2.0 y DLSS](https://docs.omniverse.nvidia.com/materials-and-rendering/latest/rtx-renderer_rt_overview.html) al navegar. Reservar RTX Interactive con trazado de caminos para fotogramas de presentación y secuencias cuya calidad justifique el tiempo de render. Comparar ambos en una cámara fija y durante una maniobra.

Las máquinas, los vehículos y las cargas siguen trayectorias calculadas. Para la revisión digital, activar PhysX en un tramo corto, con volúmenes de colisión simplificados para pilares, estantes, rampa, ruedas, remolque, mástil y carga. Sincronizar los cuerpos cinemáticos con las poses antes de consultar [solapes y barridos](https://docs.omniverse.nvidia.com/kit/docs/omni_physics/latest/extensions/runtime/source/omni.physx/docs/dev_guide/scene_queries.html). Revisar a paso fijo entre muestras, también si se reproduce a velocidad acelerada. Un salto de tiempo reconstruye el estado. Un contacto detectado genera un aviso y conserva el horario de la simulación. Esto no acredita seguridad, estabilidad de la carga ni holguras reales.

### Vehículos disponibles

Los modelos de camiones, remolques y tráfico disponibles en este equipo son solo para uso local. Los permisos para incluirlos en el TFG o en un vídeo siguen pendientes de comprobación.

**Uso local de los modelos de vehículos.** Antes de integrarlos, añadir a `.gitignore` las rutas del proyecto que vayan a contener esos archivos, incluidos los modelos y las texturas que se extraigan o conviertan. Comprobar que Git los ignora y mantenerlos fuera de los commits.

Empezar con una tractora y un semirremolque propios ajustados al vehículo de estudio. Para incorporar un modelo autorizado en USD, GLB o FBX, comprobar escala, batalla, pivote de la quinta rueda, ejes, altura del piso, apertura de puertas, materiales y niveles de detalle. Separar las mallas visuales de los volúmenes usados para comprobar la maniobra. Si el vehículo tiene otra geometría, revisar su barrido antes de atribuirle los resultados del convencional.

## Referencias visuales

- [FlexSim y Omniverse, 3:12–3:40](https://www.youtube.com/watch?v=m3xdFom5qnk&t=192s). La pantalla partida muestra las cajas en la simulación de eventos discretos y en USD. En la cola aparecen y desaparecen de golpe. En U-45 conviene seguir la carga durante el cambio de soporte y comprobar que la última pose sobre la horquilla coincide con la primera sobre el estante.
- [KION y Accenture, 0:16–0:32](https://www.youtube.com/watch?v=IuWk0C3MzBQ&t=16s). La vista general sitúa estanterías y equipos, con rutas superpuestas. El [primer plano de la carga en 1:04](https://www.youtube.com/watch?v=IuWk0C3MzBQ&t=64s) sirve de referencia para texturas y sombras de contacto. Las tomas de camiones en 0:36 y 2:08 son imágenes reales. La [descripción de KION](https://www.kiongroup.com/en/Newsroom/Story-Categories/Innovation/Article/KION-Teams-with-NVIDIA-and-Accenture-to-Optimize-Supply-Chains-with-AI-Powered-Robots-and-Digital-Twins.html?storyid=55296) explica cómo el sistema de almacén encarga los traslados.
- [Amazon Robotics, 0:26–0:33](https://www.youtube.com/watch?v=-VQLqs6s9y0&t=26s). El contraste entre almacén virtual y físico ayuda a ajustar el brillo del suelo, las luminarias y la visibilidad de los vehículos bajo la carga.
- [BMW, 0:40](https://www.youtube.com/watch?v=g78YHYXXils&t=40s). La integración de plano, robótica, simulación y edificio ilustra el planteamiento de [FactoryExplorer](https://www.nvidia.com/en-us/case-studies/bmw-group-develop/). Interesa poder actualizar una máquina o una estantería sin reconstruir el resto. El exterior en 2:40 sirve de referencia para el aparcamiento.
- En la [secuencia de equipos de almacén de NVIDIA](https://developer-blogs.nvidia.com/wp-content/uploads/2022/12/SimReady-Assets.gif) se aprecia la variedad de acabados y apoyos al desplazar la cámara. En la [vista de 16 cámaras](https://developer-blogs.nvidia.com/wp-content/uploads/2024/07/Grid_video_16_cameras.gif) se distinguen cabeceras numeradas, pasillos y carretillas. Para U-45 conviene combinar una vista general con otra a la altura de las horquillas. Ninguna de las dos secuencias fija los tiempos de servicio.

## Orden de ejecución y pruebas de aceptación

1. **Kit independiente y escena piloto.** Preparar los recursos comunes sin WebView2. Iluminar una puerta de entrada y un pasillo con cinco niveles. Probar una sola transferencia de principio a fin, con cámara exterior, desde el muelle y desde el hueco. Comparar el aspecto y el coste por fotograma con la misma cámara en la escena actual.
2. **Jornada y existencias.** Conciliar las tres familias y los retornables antes de ampliar el detalle gráfico. Para cada familia, recinto y estado comprobar que apertura más entradas menos salidas coincide con el cierre. Contrastar piezas y bastidores por separado. Exigir un único sitio por carga, un solo ocupante por hueco y ningún saldo negativo. Incluir una avería, un pedido aplazado, una carga en tránsito al abrir y una operación que cruce medianoche.
3. **Dos almacenes y cuatro muelles.** Comprobar que la carga real de cada visita coincide con sus movimientos, que las maniobras no se solapan y que no se asigna dos veces la misma puerta. Comparar el estado en reproducción continua, al retroceder y al abrir directamente un instante. Ampliar el [contraste de Omniverse](../visor/contrastar_omniverse.mjs) a vehículos, bastidores, camiones y vista Pieza.
4. **Planta completa.** Extender materiales, personal, aparcamiento y cámaras. Medir a 1080p en la RTX 5080 Laptop de 16 GB, a 1× y a velocidad acelerada, en planta, pasillo y patio. Como objetivo inicial, mantener al menos 30 imágenes por segundo en el 95 % de los intervalos de un segundo durante 20 minutos. Registrar memoria gráfica y tiempos de Node, actualización de escena, física y render por separado. Ajustar el detalle con esas medidas.

Al incorporar cada fase, pasar las instrucciones de manejo y sus límites al [manual del visor](../visor/README.md) y retirar la parte cumplida del plan.
