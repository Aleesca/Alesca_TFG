# Intenciones para el simulador en Omniverse

Quiero que el turno del [simulador de Windows](../visor/README.md) se pueda renderizar también en Omniverse y
publicarlo por versiones. La 0.3.0, con la interfaz nueva, los vehículos y la cesta de revenido, está en el README
del visor. **La 0.4.0 no está empezada.** Se empieza en otro hilo, cuando yo lo diga.

## Base y límites

- Parto de `main`, con la versión `simulador-v0.3.0` ya integrada.
- `U45.exe` sigue siendo la aplicación interactiva, con Three.js. Omniverse es una segunda salida para
  imágenes y vídeo. No se incrusta en la aplicación: obligaría a usar un PC con RTX y a mantener dos motores.
- El motor de simulación y sus resultados no cambian. Las decisiones de operación quedan fuera.
- Solo el Haas ST-30L parte de CAD del fabricante. Las demás máquinas son reconstrucciones, y la WIDMA es una
  referencia geométrica, no la máquina elegida. La aplicación no debe presentarlas como modelos exactos.
- Las carreras y los gestos sin fuente se marcan como ilustrativos. No se acreditan holguras ni colisiones.
- No se toca `TFG_Memoria/`.

## Versiones, ramas y PR

- **Numeración propia.** Las etiquetas `v0.1.0` a `v0.4.0` ya existen y son del flujo de trabajo del TFG. Las
  del simulador llevan prefijo, como `simulador-v0.1.0`.
- **Una versión es algo que puedo enseñar; una PR es algo que se puede revisar.** Aquí coinciden: una rama y una
  PR por versión.
- **En serie, no en paralelo.** Cada rama sale de `main` cuando la anterior ya está fusionada.

| Versión | Rama | Qué puedo enseñar |
| --- | --- | --- |
| `simulador-v0.4.0` | `feat/simulador-omniverse` | El turno en Omniverse y un vídeo |
| `simulador-v1.0.0` | — | La versión que lleve a la defensa |

- Un arreglo de una versión ya publicada va en una rama `fix/…` con su PR y sube el último número:
  `simulador-v0.3.1`.
- Al cerrar cada versión: CI en verde, fusión con squash, etiqueta sobre ese commit de `main` y publicación en
  GitHub como preliminar, con el ZIP de la aplicación y tres o cuatro líneas de cambios. El ZIP sirve para ver
  turnos; **Nueva simulación** necesita el repositorio.
- El número de versión se cambia en `visor/package.json`.
- `push`, PR, fusión y publicación necesitan mi visto bueno.

## 0.4.0 · Omniverse

- Escribir la escena en USD con los mismos GLB y el mismo cálculo de poses. El movimiento va grabado en el tiempo
  (`timeSamples`) y se abre en la aplicación que ya tengo en `C:\Omniverse\kit-app-template`.
- Probar primero una Lagun durante un tramo corto con una carga. Si va bien, la planta y un vídeo.
- Vigilar el disco: quedan unos 91 GB y NVIDIA pide 250 GB de almacenamiento. Mi controlador, el 616.87, no está
  en su lista de versiones probadas.

**Se cierra** cuando, en los mismos instantes, las puertas están en la misma posición en `U45.exe` y en Omniverse,
las cotas coinciden y hay un vídeo del turno.

## Referencias

- [AnyLogic con Omniverse](https://www.anylogic.help/anylogic/3d/omniverse.html): escena fija y envío de posiciones.
- [realvirtual-WEB](https://github.com/game4automation/realvirtual-WEB): movimientos descritos como datos. Es AGPL:
  se toman ideas, no código.
- [haasvf2-web](https://github.com/neka-nat/haasvf2-web): control CNC separado de la escena, con licencia MIT.

Cada versión pasa lo suyo al [README del visor](../visor/README.md) y se borra de aquí. Al cerrar la 0.4.0 se
retira este archivo.
