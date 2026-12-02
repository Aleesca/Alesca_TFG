# Ficha de requisitos de parcela

Cribado documental para la planta de mecanizado de culatas, tapas y cigüeñales.
La [decisión de distribución interior](../docs/distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)
adopta **`U-45` comercial** y conserva **`I-45` comercial** como antecedente
comparado. Esta ficha define los [requisitos vigentes de parcela](#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial).
El encaje definitivo se comprueba sobre el contorno y las afecciones de cada finca.

## Implantación exterior

| Requisito | Distribución I | Distribución U |
| --- | --- | --- |
| Frentes de muelle | Recepción en Oeste y expedición en Este. Reservar y comprobar cada patio por separado. | Recepción y expedición en Oeste. Reservar una playa continua y comprobar ambos flujos en el frente común. |
| Fondo perpendicular libre | 32 m como umbral de cribado para semirremolque convencional en cada frente. | 32 m como umbral de cribado para semirremolque convencional en el frente común. |
| Espera interior | Una posición de cribado por flujo, fuera del barrido. | Dos posiciones de cribado en total, una por flujo, fuera del barrido compartido. |

Los 32 m son una recomendación de la [NTP 1076 del INSST](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/31-serie-ntp-numeros-1066-a-1101-ano-2016/ntp-1.076-muelles-de-carga-y-descarga-seguridad). La NTP contempla 30 m con al menos 2 m entre camiones y recomienda 3,7 m mínimos entre ejes de puertas. Se usan los 32 m para el cribado. La aceptación exige comprobar con trayectoria barrida el acceso desde la calle, la aproximación, el retroceso, el atraque y la salida hacia delante, con los vehículos en muelle y las posiciones de espera ocupadas. Ampliar el fondo si la trayectoria lo necesita. Para la espera del conjunto convencional de estudio de 16,49 m se parte de dos rectángulos de 20 × 4 m cada uno, con accesos comprobados aparte. El número definitivo depende de los picos de llegada, el tiempo de servicio, el número de puertas y la política de citas. Comprobar por separado los escenarios EMS (25,25 m) y dúo-tráiler (31,99 m) si forman parte de la operación prevista, incluidos espera, posible desacople y acceso autorizado desde la red exterior. Geometrías en el registro `data/emplazamiento/vehiculos-preliminares.json#/vehiculos_estudio` y [diagnóstico previo](../docs/definicion-emplazamiento.md#accesos-preliminares).

En el dibujo, los 50 m de contacto de `OP-OUT` con `ALM-PT` son interiores. `OP-OUT` tiene 12 m de contacto con fachada en cada alternativa. `OP-IN` tiene 42 m de fachada en I y 12 m en U, con 5 m entre los bloques de muelle de U. La hipótesis de puertas y alternancia de la configuración comercial figura en [operación y barrido del frente oeste](#operación-y-barrido-del-frente-oeste).

Ensayar también una playa de 35 m y cuatro posiciones de espera de 20 × 4 m (320 m², más accesos) como sensibilidad. Para detectar si habrá que girar o alargar los bloques, dibujar tres puertas con módulo provisional de 4 m y 2 m de margen en cada extremo. El esquema exige 16 m de fachada y rebasa los tramos actuales de 12 m. El número de puertas depende de la operación, y los 35 m requieren igualmente verificar el barrido completo y el enderezamiento antes del retroceso.

Dimensionar la cola de cada flujo por el máximo de vehículos admitidos que aún no han pasado a muelle en los periodos de punta. La espera se resuelve dentro de la finca, incluida la de control de entrada si se forma cola en la portería. Si se comparte un acceso, comprobar su capacidad y el cruce con el vehículo saliente. En I debe existir una conexión operativa con ambos patios y en U una maniobra de un flujo debe dejar disponible la circulación del otro o quedar sujeta a la regla de alternancia verificada.

Si un vehículo descarga retornables y carga producto en la misma visita, comprobar la conexión entre ambas playas con esa secuencia. En I, ensayar el enlace por el Norte para separar el tráfico pesado del acceso de personal al Sur. Dibujar también la recogida de residuos y el acceso a los apoyos del Norte. Incluir esas trayectorias si comparten el vial de enlace o una playa.

En el informe de barridos, registrar por separado la distancia entre la trasera del vehículo y la cara del muelle al acabar el retroceso, las salidas de la zona de vehículos pesados y los conflictos entre trayectorias. Conservar una holgura de seguridad respecto de obstáculos y de otros vehículos. Si se reproduce el diagnóstico previo, identificar su tolerancia de atraque de 0,10 m como parámetro del cálculo. La ocupación de la cola de espera se calcula a partir de llegadas y servicio. Los movimientos medios de bastidores corresponden a logística interna y a calendarios distintos. Para traducirlos a camiones hacen falta la carga útil por viaje y el perfil horario de llegadas y salidas.

Reservar acceso de turismos y un itinerario peatonal protegido hasta la entrada a `SUP-08`, separados del tráfico pesado y del servicio de catering. El cuerpo de recepción queda hacia el interior de la caja y el office toca el borde Sur. El [cálculo operativo de aparcamiento](../scripts/calcular_aparcamiento_operativo.py) (`data/distribucion-planta/resultados/aparcamiento-operativo-u45.json`) sustituye el cribado previo (`278`–`334` plazas) por la demanda calculada sobre la plantilla operativa por turno de `U-45` (`101` personas/turno = `78` directos + `23` indirectos, relevo completo `2 × 101 = 202` + `42` diurnos = `244` personas propias + `20` plazas dedicadas de visitas/servicios): con reparto modal periurbano industrial **`α = 0,85`** (DGT/IDAE, ~`85–90 %` coche privado con ligera ocupación compartida) resultan **`228` plazas operativas** (`ceil(244 × 0,85) + 20`), elevándose a **`264` plazas** en sensibilidad conservadora `α = 1,00` (y `240` / `278` sobre la envolvente de `108` de `SUP-08`, o `292` sobre `H-RES-01` a `α = 0,85`, cubierta por la banda de sensibilidad `334`). Se usa el máximo entre esta demanda operativa y la dotación urbanística local aplicable al emplazamiento definitivo. [Validación de `SUP-08`](../docs/distribucion-planta.md#validación-de-aforos-aparatos-y-relevo-de-sup-08) y [dimensionado de plantilla](../docs/dimensionado-plantilla.md).

Como criterio conservador de proyecto se adopta una plaza accesible cada `33` plazas o fracción. El CTE recoge ese cociente para uso comercial, pública concurrencia y aparcamiento de uso público. Para los demás usos prevé una plaza por cada `50` o fracción hasta `200` y una por cada `100` adicionales o fracción. La dotación definitiva se comprobará con el uso y la normativa aplicables al emplazamiento. [CTE DB-SUA 9, apartado 1.2.3](https://www.codigotecnico.org/pdf/Documentos/SUA/DBSUA.pdf#page=32).

La comprobación geométrica de la banda Sur de `U-45` (`193,0 × 44,0 m = 8.492,0 m²`) admite **`274` plazas** (`9` PMR y `265` estándar de `2,50 × 5,00 m`). Las `9` PMR se obtienen aplicando el criterio de proyecto a la capacidad total. Ocupan `27,30 m` de la fila próxima a `SUP-08`, con módulos de `5,00 × 2,20 m` y cinco zonas laterales de transferencia de `1,50 m` (cuatro compartidas y una individual). La sección reserva cuatro filas de `5,0 m`, dos calles bidireccionales de `6,5 m`, dos andenes protegidos de `2,0 m`, una acera de `2,5 m` hasta `SUP-08` y `4,5 m` para cabeceras y drenaje. El recuento descuenta dos pasos transversales protegidos de `2,5 m` en las tres filas restantes. Quedan `46` plazas de margen en operación y `10` a `α = 1,00`. Se conservan las cajas de cribado de `44.151,20 m²` en base y `46.652,80 m²` en sensibilidad.

Reservar un itinerario perimetral para bomberos y los espacios de intervención exigibles por fachada. Mantenerlos utilizables con los muelles y la espera ocupados. El retranqueo se mide por lindero con el planeamiento y las afecciones aplicables. Solo computar una banda de retranqueo para un uso exterior cuando ese uso esté permitido y su geometría y disponibilidad queden comprobadas. Dibujar las superficies exteriores como polígonos y medir su unión para contar una sola vez los usos compatibles.

El edificio supera 1.000 m² en planta. En el encaje ordinario, reservar 6 m de ancho libre en las fachadas de intervención, con altura libre igual a la del edificio, separación máxima de 15 m a fachada, recorrido máximo de 30 m hasta los accesos necesarios, pendiente de hasta el 10 % y resistencia al punzonamiento de 100 kN sobre 20 cm de diámetro. La fachada accesible cubre al menos el 15 % del perímetro: **`95,46 m` en la configuración interior de referencia `U-45` comercial** (`96,24 m` en el antecedente comparado `I-45` comercial; en el antecedente histórico sin compactar de `29.250 m²` eran `107,7 m` en `I` y `103,5 m` en `U`), con huecos y accesos según reglamento. En el vial de aproximación comprobar 5 m de ancho libre en recta, 4,5 m de gálibo y 20 kN/m² de capacidad portante. En curva comprobar radios interiores y exteriores de 5,3 y 12,5 m y 7,2 m de ancho libre. En fondos de saco de más de 20 m prever cambio de sentido. [RD 164/2025, anexo II, sección 4](https://www.boe.es/buscar/act.php?id=BOE-A-2025-7190#ai-2).

## Altura libre y ampliación

La altura libre se mide desde el pavimento terminado hasta el intradós más bajo de la estructura en cada zona de almacén. En la configuración vigente (**`5N / 5N` con pasillo de trabajo de `3,60 m`** en producto terminado `ALM-PT` y entrada `ALM-ENT`), se toma el suelo como primer nivel (`5` niveles en total en ambos almacenes) y una unidad cargada de `1,50 m` (cota de suministro de preformas adoptada también para producto terminado mientras no exista cota cerrada de embalaje). El paso vertical provisional de `1,80 m` suma `1,50 m` de unidad, `0,15 m` de larguero y `0,15 m` de holgura de colocación: el apoyo superior de `5N` queda a **`7,20 m`** y la coronación de la carga superior a `1,50 + (5 − 1) × 1,80 =` **`8,70 m`** en ambos almacenes.

| Zona / parámetro vigente en uso | Nivel o disposición | Cota de referencia | Altura libre bajo cercha (`+1,00 m` base / `+1,70 m` sens.) |
| --- | --- | --- | --- |
| Almacenes `ALM-PT` y `ALM-ENT` (`5.160,20 m²` tot.; pasillo `3,60 m`) | **`5N / 5N`** (`5` niveles en ambos) | Apoyo sup. `7,20 m`; carga sup. **`8,70 m`** | **`10,00 m`** *(base)* / **`10,50 m`** *(sensibilidad)* |
| Nave de proceso productivo (`U-45` comercial) | **Planta baja (`1` nivel productivo; `<= 2` niveles)** | Gálibo continuo de nave (`10,00–10,50 m`) | Misma envolvente cubierta (`PB` única en fabricación) |

Comprobar la cota efectiva bajo cada obstáculo (rociadores `RD 164/2025`, conductos, luminarias y otros servicios) con la carga elevada, la altura de mástil extendido, la capacidad residual real de la carretilla y las holguras de estantería (`UNE-EN 15620:2022`, `15512:2021+A1:2024`, `15635:2010`), sustituyendo las reservas geométricas de `1,00–1,70 m` por la sección coordinada de cubierta y las cotas de rasante del planeamiento.

La elevación de horquillas en `5N` debe cubrir el apoyo superior (`7,20 m`) más el sobrelevantamiento de depósito, superando a `600 mm` de centro de carga el conjunto de estudio de `1.000 kg` (`1.200 × 1.000 mm`). En el cribado vigente con pasillo de **`3,60 m`**, el comparador de carretilla retráctil (`BT Reflex RRE200H`, `h23 = 7.500 mm`, mástil extendido `h4 = 8.046 mm < 8.700 mm`, `1.880 kg` a `600 mm` con `1.100 mm` entre brazos) cubre geométricamente el apoyo de `7,20 m` y los volúmenes de reserva; en proyecto debe acreditarse la placa de capacidad residual con el bastidor real. Registro de partida `data/emplazamiento/almacenamiento-preliminar.json` y detalle de cribado de `5N` en [estanterías y manutención](../docs/inventario-equipos-comerciales.md#estanterías-y-manutención).

En la comprobación urbanística se incluirá aparte la sección del cuerpo auxiliar `SUP-08` (oficinas, vestuarios y comedor; `960,00 m²` PB + `720,00 m²` `P2` + `720,00 m²` `P3`), ya que su altura exterior se evalúa por separado respecto de la nave productiva en planta baja.

La planta expide las piezas a la fábrica del cliente y no reserva una interfaz de montaje. Para crecimiento se buscará suelo contiguo y edificable como preferencia entre parcelas que cumplen el programa actual. Se anotarán la superficie y las dimensiones efectivamente aprovechables y el margen urbanístico residual. Si una futura ampliación requiere desplazar un patio, vial de bomberos o aparcamiento, se exigirá un encaje por fases que reponga su función antes de ocuparlo.

## Admisión del emplazamiento

### Superficie y forma de cribado

La puerta geométrica de admisión es un **test bicapa sobre el GML oficial** de la parcela (o de la unión en agrupación), manteniendo fija la nave `U-45` comercial (`193,0 × 125,2 m`, `24.163,60 m²` PB / `25.603,60 m²` construidos):

1. **Capa 1 (Edificación):** inscribir la nave `193,0 × 125,2 m` dentro del polígono edificable tras descontar los retranqueos edificatorios reales de cada lindero según la ordenanza. Se admiten solo rotaciones rígidas sin reflexión, conservando los muelles (`OP-IN`/`OP-OUT`) al Oeste y el bloque social `SUP-08` en la esquina Sureste.
2. **Capa 2 (Usos exteriores):** en esa misma posición y orientación, inscribir la unión disjunta de playa común Oeste (`32 m` base / `35 m` sensibilidad), esperas (`2` / `4` plazas de `20 × 4 m`), vial perimetral PCI (`RD 164/2025`), aparcamiento operativo (`≥ 274` / `≥ 334` plazas) y pasos protegidos dentro de las superficies autorizadas por la ordenanza para cada uso. En admisión deben acreditarse los giros `RD 164/2025` (`7,2 m` libres y radios `5,3 / 12,5 m`), la fachada accesible (`≥ 95,46 m`, evaluando por superar `10.000 m²` si hacen falta accesos o tramos adicionales) con los apartaderos ocupados, y la segregación peatonal hacia `SUP-08` respecto a tráfico pesado y catering (`NTP 1076`, `NTP 1178`).

Como plantillas suficientes de cribado del test bicapa se adoptan tres implantaciones exteriores admisibles (la configuración base actúa como puerta de entrada; la sensibilidad se registra y no excluye):

| Plantilla exterior | Base (`32 m`, `≥ 274` plazas) | Sensibilidad (`35 m`, `≥ 334` plazas) | Desglose desde fachadas (O / E / S / N) |
| --- | --- | --- | --- |
| **Tipo A · Sur** | `241,0 × 183,2 m` (`44.151,20 m²`) | `244,0 × 191,2 m` (`46.652,80 m²`) | O `42/45` · E `6,0` · S `6,0+2,0+44,0/52,0` (`4/5` filas, `274/334` plazas) · N `6,0` |
| **Tipo B · Este (longitudinal)** | `313,0 × 149,2 m` (`46.699,60 m²`) | `321,0 × 149,2 m` (`47.893,20 m²`) | O `42/45` · E `6,0+72,0=78,0` / `6,0+77,0=83,0` (`7/8` filas, `295/337` plazas, `9/11` PMR) · S `12,0` · N `12,0` |
| **Tipo C · En L (Sureste)** | `285,0 × 170,7 m` (`48.649,50 m²`) | `299,5 × 170,7 m` (`51.124,65 m²`) | O `42/45` · E `50,0/61,5` (`4/5` filas) · S `33,5` (`2` filas) · N `12,0` (`306/348` plazas, `10/11` PMR) |

En la sección de `n` filas de aparcamiento se aplica la misma fórmula que en la banda Sur (`5,0n + 6,5·⌈n/2⌉ + 4,0 + 2,5 + 4,5`, con la acera de `2,5 m` incluida en el módulo) más `6,0 m` de vial de intervención entre la fachada y las plazas. En el test poligonal real, en recta Norte sin parada ni curva la banda puede estrecharse localmente a `6,0 m` libres con apartadero local de servicio (`+3,5 m` y acuerdos); el frente Sureste (catering en `y = 0` y giro) no baja de `12,0 m`.

Las franjas se cuentan una sola vez. Si el retranqueo admite el uso previsto,
se toma el mayor de su anchura y la de la franja funcional. Si lo excluye,
se añade la anchura inutilizable en el lindero afectado. La superficie
necesaria es la unión de los usos exteriores y la huella, con sus márgenes y
el suelo inutilizable. Si se reserva una banda de parada de servicio al Norte,
se comprueban los barridos de recogida de residuos y el vial libre con la
parada ocupada.

### Ocupación, edificabilidad y altura

Se aplica la superficie computable `S_computable` que defina la ordenanza de cada finca o agrupación (no por defecto la catastral). Los techos urbanísticos se evalúan siempre para cada alternativa:
- **Ocupación:** `o ≥ 24.163,60 / S_computable` (añadiendo los elementos exteriores que computen ocupación según ordenanza), sin sustituir a la Capa 1 del test bicapa. Los valores `54,73 %` y `0,5799 m²/m²` de la tabla siguiente corresponden únicamente al caso particular `S = 44.151,20 m²` y no son mínimos universales.
- **Edificabilidad:** `e ≥ 25.603,60 / S_computable` (`PB + P2 + P3` de `SUP-08`, más marquesinas, garitas o entreplantas computables), aplicando las exenciones que la ordenanza establezca para nave industrial.
- **Altura y plantas:** como **filtro preliminar de cribado**, una ordenanza con cornisa `≥ 12 m` y `3` plantas permitidas en la zona de `SUP-08` (o nave en 1 planta y anexo de oficinas en 3 plantas) pasa el filtro sin sección previa; el `cumple` definitivo en `A-02` sigue condicionado a la sección coordinada que acredite `10,00 m` libres bajo cercha (`10,50 m` en sensibilidad) y el encaje del bloque social. Una cornisa `< 12 m` que pueda alojar `10,00 m` libres y `3` plantas queda `inconcluso` hasta disponer de sección; `2` plantas o una cornisa incompatible con `10,00 m` libres es `incumple`.

### Cribado con almacenamiento en altura

El [gálibo y el almacén vigentes](#altura-libre-y-ampliación) corresponden
al esquema comercial de cinco niveles en ambos almacenes. Se comprueba
el pasillo con la unidad cargada, las maniobras, las protecciones, los
cruces y el régimen de circulación.
[Retráctiles y estanterías](../docs/inventario-equipos-comerciales.md#estanterías-y-manutención).

El esquema sin compactar y sus variantes intermedias se conservan como
[antecedente de la evaluación](../docs/distribucion-planta.md#consecuencias-sobre-emplazamiento-sensibilidad-en-altura-y-transporte-aéreo)
y en `encaje-espacial-iu.json#/envolvente_y_emplazamiento`.

### Requisitos de parcela impuestos por la referencia interior U-45 comercial

La selección de **`U-45` comercial** como configuración interior de referencia ([decisión `I` vs `U`](../docs/distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)) impone al emplazamiento las siguientes condiciones mínimas de admisión geométrica y logística. `I-45` comercial permanece como antecedente comparado. La selección definitiva de finca sigue abierta. Tanto `U-45-COM` como `I-45-COM` cuentan con encaje interior y contraste dinámico de manutención simétrico en `encaje-comercial.json` y `contraste-manutencion-comercial-iu.json`.

| Parámetro de parcela impuesto | Requisito para `U-45` comercial (referencia) | Antecedente `I-45` comercial |
| --- | --- | --- |
| Caja edificada e impermeabilizada de nave | **`193,0 × 125,2 m`** (`24.163,60 m²` PB / `25.603,60 m²` construidos con `SUP-08` `P2+P3`; `+389,08 m²` PB respecto de la I) | `204,6 × 116,2 m` (`23.774,52 m²` PB / `25.214,52 m²` construidos; relación `1,761:1`) |
| Plantillas exteriores de cribado (test bicapa sobre GML; base `32 m` / sens. `35 m`) | **Tipo A (Sur):** `241,0 × 183,2 m = 44.151,20 m²` (`244,0 × 191,2 m = 46.652,80 m²` sens.) · **Tipo B (Este):** `313,0 × 149,2 m = 46.699,60 m²` (`321,0 × 149,2 m = 47.893,20 m²` sens.) · **Tipo C (En L):** `285,0 × 170,7 m = 48.649,50 m²` (`299,5 × 170,7 m = 51.124,65 m²` sens.) | `288,6 × 171,2 m = 49.408,32 m²` (`294,6 × 179,2 m = 52.792,32 m²` sens.) |
| Techos urbanísticos mínimos | Evaluados sobre la `S_computable` de cada finca: `o ≥ 24.163,60 / S_computable`, `e ≥ 25.603,60 / S_computable` (`≥ 24.163,60 m²` PB y `≥ 25.603,60 m²` constr.). *(Sobre Tipo A base `44.151,20 m²`: `54,73 %` y `0,5799 m²/m²`)* | Base: `o >= 48,12 %`, `e >= 0,5103 m²/m²`; sens.: `o >= 45,03 %`, `e >= 0,4776 m²/m²` (`>= 23.774,52 m²` PB y `>= 25.214,52 m²` constr.) |
| Altura libre bajo cercha en nave (`5N/5N · 3,60 m`) | **`10,00–10,50 m`** libres en almacenes (más sección independiente de `SUP-08` de 3 plantas y cubierta) | Idéntica (`10,00–10,50 m` + sección independiente `SUP-08`) |
| Frentes de muelles y patios pesados | Playa Oeste común de `32 m` de fondo, con `12,0 m` de fachada por flujo y `5,0 m` entre frentes. Una puerta por flujo, maniobra alternada y dos esperas fuera del barrido de estudio | Doble patio independiente de `32 m` (sens. `35 m`): recepción Oeste (`42,0 m` fachada) y expedición Este (`12,0 m` fachada), más enlace pesado por el Norte |
| Sensibilidad de puertas (`3 × 4 m` + `2 m` por extremo = `16 m`) | Ambos frentes limitados a `12,0 m`. Los `16 m` son sensibilidad, no un resultado de la playa común | Cumplida en recepción (`42,0 m`); en expedición (`12,0 m` al Este) exigiría girar o alargar `OP-OUT` si hacen falta `>= 3` puertas simultáneas |
| Accesibilidad PCI perimetral (`RD 164/2025`, anexo II, sec. 4) | Ancho `6,0 m` en intervención (`5,0 m` recta / `7,2 m` curva en aproximación) y **`>= 95,46 m`** de fachada accesible (`15 %` de `636,4 m`) | `>= 96,24 m` de fachada accesible (`15 %` de `641,6 m`) |
| Acceso social y aparcamiento operativo | Acceso peatonal protegido desde el Sur a la entrada de `SUP-08`, separado del tráfico pesado y de catering. Demanda de **`228` plazas** (`264` a `α = 1,00`) y capacidad calculada de **`274` plazas, incluidas `9` PMR**, en la banda Sur de `193,0 × 44,0 m` (`8.492 m²`). Se conservan las cajas de `44.151,20` y `46.652,80 m²` y el retrete con lavabo en el extremo de nave opuesto a `SUP-08`. | Mismo esquema social Sur sobre su propia caja |
| Candidaturas activas cargadas | **Ninguna activa**: las parcelas previas (`PLATEA LI-1.7` y `PLAZA ALI-30`) fueron retiradas por falta de cabida para el programa exterior completo de `U-45` comercial. | — |

Los rectángulos orientan la búsqueda. La admisión de cada parcela exige
comprobar el contorno útil edificable, los techos urbanísticos sobre su
superficie computable, los retranqueos, las alturas y los barridos completos.
Sigue abierta la comprobación del resguardo interior de `6,00 m` entre
`OP-70` y `OP-90`.

### Operación y barrido del frente oeste

Se conserva **`241,0 × 183,2 m = 44.151,20 m²` como plantilla Tipo A (Sur)
condicionada**, junto con las plantillas **Tipo B (Este)** y **Tipo C (En L)**
del test bicapa. La sección oeste mantiene `32 m` de playa, `4 m` de
espera y `6 m` libres de vial PCI. Al este se reservan `6 m`. Al norte
se reservan `6 m` y al sur `6 + 2 + 44 m` para vial, paso protegido y
aparcamiento. Las dos plazas de `20 × 4 m` se cuentan dentro de la banda
de espera. Si se necesita una bolsa interior, ampliar alguna banda o
reservar suelo exterior adicional para servicios, comprobar su encaje y
recalcular la caja cuando cambie el perímetro necesario.

En el [ensayo cinemático](../scripts/comprobar_maniobras_u45.py), el
articulado convencional mide **`16,49 × 2,55 m`**. Con origen en la
esquina sudoeste de la nave, las puertas se ensayan en `x = 0` y
`y = 65,4 m` (`OUT`) y `82,4 m` (`IN`). Las plazas de estudio están
en `x = −36…−32 m`, `y = 8…28 m` y `97…117 m`. Las salidas hacia
delante giran al sur en `OUT` y al norte en `IN`. Cada giro de 90° a
radio del eje tractor de `15 m`, seguido de `20 m` en recta, alcanza
`28,588 m` de fondo máximo con paso de muestreo de `0,10 m`.
Quedan `3,412 m` hasta el borde de la playa.
Las separaciones geométricas mínimas son `14,167 m` al otro vehículo
atracado y `4,1935 m` a los vehículos en espera. Entre los dos barridos
locales quedan al menos `13,884 m` en el eje longitudinal de fachada.
La inversión de cada trayectoria reproduce el retroceso y el atraque
desde una pose de partida con `2,091°` de articulación.

Para cribar se aplica una maniobra cada vez, con servicio concurrente de
los dos vehículos atracados. La [jornada punta](../docs/distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com)
cabe con ese régimen y citas reguladas. Incluir en la misma regla cualquier
vehículo de servicio que comparta la playa. Si coinciden demoras y servicios
prolongados, hay que retener o reprogramar camiones antes de su salida.
Para admitir una finca, cerrar la trayectoria desde calle y portería
hasta espera y puerta, y comprobar la salida por delante, la articulación
inicial alcanzable, los límites del vehículo, las holguras de seguridad
y el vial PCI libre con esperas ocupadas. Enlazar ambos extremos de la
playa con el acceso o recalcular las trayectorias para la embocadura de
la finca. La simultaneidad completa queda sin demostrar.

`TRUNK-DIV-W` queda reservado para servicio interior. La operación
ensayada de articulados discurre por la playa y no usa sus `42,4 m` de
fondo de saco ni sus `5 m` de ancho. Al excluir del grafo de manutención
los primeros `36 m` desde la fachada, se conservan los `52` pares
origen-destino y quedan `6 m` de contacto con `OP-IN`. Solo se acortan
`L-01` y `L-03A` (18 m de eje en cada uno). Esta variante permite
ensayar el servicio desde el extremo interior, con la entrada directa de
`OP-IN` a `ALM-ENT`. La bolsa de referencia de
`19,5 × 16 m` de la I aporta `11 m` más de ancho; ensayada junto a
fachada en la U solapa `214,5 m²` con `OP-IN`. Comprobar el giro del
equipo de manutención en el tramo útil, su retorno y la segregación de
pasos antes de cerrar el fondo de saco al tránsito. Si el servicio exige
una bolsa, determinar su posición y revisar el encaje interior y exterior.

### Uso, acceso y agrupación

- Confirmar con planeamiento y documentación municipal la admisión del mecanizado como **uso industrial principal**, incluidos el tratamiento térmico local, lavado y almacenamiento asociados, y comprobar el régimen ambiental aplicable. Una calificación logística requiere comprobar si admite esa actividad como principal.
- Verificar el itinerario de los articulados desde la red principal hasta el portón y el permiso o compatibilidad del acceso, incluidos restricciones de masa y gálibo, radios, pendientes, cruces y posibilidad de espera dentro de la finca. Si se prevé usar EMS o dúo-tráiler, comprobar el itinerario habilitado, la excepción aplicable al enlace con el destino y las restricciones del último tramo. [DGT, condiciones de circulación de conjuntos euromodulares](https://www.dgt.es/nuestros-servicios/autorizaciones-obras-y-usos-excepcionales-de-la-via/autorizaciones-especiales-de-circulacion/autorizaciones-para-conjuntos-euromodulares-megacamiones/index.html) y [resolución de itinerarios](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-21711).
- **Agrupación de `2–3` parcelas contiguas (8 controles obligatorios, todos en `cumple`):** se prioriza la finca individual de RC única, pero una agrupación de `2–3` parcelas contiguas entra en igualdad de condiciones (una sola fila, un encaje y una nota; sin prima ni penalización AHP) únicamente si cumple simultáneamente: (1) `2–3` RC con GML INSPIRE (`4+` fuera); (2) oferta conjunta vigente (`≥ 2023`, sin IVA ni obra; desembolso = suma exacta, sin imputar precios faltantes); (3) lindero común de longitud `> 0 m` en GML sin vial, cauce ni finca de tercero y con continuidad de rasante; (4) misma ordenanza que permita implantación unitaria —si la ordenanza no anula expresamente el retranqueo interior o guarda silencio, las bandas interiores se descuentan en la Capa 1—; (5) sin servidumbres ni redes en el lindero interior que crucen nave, playa, aparcamiento o vial PCI; (6) salidas de tráfico pesado y de personal a vial público sin pisar suelo ajeno al grupo; (7) `S_bruta` igual a la suma catastral y capas de superficie medidas una sola vez sobre la unión; y (8) indivisibilidad de candidatura (si cae un lote, cae el grupo).

### Suministros y servicios

El [inventario comercial](../docs/inventario-equipos-comerciales.md#acometidas-y-corrientes-residuales)
identifica necesidades que pueden exigir reserva de espacio. Localizar un punto de
conexión eléctrica y prever transformación si la red lo requiere, con
`288 kW` de calefacción nominal de los tres hornos como carga parcial.
Reservar, donde proceda, almacenamiento y bombeo de agua PCI. Prever
recogida separada y posible pretratamiento del efluente de lavado, según
las condiciones de vertido. Mantener separación y acceso de retirada para
viruta de aluminio, de acero y lodo CBN junto a `SUP-05-06`. Verificar
en planta dónde caben las instalaciones y maniobras exigidas antes de
imputar una superficie adicional al rectángulo.

| Condición de admisión | Evidencia solicitada para la parcela |
| --- | --- |
| Electricidad de proceso y auxiliares | Registrar el punto de conexión y, si están documentados para la finca, la capacidad asignable, el plazo y la necesidad de reservar espacio para transformación. |
| Agua para personal y proceso | Identificar la red de agua potable y la opción de suministro para lavado y otros usos de proceso. Registrar caudal, presión y calidad donde consten. |
| Agua para protección contra incendios | Identificar la red o posibilidad de reserva propia. Registrar el caudal, la presión y la autonomía acreditados para la finca, si constan. |
| Saneamiento y gestión de efluentes | Identificar destino y conexiones de sanitarias, pluviales e industriales. Registrar las condiciones documentadas por el titular de la red o la autoridad de vertido, incluidos los límites de descarga y la exigencia de pretratamiento cuando consten. [Texto refundido de la Ley de Aguas, arts. 100 y 101](https://www.boe.es/buscar/act.php?id=BOE-A-2001-14276). |
| Retirada de residuos industriales | Acreditar una vía de retirada mediante gestores habilitados y el acceso de sus vehículos. Prever almacenamiento y recogida por corrientes, con separación de viruta de aluminio, viruta férrea y lodos de rectificado CBN. |
| Servicios ligados a los equipos y a la operación | Registrar la cobertura de telecomunicaciones. Identificar gas u otro suministro energético específico si lo exige el equipo, así como la necesidad de aire comprimido u otros auxiliares interiores. |

El TFG identifica los servicios del proceso y contrasta la infraestructura
documentada de cada finca. El cálculo de cargas y simultaneidades, la potencia
total de conexión y el dimensionado de acometidas, redes y demás instalaciones
corresponden al proyecto de ingeniería paralelo.

Registrar cada requisito como `cumple`, `inconcluso` o `incumple`, con evidencia
y lote. Para dar un servicio por confirmado, identificar el punto de conexión
o la solución autónoma documentada y sus condiciones. Una incompatibilidad
demostrada excluye la opción. Si falta evidencia de la capacidad de la finca,
incluido el caso en que solo se acredita la red del parque, la comprobación
queda inconclusa según
[SPEC-001](SPEC-001-evaluacion-emplazamientos-ahp.md). [Servicios y redes publicados](../docs/definicion-emplazamiento.md#servicios-y-redes-publicadas).
