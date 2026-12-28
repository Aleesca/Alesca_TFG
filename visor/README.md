# Simulador U-45 para Windows

Abre `build/u45/app/U45.exe` desde el repositorio. La aplicación usa WebView2 y Three.js para dibujar la planta. **Nueva simulación** ejecuta el [motor del TFG](../src/simulador/motor.py) a través del [exportador](../scripts/simulacion/exportar_turno.py). Puedes volver a calcular la referencia o introducir una avería en un centro TAP-01. Guarda el turno antes de cambiar de caso si quieres conservarlo. **Abrir turno** comprueba la huella y exige el mismo modelo de planta.

Selecciona un puesto en el plano o en la lista. La franja de color muestra sus estados durante el turno. Pulsa una fase para ir a su inicio. La numeración de las unidades dentro de cada bloque sigue el orden del [plano comercial](../src/distribucion_elegida.py). **Ver puesto** acerca la cámara a la unidad seleccionada. El color del suelo y la baliza indican su estado. Los operarios aparecen durante las intervenciones registradas. El selector **Oficinas** permite recorrer la planta baja de SUP-08 y las oficinas de P2 y P3. Las figuras administrativas son decorativas y quedan fuera del recuento de operarios.

El [catálogo 3D](../data/cad/estudio/nave.glb.gz) reúne mallas del prototipo local de motorización. Proceden de `buildFactory.ts` y de los modelos de maquinaria, mobiliario, personal, vehículos y piezas de `src/scene/models`. Las unidades comparten geometría y se ajustan a las bahías del plano. Los gestos, los movimientos internos de las máquinas y la ocupación de los almacenes son ilustrativos. Los vehículos recorren un camino corto entre accesos del [grafo de pasillos](../scripts/distribucion_planta/_encaje_iu_grafo.py) durante el intervalo de cada misión. La vista no resuelve el tráfico ni la posición dentro de la bahía. Las flotas sin identificador individual conservan la identidad de la misión. La exportación requiere que todas las piezas hayan salido y que el escenario no tenga desechos sin identificar.

**Ver pieza** enseña lo que ocurre en el puesto seleccionado con el mismo reloj del turno. Puedes parar, retroceder o saltar a una fase sin perder la correspondencia con el motor. Un puesto libre conserva la última pieza que trabajó.

En TAP-01 se reproduce el ciclo completo, con los tres mandrinados, los cambios de herramienta, los relevos de aprietes y el planeado con arco R80. Las trayectorias salen de `recorrido_tap01` en el [cálculo del ciclo](../scripts/fabricacion/calcular_ciclo_tapa.py). El [programa de Fusion Manufacture](../scripts/definicion_piezas/fusion/generar_cam_tap01.py) las genera como operaciones CAM y contrasta el NC con ellas. Cada fase del motor dura más que sus movimientos. La herramienta espera esa diferencia en el punto de cambio. La retirada del sobrematerial se aproxima por celdas de 0,8 mm a partir de la [escena de Blender](../data/cad/estudio/TAP-01-R80.blend). Si cambia el planeado, hay que actualizar la escena y su mapa de contactos. Las posiciones de los aprietes proceden del [útil de estudio](../scripts/fabricacion/amarres/util_tap01.py) y su apertura es ilustrativa.

En las demás operaciones, [`exportar_piezas.py`](../scripts/simulacion/exportar_piezas.py) agrupa las caras de los STEP según la operación que las trabaja. El color distingue la superficie bruta, la semiacabada, la acabada y la que está en curso. El tiempo de corte de la fase se reparte por igual entre las superficies. Ese reparto, el orden de las pasadas y el giro del cigüeñal son ilustrativos. La culata usa los diámetros de herramienta de las [rutas de fabricación](../docs/rutas-fabricacion.md). Las muelas y los útiles de torno del cigüeñal son esquemáticos. La preforma se dibuja con la forma acabada, sin sobrematerial. La vista no representa la cinemática de las máquinas ni comprueba colisiones.

## Reconstrucción

Cierra la aplicación. Desde la raíz, con Windows x64, WebView2, .NET Framework 4.8, Git, uv, Node 26, pnpm y Blender 5.3, ejecuta en PowerShell

```powershell
./visor/compilar.ps1
```

El script ejecuta las pruebas del visor con pnpm. Usa `-Blender` para indicar otra ruta al ejecutable. La primera compilación descarga Three.js y el SDK de WebView2. El ejecutable necesita la carpeta `ui` y sus DLL. Para recalcular necesita además el repositorio, uv y el almacén local. La compilación genera las mallas y el turno en `build/`. El paquete comprimido contiene dos líneas JSON, una con los metadatos y otra con el modelo y los eventos en segundos absolutos. Cada tabla empieza por sus nombres de columna. El CSV resume el turno completo y la captura y el vídeo recogen la vista 3D.
