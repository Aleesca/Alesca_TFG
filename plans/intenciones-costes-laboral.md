# Intenciones para estimar el coste laboral de fabricación

Quiero cuantificar el **Bloque 2 — Laboral de fabricación** del estudio de
[costes de fabricación](../docs/costes-fabricacion.md) para el escenario vigente
`V300000`, trabajando en la rama `costes/laboral` (fuera de `main`) y abriendo
su PR contra `main` cuando el resultado esté completo y verificado.

Quiero partir sin reabrirlas de la dotación simultánea adoptada (`101` puestos),
la apertura (`5.640 h/año`) y la fórmula de equivalencia en nómina recogidas en
el [dimensionado de plantilla](../docs/dimensionado-plantilla.md) y en
`data/fabricacion/resultados/cobertura-turno-u45.json`, respetando las reglas de
frontera, trazabilidad y anti-doble conteo del marco de costes.

Decisiones específicas para este entregable:

- **Frontera de personal:** valorar únicamente los `101` puestos operativos de
  taller/turno, dejando fuera el personal diurno de `SUP-08` (`P2/P3` y
  recepción).
- **Corte de mantenimiento fuera de turno:** cubrir en Laboral solo los `3`
  mantenedores propios por turno (correctivo y preventivo L–V) y dejar las
  `4.664,0 h/año` fuera de turno fuera de este bloque, asignadas al futuro
  **Bloque 4.4** como criterio de modelización (para respetar el tope legal de
  `80 h/año` de horas extra del `ET art. 35.2` y no reabrir la plantilla de
  `101` puestos).
- **Base salarial y cotizaciones:** calcular en **coste empresa** (salario base
  + pagas + pluses de turnicidad y nocturnidad de tres turnos + cotización
  empresarial TGSS vigente, sin antigüedad ni complementos variables o
  voluntarios), tomando como referencia el Convenio Colectivo del Metal de
  Cuenca (`2025–2028`). Si una función no figura literalmente en Cuenca, admitir
  encuadre Nivel 3 apoyado en el Convenio Estatal del Metal o la ETCL de
  Castilla-La Mancha con ajuste reproducible.
- **Ausencias (`a`):** fijar `a = 0 %` como cota inferior explícita y recoger la
  tasa oficial de absentismo/IT (INE/ETCL, sin duplicar vacaciones ni pausas ya
  absorbidas) en la banda y sensibilidades.
- **Estructura de salida:** separar el laboral directo por familia (`€/año` y
  `€/pieza buena`) del laboral indirecto como bolsa total planta (sin repartir
  hasta Proceso), siguiendo el patrón reproducible del Bloque 4.1 (script,
  registro en el almacén SQLite, pruebas y actualización de
  [costes de fabricación](../docs/costes-fabricacion.md)).
