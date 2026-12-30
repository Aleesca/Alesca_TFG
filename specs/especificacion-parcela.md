# Ficha de requisitos de parcela

Cribado documental para la planta de mecanizado de culatas, tapas y cigüeñales.
La [decisión de distribución interior](../docs/distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)
adopta **`U-45` comercial** y conserva **`I-45` comercial** como antecedente
comparado. Esta ficha define los [requisitos de parcela](#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial).
El encaje definitivo se comprueba sobre el contorno y las afecciones de cada finca.

## Implantación exterior

| Requisito | Distribución I | Distribución U |
| --- | --- | --- |
| Frentes de muelle | Recepción en Oeste y expedición en Este. Reservar y comprobar cada patio por separado. | Recepción y expedición en Oeste, con dos puertas por flujo. Reservar una playa continua y comprobar ambos flujos en el frente común. |
| Fondo perpendicular libre | 32 m como umbral de cribado para semirremolque convencional en cada frente. | 32 m como umbral de cribado para semirremolque convencional en el frente común. |
| Espera interior | Una posición de cribado por flujo, fuera del barrido. | Dos posiciones en la base de cribado y cuatro recomendadas para incidencias, fuera del barrido compartido. |

Los 32 m son una recomendación de la [NTP 1076 del INSST](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/31-serie-ntp-numeros-1066-a-1101-ano-2016/ntp-1.076-muelles-de-carga-y-descarga-seguridad). La NTP contempla 30 m con al menos 2 m entre camiones y recomienda 3,7 m mínimos entre ejes de puertas. Se usan los 32 m para el cribado. La aceptación exige comprobar con trayectoria barrida el acceso desde la calle, la aproximación, el retroceso, el atraque y la salida hacia delante, con los vehículos en muelle y las posiciones de espera ocupadas. Ampliar el fondo si la trayectoria lo necesita. Para la espera del conjunto convencional de estudio de 16,49 m se parte de dos rectángulos de 20 × 4 m cada uno, con accesos comprobados aparte. El número definitivo depende de los picos de llegada, el tiempo de servicio, el número de puertas y la política de citas. EMS (25,25 m) y dúo-tráiler (31,99 m) se contrastan aparte, como llegadas ocasionales, no como flota simultánea con el articulado ni entre sí. El fondo de cribado no se amplía por esos escenarios por criterio del autor. Geometrías en el registro `data/emplazamiento/vehiculos-preliminares.json#/vehiculos_estudio` y [diagnóstico previo](../docs/definicion-emplazamiento.md#accesos-preliminares).

En la envolvente comercial (`encaje-comercial.json`), cada frente de muelle en
`U-45` tiene `12,0 m` de fachada con `5,0 m` entre bloques (`42,0 m` en
recepción y `12,0 m` en expedición para `I-45`). Se proponen dos ejes de puerta
centrados por flujo, separados `6,0 m`. El DES contrasta la operación de los
cuatro muelles con maniobra alternada. [Dimensionado de muelles](../docs/distribucion-planta.md#jornada-punta-del-frente-oeste) · [Operación y barrido del frente oeste](#operación-y-barrido-del-frente-oeste)

El patio de `49 m` de I-12 incorpora cuatro posiciones de espera de
`20 × 4 m` (`320 m²`, más accesos). El DES recomienda esas posiciones
para las incidencias ensayadas. La sensibilidad de seis muelles requiere
`16 m` de fachada por flujo con el módulo provisional de `4 m` y `2 m` de
margen a cada extremo. Cualquier fondo de playa requiere verificar el barrido
completo y el enderezamiento antes del retroceso.

Dimensionar la cola de cada flujo por el máximo de vehículos admitidos que aún no han pasado a muelle en los periodos de punta. La espera se resuelve dentro de la finca, incluida la de control de entrada si se forma cola en la portería. Si se comparte un acceso, comprobar su capacidad y el cruce con el vehículo saliente. En I debe existir una conexión operativa con ambos patios y en U una maniobra de un flujo debe dejar disponible la circulación del otro o quedar sujeta a la regla de alternancia verificada.

Si un vehículo descarga retornables y carga producto en la misma visita, comprobar la conexión entre ambas playas con esa secuencia. En I, ensayar el enlace por el Norte para separar el tráfico pesado del acceso de personal al Sur. Dibujar también la recogida de residuos y el acceso a los apoyos del Norte. Incluir esas trayectorias si comparten el vial de enlace o una playa.

En el informe de barridos, registrar por separado la distancia entre la trasera del vehículo y la cara del muelle al acabar el retroceso, las salidas de la zona de vehículos pesados y los conflictos entre trayectorias. Conservar una holgura de seguridad respecto de obstáculos y de otros vehículos. Si se reproduce el diagnóstico previo, identificar su tolerancia de atraque de 0,10 m como parámetro del cálculo. La ocupación de la cola de espera se calcula a partir de llegadas y servicio. Los movimientos medios de bastidores corresponden a logística interna y a calendarios distintos. Para traducirlos a camiones hacen falta la carga útil por viaje y el perfil horario de llegadas y salidas.

Reservar acceso de turismos y un itinerario peatonal protegido hasta la entrada a
SUP-08. En I-12, conservar el enlace este de 2,50 m del [plano del patio y
accesos](../docs/distribucion-planta.md#jornada-punta-del-frente-oeste).
Desde la banda sur, dirigir al visitante a recepción en PB y desde allí al
núcleo vertical y las salas de P2. El anfitrión autoriza y acompaña cualquier
entrada al taller por los pasos protegidos. No hacer pasar al grupo por la
garita de mercancías, catering ni la playa. El enlace llega a fachada. Quedan
por situar puerta accesible, pasos entre filas y resguardos.

Mantener en el acceso pesado un puesto de registro y vigilancia por turno,
con visión de las dos barreras. Comprobar como reserva de estudio la
[caseta de 4 × 2,4 m](../docs/costes-fabricacion.md#costes-complementarios-del-cierre)
fuera del barrido y del vial de bomberos. La [propuesta de portería](../scripts/distribucion_planta/cierre_parcela.py)
la sitúa al este del carril de entrada, porque entre los barridos de entrada y
salida solo cabe una isleta. La barrera de entrada queda retirada de la calle para que un
semirremolque de `16,5 m` espere dentro de la finca. EMS y dúo-tráiler no
caben enteros ante ella, así que la portería la abre antes de que dejen la calle.
A la salida giran siempre hacia el este del plano para no invadir el carril contrario. El [vial de acceso](../docs/distribucion-planta.md#jornada-punta-del-frente-oeste)
lleva la entrada y la salida por carriles separados. La barrera de salida va más
cerca de la calle que la de entrada, donde los conjuntos largos ya están rectos, y
su pluma de `6 m` cierra todo el carril. Faltan el acceso a aseo y el relevo del vigilante.
El tiempo de registro se supone despreciable y no se calcula. Autorizar la
llegada desde origen solo con destino libre y sin espera en calle París. Dar prioridad a bomberos en los cruces del vial y
mantener la ventana exclusiva para conjuntos largos.

Aplicar el máximo entre exigencia urbanística y demanda operativa. Para la
plantilla ampliada consultar el [contraste de presencia](../scripts/distribucion_planta/contrastar_presencia.py)
y el [dictamen por escenario](../docs/distribucion-planta.md#encaje-de-la-plantilla-ampliada).
El [cálculo inicial](../scripts/distribucion_planta/calcular_aparcamiento_operativo.py)
aporta la geometría y los factores de 0,85 y 1 coche por persona.

Como criterio conservador de proyecto se adopta una plaza accesible cada `33` plazas o fracción. El CTE recoge ese cociente para uso comercial, pública concurrencia y aparcamiento de uso público. Para los demás usos prevé una plaza por cada `50` o fracción hasta `200` y una por cada `100` adicionales o fracción. La dotación definitiva se comprobará con el uso y la normativa aplicables al emplazamiento. [CTE DB-SUA 9, apartado 1.2.3](https://www.codigotecnico.org/pdf/Documentos/SUA/DBSUA.pdf#page=32).

La banda sur de U-45 (193 × 44 m) admite 274 plazas, nueve de ellas accesibles.
Contrastar también 273 si el paso protegido consume un módulo. No descontar
ninguna plaza accesible. Recuperar primero el módulo en otra fila si el
replanteo lo permite. Si persiste un déficit, comparar el escalonamiento con
la banda de 334 plazas, incluido el nuevo trazado de plazas accesibles y la
comprobación de interferencias con el vial de bomberos. La plantilla ampliada
de aparcamiento es una sensibilidad geométrica, sin obra aprobada.

Reservar un itinerario perimetral para bomberos y los espacios de intervención exigibles por fachada. Mantenerlos utilizables con los muelles y la espera ocupados. El retranqueo se mide por lindero con el planeamiento y las afecciones aplicables. Solo computar una banda de retranqueo para un uso exterior cuando ese uso esté permitido y su geometría y disponibilidad queden comprobadas. Dibujar las superficies exteriores como polígonos y medir su unión para contar una sola vez los usos compatibles.

El edificio supera 1.000 m² en planta. En el encaje ordinario, reservar 6 m de ancho libre en las fachadas de intervención, con altura libre igual a la del edificio, separación máxima de 15 m a fachada, recorrido máximo de 30 m hasta los accesos necesarios, pendiente de hasta el 10 % y resistencia al punzonamiento de 100 kN sobre 20 cm de diámetro. La fachada accesible cubre al menos el 15 % del perímetro: **`95,46 m` en la configuración interior de referencia `U-45` comercial** (`96,24 m` en el antecedente comparado `I-45` comercial), con huecos y accesos según reglamento. En el vial de aproximación comprobar 5 m de ancho libre en recta, 4,5 m de gálibo y 20 kN/m² de capacidad portante. En curva comprobar radios interiores y exteriores de 5,3 y 12,5 m y 7,2 m de ancho libre. En fondos de saco de más de 20 m prever cambio de sentido. [RD 164/2025, anexo II, sección 4](https://www.boe.es/buscar/act.php?id=BOE-A-2025-7190#ai-2).

## Altura libre y ampliación

La altura libre se mide desde el pavimento terminado hasta el intradós más bajo de la estructura en cada zona de almacén. Para la configuración vigente (**`5N / 5N` con pasillo de `3,60 m`** en `ALM-PT` y `ALM-ENT`, apoyo superior a **`7,20 m`** y coronación de carga a **`8,70 m`**), la nave productiva en planta baja (`1` nivel productivo; `<= 2` niveles) requiere **`10,00 m`** libres bajo cercha en base (**`10,50 m`** en sensibilidad). El desglose de niveles, pasos verticales y dimensiones figura en `data/emplazamiento/almacenamiento-preliminar.json`.

Comprobar la cota efectiva bajo cada obstáculo (rociadores `RD 164/2025`, conductos, luminarias y otros servicios) con la carga elevada, la altura de mástil extendido, la capacidad residual real de la carretilla y las holguras de estantería (`UNE-EN 15620:2022`, `15512:2021+A1:2024`, `15635:2010`), sustituyendo las reservas geométricas de `1,00–1,70 m` por la sección coordinada de cubierta y las cotas de rasante del planeamiento.

La elevación de horquillas en `5N` debe cubrir el apoyo superior (`7,20 m`) más el sobrelevantamiento de depósito para la unidad de estudio (`1.000 kg`, `1.200 × 1.000 mm` a `600 mm` de centro de carga), acreditando en proyecto la placa de capacidad residual con el bastidor real. El cribado vigente con carretilla retráctil en pasillo de `3,60 m` consta en `data/emplazamiento/almacenamiento-preliminar.json` y en [estanterías y manutención](../docs/inventario-equipos-comerciales.md#estanterías-y-manutención).

En la comprobación urbanística se incluirá aparte la sección del cuerpo auxiliar `SUP-08` (oficinas, vestuarios y comedor; `960,00 m²` PB + `720,00 m²` `P2` + `720,00 m²` `P3`), ya que su altura exterior se evalúa por separado respecto de la nave productiva en planta baja.

La planta expide las piezas a la fábrica del cliente y no reserva una interfaz de montaje. Para crecimiento se buscará suelo contiguo y edificable como preferencia entre parcelas que cumplen el programa actual. Se anotarán la superficie y las dimensiones efectivamente aprovechables y el margen urbanístico residual. Si una futura ampliación requiere desplazar un patio, vial de bomberos o aparcamiento, se exigirá un encaje por fases que reponga su función antes de ocuparlo.

## Admisión del emplazamiento

### Superficie y forma de cribado

La puerta geométrica de admisión es un **test bicapa sobre el GML oficial** de la parcela (o de la unión en agrupación), manteniendo fija la nave `U-45` comercial (`193,0 × 125,2 m`, `24.163,60 m²` PB / `25.603,60 m²` construidos):

1. **Capa 1 (Edificación):** inscribir la nave `193,0 × 125,2 m` dentro del polígono edificable tras descontar los retranqueos edificatorios reales de cada lindero según la ordenanza. Se admiten solo rotaciones rígidas sin reflexión, conservando los muelles (`OP-IN`/`OP-OUT`) al Oeste y el bloque social `SUP-08` en la esquina Sureste.
2. **Capa 2 (Usos exteriores):** en esa misma posición y orientación, inscribir la unión disjunta de playa común Oeste (`32 m` en la plantilla de cribado), esperas (`2` plazas de `20 × 4 m` en base), vial perimetral PCI (`RD 164/2025`), aparcamiento operativo (`≥ 274` / `≥ 334` plazas) y pasos protegidos dentro de las superficies autorizadas por la ordenanza para cada uso. En admisión deben acreditarse los giros `RD 164/2025` (`7,2 m` libres y radios `5,3 / 12,5 m`), la fachada accesible (`≥ 95,46 m`, evaluando por superar `10.000 m²` si hacen falta accesos o tramos adicionales) con los apartaderos ocupados, y la segregación peatonal hacia `SUP-08` respecto a tráfico pesado y catering (`NTP 1076`, `NTP 1178`).

Como plantillas suficientes de cribado del test bicapa se adoptan tres implantaciones exteriores admisibles (la configuración base actúa como puerta de entrada; la sensibilidad se registra y no excluye):

| Plantilla exterior | Base (`32 m`, `≥ 274` plazas) | Sensibilidad de aparcamiento (`≥ 334` plazas) | Desglose desde fachadas (O / E / S / N) |
| --- | --- | --- | --- |
| **Tipo A · Sur** | `241,0 × 183,2 m` (`44.151,20 m²`) | `241,0 × 191,2 m` (`46.079,20 m²`) | O `42` · E `6,0` · S `6,0+2,0+44,0/52,0` (`4/5` filas, `274/334` plazas) · N `6,0` |
| **Tipo B · Este (longitudinal)** | `313,0 × 149,2 m` (`46.699,60 m²`) | `318,0 × 149,2 m` (`47.445,60 m²`) | O `42` · E `6,0+72,0=78,0` / `6,0+77,0=83,0` (`7/8` filas, `295/337` plazas, `9/11` PMR) · S `12,0` · N `12,0` |
| **Tipo C · En L (Sureste)** | `285,0 × 170,7 m` (`48.649,50 m²`) | `299,5 × 170,7 m` (`50.441,85 m²`) | O `42` · E `50,0/61,5` (`4/5` filas) · S `33,5` (`2` filas) · N `12,0` (`306/348` plazas, `10/11` PMR) |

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
- **Ocupación:** `o ≥ 24.163,60 / S_computable` (añadiendo los elementos exteriores que computen ocupación según ordenanza), sin sustituir a la Capa 1 del test bicapa. Los valores `54,73 %` y `0,5799 m²/m²` corresponden únicamente al caso particular `S = 44.151,20 m²` (Tipo A base) y no son mínimos universales.
- **Edificabilidad:** `e ≥ 25.603,60 / S_computable` (`PB + P2 + P3` de `SUP-08`, más marquesinas, garitas o entreplantas computables), aplicando las exenciones que la ordenanza establezca para nave industrial.
- **Altura y plantas:** como **filtro preliminar de cribado**, una ordenanza con cornisa `≥ 12 m` y `3` plantas permitidas en la zona de `SUP-08` (o nave en 1 planta y anexo de oficinas en 3 plantas) pasa el filtro sin sección previa; el `cumple` definitivo en `A-02` sigue condicionado a la sección coordinada que acredite `10,00 m` libres bajo cercha (`10,50 m` en sensibilidad) y el encaje del bloque social. Una cornisa `< 12 m` que pueda alojar `10,00 m` libres y `3` plantas queda `inconcluso` hasta disponer de sección; `2` plantas o una cornisa incompatible con `10,00 m` libres es `incumple`.

### Cribado con almacenamiento en altura

El [gálibo y el almacén vigentes](#altura-libre-y-ampliación) corresponden
al esquema comercial de cinco niveles en ambos almacenes. Se comprueba
el pasillo con la unidad cargada, las maniobras, las protecciones, los
cruces y el régimen de circulación.
[Retráctiles y estanterías](../docs/inventario-equipos-comerciales.md#estanterías-y-manutención).

El [encaje comercial compactado](../docs/distribucion-planta.md#intralogística-unidades-de-transferencia-y-encaje-comercial-compactado)
fija la geometría de referencia. El esquema sin compactar y sus variantes
quedan documentados en `encaje-espacial-iu.json#/envolvente_y_emplazamiento`.

### Requisitos de parcela impuestos por la referencia interior U-45 comercial

La selección de **`U-45` comercial** como configuración interior de referencia ([decisión `I` vs `U`](../docs/distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)) impone al emplazamiento el conjunto simultáneo de condiciones descritas en las secciones anteriores ([implantación exterior](#implantación-exterior), [altura libre](#altura-libre-y-ampliación) y [admisión del emplazamiento](#admisión-del-emplazamiento)): nave `193,0 × 125,2 m`, plantillas del test bicapa sobre GML (Tipo A/B/C), techos sobre `S_computable`, altura libre `10,00–10,50 m`, frente oeste común (`4` muelles, dos por flujo, en frentes de `12,0 m` separados `5,0 m`), vial PCI (`RD 164/2025`, fachada accesible `≥ 95,46 m`), acceso social Sur separado con aparcamiento operativo (`aparcamiento-operativo.json`) y retrete con lavabo en el extremo opuesto a `SUP-08`. La [elección académica y sus límites](../docs/definicion-emplazamiento.md#estado-de-la-decisión) se recogen en la definición del emplazamiento. La comparativa geométrica y de manutención frente al antecedente **`I-45` comercial** consta en `encaje-comercial.json` y `contraste-manutencion-comercial-iu.json`.

Los rectángulos orientan la búsqueda. La admisión de cada parcela exige
comprobar el contorno útil edificable, los techos urbanísticos sobre su
superficie computable, los retranqueos, las alturas y los barridos completos.

### Operación y barrido del frente oeste

La banda oeste de la implantación Tipo A mantiene `32 m` de playa, `4 m` de
espera y `6 m` de vial PCI (junto con las variantes Tipo B y Tipo C del test
bicapa). Si se necesita una bolsa interior adicional, debe ampliarse la banda
afectada o reservar suelo exterior y recalcular el encaje.

El [ensayo cinemático](../scripts/distribucion_planta/comprobar_maniobras.py)
comprueba sobre el frente oeste que la salida con giro de `15 m` de radio del
articulado convencional (`16,49 × 2,55 m`) y su retroceso desde pose
prealineada quedan contenidos en la playa de `32 m` sin interferir con el otro
muelle ni con las esperas; las coordenadas, ángulos y holguras exactos se
conservan en dicho script y en `encaje-comercial.json`.

La jornada punta simula cuatro muelles (`2 IN + 2 OUT`), con una sola
maniobra simultánea en la playa y prioridad a las salidas. Las cotas del
cribado base y de la sensibilidad se usan para la comparación de fincas.
En I-12, el [contraste de maniobras](../docs/distribucion-planta.md#jornada-punta-del-frente-oeste)
mide el giro exigente de los articulados convencionales en `34,883 m`.
En la variante CAD de `49 m` se desplazan el PCI oeste y las cuatro
esperas para contrastar también el EMS (`25,25 m`) y el dúo-tráiler
custom (`32,10 m`, frente a `31,99 m` del vehículo de estudio). Ambos se
programan en ventanas exclusivas. El DWG incorpora los cuatro giros del
vial PCI, los retrocesos desde pose prealineada y las entradas y salidas
independientes de las esperas con las vecinas ocupadas. La aceptación de
la implantación real requiere enlazar la pose inicial de retroceso con el
acceso y acreditar la disponibilidad del PCI en los
cruces, su gálibo y capacidad portante.

Para una implantación real, la comprobación del acceso abarca la trayectoria
desde la calle y la portería hasta la espera y la puerta, la salida hacia
delante, la articulación inicial alcanzable, los límites del vehículo,
las holguras y el vial PCI con esperas ocupadas.

`TRUNK-DIV-W` queda reservado para servicio interior, sin ser utilizado por las
maniobras de articulados en la playa; antes de cerrar el fondo de saco al
tránsito o situar una bolsa adicional junto a fachada, deben verificarse el
giro y retorno de manutención, la segregación de pasos y el encaje con `OP-IN`
(`encaje-comercial.json`).

### Uso, acceso y agrupación

- Confirmar con planeamiento y documentación municipal la admisión del mecanizado como **uso industrial principal**, incluidos el tratamiento térmico local, lavado y almacenamiento asociados, y comprobar el régimen ambiental aplicable. Una calificación logística requiere comprobar si admite esa actividad como principal.
- Verificar el itinerario de los articulados desde la red principal hasta el portón y el permiso o compatibilidad del acceso, incluidos restricciones de masa y gálibo, radios, pendientes, cruces y posibilidad de espera dentro de la finca. Si se prevé usar EMS o dúo-tráiler, comprobar el itinerario habilitado, la excepción aplicable al enlace con el destino y las restricciones del último tramo. [DGT, condiciones de circulación de conjuntos euromodulares](https://www.dgt.es/nuestros-servicios/autorizaciones-obras-y-usos-excepcionales-de-la-via/autorizaciones-especiales-de-circulacion/autorizaciones-para-conjuntos-euromodulares-megacamiones/index.html) y [resolución de itinerarios](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-21711).
- **Agrupación de `2–3` parcelas contiguas (8 controles obligatorios, todos en `cumple`):** se prioriza la finca individual de RC única, pero una agrupación de `2–3` parcelas contiguas entra en igualdad de condiciones (una sola fila, un encaje y una nota) únicamente si cumple simultáneamente: (1) `2–3` RC con GML INSPIRE (`4+` fuera); (2) oferta conjunta vigente (`≥ 2023`, sin IVA ni obra; desembolso = suma exacta, sin imputar precios faltantes); (3) lindero común de longitud `> 0 m` en GML sin vial, cauce ni finca de tercero y con continuidad de rasante; (4) misma ordenanza que permita implantación unitaria —si la ordenanza no anula expresamente el retranqueo interior o guarda silencio, las bandas interiores se descuentan en la Capa 1—; (5) sin servidumbres ni redes en el lindero interior que crucen nave, playa, aparcamiento o vial PCI; (6) salidas de tráfico pesado y de personal a vial público sin pisar suelo ajeno al grupo; (7) `S_bruta` igual a la suma catastral y capas de superficie medidas una sola vez sobre la unión; y (8) indivisibilidad de candidatura (si cae un lote, cae el grupo).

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
