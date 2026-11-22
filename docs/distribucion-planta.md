# Propuesta de organización espacial de la planta

Esta propuesta organiza el mecanizado, el tratamiento térmico local, el
lavado y el control de culatas, tapas de culata y cigüeñales, sus almacenes
y sus servicios. El bloque automático de `recuento-puestos.json` conserva el
desglose de culata y tapa, mientras que las entradas de dimensionamiento del
cigüeñal (`OP-10..OP-140`) se incorporan desde `ruta-tiempos-ciguenal.json`
en la sección dedicada de este documento. Conserva una conexión futura con
montaje y ensayo del motor, que quedan fuera del desarrollo de esta fase. No
incluye gimnasio, dimensionado definitivo de espacios o dotación industrial
ni detalle de instalaciones contra incendios. Es una propuesta de relaciones
entre áreas; no fija una implantación aprobada ni sustituye la elección del
emplazamiento.

Las [rutas de fabricación](rutas-fabricacion.md) desarrollan las precedencias,
los controles, las esperas y las decisiones de calidad de culata, tapa y
cigüeñal. La tapa y el cigüeñal entran como familias propias de mecanizado
y recuento de puestos; su montaje conjunto sobre el motor queda fuera. El
[esquema consultable](../data/distribucion-planta/resultados/esquema-general.html)
conserva los bloques y recorridos base de la fase previa de dos familias.

## Envolvente provisional de la nave

Se comparan dos cajas propias de ensayo, **120 × 100 m** y **150 × 80 m**,
ambas de **12.000 m²** de huella horizontal y una sola planta. La primera
es el punto de partida compacto y la segunda contrasta una forma alargada.
Mantener superficie permite estudiar forma sin añadir suelo cubierto.
No se divide cada caja en dos mitades productivas ni se reserva montaje/ensayo.

La huella no es superficie útil, superficie de parcela ni reserva de crecimiento.
Pilares, cerramientos, circulación, recintos y equipos consumen caja. No hay
suficiencia cuantitativa demostrada: se revisan dimensiones si el programa
medido lo exige. Una entreplanta, si llegara a proponerse, exigiría distinguir
huella y superficie construida. Los ejes de las cajas no fijan el norte.

