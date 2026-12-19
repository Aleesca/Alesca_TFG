# P08 · Cierre conjunto de capacidad, plantilla y costes

Quiero comprobar que la simulación, el cuadrante, la distribución y el
presupuesto describen la misma fábrica. Partir de la referencia U-45 con
cov4 y comparar las decisiones de P01–P07 para el mismo programa V300000.

## Capacidad y cobertura

Revisar el [cuadrante anual](../scripts/plantilla/cuadrante_anual_u45.py)
por turno y competencia, con descansos, vacaciones y ausencias. Conciliar
puestos activos, relevistas, plantilla contratada y personal externo con
los aforos de P07. Señalar qué cobertura está demostrada y cuál se supone.

Repetir los ensayos afectados de capacidad, colas, ocupación y entrega anual.
Revisar expresamente la [campaña de fiabilidad del plazo](../scripts/simulacion/ensayar_fiabilidad_plazo_u45.py)
si cambia el modelo que la sustenta. Comparar con la referencia en condiciones
equivalentes y explicar cualquier cambio de cuello de botella o de riesgo de
incumplimiento.

## Costes

Quiero poder seguir la diferencia desde el [cierre de fabricación](../scripts/fabricacion/calcular_costes_cierre_plazo.py)
y sus [complementos](../scripts/fabricacion/calcular_costes_complementarios.py)
hasta el total revisado. Desglosar por separado los efectos de la plantilla,
los servicios externos, la flota, su integración y los cambios de planta.

- Conciliar cada función con una única partida. Identificar qué se sustituye,
  qué se añade y qué ya estaba incluido.
- Separar inversión, gastos únicos de arranque, amortización y costes anuales.
  Revisar también energía, mantenimiento, licencias y formación afectados.
- Mostrar el coste anual y por pieza buena, distinguiendo costes propios de
  cada familia y comunes de planta. Indicar la sensibilidad a las hipótesis
  abiertas y qué gastos sin precio podrían cambiar la elección.

Quiero ver qué alternativa cumple el programa, con qué plantilla y a qué coste
cuantificado. Dejar las limitaciones en los documentos de [costes](../docs/costes-fabricacion.md)
y de [simulación](../docs/criterio-modelado-evaluacion.md) junto a las conclusiones
que condicionan.
