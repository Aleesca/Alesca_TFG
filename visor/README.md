# Simulador U-45 para Windows

Abre `build/u45/app/U45.exe` desde el repositorio. La aplicación usa WebView2 y Three.js para dibujar la planta. **Nueva simulación** ejecuta el [motor del TFG](../src/simulador/motor.py) a través del [exportador](../scripts/simulacion/exportar_turno.py). Puedes volver a calcular la referencia o introducir una avería en un centro TAP-01. Guarda el turno antes de cambiar de caso si quieres conservarlo. **Abrir turno** comprueba la huella y exige el mismo modelo de planta.

Selecciona un puesto en el plano o en la lista. La franja de color muestra sus estados durante el turno. Pulsa una fase para ir a su inicio. La numeración de las unidades dentro de cada bloque sigue el orden del [plano comercial](../src/distribucion_elegida.py). Los desplazamientos de vehículos entre bloques son ilustrativos. Las flotas sin identificador individual conservan la identidad de la misión. La exportación requiere que todas las piezas hayan salido y que el escenario no tenga desechos sin identificar.

**TAP-01** muestra la pieza terminada y los siete ejes durante el ciclo E1. **Ensayar planeado R80** pausa el turno y usa el tiempo acumulado de avance de la [escena de Blender de la revisión 03](../data/cad/estudio/TAP-01-R80.blend). La fresa salta entre tramos sin representar los enlaces pendientes. La cobertura se aproxima por celdas de 0,8 mm. No se han verificado las interferencias en CAM. Si cambia la trayectoria, hay que actualizar la escena y su mapa de contactos.

## Reconstrucción

Cierra la aplicación. Desde la raíz, con Windows x64, WebView2, .NET Framework 4.8, Git, uv, Node 26, pnpm y Blender 5.3, ejecuta en PowerShell

```powershell
./visor/compilar.ps1
```

El script ejecuta las pruebas del visor con pnpm. Usa `-Blender` para indicar otra ruta al ejecutable. La primera compilación descarga Three.js y el SDK de WebView2. El ejecutable necesita la carpeta `ui` y sus DLL. Para recalcular necesita además el repositorio, uv y el almacén local. La compilación genera las mallas y el turno en `build/`. El paquete comprimido contiene dos líneas JSON, una con los metadatos y otra con el modelo y los eventos en segundos absolutos. Cada tabla empieza por sus nombres de columna. El CSV resume el turno completo y la captura y el vídeo recogen la vista 3D.
