# Recálculo a partir de las entradas efectivas

Git conserva el código y las versiones de la copia portable. SQLite conserva los resultados publicados. La misma regla se aplica a los cálculos de fabricación, costes, emplazamiento, geometría, plantilla y simulación. Se repite el trabajo cuando cambian las entradas efectivas o una operación que puede cambiar el resultado. También se aplica a los productores que generan archivos fuera de SQLite.

## Por qué se repetía trabajo

- [`verificar`](../scripts/infra/gestionar_datos.py#L52) comprueba la integridad del almacén, las huellas y la equivalencia de los documentos reconstruidos. Esa comprobación sigue siendo necesaria para recuperar y validar la copia portable.
- [`vigencia`](../scripts/infra/gestionar_datos.py#L311) informa de diferencias en las dependencias declaradas. La consulta global comprueba referencias directas. La consulta de un documento también sigue los derivados que declaran huellas. Ambos modos terminan sin ejecutar productores. `--solo-datos` excluye las discrepancias de código y las rutas ausentes.
- Productores de distintos ámbitos incluyen en la salida las huellas completas de sus entradas. Si se regenera solo para actualizar una huella, la salida cambia incluso cuando conserva los mismos valores técnicos. El siguiente consumidor puede entonces pedir otra revisión por el mismo cambio editorial. Hay ejemplos en [coste laboral](../scripts/fabricacion/calcular_costes_laboral.py#L325), [sensibilidad AHP](../scripts/emplazamiento/calcular_sensibilidad_ahp.py#L321), [encaje comercial](../scripts/distribucion_planta/calcular_encaje_comercial.py#L1040) e [intralogística](../scripts/simulacion/dimensionar_intralogistica_u45.py#L1456).
- Las pruebas de igualdad completa mezclaban la reproducibilidad técnica con la coincidencia de las huellas históricas. Las verificaciones de muelles, intralogística, cobertura y costes laboral y de nave comparan ahora el contenido del resultado sin exigir que se actualicen esas huellas. Las [pruebas rápidas](../tests/README.md#cómo-ejecutar) excluyen las campañas marcadas `slow`.

## Decisión de arquitectura

Aplicar **comparación directa de entradas efectivas** en Python con el resultado que ya existe en SQLite. El productor conoce los valores, unidades y condiciones que utiliza. Si cambia un productor, revisar lo que publica y detener la propagación hacia cada consumidor que sigue recibiendo el mismo valor. Git sirve para localizar cambios de código y SQLite sigue siendo el almacén de referencia.

| Alternativa considerada | Encaje en este repositorio |
| --- | --- |
| Corte temprano al estilo de Bazel | Adoptamos el principio de detener la propagación cuando los valores consumidos siguen iguales. Adoptar el ejecutor exigiría declarar acciones y exponer como entradas independientes los valores que hoy se leen de SQLite. |
| DVC | La caché por etapa encaja si hay artefactos independientes que vale la pena recuperar. Con la copia SQLite comprimida como entrada de toda una etapa, una edición de cualquier documento seguiría invalidándola. Habría que publicar proyecciones adicionales. |
| Snakemake | El grafo de reglas sería útil para coordinar muchas ejecuciones por archivo. Para distinguir campos del mismo documento SQLite, seguiríamos teniendo que definir las proyecciones y representarlas en las reglas. |
| Una firma por entrada o una tabla de ejecuciones en SQLite | Puede ayudar si hay que recuperar muchos resultados para distintas configuraciones. Para comparar con la única publicación vigente, los lectores y los valores ya guardados bastan. |

Se puede extender la comparación productor a productor. Los cálculos baratos pueden ejecutarse directamente cuando comparar requiera más esfuerzo. La decisión se apoya en los casos observados durante el uso y en las dependencias del código. Los criterios de aceptación comprueban qué cambios necesitan trabajo.

## Cuándo ejecutar

| Cambio | Trabajo necesario |
| --- | --- |
| Prosa, formato o una métrica que el consumidor no lee | Conservar el cálculo de ese consumidor. Revisar la presentación o el esquema si se editaron. |
| Valor, unidad, ID, orden o condición que el consumidor utiliza y que cambia su entrada efectiva | Ejecutar el cálculo afectado. Revisar en cada consumidor directo qué valores publicados cambiaron antes de ejecutar el siguiente. |
| Fórmula, código importado, parámetros, configuración o versión de una herramienta que puede alterar el resultado | Ejecutar el cálculo afectado con su configuración de publicación y comprobar los resultados. Una refactorización de efecto incierto requiere la regresión del cálculo afectado. |
| Falta un resultado o una entrada, cambió el esquema de una entrada o no se puede acreditar la equivalencia | Revisar primero la entrada o el resultado intermedio. Ejecutar el productor afectado si el resultado falta o la equivalencia no puede verificarse con el registro disponible. |
| Cambio exclusivo de un campo publicado que no interviene en el cálculo | Actualizar ese campo, sus validaciones y los consumidores que lo usan. Conservar el cálculo si las entradas efectivas siguen siendo las mismas. |

Un cambio de commit sirve para localizar código y datos que conviene revisar. Git versiona el `.sqlite.gz` como un binario completo y puede haber cambios locales antes del commit. Para comprobar un dato hay que comparar el valor de la copia de referencia con el de la copia de trabajo. Una coincidencia de huellas declaradas tampoco cubre código o dependencias que el productor nunca registró.

Por ejemplo, intralogística usa `MotorManutencion` y construye una referencia determinista para el contraste del núcleo. Esta referencia también consulta los tiempos de ruta y el recuento de puestos. Revisar esas entradas antes de reutilizar el contraste. [Contraste del núcleo](../scripts/simulacion/dimensionar_intralogistica_u45.py#L775) · [Referencia determinista](../scripts/simulacion/simulacion_determinista/simulacion_determinista.py#L22)

Si una entrada se obtiene de otro cálculo, hay que resolver primero los cambios efectivos de ese productor. Comparar un resultado intermedio todavía sin actualizar con el resultado anterior puede dar una coincidencia engañosa. Una vez actualizado o revisado, se detiene la propagación en cada consumidor que sigue recibiendo los mismos valores.

## Aplicación fuera de simulación

| Caso | Qué comprobar antes de volver a ejecutar |
| --- | --- |
| Coste laboral | Su lector ya extrae dotaciones, horarios, volumen y mantenimiento. Comparar esos parámetros y revisar las tarifas, fórmulas o condiciones del modelo que hayan cambiado. La huella completa de cobertura solo aporta procedencia. [Entradas y modelo](../scripts/fabricacion/calcular_costes_laboral.py#L185) |
| Emplazamiento | En el AHP, revisar los pesos, notas de evaluación y datos logísticos empleados. Una edición de la justificación que no cambie esos valores requiere revisar la publicación. [Sensibilidad AHP](../scripts/emplazamiento/calcular_sensibilidad_ahp.py#L236) |
| CAD y fabricación | El cálculo mecánico de tapa carga sólidos STEP, además de parámetros de material, amarre y corte. Un STEP sustituido requiere comprobar la geometría usada. Si no hay una comparación fiable, repetir la validación afectada. La huella del archivo sirve para comprobar qué entrada se utilizó. [Cálculo mecánico](../scripts/fabricacion/amarres/calcular_mecanica_tapa.py#L330) |
| Presentación y fuentes externas | Un cambio solo en el renderizado del encaje requiere regenerar el HTML a partir del resultado válido. Un PDF reemplazado requiere verificar el archivo y revisar los datos o la justificación extraídos. Se actualizan los cálculos que usen datos cambiados y las publicaciones que citen la fuente. [Renderizado](../scripts/distribucion_planta/calcular_encaje_comercial.py#L1166) · [Gestión de fuentes](gestion-fuentes.md) |

Aplicar primero la regla con los lectores y comandos existentes. Los cálculos baratos se pueden repetir cuando comprobar equivalencia dé más trabajo que ejecutarlos. Donde una comprobación manual falle con frecuencia o el ahorro sea apreciable, añadir una comparación local de los valores que ya prepara el productor. Comparar después de las conversiones del modelo y evitar añadir tolerancias que puedan ocultar un cambio de decisión, por ejemplo al cruzar el umbral que añade un puesto. El inventario de `vigencia` ayuda a detectar referencias declaradas. Su cobertura es parcial y no sustituye revisar las lecturas e importaciones efectivas. Un registro central de dependencias solo tendría sentido si varios productores muestran la misma necesidad.

En una comprobación en memoria con el lector y el modelo de coste laboral, añadir una nota al documento de cobertura dejó iguales los resultados del modelo. Aumentar en uno el número de conductores sí cambió el coste anual. El ensayo mantuvo las huellas almacenadas y aisló el efecto de los valores de entrada.

## Primera integración en muelles

El [DES de muelles](../scripts/simulacion/dimensionar_muelles_des_u45.py) ya permite comparar la carga que recibe el motor, el horizonte, la semilla y los datos del informe con la publicación en SQLite.

```powershell
.\scripts\uv.ps1 run --locked --group geometria python scripts/simulacion/dimensionar_muelles_des_u45.py --comprobar-entradas
```

El comando devuelve `0` cuando coinciden esos datos y `1` si hace falta una campaña, hay cambios limitados al informe o falta una publicación comparable. El mensaje explica el caso. En este modo se termina antes de invocar el motor o publicar en SQLite. Si la comprobación coincide y se ha revisado el modelo y sus dependencias, se conserva la publicación. Para recalcular, ejecutar el productor sin `--comprobar-entradas`.

- **Intralogística → muelles.** El motor recibe los minutos por lote de `S-01` y `S-02`, los minutos diarios de carga auxiliar y los lotes auxiliares diarios. El lector los prepara a partir de horas, jornadas y citas. Comparar los argumentos tal como llegan al motor, con la conversión y el redondeo que ya aplica el lector. La geometría de la playa y los campos de decisión publicados siguen teniendo sus propias comprobaciones. [Lector](../scripts/simulacion/dimensionar_muelles_des_u45.py#L129) · [Llamada al motor](../scripts/simulacion/dimensionar_muelles_des_u45.py#L801)
- **Intralogística → cobertura de turno.** Cobertura usa la dotación residual, el resumen del parque y cifras por subflota. Un cambio de la dotación puede exigir actualizar cobertura aunque la carga que recibe el DES de muelles siga igual. [Conciliación de cobertura](../scripts/plantilla/simular_cobertura_turno_u45.py#L789)
- **Cobertura de turno → muelles.** La dotación conciliada se copia al informe de muelles. El número de operarios que utiliza el motor se define en cada escenario. Si cambia la dotación de cobertura, revisar la coherencia entre el informe y el modelo antes de actualizar la publicación. [Escenarios](../scripts/simulacion/dimensionar_muelles_des_u45.py#L80) · [Dotación publicada](../scripts/simulacion/dimensionar_muelles_des_u45.py#L1130)
- **Muelles → coste de nave.** El coste lee, entre otros campos, el número y desglose de muelles, el estado de la decisión y las plazas de espera. Revisar todos esos campos antes de reutilizar el cálculo de coste. [Lector de costes](../scripts/fabricacion/calcular_costes_emplazamiento_nave.py#L152)

Para el primer piloto, revisar desde la publicación de referencia el productor, las dependencias de las citas, el muestreo y las estadísticas, incluidos los cambios locales. Para la parte geométrica, revisar el cálculo de maniobras que importa el lector. Comprobar Python y las dependencias de ejecución afectadas en `uv.lock`, como NumPy para el DES y Shapely para las maniobras. Comparar `--dias`, `--replicas`, calentamiento, escenarios y semilla con la configuración de publicación prevista. El último resultado guardado puede proceder de una corrida abreviada. Si faltan entradas históricas suficientes para respaldar la comparación, la primera campaña completa establece la referencia. Las huellas de procedencia siguen describiendo lo que se usó al calcular y se conservan cuando se reutiliza el resultado.

## Comprobaciones y extensión

Al ejecutar el lector con una copia en memoria del documento de intralogística, vaciar `fuentes_sha256` dejó iguales los cuatro argumentos de carga. Aumentar una hora anual en `S-01` sí cambió el tiempo por lote que recibe el motor.

1. Repetir la verificación con una edición editorial o con un cambio limitado a `fuentes_sha256` del resultado de intralogística. Debe haber cero llamadas a la campaña de muelles y cero reescrituras de su resultado si tampoco cambió ningún campo publicado de muelles.
2. Cambiar una carga que llegue al motor, por ejemplo `S-01` lo suficiente para alterar sus minutos por lote. La comprobación debe pedir exactamente una campaña de muelles. Si después se mantienen los valores que toma el lector de costes, el cálculo de costes se conserva.
3. Una semilla distinta exige una campaña aunque la carga coincida. Revisar también el horario de las citas, el modelo y los resultados intermedios. El comando compara los datos registrados y una consulta de entradas coincidentes deja pendiente esa revisión de código. Una entrada obligatoria ausente o un resultado intermedio pendiente de revisión impiden reutilizar el resultado.
4. Mantener las comprobaciones rápidas del resultado publicado. Al cambiar el modelo, verificar los resultados técnicos con una campaña deliberada. Conservar las huellas históricas para la consulta de procedencia.

La primera integración indica cuándo cambiaron solo los datos del informe. La actualización por separado de ese informe y la extensión de la comprobación a otros productores quedan para los siguientes cambios.
