# Intenciones de estudio: acelerar regeneraciones y ejecución por lotes del motor DES

Plan independiente para reducir drásticamente el tiempo de las regeneraciones completas del repositorio (`scripts/infra/regenerar.py`) y de las campañas anuales del motor DES (`src/simulador/`). Se ejecutará en un hilo aparte y se retirará al incorporar el trabajo verificado en el motor, el regenerador y su documentación.

## Punto de partida y problema

Aunque el núcleo de eventos discretos ya está compilado en C++ (`src/simulador/nucleo/*.cpp`) y el almacén SQLite no supone cuello de botella, una regeneración completa supera los 35–45 minutos al simular centenares de años completos (~300.000 piezas y millones de eventos por réplica). El tiempo se pierde en cuatro frentes:

1. **Scripts largos en serie y arranque repetido de procesos:** `scripts/infra/regenerar.py` ejecuta en serie la mayoría de campañas largas aunque no dependan entre sí; cada script abre y cierra su propio `ProcessPoolExecutor` en Windows (`spawn`), paga el arranque de Python/NumPy y deja núcleos ociosos en la cola final de cada campaña.
2. **Puente Python–C++ réplica a réplica:** `src/simulador/motor.py` serializa la planta por cada llamada a `simular(...)` y vuelve a Python/NumPy en bloques para servir sorteos (`_PEDIR`).
3. **Réplicas idénticas repetidas entre estudios:** varios scripts anuales vuelven a simular las mismas semillas nominales o críticas con la misma planta y política, sin reutilizar resultados ya calculados en la misma sesión de regeneración.
4. **Bucle caliente de C++ sin explorar a fondo:** hoy se compila con `("-std=c++20", "-O3", "-g0", "-shared", "-ffp-contract=off")` y una estructura de eventos estándar, sin haber medido el efecto de LTO/PGO, colas especializadas ni generador nativo en C++.

## Alcance, restricciones y vías descartadas

- **Interfaz pública intacta:** todo el flujo de estudios y análisis sigue usándose desde Python (`motor.simular(...)`, más una entrada por lotes compatible).
- **Reproducibilidad y estudios paramétricos:** ninguna optimización ni caché puede devolver resultados desactualizados ni alterar los resultados verificados del motor.
- **Descartado — usar los 24 núcleos (P-cores + E-cores):** no se adopta mezclar núcleos de rendimiento y eficiencia en `scripts/simulacion/paralelo.py`. Se mantiene la ejecución en los núcleos de rendimiento (`PROCESOS_MAX = 8`).
- **Descartado — GPU (CUDA/OpenCL):** la ramificación y sincronización por evento de un DES no compensa el coste de reescritura y mantenimiento.

## Arquitectura objetivo

```
scripts/infra/regenerar.py (planificador DAG con presupuesto de 8 hilos/procesos)
   │
   ├─► Ejecuta en paralelo scripts independientes según sus dependencias reales
   │
   ▼
scripts/simulacion/*  ──►  src/simulador/motor.py (simular / simular_lote)
                                │
                                ├─► Caché local en build/cache-des/
                                │   Clave = SHA-256(binario C++, payload caso, política, semilla, modo salida)
                                │   (cualquier cambio en código o parámetro invalida la entrada al instante)
                                │
                                └─► src/simulador/nucleo/ (DLL C++20)
                                    ├─ Lote nativo: serializa la planta una vez y reparte semillas con std::thread
                                    ├─ Sin GIL ni spawn por réplica
                                    └─ Bucle caliente optimizado según perfilado (heap / PRNG / flags)
```

## Fases a ejecutar (por orden)

### 1. Perfilado reproducible de referencia
- **Intención:** medir sobre un conjunto fijo de campañas representativas (p. ej. `sensibilidades_motor_des.py --anual`, `ensayar_fiabilidad_plazo_cobertura_continua.py` y `ensayar_averias_por_tipo.py`) el desglose real entre tiempo en C++, callbacks `_PEDIR`, serialización, `spawn` de procesos, postproceso Python y duplicación de réplicas entre scripts.
- **Comprobación:** guardar la línea base de tiempos de pared antes de introducir cambios y fijar el umbral mínimo de mejora para aceptar cada optimización.

### 2. Lotes nativos en C++ y planificador paralelo en `regenerar.py`
- **Intención:**
  - Añadir un punto de entrada por lotes en `src/simulador/motor.py` y `src/simulador/nucleo/` que reciba la planta una sola vez y ejecute el lote de semillas/variantes en C++ con `std::thread` (respetando el presupuesto de 8 núcleos de rendimiento), liberando el GIL y evitando `ProcessPoolExecutor` repetidos.
  - Actualizar `scripts/infra/regenerar.py` para construir el grafo de dependencias real entre tareas y ejecutar en paralelo scripts independientes sin sobrepasar el presupuesto global de CPU ni provocar condiciones de carrera al escribir en `almacen_datos.py`.
- **Comprobación:** reproducir bit a bit las campañas de referencia y comprobar la mejora de tiempo de pared frente a la línea base.

### 3. Caché local de réplicas anuales por huella exacta
- **Intención:** añadir una caché local opcional (en `build/cache-des/`, fuera de Git y desactivable por variable de entorno o argumento) indexada por el SHA-256 de **(huella del binario C++ + payload binario del caso + política + semilla + opciones de salida)**.
- **Comprobación:** verificar que dos scripts que piden la misma réplica anual reutilizan el resultado instantáneamente y que modificar cualquier parámetro (vida de herramienta, tasa de fallo, antelación de cierre, dotación, política o código C++) cambia la clave y fuerza el recálculo completo.

### 4. Optimización quirúrgica del núcleo C++ (solo si el perfilado la justifica)
- **Intención:** evaluar de forma aislada y medible:
  1. Flags de compilación (`-flto`, PGO, ajuste de arquitectura manteniendo `-ffp-contract=off` y determinismo).
  2. Estructura de la cola de eventos (p. ej. *heap* 4-ario o cola plana frente a `std::priority_queue`).
  3. Generador aleatorio nativo en C++ equivalente a `PCG64` de NumPy para eliminar los retornos por `_PEDIR` si el perfilado muestra peso relevante.
- **Comprobación:** conservar únicamente los cambios que aporten una ganancia clara y reproducible sin romper la coincidencia numérica ni complicar el mantenimiento.

## Criterio de cierre

- Toda la suite `pytest` pasa sin regresiones y `scripts/infra/gestionar_datos.py verificar` confirma integridad y huellas de SQLite.
- Una regeneración completa (o el subconjunto de referencia definido en la fase 1) muestra una reducción sustancial y medida del tiempo de pared manteniendo resultados idénticos.
- Se documentan las reglas operativas de la caché y del regenerador en su documento dueño y se retira este archivo de `plans/`.
