# La planta completa en Omniverse

Los recursos comunes, la jornada de 24 h, los almacenes, los muelles y el patio ya están en el [visor](../visor/README.md#omniverse). Queda el acabado de la planta entera, la revisión física de un tramo y la medida del rendimiento.

**Aparcamiento.** Instanciar turismos en las plazas del plano y respetar los pasos, zonas de transferencia y viales. El [dimensionado](../scripts/distribucion_planta/calcular_aparcamiento_operativo.py) permite plantear la ocupación durante el relevo. Sin registros individuales, el reparto de coches y sus horas serían ambientación.

## Acabado visual y física

Crear capas OpenUSD de edificio, patio, estanterías, vehículos, iluminación y señalización. Kit cargaría los modelos detallados directamente y recibiría de Node los identificadores, las poses y los cambios de estado. Así se conservan las texturas sin trasladar cada material por el espejo. Mantener metros con Y vertical y una sola conversión desde las coordenadas del plano. Usar geometría compartida para las repeticiones y detalle cercano solo donde lo necesite la cámara.

| Elemento | Primer cambio visible | Comprobación |
| --- | --- | --- |
| Nave y patio | Cubierta ocultable, lucernarios, luminarias, luz exterior según la hora y exposición ajustada al pasar por el muelle. | Comparar el mismo plano de día y de noche. Evitar interiores negros y chapa blanca sin detalle. |
| Superficies | [Materiales PBR](https://docs.omniverse.nvidia.com/materials-and-rendering/latest/templates/OmniPBR.html) con textura a escala, rugosidad y relieve. Empezar por pavimento, acero pintado, neumáticos, vidrio y piezas mecanizadas. | Distinguir acero, aluminio y goma con luz rasante. Dejar los colores de diagnóstico en una capa conmutable. |
| Vehículos y personal | Asociar cada modelo al vehículo o, si falta el identificador, a su misión. Dar a los operarios cuerpos articulados con las manos y pies guiados por las poses actuales. | Comprobar enganche, contacto con el suelo, horquillas y agarres al cambiar de cámara y al retroceder. |

Probar [RTX Real-Time 2.0 y DLSS](https://docs.omniverse.nvidia.com/materials-and-rendering/latest/rtx-renderer_rt_overview.html) al navegar. Reservar RTX Interactive con trazado de caminos para fotogramas de presentación y secuencias cuya calidad justifique el tiempo de render. Comparar ambos en una cámara fija y durante una maniobra.

Las máquinas, los vehículos y las cargas siguen trayectorias calculadas. Para la revisión digital, activar PhysX en un tramo corto, con volúmenes de colisión simplificados para pilares, estantes, rampa, ruedas, remolque, mástil y carga. Sincronizar los cuerpos cinemáticos con las poses antes de consultar [solapes y barridos](https://docs.omniverse.nvidia.com/kit/docs/omni_physics/latest/extensions/runtime/source/omni.physx/docs/dev_guide/scene_queries.html). Revisar a paso fijo entre muestras, también si se reproduce a velocidad acelerada. Un salto de tiempo reconstruye el estado. Un contacto detectado genera un aviso y conserva el horario de la simulación. Esto no acredita seguridad, estabilidad de la carga ni holguras reales.

## Referencias visuales

- [FlexSim y Omniverse, 3:12–3:40](https://www.youtube.com/watch?v=m3xdFom5qnk&t=192s). La pantalla partida muestra las cajas en la simulación de eventos discretos y en USD. En la cola aparecen y desaparecen de golpe. En U-45 conviene seguir la carga durante el cambio de soporte y comprobar que la última pose sobre la horquilla coincide con la primera sobre el estante.
- [KION y Accenture, 0:16–0:32](https://www.youtube.com/watch?v=IuWk0C3MzBQ&t=16s). La vista general sitúa estanterías y equipos, con rutas superpuestas. El [primer plano de la carga en 1:04](https://www.youtube.com/watch?v=IuWk0C3MzBQ&t=64s) sirve de referencia para texturas y sombras de contacto. Las tomas de camiones en 0:36 y 2:08 son imágenes reales. La [descripción de KION](https://www.kiongroup.com/en/Newsroom/Story-Categories/Innovation/Article/KION-Teams-with-NVIDIA-and-Accenture-to-Optimize-Supply-Chains-with-AI-Powered-Robots-and-Digital-Twins.html?storyid=55296) explica cómo el sistema de almacén encarga los traslados.
- [Amazon Robotics, 0:26–0:33](https://www.youtube.com/watch?v=-VQLqs6s9y0&t=26s). El contraste entre almacén virtual y físico ayuda a ajustar el brillo del suelo, las luminarias y la visibilidad de los vehículos bajo la carga.
- [BMW, 0:40](https://www.youtube.com/watch?v=g78YHYXXils&t=40s). La integración de plano, robótica, simulación y edificio ilustra el planteamiento de [FactoryExplorer](https://www.nvidia.com/en-us/case-studies/bmw-group-develop/). Interesa poder actualizar una máquina o una estantería sin reconstruir el resto. El exterior en 2:40 sirve de referencia para el aparcamiento.
- En la [secuencia de equipos de almacén de NVIDIA](https://developer-blogs.nvidia.com/wp-content/uploads/2022/12/SimReady-Assets.gif) se aprecia la variedad de acabados y apoyos al desplazar la cámara. En la [vista de 16 cámaras](https://developer-blogs.nvidia.com/wp-content/uploads/2024/07/Grid_video_16_cameras.gif) se distinguen cabeceras numeradas, pasillos y carretillas. Para U-45 conviene combinar una vista general con otra a la altura de las horquillas. Ninguna de las dos secuencias fija los tiempos de servicio.

## Prueba de aceptación

Extender materiales, personal, aparcamiento y cámaras. Medir a 1080p en la RTX 5080 Laptop de 16 GB, a 1× y a velocidad acelerada, en planta, pasillo y patio. Como objetivo inicial, mantener al menos 30 imágenes por segundo en el 95 % de los intervalos de un segundo durante 20 minutos. Registrar memoria gráfica y tiempos de Node, actualización de escena, física y render por separado. Ajustar el detalle con esas medidas.

Al terminar, pasar las instrucciones de manejo y sus límites al [manual del visor](../visor/README.md) y retirar este plan.
