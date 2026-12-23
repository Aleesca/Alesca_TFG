# Intenciones para pasar el motor de simulación a C++

Quiero que el motor de la simulación de planta esté en **C++** y que todo lo
demás siga en **Python**. Python me ralentiza y todavía tengo que optimizar el
proceso (ingeniería de operaciones), así que primero cambio el motor y después
optimizo.

Las simulaciones anuales hechas hasta ahora no me sirven como resultado, porque
el proceso no está terminado. Se repetirán con el motor nuevo cuando lo esté.

## Qué quiero conseguir

- Un solo motor en lugar de los cinco actuales (`Motor`, `MotorPersonal`,
  `MotorEstocastico`, `MotorManutencion` y `MotorPiloto`).
- Que la corrida determinista sea ese mismo motor sin azar, no un programa aparte.
- Que máquinas, rutas, turnos, personal, flota y lotes sean datos en Python. Así
  podré probar cambios del proceso sin tocar C++.
- Que `U-45` esté escrito en un solo sitio, porque ya es la configuración elegida.

## Reparto entre Python y C++

| Parte | Lenguaje | Qué hace |
| --- | --- | --- |
| Planta y caso | Python | Lee SQLite y prepara lo que se ensaya: averías, bajas, calendario y semilla. |
| Puente | Python | Cambia nombres por números, llama al motor una vez por réplica y devuelve los nombres. |
| Motor | C++ | Simula la réplica completa: eventos, máquinas, averías, personal, transporte, laboratorio y calidad. |
| Análisis y campañas | Python | Estadística, plazos, réplicas en paralelo y escritura en SQLite. |

NumPy sigue generando los números aleatorios y C++ se los pide por bloques, para
conservar las semillas.

## Carpetas

```text
src/simulador/            nuevo: lo reutilizable
├── planta.py             datos de la planta; único sitio con U-45
├── motor.py              puente con C++
└── nucleo/               código C++
tests/simulador/          nuevo: pruebas del motor
scripts/simulacion/       campañas, sin cambiar de sitio ni de nombre
build/                    motor compilado, fuera de Git
```

El compilador es `ziglang`, instalado y fijado con `uv` como una dependencia más.
No hacen falta vcpkg, Conan ni CMake: el motor solo usa la biblioteca estándar.

## Pasos

1. Añadir el compilador a `uv` y crear `src/simulador/` con el puente mínimo.
2. Pasar eventos y máquinas: colas, lotes, preparación y bloqueos.
3. Pasar averías, mantenimiento y personal.
4. Pasar el transporte: flota, plazas y cargas.
5. Pasar turnos, laboratorio, calidad y pausa de agosto. Es la parte más delicada.
6. Conectar las campañas al motor nuevo y retirar los motores de Python.
7. Crear `planta.py` y quitar de los scripts la selección repetida de `U-45`.

## Cómo sabré que está bien

- En los pasos 2 a 5, C++ y Python deben dar **exactamente** lo mismo con las
  mismas entradas y semillas: salidas de cada pieza, averías, esperas, picos y
  cortes. Si algo difiere, no se avanza hasta encontrar la causa.
- Se compara con el motor de Python, no con los resultados anuales guardados.
- Las comprobaciones usan corridas cortas. Antes de retirar Python quiero comparar
  también un año completo; se lanza solo con mi visto bueno.
- Al terminar no quedan dos motores que mantener.

## Qué cambia o se deja fuera

- Tres variantes que hoy modifican el motor desde fuera pasan a ser opciones del
  caso: registro horario de colas
  ([`MotorConCola`](../scripts/simulacion/comprobar_reposicion_u45.py)), asignación
  fija de personas
  ([`MotorAsignacionFija`](../scripts/simulacion/ensayar_fase2_huecos_u45.py)) y
  corte eléctrico
  ([`MotorCorteElectrico`](../scripts/simulacion/ensayar_prueba_conjunta_u45.py)).
- No se pasa el cierre de máquinas por calendario (`Parada`), que solo usan las
  pruebas.
- No se pasa el régimen de pausas por oleadas
  ([`MotorOleadas`](../scripts/simulacion/ensayar_personal_ciguenal_u45.py)), ya
  retirado. Sus casos de comparación dejan de poder repetirse.
- Las pruebas que miran el interior del motor se reescriben para comprobar el
  resultado.
- No se renombran los scripts `_u45` ni las claves de SQLite: los usan otros
  scripts y los enlaces de `docs/`.
- Los simuladores independientes de muelles, tráfico, almacén, intralogística por
  flujo y reparto local siguen en Python.
- No se optimiza el proceso ni se edita `TFG_Memoria/` en esta rama.

## Lo que ya se ha probado

Con un prototipo en C++ del motor base, sin averías, personal ni transporte, que
no se conserva en el repositorio:

- Con 9.000 entradas por familia, las 27.000 salidas coinciden con las de Python.
  Tarda `0,023 s` frente a `0,47 s`. Esta mejora no se puede aplicar sin más al
  motor completo.
- C++ reproduce los tiempos aleatorios de NumPy si usa la función exponencial de
  Windows. Con la del compilador cambia el último decimal en el `9,6 %` de los
  sorteos. Solo se ha comprobado en Windows.
- El motor estocástico sin azar da lo mismo que los dos motores deterministas.

## Por decidir

- Si se marcan ya como provisionales los resultados anuales que `docs/` presenta
  como cierre, o se corrigen al repetir las campañas.

Este plan se retira cuando el motor nuevo sustituya al de Python.
