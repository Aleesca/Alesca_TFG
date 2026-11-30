# Ficha de requisitos de parcela

Cribado documental para la planta de mecanizado de culatas, tapas y cigüeñales.
La **configuración interior de referencia** es **`U-45` comercial (`193,0 × 125,2 m`, `24.163,60 m²` PB / `25.603,60 m²` construidos)** con parque validado `VDI 3423` / DES (`116` puestos base + `OP-95` + reserva interior `OP-20-RES` y bandas de flexibilidad, manteniendo la caja exterior), almacenes `5N/5N` a `3,60 m` bajo `10,0–10,5 m` libres y frente logístico único al oeste. **`I-45` comercial (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²` construidos)** queda como antecedente comparado y sus registros no se retiran ([decisión `I` vs `U`](../docs/distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)). Las secciones históricas siguientes conservan también el antecedente sin compactar (`29.250 m²` / `30.690 m²`); el encaje definitivo se debe comprobar sobre el contorno y las afecciones de cada finca. Tanto `U-45-COM` como `I-45-COM` ya están redibujadas y contrastadas de forma simétrica sobre las mismas hipótesis (`encaje-comercial.json` y `contraste-manutencion-comercial-iu.json`).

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

Para iniciar la búsqueda se adopta un rectángulo de referencia por alternativa. El ancho se mide de Oeste a Este y el fondo de Sur a Norte. Se pueden girar las cajas manteniendo la relación entre nave, muelles y acceso. Cada patio se reserva en toda la longitud de su lado en este dibujo simplificado para disponer de margen lateral al trazar las maniobras cerca de las esquinas.

| Componente del dibujo | I | U |
| --- | --- | --- |
| Nave | 234 × 125 m | 195 × 150 m |
| Bandas Oeste y Este | `32 + 4 + 6 m` a cada lado | `32 + 4 + 6 m` al Oeste y `6 m` al Este |
| Bandas Norte y Sur | 6 m al Norte y `6 + 2 + 43 m` al Sur | 6 m al Norte y `6 + 2 + 43 m` al Sur |
| Rectángulo de referencia | **318 × 182 m (57.876 m²)** | **243 × 207 m (50.301 m²)** |
| Reserva de aparcamiento al Sur, dentro de esa caja | 234 × 43 m (10.062 m²) | 195 × 43 m (8.385 m²) |

En cada lado de muelles, los 32 m se miden desde la fachada, con 4 m de banda exterior para ubicar espera en línea y otros 6 m libres para circulación perimetral. En los lados de muelle el vial perimetral queda al exterior del patio. Situar la fachada accesible de intervención en las franjas Norte o Sur junto a la nave, a distancia reglamentaria, y enlazarla con la aproximación. La banda Sur asigna 2 m al itinerario peatonal protegido, fuera de la franja de intervención y del aparcamiento. Comprobar los ensanches de curvas, accesos, portería, paso peatonal y la llegada a las plazas de espera sin pérdida de paso de bomberos. Si se reserva una banda de parada de servicio de 4 m al Norte, añadirla donde sea necesaria y comprobar los barridos de recogida de residuos y el vial libre con esa parada ocupada.

Las franjas se cuentan una sola vez. En cada lindero, si el retranqueo admite el uso previsto, tomar el mayor de su anchura y la de la franja funcional. Si el retranqueo excluye ese uso, sumar la anchura inutilizable donde afecte al encaje. Los rectángulos dan una referencia para buscar. Se puede admitir un contorno más ajustado cuando se dibuje la nave y se verifiquen todos los exteriores, retranqueos y accesos simultáneamente. Incluso antes de sumar patios y viales, la base de estudio exige `29.250 + 8.340 + 160 = 37.750 m²` para huella, aparcamiento y dos posiciones de espera, tres usos con polígonos independientes en este esquema. La cuantía final es el área de la unión de todos los usos necesarios, con sus márgenes y suelo inutilizable.

Si se ensayan 35 m ante cada frente y 334 plazas de turismos, la banda Sur de I conserva superficie suficiente para esa dotación bruta. En U se necesitan al menos `10.020 / 195 = 51,39 m` de aparcamiento. Con 52 m de aparcamiento, 2 m de paso peatonal y los mismos viales y bandas de espera, los rectángulos de sensibilidad son **324 × 182 m (58.968 m²)** en I y **246 × 216 m (53.136 m²)** en U. Las cuatro posiciones de espera de la sensibilidad deben poder dibujarse en sus bandas laterales y funcionar sin bloquear la circulación.

### Ocupación, edificabilidad y altura

Aplicar a la parcela la superficie computable que defina su ordenanza. Para la **referencia interior `U-45` comercial** (`193,0 × 125,2 m`), el techo de ocupación debe admitir **`24.163,60 m²` en planta baja** y el de edificabilidad **`25.603,60 m²` construidos** con las plantas elevadas de `SUP-08` (en el antecedente comparado `I-45` comercial, `23.774,52` y `25.214,52 m²`), cuyas exigencias completas figuran en [los requisitos impuestos por `U-45` comercial](#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial). Si la ordenanza expresa los techos como coeficientes sobre una misma superficie computable `A`, pedir `ocupación máxima >= 24.163,60 / A` y `edificabilidad máxima >= 25.603,60 / A` (`>= 54,73 %` y `>= 0,5799 m²/m²` sobre la caja orientativa base de `44.151,20 m²`, y `>= 51,79 %` y `>= 0,5488 m²/m²` sobre la de sensibilidad de `46.652,80 m²`). Añadir los elementos exteriores computables cuando los haya, como una garita o marquesina, y verificar por separado los límites absolutos, la altura, el número de plantas y el encaje de la huella dentro del polígono edificable de cada finca.

Como **antecedente histórico sin compactar** (`3N/2N` a `4,2 m`), los encajes previos exigían **29.250 m² en planta baja** y **30.690 m² construidos** (coeficientes sobre sus cajas previas de **50,54 % y 0,5303 m²/m² en `I`**, y **58,15 % y 0,6101 m²/m² en `U`**, o **68.200 m² computables** con `o = 0,45` y `e = 0,45 m²/m²`). Todo aumento de altura o compacidad de almacenaje requiere confirmar gálibo, estructura, carretillas y protección contra incendios.

### Cribado con almacenamiento en altura

Tras descartar por ocupación la configuración preliminar previa (`3N/2N` a `4,2 m`, `29.250,00 m²` PB / `30.690,00 m²` construidos; los escalones intermedios `4N/2N → 5N/3N` quedan archivados en `encaje-espacial-iu.json#/envolvente_y_emplazamiento` y [sensibilidad histórica](../docs/distribucion-planta.md#consecuencias-sobre-emplazamiento-sensibilidad-en-altura-y-transporte-aéreo)), la única configuración vigente de almacenamiento adopta **`5N/5N` con pasillo retráctil de `3,60 m`** (`ALM-PT 5N`: `3.956,04 m²`; `ALM-ENT 5N`: `1.204,16 m²`; ahorro neto de `−4.862,98 m²` frente a `3N/2N`). Para aplicar `3,60 m` se requiere comprobar el pasillo con la unidad cargada, maniobras, protecciones, cruces y régimen de circulación ([retráctiles y estanterías](../docs/inventario-equipos-comerciales.md#estanterías-y-manutención)).

El redibujo comercial compactado en paridad de `I-45` y `U-45` sobre el parque común validado `VDI 3423` / DES (`116` puestos base + `OP-95` + reserva interior `OP-20-RES` y `422,53 m²` netos / `~536 m²` de reservas interiores de flexibilidad), almacenes `5N/5N` con pasillo de `3,60 m` (`10,0–10,5 m` bajo cercha), `WIP-CIG-1` de `4` plazas (`48` piezas) y `WIP-CIG-2B` de `3` cestas (`108` piezas) conserva las cajas exteriores de **`204,6 × 116,2 m` (`23.774,52 m²` PB / `25.214,52 m²` construidos)** en `I-45` comercial y **`193,0 × 125,2 m` (`24.163,60 m²` PB / `25.603,60 m²` construidos)** en `U-45` comercial. Con estas envolventes ambas cumplen el techo de ocupación PB de `PLATEA LI-1.7` (`+865,73 m²` en `I` y `+476,65 m²` en `U`) y `PLAZA ALI-30` (`+1.555,23 m²` en `I` y `+1.166,15 m²` en `U`), así como su edificabilidad total, pero siguen sin admitir los exteriores en ninguna de las dos fincas: la suma parcial `PB + 8.340 m² + 160 m²` (`32.274,52 m²` en `I` y `32.663,60 m²` en `U`) deja solo `2.925,84 m²` (`PLATEA`) y `1.498,48 m²` (`PLAZA`) para `I` (`2.536,76` y `1.109,40 m²` para `U`) antes de patios `32 m`, vial PCI y retranqueos. Sus rectángulos exteriores de cribado aplican la regla de banda Sur `P_S = ceil(A_aparcamiento / L_nave)` (`41 m` base y `49 m` sensibilidad en `I`; `44 m` y `52 m` en `U`) y resultan en **`288,6 × 171,2 m` (`49.408,32 m²`; `o >= 48,12 %`, `e >= 0,5103`)** en `I-45` comercial (`52.792,32 m²` con `35 m` / `334` plazas; fachada accesible `15 %` = `96,24 m`; conservar fija la banda histórica de `43 m` daría `288,6 × 173,2 m = 49.985,52 m²`, todavía por debajo de `50.000 m²`) y **`241,0 × 183,2 m` (`44.151,20 m²`; `o >= 54,73 %`, `e >= 0,5799`)** en `U-45` comercial (`46.652,80 m²` en sensibilidad; fachada accesible `15 %` = `95,46 m`). En `I`, `OP-IN` cuenta con `42,0 m` en fachada Oeste y `OP-OUT` con `12,0 m` en Este; en `U`, ambos tramos quedan en `12,0 m` al Oeste y el ensayo de `3` puertas a `16 m` exigiría girar o alargar los bloques. El registro y los planos a escala residen en `data/distribucion-planta/resultados/encaje-comercial.json` y [encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html), y el contraste dinámico simétrico de manutención figura en `data/fabricacion/resultados/contraste-manutencion-comercial-iu.json`.

### Requisitos de parcela impuestos por la referencia interior U-45 comercial

La selección de **`U-45` comercial** como configuración interior de referencia ([decisión `I` vs `U`](../docs/distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)) impone al emplazamiento las siguientes condiciones mínimas de admisión geométrica y logística. `I-45` comercial permanece como antecedente comparado. La selección definitiva de finca sigue abierta. Tanto `U-45-COM` como `I-45-COM` cuentan con encaje interior y contraste dinámico de manutención simétrico en `encaje-comercial.json` y `contraste-manutencion-comercial-iu.json`.

| Parámetro de parcela impuesto | Requisito para `U-45` comercial (referencia) | Antecedente `I-45` comercial |
| --- | --- | --- |
| Caja edificada e impermeabilizada de nave | **`193,0 × 125,2 m`** (`24.163,60 m²` PB / `25.603,60 m²` construidos con `SUP-08` `P2+P3`; `+389,08 m²` PB respecto de la I) | `204,6 × 116,2 m` (`23.774,52 m²` PB / `25.214,52 m²` construidos; relación `1,761:1`) |
| Rectángulo exterior de cribado (base `32 m` / `8.340 m²` aparcamiento, `P_S = ceil(A/L)`) | **`241,0 × 183,2 m = 44.151,20 m²`** (`P_S = 44 m`; `-5.257,12 m²` respecto de la caja I) | **`288,6 × 171,2 m = 49.408,32 m²`** (`P_S = 41 m`; `49.985,52 m²` con banda fija `43 m`) |
| Sensibilidad exterior (`35 m` patio / `334` plazas = `10.020 m²`) | **`244,0 × 191,2 m = 46.652,80 m²`** (`P_S = 52 m`) | `294,6 × 179,2 m = 52.792,32 m²` (`P_S = 49 m`) |
| Techos urbanísticos mínimos sobre caja de cribado base (y sensibilidad) | Base: `o >= 54,73 %`, `e >= 0,5799 m²/m²`; sens.: `o >= 51,79 %`, `e >= 0,5488 m²/m²` (`>= 24.163,60 m²` PB y `>= 25.603,60 m²` constr.) | Base: `o >= 48,12 %`, `e >= 0,5103 m²/m²`; sens.: `o >= 45,03 %`, `e >= 0,4776 m²/m²` (`>= 23.774,52 m²` PB y `>= 25.214,52 m²` constr.) |
| Altura libre bajo cercha en nave (`5N/5N · 3,60 m`) | **`10,00–10,50 m`** libres en almacenes (más sección independiente de `SUP-08` de 3 plantas y cubierta) | Idéntica (`10,00–10,50 m` + sección independiente `SUP-08`) |
| Frentes de muelles y patios pesados | Playa Oeste común de `32 m` de fondo, con `12,0 m` de fachada por flujo y `5,0 m` entre frentes. Una puerta por flujo, maniobra alternada y dos esperas fuera del barrido de estudio | Doble patio independiente de `32 m` (sens. `35 m`): recepción Oeste (`42,0 m` fachada) y expedición Este (`12,0 m` fachada), más enlace pesado por el Norte |
| Sensibilidad de puertas (`3 × 4 m` + `2 m` por extremo = `16 m`) | Ambos frentes limitados a `12,0 m`. Los `16 m` son sensibilidad, no un resultado de la playa común | Cumplida en recepción (`42,0 m`); en expedición (`12,0 m` al Este) exigiría girar o alargar `OP-OUT` si hacen falta `>= 3` puertas simultáneas |
| Accesibilidad PCI perimetral (`RD 164/2025`, anexo II, sec. 4) | Ancho `6,0 m` en intervención (`5,0 m` recta / `7,2 m` curva en aproximación) y **`>= 95,46 m`** de fachada accesible (`15 %` de `636,4 m`) | `>= 96,24 m` de fachada accesible (`15 %` de `641,6 m`) |
| Acceso social y aparcamiento operativo | Acceso peatonal protegido desde el Sur a la entrada de `SUP-08`, separado del tráfico pesado y de catering. Demanda de **`228` plazas** (`264` a `α = 1,00`) y capacidad calculada de **`274` plazas, incluidas `9` PMR**, en la banda Sur de `193,0 × 44,0 m` (`8.492 m²`). Se conservan las cajas de `44.151,20` y `46.652,80 m²` y el retrete con lavabo en el extremo de nave opuesto a `SUP-08`. | Mismo esquema social Sur sobre su propia caja |
| Cabida en `PLATEA LI-1.7` (`35.200,36 m²`) y `PLAZA ALI-30` (`33.773,00 m²`) | **No aptas con exteriores completos** (cumplen PB `+476,65` / `+1.166,15 m²` y edificabilidad, pero dejan `2.536,76` y `1.109,40 m²` antes de patios, PCI y retranqueos) | Tampoco admiten exteriores (`2.925,84` y `1.498,48 m²` residuales; margen PB `+865,73` / `+1.555,23 m²`) |

Los rectángulos orientan la búsqueda. La admisión de cada parcela exige
comprobar el contorno útil edificable, los techos urbanísticos sobre su
superficie computable, los retranqueos, las alturas y los barridos completos.
Sigue abierta la comprobación del resguardo interior de `6,00 m` entre
`OP-70` y `OP-90`.

### Operación y barrido del frente oeste

Se conserva **`241,0 × 183,2 m = 44.151,20 m²` como caja de cribado
condicionada**. La sección oeste mantiene `32 m` de playa, `4 m` de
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
- Si se necesitan varias fincas, identificar los lotes con documentación catastral y registral, acreditar disponibilidad y continuidad física, y comprobar que el régimen permite agruparlos o implantarlos conjuntamente. Pedir el cálculo urbanístico sobre la configuración que pueda formalizarse. Comprobar que la rasante permite una implantación continua y qué servidumbres, alineaciones y retranqueos interiores mantienen efecto. Verificar los servicios sobre el conjunto y el punto real de conexión.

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
