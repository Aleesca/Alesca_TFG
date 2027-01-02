# Modernizar el simulador con C++23

Quiero pasar el núcleo del simulador de C++20 a C++23 para que sea más fácil
de leer y mantener. Quiero que se vea el criterio con el que hemos elegido
las novedades del lenguaje y de la biblioteca estándar. Me basta con que
resuelvan bien problemas concretos del motor, aunque las réplicas tarden lo
mismo. Conserva el modelo de la planta, la interfaz con Python y los resultados
bit a bit para las mismas entradas y sorteos.

## Qué quiero mejorar

Empieza por las matrices. En [puertas.cpp](../src/simulador/nucleo/puertas.cpp)
quiero poder leer el consumo por familia y minuto sin reconstruir el índice
lineal. Prueba una vista `std::mdspan` sobre los datos existentes. Conserva
el orden de las dimensiones, evita copias y asegúrate de que la vista no
sobrevive al almacenamiento. Revisa también si ayuda a escribir y leer
`conteo_vacio` con el mismo convenio de origen y destino en
[transporte.cpp](../src/simulador/nucleo/transporte.cpp) y
[medida.cpp](../src/simulador/nucleo/medida.cpp).

Busca otras simplificaciones puntuales donde C++23 permita expresar mejor
la intención, por ejemplo al recorrer elementos con su índice. Comprueba
el soporte real de cada función con la versión de Zig fijada en el proyecto.
Evita extensiones experimentales y cambios de dependencias innecesarios.

Deja como opciones independientes aplanar las matrices de tiempos de viaje
o usar `std::flat_set` en los lotes de auditoría. Solo quiero abordar esas
optimizaciones si el perfil de ejecución las justifica. Mantén el orden de
salida de las piezas y comprueba el coste de insertar y borrar elementos.

## Cómo comprobar el cambio

1. Antes de tocar el motor, guarda en un directorio temporal una referencia
   de C++20 con entradas y semillas fijas. Incluye eventos simultáneos,
   averías, transporte, auditorías y una campaña representativa por lotes.
   Prueba también muelles y puertas, que comparten la biblioteca.
2. Cambia primero solo el estándar en [motor.py](../src/simulador/motor.py).
   Conserva `-O3`, `-ffp-contract=off`, el compilador y el resto de opciones.
   Verifica la compilación y compara las salidas completas con la referencia.
   Repite la comparación tras cada mejora para poder aislar discrepancias.
3. Usa procesos nuevos y `TFG_CACHE_DES=0` en ambas versiones. El estándar
   forma parte de la clave de caché. No borres la caché existente. Compara
   los datos numéricos nativos byte a byte, tanto en ejecución individual
   como por lotes con varios hilos. Si hay diferencias, localiza la primera
   divergencia antes de continuar. Conserva el orden de eventos, sumas y sorteos.
4. Ejecuta `./scripts/uv.ps1 run --locked pytest tests/simulador tests/simulacion/test_dimensionar_muelles_des.py tests/simulacion/test_reposicion.py`.
   Añade una prueba si falta cobertura de una regresión concreta, por ejemplo
   una inversión de ejes con una matriz rectangular y valores distintos.
5. Compara varias ejecuciones de la misma campaña con idéntico número de
   hilos. Separa la compilación del tiempo de simulación e investiga cualquier
   ralentización reproducible. No hace falta acelerar el motor para justificar
   una mejora de mantenibilidad.

## Cierre

Explícame con un ejemplo del código qué resulta más sencillo con C++23,
qué alternativas descartaste y cómo comprobaste la equivalencia y los tiempos.
No cambies la memoria ni sustituyas resultados oficiales del TFG. Retira este
plan cuando el trabajo esté incorporado.
