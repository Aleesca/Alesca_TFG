# Intralogística automatizada y flota AGV/AMR

Este documento fija el dimensionado técnico y operativo de la manutención interna
automatizada en la configuración de referencia **`U-45` comercial**
(`193,0 × 125,2 m`, `5N/5N · 3,60 m`, escenario único `V300000` con `300.000`
piezas buenas/año por familia y `5.640 h/año` en tres turnos). Su generador es
[`dimensionar_intralogistica.py`](../scripts/simulacion/dimensionar_intralogistica.py),
publicado en `data/fabricacion/resultados/intralogistica-automatizada.json`
y reconciliado aguas abajo en `cobertura-turno.json`,
`dimensionado-plantilla.json`, [`dimensionado de plantilla`](dimensionado-plantilla.md)
y [`costes de fabricación`](costes-fabricacion.md).

> **Caso de dimensionado:** se propone un **parque único de AGV/AMR compartido a
> tres turnos**, con reserva física `N+1`, distribuido en **cinco subflotas no
> intercambiables** (`intralogistica-automatizada.json#/subflotas_agv_amr`), junto con **`3` puestos tripulados
> residuales por turno** justificados por el
> [ensayo de muelles](dimensionado-plantilla.md#dos-frente-a-tres-conductores). La valoración
> económica de estanterías y manutención queda fuera de este documento. La implantación
> queda condicionada a la compatibilidad de vehículos, placas residuales al
> centro de carga real y detalle de interfaces.

> **Flota en la simulación:** la planta simulada
> ([`planta.py`](../src/simulador/planta.py)) usa los activos adoptados de
> `subflotas_agv_amr` (`TALLER_AL_HORIZ`: `7` activos + `1` reserva `N+1`;
> `TALLER_FE_HORIZ`: `7` activos + `1` reserva; total planta `25` activos + `5`
> reservas = `30` físicos) e integra las misiones de frontera `OP-IN -> ALM-ENT`
> (`L-01` en `Al`, `L-03A` en `Fe`) junto con los trayectos hasta `ALM-PT` de
> [`contrastar_manutencion_comercial_iu.py`](../scripts/simulacion/contrastar_manutencion_comercial_iu.py)
> (aceleración de taller `0,3 m/s²` y vuelta de portapiezas vacíos en `CIRCUITOS`
> y `PILA_VACIOS`). En `Al` y `Fe` el motor anual modela posición individual por
> vehículo, aproximación vacía `O-D` antes de recoger (sin duplicar devoluciones
> obligatorias), despacho por carga más cercana con tope anti-inanición de
> `1.800 s` y recarga de oportunidad escalonada del `10 %` (`600 s` por cada
> `5.400 s` de trabajo). El contraste emparejado que descartó `Al = 6`, así como las sensibilidades de tráfico desacoplado y
> averías explícitas de AGV (`24 h` y `flota - 1`), se registran en
> [`ensayar_intralogistica_agv_anual.py`](../scripts/simulacion/ensayar_intralogistica_agv_anual.py)
> (`data/fabricacion/resultados/cribado-agv-anual.json`).

## Condicionantes del layout fijo, corredores comunes e interfaces

El encaje elegido (`encaje-comercial.json`) impone restricciones físicas que
impiden una flota homogénea e intercambiable entre almacén, taller, horno y
célula local:

| Subflota | Flujos cubiertos | Condicionantes físicos y tráfico común | Interfaz física |
| --- | --- | --- | --- |
| **`ALM_5N_RETRACTIL`** *(candidato condicionado)* | `ALM-ENT` y `ALM-PT`, con huecos sobre el mínimo del inventario | Pasillos `3,60 m` (`Ast <= 3,40 m`, `UNE-EN 15620:2022`), `h23 = 7,20 m` (`8,70 m` coronación); placa residual `>= 1.000 kg @ 600 mm` a plena altura sin deducir nominal sin ficha. **No transferible** con suelo | Interfaz muelle (`24,80 m` `ENT` / `46,35 m` `PT` vía paso `2,0 m`) e interfaz Este taller (`28,30 m` `ENT` / `48,15 m` `PT` hacia `TRUNK-MID1/2`); `P&D` en nivel `1` (`4` huecos/almacén <= margen `29/39`) sin invadir pasillos |
| **`TALLER_AL_HORIZ`** | `L-01, L-02, L-04, L-05, C-01..C-05, T-01..T-05` | **Sin segregación por `y`** (`Al` sube a `y = 102,6 m`): comparte `TRUNK-SEP-FE`, `TRUNK-MID1/2` y fondo de saco `TRUNK-DIV-W` (`42,4 m`). Bandejas `4` pz (`22–63 kg` netos) y bastidor `12` pz (`<= 1.000 kg` brutos de diseño `@ 600 mm` con placa residual) | `P&D` `ALM-ENT`/`ALM-PT`, `OP-IN` (`L-01`), `REC-AL`, mesas/buffers `CUL-02/03/04` y `TAP-01..04` |
| **`TALLER_FE_HORIZ`** | `L-03A, L-03B, L-06, G-01B, G-02..G-06A, G-09..G-15` | **Sin segregación por `y`** (`Fe` baja a `y = 29,7 m` en `G-15` y `73,9 m` en `L-03A`): comparte `TRUNK-MID1/2`, `TRUNK-SEP-FE` y `TRUNK-DIV-W`. Cuna no abrasiva tras `OP-90` (`111–122 kg` netos) y bastidor `<= 1.000 kg` brutos (`@ 600 mm` con placa residual) | `OP-10`, `P&D` `ALM-ENT`/`ALM-PT`, `WIP-CIG-1` (`48` pz), `OP-15`, `OP-20..OP-140` y `WIP-CIG-3` (`24` pz) |
| **`TERMICO_OP80`** | `G-06B, G-07, G-08` | Cesta de `36` pz: **`1.129,5 kg` netos** (`36 × 31,375 kg`, masa del forjado sin mecanizar) + **tara `<= 370,5 kg`**, bruto horno `<= 1.500 kg` (`Nabertherm W 2200/.. A` o equiv., cámara `1,00 × 2,25 × 1,00 m`, `180 °C`). Capacidad residual `>= 1.500 kg` al centro de carga real (sin deducir nominal); tiempo transferencia supuesto `15 s + 15 s`. Vehículo: [contrapesada autónoma con mástil](#carga-del-carro-de-op-80) | Eje térmico `WIP-CIG-2A -> OP-80 -> WIP-CIG-2B` (`60 min`, `3` cestas / `40 m²`) `-> OP-90` por `TRUNK-CIG-M` (`6,0 m`) y `TRUNK-SEP-FE` (`5,0 m`) |
| **`CUL01_CELDA`** | `4` enlaces bahía + `2` inter-esperas | Pasillos `BR-AL1N..4` de `4,2 m` (`8 × 8 m`); tiempos estimados con vehículos dedicados, **no prueban** pool ni interfaz `4` vs `2` piezas (`0,7 × 0,6 m`). **No aparcar toda la subflota en `BASE-MAN-CUL` (`24 m²`)**: carga distribuida condicionada al detalle | Soporte local `2` pz (`0,7 × 0,6 m` en banda frontal `2,0 m`) y `16` cunas cerradas (`ESP-CUL-*` y `BASE-MAN-CUL`, donde `8` cunas vacías ocupan `9,60 m²` netos) |

### Gestión común de tráfico, contenedores protegidos y opción `OP-IN` Este

La traza de rutas sobre el grafo ortogonal descarta que los flujos
de `Al` y `Fe` estén segregados por coordenada `y`. Ambos comparten
`TRUNK-SEP-FE`, `TRUNK-MID1`, `TRUNK-MID2` y el fondo de saco oeste
`TRUNK-DIV-W`. La convivencia
descansa en: (1) **gestión común de tráfico FMS/RCS** con reserva de cantón en
`CR-U-COM-02/03` y exclusión de sentido único en `TRUNK-DIV-W`; y (2)
**subflotas no intercambiables y portacargas cerrados/dedicados** (bandejas y
bastidores Al frente a cunas no abrasivas y bastidores Fe) sin superficies de
contacto compartidas.

Como **opción trazada dentro del layout fijo** (evaluada en grafo sin
alterar la línea base), un punto de transferencia en la **cabecera Este
accesible de `SUP-01-07-OP-IN`** acortaba `L-01` y `L-03A` y sacaba ambos flujos
de `TRUNK-DIV-W` y del cruce `CR-U-COM-02`
(`intralogistica-automatizada.json#/sensibilidades/7_opcion_op_in_cabecera_este`).
**No se adopta**: esa cabecera la ocupa el
[carril de retorno de vacíos de preforma](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta),
y los llenos se siguen tomando desde `TRUNK-DIV-W`.

### Condición de candidato en `ALM 5N` y límites en `OP-80` y `CUL-01`

- **Retráctil tripulada.** El [manual de KPC FBR20-8, pp. 6–7](https://ribeenergy.es/uploads/_kpcwarehouse/380/docs/CARRETILLA%20RETR%C3%81CTIL%20FBR20-8_ES_FR.pdf#page=6)
  especifica centro de carga de 600 mm y, para el mástil de 8 m, capacidad
  extendido de 1.500 kg y altura extendida de 8,94 m. El bastidor de diseño
  de hasta 1.000 kg y el apoyo a 7,20 m son compatibles en primera lectura
  con esa variante y los [10 m libres de nave](../specs/especificacion-parcela.md#altura-libre-y-ampliación).
  La confirmación de la sobrelevación necesaria, las instalaciones bajo cercha,
  la placa con desplazador/tara/centro de gravedad reales y la verificación en
  nave de entradas de pasillo, visibilidad y guías (manual, p. 27) quedan fuera
  del alcance digital del TFG al no haberse consultado a proveedores. Los
  2.849 mm de Ast cumplen el límite de 3.400 mm para palé transversal
  de 1.000 × 1.200 mm. No se extrapola el giro a otra orientación de toma.
  La ficha no identifica por sí sola la configuración ofertada al precio de referencia.
- **Comparables `5N` (candidato condicionado):** el retráctil autónomo `5N`
  requiere acreditar conjuntamente `1.000 kg @ 600 mm`, elevación `7,20 m` más
  sobrelevantamiento y `Ast <= 3,40 m` para `1.200 × 1.000 mm`. El Toyota
  Autopilot RAE160 publica `1.380 kg` a `7,00 m` y `650 mm` con mástil B y
  autocarga Li-ion; el Linde K-MATIC tiene variante de `7,20 m` y `1.450 kg`
  nominales a `625 mm` con plomo-ácido en ficha; el STILL FM-X iGo publica
  `Ast` `2.975–3.200 mm` transversal hasta `5.532 mm`. Ninguna ficha certifica
  por sí sola la envolvente conjunta con la placa residual en nivel `5` ni la
  estación `P&D` en nivel `1` sin invadir corredores.
  [Toyota](https://media.toyota-forklifts.eu/published/20602_Original%20document_toyota%20mh.pdf) ·
  [Linde](https://www.linde-mh.ie/media/Datasheets/EN_IE_ds_k_matic_5231_en_a_0224_view.pdf) ·
  [STILL](https://data.still.de/assets/products/Intralogistic_Systems/Automation/Automated_guided_vehicles/pdfs/iGo_systems_EN_TD.pdf)
- **Térmico `OP-80`:** la masa de carga es `1.129,5 kg` netos más tara de cesta
  (`<= 370,5 kg`, bruto horno `<= 1.500 kg`); su selección exige placa de
  capacidad residual al centro de carga real en el eje de toma térmico y
  verificación de los `15 s + 15 s` supuestos frente a la entrega real en el
  [carro del horno](#carga-del-carro-de-op-80) (un activo seguía holgado incluso
  a `60 s + 60 s`).
- **`CUL-01`:** la planta simulada comparte los seis vehículos entre los seis
  enlaces, con las plazas `ESP-*` y los soportes finitos de cada etapa. Quedan fuera del
  alcance digital (sin consulta a integradores ni ensayo físico) la selección de
  la transferencia motorizada `4` vs `2` piezas, la distribución de carga de
  oportunidad fuera de `BASE-MAN-CUL` (`24 m²`) y la simulación física en
  pasillo de `4,2 m`.

### Carga del carro de `OP-80`

La cesta se deja con una **contrapesada autónoma de mástil** sobre el carro
extraído. La referencia es la [Oceaneering MaxMover CB D 2000](https://www.oceaneering.com/maxmover-cb-d-2000/), y
sustituye al MP2000 solo en `TERMICO_OP80`; la flota no cambia. Nabertherm indica
que el carro se carga fuera del horno con grúa o carretilla
([catálogo, p. 5](https://nabertherm.com/sites/default/files/2023-05/thermalprocesstechnology_english.pdf)).

- El MP2000 eleva hasta 200 mm y la chapa del carro queda más alta. Los apiladores
  con brazos bajo las horquillas, como el Linde L-MATIC HD, tampoco sirven: los
  brazos chocan con el carro y sus raíles.
- Se descarta una mesa elevadora por horno, porque añade un equipo fijo y otra
  transferencia, y la carretilla ya alcanza la altura. El puente grúa también
  aparece en la industria, pero no hay ninguno previsto sobre `OP-80`.
- El [simulador](../visor/README.md) dibuja esta maniobra con las posiciones que
  verifica la comprobación de abajo. El motor no la cobra como tarea aparte.
- La carretilla entra por el oeste, porque la puerta abierta queda al este. Después
  retrocede hasta librar el carro y gira hacia `TRUNK-CIG-M`. Los tres hornos se
  han desplazado 1 m al este dentro de su zona para que el giro no ocupe
  `WIP-CIG-2A`.
- Entradas de la ficha: 2.000 kg a 500 mm, 3.350 × 1.250 mm, horquillas de
  1.024 mm con otras longitudes opcionales, giro de 1.718 mm y precisión de
  ± 10 mm y ± 1°. Se supone una horquilla de 1.200 mm, porque el carro sobresale
  por los lados de la cesta y aleja el talón.

La [comprobación](../scripts/distribucion_planta/comprobar_carga_horno.py)
(`data/distribucion-planta/resultados/carga-horno.json`) calcula el centro de
carga real, la capacidad por vuelco y el barrido de la retirada en cada horno.

Condiciones para la compra:

- La placa residual debe cubrir el bruto de la cesta a su centro de carga real. El
  cálculo por vuelco no cubre el límite de 1.500 kg del horno, así que la cesta debe
  respetar `tara_maxima_por_vuelco_kg`.
- El operario debe estar fuera de la franja del carro durante el intercambio y
  nadie puede cruzar el tramo de troncal que ocupa el giro.
- La cesta sale muy cerca del frente del horno. Conviene pedir más recorrido de
  carro o guías de centrado.
- El fabricante debe confirmar la cota del carro y de los raíles, que salen de un
  modelo propio, y la toma de la cesta recién salida del horno. El barrido no
  incluye los campos de protección.

## Implantación y aceptación de las alternativas de manutención

La [comparación de servicio](servicio-manutencion.md) cambia la conducción en
ENT y PT. En ambas opciones el integrador debe coordinar el taller, la célula
y el horno con las contrapesadas de muelle y los traslados de cuarentena y
viruta. Se propone el siguiente alcance para comprobar el encaje y pedir
[ofertas comparables](costes-fabricacion.md#implantación-y-soporte-de-agvamr).

### Navegación y adaptaciones sobre el plano

| Zona | Obra y equipos que debe prever el integrador |
| --- | --- |
| ENT y PT automáticos | Levantar los pasillos con estantes llenos y vacíos. Comparar contornos estables con reflectores en posiciones protegidas y visibles durante el giro y la elevación. Reservar en cabecera, fuera de la maniobra, espera y autocarga. Probar centrado, detección de hueco y placa residual en el último nivel. [Toyota](https://toyota-forklifts.eu/automated-solutions/step-by-step-automation/) describe ambas navegaciones y la conexión al almacén. |
| ENT y PT tripulados | Mantener P&D de muelle y taller con indicación de lado habilitado, identificación del soporte y confirmación del conductor. Impedir acceso simultáneo por ambas caras. Prever acceso peatonal protegido al puesto, aparcamiento de la reserva común y carga según batería. Para la referencia de plomo, estudiar local ventilado y protegido junto a almacenes. Se suprimen mapa y autocarga de las retráctiles. |
| Taller Al y Fe | Probar localización por contornos fijos, excluyendo del mapa bastidores móviles. Instalar referencias de aproximación donde la precisión de las mesas lo exija. Estudiar apartaderos de espera y carga en los extremos de las ramas de cada familia, fuera de los troncales. [STILL](https://www.still.de/en-DE/intralogistics-systems/automation-intralogistics/automated-guided-vehicle.html) describe el guiado por láser y contornos. |
| OP-80 | En el eje de cestas, exigir centrado mecánico, señal de puerta abierta, inmovilización durante intercambio y protección frente a la carga caliente. Situar espera y recarga del lado frío, fuera de WIP-CIG-2A/2B. La [contrapesada autónoma](#carga-del-carro-de-op-80) requiere demostrar compatibilidad térmica y placa residual. |
| CUL-01 | Ensayar SLAM visual y láser del [T300](https://www.pudurobotics.com/en/products/pudut300) con las bahías ocupadas. Distribuir acoplamientos junto a las esperas, sin consumir cunas ni banda de intercambio. Dejar la reserva fuera de BASE-MAN-CUL hasta acreditar el hueco. |

En un circuito estable como el de célula cabe estudiar una banda magnética
con lector o una línea óptica con sensor si el vehículo las admite. La primera
requiere conservar la continuidad de la banda y la segunda, el contraste y la
limpieza. Ambas obligan a modificar el suelo al cambiar el trazado
([comparación de STILL para trenes de arrastre](https://www.still.de/en-DE/trucks/new-trucks/tugger-trains/it-pulls-automatically/operation-and-controlling-of-automated-tugger-trains.html)).
En todos los casos se mantienen las marcas de circulación, pasos, barreras
y líneas de detención, independientes de la guía.

Aplicar las [prioridades del plano](distribucion-planta.md) antes de despachar.
En 01 espera la entrada si hay salida lista. En 02/03 retener en origen hasta
liberar MID1/2 y destino. Bloquear DIV-W hasta la salida del ocupante. En 04
excluir maniobras incompatibles y reservar la recepción. En 05 (vestuarios)
y 06/07/08 (PED-E con SEP-FE, CIG-M y N) detenerse antes del paso y dar
prioridad peatonal. En un tramo compartido sin detección confirmada de
carretillas, separar las ventanas de paso y bloquear el acceso automático
hasta liberación local. Las tres contrapesadas residuales
necesitan posición de estacionamiento, que no figura en la asignación de reservas.

**Personas a pie fuera de los pasos protegidos.** En los pasos `05–08` tiene
prioridad la persona. En el resto de los pasillos la tiene el vehículo
automático, y quien va a pie espera en el borde
([Crown](https://www.crown.com/en-us/blog/articles/automation/a-different-world-safety-training-and-automated-vehicles.html),
[Jungheinrich](https://www.logisnextamericas.com/en/jungheinrich/blogs/5-rules-agv-safety)).
No se cruza ni se pasa junto a los sitios donde un AGV recoge o deja: durante la
transferencia el vehículo puede anular los campos que detectan a las personas
([OMRON OL, manual](https://files.omron.eu/downloads/latest/manual/en/m109_ol-series_amr_(autonomous_mobile_robot)_users_manual_en.pdf)).
Se adopta una separación de 0,61 m, los dos pies que pide
[GM a sus visitas](https://media.gm.com/content/dam/Shared/Images/Facilities/north_america/canada/en/stcatharines/pdf/2025/STCPP-RD-3.2.4%20Visitor%20Safety%20Card%2015-Jul-25.pdf)
alrededor de los equipos móviles. Es una regla de planta, no lo que se ve siempre:
en un [vídeo de Visteon](https://www.youtube.com/watch?v=njapRa-ImR4) (2:51) una
operaria pasa entre el robot parado y la línea. Por eso la detección del vehículo
debe seguir cubriendo a quien no la cumpla. El
[simulador](../visor/README.md) dibuja los caminos con esta regla.

Las ubicaciones son candidatas. Comprobar juntas, pendientes, adherencia,
planitud y carga por rueda frente a los límites del ofertante. Superponer al
plano el barrido cargado, campo de protección y distancia de parada, altura
de mástil, puertas e instalaciones. Acotar defensas, alimentación y acceso de
mantenimiento con equipo aislado, incluida la extracción de una avería sin
ocupar evacuación. No computar dos veces plaza de reserva y cargador salvo
que el vehículo pueda permanecer allí y quede servicio de carga suficiente.

### Del plano al servicio

1. El integrador replanteará la planta en coordenadas de planta, levantará el
   mapa con el vehículo y contrastará puntos fijos, sentidos, velocidades,
   paradas, zonas prohibidas, cruces y estaciones con el grafo. Entregará mapa
   editable, versiones de software, copia recuperable y plano final. Tras mover
   estantes, máquinas o puertas, bloquear la zona, repetir el levantamiento y
   las pruebas afectadas y aprobar la versión antes de distribuirla a la flota.
2. El almacén identifica misión, carga y destino. El gestor reserva itinerario
   y hueco. El autómata confirma permiso de puerta o máquina y posición segura.
   Solo tras confirmar entrega y retirada se libera el tramo y se actualiza
   inventario. Ante discrepancia, bloquear el soporte y reconciliar por número
   de misión. Exigir un único árbitro de cruces incluso con gestores distintos.
3. Medir cobertura y pérdida de paquetes a altura de antena con estantes llenos,
   puertas cerradas y tráfico simultáneo, también en carga y P&D. Acordar por
   modelo umbrales de señal, latencia, interrupción y tiempo sin comunicación.
   Ensayar cambio de punto de acceso en ambos sentidos sin perder sesión.
   La [guía MiR](https://jk.de/media/a2/cc/90/1739201876/MiR_Network_Wi-Fi_Guide.pdf#page=35)
   distingue versiones de software y advierte del cambio de IP. Verificar SSID,
   VLAN y direccionamiento con cada fabricante.
4. Si se pierde el enlace, impedir nuevas autorizaciones, mantener reservado
   el tramo y ejecutar la parada local definida por la evaluación de riesgos.
   Las protecciones locales deben actuar incluso sin wifi. Para reanudar,
   verificar posición, carga, estado de puertas y misión pendiente sin duplicarla.

### Aceptación y formación

El TFG contrasta recorridos, conflictos y escenarios de servicio. El integrador
debe entregar antes del montaje la matriz de señales y ensayos simulados de
bloqueo, pérdida de enlace y recuperación. En planta, registrar por modelo y
turno los ensayos en vacío y con carga límite, frenado y detección con útiles
de prueba, parada de emergencia, giros, transferencias, cambio de antena,
fallo de puerta, batería baja, sustitución y reinicio. Exigir ausencia de
entradas incompatibles y de misiones perdidas o repetidas, y contrastar ciclos,
colas y autonomía con el servicio elegido. Repetir cada fallo corregido antes
de firmar la aceptación. Ninguna de estas pruebas físicas se da por realizada.

Antes del acceso, explicar a personal propio, contratas y visitas los pasos,
avisos, zonas vedadas y comunicación de incidencias. Evaluar en práctica a
conductores y operadores por turno en entrega, bloqueo y recuperación
autorizada. Mantenimiento debe demostrar aislamiento de energías, rescate
según fabricante, inspección de sensores y restauración del mapa. Registrar
competencias y repetir la formación afectada tras cambios. Véanse
[RD 1215/1997, arts. 4 y 5 y anexo II](https://www.boe.es/buscar/act.php?id=BOE-A-1997-17824)
y [RD 486/1997, anexo I, vías de circulación](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8669).


### Encaje de la manutención en planta

El [contraste de recorridos](../scripts/distribucion_planta/cribar_rutas_compartidas.py)
reconstruye los caminos de la matriz origen-destino y los compara con los
[pasos del plano](distribucion-planta.md#esquema-de-bloques-y-recorridos).
Puede reproducirse con `scripts/uv.ps1 run --locked python scripts/distribucion_planta/cribar_rutas_compartidas.py`.
Las claves `tramos` y `cruces_y_flujos` expresan coincidencia espacial. La
[simulación de tráfico](../scripts/distribucion_planta/simular_trafico.py)
(`data/distribucion-planta/resultados/trafico-dinamico.json`) añade tiempos,
prioridades y conflicto dinámico entre vehículos; se resume más abajo.

- MID1/2 y los cruces 02/03 reciben también las recogidas manuales de viruta.
  W-02 entra en DIV-W junto a L-01 y L-03A. La exclusión en el fondo de saco
  debe cubrir al conductor aunque el gestor de flota no le asigne misiones.
- En SEP-FE, W-01 coincide con Al, Fe y el transporte térmico. En CIG-M se
  suma la posible retirada W-03B. Hay que bloquear el paso durante la recogida
  si no se acredita separación. El cruce 05 afecta a Al y los pasos 06/07 al
  eje térmico. En 07/08 se debe prever también W-03B, de frecuencia desconocida.
  Las rutas incompletas de muelle, cuarentenas y célula se rigen por la
  [asignación de traslados](#responsabilidad-de-cada-traslado).
- Reservar una franja peatonal de 1,20 m en un troncal de 5 m no deja margen
  para dos MiR a plena velocidad (`tramos`). No autorizar el cruce en paralelo por esa sola diferencia.
  Si se reduce velocidad o cambia el tiempo de bloqueo, repetir el cálculo
  de servicio antes de atribuir al recorrido la capacidad anterior.

**Simultaneidad de tráfico.** El modelo reserva por ventanas de tiempo la ruta
completa de cada misión (cola FCFS con prioridad por subflota: manuales,
térmico, Al/Fe y portapiezas, con espera en origen), con 72 h y tres semillas.
Solo `TRUNK-CIG-M` (6 m) admite dos vehículos en paralelo con la banda de 1,2 m
(con tope explícito de concurrencia `2`, `paralelo_2`, en
[`simular_trafico.py`](../scripts/distribucion_planta/simular_trafico.py));
el resto de los pasillos tiene margen nulo o negativo, por lo que pasan por
turnos. El simulador exporta además `retencion_en_origen_por_flujo` y admite
los trayectos reales de aproximación vacía extraídos del motor anual para la
sensibilidad desacoplada (`cribado-agv-anual.json#/trafico_desacoplado_con_aproximacion`).
Los cruces peatonales bloquean el paso en `CR-05` con las personas y
paseos de pausa de cada turno, concentrados en la ventana de ±35 min del cambio
de turno. Los resultados están en
`data/distribucion-planta/resultados/trafico-dinamico.json#/escenarios`:

- **Tiempo de toma y depósito.** Los AGV de taller toman en `40 s` y depositan en `30 s`,
  los máximos con entrada frontal de la
  [ficha del MiR1200 Pallet Jack, p. 3](https://www.konicaminolta.com.au/wp-content/uploads/2025/06/MiR1200-Pallet-Jack-Specifications-2.101.pdf#page=3)
  (`55 s` y `50 s` con entrada lateral). No se ha encontrado ningún valor de fabricante menor
  para transpaletas autónomas en puestos de suelo. Las mesas de línea y las posiciones de
  almacén y de `OP-IN` deben admitir entrada frontal. El eje térmico, la célula, las
  retráctiles y los conductores residuales conservan sus tiempos.
- **Paso alterno en los troncales de 5 m.** Frente al paso exclusivo, el
  alterno rebajaba la retención en origen de los AGV de aluminio y apenas cambiaba
  la de los de hierro (`*_completo`). Es una solución viable, con la salvedad de que
  la espera en origen es pesimista y las llegadas son casi regulares.
- **Flota de taller.** Devolver a `OP-IN` los vacíos de preforma en el mismo viaje
  que reparte el lleno se suma a la carga de cada subflota
  (`carga_vacios_eq`) y no exigió más vehículos que los de la matriz. Encadenar
  con `L-02` es preferible, pero no obligatorio
  (`trafico-dinamico.json#/retorno_vacios_preforma`). La flota, con una reserva
  por subflota, bastaba también:
  - en la recuperación a `390` bastidores al día, devolviendo a `OP-IN` los vacíos
    guardados en `5N` (`salvaguardas-retractiles.json#/flota_en_recuperacion`);
  - con vehículos de `1,4 m/s`, como el AGILOX OCF, sin usar la reserva.

  En simulación, con el retorno de vacíos, las dos subflotas quedaban por debajo
  del `83,3 %` que admite el criterio de flota (`85 %` por `98 %` de
  disponibilidad) y `TRUNK-MID1` no se congestionaba (`alterno_vacios`). Ceder
  `L-01` a la subflota Fe no ahorraba vehículos, así que cada familia mueve sus
  bastidores.
- **Portapiezas vacíos y cota W-03B.** Con los `7` activos adoptados en
  `TALLER_AL_HORIZ` y `7` en `TALLER_FE_HORIZ`, el circuito de portapiezas
  sumado al retorno de vacíos de preforma cabe en ambas subflotas por debajo del
  tope operativo (`#/retorno_vacios_preforma/portapiezas` y
  `alterno_vacios_completo`), también en recuperación. Ese circuito sigue
  representándose como un viaje propio por bastidor.
- **Vuelta de los portapiezas vacíos en la simulación de la planta.** El portapiezas
  acompaña a la pieza: el que se vacía a la entrada de una máquina se llena a su salida. Solo
  viaja vacío para cerrar su circuito, desde donde deja de hacer falta hasta donde se vuelve a
  llenar (`CIRCUITOS` en el
  [contraste](../scripts/simulacion/contrastar_manutencion_comercial_iu.py)), y lo lleva el
  vehículo que entrega el último lleno. Los circuitos se cortan donde la pieza pasa de sucia a
  lavada o de bruta a rectificada, para que no compartan portapiezas. Las bandejas y las cunas
  vuelven encajadas en pilas de tres, un supuesto sin fuente; los bastidores y las cestas, de uno
  en uno. Los vacíos de preforma van a `OP-IN`. La célula ya cuenta sus cunas. Se descartó
  intercambiar un vacío por cada lleno en todos los viajes, porque no cabía en las subflotas.
- **Orden de la recepción.** El lote se acepta al descargar y espera en `ALM-ENT`; cada pieza se
  comprueba en `REC-AL` u `OP-10` al abastecer la línea. La matriz origen-destino conserva el
  orden inverso (recepción antes de `ALM-ENT`): son los mismos viajes.
- **Retención dominante y supuesto conservador en `CR-05`.** Entre las rutas
  actuales, **solo `C-05` atraviesa `CR-05`**, bajo el supuesto conservador de que
  cada paso peatonal bloquea por completo la arista vehicular en ±3 m durante
  `ancho / v_peaton` (`hipotesis/peatones_cruce_05`). **`L-05` y `G-15` no cruzan
  `CR-05`**: su retención procede del **paso alterno entre vehículos**. Quitar las
  prioridades de la cola apenas cambiaba el p95.
- **No modelado.** Los peatones en `CR-06..08`, la integración de relevos y
  auxiliares como tráfico dinámico, y `CUL01_CELDA` / `ALM 5N` en el grafo de
  pasillos. La ocupación de pasillo es tiempo de presencia de vehículos sobre el
  horizonte; en `TRUNK-CIG-M`, que admite hasta dos a la vez, no indica
  saturación. Al inyectar únicamente la `retencion_en_origen` media por flujo
  (con los desplazamientos en vacío reales del modelo de tráfico) en el motor anual no
  cambian las decisiones de flota ni de plazo
  (`cribado-agv-anual.json#/sensibilidades_trafico_y_averias`), por lo
  que no se incorporan cantones dinámicos de tráfico dentro del núcleo C++.

Las dimensiones de contraste proceden de [Multitech para el MiR1200](https://www.multitech.ro/en/product/mir1200-pallet-jack/),
[BeeWaTec para el MP2000](https://www.beewatec.com/en/amr/pudu-mp2000)
y [PUDU para el T300](https://www.pudurobotics.com/en/products/pudut300).
La extracción a 90° de un palé con el MP2000 no reproduce el barrido de la
cesta. En célula manda la envolvente del soporte montado. En almacén exigir
al ofertante el Ast configurado y la maniobra en P&D, incluso si conduce una
persona. El margen de huecos después de reservar P&D solo acredita inventario.

En `subflotas` cada reserva necesita su propia posición. Si se tripula ENT/PT,
la reserva de almacén pasa a retráctil manual. Aparte quedan las contrapesadas
de muelle, incluida la tercera si se adopta. El área frontal de referencia
de un cargador MiR (`cargador_mir`) es 18,4 m². No se asigna a un pasillo
en uso ni se multiplica por toda la flota. La simultaneidad de carga depende
de las baterías y de la programación. La
[comprobación geométrica](../scripts/distribucion_planta/comprobar_reservas.py)
(`data/distribucion-planta/resultados/reservas.json`) sitúa en el suelo libre
módulos de 4,0 × 4,6 m con frente a un pasillo vehicular y a 3 m de corredores y
cruces peatonales. Caben una reserva por subflota, dos cargadores para aluminio, dos para
acero, uno para cada una de las demás y el rescate de AGV/AMR, **sin asignar puestos
fijos al fondo de saco `TRUNK-DIV-W`** (`cobertura_de_necesidades/asignacion`). El
módulo es el área frontal del cargador MiR;
faltan largo, anchura con campo de protección y radio de giro de cada vehículo,
así que el barrido no está certificado. El giro a 90° de la retráctil `ALM_5N`
(`Ast <= 3,40 m`) no cabía en los ramales de 4,2 m y sí en los troncales de
5,0 m; MiR y MP2000 cabían en ambos. Las puertas de transferencia de 2,0 m son de
**paso recto** (no giro a 90°) y no validan por sí solas el barrido con carga.

Se conservan los ejes y distancias del modelo. El relevo de almacén se comparte
entre ENT y PT y el recorrido entre centroides cabía en el tiempo reservado. Si
un apartadero desplaza una entrega o modifica un paso, actualizar el grafo, la
[secuencia de relevos](costes-manutencion.md) y el
[servicio](servicio-manutencion.md). En la planta completa de referencia se adoptan las retráctiles
tripuladas con relevo compartido.

## Criterio de dimensionado, márgenes sin apilar y reserva física

1. **Cota inferior por ciclos.** La suma $\sum (V_k \cdot T_{\text{ciclo},k}) / H_{\text{anual}}$
   sin tráfico, bloqueos ni recarga da los vehículos equivalentes de cada
   subflota, con la toma y el depósito de los AGV de taller en `40 s` y `30 s`.
   [Rjeb et al., §§2.1–2.2](https://hal.science/hal-03171181/document)
2. **Carga de oportunidad sin doble descuento en ociosidad.** Con **`10 %`** de
   recarga Li-ion dentro del **`15 %`** de margen de ociosidad (`85 %` tope) y
   **`A_tec = 98 %`**, el factor neto base es
   **`A_tec × min(0,85; 1 − p_carga) = 0,98 × 0,85 = 0,8330`**, evitando apilar
   dos veces `10 %` y `15 %`. La formulación con márgenes separados (`0,85 × 0,98
   × 0,90 = 0,7497`) se evalúa en sensibilidad.
   [Selmair et al., §§3–4](http://max.selmair.de/pdf/Selmair%20et%20al%202019%20-%20Scheduling%20charging%20operations%20of%20autonomous%20AGVs%20in%20automotive%20in-house%20logistics.pdf) ·
   [Dilefeld et al., §§3, 5, 6](https://doi.org/10.1108/lore-12-2024-0017)
3. **Activación por fórmula vs protección espacial y DES anual.** Las subflotas
   no partidas parten de `ceil(carga / factor)`, con la devolución a `OP-IN` de
   los vacíos de preforma incluida en la carga. Sobre esa cota analítica se
   fijan suelos operativos explícitos: `ALM_5N_RETRACTIL` como **par de zonas
   partidas** (`2` en `ALM-ENT` y `2` en `ALM-PT`), `CUL01_CELDA` en **`6`
   activos** (`4+2`) y `TALLER_AL_HORIZ` en **`7` activos** porque el cribado
   anual DES con posiciones, aproximación vacía, frontera `L-01` y recarga
   escalonada (`cribado-agv-anual.json`) descartó `6` activos.
4. **Reserva física `N+1` (supuesto operativo):** `+1` unidad física por
   subflota excluida de la operación normal. En `ALM_5N` la reserva común
   incorpora un retardo de activación de **`120 s`** por el traslado entre
   `ALM-ENT` y `ALM-PT` (`~110 m`), sin extrapolar ese retardo a las demás
   subflotas. La sensibilidad anual de baja explícita de `24 h` sin reserva y la
   cota permanente `flota - 1` (`cribado-agv-anual.json#/sensibilidades_trafico_y_averias`)
   confirman que una baja puntual de `24 h` se absorbe pero operar sin reserva
   física permanente compromete el plazo en `Al` y en `Fe`.

5. **Dos cargadores para aluminio y dos para acero.** Si ambos están ocupados, el vehículo
   espera su turno, y así lo hace la planta base del modelo. El
   [ensayo con uno, dos, tres y sin límite de cargadores](../scripts/simulacion/ensayar_cargadores_puestos_fijos.py)
   (`cargadores-puestos-fijos.json#/resumen`) no cambia el plazo ni siquiera con uno por
   subflota. Se prevén dos para que la avería de un cargador no deje a la subflota sin recarga. No
   se cuentan el camino hasta el cargador ni sus averías, y se suponen recargas de `600 s`.

La carga, los viajes, el ciclo medio, la utilización y el parque de cada subflota
están en `intralogistica-automatizada.json#/subflotas_agv_amr` y el total en `/resumen_parque_unico_3_turnos`.

## Verificación DES de cola aislada (`720 h`) y contraste del núcleo

La simulación a `720 h` (`3` semillas, reserva excluida en operación normal y
`backlog_max` medido **tras** despachar) modela **colas aisladas sin congestión
multi-vehículo, sin bloqueo de cruces `CR-U-COM-01..08`, con proxy de recarga por
umbral (`+600 s`, sin curva `SoC` ni cargadores) y microparadas (`MTTR 1.500 s`)
como indisponibilidad técnica de escenario**. **No valida buffers físicos ni
promete continuidad automática de las máquinas:** acredita exclusivamente
**reducción de cola y espera máxima** ante una baja de `24 h` (`t = 240–264 h`):

Sin reserva, la baja hacía crecer la cola y la espera en `ALM-ENT`, en los AGV de
taller, en el térmico y en la célula. La reserva `N+1` las reducía en todas las
subflotas; en la de almacén la gobierna `ALM-ENT`. En los AGV de taller de aluminio la espera solo
crece durante las horas de la baja; su séptimo vehículo sale del cribado anual
(`cribado-agv-anual.json`). La cola térmica superaba las `3` plazas de `WIP-CIG-2B`, lo que
confirma que **los buffers físicos no están validados** en este DES de cola
abierta (`intralogistica-automatizada.json#/verificacion_des/subflotas_3_turnos_720h`).

El **contraste exclusivo del núcleo en el motor de planta (`3.000` entradas)**
registrado es anterior a los tramos hasta `ALM-PT` y al intercambio de vacíos:
**omite `L-01`, `L-03A`, `C-05`, `T-05` y `G-15`**, recarga y tráfico de
pasillos. No daba bloqueo de máquina, lo que no significa ausencia de tráfico.
Quitar un vehículo de `Al` cargaba más el núcleo sin bloquear máquinas; quitar uno de `Fe` ya
bloqueaba alguna, antes de sumar las entradas y salidas a `ALM`
(`intralogistica-automatizada.json#/verificacion_des/contraste_nucleo_motor_manutencion`).

## Sensibilidades del parque AGV/AMR (sin suelos ocultos)

Cada sensibilidad se publica en `intralogistica-automatizada.json#/sensibilidades`: carga de oportunidad,
disponibilidad técnica, márgenes separados y estrés combinado, `ALM 5N` como pool
único, taller sin portacargas universal, pool y piezas por viaje en `CUL-01`,
cabecera Este de `OP-IN`, retorno interior vacío sin O-D, reserva compartida
`Fe`/térmico. Decisiones y condiciones que dependen de ellas:

- La cabecera Este de `OP-IN` no se adopta: la ocupa el carril de retorno de
  vacíos.
- El retorno interior vacío sin O-D (`CUL-01->04`, `TAP-01->04`,
  `WIP-CIG-1->OP-140`) cabía en la flota adoptada
  ([tráfico](#encaje-de-la-manutención-en-planta)).
- La reserva compartida de `Fe` y `OP-80` solo es válida si la de `Fe` admite la
  cesta (`<= 1.500 kg`) al centro de carga real.

## Responsabilidad de cada traslado

Se comparan el almacén automático y las retráctiles tripuladas, con los mismos
conductores residuales. El transporte horizontal sigue
automatizado. La [matriz de recorridos](../scripts/distribucion_planta/calcular_encaje_espacial_iu.py)
fija los extremos de los flujos codificados. El reparto de las entregas es
una propuesta para comprobar con el integrador. En cada estación de entrega
y recogida (P&D), el vehículo de origen deposita la carga y confirma que
ha liberado la posición antes de que el de destino la retire.

| Flujo y trayecto | Carga y conducción | Transferencia propuesta |
|---|---|---|
| Camión de entrada → OP-IN | Bastidores de preformas, contrapesada con conductor IN | IN descarga y deja el bastidor en la posición de recepción. Garita registra el camión. |
| L-01/02 y L-03A/B, OP-IN → REC-AL u OP-10 → ALM-ENT | Bastidor, vehículo automático de aluminio (`L-01` y `L-02`) o de hierro (`L-03A/B`) | El vehículo toma y deposita en las mesas. Recepción comprueba el lote y autoriza la entrada. |
| Interfaz de ALM-ENT o ALM-PT ↔ hueco asignado | Bastidor lleno o vacío, retráctil del almacén correspondiente | En automático, las horquillas ejecutan la orden del sistema. En tripulado, el conductor de retráctil toma, eleva y confirma la ubicación. No se asigna esta maniobra a IN ni OUT. |
| L-04/05/06, ALM-ENT → CUL-01, TAP-01 o WIP-CIG-1 | Bastidor, vehículo horizontal automático | La retráctil deja en P&D y el vehículo lleva a la entrada de línea. El puesto receptor identifica la referencia antes de abrir el lote. |
| Entre operaciones de culata, tapa y cigüeñal | Bandeja, soporte de célula, cuna o cesta térmica según la subflota | Mesas y cargadores intercambian con el vehículo. El titular de la operación atiende alarmas. La cesta de horno requiere su interfaz específica. |
| C-05, T-05 y G-15, CUL-04, TAP-04 u OP-140 → ALM-PT | Producto liberado, vehículo automático por familia | El puesto final entrega el producto protegido. La retráctil recoge en P&D. |
| S-01, ALM-PT → OP-OUT → camión | Bastidor terminado, contrapesada OUT | La retráctil prepara en P&D. OUT lo acerca a la rampa antes de la cita y carga. |
| S-02, camión → OP-OUT → ALM-PT | Retornables vacíos del cliente, contrapesada OUT | OUT descarga los vacíos antes de cargar el terminado y los deja en P&D tras la cita; la retráctil ubica. El retorno interno de vacíos entre inicio y final de línea sigue como sensibilidad del transporte horizontal. |
| W-01/02/03A, CUL-01, TAP-01 u OP-30–50 → SUP-05-06 | Contenedor de viruta de 500 kg, conductor residual | El puesto prepara y separa el recipiente. El conductor intercambia lleno por vacío. Para W-03B desde OP-90 se exige recipiente compatible con lodos y se desconoce la frecuencia. |
| Q-S, puestos de control → SUP-03 | Muestras agrupadas, ruta a cargo de verificación | Calidad recoge, identifica y entrega al laboratorio. No se reserva una carretilla de muelle para la ruta rutinaria. |
| QT-01/02, REC-AL y OP-10 → Q-REC-AL y Q-REC-FE. QT-03/04, finales de aluminio → Q-CUL y Q-TAP. QT-05A/B/C, OP-90/120/140 → Q-CIG-90/120/FIN | Bastidor, bandeja o cuna retenida, conductor residual con equipo compatible | Calidad bloquea y señala el destino. El conductor traslada y confirma la segregación. Solo Calidad autoriza la salida. |
| Consumibles y avisos sin frecuencia medida | Desde el punto de suministro acordado al puesto solicitante, o desde el punto de incidencia a una posición segura, por conductor residual habilitado | El solicitante identifica carga y destino. Mantenimiento decide si hace falta otro medio. No se presupone que una contrapesada pueda remolcar un vehículo averiado. |

IN y OUT son funciones. El [simulador de muelles](../scripts/simulacion/dimensionar_muelles_des.py)
asigna al primer conductor libre un camión pendiente, después una pausa
y finalmente una tarea auxiliar. También con tres conductores comparte
la cola. El relevista sustituye a quien descansa y la reserva física solo
reemplaza un vehículo indisponible. Ninguno aporta otra misión simultánea.
Si se necesita manipulación manual adicional en una interfaz automática,
hay que medirla y asignarla antes de aceptar la dotación.

## Operación tripulada residual, calidad `SUP-03`, `S-02` y mantenimiento

- **Justificación por simultaneidad (`3` puestos/turno):** hay dos articulados
  atracados en paralelo durante buena parte del día y `1` conductor colapsaba
  (`comprobar_jornada_muelles.py`). Con la descarga de llenos y la carga de
  vacíos en cada cita, `S-01`/`S-02`, los residuos `W-01/02/03A` y una bolsa
  supuesta de `1.500 h/año` (`W-03B`, consumibles e incidencias), dos conductores
  también se saturaban en el estrés combinado de muelles
  ([contraste](dimensionado-plantilla.md#dos-frente-a-tres-conductores)). La
  carga equivalente publicada en `intralogistica-automatizada.json` usa una
  cita anterior y no rige.
- **Equipo tripulado residual genérico:** `3` equipos genéricos definidos por
  carga e interfaz (`<= 1.000 kg` bastidor `1,20 × 1,00 m` sobre rampa `UNE-EN
  1398` y contenedor `500 kg` viruta/CBN en `SUP-05-06`, contrapesado/apilador/
  transpaleta por concretar en detalle sin preadjudicar transpaleta única).
- **Vacíos `S-02` en consistencia `1:1`:** se contabilizan **una sola vez** en
  `ALM-PT` vía `S-02` (`1:1` con `S-01`; el registro conserva el destino previo
  `ALM-ENT`). La diferencia frente a las entradas se calibra como margen
  explícito y el eventual retorno interior sin arco `O-D` en la matriz se
  cuantifica aparte; el retorno adoptado a `OP-IN` se calcula en la simulación de
  tráfico.
- **Flujos de calidad `Q-S-*` reconciliados con `SUP-03`:** con las frecuencias de
  `metodo-humano-sup03.json`, el traslado `1 a 1` sin agrupar
  (`Q-S-TAP-CMM/EXT`, `Q-S-CUL/EXT`, `Q-S-CIG-120/140` y metalografía) superaba
  la holgura del técnico `SUP-03`. Bajo **supuesto operativo**, el muestreo
  rutinario se asigna por **rutas agrupadas** (lotes de `4` o de `12`) al
  `verificador_calidad_planta` / `SUP-03`, y las cuarentenas `QT-*` (`ND`) al
  apoyo residual sujeto a aviso, **sin afirmar cobertura extra sin verificar**.
- **Mantenimiento e indisponibilidad:** el preventivo aplica la hipótesis de
  `cobertura_turno.py` (`15 h` L-V + `20 h` fuera de turno por medio)
  sobre los AGV/AMR y los tripulados
  (`cobertura-turno.json#/mantenimiento/plan_preventivo_estimado`). El
  correctivo AGV queda fuera del alcance digital al no disponerse de tasas
  empíricas ni ofertas de mantenimiento de fabricante (las microparadas `2 %` /
  `MTTR 1.500 s` son indisponibilidad de escenario y no acreditan horas-persona
  de reparación).
- **Reconciliación aguas abajo:** la flota está incorporada en
  `intralogistica-automatizada.json`, `cobertura-turno.json`,
  `dimensionado-plantilla.json`, [`dimensionado de plantilla`](dimensionado-plantilla.md)
  y [`costes de fabricación`](costes-fabricacion.md).

## Reproducción (solo lectura) y límites fuera del alcance digital

```powershell
.\scripts\uv.ps1 run --locked --extra cad --group geometria python scripts/infra/comprobar_resultados.py simulacion/dimensionar_intralogistica.py
```

Quedan fuera del alcance digital del TFG (sin consulta a fabricantes ni pruebas
físicas en nave): (1) placa residual real de retráctil `5N`, cesta térmica
(`<= 1.500 kg` brutos) y bastidor (`<= 1.000 kg`) al centro de carga efectivo;
(2) selección definitiva de transferencia motorizada `4` vs `2` piezas y carga
distribuida de oportunidad fuera de `BASE-MAN-CUL`; (3) frecuencias físicas
`QT-*`/`W-03B` y equipo residual genérico; (4) pruebas FAT/SAT en nave,
cantones dinámicos de pasillo dentro del motor anual C++ (descartados tras la
sensibilidad desacoplada), curvas electroquímicas `SoC`,
planificación `MAPF 3D` con peatones reales y pasillo `4,2 m`; (5) tasas
empíricas de correctivo AGV de fabricante y ofertas de las cinco retráctiles
autónomas; y (6) el precio del AGILOX OCF, que no se ha encontrado en fuentes
públicas (la flota se valora con el MiR1200).
