# Intralogística automatizada y flota AGV/AMR en `U-45`

Este documento fija el dimensionado técnico y operativo de la manutención interna
automatizada en la configuración de referencia **`U-45` comercial**
(`193,0 × 125,2 m`, `5N/5N · 3,60 m`, escenario único `V300000` con `300.000`
piezas buenas/año por familia y `5.640 h/año` en tres turnos). Su generador es
[`dimensionar_intralogistica_u45.py`](../scripts/simulacion/dimensionar_intralogistica_u45.py),
publicado en `data/fabricacion/resultados/intralogistica-automatizada-u45.json`
y reconciliado aguas abajo en `cobertura-turno-u45.json`,
`dimensionado-plantilla.json`, [`dimensionado de plantilla`](dimensionado-plantilla.md)
y [`costes de fabricación`](costes-fabricacion.md).

> **Caso de dimensionado:** se propone un **parque único compartido a tres turnos**
> de **`23` AGV/AMR físicos (`18` activos + `5` en reserva física `N+1`)**
> distribuidos en **cinco subflotas no intercambiables**, junto con **`3`
> puestos tripulados residuales por turno** justificados por el
> [ensayo de muelles](dimensionado-plantilla.md#dos-frente-a-tres-conductores)
> (reducción de **`13` puestos/turno** frente al antecedente tripulado de `16`;
> el resultado publicado conserva los `2` del cálculo inicial). La valoración económica del **Bloque 4.3** queda fuera de este
> documento. La implantación queda condicionada a la compatibilidad de
> vehículos, placas residuales al centro de carga real y detalle de interfaces.

## Condicionantes del layout fijo `U-45-COM`, corredores comunes e interfaces

El encaje `U-45-COM` (`encaje-comercial.json`) impone restricciones físicas que
impiden una flota homogénea e intercambiable entre almacén, taller, horno y
célula local:

| Subflota | Flujos cubiertos (`U-45-COM`) | Condicionantes físicos y tráfico común | Interfaz física en `U-45-COM` |
| --- | --- | --- | --- |
| **`ALM_5N_RETRACTIL`** *(candidato condicionado)* | `ALM-ENT` (`1.280` huecos vs `1.251` mín.) y `ALM-PT` (`4.860` huecos vs `4.821` mín.) | Pasillos `3,60 m` (`Ast <= 3,40 m`, `UNE-EN 15620:2022`), `h23 = 7,20 m` (`8,70 m` coronación); placa residual `>= 1.000 kg @ 600 mm` a plena altura sin deducir nominal sin ficha. **No transferible** con suelo | Interfaz muelle (`24,80 m` `ENT` / `46,35 m` `PT` vía paso `2,0 m`) e interfaz Este taller (`28,30 m` `ENT` / `48,15 m` `PT` hacia `TRUNK-MID1/2`); `P&D` en nivel `1` (`4` huecos/almacén <= margen `29/39`) sin invadir pasillos |
| **`TALLER_AL_HORIZ`** | `L-01, L-02, L-04, L-05, C-01..C-05, T-01..T-05` (`808.662` viajes/año) | **Sin segregación por `y`** (`Al` sube a `y = 102,6 m`): comparte `TRUNK-SEP-FE`, `TRUNK-MID1/2` y fondo de saco `TRUNK-DIV-W` (`42,4 m`). Bandejas `4` pz (`22–63 kg` netos) y bastidor `12` pz (`<= 1.000 kg` brutos de diseño `@ 600 mm` con placa residual) | `P&D` `ALM-ENT`/`ALM-PT`, `OP-IN` (`L-01`), `REC-AL`, mesas/buffers `CUL-02/03/04` y `TAP-01..04` |
| **`TALLER_FE_HORIZ`** | `L-03A, L-03B, L-06, G-02..G-06A, G-09..G-15` (`935.393` viajes/año) | **Sin segregación por `y`** (`Fe` baja a `y = 29,7 m` en `G-15` y `73,9 m` en `L-03A`): comparte `TRUNK-MID1/2`, `TRUNK-SEP-FE` y `TRUNK-DIV-W`. Cuna no abrasiva tras `OP-90` (`111–122 kg` netos) y bastidor `<= 1.000 kg` brutos (`@ 600 mm` con placa residual) | `OP-10`, `P&D` `ALM-ENT`/`ALM-PT`, `WIP-CIG-1` (`48` pz), `OP-20..OP-140` y `WIP-CIG-3` (`24` pz) |
| **`TERMICO_OP80`** | `G-06B, G-07, G-08` (`25.290` viajes/año) | Cesta de `36` pz: **`1.094,87 kg` netos** (`36 × 30,413 kg`) + **tara `<= 405,13 kg`**, bruto horno `<= 1.500 kg` (`Nabertherm W 2200/.. A` o equiv., cámara `1,00 × 2,25 × 1,00 m`, `180 °C`). Capacidad residual `>= 1.500 kg` al centro de carga real (sin deducir nominal); tiempo transferencia supuesto `15 s + 15 s` | Eje térmico `WIP-CIG-2A -> OP-80 -> WIP-CIG-2B` (`60 min`, `3` cestas / `40 m²`) `-> OP-90` por `TRUNK-CIG-M` (`6,0 m`) y `TRUNK-SEP-FE` (`5,0 m`) |
| **`CUL01_CELDA`** | `4` enlaces bahía + `2` inter-esperas (`455.196` viajes/año) | Pasillos `BR-AL1N..4` de `4,2 m` (`8 × 8 m`); tiempos estimados sobre `6` pares dedicados `(1,1,1,1)+2`, **no prueban** pool ni interfaz `4` vs `2` piezas (`0,7 × 0,6 m`). **No aparcar `7` AMR en `BASE-MAN-CUL` (`24 m²`)**: carga distribuida condicionada al detalle | Soporte local `2` pz (`0,7 × 0,6 m` en banda frontal `2,0 m`) y `16` cunas cerradas (`ESP-CUL-*` y `BASE-MAN-CUL`, donde `8` cunas vacías ocupan `9,60 m²` netos) |

### Gestión común de tráfico, contenedores protegidos y opción `OP-IN` Este

La traza real de rutas sobre el grafo ortogonal de `U-45-COM` descarta que los
flujos `O-D` estén segregados por coordenada `y`: `Al` alcanza `y = 102,6 m`
(`L-02/L-04/L-05`) y `y = 85,0 m` (`C-02`), mientras `Fe` circula por `y = 73,9 m`
(`L-03A`) y `y = 29,7 m` (`G-15`). Ambos flujos comparten `TRUNK-SEP-FE`,
`TRUNK-MID1`, `TRUNK-MID2` y el fondo de saco oeste `TRUNK-DIV-W`. La convivencia
descansa en: (1) **gestión común de tráfico FMS/RCS** con reserva de cantón en
`CR-U-COM-02/03` y exclusión de sentido único en `TRUNK-DIV-W`; y (2)
**subflotas no intercambiables y portacargas cerrados/dedicados** (bandejas y
bastidores Al frente a cunas no abrasivas y bastidores Fe) sin superficies de
contacto compartidas. La única excepción es `L-01`, que mueve la subflota Fe con el
bastidor propio de aluminio ([reparto](#encaje-de-la-manutención-en-u-45)).

Como **opción trazada dentro del layout fijo `U-45-COM`** (evaluada en grafo
sin alterar la línea base), habilitar un punto de transferencia en la **cabecera
Este accesible de `SUP-01-07-OP-IN`** (`x = 42,0..42,4 m`, eje `TRUNK-MID1` en
`(44,9; 82,4 m)`) valida sin hojas `BR-*` y reduce **`L-01`** de `29,23 m` a
**`3,17 m`** (`3,57 m` contando la brecha de `0,40 m`, `-0,0866` eq. en `Al`) y
**`L-03A`** de `58,20 m` a **`25,80 m`** (`26,20 m` con brecha, `-0,0538` eq. en
`Fe`), sacando ambos flujos de `TRUNK-DIV-W` y del cruce `CR-U-COM-02`. **No se
adopta**: esa cabecera la ocupa el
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
- **Térmico `OP-80`:** la masa de carga es `1.094,87 kg` netos más tara de cesta
  (`<= 405,13 kg`, bruto horno `<= 1.500 kg`); su selección exige placa de
  capacidad residual al centro de carga real en el eje de toma térmico y
  verificación de los `15 s + 15 s` supuestos frente al cargador real (`1`
  activo sigue holgado incluso a `60 s + 60 s`: `0,1753` eq.).
- **`CUL-01`:** la revalidación previa usó `6` pares dedicados `(1,1,1,1)+2`
  con `15 s/pz` local y `15/10 s` en inter-esperas; el paso a pool de `6`
  activos elimina los bloqueos en el DES de enlaces (véase al final). Quedan
  fuera del alcance digital (sin consulta a integradores ni ensayo físico) la
  selección de la transferencia motorizada `4` vs `2` piezas, la distribución
  de carga de oportunidad fuera de `BASE-MAN-CUL` (`24 m²`) y la simulación
  física en pasillo de `4,2 m`.

## Implantación y aceptación de las alternativas de P05

La [comparación de servicio](servicio-manutencion.md) cambia la conducción en
ENT y PT. En ambas opciones el integrador debe coordinar el taller, la célula
y el horno con las contrapesadas de muelle y los traslados de cuarentena y
viruta. Se propone el siguiente alcance para comprobar el encaje y pedir
[ofertas comparables](costes-fabricacion.md#implantación-y-soporte-de-agvamr-p06).

### Navegación y adaptaciones sobre el plano

| Zona | Obra y equipos que debe prever el integrador |
| --- | --- |
| ENT y PT automáticos | Levantar los pasillos con estantes llenos y vacíos. Comparar contornos estables con reflectores en posiciones protegidas y visibles durante el giro y la elevación. Reservar en cabecera, fuera de la maniobra, espera y autocarga. Probar centrado, detección de hueco y placa residual en el último nivel. [Toyota](https://toyota-forklifts.eu/automated-solutions/step-by-step-automation/) describe ambas navegaciones y la conexión al almacén. |
| ENT y PT tripulados | Mantener P&D de muelle y taller con indicación de lado habilitado, identificación del soporte y confirmación del conductor. Impedir acceso simultáneo por ambas caras. Prever acceso peatonal protegido al puesto, aparcamiento de la reserva común y carga según batería. Para la referencia de plomo, estudiar local ventilado y protegido junto a almacenes. Se suprimen mapa y autocarga de las retráctiles. |
| Taller Al y Fe | Probar localización por contornos fijos, excluyendo del mapa bastidores móviles. Instalar referencias de aproximación donde la precisión de las mesas lo exija. Estudiar apartaderos de espera y carga en los extremos de las ramas de cada familia, fuera de los troncales. [STILL](https://www.still.de/en-DE/intralogistics-systems/automation-intralogistics/automated-guided-vehicle.html) describe el guiado por láser y contornos. |
| OP-80 | En el eje de cestas, exigir centrado mecánico, señal de puerta abierta, inmovilización durante intercambio y protección frente a la carga caliente. Situar espera y recarga del lado frío, fuera de WIP-CIG-2A/2B. La [referencia comercial MP2000](https://brimerx.com/products/mp2000-al-native-pallet-handling-robot) requiere demostrar compatibilidad térmica y de transferencia. |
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

Las ubicaciones son candidatas. Comprobar juntas, pendientes, adherencia,
planitud y carga por rueda frente a los límites del ofertante. Superponer al
plano el barrido cargado, campo de protección y distancia de parada, altura
de mástil, puertas e instalaciones. Acotar defensas, alimentación y acceso de
mantenimiento con equipo aislado, incluida la extracción de una avería sin
ocupar evacuación. No computar dos veces plaza de reserva y cargador salvo
que el vehículo pueda permanecer allí y quede servicio de carga suficiente.

### Del plano al servicio

1. El integrador replanteará U-45-COM en coordenadas de planta, levantará el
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


### Encaje de la manutención en U-45

El [contraste de recorridos](../scripts/distribucion_planta/comprobar_trafico_p07.py)
reconstruye los caminos de la matriz origen-destino y los compara con los
[pasos del plano](distribucion-planta.md#esquema-de-bloques-y-recorridos).
Puede reproducirse con `scripts/uv.ps1 run --locked python scripts/distribucion_planta/comprobar_trafico_p07.py`.
Las claves `tramos` y `cruces_y_flujos` expresan coincidencia espacial. La
[simulación de tráfico](../scripts/distribucion_planta/simular_trafico_u45.py)
(`data/distribucion-planta/resultados/trafico-dinamico-u45.json`) añade tiempos,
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
- Reservar una franja peatonal de 1,20 m en un troncal de 5 m deja margen
  nulo para dos MiR a plena velocidad y 0,90 m a velocidad reducida según
  `tramos`. No autorizar el cruce en paralelo por esa sola diferencia.
  Si se reduce velocidad o cambia el tiempo de bloqueo, repetir el cálculo
  de servicio antes de atribuir al recorrido la capacidad anterior.

**Simultaneidad de tráfico.** El modelo reserva por ventanas de tiempo la ruta
completa de cada misión (cola FCFS con prioridad por subflota: manuales,
térmico, Al/Fe y portapiezas, con espera en origen), con 72 h y tres
semillas. Solo `TRUNK-CIG-M` (6 m) admite dos vehículos en paralelo con la
banda de 1,2 m; el resto de los pasillos tiene margen nulo o negativo, por lo
que pasan por turnos. Los cruces peatonales bloquean el paso en `CR-05` con
91 personas por turno y 546 paseos de pausa, concentrados en la ventana de ±35
min del cambio de turno. Resultados (`escenarios/*`):

- **Paso alterno en los troncales de 5 m.** Frente al paso exclusivo, el
  alterno rebaja la retención en origen en el p95 de `TALLER_AL_HORIZ` de 8,4 s
  a 5,9 s y apenas cambia la de `TALLER_FE_HORIZ` (5,0 s → 4,8 s). El paralelo
  ideal da 3,4 s y 4,0 s. Es una solución viable, con la salvedad de que
  la espera en origen es pesimista y las llegadas son casi regulares.
- **Portapiezas vacíos y cota W-03B (comparación homogénea en paso alterno).**
  Con el mismo modo de circulación, `TALLER_AL_HORIZ` pasa de **`77,95 %`**
  (`alterno_od`) a **`86,80 %`** con 3 activos (`alterno_portapiezas_al3`,
  supera el tope del 85 %), y baja a **`65,18 %`** con 4 activos
  (`alterno_portapiezas_al4`) y **`65,70 %`** en el escenario completo
  (`alterno_completo_al4`), mientras `TRUNK-SEP-FE` pasa de una presencia de
  vehículos del `32,91 %` al `47,36 %` del horizonte. El **4.º activo de
  aluminio es condicional** a incorporar el circuito de retorno de portapiezas
  vacíos; no modifica la flota base de 3 activos ni P08.
- **Retorno de vacíos de preforma a la cabecera Este de `OP-IN`
  (`retorno_vacios_preforma`).** El vacío vuelve en el mismo viaje que repartió
  el lleno, por `TRUNK-MID1` y sin usar el paso de carretilla de `2,0 m`. Si el
  AGV vuelve después sin carga, la subflota Al sube a `2,563` equivalentes y
  pediría un 4.º activo (límite con 3: `2,499`). Si encadena la entrega del vacío
  con la siguiente recogida de `L-02`, baja a `2,494`, sin margen: exigiría
  encadenar casi todos los retornos y circular por las calles de `OP-IN` a
  `1,37 m/s`, y no bastaría en la recuperación tras un corte de suministro. A la
  subflota Fe, en cambio, le sobraban `0,43` equivalentes. **Se adopta que Fe lleve también `L-01`, de `OP-IN` a `REC-AL`**, sin
  comprar un `4.º` AGV de aluminio (`137.025 €`). Al queda en `2,281` y Fe en `3,113` de
  `3,332` (`#/reparto`), y la flota basta también:
  - sin encadenar (`2,350` en Al), así que encadenar es preferible pero no obligatorio;
  - con los AGV a `0,25 m/s` dentro de las calles de `OP-IN`, o a `1,33 m/s` de media en
    toda la nave en lugar de los `1,5 m/s` supuestos;
  - en la recuperación a `390` bastidores al día, con `2,309` y `3,193` y al menos
    `0,39 m/s` en calle o `1,38 m/s` de media en toda la nave; devolver a `OP-IN` los vacíos guardados en `5N` suma `0,05`
    a Al (`salvaguardas-retractiles-u45.json#/flota_en_recuperacion`).

  El reparto no mezcla materiales: el AGV solo toca la base de un bastidor de preforma
  sin mecanizar, propio de su familia, con la misma huella y límite de `1.000 kg` que el
  de cigüeñal. Exige que el gestor de flota asigne `L-01` a Fe y comprar el mismo modelo
  para las dos subflotas, como ya supone la valoración, para que las mesas de `REC-AL`
  sirvan a ambas. La reserva de cada subflota no cambia.

  En simulación, Al trabaja al `83,62 %` sin encadenar (`alterno_vacios_al3`) y al
  `80,75 %` encadenando (`alterno_vacios_encadenados_al3`); con el reparto quedan Al al `73,55 %` y Fe al
  `78,80 %` (`alterno_vacios_reparto`). `TRUNK-MID1` no se congestiona: su
  presencia de vehículos pasa del `20,6 %` al `24,6 %` y al `17,7 %`,
  respectivamente.
- **Con el circuito de portapiezas vacíos hace falta un AGV de aluminio más** (`137.025 €`).
  Con `4` activos `L-01` vuelve a su subflota y no hay que encadenar: Al queda en `2,826`
  y Fe en `2,951` de `3,332` (`#/retorno_vacios_preforma/portapiezas_con_4_al`), y en
  simulación al `69,95 %` y al `75,06 %` (`alterno_vacios_completo_al4`). Basta también en la
  recuperación, con `1,22 m/s` de media
  (`salvaguardas-retractiles-u45.json#/flota_en_recuperacion/portapiezas_con_4_al`).
  Ceder también `L-02` a Fe no lo evita: Fe pasaría del `83,3 %` que admite el criterio
  de flota (`85 %` por `98 %` de disponibilidad).
- **Con vehículos de `1,4 m/s`, en la recuperación trabaja también la reserva de aluminio.** El reparto
  base necesita entonces `1,38 m/s` de media, casi su velocidad máxima. Con la reserva en
  marcha y `L-01` de vuelta en Al la carga es menor que la del punto anterior y sobra margen.
  Durante esas `12` jornadas Al queda sin reserva.
- **Límite: el tiempo de toma y depósito.** El modelo supone `15 s` por maniobra y la flota
  base admite de media hasta `17,2 s`, `16,4 s` en la recuperación (`maniobra_maxima_s`). La
  [ficha del MiR1200](https://www.konicaminolta.com.au/wp-content/uploads/2025/06/MiR1200-Pallet-Jack-Specifications-2.101.pdf#page=3)
  da hasta `40 s` para recoger un europalé y `30 s` para dejarlo. No es el tiempo de una mesa
  fija, pero con esos máximos la flota no bastaría. Al comprar se exige una media de `15 s`
  en las mesas de línea. Si no se cumple, hay que volver a dimensionar la flota.
- **Retención dominante y supuesto conservador en `CR-05`.** Entre las rutas
  actuales, **solo `C-05` atraviesa `CR-05`** (`p95` `68,1 s`, máx. `308 s`),
  bajo el supuesto conservador de que cada paso peatonal bloquea por completo
  la arista vehicular en ±3 m durante `ancho / v_peaton` (`hipotesis/peatones_cruce_05`).
  **`L-05` y `G-15` no cruzan `CR-05`**: su retención (`p95 ≈ 67–69 s` en
  `alterno_od`, frente a `< 8 s` en `paralelo_od`) procede del **paso alterno
  entre vehículos**. Quitar las prioridades de la cola apenas cambia el p95.
- **No modelado.** Los peatones en `CR-06..08`, el desplazamiento en vacío, la
  integración de relevos y auxiliares como tráfico dinámico; `CUL01_CELDA` y
  `ALM 5N` no están en el grafo. La ocupación de pasillo es tiempo
  de presencia de vehículos sobre el horizonte; en `TRUNK-CIG-M`, que admite dos
  a la vez, no indica saturación.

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
[comprobación geométrica](../scripts/distribucion_planta/comprobar_reservas_u45.py)
(`data/distribucion-planta/resultados/reservas-u45.json`) toma los 3.283 m²
de suelo libre en 26 polígonos; 15 admiten el módulo de 4,0 × 4,6 m con frente
a un pasillo vehicular y a 3 m de corredores y cruces peatonales, con 50
módulos en total. Cubren las 11 necesidades (una reserva y un cargador por
subflota más el rescate de P06), sin ninguna sin sitio y **sin asignar puestos
fijos al fondo de saco `TRUNK-DIV-W`** (se reubican en `TRUNK-MID2` y
`TRUNK-SEP-FE`). El módulo es el área frontal del cargador MiR; faltan largo,
anchura con campo de protección y radio de giro de cada vehículo, así que el
barrido no está certificado. El margen de giro a 90° sobre la banda libre es
de 1,1 m (MiR), 1,0 m (MP2000) y **−0,4 m (`ALM_5N`, `Ast <= 3,40 m`)** en
los ramales de 4,2 m (1,4 / 1,3 / −0,1 m en `BR-U-E`) y de 1,9 / 1,8 /
**+0,4 m** en los troncales de 5,0 m. Las puertas de transferencia de 2,0 m son
de **paso recto** (no giro a 90°) y no validan por sí solas el barrido con
carga.

Se conservan los ejes y distancias del modelo. El relevo de almacén se
comparte entre ENT y PT: el recorrido mide 85 m entre centroides (71 s) y
cabe en el tiempo reservado. Si un apartadero desplaza una entrega o modifica un paso,
actualizar el grafo, la [secuencia de relevos](costes-manutencion.md) y el
[servicio](servicio-manutencion.md). En el cierre P08 se adoptan las
retráctiles tripuladas con relevo compartido como referencia presupuestaria
(`121.164.727,20 €/año`).


## Criterio de dimensionado, márgenes sin apilar y reserva física

1. **Cota inferior por ciclos.** La suma $\sum (V_k \cdot T_{\text{ciclo},k}) / H_{\text{anual}}$
   sin tráfico, bloqueos ni recarga da **`11,2411` vehículos equivalentes**
   (`ALM 5N` `2,1296` con distancias diferenciadas muelle/Este taller, `Al`
   `2,3998`, `Fe` `2,7932`, térmico `0,0631`, `CUL-01` `3,8554`).
   [Rjeb et al., §§2.1–2.2](https://hal.science/hal-03171181/document)
2. **Carga de oportunidad sin doble descuento en ociosidad.** Con **`10 %`** de
   recarga Li-ion dentro del **`15 %`** de margen de ociosidad (`85 %` tope) y
   **`A_tec = 98 %`**, el factor neto base es
   **`A_tec × min(0,85; 1 − p_carga) = 0,98 × 0,85 = 0,8330`**, evitando apilar
   dos veces `10 %` y `15 %`. La formulación con márgenes separados (`0,85 × 0,98
   × 0,90 = 0,7497`) se evalúa en sensibilidad.
   [Selmair et al., §§3–4](http://max.selmair.de/pdf/Selmair%20et%20al%202019%20-%20Scheduling%20charging%20operations%20of%20autonomous%20AGVs%20in%20automotive%20in-house%20logistics.pdf) ·
   [Dilefeld et al., §§3, 5, 6](https://doi.org/10.1108/lore-12-2024-0017)
3. **Activación por fórmula vs protección espacial.** Se activan por fórmula las
   subflotas no partidas (`Al`: `ceil(2,3998/0,8330) = 3`; `Fe`: `4`; térmico:
   `1`). Se protegen explícitamente `ALM_5N_RETRACTIL` como **par de zonas
   partidas** (`2` `ALM-ENT` sobre `1,2523` eq. + `2` `ALM-PT` sobre `0,8773`
   eq. = `4`) y `CUL01_CELDA` en **`6` activos** (`4+2`) al no existir contraste
   de pool ni de interfaz `2/4` piezas.
4. **Reserva física `N+1` (supuesto operativo `U-45`):** `+1` unidad física por
   subflota (`5` en reserva) excluida de la operación normal. En `ALM_5N` la
   reserva común incorpora un retardo de activación de **`120 s`** por el
   traslado entre `ALM-ENT` y `ALM-PT` (`~110 m`, `97,1 m` en grafo más acceso).

| Subflota | Carga `Rjeb` (eq.) | Viajes/año | Ciclo medio (s) | Activos base | Util. ciclo (%) | Util. / `A_tec` (%) | Standby `N+1` | Parque físico |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ALM_5N_RETRACTIL` (`2+2`) | 2,1296 | 451.734 | 95,72 | **4** (`2` ENT + `2` PT) | 53,24 | 54,33 | **1** | **5** |
| `TALLER_AL_HORIZ` | 2,3998 | 808.662 | 60,25 | **3** | 79,99 | 81,62 | **1** | **4** |
| `TALLER_FE_HORIZ` | 2,7932 | 935.393 | 60,63 | **4** | 69,83 | 71,26 | **1** | **5** |
| `TERMICO_OP80` | 0,0631 | 25.290 | 50,71 | **1** | 6,31 | 6,44 | **1** | **2** |
| `CUL01_CELDA` | 3,8554 | 455.196 | 171,97 | **6** (protegidos) | 64,26 | 65,57 | **1** | **7** |
| **Total parque único 3 turnos** | **11,2411** | **2.676.275** | — | **18** | **62,45** | — | **5** | **23** |

## Verificación DES de cola aislada (`720 h`) y contraste del núcleo

La simulación a `720 h` (`3` semillas, reserva excluida en operación normal y
`backlog_max` medido **tras** despachar) modela **colas aisladas sin congestión
multi-vehículo, sin bloqueo de cruces `CR-U-COM-01..08`, con proxy de recarga por
umbral (`+600 s`, sin curva `SoC` ni cargadores) y microparadas (`MTTR 1.500 s`)
como indisponibilidad técnica de escenario**. **No valida buffers físicos ni
promete continuidad automática de las máquinas:** acredita exclusivamente
**reducción de cola y espera máxima** ante una baja de `24 h` (`t = 240–264 h`):

- **`ALM_5N_RETRACTIL` (par de colas `2 ENT + 2 PT`, retardo `120 s` en reserva):**
  gobernado por `ALM-ENT` (`nominal` `48` misiones, `68,35 s` media). En la
  ventana de baja `240–264 h`, pasar de sin reserva a `N+1` reduce la cola de
  **`387` a `13` misiones** y la espera media de ventana de **`14.855,69 s` a
  `41,56 s`** (`máx.` `25.974,22 -> 879,32 s`; `ALM-PT` pasa de `13` a `4`).
- **`TALLER_AL_HORIZ` (`3` activos + `1` standby):** `nominal` `116` misiones
  (`179,38 s` media, `2.937,65 s` máx.). Sin reserva en ventana `240–264 h`, la
  cola sube a **`959` misiones** (`14.358,79 s` media, `24.251,67 s` máx.); con
  `N+1`, baja a **`41` misiones** (`132,34 s` media, `1.019,77 s` máx.).
- **`TALLER_FE_HORIZ` (`4` activos + `1` standby):** `nominal` **`47` misiones**
  (`75,45 s` media); baja sin reserva **`243` misiones** (`2.566,30 s` media en
  ventana, `5.255,79 s` máx.); baja con reserva **`51` misiones** (`29` en
  ventana, `56,53 s` media en ventana, `1.090,03 s` máx. `720 h`).
- **`TERMICO_OP80` (`1` activo + `1` standby):** `nominal` **`8` misiones**
  (`3,21 s` media, `6.058,18 s` máx. por solape sintético de microparada/umbral);
  baja sin reserva **`111` misiones** (`46.000,53 s` media y `86.643,15 s` máx.
  en ventana, `90.232,05 s` máx. `720 h`); baja con reserva **`5` misiones** (`0,76 s` media y `243,15 s` máx. en
  ventana, `3.832,05 s` máx. `720 h`). Que `nominal` (`8`) y `con reserva` (`5`)
  superen las `3` plazas de `WIP-CIG-2B` confirma que **los buffers físicos no
  están validados** en este DES de cola abierta.
- **`CUL01_CELDA` (`6` activos + `1` standby):** `nominal` `15` misiones (`50,39 s`
  media); sin reserva **`31` misiones** en ventana (`151,59 s` media); con
  reserva **`14` misiones** en ventana (`15` global, `52,85 s` media).
- **Contraste exclusivo del núcleo en `MotorManutencion` (`3.000` entradas):**
  **omite `L-01`, `L-03A`, `C-05`, `T-05` y `G-15`**, recarga y tráfico de pasillos.
  `bloqueo_maquina_total_s = 0,0 s` indica ausencia de bloqueo de máquina en ese
  núcleo (no ausencia de tráfico). Con `Al=3, Fe=4, térmico=1` cierra en `61,84 % /
  62,49 % / 6,33 %`; caer a `Al=2` eleva el núcleo `Al` a **`92,82 %`** y caer a
  `Fe=3` eleva `Fe` a **`83,38 %`** antes de sumar las entradas y salidas a `ALM`.

## Sensibilidades del parque AGV/AMR (sin suelos ocultos)

| Sensibilidad | Activos / físicos | Lectura técnica |
| --- | --- | --- |
| Carga oportunidad `5 %` / `15 %` en ociosidad | `18 / 23` (`0`) | `15 %` coincide con la ociosidad de `85 %` (`factor = 0,8330`) |
| Carga `20 %` (`> 15 %` ociosidad) o `A_tec = 95 %` | `19 / 24` (`+1` en `Al` a `20 %`) / `18 / 23` (`0` a `95 %`) | A partir de `> 15 %` de carga, `Al` requiere cuarto vehículo |
| **Márgenes separados** (`0,7497`, `10 %` fuera de ociosidad) | `19 / 24` (`+1` en `TALLER_AL_HORIZ`) | Recupera `Al = 4` si las ventanas de carga no coinciden con esperas |
| **Estrés combinado** (`15 %` fuera ociosidad + `95 %` `A_tec`) | `20 / 25` (`+1` `Al`, `+1` `Fe`) | `Al: 3 -> 4`, `Fe: 4 -> 5` (`factor = 0,6864`) |
| `ALM 5N` como pool único sin partición (`retardo 120 s`) | `3` act. / `4` fís. (`-1` vs `2+2`) | DES `3` act.: `89,75 s` media, `46` cola sin medir traslados cruzados `~110 m`; baja a `2` act. con `30 %` doble ciclo (`1,4907` eq.) o sin vacíos en altura (`1,5287` eq.) |
| Taller sin portacargas universal (`bastidor` ≠ `bandeja`) | `8` act. (`+1` vs `Al+Fe=7`) / `+3` fís. | `Al` sube a `4` activos (`2+2`) y exige reservas propias por tipo |
| `CUL-01` fórmula pool (`5`), sensibilidad `2/4` pz (`+15/+30 %`) y `[1,2,2,1]` | `5` (teór.) / `6` (`+15 %`) / `7` (`+30 %`) / `8+1` | A `+30 %` (`223,56 s`), la fórmula pide `7` activos y con `6` la cola DES salta de `15` a `82` (`3.683,2 s` máx.) |
| Opción cabecera Este `OP-IN` | `-0,0866` eq. `Al`, `-0,0538` eq. `Fe` | No adoptada: esa cabecera la ocupa el carril de retorno de vacíos |
| Retorno interior vacío sin O-D (`CUL-01->04`, `TAP-01->04`, `WIP-CIG-1->OP-140`) | `+0,2775` eq. `Al`, `+0,0507` eq. `Fe` | Si no lo absorbe la vuelta de `L-04/05/06`, `Al` pasa a `4` activos (`2,6773 eq.`) |
| Standby pesado compartido `Fe` / `OP-80` | `22` fís. (`-1`) | Válido solo si reserva `Fe` admite cesta `<= 1.500 kg` (`1.094,87 kg` netos + tara) al centro real |
| Operación tripulada residual `3` puestos/turno | `+1` puesto/turno | Adoptada tras el ensayo de muelles; el resultado publicado conserva los `2` del cálculo inicial |

## Responsabilidad de cada traslado

Se comparan dos o tres conductores residuales con almacén automático y con
retráctiles tripuladas. El transporte horizontal sigue
automatizado. La [matriz de recorridos](../scripts/distribucion_planta/calcular_encaje_espacial_iu.py)
fija los extremos de los flujos codificados. El reparto de las entregas es
una propuesta para comprobar con el integrador. En cada estación de entrega
y recogida (P&D), el vehículo de origen deposita la carga y confirma que
ha liberado la posición antes de que el de destino la retire.

| Flujo y trayecto | Carga y conducción | Transferencia propuesta |
|---|---|---|
| Camión de entrada → OP-IN | Bastidores de preformas, contrapesada con conductor IN | IN descarga y deja el bastidor en la posición de recepción. Garita registra el camión. |
| L-01/02 y L-03A/B, OP-IN → REC-AL u OP-10 → ALM-ENT | Bastidor, vehículo automático de aluminio (`L-02`) o de hierro (`L-01` y `L-03A/B`) | El vehículo toma y deposita en las mesas. Recepción comprueba el lote y autoriza la entrada. |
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

IN y OUT son funciones. El [simulador de muelles](../scripts/simulacion/dimensionar_muelles_des_u45.py)
asigna al primer conductor libre un camión pendiente, después una pausa
y finalmente una tarea auxiliar. También con tres conductores comparte
la cola. El relevista sustituye a quien descansa y la reserva física solo
reemplaza un vehículo indisponible. Ninguno aporta otra misión simultánea.
Si se necesita manipulación manual adicional en una interfaz automática,
hay que medirla y asignarla antes de aceptar la dotación.

## Operación tripulada residual, calidad `SUP-03`, `S-02` y mantenimiento

- **Justificación por simultaneidad (`3` puestos/turno):** hay dos articulados
  atracados en paralelo durante buena parte del día y `1` conductor colapsa
  (`comprobar_jornada_muelles_u45.py`). Con la descarga de llenos y la carga de
  vacíos en cada cita, `S-01`/`S-02` (`680,56 h/año` cada uno), los residuos
  `W-01/02/03A` (`71,10 h/año`) y una bolsa supuesta de `1.500 h/año` (`W-03B`,
  consumibles e incidencias), dos conductores también se saturan en `S4`
  ([contraste](dimensionado-plantilla.md#dos-frente-a-tres-conductores)). La
  carga equivalente publicada en `intralogistica-automatizada-u45.json` usa la
  cita anterior de `55/45 min` y queda como antecedente.
- **Equipo tripulado residual genérico:** `3` equipos genéricos definidos por
  carga e interfaz (`<= 1.000 kg` bastidor `1,20 × 1,00 m` sobre rampa `UNE-EN
  1398` y contenedor `500 kg` viruta/CBN en `SUP-05-06`, contrapesado/apilador/
  transpaleta por concretar en detalle sin preadjudicar transpaleta única).
- **Vacíos `S-02` en consistencia `1:1`:** se contabilizan **una sola vez** en
  `ALM-PT` vía `S-02 = 75.000` (`1:1` con `S-01`; el resultado publicado conserva
  el destino previo `ALM-ENT`); la diferencia de `+867`
  bastidores/año frente a `3 × 25.289 = 75.867` entradas (`+1,16 %`) se calibra
  como margen explícito (`+0,0069` eq. `5N`), y el eventual retorno interior sin
  arco `O-D` en matriz se cuantifica aparte (`+0,2775` eq. `Al`, `+0,0507` eq. `Fe`); el retorno
  adoptado a `OP-IN` se calcula en la simulación de tráfico.
- **Flujos de calidad `Q-S-*` reconciliados con `SUP-03`:** usando las
  frecuencias de `metodo-humano-sup03.json`, el traslado `1 a 1` sin agrupar
  (`Q-S-TAP-CMM/EXT`, `Q-S-CUL/EXT`, `Q-S-CIG-120/140` y metalografía) sumaría
  `2.519,63 h/año` (`0,4467` eq.), superior a la holgura del técnico `SUP-03`
  (`1.996,1 h/año` sobre `4.794 h`). Bajo **supuesto operativo**, el muestreo
  rutinario se asigna por **rutas agrupadas** (`629,91 h/año` en lotes de `4`
  o `209,97 h/año` en lotes de `12`) al `verificador_calidad_planta` / `SUP-03`,
  y las cuarentenas `QT-*` (`ND`) al apoyo residual sujeto a aviso, **sin
  afirmar cobertura extra sin verificar**.
- **Mantenimiento e indisponibilidad:** el preventivo aplica la hipótesis
  existente de `simular_cobertura_turno_u45.py` (`15 h` L-V + `20 h` fuera de
  turno por medio) sobre **`25` medios** (`23` AGV/AMR + `2` tripulados):
  **`375,0 h/año` L-V + `500,0 h/año` fuera de turno = `875,0 h/año`**. El
  correctivo AGV queda fuera del alcance digital al no disponerse de tasas
  empíricas ni ofertas de mantenimiento de fabricante (las microparadas `2 %` /
  `MTTR 1.500 s` son indisponibilidad de escenario y no acreditan horas-persona
  de reparación).
- **Reconciliación aguas abajo cerrada:** la reducción de `24 -> 23` AGV físicos
  (`19 -> 18` activos; `-35,0 h/año` de preventivo, `-20,0 h/año` fuera de
  turno) ya está incorporada en `intralogistica-automatizada-u45.json`,
  `cobertura-turno-u45.json` (`4.844,0 h/año` fuera de turno),
  `dimensionado-plantilla.json`, [`dimensionado de plantilla`](dimensionado-plantilla.md)
  y [`costes de fabricación`](costes-fabricacion.md).

## Reproducción (solo lectura) y límites fuera del alcance digital

```powershell
.\scripts\uv.ps1 run --locked ruff check scripts/simulacion/dimensionar_intralogistica_u45.py
.\scripts\uv.ps1 run --locked pytest tests/simulacion/test_dimensionar_intralogistica_u45.py -q
```

Quedan fuera del alcance digital del TFG (sin consulta a fabricantes ni pruebas
físicas en nave): (1) placa residual real de retráctil `5N`, cesta térmica
(`<= 1.500 kg` brutos) y bastidor (`<= 1.000 kg`) al centro de carga efectivo;
(2) selección definitiva de transferencia motorizada `4` vs `2` piezas y carga
distribuida de oportunidad fuera de `BASE-MAN-CUL`; (3) frecuencias físicas
`QT-*`/`W-03B` y equipo residual genérico; (4) pruebas FAT/SAT en nave,
simulación continua multi-vehículo con peatones reales, pasillo `4,2 m` y
cargadores en implantación; y (5) tasas empíricas de correctivo AGV y ofertas
de las cinco retráctiles autónomas.

## Verificación DES de seis enlaces con soportes y tráfico en 8 cruces (CRN)

Con semillas idénticas entre escenarios (`common random numbers`, `semillas_identicas = true`), el modelo DES verifica tanto la saturación por soportes en `CUL-01` como la asignación completa de cruces y el acoplamiento entre demoras de despacho y paro de máquina por hambre de buffer:

1. **Seis enlaces de `CUL-01` (`720 h`, 3 semillas CRN, `58.104` misiones/tramo):**
   el despacho limita la admisión y propaga bloqueo a `CUL-01-BRUTO` por existencias finitas de soportes `2 pz` (`CUL-01-BRUTO: 8`, `CUL-01-A: 19`, `CUL-01-CIERRES: 18`) y `3` cunas por estación `ESP-*` (`16` cunas cerradas).

   | Escenario (`CUL-01`, 6 activos base) | Espera media (s) | Espera máx. (s) | Backlog máx. | Ocup. máx. soportes (B / A / C) | Bloqueo `CUL-01-BRUTO` (ev. / s máx.) |
   | --- | ---: | ---: | ---: | ---: | ---: |
   | Dedicado (`6` sin baja) | 1.255,83 | 27.111,35 | 25 | 8 / 18 / 6 | `8.049` / `2.139.641,77 s` |
   | Pool (`6` nominal) | 16,13 | 1.455,65 | 7 | 6 / 10 / 10 | `0` / `0,0 s` |
   | Pool baja 24 h sin standby | 16,92 | 1.562,51 | 8 | 6 / 10 / 10 | `0` / `0,0 s` |
   | Pool baja 24 h con standby `N+1` | 16,11 | 1.455,65 | 7 | 6 / 10 / 10 | `0` / `0,0 s` |

   Bajo despacho dedicado el cuello `B1_BRUTO_OUT`/`L1_BRUTO_A` satura los `8` soportes de `CUL-01-BRUTO` y retiene hasta `7.375` despachos en `L1_BRUTO_A`, bloqueando el corte; pasar a despacho en `pool` sobre los mismos `6` activos anula los bloqueos de máquina con idénticas llegadas.

2. **Tráfico en 8 cruces, `CR-U-COM-08` y paro por hambre acoplado a buffers (`240 h`, 3 semillas CRN):**
   todos los flujos `O-D` trazados en grafo quedan asignados a sus cruces reales; `CR-U-COM-08` queda fuera de los flujos automáticos base (donde solo recibe tráfico el flujo tripulado ocasional `W-03B`: `['CR-U-COM-07', 'CR-U-COM-08']`). En la sensibilidad de cota máxima sobre `W-03B`, `CR-U-COM-08` registra `1.010,7` cruces medios (`cola_max = 1`, `espera = 0,0 s`) y eleva `CR-U-COM-07` de `716,7` a `1.727,3`, sin alterar los restantes cruces ni los tiempos de espera automáticos.

   | Subflota / escenario | Espera media (s) | Eventos `> 1.800 s` | Paro hambre medio (h) | Eventos hambre medios |
   | --- | ---: | ---: | ---: | ---: |
   | `TALLER_AL_HORIZ` · nominal CRN | 187,41 | 40,67 | 33,943 | 1.037,0 |
   | `TALLER_AL_HORIZ` · baja 24 h sin standby | 4.668,28 | — | 91,272 | 2.233,3 |
   | `TALLER_AL_HORIZ` · baja 24 h con standby | 180,62 | — | 34,178 | 991,3 |
   | `TALLER_FE_HORIZ` · nominal CRN | 75,12 | 0,0 | 37,625 | 950,0 |
   | `TALLER_FE_HORIZ` · baja 24 h sin standby | 422,22 | — | 48,542 | 1.518,7 |
   | `TALLER_FE_HORIZ` · baja 24 h con standby | 75,10 | 0,0 | 36,946 | 951,7 |
   | `ALM_5N_RETRACTIL` · nominal / baja 120 s | 32,16 / 32,12 | 0,0 / 0,0 | 4,436 / 4,439 | 86,3 / 87,3 |
   | `TERMICO_OP80` · nominal / baja | 9,20 / 9,20 | 1,33 / 1,33 | 3,377 / 3,377 | 42,7 / 42,7 |
   | `CUL01_CELDA` · nominal / baja | 51,22 / 50,17 | 0,0 / 0,0 | 0,000 / 0,000 | 0,0 / 0,0 |

   El acoplamiento tipo Lindley entre cola de despacho y capacidad de buffer muestra que la reserva física `N+1` absorbe las bajas de 24 h en `TALLER_AL_HORIZ` (`91,27 -> 34,18 h`), `TALLER_FE_HORIZ` (`48,54 -> 36,95 h`) y `ALM_5N` (`4,44 h`). Los valores nominales (`33,94 h` en Al y `37,63 h` en Fe sobre `240 h`) corresponden a microparos locales cuando una ráfaga de espera excede la holgura instantánea del buffer del puesto y miden la sensibilidad local del parque, mientras que las trayectorias continuas de planta completa corresponden a `P3`.
