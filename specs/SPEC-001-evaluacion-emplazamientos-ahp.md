# Evaluación de emplazamientos

El programa lee `data/emplazamiento/entradas-ahp.xlsx` y calcula pesos, puntuaciones, admisibilidad y sensibilidad. No busca datos, no inventa juicios y no certifica una inversión. Las pruebas comprueban los casos de cálculo.

Un juicio va de 1 a 9, con dirección. La diagonal es 1 y la inversa es la recíproca. Una matriz incompleta, duplicada o incompatible no se calcula. Los pesos salen del autovector principal, positivos y normalizados. Se informan el valor propio, CI, CR y la serie RI de Saaty (2008), tabla 5. Si CR supera 0,10, se conserva el diagnóstico y no hay selección final; los juicios no se reescriben.

La puntuación numérica interpola entre anclas fijas y se satura en los extremos. La cualitativa usa solo los niveles descritos. Cambiar el conjunto de alternativas no mueve las anclas. Un dato desconocido sigue desconocido: no pasa a cero ni al peor nivel.

La admisibilidad es cumple, incumple o inconcluso. Un incumplimiento no se compensa. Un requisito crítico sin evidencia deja la alternativa inconclusa. La selección final exige consistencia aceptable y cobertura de espacios físicos: seis, dos en Castilla y León, dos en Aragón y dos en Galicia; si no se alcanza, cuatro en dos regiones después de buscar reemplazo. Compra y alquiler del mismo inmueble cuentan una vez. Sin alternativa admisible, no hay selección.

El coste va en euros constantes de 2026: inicial más recurrente anual por los años del horizonte, sin descuento. Los horizontes son cinco, diez y quince años. Una partida desconocida no se omite para presentar un total. Las ayudas no concedidas quedan fuera del caso base. La sensibilidad mueve cada peso de familia ±10 % y ±20 % y renormaliza el resto; también recorre volumen, red logística y horizonte. Informa si el orden se mantiene, cambia, empata o no puede calcularse.

El volumen anual no se convierte en ritmo horario. Los casos artificiales de las pruebas no eligen emplazamiento.

Esta etapa compara espacios para procesar y controlar culata y cigüeñal, con sus auxiliares: 300.000 piezas al año de cada familia. Quedan fuera el montaje y el ensayo del motor, la geotecnia, el proyecto de incendios y las captaciones de agua. Los criterios están en `TFG_Memoria/docs/emplazamiento-ahp-criterios.md`. Las lagunas vigentes están en `data/emplazamiento/recogida-datos-emplazamiento-lagunas.csv`.

El predimensionado sigue `docs/intenciones-emplazamiento.md`: rangos e hipótesis comunes sin exigir completar preformas, CAM y ciclos detallados. El cálculo auxiliar `scripts/calcular_reserva_cierre.py` compara entregas uniformes en jornadas L–V no festivas de Valladolid de 2025, con y sin suspensión durante el cierre BASE. Conserva la demanda anual de cada familia, excluye festivos sin duplicar fechas y separa reserva de cierre y protección ante una o dos reposiciones diarias perdidas. Redondea los bastidores sobre la cantidad total por familia; informa huella sin apilado, sin convertirla en superficie de almacén ni suficiencia A-02. Stock de ciclo, WIP, preformas, vacíos, rendimientos y acumulación previa permanecen pendientes. Las pruebas verifican balance anual, festivo dentro del cierre y redondeo conjunto. Este auxiliar no modifica el libro ni selecciona un emplazamiento.
