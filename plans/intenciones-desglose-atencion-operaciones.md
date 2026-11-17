# Intenciones para desglosar la atención humana por operación y conciliar las rutas

Tras fijar las cotas parciales de carga en
[dimensionar_plantilla.py](../scripts/dimensionar_plantilla.py) y la cobertura
conservadora `H-RES-01` (`124` puestos simultáneos) en
[dimensionado-plantilla.md](../docs/dimensionado-plantilla.md), la simulación
dinámica sigue sin poder evaluar plantillas eficientes: la culata mantiene
total humano `ND`, las rutas conservan discrepancias sin resolver y tapa y
cigüeñal carecen de cronograma ordenado de fases.

Este plan resuelve primero ese cuello de datos y coherencia antes de integrar
el personal en el motor estocástico o reabrir comparaciones de capacidad,
layout I/U o costes.

## Principio para tramos sin cronometraje

Para los bloques que carecen de medición de taller —en particular los controles
de culata (`720 s` en `CUL-01` y `600 s` en `CUL-04`), la descarga de `CUL-03`,
la parte humana de las preparaciones por grupo o campaña, la secuencia interna
de los `324 s` manuales de `TAP-01` y el reparto interno de `OP-10`, `OP-120` y
`OP-140`— **se fijarán hipótesis explícitas de diseño académico respaldadas por
fuente o criterio técnico verificable** cuando exista referencia aplicable.

Toda entrada se clasificará de forma trazable en tres categorías:
- **Dato registrado** ya presente en los JSON canónicos.
- **Derivación** calculada desde operaciones o fuentes del proyecto.
- **Hipótesis explícita de diseño** justificada documentalmente, sin
  presentarla nunca como tiempo medido de taller ni como calibración real.

## Pasos previstos

1. **Higiene documental previa:**
   - Resolver explícitamente el diff pendiente al final de
     [dimensionado-plantilla.md](../docs/dimensionado-plantilla.md) (decidir si
     se revierte o se consolida) antes de ampliar resultados.
   - Actualizar la frase desactualizada de
     [criterio-inicial-modelado-evaluacion.md](../docs/criterio-inicial-modelado-evaluacion.md#L179-L183)
     para distinguir la implementación determinista ya existente en
     [personal_planta.py](../scripts/simulacion_estocastica/personal_planta.py)
     de la integración estocástica aún pendiente en
     [motor.py](../scripts/simulacion_estocastica/motor.py) y
     [campana.py](../scripts/simulacion_estocastica/campana.py).
2. **Conciliar anomalías abiertas en las rutas vigentes:**
   - Resolver `OP-80` en `ruta-tiempos-ciguenal.json` (`auxiliares_s = 540`
     equivalente a `15 s/pz` frente a `operario_s = 10 s/pz`), `OP-140`
     (ubicación exacta de los `30 s` de control de brida dentro de `96 s`) y
     la imputación de `prep_lote_s` en `OP-30`, `OP-40` y `OP-50` dentro del
     amarre continuo `turn_mill_OP30_40_50`.
   - Unificar la regla de carga/descarga de `CUL-03` (`30 s` carga + `140 s`
     automático) frente a `CUL-04` (`60 s` manipulación) y documentar un
     criterio explícito de preparaciones para los lotes vigentes (`20`, `200` y
     `1.000` piezas).
3. **Investigar respaldos técnicos y formular el catálogo canónico de fases:**
   - Revisar las fuentes ya almacenadas (`operaciones-estudio.json`,
     `soluciones-procesos-posteriores.json`, `taladrado-brida-ciguenal.json`,
     `mecanica-tapa.json`, *Martinez et al.* `PMC12185752`) y realizar
     búsqueda técnica acotada cuando falte respaldo para palpado, desbarbado,
     control en máquina o CMM.
   - Publicar en el almacén canónico SQLite un registro estructurado de fases
     ordenadas para `CUL-R..CUL-04`, `TAP-R..TAP-04` (Escenario 0 y, si se
     aprueba contrastarlo, Escenario 1) y `OP-10..OP-140`, con `duracion_s`,
     `manual`, `base_pieza_o_lote`, `personas_requeridas`, `solapable` y
     `procedencia_o_hipotesis`.
   - Verificar mediante prueba automática que la suma de fases concilia
     (`abs_tol=1e-6`) con `proceso_s` / `ciclo_estacion_s` de cada ruta.
4. **Deslindar el laboratorio compartido (`CMM` e `ISO 16232`):**
   - Separar en `CUL-04`, `TAP-04` (`auditoria_compartida_hipotesis`) y
     `OP-140` la ocupación de equipo compartido frente a la atención humana,
     sin duplicar controles ya incluidos en las rutas.
5. **Recalcular cargas y contrastar fases reales frente a `H-RES-01`:**
   - Actualizar [dimensionar_plantilla.py](../scripts/dimensionar_plantilla.py)
     para sustituir el `ND` de culata por el desglose trazable (marcando qué
     partidas son hipótesis de diseño).
   - Ejecutar un contraste determinista reproducible en
     [`MotorPersonal`](../scripts/simulacion_estocastica/personal_planta.py#L23)
     sobre la ventana de `540` entradas por familia frente a los `124` puestos
     de `H-RES-01`.
   - Documentar qué puestos requieren `personas > 1` (estaciones donde
     `operario_s > takt`, como `OP-10`, `OP-120` y `OP-140`), qué agrupaciones
     exigen polivalencia dentro de familia y la necesidad de separar la espera
     de personal respecto a `sobre_recurso` antes de pasar al motor
     estocástico.

## Decisiones previas al arrancar la ejecución

- Confirmar si en `TAP-01` se mantiene solo el Escenario 0 (`324 s` manuales) o
  se incluye también el Escenario 1 (`144 s`) en el catálogo de fases.
- Confirmar la regla de preparaciones en `turn_mill_OP30_40_50` (un reglaje de
  amarre continuo frente a tres imputaciones) y si se admite polivalencia de
  operarios entre puestos de la misma familia (nunca entre aluminio y acero).

## Fuera de alcance

- Fusionar [`MotorPersonal`](../scripts/simulacion_estocastica/personal_planta.py#L23)
  con [`MotorEstocastico`](../scripts/simulacion_estocastica/motor.py#L34),
  resolver `unidad.token` con averías, implementar `paradas`/relevos o añadir
  leyes de fallo `LeyFallo` (pertenece al plan inmediatamente posterior).
- Fijar buffers físicos (`cola_max`), distancias o flota de layout **I/U**,
  nómina definitiva de convenio, costes CAPEX/OPEX o coste por pieza buena.
- Reabrir la selección de parcela, modelar montaje/ensayo del motor o editar la
  memoria LaTeX (`TFG_Memoria/`).

## Resultado esperado

Un catálogo canónico de fases de atención humana y laboratorio verificado en
SQLite (sin `ND` sin clasificar y con hipótesis académicas trazables), las
anomalías de ruta conciliadas, la limpieza documental aplicada y un contraste
determinista frente a `H-RES-01` que defina los requisitos exactos para
integrar el personal en el motor estocástico.

## Referencias

- [Dimensionado de la plantilla de la simulación](../docs/dimensionado-plantilla.md)
- [Criterio inicial de modelado y evaluación](../docs/criterio-inicial-modelado-evaluacion.md)
- [Rutas de fabricación](../docs/rutas-fabricacion.md)
- [Motor con personal](../scripts/simulacion_estocastica/personal_planta.py) y
  [dimensionamiento de plantilla](../scripts/dimensionar_plantilla.py)
