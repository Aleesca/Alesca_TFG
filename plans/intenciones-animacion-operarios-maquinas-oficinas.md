# Intenciones para animar a los operarios, las máquinas y las oficinas

Quiero que en el [simulador de Windows](../visor/README.md) se entienda qué hace cada persona y cómo maneja su
máquina, que la gente vaya andando de un puesto a otro y que las oficinas tengan vida. **Nada de esto está
empezado.** Se empieza cuando yo lo diga, después del estudio de los tiempos a pie en la simulación.

## De dónde parto

- El operario son dos piezas rígidas y solo mueve un brazo, igual en todas las tareas. Aparece al empezar la tarea
  y desaparece al acabarla.
- La puerta abre y cierra en un porcentaje de la fase, así que en una carga larga va a cámara lenta. La pieza
  aparece a mitad de la carga sin que nadie la lleve. El corte es un vaivén.
- Las figuras de las oficinas están fundidas con el edificio y no se pueden mover.
- El prototipo de motorización ya tenía este mismo operario con cadera, rodillas, hombros, codos, torso y cabeza
  (`src/scene/models/workers.ts`), y sus posturas de oficina, reunión y taller (`FactoryEngine.ts`). Se perdieron
  al exportarlo a `nave.glb.gz`.

## Límites

- Estas PR no cambian el motor, sus duraciones ni sus resultados. Cada gesto cabe dentro de la fase que le toca.
- La postura depende solo del instante. Se puede pausar, retroceder y saltar, y Omniverse recibe lo mismo que
  `U45.exe`.
- El reparto de los gestos dentro de una fase es ilustrativo y la aplicación lo dice. No se acreditan holguras,
  ergonomía ni colisiones.
- Sin personajes ni animaciones de terceros. Habría que adaptarlos a cada puesto, a la exportación y a su licencia.
- Sin dedos, caras, captura de movimiento ni tráfico de personas.
- No se toca `TFG_Memoria/`.

## Cómo se construye

- **Operario.** Se vuelve a exportar desde el prototipo en once partes rígidas con sus articulaciones. Un módulo
  nuevo, `personas.mjs`, calcula la postura. Las figuras de oficina usan el mismo módulo.
- **Ocho gestos.** Puerta y marcha, colocar con dos manos, amarrar, rebabar, medir y leer, vigilar el panel, andar
  y estar sentado.
- **Contacto de verdad solo donde se ve.** La mano toca la pieza, el tirador, el amarre y la herramienta de
  rebabado, con el codo resuelto por trigonometría. El operario se acerca e inclina antes de alcanzar. No se
  estiran los brazos.
- **Seis plantillas de tarea.** Carga, descarga, cambio de amarre, manipulación, rebabado y control. Cada una tiene
  acciones con segundos fijos y una parte que se alarga o se repite hasta llenar la fase. Si la fase es más corta
  que las acciones, se comprimen todas a la vez. Solo se escribe aparte lo que no encaja.
- **Una sola secuencia** en `maquinas.json` mueve a la vez persona, puerta, amarre y pieza. Sustituye a las rampas
  del 15 % en [`poses.mjs`](../visor/poses.mjs).

### Secuencias de partida

| Fase | Reparto en segundos |
| --- | --- |
| `TAP-01`, carga y amarre (30 s) | Abrir 2,5 · soplar 2,5 · tomar 2 · acercar 3 · dejar 3 · retirar 1,5 · amarrar 7 · mirar el asiento, el resto |
| `TAP-01`, verificación (24 s) | Comprobar referencias, el resto · retirar 2 · cerrar 2,5 · ir al panel 2 · marcha 1 |
| `OP-20`, carga (9 s) | Guiar la forja a la cuna 2,5 · comprobar el tope 3,5 · retirar 1,5 · validar 1,5 |
| `CUL-01`, relevo de bridas (90 s) | El desglose de [rutas de fabricación](../docs/rutas-fabricacion.md), que ya da los pasos |

### Cómo se mueve cada pieza

- La tapa la lleva una persona con las manos, y la culata, con las dos y pegada al cuerpo.
- La forja del cigüeñal pesa 30,4 kg y nunca se levanta a pulso. En `OP-20` la persona la guía hasta la cuna y la
  introduce el pórtico, como prevé el [método humano](../scripts/plantilla/analizar_metodo_humano_sup03.py). No hay
  modelo de la cuna ni del pórtico, así que esa parte será un esquema y se dirá.
- El marco superior de la culata se coloca con pluma. Faltan en el visor las 19 plumas ligeras de `CUL-01-A`. Hace
  falta un modelo sencillo y su sitio en cada plaza.

## Versiones, ramas y PR

Una rama y una PR por versión, en serie, porque todas tocan `nave.mjs`. Cada una sale de `main` con la anterior
fusionada. `push`, PR, fusión y publicación necesitan mi visto bueno.

| Versión | Rama | Qué puedo enseñar |
| --- | --- | --- |
| `simulador-v0.5.0` | `feat/simulador-tapa-piloto` | Una tapa cargada, amarrada y mecanizada de principio a fin |
| `simulador-v0.6.0` | `feat/simulador-tareas` | Cada puesto con su tarea reconocible |
| `simulador-v0.7.0` | `feat/simulador-recorridos` | Las personas andando entre puestos |
| `simulador-v0.8.0` | `feat/simulador-oficinas` | Las tres plantas de oficinas en movimiento |

En todas, antes de cerrar:

- las pruebas del visor pasan, también al consultar los instantes en desorden
- el contraste con Omniverse incluye las manos, la pieza y la posición de la persona
- la fluidez en **Planta** y **Puesto** se mide antes y después en el mismo equipo y no empeora a la vista

