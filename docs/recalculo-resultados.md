# Recálculo y publicación de resultados

El SHA-256 de un documento identifica sus bytes. Una edición puede cambiar esa huella aunque todos los valores que usa el siguiente cálculo sigan iguales. Antes, republicar un resultado solo con huellas nuevas cambiaba también su huella. Así se propagaba la misma diferencia por toda la cadena.

## Regla común del repositorio

Al guardar un resultado en SQLite, el almacén compara el documento publicado con el nuevo. Si solo cambian los valores de huellas declaradas de otros documentos SQLite, conserva la publicación anterior, sus huellas históricas y la copia portable. Esta regla se aplica en `save()` a las rutas de resultados de todos los ámbitos, sin opciones especiales en cada productor. Los cambios de valores publicados, tipos, orden de listas, fuentes declaradas o huellas de evidencia física se publican de forma habitual. Una validación que registra una nueva procedencia de forma deliberada puede usar `actualizar_procedencia=True`. [Contrato de publicación](almacen-datos.md)

`gestionar_datos.py vigencia` informa de diferencias de procedencia. Su código de salida indica coincidencia o discrepancia de las referencias declaradas. Git sirve para localizar cambios de código y SQLite para consultar los valores de partida y los publicados.

## Cuándo repetir un cálculo

| Cambio | Acción |
| --- | --- |
| Prosa, formato o una métrica que el consumidor no usa | Conservar el cálculo de ese consumidor. Actualizar solo la publicación que necesite el cambio. |
| Dato, unidad, ID, orden o condición que cambia la entrada efectiva | Ejecutar el cálculo afectado. Continuar hacia los consumidores cuyos valores de entrada cambien. |
| Fórmula, motor, semilla, configuración o dependencia de ejecución que puede cambiar el resultado | Ejecutar la regresión del modelo afectado con su configuración de publicación. |
| Resultado ausente o entrada intermedia pendiente | Resolver la publicación previa antes de decidir si se puede conservar el cálculo que la consume. |

Cuando un consumidor necesita verificar una entrada derivada, debe comprobar el contenido que usa. El lector del catálogo de fases solo pide regenerarlo si una diferencia de huella va acompañada de un cambio en el catálogo calculado. El cotejo de las fases es suficiente para decidir si las simulaciones y cálculos que usan el catálogo pueden seguir leyendo la publicación. [Lector del catálogo](../scripts/plantilla/catalogar_fases_atencion.py)

Ejecutar un productor de forma explícita sigue ejecutando su cálculo. El corte en la publicación evita extender una diferencia de procedencia a los demás productores. Las pruebas de reproducibilidad comparan el contenido mediante `mismo_resultado()`. Las validaciones de fuentes conservan sus propios cotejos exactos.

## Decisión de arquitectura

Se adopta el corte temprano, la idea considerada en Bazel que detiene la propagación cuando el resultado sigue siendo equivalente. La publicación común ya dispone del valor anterior y del nuevo. DVC y Snakemake requerirían representar las entradas y salidas de cada etapa del almacén, y esa capa seguiría necesitando la misma distinción entre procedencia y resultado técnico. Python, Git y SQLite cubren el flujo actual.
