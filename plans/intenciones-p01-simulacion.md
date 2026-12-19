# P01 · Simulación con cobertura continua de los puestos

Quiero que en la simulación de U-45 el sustituto esté en el puesto antes de que
el titular salga a descansar. Las pausas personales se cubren con plantilla y se
valoran en costes. El objetivo es que la máquina solo tenga que parar por avería
o mantenimiento.

En el [piloto integrado](../scripts/simulacion/piloto_integrado_u45.py) quiero
revisar cómo afectan las oleadas de pausa a la asignación de tareas, incluido el
relevo de lavado CUL-03 desde culata. Con cobertura continua, una intervención
que cruce la hora de descanso debe poder completarse sin esperar a que vuelva
el titular. Evitar también que se descuente esa pausa de las horas disponibles
al calcular la capacidad o la ocupación.

Mantener los tiempos de carga, descarga, control, preparación y desplazamiento.
Si dos máquinas reclaman a la misma persona, falta material o se llena un
pulmón, quiero poder identificar esa pérdida de producción. Separar esas
esperas de las averías, el mantenimiento y los cierres de calendario. Tratar
las ausencias sin sustituto como un riesgo diferenciado.

Quiero comparar el caso actual y el propuesto con iguales entradas y semillas,
comprobar la continuidad durante una pausa y verificar que una avería sigue
interrumpiendo el proceso. Dejar en el [criterio de modelado](../docs/criterio-modelado-evaluacion.md)
los puestos que deben estar cubiertos simultáneamente y qué ensayos de capacidad
y plazo hay que repetir. P02 comprobará con qué personal se sostiene esa cobertura.
