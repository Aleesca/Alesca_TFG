# Intenciones para la campaña de fiabilidad del plazo anual en U-45

Quiero definir y ejecutar una campaña de fiabilidad proporcionada para el plazo
anual de producción (`5.640 h`) sobre la configuración vigente de la planta
`U-45` con **cobertura continua**, sustituyendo la situación actual (solo tres
semillas de contraste en cobertura continua frente a una campaña histórica de
`299` semillas que solo caracteriza el calendario antiguo de ocho oleadas) sin
recurrir de entrada a una campaña completa de `299` réplicas. El trabajo se
realizará sin editar `TFG_Memoria/` ni sobrescribir los registros congelados del
calendario anterior (`fiabilidad-plazo-u45.json` y `plazo-reparto-u45.json`).

## Base de partida y alcance

Quiero partir de las decisiones vigentes en el
[criterio de modelado y evaluación](../docs/criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
sin reabrir el dimensionado de planta, plantilla ni buffers:

- **Configuración nominal vigente:** reparto de `54,5 pz/h`, mantenimiento
  `cov4`, cobertura continua de pausas, buffers acotados, bajas diarias
  independientes del escenario `cov4_3_ausencias_ampliadas_neta_7_71pct` y
  cupos anuales exactos (`303.471` culatas, `303.471` tapas y `303.779`
  cigüeñales).
- **Criterio de cumplimiento:** liberar todos los cupos antes de `5.640 h` y
  conservar tras la última entrada de cada familia al menos la reserva de
  retraso de flujo al percentil `99,67 %` (`margen_h >= 0` y
  `deficit_liberadas == 0`).
- **Referencia histórica solo comparativa:** la campaña `fiabilidad-plazo-u45.json`
  (`299` semillas, `0` incumplimientos, fuerte asimetría a la izquierda en
  `margen_h`) pertenece al calendario anterior de ocho oleadas y no acredita el
  calendario vigente.

Quiero dejar fuera del alcance de esta campaña el modelado de bajas de los
relevistas, el rechazo diferenciado con retrabajos por puerta, la validación
física en planta y la redacción de la memoria. Estas limitaciones deben quedar
declaradas explícitamente junto a los resultados.

## Arquitectura de la campaña

Quiero estructurar la evidencia en **tres planos separados**, sin mezclar la
inferencia estadística nominal con los diagnósticos dirigidos ni con las pruebas
de estrés estructural:

### 0. Comprobación previa de independencia y emparejamiento aleatorio

Antes de interpretar cualquier comparación pareada entre calendarios, quiero
verificar si el cambio de ocho oleadas a cobertura continua mantiene
sincronizadas las fuentes aleatorias (averías, tiempos y bajas) para una misma
semilla o si las desincroniza. No quiero presuponer ninguna correlación entre
calendarios ni aplicar técnicas de reducción de varianza (como variables de
control o antitéticas) sobre supuestos no verificados.

### 1. Bloque A — Validación estocástica nominal (`59` semillas predeclaradas)

Quiero sustituir el objetivo binario `99 % / 95 %` (`299` semillas) por un
estándar no paramétrico **95 % de fiabilidad al 95 % de confianza**, fijado y
predeclarado antes de observar resultados:

- **Muestra nominal:** `59` semillas predeclaradas sobre la configuración
  nominal vigente con bajas y reparto mecánico al `100 %` (el mismo criterio
  exigente que usó la campaña histórica).
- **Selección de semillas:** usar el bloque consecutivo ciego al resultado
  `20263001–20263059` (las primeras `59` semillas de la campaña histórica), de
  modo que constituyan una muestra aleatoria simple válida para el calendario
  vigente y, al mismo tiempo, permitan medir la diferencia pareada y la
  correlación real frente al calendario anterior sin sesgo de selección. Si la
  comprobación previa aconseja aislamiento total respecto al rango histórico,
  se fijará en su lugar un bloque nuevo consecutivo predeclarado.
- **Garantías y métricas:** aprovechar tanto el criterio binario como la
  variable continua `margen_h` sin asumir normalidad ni extrapolar la cola con
  ajustes paramétricos o de valores extremos (POT/EVT) sobre pocos puntos:
  - tasa de incumplimientos `k / 59` y cota inferior exacta unilateral de
    Clopper-Pearson al `95 %` (`≥ 95,0 %` con `0` incumplimientos);
  - **límite de tolerancia inferior no paramétrico de Wilks 95/95** sobre
    `margen_h` (el mínimo observado de las `59` réplicas);
  - caracterización empírica de la distribución y su cola izquierda (`mínimo`,
    `p05`, `p10`, `mediana`, `media`, desviación típica, asimetría y función de
    distribución empírica frente al histórico);
  - contraste pareado frente al histórico (`Δ` de margen y correlación medida)
    cuando las semillas coincidan con el bloque histórico.

### 2. Bloque B — Diagnóstico dirigido de cola (separado de la cota)

Quiero comprobar de forma explícita que la cola izquierda del calendario
anterior no empeora con la cobertura continua y que el reparto alternativo de
averías no introduce un riesgo oculto:

- **Peores trayectorias históricas:** re-simular bajo cobertura continua las
  semillas del grupo de las `10` peores de la campaña histórica que no estén ya
  incluidas en las `59` del Bloque A, siempre que la comprobación previa
  confirme que el emparejamiento por semilla conserva sentido diagnóstico.
- **Contraste de reparto mecánico en cola:** comprobar el reparto `70 %`
  mecánico frente al `100 %` en las `5` peores semillas resultantes del Bloque
  A, en lugar de duplicar la campaña entera.
- **Separación estricta:** los resultados del Bloque B se informan aparte como
  diagnóstico de cola y **nunca** entran en el cálculo de las cotas
  probabilísticas del Bloque A.

### 3. Bloque C — Robustez estructural y valores de equilibrio epistémicos

Quiero mantener visible que el riesgo dominante del diseño es estructural y no
el error muestral residual entre `59` y `299` semillas:

- **Escenarios de estrés ya evaluados:** conservar en una tabla independiente
  los resultados vigentes de bajas largas (`90` días), episodios de causa común
  (`25 %`) y cortes de suministro (`25` y `36 h`) documentados en
  [criterio de modelado y evaluación](../docs/criterio-modelado-evaluacion.md#decisión-sobre-una-campaña-de-fiabilidad)
  y [dimensionado de plantilla](../docs/dimensionado-plantilla.md#ausencias-fuera-del-sorteo-independiente).
- **Valores de equilibrio de las hipótesis nominales:** sobre la semilla
  crítica (mínimo del Bloque A), determinar el valor de equilibrio que lleva
  `margen_h` a cero para las hipótesis sin dato de planta (`A_T`, `CV` y `η` /
  retrabajo), evitando inventar niveles adversos sin respaldo documental. Si
  más adelante se decide contrastar la plausibilidad de esos umbrales con
  fuentes externas, se consultará antes de buscarlas.

## Regla de decisión y escalado predeclarada

Para evitar sesgo de parada opcional, quiero dejar fijada de antemano la regla
de cierre:

- **Cierre directo:** si el Bloque A termina con `0 / 59` incumplimientos, un
  margen mínimo `≥ 5 h` y sin incumplimientos en el Bloque B, la validación
  nominal queda cerrada con la cota `95 % / 95 %` y el límite de tolerancia
  Wilks asociado.
- **Revisión de cola extrema:** si el Bloque A tiene `0 / 59` incumplimientos
  pero el mínimo queda por debajo de `5 h`, se audita la causa raíz de esa
  trayectoria y se valora si conviene lanzar una ampliación independiente
  predeclarada para caracterizar la cola izquierda.
- **Incumplimiento (`≥ 1 / 59`):** no se amplía automáticamente a `299`
  semillas para compensar el resultado; se informa la cota exacta observada, se
  diagnostica la regresión operativa y se revisa el diseño antes de revalidar.

## Frontera de interpretación y entregables

- Toda afirmación probabilística resultante debe declararse como **fiabilidad
  del modelo bajo operación nominal e hipótesis declaradas**, nunca como
  probabilidad física de cumplimiento anual en planta.
- Antes de ejecutar las corridas anuales de la campaña quiero confirmar la
  configuración definitiva (en particular el reparto nominal elegido y el
  resultado de la comprobación previa de flujos aleatorios).
- Los resultados, metadatos de semillas y métricas reproducibles deben
  guardarse en un registro nuevo del almacén SQLite del proyecto, sin alterar
  los registros históricos congelados.
- Una vez verificados los resultados, quiero actualizar
  [criterio de modelado y evaluación](../docs/criterio-modelado-evaluacion.md#decisión-sobre-una-campaña-de-fiabilidad)
  enlazando el script y las claves del almacén (sin volcar tablas completas en
  la documentación) y retirar este archivo de `plans/`.
