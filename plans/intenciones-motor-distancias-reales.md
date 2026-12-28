# Intenciones para corregir los tiempos a pie en el motor

Es lo primero que hay que arreglar. El motor cobra trayectos que no existen en la planta y hace parecer que hay más margen
del que hay. Mientras siga así, no se decide sobre personal ni se repiten campañas anuales. Lo que venga después está en
[tiempos a pie: personal y cierre](intenciones-tiempos-a-pie.md). Rama `fix/simulacion-tiempos-a-pie`.

El estudio previo está hecho y revisado. Con las distancias reales, cigüeñal cae por debajo de la admisión por `OP-30–50`,
donde una persona lleva cuatro máquinas, y culata pierde su margen. El detalle está en
`build/estudio-a-pie/informe.md`, solo en este equipo y fuera de git.

## Qué quiero que cambie

1. **Cada viaje cuesta lo que hay entre las dos máquinas.** Se acabó cobrar lo mismo entre dos máquinas cualesquiera de un
   recurso y medir de centro a centro entre recursos.
2. **El motor sabe dónde está cada máquina.** Ese sitio es el mismo que usa el visor, con el operario delante de su máquina, y
   se define una sola vez.
3. **Se anda por donde se puede andar.** La ruta rodea las máquinas y los bloques, a los mismos 1,2 m/s. Ningún viaje sale más
   corto que la distancia entre los dos puestos. El grafo de vehículos no vale: no distingue máquinas dentro de un bloque.
4. **La persona libre más cercana lo es de verdad,** también dentro de un mismo recurso.
5. **`OP-10` está en su sitio.** Hoy su centro se calcula mezclado con el de `OP-100` y todos sus recorridos salen mal. También
   hay que revisar lo que usa ese centro fuera del motor, empezando por `dimensionar_relevistas.py`.
6. **No quedan dos formas de medir lo mismo.** Desaparecen las distancias entre vecinas y el factor de subzona que ya no use
   nadie.

## Qué falta por decidir

- **Descargar y cargar en la misma visita.** Hoy, quien descarga una máquina se va a la petición más antigua aunque la
  siguiente pieza ya espere ahí. Quiero que cargue antes de irse, solo en máquinas con ciclo automático y no en bancos
  manuales, y sin quitar a nadie su puesto fijo. Antes se buscan fuentes del sector. Si no la respaldan, no se cambia.
  Con ella, en `OP-70/80` la espera más larga aumentó en el ensayo, así que hay que vigilarla.
- **Por dónde se anda.** Hay suelo libre que el plano no rotula como pasillo y acorta rutas entre `CUL-04` y `CUL-01`. Hay que
  fijar si se puede pasar, porque culata va tan justa que cambia el resultado.
- **Qué máquina libre recibe la pieza.** Hoy es la de menor número, que no representa nada de la planta. En culata da igual y en
  cigüeñal influye. Se mira qué se hace en planta y, si no hay respaldo para otra cosa, se deja y se anota como supuesto.

## Está bien si

- Con dos personas libres va la que tiene menos camino, y un viaje largo dentro de un recurso retrasa la tarea lo que dura.
- Una avería durante el viaje se trata como hasta ahora.
- Con los tiempos antiguos el motor corregido da lo mismo que el actual, y las diferencias se explican por las distancias o por
  una regla que yo haya aprobado.
- Las corridas cortas repiten la conclusión del estudio.
- La documentación afectada recoge la decisión y su motivo, sin cifras de resultados.

El motor de prueba de `build/` sirvió para medir. No se copia tal cual: su cálculo de rutas tiene atajos que solo valen
para este plano, y su regla de carga cuenta mal el pico de peticiones en espera.

## Límites

- Fuera: la velocidad de 1,2 m/s, la duración de las tareas, el plano, el parque de máquinas, el número de personas, su reparto
  por zonas y el viaje medio de los mantenedores.
- No se modelan choques entre personas ni cruces con vehículos.
- No se lanzan campañas anuales. La CI seguirá fallando por los resultados guardados hasta repetirlas, y eso se hace una
  sola vez, al final, según el otro archivo.
- `push`, PR y fusión necesitan mi visto bueno. No se toca `TFG_Memoria/`.
