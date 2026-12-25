# Criterio técnico sobre el mantenimiento preventivo y ampliación opcional

Este documento concreta
[intenciones-mantenimiento-preventivo-modelo.md](intenciones-mantenimiento-preventivo-modelo.md)
recogiendo las comprobaciones del Council B y la literatura revisada en Fase 1.

## 1. Fundamento verificado para mantener la ley exponencial en el TFG

1. **Alcance real de `sin_preventivo_*`:** en
   [ensayar_fase2_huecos.py:156](../scripts/simulacion/ensayar_fase2_huecos.py) y
   [planta.py:315](../src/simulador/planta.py), `paradas_preventivo=False` solo
   elimina las paradas de máquina en turno; `preventivo_ejecutado_h` sigue siendo
   `4.253,5 h` (`3.773,5 h` de máquinas + `480 h` de vehículos: `435 h` AGV/AMR y
   `45 h` tripulados). Por tanto, ese ensayo evalúa **cuándo** se detienen las
   máquinas, no el abandono del mantenimiento.
2. **Incompatibilidad estructural con el plan discretizado actual:**
   - Además de las `3.773,5 h` de máquina en turno, el plan contempla **`4.344 h`
     de preventivo de proceso fuera de turno** que no generan eventos en el motor;
     un modelo de rejuvenecimiento aplicado solo a `_paradas_preventivo` omitiría
     la parte mayor y haría que `cov3_vent` (`paradas=()`) se comportara como una
     planta sin mantenimiento.
   - Las `2.527` paradas de `~1,5 h` de `_paradas_preventivo` son un troceado
     artificial de horas anuales al tamaño del bloque de técnico (`27` bloques/año
     en un CNC de aluminio). Aplicar un factor `q_PM` por bloque convierte el
     número de averías en un artefacto del troceado (`18` a `47` averías/año al
     variar el número de bloques manteniendo las mismas horas totales).
3. **No identificabilidad en planta greenfield:**
   - La tasa exponencial (`A_T = 99,6 %`) se interpreta como tasa agregada
     condicionada al plan TPM previsto (`λ(plan)`). El teorema de Drenick (1960)
     da soporte asintótico a la forma exponencial en sistemas complejos con
     múltiples subsistemas en serie, aunque no implica que la tasa sea
     independiente del plan.
   - En la tabla 2 de Mahajan et al. (fuente de reparaciones lognormales del
     TFG), 8 de 14 máquinas ajustan Weibull con $\beta < 1$ (donde rejuvenecer
     aumentaría la tasa de fallos), 5 ajustan NHPP con $\beta \in [1,15;\,1,29]$
     y 1 NHPP con $\beta < 1$. Los factores de restauración publicados en CNC
     recorren todo el rango `[0; 0,96]` según subsistema.
   - Calibrando la escala para reproducir las mismas averías bajo el plan actual,
     suprimir el preventivo multiplica las averías entre `×1,14` y `×27` según
     la combinación supuesta de $(\beta, q_{CM})$. Además, en las decisiones del
     TFG (plazo anual, `cov4` vs `cov3`, turno vs fin de semana conservando
     contenido y frecuencia), una sensibilidad recalibrada no altera el sentido
     de las decisiones vigentes.

## 2. Ajustes documentales a ejecutar

1. En [docs/criterio-modelado-evaluacion.md](../docs/criterio-modelado-evaluacion.md)
   (secciones *Reglas de operación*, *Recorridos, averías largas, preventivo y
   retrabajos* e *Hipótesis y alcance de la evidencia*):
   - explicitar que `A_T` corresponde a la planta operando con su plan TPM
     previsto (IATF 16949);
   - precisar que el motor no altera la tasa de fallos al modificar o retirar el
     preventivo, por lo que `sin_preventivo_*` mide exclusivamente el coste de
     inmovilizar la máquina en turno y no el efecto de prescindir del preventivo;
   - recordar que el cambio de `sin_preventivo_*` en `s20263054` (`+8,16 h`
     frente a `+1,07` y `+1,24 h` en las otras dos semillas) incluye ruido de
     reordenación discreta en la semilla extrema.
2. En [docs/dimensionado-plantilla.md](../docs/dimensionado-plantilla.md):
   mantener la trazabilidad entre las `3.773,5 h` de proceso en turno, las
   `480 h` de vehículos y las `4.344 h` de proceso fuera de turno.

*(La corrección del bug de contabilización del preventivo aplazado se ejecuta en
[corregir-coherencia-simulacion-anual.md](corregir-coherencia-simulacion-anual.md).)*

## 3. Referencia técnica solo para ampliación futura (no ejecutar ahora)

### 3.1 Cota analítica de paso 0 (sin tocar C++)

Si en una defensa se pidiera cuantificar cuánto debería empeorar la tasa de
averías para comprometer el plazo, basta leer la curva del Bloque C ya existente
(`A_T` frente a margen en `s20263054`): el margen cambia de signo alrededor de
`97,66–97,69 %` (un factor `~×6` en tasa de averías respecto a `99,6 %` a
`MTTR = 45 min`, o menos tras descontar las `16,1 h` semanales), advirtiendo que
esa lectura asume régimen estacionario y no acumulación de fallos al final del
año.

### 3.2 Diseño mínimo en C++ si algún día se autorizara una sensibilidad IFR

Si en una fase posterior (p. ej. con datos de planta o estudio específico de
políticas de mantenimiento) se solicitara modelar envejecimiento + preventivo
imperfecto:

- **Modelo:** Weibull ($\beta \ge 1$) sobre reloj operativo + edad virtual $v$
  por unidad + restauración proporcional **Kijima II / ARA$_\infty$**
  ($v^+_{PM} = q_{PM} v^-$) con reparación mínima por defecto ($q_{CM} = 1$,
  opcionalmente configurable) y riesgo residual $H$ conservado tras PM para
  preservar CRN sin volver a sortear:
  $$H(v)=\left(\frac{v}{\eta_W}\right)^\beta,\qquad v^+_{PM}=q(d)\,v^-,\qquad \Delta = \eta_W\bigl[(v/\eta_W)^\beta + E\bigr]^{1/\beta} - v.$$
- **Prevención de artefactos del código:**
  - exigir $\beta \ge 1$ (con $\beta < 1$ el fallo podría adelantarse a una sonda
    ya programada en `activar_reloj_operativo`) y conservar exactamente la rama
    exponencial cuando $\beta = 1$;
  - parametrizar la eficacia por duración acumulada $q(d)=e^{-kd}$ (no por
    bloque de `1,5 h`) e incluir eventos de restauración sin parada para las
    `4.344 h` fuera de turno (imprescindible para que `cov3_vent` siga recibiendo
    mantenimiento);
  - capturar `es_pm` en `terminar_reparacion` antes de reiniciar `u.especialidad`
    y excluir cortes eléctricos, paradas extraordinarias y las `480 h` de
    vehículos;
  - calibrar $\eta_W$ una sola vez por recurso con el plan nominal y `cov4`
    igualando fallos esperados a `horas_ocupadas / MTTF` (no con
    `MTTF / Γ(1+1/β)`, que solo calibra la primera vida), y congelar $\eta_W$
    dejando `A_T` como salida en los contrafactuales.
- **Descartado incluso en ampliación futura sin sensores:** ARI, ARA de memoria
  finita, cadenas de Markov, CBM y aleatoriedad en $q$ o $\beta$.