Estas cajas no sustituyen la plantilla de comparación de parcelas de la
[definición del emplazamiento](definicion-emplazamiento.md#programa-y-encaje-conceptual),
ni el módulo de centros de culata calculado aquí. Su encaje en las candidaturas
necesita comprobar de nuevo patios, accesos, servicios y condiciones urbanísticas.

Las tres referencias siguientes sirven para contrastar formas y distinguir
superficies, sin escalar edificios por producción ni adoptar sus alturas:

| Referencia primaria | Qué representa el documento | Qué puede trasladarse al estudio | Qué no permite deducir |
| --- | --- | --- | --- |
| [Toyota, Koromo](https://www.toyota-global.com/company/history_of_toyota/75years/text/taking_on_the_automotive_business/chapter2/section4/item4.html), instalaciones de 1938 y plano hacia abril de 1939 | Plano general de un complejo integrado y tabla de edificios. La tabla atribuye 5.544 m² al taller de mecanizado de piezas de motor y distingue el edificio de montaje y ensayo, de 4.158 m² | Diferenciar fabricación de brutos, mecanizado, montaje y apoyos; reconocer relaciones entre talleres, almacenes y servicios | Superficie de culatas o cigüeñales por separado, rendimiento moderno, capacidad comparable o dimensiones obtenidas midiendo el dibujo |
| [Autoridad de planificación de Shenyang, Baolide](https://zrzyj.shenyang.gov.cn/zxbs/gsgg/jsxmfapqphgs/202208/t20220822_4105784.html), anuncio del 27-12-2021 | Propuesta de nave para fabricar 100.000 cigüeñales/año. Plano de parcela con cotas y tabla urbanística: parcela 7.209 m², huella 3.776 m² y superficie construida declarada 3.975 m² | Distinguir la caja cubierta, el suelo exterior y el acceso; disponer de una referencia geométrica compacta de 64 × 59 m | Producción efectivamente alcanzada, ruta y alcance exactos de fabricación, superficie útil, número de máquinas o suficiencia para el TFG |
| [Wagnerplanung, Daimler Bau 148](https://wagnerplanung.de/project/produktionsgebaeude-bau-148-karossenhaus-bau-30/), obra de 2006–2007 | Ficha del proyectista estructural con fotografías y dimensiones publicadas de 175 × 49 × 18 m para producción de culatas y cárteres | Reconocer una forma alargada documentada en producción de componentes de motor; el producto de largo y ancho da 8.575 m² de caja rectangular | Plano interior, reparto de procesos, altura libre, superficie útil o número de plantas; la palabra «fabricación» no acredita por sí sola qué operaciones se realizan dentro |

Los planos de Toyota no permiten medir edificios por píxeles; se usa su tabla.
Las superficies computables de Baolide no son dos plantas útiles. En Wagnerplanung,
BGF no equivale a superficie útil. Ninguna referencia documenta una distribución
moderna completa del alcance del TFG. Las lecturas y localizadores están en el
registro de referencias de envolvente (`data/distribucion-planta/fuentes/envolvente-nave-fuentes.json`).

## Criterio de organización

Se propone una **distribución por familias de producto**. Las tres familias del
programa (culata, tapa de culata y cigüeñal) operan para **300.000 piezas
buenas/año por familia**, conservando `recuento-puestos.json` para culata y tapa
e incorporando los puestos y cargas del cigüeñal (`OP-10..OP-140`) desde
`ruta-tiempos-ciguenal.json`. Los servicios de apoyo se comparten donde resulte
conveniente, manteniendo segregación estricta entre aluminio y acero. Dentro de
cada familia, los puestos siguen la secuencia de sus operaciones; las rutas fijan
precedencias, transferencias de amarre y controles de parada. Siguen abiertos
los proveedores de equipos y la implantación detallada de planta.

Estas referencias industriales apoyan estudiar esta organización:

- [JLR, Engine Manufacturing Centre, 2014](https://media.jaguarlandrover.com/news/2014/10/jaguar-land-rover-opens-its-state-art-engine-manufacturing-centre)
  describe líneas diferenciadas para culata y cigüeñal, con operaciones de
  lavado y controles durante el recorrido. Su instalación también fabrica
  otros componentes y monta motores: esas partes no se trasladan a este caso.
- [GROB, línea de culatas de Mannheim, 2017](https://www.grobgroup.com/en/news-media/detail/article/inauguration-of-the-new-grob-cylinder-head-machining-line-for-hgv-engine-platforms/)
  combina módulos de mecanizado, máquinas especiales y transfer. Muestra que
  una línea de una familia puede reunir varias tecnologías.
- [FFG/MAG, Digital Factory, 2020](https://ffg-ea.com/en/companies/press/releases/digital-factory/)
  trata conjuntamente mecanizado, automatización, lavado y medición al
  desarrollar el layout y estudiar su flujo. Su ejemplo de mecanizado de
  bloques se usa como referencia metodológica; el bloque motor no se incorpora
  al alcance del TFG.

Son ejemplos industriales, no una muestra estadística de todo el sector.
Respaldan principios de organización, pero no permiten copiar una planta ni
afirmar que una forma geométrica sea siempre la mejor.

## Layout general propuesto

Como primera alternativa se adopta un flujo legible de entrada a salida, con
las tres familias en paralelo. Se distinguen cuatro relaciones principales:

1. **Entrada de materiales:** descarga, recepción, identificación, comprobación
   y liberación; después, almacenamiento de preformas por familia.
2. **Transformación:** producción de culatas, tapas de culata y cigüeñales,
   con tratamiento local, lavado y controles donde los requiera cada ruta.
3. **Salida:** liberación del producto, protección y embalaje, almacén de
   producto terminado y preparación de expediciones.
4. **Personas y apoyo:** acceso público y de personal separado del movimiento
   de mercancías; servicios técnicos conectados con las tres familias.

El esquema es funcional y se puede girar o adaptar a la parcela. Su dibujo no
representa norte geográfico ni proporciones de superficie.

| Área | Ubicación relativa propuesta | Relación que interesa conservar |
| --- | --- | --- |
| Recepción de materiales | En el extremo de entrada del flujo industrial, junto al acceso de mercancías | Conectar descarga, comprobación y almacén de preformas sin atravesar producto terminado |
| Preformas y suministros | Entre recepción y entradas de las tres familias | Posiciones identificadas por familia y estado; abastecimiento sencillo a producción |
| Retornables | Próximos a recepción y a la devolución al transporte | Recorrido propio de inspección y acondicionamiento; separar vacíos de piezas disponibles |
| Producción de culatas | Un bloque longitudinal propio (aluminio) | Secuencia coherente y accesos a herramientas, mantenimiento y controles |
| Producción de tapas de culata | Un bloque propio (aluminio) en paralelo con culata | Recepción común con culata y puestos propios de mecanizado, desbarbado, lavado y control final |
| Producción de cigüeñales | Un bloque longitudinal propio (acero +QT) en paralelo, separado del aluminio | Flujo `OP-20..OP-140` con inducción/CBN/equilibrado, cunas no abrasivas sobre apoyos rectificados y segregación de viruta y fluidos ferrosos |
| Lavado y control de liberación | En cada ruta, próximos a su salida cuando se trate del lavado o control final | Proteger la pieza limpia antes de almacenarla o expedirla; no duplicar controles integrados |
| Metrología y calidad | Próximas a las tres familias, en un recinto protegido | Reducir desplazamientos de muestras y alejar la medición de vibraciones, suciedad y perturbaciones térmicas |
| No conformes y cuarentena | Posiciones controladas junto al punto donde se detecta el material | Separar estados de calidad; impedir que se consuma o expida material pendiente de decisión |
| Producto terminado | Después de la liberación y junto a expedición | Distinguir almacenamiento de preparación de pedidos y carga |
| Expedición | En el extremo de salida, conectada al acceso logístico | Evitar el retorno de piezas terminadas a través del mecanizado |
| Herramientas, útiles y repuestos | En una posición accesible desde las tres familias | Apoyar producción sin ocupar sus recorridos de material |
| Mantenimiento | Próximo a las tres familias y con conexión a un acceso de servicio | Facilitar intervenciones y retirada de componentes o equipos |
| Fluidos, virutas y residuos | En el borde de servicio, próximo a los puntos generadores | Recogida independiente del producto limpio y de las zonas sociales; segregación según materiales y corrientes reales |
| Salas técnicas | En el perímetro de servicio | Acceso para conservación y conexión a producción sin atravesar oficinas o comedor |
| Recepción de visitas | En el frente público, desde el acceso peatonal | Las visitas acceden a administración sin entrar en producción |
| Oficinas, despachos y reuniones | Junto a recepción de visitas | Agrupar administración; conectar las oficinas técnicas con calidad y producción mediante acceso controlado |
| Vestuarios y aseos de personal | En la transición entre acceso de trabajadores y producción | Facilitar el cambio de ropa; prever aseos accesibles y aseos para visitas en el bloque administrativo |
| Comedor y descanso | En el frente de personas, separados del ambiente industrial | Acceso desde la circulación peatonal sin cruzar zonas de descarga o residuos |
| Primeros auxilios | Junto al acceso de personal, localizable desde producción | Facilitar atención y acceso desde el exterior |
| Conexión futura a montaje y ensayo | En el lado de salida de los productos liberados | Conservar una interfaz logística futura sin desarrollar todavía esas actividades |

La disposición del almacén de entrada y del de salida no obliga a construir
dos edificios. Pueden ser zonas diferenciadas de un mismo conjunto logístico.
Las relaciones entre lavado, controles y fluidos de las tres familias se
detallan en [apoyos compartidos](#apoyos-compartidos-y-efectos-de-las-rutas).

La separación de personas y vehículos se adopta como criterio de organización.
La [guía de transporte interno de HSE](https://www.hse.gov.uk/workplacetransport/)
respalda la segregación de recorridos. Se utiliza como buena práctica
preventiva, sin atribuirle carácter de normativa española. El esquema prevé
accesos peatonales diferenciados y conexiones controladas con producción.

## Esquema de bloques y recorridos

El esquema toma la caja provisional como envolvente de estudio, sin repartir
sus metros cuadrados. Cada bloque expresa una relación funcional, no una
superficie asignada. La disposición del dibujo tampoco fija las puertas del
edificio ni los muelles de una parcela.

```mermaid
flowchart LR
    R[Recepción y comprobación] --> A[Preformas liberadas por familia]
    A --> C[Culata: mecanizado, desbarbado, lavado y control]
    A --> K[Tapa de culata: mecanizado, desbarbado, lavado y control]
    A --> CG["Cigüeñal (acero +QT): OP-20..OP-140 (torno, taladrado, inducción, CBN, equilibrado y control)"]
    C --> P[Producto liberado, protección y almacén]
    K --> P
    CG --> P
    P --> E[Expedición]
    P -. Interfaz futura .-> F[Montaje y ensayo fuera de esta fase]
    T[Herramientas, mantenimiento y salas técnicas] -. Apoyo .-> C
    T -. Apoyo .-> K
    T -. Apoyo .-> CG
    C -. Muestras .-> Q[Calidad y metrología protegida]
    K -. Muestras .-> Q
    CG -. Muestras .-> Q
    C -. Corrientes aluminio .-> W[Virutas, fluidos y residuos segregados: borde de servicio]
    K -. Corrientes aluminio .-> W
    CG -. Corrientes acero y aceite CBN .-> W
    V[Acceso público] --> O[Recepción de visitas, oficinas y despachos]
    H[Acceso de personal] --> S[Vestuarios, aseos, comedor y primeros auxilios]
    S -. Circulación peatonal y accesos controlados .-> C
    S -. Circulación peatonal y accesos controlados .-> K
    S -. Circulación peatonal y accesos controlados .-> CG
```

Las rutas de fabricación desarrollan las retenciones y retornos omitidos en
este esquema para facilitar su lectura. Se distinguen seis recorridos:

| Flujo | Origen y destino propuestos | Condición de organización |
| --- | --- | --- |
| Materiales de entrada | Descarga → recepción y comprobación → preformas liberadas → entrada de cada familia | El material pendiente de recepción queda retenido; los suministros llegan a su punto de uso sin atravesar el almacén de producto limpio |
| Piezas en proceso | Operaciones de la misma familia → espera o control que corresponda → operación siguiente | Identificar pieza y estado; prever transferencias y posiciones de espera sin fijar todavía su capacidad |
| Producto liberado | Control final conforme → protección → almacén de terminado → expedición o futura interfaz | El material sin liberación no comparte posiciones de disponible; el producto protegido no retorna por el recorrido de virutas |
| Retornables | Consumo de preformas o descarga → inspección/acondicionamiento → vacíos disponibles → abastecimiento o devolución al transporte | Separar vacíos, embalajes dañados y unidades con piezas; la compatibilidad de bastidores entre entrada y salida está pendiente |
| Residuos y fluidos usados | Punto generador → recogida segregada → almacenamiento temporal en el borde de servicio → retirada | No mezclar automáticamente virutas de aluminio y acero ni corrientes de fluidos; evitar su paso por producto limpio, metrología y zonas sociales |
| Personas | Acceso público → recepción/oficinas; acceso de personal → vestuarios y circulación protegida → puesto, comedor o primeros auxilios | Las visitas a producción requieren acceso controlado; situar y resolver los cruces inevitables con manutención antes de fijar pasillos |

Interesa conservar la proximidad de entrada con recepción, la de cada lavado
final con su control y protección, y la de producto terminado con expedición.
Metrología debe ser accesible desde las tres familias, aunque su protección puede
exigir separación física. Herramientas y mantenimiento necesitan acceso a las
operaciones, sin convertir la circulación de producto en zona de intervención.

Los cruces a evitar son descarga–acceso peatonal, expedición–entrada de
preformas, residuos–producto limpio y retirada de equipos–circulación habitual.
También se evitará que un retorno de calidad atraviese otra familia. Donde
la implantación obligue a cruzar, el plano posterior deberá identificar el
punto y su tratamiento; el esquema no acredita que esos cruces estén resueltos.

## Apoyos compartidos y efectos de las rutas

Las rutas conservan tres flujos productivos separados por familia (culata,
tapa y cigüeñal). Compartir una función auxiliar no convierte máquinas de
funciones distintas ni corrientes de aluminio y acero en recursos intercambiables.

| Función | Propuesta | Condición o efecto sobre los bloques |
| --- | --- | --- |
| Recepción, expedición y administración logística | Servicios comunes con posiciones diferenciadas por familia y estado | Entrada y salida pueden pertenecer a un mismo conjunto logístico; deben tener recorridos y zonas de preparación distinguibles |
| Metrología, auditorías y gestión de calidad | Apoyo común protegido; controles de proceso junto a su operación | El transporte de muestras no obliga a llevar cada pieza al laboratorio; los controles integrados (p. ej. paso brida en OP-140) se contabilizan una sola vez |
| Herramientas, útiles, repuestos y mantenimiento | Organización común, con preparación específica por familia | Comprobar demanda de atención y acceso de intervención; no se fija plantilla ni se presupone que todos los útiles sean comunes |
| Lavado final | Líneas dedicadas por familia: individual para culata, lote de cuatro para tapa y lavado dirigido para cigüeñal (`OP-120`) | No fusionar aluminio y acero por proximidad ni mezclar baños. El lavado por lotes de tapa introduce espera de formación de lote |
| Limpieza de conductos | Incluir la limpieza interior en la función de lavado y su comprobación antes de liberar | Resolver accesos y boquillas dirigidas en galerías `CIG-5` (`≤ 1,5 mg` residual); no dar por limpia la pieza solo por lavar su exterior |
| Inducción, revenido, CBN y equilibrado del cigüeñal | Células dedicadas en la secuencia del cigüeñal (`OP-70`, `OP-80`, `OP-90`, `OP-130`) | Requieren extracción térmica/vapores de temple polimérico, filtración dedicada de aceite/lodos CBN y cunas no abrasivas; `OP-95` queda fuera de las 30 unidades y solo entra si `PC-CIG-6` encuentra `Ra > 0,25 µm` con los diámetros en cota |
| Electricidad, aire, refrigeración, fluidos y filtración | Estudiar redes comunes y auxiliares locales por separado | La compatibilidad de fluidos (aceite CBN vs. taladrina de aluminio), contaminación y cargas decide qué se centraliza; todavía no se selecciona una central común |
| Virutas, residuos, retornables y cuarentena | Gestión común, con segregación física e identificación | Aluminio, acero +QT, lodos de rectificado y estados de calidad conservan su separación; la cuarentena puede estar distribuida junto a los puntos de detección |
| Servicios al personal y oficinas | Bloque común ligado a accesos peatonales | La relación con las tres familias se realiza por circulación protegida y accesos controlados |

El contraste de rutas añade al esquema las retenciones de calidad (`PC-CIG-1` a
`PC-CIG-8`, culata y tapa). No resulta necesario unir las familias mediante una
operación productiva común. Todas las familias tienen ruta desarrollada (`culata`,
`tapa`, `cigüeñal`); esto mantiene flujos separados por familia para alimentar la
simulación y la implantación detallada, sin acreditar todavía la capacidad final
de la nave.

## Puestos de las rutas

Las [rutas](rutas-fabricacion.md) nombran los puestos que hay que poder
colocar. El recuento de estudio que sigue calcula cuántas unidades iguales
requiere cada puesto de culata y tapa de culata. No añade transporte, carga o
descarga a las residencias ya escritas ni elige marca.

Los puestos entran con la función que su fila ya tiene. Esa fila no
fija una caja de puesto. Un comparador comercial no es esa caja ni una
máquina seleccionada.

| Puesto | Función ya escrita en la ruta | Envolvente para el dibujo |
| --- | --- | --- |
| Centro de culata | Mecanizado del cuerpo, de CUL-01.1 a CUL-01.5 | La fila no fija caja de puesto. El VF-4SS es comparador |
| Centro de tapa | Mandrinado y planeado en un solo centro de mecanizado universal de 28 kW y 18.000 1/min | La ruta no fija caja de puesto. Cabezal, barras y fresa trabajan en ese centro; no se añade mandrinadora |
| Lavado | CUL-03 en la culata, cámara individual; TAP-03 en la tapa, lote de cuatro | La fila no fija la cifra de la caja. EcoCflex 3L y NOYEN Compact 800 son comparadores |

## Recuento nominal de puestos

La vista conjunta `scripts/vista_balance_fabricacion.py` reúne los recursos de
los dos resultados vigentes y calcula su utilización y margen respecto del
parque condicionado, sin crear un segundo registro. Se ejecuta con
`scripts/uv.ps1 run --locked python scripts/vista_balance_fabricacion.py`
en PowerShell o `scripts/uv.sh run --locked python scripts/vista_balance_fabricacion.py`
en Unix. Usa `303.461` entradas por familia y `5.640 h` con disponibilidad
`0,85`: capacidad unitaria `56,872 s/entrada`; margen = unidades por esta
capacidad menos carga. Las entradas ya incluyen la reserva de calidad y no
deben dividirse otra vez por η. La disponibilidad se aplica una sola vez.
En concreto, la capacidad usa `5.640 × 3.600 × 0,85 / 303.461`;
no se reduce otra vez la carga ni el calendario efectivo. Una simulación
posterior debe evitar descontar de nuevo esas pérdidas ya incorporadas.
Todas las entradas recorren todas las etapas como presupuesto conservador.

Para regenerar el recuento, comprueba que los tiempos de ruta,
`cadencia-objetivo.json` y `balance-tapa.json` correspondan al caso que se quiere
dimensionar. Si cambian las entradas, recalcula primero el registro afectado.

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_recuento_puestos.py
```

El comando publica `recuento-puestos.json` en SQLite y actualiza la tabla de
culata y tapa de esta página. Usa la vista conjunta para consultar el balance
sin publicar cambios.

Con la preparación de culata incluida según la hipótesis descrita abajo, el
centro usa aproximadamente `98,35 %` de 48 unidades y conserva `44,977 s`
por entrada. El centro de tapa usa `97,42 %` de ocho y el torno de pistas
del cigüeñal `97,06 %` de uno. Estos valores no acreditan capacidad dinámica.
La recepción de culata y tapa se agrega antes del techo;
la de cigüeñal permanece separada hasta acreditar compatibilidad y reparto.

La atención manual no equivale al número de máquinas. Para tapa se conservan
`324 s/entrada` en el centro y los tiempos manuales de sus operaciones finales;
para cigüeñal los `operario_s` de las 14 operaciones ya suman los
`434 s/entrada` de `trabajo_operario_directo_s_pieza`. Para culata, la reserva
se obtiene del catálogo de fases, con 2.170 s-persona por entrada para el
ciclo y 300 s-persona de preparación amortizada. El contraste determinista
comprueba la concurrencia bajo esas hipótesis en una ventana de 540 entradas
por familia. El laboratorio recibe las cargas adicionales de tapa descritas
más abajo. CUL-04 y
OP-140 ya incluyen controles y no desglosan qué parte ocupa cada equipo común.
No hay capacidad total acreditada por CMM, extracción u otros apoyos y no
puede cerrarse su margen sin ese desglose. Estos pendientes y la validación de
las preparaciones impiden dar por cerrado el balance conjunto.

El [dimensionado de plantilla](dimensionado-plantilla.md) calcula las cotas
parciales de carga humana y distingue cobertura por turno y nómina. Reúne la
cobertura conservadora (`H-RES-01`) y los contrastes determinista y estocástico
de perfiles candidatos con fases de atención y grupos de personal, sin
convertir esas reservas en plantilla industrial adoptada. No requiere elegir
antes el emplazamiento. Las dotaciones industriales que no pueden justificarse
permanecen sin cifra.

La vista reproduce las cargas y recuentos vigentes sin diferencias que
requieran sustituirlos. Todos los márgenes del parque condicionado son
positivos bajo sus hipótesis. Los candidatos limitantes por utilización son
el control final de culata (`98,91 %`), el centro de tapa y el torno de
pistas OP-20. Sus márgenes son `7,463`, `11,703` y `1,672 s/entrada`,
respectivamente. El `98,91 %` es la carga de `675 s/entrada` de `CUL-04`
dividida entre doce veces el takt de referencia (`5.640 h`, disponibilidad
`0,85` y `303.461` entradas). El centro de culata conserva un margen de `44,977 s/entrada`.
La descarga imputada a CUL-03 eleva su carga a `230 s/entrada`. Cuatro
lavadoras ofrecerían `227,488 s/entrada` al takt efectivo, con un déficit de
`2,512 s/entrada`. El recuento de estudio usa cinco lavadoras y doce puestos
de control final, cuya carga se reduce al trasladar la descarga.
La lavadora de tapa conserva `3,772 s/entrada` con una unidad (93,4 % de uso).
Estos márgenes son capacidad equivalente restante frente a la carga, no
tiempos de espera admisibles ni capacidad libre de servicios compartidos.
La recepción común conserva `345,6 s` por juego y siete unidades
(margen `52,503 s`); `recepcion_ciguenal`, `124,5 s` por entrada y tres
unidades (margen `46,116 s`). No se suman ni se presume capacidad transferible.

La auditoría de tapa añade `1.264,4 h/año` de CMM y `252,9 h/año` de
extracción, según `balance-tapa.json#/auditoria_compartida_hipotesis`, donde
`capacidad_libre_acreditada` es falso. Son cargas adicionales de tapa,
no carga total ni capacidad disponible. Sin el reparto de CUL-04 y OP-140,
las cargas compatibles totales y la capacidad por equipo, el margen de
esos apoyos queda abierto. No se suma otra vez esa auditoría dentro de
los ciclos de control.

El balance es condicionado, no validado. El lote agrupado de 20 de culata,
la campaña de 1.000 de tapa y los `lote_prep` de 200 o 1.000 de cigüeñal
no son criterios equivalentes; tampoco el lavado de tapa en lotes de cuatro
y el de culata pieza a pieza. La preparación agrupada no acredita una sola
ocupación por grupo ni sus solapes. Las filas no tienen campo de precedencia:
su orden en la vista no define la ruta. Este resultado de estudio no acredita
producción dinámica ni viabilidad de la implantación; no activa automatización
ni cambios de ruta y no cierra buffers, transporte o layout.

El recuento incorpora la [ruta nominal de culata](rutas-fabricacion.md#culata),
con la preforma PF-CUL-J, las huellas funcionales completas y el plato
funcional Ø63. No consume el desahogo del escenario anterior.

Se calculan unidades iguales de cada puesto para **300.000 piezas buenas
al año de culata y de tapa**. La apertura BASE ya documentada
en cadencia-objetivo.json (`data/emplazamiento/resultados/cadencia-objetivo.json`)
es de 5.640–5.664 h/año: tres turnos nominales de ocho horas. Se usa como
referencia común la menor apertura, **5.640 h/año**, equivalente a
**67,68 s por pieza buena objetivo**. Esta elección no selecciona municipio
ni modifica el estudio de emplazamiento.

Para cada puesto se suma la residencia de las operaciones que lo ocupan y
se divide entre las piezas simultáneas de su ciclo; se añade la preparación
amortizada de cada grupo de culata. El número es
`techo(300.000 × residencia equivalente / (5.640 × 3.600))`.
Se suman antes del redondeo las recepciones de culata y tapa del recurso común.
En bancos y control, «unidades» significa puestos equivalentes; no número de operarios.

Para culata se adopta como hipótesis de estudio un reglaje para cada uno de
los grupos explícitos `CUL-R`, `CUL-01.1`, `CUL-01.2/.3/.4`, `CUL-01.5G/.5C`,
`CUL-02`, `CUL-03` y `CUL-04`. Los dos grupos de varias operaciones conservan
respectivamente el amarre `CUL-A` y la localización `CUL-CIERRES`; cambios,
indexado y controles por pieza siguen en sus ciclos. Se supone que cada
preparación ocupa el recurso y no está ya incluida en auxiliares. Se prorratea
la cifra del registro sobre 20 piezas: en centro son `45 + 45 + 60 = 150 s`
por pieza, adicionales a `2.534,874 s`. Ni el número de reglajes ni el lote
son mediciones; requieren validación CAM y de taller. El prorrateo continuo
no cuenta lotes parciales ni demuestra una secuencia viable entre máquinas.
Como contraste, contar cada preparación de las seis filas del centro daría
`300 s/pieza` y 50 centros condicionados; el recuento anterior excluía toda
preparación y daba 45. Ninguno es una cota general demostrada.

La vista conjunta muestra también la sensibilidad del centro de culata con
`0,8×..1,5×` sobre el ciclo repetitivo y los `150 s/pieza` de preparación
agrupada fijos: `39..70` centros condicionados. El punto adicional `1,35×`
da `63` centros. Mantener fija la preparación es una hipótesis, no un dato
medido. Las bandas de tapa y cigüeñal usan `0,8×..1,35×` sobre la carga que
incluye preparación; por tanto, sus extremos no son directamente equivalentes.
Estas bandas no son distribuciones de probabilidad.

<!-- recuento-puestos:inicio -->
| Puesto | Operaciones | Carga equivalente, s/pieza | Límite nominal | Hipótesis calidad y disponibilidad |
| --- | --- | ---: | ---: | ---: |
| Recepción común de culata y tapa | CUL-R, TAP-R | 345,600 | 6 | 7 |
| Centro de culata | CUL-01.1, CUL-01.2, CUL-01.3, CUL-01.4, CUL-01.5G, CUL-01.5C | 2684,874 | 40 | 48 |
| Banco de desbarbado de culata | CUL-02 | 310,000 | 5 | 6 |
| Lavado de culata | CUL-03 | 230,000 | 4 | 5 |
| Control final de culata | CUL-04 | 675,000 | 10 | 12 |
| Centro de tapa | TAP-01 (ciclo preliminar condicionado) | 443,272 | 7 | 8 |
| Banco de desbarbado de tapa | TAP-02 | 192,295 | 3 | 4 |
| Lavado de tapa (lote de cuatro) | TAP-03 | 53,100 | 1 | 1 |
| Control y protección de tapa | TAP-04 | 135,600 | 3 | 3 |
<!-- recuento-puestos:fin -->

Cada unidad del centro de tapa hace mandrinado y planeado; su residencia
usa el ciclo repetitivo preliminar y la preparación amortizada de la ruta.
Los controles auxiliares de cada operación ya están en su residencia;
las filas de control final cuentan CUL-04 y TAP-04; esta última
incluye la protección y salida de tapa.

El recuento anterior es la referencia nominal del centro de culata.
La hipótesis propia de calidad es η = 0,9906, extrapolada del caso Toyota
por decisión del alumno. Con disponibilidad 0,85 de estudio, el centro de
culata requiere 48 unidades y 3.072 m² de módulo local bajo esta hipótesis.
El centro funcional es vertical con indexador A paralelo a la longitud
de culata: acceso superior y orientación +90°/−90° para laterales, más
las posiciones de las guías/cajas en su amarre invertido. Se reservan
recorridos de 900×650×800 mm, mesa útil de 700 mm y giro libre Ø450 mm;
no se selecciona una configuración comercial a partir del comparador.

### Balance condicionado de la tapa

El programa vigente exige **300.000 piezas buenas/año de culata, tapa de
culata y cigüeñal**, sin escenarios alternativos de demanda. Se mantiene
el calendario 2025, tres turnos nominales de ocho horas, sin fines de
semana, cierre BASE del 1 al 21 de agosto y festivos ya descontados.

Se adopta η = 0,9906 para las tres familias como hipótesis propia, no OEE
ni media industrial. El [registro de evidencia](rendimiento-produccion.md)
documenta el caso Toyota y los límites de la extrapolación.
La disponibilidad de máquina y el tiempo manual utilizable son magnitudes
independientes del rendimiento de piezas buenas.

Se conserva activo como Escenario 0 (`ciclo_preliminar_no_liberado`) el ciclo preliminar de tapa
de 442,072 s y la preparación de 1.200 s por campaña de 1.000 piezas: 443,272 s de ocupación por entrada
(`324,0 s` manuales por pieza; sensibilidad `[0,80×..1,35×]` de `7..11` centros).
La dotación para entregar 300.000 buenas depende de las entradas que
resulte necesario procesar: 303.461 por familia con reserva binomial.
Los nominales de la tabla (`7` centros)
son límites inferiores de carga; no constituyen una adopción de éxito 1.
El balance revisado da **ocho centros de tapa (512 m²)**, con 11,703 s por pieza
de margen respecto del ciclo presupuestado y **seis operarios equivalentes en centro**
(`techo(303.461 × 324,0 / (5.640 × 3.600 × 0,85))`, con fracción manual `0,85`, sin margen personal ni atención
simultánea acreditada). Como alternativa cuantificada sin activar en `balance-tapa.json`,
el **Escenario 1 (ATC de 4 conjuntos preajustados)** reduce el ciclo a **`310,072 s`** (`311,272 s`
ocupación, `144,0 s` manuales), bajando la dotación a **`5` nominales / `6` condicionados (`384 m²`,
`−128 m²` y `3` equivalentes de trabajo manual para el conjunto de centros)**.

El recurso funcional sigue siendo un centro con cuna a 8°, recorridos de
800×700×500 mm y mesa para pieza y útil; en la ingeniería de amarre será obligatorio incorporar la
`revision_estabilizada` (contrapuntos autoblocantes `CP1/CP2` en caras traseras `F139/F140` y zapatas
`B1/B2` desplazadas) antes de la liberación CAM. Su módulo reservado es 8×8=64 m²:
cuerpo 5×4 m, 1,5 m por lateral y 2 m delante/detrás, como hipótesis de
proyecto. No selecciona una máquina comercial. Los módulos unitarios de
operaciones finales siguen siendo banco 3×3=9 m²; lavado 7×7=49 m²,
con cuerpo 4×3 m y bandas de 1,5/2 m; control y protección 3,5×3=10,5 m².
Con la hipótesis adoptada resultan cuatro bancos (sensibilidad `3..5`), una lavadora (`1..2`) y tres
puestos de control (`2..4`): 116,5 m², además de los centros.

El lavado presupone 210 s por cesta de cuatro tapas y 0,6 s/pieza de
preparación amortizada (`53,1 s/pieza` equivalente; residencia física `376,827 s` incluyendo
`166,227 s` de espera de formación bajo la hipótesis de llegada regular indicada en la ruta). Su tiempo real, la eficacia de limpieza y el secado
requieren contraste. Con `η = 0,9906` y `A = 0,85`, la única unidad dispone solo de **`+7,1 %` de margen**
(`15,0 s/cesta` o `3,77 s/pieza`), y una desviación al alza en la sensibilidad `0,80×..1,35×` (`[1..2]`)
exigiría una segunda unidad (+49 m²), sin presentarla como selección realizada. La separación de cajas
en la cesta y el acceso de los chorros deben verificarse junto con la receta, no solo por volumen.

### Ampliación del programa de emplazamiento por la tapa

Flujo funcional: recepción común con posición identificada → centro de
tapa → desbarbado → lavado/aclarado/secado → control → protección →
almacenamiento de terminado → expedición. Las retenciones de calidad se
sitúan junto a la detección. Laboratorio, herramientas, redes y residuos
reciben cargas adicionales que deben dimensionarse explícitamente; compartir función no prueba capacidad libre.
La viruta de AC-46000 (`0,2015 kg/pieza`, `~61,1 t/año` sobre `303.461` entradas) conserva su segregación de las otras aleaciones.

Recepción suma las cargas de culata y tapa antes de redondear: 255 s de
culata (incluidos 45 de preparación) y 90,6 s de tapa dan 345,6 s por juego
en `recuento-puestos.json`. El recuento común resulta en seis puestos nominales y siete con pérdidas,
usando el mismo rendimiento. Frente a cinco puestos condicionados para culata
sola, el incremento es de dos puestos: `21 m²` con módulo de `10,5 m²` por
puesto, sin duplicar la recepción de culata. Es una reserva de estudio, no un
encaje validado. **El laboratorio compartido asume una carga adicional de
`15 s/pieza` en CMM (c/20 piezas) y `3 s/pieza` en extracción (c/300 piezas), equivalentes a
`1.264,4 h/año` de CMM y `252,9 h/año` de extracción gravimétrica (`1.517,3 h/año` totales)**;
no es una carga marginal y su absorción junto con culata y cigüeñal no está demostrada sin dotación dedicada.
Ese laboratorio es el bloque `SUP-03` del catálogo de fases. No es un requisito
del emplazamiento: la carga conjunta sigue sin valor, no hay equipo ni dotación,
y no se adoptan los `110–180 m²` ni los `20 °C` de la envolvente preliminar.
La fracción manual utilizable de 0,85 sigue siendo una hipótesis independiente
de la disponibilidad de máquina y no determina una plantilla contractual.
Se propone lavado dedicado; las otras lavadoras conservan su carga y no
se presume capacidad libre ni incompatibilidad química sin ensayo.

Los seis bastidores propuestos para WIP requieren posiciones exclusivas
en SUP-02, sin duplicar ese recinto. Se conserva la propuesta logística de
12 tapas por bastidor de 1,20×1,00 m, tres pisos de cuatro, separadores
sin contacto con la junta, con masa neta de **`~69,4 kg`** por bastidor de entrada
(`5,7822 kg/preforma`) y **`~67,0 kg`** neto terminado (`5,5807 kg/pieza`). Tara, estructura,
altura y estantería permanecen por validar.

La disposición selectiva segrega por posición identificada y permite
compartir filas y columnas entre corrientes. La alternativa de columna
completa por corriente se comprueba aparte: con dos niveles cada corriente
consume 2×techo(bastidores/2) posiciones. No se presume capacidad útil
por fila completa sin asignar las corrientes.

Los vacíos del cálculo existente corresponden al flujo de producto
terminado: el productor usa jornadas de entrega y piezas por bastidor final.
No deben escalarse automáticamente por rechazo interno de preformas ni
aplicar un segundo techo a un número de bastidores ya redondeado. El ciclo
real de retorno sigue pendiente. La hipótesis de rechazo se aplica a las
entradas de las tres familias de forma coherente.

El almacén de terminado de tres familias conserva el presupuesto de
7.023,96 m² (107,4×65,4 m) para 1.607 bastidores por familia: responde a
la demanda buena y a la política de entregas, no al rendimiento interno.
La cobertura de dos jornadas requiere 216 bastidores de preformas y 201
vacíos de terminado por familia: 1.251 posiciones. La disposición de
1.248 queda corta; se presupuesta la de 1.260 y 2.999,22 m². Si se exige
columna vertical exclusiva, se consumen 1.254 posiciones, también cubiertas
por ese presupuesto. El retorno y el encaje deben validarse;
estos presupuestos no permiten cerrar la superficie total de la planta.
El cálculo canónico base reside en `data/fabricacion/resultados/balance-tapa.json`
(disposición nominal de 1.248 posiciones) y el dimensionamiento con la reserva
estadística del modelo binomial extrapolado (1.251 a 1.260 posiciones, 2.999,22 m²)
se conserva en `data/fabricacion/resultados/validacion-tapa.json`, vinculado desde
el programa común. Los encajes históricos de dos familias no validan la ampliación
de tres familias.

### Reserva espacial de CUL-01

Se asigna como hipótesis de proyecto un cuerpo de centro e indexador de
5×4 m. Las bandas explícitas, conservadas del criterio de implantación,
son 1,5 m a cada lado y 2 m delante/detrás. El módulo es **8×8 m = 64 m²**;
no se aplica un multiplicador de superficie ni se atribuye esta caja a
un fabricante. Los resultados de recuento-puestos.json (`data/fabricacion/resultados/recuento-puestos.json`)
dan **2.560 m² para el límite nominal de 40 centros** y **3.072 m² para
48 centros** con las hipótesis propias de preparación, calidad y disponibilidad.
Incluyen cuerpo, acceso, servicio y carga locales. Se cuentan aparte
bancos, lavado, control, almacenes y pasillos troncales. La antigua
referencia espacial MAG no se suma como otro parque de CUL-01.

Esta es la reserva de un bloque, no la superficie total de planta ni una
comprobación de encaje en una nave. Por sí sola ya supera una caja total
de 1.100 m²: no se puede mantener aquella hipótesis de nave para este
programa sin revisar el conjunto de funciones y su implantación. La
simulación estudiará variabilidad, disponibilidad, colas y producción;
no convierte la reserva espacial en una distribución construida.

## Entradas de dimensionamiento para el cigüeñal

La [tabla de recursos del cigüeñal](rutas-fabricacion.md#tiempos-reproducibles-recursos-compartidos-y-sensibilidad)
reúne ocupación, atención manual, unidades y sensibilidad por puesto. Para el
layout se parte de su parque condicionado de 30 unidades. Los registros
de soporte son `ruta-tiempos-ciguenal.json` y `mecanica-ciguenal.json`, en
`data/fabricacion/resultados/`.

Condiciones mecánicas y físicas de implantación para la fase de simulación y selección de máquinas:

- **Carga y reserva condicional:** el torno `OP-20` tiene la mayor utilización estática de este parque condicionado: `55,20 / 56,872 ≈ 97,1 %` para una unidad, frente a `215,80 / (4 × 56,872) ≈ 94,9 %` para el turn-mill. La comparación usa la carga por unidad. `OP-95` permanece fuera de las `30` unidades. Entra una unidad condicional solo si `PC-CIG-6` encuentra `Ra > 0,25 µm` con los diámetros en cota; si el diámetro queda fuera de cota, la pieza no pasa a superacabado. La banda de tiempo está en la [ruta](rutas-fabricacion.md#tiempos-reproducibles-recursos-compartidos-y-sensibilidad) y no consume los `0,30 mm` de rectificado ni duplica el tiempo de `OP-90`.
- **Envolventes geométricas de giro y pieza:** sólido acabado `726,70 × 152 × 160 mm` (`27,69 kg`; entrada forjada `30,413 kg`). El sólido de revolución de la preforma exige volteo mínimo libre de **Ø160 mm** sobre eje principal y **Ø248 mm** sobre ejes excéntricos de muñequilla (`z = ±44 mm`), al que deberá sumarse el voladizo radial de garras y útiles cuando se seleccionen torno y rectificadora.
- **Segregación y manipulación:** virutas y taladrinas ferrosas de acero `42CrMo4 +QT`, vapores/extracción de inducción (`OP-70`), aceite/lodos CBN (`OP-90`) y lavado de alta presión de galerías `CIG-5` (`OP-120`, objetivo `≤ 5 mg` pieza / `≤ 1,5 mg` galerías) permanecen físicamente separados de los circuitos de aluminio de culata y tapa; tras `OP-90` el transporte y almacenamiento intermedio usan cunas no abrasivas sobre apoyos principales.
- **Equilibrado y hornos:** `OP-80` opera por cestas de `36` piezas: el ciclo es `5.040 s/cesta` y su preparación amortizada es `0,6 s/pieza`. Los `6.260,09 s` de serie del registro suman ciclos y preparaciones amortizadas; excluyen espera de formación de cesta y enfriamiento exterior y no son residencia física completa. `OP-130` ejecuta medición bifásica (`≤ 15,0 g·mm/plano`) y corrección radial autorizada (`Ø8–Ø12 mm`) exclusivamente sobre los arcos exteriores `Ø160 mm` de contrapesos (`F017/F027/F055/F065` y `F029/F039/F045/F048`, ligamento `≥ 8 mm` a galerías).

## Forma del flujo y orientación

Se propone **I como esquema inicial** por la claridad de la relación
recepción–producción–expedición. La alternativa **U** merece comparación si el
acceso logístico se concentra en un mismo frente. En ese caso, recepción y
expedición pueden quedar próximas y separadas, y cada familia regresar a su
interfaz de salida. La proximidad no demuestra por sí misma menor recorrido
total ni elimina los cruces.

I y U describen la forma del recorrido. Una U puede estar organizada por
producto, y una I puede contener grupos de recursos paralelos. No se deduce
de su forma el número de máquinas o trabajadores.

| Relación que se compara | I: avance de entrada a salida | U: retorno hacia un mismo frente logístico |
| --- | --- | --- |
| Recepción y expedición | Extremos funcionales distintos; requieren conexión exterior entre ambos o un conjunto logístico que los atienda | Próximas en un frente, con descarga, carga y preparación separadas |
| Familias en paralelo | Secuencias separadas con salida al extremo de liberación | Cada familia necesita su propio retorno; no se propone cruzar aluminio y acero ni líneas distintas para cerrar la U |
| Producto limpio y entrada | La separación entre extremos facilita distinguirlos en el esquema | La proximidad exige resolver entradas, terminado, retornables y esperas sin invadir zonas ajenas |
| Apoyos | Acceso lateral a lo largo de las secuencias; comprobar distancia a operaciones alejadas | La posición interior o exterior de los apoyos debe mantener accesos y retirada de equipos; no se supone que el hueco interior esté disponible |
| Calidad y residuos | Retenciones locales y recogida hacia el borde técnico | Retenciones y recogida deben conservar un acceso que no quede encerrado por los dos brazos |
| Interfaz futura | Conectada al extremo de salida | Conectada al tramo de producto liberado, aunque quede cerca de la entrada |
| Condición que puede favorecer su estudio | Accesos y frente disponible compatibles con el avance entre extremos | Parcela o acceso que concentre la logística en un frente y permita separar entrada y salida |

Se conserva I para representar la primera alternativa y U como contraste.
Sin distancias, unidades de carga, frecuencias y geometría de accesos no se
atribuye menor recorrido, menos transportes ni superioridad económica a
ninguna. Las cajas de 120 × 100 m y 150 × 80 m siguen siendo hipótesis de la
envolvente: este contraste no demuestra el encaje de una I o una U en ellas.

Los esquemas I y U comparan relaciones de recorrido. No sitúan cada puesto,
apoyo o buffer, y de ellos no se deriva un tiempo de transporte ni un número
de medios. El almacén conserva una plantilla geométrica anterior en
`data/emplazamiento/envolvente-planta-preliminar.json`, con estado
`antecedente_distribuido_con_stock_recepcion_950_no_programa_vigente`, que no
representa el programa vigente. Sus coordenadas y superficies no son distancias
de estas alternativas. Sumar los módulos locales ya escritos y los presupuestos
de almacén no demuestra que las cajas de 12.000 m² basten o no basten: los
módulos incluyen sus bandas de servicio, esos presupuestos no cierran la
superficie total y faltan huellas de puestos.

Todavía no puede afirmarse una orientación cardinal óptima porque no hay
parcela elegida. Se propone resolverla por este orden:

1. Situar el frente logístico hacia el acceso de mercancías y el frente de
   personas hacia el acceso peatonal.
2. Mantener las tres familias conectadas a entrada y salida y conservar la
   interfaz futura de productos liberados.
3. Ajustar oficinas, comedor y huecos de iluminación a soleamiento, vistas y
   confort; separar tomas de aire de focos contaminantes según los vientos
   del lugar.

El [IDAE, Guía técnica de aprovechamiento de la luz natural, apartado 4.2.4,
pp. 40–41](https://www.idae.es/sites/default/files/documentos/publicaciones_idae/documentos_10055_gt_aprovechamiento_luz_natural_05_c7e314e8.pdf),
explica que los huecos orientados al norte reciben una iluminación más
constante y menor ganancia solar, mientras que este y oeste pueden recibir
ganancias solares elevadas en verano. Para este caso se propone estudiar luz
difusa en zonas de trabajo y proteger las exposiciones que causen
deslumbramiento o sobrecalentamiento. Es un criterio para fachadas y huecos;
no acredita un eje universal para la nave.

### Marco normativo verificado y pendientes

| Norma / fuente | Origen verificado | Cláusulas y límites clave aplicados al encaje |
| --- | --- | --- |
| `RD 164/2025` (`BOE-A-2025-7190`) | BOE (en vigor `10/05/2025`, deroga `RD 2267/2004`) | Nuevo RSCIEI; sectorización y rociadores para `28.000 m²`, `OP-70` (polímero), `OP-90` (aceite CBN) y `SUP-05-06` pendientes de carga de fuego real |
| `RD 486/1997` (`BOE-A-1997-8669`) | BOE Anexo I.5 | Puertas exteriores `>= 0,80 m`, pasillos `>= 1,00 m` y separación física segura vehículos–peatones (`1,5 / 4,2 / 5,0 m` verificables por evaluación de riesgos) |
| `RD 487/1997` + Guía INSST 2024 | BOE + INSST (Tabla 2) | Tabla 2 orientativa: `15, 20 o 25 kg` según sexo y edad en condiciones ideales; exige manipulación mecánica para cigüeñales (`27,7–30,4 kg > 25 kg`), bandejas de 4 (`57–122 kg`), bastidores y cestas de 36 (`~1.095 kg`), y respalda prever ayuda mecánica como hipótesis preventiva para culatas (`14,2–15,6 kg`, entorno de `15 kg`) |
| `RD 681/2003` + `BASEQUIM 031` | BOE + INSST | Encerramiento, extracción localizada y filtración en origen; clasificación ATEX condicional para finos Al, neblinas aceite CBN y virutas/lodos en `SUP-05-06` |
| `RD 1215/1997` (`BOE-A-1997-17824`) | BOE arts. 2–3 y Anexo II | Mantenimiento en parada y control de energías (`5×4 m` sobre `4,2 m`); restringe cargas suspendidas sobre puestos sin protección |
| `UNE-EN 15620:2022` (`N0070437`) | Visor AENORmás ULE (pp. 17, 26–34) | `X3–X6 = 75 mm`, `Y3 = 75..175 mm` (`100` a `6 m`, `125` a `9 m`), flecha `H/200`, `Z1 >= 100 mm`, giro `Ast + >= 200 mm`, pasillo doble sentido `2·max(carretilla,carga) + 900 mm` (`3,30 m` mín. p/ carga `1,20 m`), protecciones sin invadir pasillo |
| `UNE-EN 15635:2010` | NotebookLM `Normativa-UNE-TFG` (ejemplar en inglés de EN 15635:2008; existe versión española definitiva) | `PRSES` obligatorio (§8.1.1), placas de carga (§8.1.2), inspección visual semanal e inspección experta `<= 12 meses` (§9.4.2), regla `1,0 m` (`3 / 5 / 10 mm`, Verde/Ámbar/Rojo, §9.5), larguero `luz/200` (§9.6), protectores sacrificables |
| `UNE-EN 15512:2021+A1:2024` | NotebookLM `Normativa-UNE-TFG` | `Qpv = 25 %`, `Qph >= 0,5/0,25 kN`, `Apv = 5,0 kN`, impacto puntal no protegido `2,5/1,25 kN` (§6.3.4), `φ_uls >= 1/500` (§9.3.2), `γG=1,3 / γQ=1,4` incl. deformación de losa (Tablas 3–4) |
| `UNE-EN 619:2022` | NotebookLM `Normativa-UNE-TFG` | §4.2.6 protección caída de cargas; §4.10.2 cruce `>= 4 s`; §4.20.8.1–4 `>= 1,0 m` puertas/pasos, `>= 0,5 m` lateral y vertical sobre máquinas/vehículos, `<= 0,2 m/s` puestos |
| `UNE-EN ISO 14122-1/2/3:2017` | NotebookLM `Normativa-UNE-TFG` (BOE-A-2017-4234: *Escaleras, escalas de escalones y guardacuerpos*) | Jerarquía suelo → rampa/escalera → escala (`-1`); `h >= 2.100 mm`, `w >= 800/1.000 mm` (`-2`); `600 <= g+2h <= 660`, barandilla `1.100 mm` desde `> 500 mm`, rodapié `>= 100 mm` (`-3`) |
| `UNE-EN 1398:2010` | NotebookLM `Normativa-UNE-TFG` | Rampas nivelables `<= 12,5 %` (`~7°`), antideslizante, anchura `>= vía + 0,70 m` (mín. `1,25 m`), paneles rígidos antiatrapamiento (`>= 25 mm` labio) y puntal mecánico |
| **`ISO 16232:2018`** + `VDA 19.1` | Catálogo ISO/UNE (`ISO 16232:2018`, sin adopción `UNE-EN ISO` en catálogo UNE consultado), vista previa ANSI/ISO y guía `VDA 19.1` (§4.2.1/§5); **pendiente texto íntegro** | Criterio de blanco en vista previa `<= 10 %` del límite de limpieza requerido; `VDA 19.1` no exige sala limpia `ISO 14644` fija si el blanco cumple. Sin cotejo íntegro no se fijan procedimientos ni blancos por método, y la separación Al/Fe en `SUP-03` se conserva solo como hipótesis preventiva frente a contaminación cruzada |

## Orden de desarrollo y estudio económico

Las rutas y el recuento nominal alimentan la revisión del encaje. El estudio
económico comparará inversión, transformación y coste completo por familia.
La atención del personal depende de las tareas y la automatización: una
máquina no equivale a un operario. Los gastos compartidos se asignarán por
uso, sin imponer un reparto a partes iguales. El coste unitario no bloquea
las relaciones funcionales del esquema conceptual.

## Balance conjunto de referencia

El parque de referencia suma los puestos condicionados ya publicados. Culata y
tapa reúnen `94`: recepción común `7`, centro de culata `48`, banco `6`, lavado
`5`, control final `12`, centro de tapa `8`, banco de tapa `4`, lavado de tapa
`1` y control de tapa `3`. La recepción común entra una vez. El cigüeñal aporta
las `30` de `OP-10` a `OP-140`. El total es `124`. Quedan fuera `OP-95` y la
dotación de los apoyos compartidos.

`TAP-01` sigue en el escenario 0, con `8` centros condicionados y el ciclo
preliminar no liberado. Los escenarios `1`, `2` y `3` permanecen cuantificados
y sin activar.

La separación de circuitos de acero y de aluminio, la filtración dedicada de
aceite y lodos CBN en `OP-90`, los lavados dedicados y las dos recepciones
quedan como están escritos arriba. La central común de fluidos sigue sin
seleccionar. La organización de herramientas, útiles y repuestos es común y la
preparación es específica por familia. El mantenimiento común no fija plantilla.

Los lotes de preparación de `20`, `200` y `1.000`, con la agrupación por caso
ya usada en el recuento, se conservan. El balance sigue condicionado. Los
antecedentes de `45` y de `50` centros no sustituyen los `48` del centro de
culata.

La extracción de `SUP-03` se adopta como hipótesis de diseño dedicada por
corriente, aluminio frente a acero, sin número de equipos. El uso compartido
no queda autorizado. La compatibilidad física, por segregación o por limpieza
y blanco, sigue sin verificar.

## Decisiones y datos pendientes

**Decisiones del caso que se conservan:** alcance, materiales y condición de
entrada de culata, tapa y cigüeñal (`42CrMo4 +QT`), y exclusión del montaje del
motor. Las tres familias disponen de ruta desarrollada y recuento de puestos
reproducible (`recuento-puestos.json` para culata y tapa; `ruta-tiempos-ciguenal.json`
para los `26` nominales / `30` condicionados `[24..38]` de `OP-10..OP-140`).
Sus documentos dueños están enlazados en las [rutas](rutas-fabricacion.md#base-del-caso).
**Propuesta de layout:** tres flujos separados por familia (con segregación de
aluminio y acero), I inicial, U como contraste, apoyos comunes condicionados y
frentes logístico, público y de servicio diferenciados. **Supuesto espacial:**
la envolvente provisional, sin superficie definitiva asignada por área ni simulación
de planta cerrada.

| Pendiente | Qué debe resolver | Qué puede cambiar |
| --- | --- | --- |
| Central de fluidos y laboratorio `SUP-03` | Selección de la central; carga conjunta, equipo y dotación del laboratorio | La separación de circuitos, lavados y recepciones ya está fijada. La central sigue sin seleccionar. La carga conjunta no tiene valor. Los lotes de auditoría sin cifra están en las [rutas](rutas-fabricacion.md#controles-apoyos-auxiliares-cmm-y-extracción-y-puertas-de-liberación) |
| Parcela y accesos | Frentes utilizables, maniobras, puertas, itinerarios peatonales y acceso de servicio | I/U, giro de la caja y posición de oficinas y áreas sociales |
| Soleamiento y condiciones del lugar | Orientación de huecos, protección solar y relación de tomas de aire con focos y vientos | Fachadas, recintos sensibles y frente de servicio; sigue abierto el norte del esquema |
| Encaje del mismo programa en las dos cajas | Medir recorridos, cruces y acceso a equipos sin duplicar superficies | Forma y dimensiones de la nave; no se conservará la caja a costa de omitir funciones |

Los pendientes propios de cada operación y de calidad se detallan en las
rutas. Siguen pendientes la comprobación de capacidad industrial y el cálculo de
consumos y costes para incorporar el layout a la comparación de emplazamientos.

## Fuentes y alcance de la consulta

Las fuentes utilizadas y sus localizadores están en
fuentes.json (`data/distribucion-planta/fuentes/fuentes.json`). El marco
normativo verificado (`6` documentos BOE/INSST, `8` normas UNE/EN/ISO y la
ficha/vista previa de `ISO 16232:2018` + `VDA 19.1`, pendiente de texto íntegro)
reside en `data/distribucion-planta/fuentes/normativa-implantacion-iu.json`.

El contraste técnico adicional de las rutas se documenta en
[rutas preliminares](rutas-fabricacion.md#fuentes-y-límites).
Estos documentos de trabajo y el esquema no modifican por sí solos la memoria.