### 0.5.0 · Tapa piloto

Un solo puesto, **Mecanizado de tapa 1**, para comprobar la idea antes de extenderla. En este orden:

1. La secuencia de puerta, pieza y amarre en segundos, todavía con el operario actual.
2. El operario articulado, en toda la planta y con sus gestos en este puesto.
3. Las manos en contacto con la tapa, el tirador, el amarre y el panel.
4. En **Puesto**, los ejes siguen la trayectoria real que ya usa **Pieza**. En las dos vistas, el brazo cambia la
   herramienta en unos 2 s y el resto de la fase espera.

**Está bien si** la tapa va de las manos al útil sin saltos, las manos salen antes de cerrar, la puerta sigue abierta
hasta acabar la verificación, el nuevo apriete sujeta antes de soltar el anterior y todo se ve igual hacia atrás.

### 0.6.0 · Tareas y máquinas

1. Bancos de recepción, rebabado y control. Al rebabar, el movimiento es corto y repetido. Al medir, la persona
   está quieta, lee y mira la pantalla.
2. Culata, con el relevo de bridas y las plumas.
3. Cigüeñal, con carga asistida. Los ejes pasan a aproximación rápida, avance y retirada, y los giros arrancan y
   paran con rampa.
4. Lavadoras, inducción y horno. El horno conserva la puerta batiente y el carro del W 2200, no la guillotina del
   vídeo.

**Está bien si** reconozco la tarea sin leer el panel, ninguna forja se levanta a pulso y una avería congela el
gesto y lo retoma donde estaba.

### 0.7.0 · Recorridos

- Cada persona es la misma todo el turno. Sale cuando acaba la tarea anterior o cuando la llaman, lo que ocurra
  después, y llega justo al empezar. Los eventos actuales ya bastan para calcularlo.
- Camina por el [grafo de pasillos](../scripts/distribucion_planta/_encaje_iu_grafo.py). Si está libre, espera en
  su último puesto.
- **Va después de corregir los tiempos a pie en el motor,** en la rama `fix/simulacion-tiempos-a-pie`. Hoy cobra
  lo mismo entre dos máquinas cualesquiera de un recurso, estén juntas o lejos, y muchos viajes no caben.
- **Si aun así un viaje exige más de 2 m/s,** por ejemplo en un turno guardado antes de la corrección, no se dibuja a
  nadie corriendo. La figura se desvanece en el origen, aparece en el destino y ese puesto indica **En camino**.
- A partir de 30× no se dibuja la zancada, solo el desplazamiento.

**Está bien si** nadie está en dos sitios a la vez, nadie corre y el recuento de operarios trabajando no cambia.

### 0.8.0 · Oficinas

- Se separan las diez figuras de la malla del edificio y se conserva su sitio.
- Teclean, leen y paran, cada una a su ritmo y con el cuerpo casi quieto. Una reunión en la sala de la segunda
  planta, con tres o cuatro figuras más, es opcional.
- Siguen siendo decorativas y fuera del recuento.

## Decisión mía pendiente

- **Vestuario.** En los vídeos de Toyota, BMW y Honda llevan gorra, gafas y guantes, y nadie lleva casco en el
  mecanizado. Propuesta: cambiar el casco por gorra y gafas y dejar el chaleco, porque aquí circulan AGV y una
  contrapesada.

## Referencias en vídeo

Sirven para el orden de los gestos y el ambiente. Son vídeos promocionales y montados, así que no dan tiempos de
ciclo. No se ha encontrado ninguno con una persona cargando y amarrando dentro de un centro cerrado, ni una línea
moderna de Toyota mecanizando culatas.

| Qué se ve | Vídeo |
| --- | --- |
| Una persona guía el cigüeñal colgado, con guantes (0:23), en la línea de montaje | [Toyota Alabama](https://www.youtube.com/watch?v=wm7HxVq9OMI) |
| Línea de cigüeñales con pórtico (1:55) y carros con bandejas (0:51) | [Línea para BMW, NSH](https://www.youtube.com/watch?v=NGjrOxdThHw) |
| Apilar piezas en bandeja (1:46) y banco de control con dos pantallas (1:50) | [Honda Anna](https://www.youtube.com/watch?v=jiiaHCMVZjA) |
| Pasillos peatonales y ropa de trabajo | [Toyota West Virginia](https://www.youtube.com/watch?v=qmddEU2h2CM), [BMW Steyr](https://www.youtube.com/watch?v=A3TDHfYPQjo) |
| Cigüeñal con eslinga, asentado con las dos manos (0:45) | [Cull's Auto Machining](https://www.youtube.com/watch?v=I5bmKJ09XwY) |
| Cambio de herramienta con doble brazo, unos 2 s por cambio (0:55) | [Haas VF-3](https://www.youtube.com/watch?v=vHsW3LM633U) |
| Rebabado de aluminio con lima neumática (0:10) | [Nitto Kohki](https://www.youtube.com/watch?v=mkK6V5fd5jk) |
| Medición de cilindros con reloj comparador (1:30) | [Hagerty](https://www.youtube.com/watch?v=VXiN1lNZ7TY) |
| Reunión vista desde arriba (0:00) y ciclo de andar (0:00) | [Oficina](https://www.youtube.com/watch?v=uWQ_8CtvzoY), [marcha](https://www.youtube.com/watch?v=vq9A5FD8G5w) |

En esas líneas cargan sobre todo robots y pórticos. Aquí cargan personas, porque así lo asigna el motor. Copiar los
robots o las líneas continuas sería falso.
