# Intenciones para decidir el personal con los tiempos a pie corregidos

El motor ya cobra las [distancias reales](../docs/dimensionado-plantilla.md#recorridos-y-salida-al-aseo). Con ellas
quiero saber si la planta aguanta con la gente que tiene y, si no, cómo repartirla. Misma rama y misma PR,
`fix/simulacion-tiempos-a-pie`.

## Fase 1 · Decidir el personal

El estudio previo señala dos zonas. Se vuelven a medir con el motor corregido, también con una baja.

- **Culata.** Hoy las 41 personas del grupo atienden en común el mecanizado, el rebabado y el control. Cargar la siguiente pieza
  antes de irse no le basta. La primera opción es la de una planta real: repartir a la gente por máquinas contiguas. La
  plantilla ya recoge que en las plantas de mecanizado cada persona tiene sus máquinas y la célula se dispone para andar poco.
  Antes de proponer un reparto se buscan fuentes del sector.
  Tres revisiones independientes apoyan empezar por aquí. En una prueba corta, repartir las mismas 41 personas en cuatro
  zonas (`BRUTO` con `A` norte, `A` sur, `CIERRES`, y bancos con control) supera la admisión. Es frágil: con una persona menos
  en bancos y control se hunde. Hay que definir el apoyo entre zonas vecinas y ensayarlo con una y dos bajas.
- **`OP-30–50`.** Una persona sola lleva cuatro máquinas. Con descargar y cargar en la misma visita puede bastar. Si no, hay que
  reforzarla o reorganizarla.
- Añadir personal o mover máquinas queda como último recurso.

Se me enseña el resultado y decido yo. Si la planta aguanta, se mantienen el personal y las reglas.

## Fase 2 · Repetir los resultados y cerrar

[`comprobar_resultados.py`](../scripts/infra/comprobar_resultados.py) falla en la CI si un resultado guardado no corresponde a
la planta actual. [`ensayar_ausencias.py`](../scripts/simulacion/ensayar_ausencias.py) se detiene mientras la dotación completa de culata no
sostenga la admisión, y sin su tabla las cesiones entre zonas de la campaña no valen. Va antes que las campañas. Hay que volver a guardar los productores que usan el motor y repetir cuatro grupos de campañas
anuales: fiabilidad del plazo, averías por tipo, respuesta a averías y prueba conjunta. La PR no se puede cerrar sin eso.

Se hace una sola vez, con el motor y el personal ya decididos. Se me avisa antes con la lista y lo que tardan, y se lanzan
solo con mi visto bueno, en los ocho núcleos de rendimiento.

Al cerrar se revisan las afirmaciones de `docs/` que dependen de estos resultados: qué familia limita el plazo, bajas que tolera
culata, máquinas de reserva, holgura con averías largas y colas de culata en `ALM-ENT`.

**Está bien si** la producción y el personal se explican por las distancias y por lo que yo haya aprobado, la documentación
afectada recoge las decisiones sin cifras de resultados y la CI pasa.

## Límites

- Fuera: la velocidad de 1,2 m/s, la duración de las tareas, el plano, el parque de máquinas y el viaje medio de los
  mantenedores.
- `push`, PR y fusión necesitan mi visto bueno. No se toca `TFG_Memoria/`.
