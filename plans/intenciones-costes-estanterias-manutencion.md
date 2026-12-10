# Intenciones para estimar el coste de estanterías y manutención interna (`Bloque 4.3`)

Quiero cuantificar el **Bloque 4.3 — Estanterías y manutención interna** de
[costes de fabricación](../docs/costes-fabricacion.md) para el escenario vigente
`V300000` (inversión y amortización anual a nivel total planta, sin IVA ni coste
financiero y sin repartir todavía entre familias).

El layout interior cerrado `U-45-COM` (`5N/5N · 3,60 m` en
[distribución en planta](../docs/distribucion-planta.md)), el dimensionado del
parque único compartido a tres turnos con reserva física `N+1` de
[intralogística automatizada](../docs/intralogistica-automatizada.md) y los
comparables de referencia de
[inventario de equipos comerciales](../docs/inventario-equipos-comerciales.md)
son premisas vigentes que no se reabren. Queda autorizada la búsqueda de fuentes
públicas europeas y españolas para respaldar tarifas, normativa y estimaciones
orientativas documentadas (Nivel 3) sin depender de ofertas comerciales externas.

Criterios que deben guiar este trabajo:

- **Estanterías `5N/5N` según práctica industrial:** valorar los almacenes
  `ALM-ENT` y `ALM-PT` por hueco instalado, garantizando que el criterio cubre
  estructura, niveles de largueros (aclarando el nivel inferior apoyado en
  solera), protecciones a nivel de suelo, señalización, anclajes y montaje.
- **Parque físico compartido, infraestructura e integración:** valorar en base
  el parque único compartido entre los tres turnos (incluidas las reservas
  físicas `N+1` de las cinco subflotas AGV/AMR), los equipos tripulados
  residuales de muelles y residuos (sin preadjudicar un único tipo comercial y
  evaluando su reserva en sensibilidad), las baterías, los puntos de carga de
  oportunidad, las estaciones de transferencia (`P&D`) y el sistema de gestión
  de tráfico y flota (`FMS/RCS`) con su integración. Los condicionantes abiertos
  en ingeniería de detalle (como la compatibilidad completa en `5N` o la cesta
  térmica de `OP-80`) deben trasladarse como hipótesis explícitas e intervalos
  de Nivel 3, sin atribuir a un comparable comercial una certificación que su
  ficha no acredita.
- **Unidades de carga logísticas con titularidad explícita:** separar de forma
  trazable los contenedores de viruta/lodo y el *pool* de bastidores retornables,
  explicitando el criterio de propiedad (planta frente a cliente/proveedor) para
  evitar distorsiones en el CAPEX base.
- **Régimen de tenencia, tecnología Li-ion y amortización LIS:** adoptar en base
  la compra amortizable con tecnología **Li-ion** y carga de oportunidad bajo un
  diseño de partida sin sala ATEX (sujeto a comprobación reglamentaria de la
  instalación), anualizada con coeficientes lineales oficiales **LIS**
  verificados en BOE y diferenciados por naturaleza de activo cuando proceda
  (estanterías, vehículos, baterías y software). Evaluar como sensibilidades la
  alternativa **plomo-ácido** (recambio de baterías y sala de carga), el
  ***renting* financiero sin mantenimiento** —separando explícitamente su
  componente financiero implícito del principal amortizable para que la
  comparación frente a la compra sin coste financiero sea justa y homogénea— y
  las variaciones de flota relevantes del estudio técnico (márgenes separados,
  estrés combinado y escenario sin reserva física como cota inferior).
- **Balance económico frente al escenario tripulado anterior:** contrastar el
  esfuerzo inversor y el coste anual de la solución AGV/AMR frente a una flota
  íntegramente tripulada equivalente, cruzándolo de forma transparente con el
  ahorro laboral ya cuantificado en el Bloque 2 para visibilizar el efecto neto
  sin duplicar partidas entre bloques.
- **Fronteras estrictas y contribución modular al Bloque 3:** mantener fuera de
  `4.3` los muelles (`4.1`), los conductores residuales (`2`), la energía de
  recarga (`3`), los utillajes y sistemas propios de proceso (`4.2b`, incluidas
  cunas `CUL-01`, cestas `OP-80` y `SUP-05-06` conceptual) y todo mantenimiento
  externo o inspección periódica (`4.4`, motivo por el que se excluye el
  *renting full-service*). Incorporar la información de potencias de carga y
  `FMS` para el futuro Bloque 3 de manera modular, preservando intacto el censo
  eléctrico ya registrado en el Bloque `4.2a`.
