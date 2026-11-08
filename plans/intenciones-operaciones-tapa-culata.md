# Tapa de culata: operaciones y tiempos

## Resultado

Queda una ruta de la tapa en
[rutas-fabricacion.md](../docs/rutas-fabricacion.md), con una fila por
operación y la suma de sus residencias. Cada fila de corte deja la
herramienta, la plaquita y la máquina de la recomendación.

Las operaciones salen de las dos familias ya mecanizadas y del amarre ya
escrito en el
[diseño de estudio](../docs/diseno-fabricacion-estudio.md): la junta, con
1,5 mm sobre las nueve caras coplanarias, y los siete taladros, de Ø7 mm a
Ø10 mm. El material de la consulta es el de la tapa, EN 1706 AC-46000-D-F.
Culata y cigüeñal conservan sus rutas.

## Corte

Cada operación de corte se consulta en CoroPlus ToolGuide. La fila guarda
la primera recomendación: herramienta, plaquita, máquina que muestra la
consulta, condiciones de corte y tiempo. Si la consulta devuelve la
recomendación siguiente, se conserva junto a la primera y la fila usa la
primera.

Si ToolGuide no tiene la tarea, la fila se cierra con la herramienta que
corresponda a esa operación y se escribe que ToolGuide no la ofrece. Otra
fuente entra solo en ese caso.

## Lista en Sandvik

Cada fila que deja herramienta, plaquita y máquina se guarda en CoroPlus
Tool Library, en una sola lista de la tapa. La lista contiene esos tres
datos de cada operación de corte y permanece en la cuenta, para sacar los
PDF más adelante. La ruta escribe el nombre de esa lista.

## Fuera de este encargo

El puesto de la tapa, el número de máquinas, el emplazamiento y la memoria
quedan fuera. Montar la tapa sobre la culata también.

## Retirada

Este archivo se retira cuando la ruta tiene las operaciones, los tiempos y
el nombre de la lista guardada en Tool Library.
