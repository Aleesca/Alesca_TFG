# Intenciones para integrar el personal directo en la simulación estocástica

Integrar el catálogo de fases de atención y los grupos de operarios de
[`MotorPersonal`](../scripts/simulacion_estocastica/personal_planta.py#L23) en
[`MotorEstocastico`](../scripts/simulacion_estocastica/motor.py#L34) y en
[campana.py](../scripts/simulacion_estocastica/campana.py) para evaluar cómo
responden los perfiles candidatos de plantilla (`124`, `96` y `89` puestos)
ante variabilidad de ciclo y averías, antes de elegir una dotación definitiva.

## Qué se quiere lograr

1. **Unificar personal y motor estocástico:** permitir que
   [`MotorEstocastico`](../scripts/simulacion_estocastica/motor.py#L34) y
   [`ejecutar`](../scripts/simulacion_estocastica/experimentos.py#L26) operen
   con dotación de personal, fases del catálogo y grupos por recurso,
   conservando intacto el modo sin personal (`dotacion = None`), la semilla y
   la equivalencia exacta con el contraste determinista cuando `cv = 0` y no
   hay fallos.
2. **Conciliar fases de atención con averías y métricas:** garantizar que un
   fallo en máquina ocupada (`unidad.token`) cancele o libere de inmediato al
   operario retenido o en cola sin fugas ni doble contabilidad, reanude el
   trabajo pendiente tras la reparación y publique la espera de personal (por
   petición y por pieza) y la reserva humana separadas de `sobre_recurso`.
3. **Contrastar perfiles candidatos en la campaña estocástica:** evaluar sobre
   la ventana de `540` entradas por familia los escenarios `R0`, `S1`
   (`cv = 0,10`), `S2` (`cv = 0,30`) y `S3` (fallo explícito en
   `centro_culata`) comparando personal ilimitado frente a `124` (`H-RES-01`),
   `96` (dedicados) y `89` (polivalencia intrafamilia), y resolver o documentar
   la precisión del `5 %` en `S2` (`595,864 s` de semiamplitud en cigüeñal con
   diez réplicas).
4. **Registrar resultados y actualizar documentación:** publicar el contraste
   verificado en SQLite (`data/almacen/datos.sqlite.gz`), cubrirlo con pruebas
   en `tests/` y actualizar
   [dimensionado-plantilla.md](../docs/dimensionado-plantilla.md) y
   [criterio-inicial-modelado-evaluacion.md](../docs/criterio-inicial-modelado-evaluacion.md).

## Decisiones a fijar

- **Variabilidad sobre fases (`cv_proceso > 0`):** si se escala toda la
  suboperación con un único factor aleatorio o se muestrean fases por separado.
- **Reanudación manual tras avería:** si al reparar se solicita operario solo
  por el tiempo manual restante (`preempt-resume`) o se repite la fase manual
  interrumpida (`preempt-repeat`).
- **Tope de réplicas en `S2`:** si se mantiene el límite de diez réplicas o se
  amplía hasta cerrar el `5 %` dentro de `MAX_REPLICAS = 128`.

## Fuera de alcance

- Elegir la plantilla industrial definitiva o cerrarla en nómina por convenio.
- Refinar los `1.500 s` de controles de culata o simular la cola del
  laboratorio compartido (`SUP-03`: `CMM` e `ISO 16232`).
- Modelar turnos/relevos (`paradas`), desplazamientos físicos en polivalencia,
  leyes de fallo generales `LeyFallo`, logística **I/U** o `TFG_Memoria/`.
