# Logística y fiabilidad de entrega de U-45

Quiero saber en qué condiciones puede la planta entregar 300.000 piezas buenas
de cada familia en plazo y si merece la pena dedicar varias horas de cálculo
a cuantificar esa probabilidad para el TFG.

## 1. Comprobar si la reposición cabe en el almacén

Cruzar las [citas y servicios de muelle](../scripts/simulacion/dimensionar_muelles_des_u45.py)
con las retiradas de producción y la liberación de calidad. Empezar por un
balance de bastidores a lo largo de la jornada, incluido el intervalo entre
la última entrega y la primera del día siguiente. Reutilizar los ensayos de
retrasos y averías antes de plantear otra simulación anual.

Comprobar si el [pico de espera con bajas](../docs/distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
coincide con la ocupación prevista. Contar una sola vez cada bastidor,
incluir las recepciones comprometidas y respetar los huecos de transferencia.
Contrastar la propuesta de 109 bastidores de protección y 106 de ciclo.
Si falta espacio o material, probar primero cambios de horario y tamaño de entrega.

Obtener las ventanas de entrega viables, el retraso admisible y la regla para
autorizar o diferir una carga. Distinguir las condiciones calculadas de los
compromisos que habría que acordar con proveedor y transportista.

## 2. Revisar qué probabilidad queremos defender

Revisar el fundamento del [reparto del 5 % de riesgo](../docs/rendimiento-produccion.md#reparto-del-riesgo-entre-rechazo-y-plazo).
Comprobar qué parte cubren los cupos de rechazo y qué parte queda para el
plazo. Distinguir el retraso de las piezas dentro de un año de la frecuencia
de años en que se incumple la entrega.

Definir qué cuenta como un año satisfactorio, qué incertidumbres recoge el
modelo y cuáles siguen sin datos de planta. Separar las réplicas independientes
de las comparaciones que reutilizan semillas para cambiar las averías o las bajas.

## 3. Decidir si compensa ampliar la campaña

Identificar qué decisión de diseño o qué conclusión de la memoria cambiaría
con más semillas. Comparar el valor de reducir la incertidumbre estadística
con el de contrastar los supuestos de suministro, averías y absentismo.
Usar los [años ya simulados](../docs/criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
para estimar el tiempo de cálculo con el paralelismo disponible.

Como referencia, con un [límite binomial exacto unilateral](https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm)
del 95 % de confianza y sin fallos, hacen falta 59 años independientes para
respaldar una fiabilidad del 95 % o 299 para una del 99 % en un escenario
fijado de antemano. El segundo objetivo corresponde al plazo si se mantiene
su presupuesto de riesgo del 1 %. Revisar estas cifras según el criterio
elegido, los fallos admisibles y los escenarios que deba cubrir la afirmación.

Si basta con demostrar que el diseño cumple en los casos ensayados, cerrar
con sus márgenes y limitaciones. Si la probabilidad aporta una conclusión
defendible, congelar el diseño y fijar antes de ejecutar la campaña el tamaño
de muestra, las semillas nuevas, el tratamiento de los fallos y la regla de
decisión. Expresar el resultado bajo las hipótesis del modelo.

## Cierre

Incorporar las decisiones a los documentos de distribución, rendimiento y
simulación. Retirar este plan cuando quede justificada la opción elegida,
también si se decide prescindir de la campaña. No editar `TFG_Memoria/`.
