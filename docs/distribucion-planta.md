# Propuesta de organización espacial de la planta

Esta propuesta organiza el mecanizado y el control de culatas y cigüeñales,
sus almacenes y sus servicios. Conserva una conexión futura con montaje y
ensayo del motor, que quedan fuera del desarrollo de esta fase. No incluye
gimnasio, dimensionado de espacios o dotación industrial ni detalle de
instalaciones contra incendios. Es una propuesta de relaciones entre áreas; no fija una
implantación aprobada ni sustituye la elección del emplazamiento.

Las [rutas preliminares](rutas-fabricacion.md) desarrollan las precedencias,
los controles, las esperas y las decisiones de calidad de cada familia.
La tapa se incorpora como puesto propio de mecanizado y en el recuento;
su montaje sobre la culata queda fuera. Los recorridos iniciales de culata
y cigüeñal se conservan como esquema de esas dos familias.
El [esquema consultable](../data/distribucion-planta/resultados/esquema-general.html)
reúne los bloques y los dos diagramas de recorrido.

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

Se propone una **distribución por familias de producto**, con un flujo para
culatas y otro para cigüeñales, y servicios de apoyo compartidos donde resulte
conveniente. Dentro de cada familia, los puestos seguirán la secuencia de sus
operaciones. Las rutas fijan el orden de estudio, las transferencias de
amarre y los controles de parada. Siguen abiertos los equipos, los tiempos
y la implantación.

La búsqueda con Exa encontró precedentes que apoyan estudiar esta arquitectura:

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
las dos familias en paralelo. Se distinguen cuatro relaciones principales:

1. **Entrada de materiales:** descarga, recepción, identificación, comprobación
   y liberación; después, almacenamiento de preformas por familia.
2. **Transformación:** producción de culatas y producción de cigüeñales, con
   lavado y controles donde los requiera cada ruta.
3. **Salida:** liberación del producto, protección y embalaje, almacén de
   producto terminado y preparación de expediciones.
4. **Personas y apoyo:** acceso público y de personal separado del movimiento
   de mercancías; servicios técnicos conectados con ambas familias.

El esquema es funcional y se puede girar o adaptar a la parcela. Su dibujo no
representa norte geográfico ni proporciones de superficie.

| Área | Ubicación relativa propuesta | Relación que interesa conservar |
| --- | --- | --- |
| Recepción de materiales | En el extremo de entrada del flujo industrial, junto al acceso de mercancías | Conectar descarga, comprobación y almacén de preformas sin atravesar producto terminado |
| Preformas y suministros | Entre recepción y entradas de las dos familias | Posiciones identificadas por familia y estado; abastecimiento sencillo a producción |
| Retornables | Próximos a recepción y a la devolución al transporte | Recorrido propio de inspección y acondicionamiento; separar vacíos de piezas disponibles |
| Producción de culatas | Un bloque longitudinal propio | Secuencia coherente y accesos a herramientas, mantenimiento y controles |
| Producción de cigüeñales | Bloque paralelo al anterior | Mantener su ruta independiente y la recogida de residuos correspondiente |
| Lavado y control de liberación | En cada ruta, próximos a su salida cuando se trate del lavado o control final | Proteger la pieza limpia antes de almacenarla o expedirla; no duplicar controles integrados |
| Metrología y calidad | Próximas a ambas familias, en un recinto protegido | Reducir desplazamientos de muestras y alejar la medición de vibraciones, suciedad y perturbaciones térmicas |
| No conformes y cuarentena | Posiciones controladas junto al punto donde se detecta el material | Separar estados de calidad; impedir que se consuma o expida material pendiente de decisión |
| Producto terminado | Después de la liberación y junto a expedición | Distinguir almacenamiento de preparación de pedidos y carga |
| Expedición | En el extremo de salida, conectada al acceso logístico | Evitar el retorno de piezas terminadas a través del mecanizado |
| Herramientas, útiles y repuestos | En una posición accesible desde las dos familias | Apoyar producción sin ocupar sus recorridos de material |
| Mantenimiento | Próximo a ambas familias y con conexión a un acceso de servicio | Facilitar intervenciones y retirada de componentes o equipos |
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
Tampoco obliga a que las dos familias compartan lavado, controles o fluidos:
esa posibilidad se evaluará al desarrollar sus procesos.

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
    A --> G[Cigüeñal: mecanizado, inducción, rectificado, equilibrado, lavado y control]
    C --> P[Producto liberado, protección y almacén]
    G --> P
    P --> E[Expedición]
    P -. Interfaz futura .-> F[Montaje y ensayo fuera de esta fase]
    T[Herramientas, mantenimiento y salas técnicas] -. Apoyo .-> C
    T -. Apoyo .-> G
    C -. Muestras .-> Q[Calidad y metrología protegida]
    G -. Muestras .-> Q
    C -. Corrientes segregadas .-> W[Virutas, fluidos y residuos: borde de servicio]
    G -. Corrientes segregadas .-> W
    V[Acceso público] --> O[Recepción de visitas, oficinas y despachos]
    H[Acceso de personal] --> S[Vestuarios, aseos, comedor y primeros auxilios]
    S -. Circulación peatonal y accesos controlados .-> C
    S -. Circulación peatonal y accesos controlados .-> G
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
Metrología debe ser accesible desde ambas familias, aunque su protección puede
exigir separación física. Herramientas y mantenimiento necesitan acceso a las
operaciones, sin convertir la circulación de producto en zona de intervención.

Los cruces a evitar son descarga–acceso peatonal, expedición–entrada de
preformas, residuos–producto limpio y retirada de equipos–circulación habitual.
También se evitará que un retorno de calidad atraviese otra familia. Donde
la implantación obligue a cruzar, el plano posterior deberá identificar el
punto y su tratamiento; el esquema no acredita que esos cruces estén resueltos.

## Apoyos compartidos y efectos de las rutas

Las rutas conservan dos flujos productivos. Compartir una función auxiliar no
convierte máquinas de funciones distintas en recursos intercambiables.

| Función | Propuesta para este paso | Condición o efecto sobre los bloques |
| --- | --- | --- |
| Recepción, expedición y administración logística | Servicios comunes con posiciones diferenciadas por familia y estado | Entrada y salida pueden pertenecer a un mismo conjunto logístico; deben tener recorridos y zonas de preparación distinguibles |
| Metrología, auditorías y gestión de calidad | Apoyo común protegido; controles de proceso junto a su operación | El transporte de muestras no obliga a llevar cada pieza al laboratorio; los controles integrados se contabilizan una sola vez |
| Herramientas, útiles, repuestos y mantenimiento | Organización común, con preparación específica por familia | Comprobar demanda de atención y acceso de intervención; no se fija plantilla ni se presupone que todos los útiles sean comunes |
| Lavado final | Conservar las líneas dedicadas ya aceptadas: individual para culata y por lotes para cigüeñal | No fusionarlas por proximidad. El lavado por lotes introduce una espera candidata de formación de lote y una descarga agrupada antes del control |
| Limpieza de conductos | Incluir la limpieza interior en la función de lavado y su comprobación antes de liberar | Resolver accesos y método para los conductos aprobados; no dar por limpia la pieza solo por lavar su exterior ni asignar una estación nueva |
| Inducción y rectificado del cigüeñal | Permanecen en su ruta, con refrigeración y controles asociados | La inducción precede al rectificado final; se necesita relación con el borde técnico, sin enviar la pieza a la familia de culata |
| Electricidad, aire, refrigeración, fluidos y filtración | Estudiar redes comunes y auxiliares locales por separado | La compatibilidad de fluidos, contaminación, cargas y mantenimiento decide qué se centraliza; todavía no se selecciona una central de fluidos común |
| Virutas, residuos, retornables y cuarentena | Gestión común, con segregación física e identificación | Aluminio, acero, corrientes de fluidos y estados de calidad conservan su separación; la cuarentena puede estar distribuida junto a los puntos de detección |
| Servicios al personal y oficinas | Bloque común ligado a accesos peatonales | La relación con ambas familias se realiza por circulación protegida y accesos controlados |

El contraste de rutas añade al esquema inicial la inducción y sus controles,
las esperas de formación de lote de lavado del cigüeñal y las retenciones de
calidad. En culata no aparece una estación de instalación de asientos o guías.
No resulta necesario unir las familias mediante una operación productiva
común para representar estas relaciones. Esto mantiene la hipótesis de dos
flujos como alternativa de trabajo, sin acreditar su rendimiento.

## Puestos de las rutas

Las [rutas](rutas-fabricacion.md) nombran los puestos que hay que poder
colocar. El recuento de estudio que sigue calcula cuántas unidades iguales
requiere cada puesto. No añade transporte, carga o descarga a las
residencias ya escritas ni elige marca.

El torno excéntrico de muñequillas es un solo puesto. Para dibujarlo se usa
la [envolvente funcional de CIG-02M](rutas-fabricacion.md#desarrollo-pendiente-del-montaje-excéntrico-cig-02m),
con la estación M-R1 y la brida medidas. Esa definición no selecciona un torno comercial.

Los demás puestos entran con la función que su fila ya tiene. Esa fila no
fija una caja de puesto. Un comparador comercial no es esa caja ni una
máquina seleccionada.

| Puesto | Función ya escrita en la ruta | Envolvente para el dibujo |
| --- | --- | --- |
| Centro de culata | Mecanizado del cuerpo, de CUL-01.1 a CUL-01.5 | La fila no fija caja de puesto. El VF-4SS es comparador |
| Centro de tapa | Mandrinado y planeado en un solo centro de mecanizado universal de 28 kW y 18.000 1/min | La ruta no fija caja de puesto. Cabezal, barras y fresa trabajan en ese centro; no se añade mandrinadora |
| Torno de extremos | CIG-01 y CIG-02E | La fila no fija caja de puesto. El ST-30LY es comparador de extremos y no mecaniza las muñequillas |
| Torno excéntrico | CIG-02M, muñequillas con la estación M-R1 | [Envolvente CIG-02M](rutas-fabricacion.md#desarrollo-pendiente-del-montaje-excéntrico-cig-02m) |
| Centro de taladrado | CIG-02T | La fila no fija caja de puesto |
| Banco de conductos | CIG-02D | La fila no fija caja de puesto |
| Inducción | CIG-03 | La fila no fija caja de puesto. Ninguna ficha queda seleccionada |
| Rectificadora orbital | CIG-04 | La fila no fija caja de puesto. Ø650 mm es la muela |
| Equilibradora | CIG-05 | La fila no fija caja de puesto |
| Lavado | CUL-03 en la culata, cámara individual; CIG-06 en el cigüeñal, lote de seis | La fila no fija la cifra de la caja. EcoCflex 3L y PowerJet 960 son comparadores |

## Recuento nominal de puestos

El recuento incorpora la [ruta nominal de culata](rutas-fabricacion.md#culata),
con la preforma PF-CUL-J, las huellas funcionales completas y el plato
funcional Ø63. No consume el desahogo del escenario anterior.

Se calculan unidades iguales de cada puesto para **300.000 piezas buenas
al año de culata, de cigüeñal y de tapa**. La apertura BASE ya documentada
en cadencia-objetivo.json (`data/emplazamiento/resultados/cadencia-objetivo.json`)
es de 5.640–5.664 h/año: tres turnos nominales de ocho horas. Se usa como
referencia común la menor apertura, **5.640 h/año**, equivalente a
**67,68 s por pieza buena objetivo**. Esta elección no selecciona municipio
ni modifica el estudio de emplazamiento.

Para cada puesto se suma la residencia de las operaciones que lo ocupan y
se divide entre las piezas simultáneas de su ciclo. El número es
`techo(300.000 × residencia equivalente / (5.640 × 3.600))`.
Se suman antes del redondeo las dos operaciones del torno de extremos y
las tres recepciones del recurso común. En bancos y control, «unidades»
significa puestos equivalentes; no número de operarios.

La fila de equilibrado consume el [recorrido de estudio](rutas-fabricacion.md#secuencia-de-cig-01cig-02-y-controles-posteriores)
para los cuatro bolsillos con la fresa comercial Ø4 de estudio y avance
supuesto; no acredita el acceso del conjunto ni un ciclo medido.

<!-- recuento-puestos:inicio -->
| Puesto | Operaciones | Residencia equivalente, s/pieza | Límite nominal | Hipótesis calidad y disponibilidad |
| --- | --- | ---: | ---: | ---: |
| Recepción común de culata, cigüeñal y tapa | CUL-R, CIG-R, TAP-R | 510,600 | 8 | 9 |
| Centro de culata | CUL-01.1, CUL-01.2, CUL-01.3, CUL-01.4, CUL-01.5G, CUL-01.5C | 2534,874 | 38 | 45 |
| Banco de desbarbado de culata | CUL-02 | 280,000 | 5 | 5 |
| Lavado de culata | CUL-03 | 170,000 | 3 | 3 |
| Control final de culata | CUL-04 | 660,000 | 10 | 12 |
| Torno de extremos | CIG-01, CIG-02E | 1053,739 | 16 | 19 |
| Torno de CIG-02A (apoyos) | CIG-02A | 457,069 | 7 | 9 |
| Torno excéntrico | CIG-02M | 6736,345 | 100 | 119 |
| Centro de taladrado | CIG-02T | 461,754 | 7 | 9 |
| Banco de conductos | CIG-02D | 1014,133 | 15 | 18 |
| Inducción, sin R | CIG-03 | 807,914 | 12 | 15 |
| Rectificadora orbital | CIG-04 | 971,540 | 15 | 18 |
| Equilibradora | CIG-05 | 445,176 | 7 | 8 |
| Lavado de cigüeñal (lote de seis) | CIG-06 | 33,667 | 1 | 1 |
| Control final de cigüeñal | CIG-07 | 540,000 | 8 | 10 |
| Centro de tapa | TAP-01 (ciclo preliminar condicionado) | 443,272 | 7 | 8 |
| Banco de desbarbado de tapa | TAP-02 | 192,295 | 3 | 4 |
| Lavado de tapa (lote de cuatro) | TAP-03 | 53,100 | 1 | 1 |
| Control y protección de tapa | TAP-04 | 135,600 | 3 | 3 |
<!-- recuento-puestos:fin -->

Cada unidad del centro de tapa hace mandrinado y planeado; su residencia
usa el ciclo repetitivo preliminar y la preparación amortizada de la ruta.
Las once filas anteriores quedan como antecedente del subtotal. CIG-02A se
cuenta aparte del torno excéntrico y no hereda su envolvente M-R1.
Los controles auxiliares de cada operación ya están en su residencia;
las filas de control final cuentan CUL-04, CIG-07 y TAP-04; esta última
incluye la protección y salida de tapa.

El recuento anterior es la referencia nominal del centro de culata.
La hipótesis propia de calidad es η = 0,9906, extrapolada del caso Toyota
por decisión del alumno. Con disponibilidad 0,85 de estudio, el centro de
culata requiere 45 unidades y 2.880 m² de módulo local.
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

Se conserva el ciclo preliminar de tapa de 442,072 s y la preparación de
1.200 s por campaña de 1.000 piezas: 443,272 s de ocupación por entrada.
La dotación para entregar 300.000 buenas depende de las entradas que
resulte necesario procesar: 303.461 por familia con reserva binomial.
Los nominales de la tabla
son límites inferiores de carga; no constituyen una adopción de éxito 1.
El balance revisado da ocho centros de tapa (512 m²), con 11,703 s por pieza
de margen respecto del ciclo presupuestado y cinco equivalentes manuales
del centro sin margen personal. No acredita atención simultánea ni plantilla.

El recurso funcional sigue siendo un centro con cuna a 8°, recorridos de
800×700×500 mm y mesa para pieza y útil. Su módulo reservado es 8×8=64 m²:
cuerpo 5×4 m, 1,5 m por lateral y 2 m delante/detrás, como hipótesis de
proyecto. No selecciona una máquina comercial. Los módulos unitarios de
operaciones finales siguen siendo banco 3×3=9 m²; lavado 7×7=49 m²,
con cuerpo 4×3 m y bandas de 1,5/2 m; control y protección 3,5×3=10,5 m².
Con la hipótesis adoptada resultan cuatro bancos, una lavadora y tres
puestos de control: 116,5 m², además de los centros.

El lavado presupone 210 s por cesta de cuatro tapas y 0,6 s/pieza de
preparación amortizada. Su tiempo real, la eficacia de limpieza y el secado
requieren contraste. La anterior unidad calculada con 0,98 tenía solo
13,11 s/cesta de margen: era un escenario frágil, no capacidad demostrada.
La distribución puede estudiar una segunda unidad (+49 m²) sin presentarla
como selección realizada. La separación de cajas en la cesta y el acceso
de los chorros deben verificarse junto con la receta, no solo por volumen.

### Ampliación del programa de emplazamiento por la tapa

Flujo funcional: recepción común con posición identificada → centro de
tapa → desbarbado → lavado/aclarado/secado → control → protección →
almacenamiento de terminado → expedición. Las retenciones de calidad se
sitúan junto a la detección. Laboratorio, herramientas, redes y residuos
reciben cargas marginales; compartir función no prueba capacidad libre.
La viruta de AC-46000 conserva su segregación de las otras aleaciones.

Recepción suma las cargas antes de redondear: 420 s de las otras familias
y 90,6 s de tapa, incluida preparación, dan 510,6 s por juego de familias.
El límite nominal pasa de siete a ocho puestos; la dotación con rechazo
con pérdidas usa el mismo rendimiento en las tres familias. Se reserva
solo el incremento con módulo de 10,5 m²,
sin duplicar recepción. El laboratorio recibe presupuestos marginales de
15 s/pieza en CMM y 3 s/pieza en extracción; su absorción no está demostrada.
La fracción manual utilizable de 0,85 sigue siendo una hipótesis independiente
de la disponibilidad de máquina y no determina una plantilla contractual.
Se propone lavado dedicado; las otras lavadoras conservan su carga y no
se presume capacidad libre ni incompatibilidad química sin ensayo.

Los seis bastidores propuestos para WIP requieren posiciones exclusivas
en SUP-02, sin duplicar ese recinto. Se conserva la propuesta logística de
12 tapas por bastidor de 1,20×1,00 m, tres pisos de cuatro, separadores
sin contacto con la junta y masa neta de unas 67 kg. Tara, estructura,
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
dan **2.432 m² para el límite nominal de 38 centros** y **2.880 m² para
45 centros** con las hipótesis propias de calidad y disponibilidad.
Incluyen cuerpo, acceso, servicio y carga locales. Se cuentan aparte
bancos, lavado, control, almacenes y pasillos troncales. La antigua
referencia espacial MAG no se suma como otro parque de CUL-01.

Esta es la reserva de un bloque, no la superficie total de planta ni una
comprobación de encaje en una nave. Por sí sola ya supera una caja total
de 1.100 m²: no se puede mantener aquella hipótesis de nave para este
programa sin revisar el conjunto de funciones y su implantación. La
simulación estudiará variabilidad, disponibilidad, colas y producción;
no convierte la reserva espacial en una distribución construida.

### Balance condicionado del cigüeñal

El programa de producción exige **300.000 piezas buenas/año de cigüeñal**,
con apertura BASE común de 5.640 h/año (67,68 s por pieza buena). Con la
hipótesis propia de calidad η = 0,9906 y reserva binomial de rechazo, el
proceso requiere alimentar **303.461 preformas forjadas de 42CrMo4 +QT**.
Se adoptan como hipótesis de dimensionamiento de estudio una disponibilidad de
máquina de 0,85 y una fracción de tiempo manual utilizable de 0,85. Este cálculo
no acredita esa producción ni cualifica físicamente los equipos.

El recuento siguiente es una cota de estudio para la cadencia objetivo. En
las operaciones de cigüeñal y culata usa la residencia sin preparación
amortizada; las filas de tapa sí la incluyen. Por ello no representa una
dotación completa ni permite comparar directamente todas las cargas. La ruta
de cigüeñal registra 1.020 s/pieza de preparación amortizada bajo sus hipótesis
de lote; su frecuencia y ocupación efectiva por recurso necesitan revisión,
en particular la preparación de lavado. El recuento debe revisarse antes de
dimensionar la planta con esos tiempos.

Como contraste reproducible, `scripts/comparar_preparacion_ciguenal.py` suma
una sola vez por operación la preparación CIG ya amortizada y la asigna al
recurso de esa operación, suponiendo que ocupa el puesto. Conserva las demás
cargas y el horno R. Con las frecuencias registradas, la preparación añadida
eleva el torno excéntrico de 100 a 102 puestos nominales (119 a 121 con
pérdidas) y el lavado de 1 a 3 (1 a 4 con pérdidas). La recepción compartida
pasa de 8 a 9 (9 a 10 con pérdidas). En particular, los 900 s de lavado se
dividen por seis por la regla actual, no porque se haya establecido que cada
cesta exija una preparación nueva. Este contraste muestra la sensibilidad a
esa hipótesis y no sustituye el recuento base ni establece una campaña real.
Las frecuencias, el contenido y la ocupación de las preparaciones deben
definirse antes de adoptar una dotación que las incluya.

| Puesto | Operación | Residencia equivalente | Límite nominal | Puestos con pérdidas (η=0,9906, D=0,85) |
| --- | --- | ---: | ---: | ---: |
| Recepción común (con culata y tapa) | CUL-R, CIG-R, TAP-R | 510,600 s/juego | 8 | 9 |
| Torno de extremos | CIG-01, CIG-02E | 1.053,739 s/pieza | 16 | 19 |
| Torno de apoyos | CIG-02A | 457,069 s/pieza | 7 | 9 |
| Torno excéntrico | CIG-02M (hasta Ø60,6 mm) | 6.736,345 s/pieza | 100 | 119 |
| Centro de taladrado | CIG-02T | 461,754 s/pieza | 7 | 9 |
| Banco de conductos | CIG-02D | 1.014,133 s/pieza | 15 | 18 |
| Inducción localizada (sin R) | CIG-03 | 807,914 s/pieza | 12 | 15 |
| Rectificadora orbital CBN | CIG-04 | 971,540 s/pieza | 15 | 18 |
| Equilibradora dinámica | CIG-05 | 445,176 s/pieza | 7 | 8 |
| Lavado por lotes (cesta de seis) | CIG-06 | 33,667 s/pieza | 1 | 1 |
| Control final y protección | CIG-07 | 540,000 s/pieza | 8 | 10 |

El **torno excéntrico CIG-02M** presenta la mayor carga unitaria de los
recursos tabulados y requiere 119 puestos con pérdidas en este escenario.
El cuello de botella de la línea no está determinado: faltan, entre otras,
la capacidad efectiva del conjunto térmico y la validación de la ruta.
Su tiempo consume la residencia de estudio de
6.736,345 s del premecanizado hasta Ø60,6 mm a 240 rpm con la envolvente
funcional M-R1, dejando 0,30±0,05 mm radiales de sobreespesor para inducción
y rectificado. Su tiempo adoptable permanece vacío; no se selecciona torno,
no se sube el apriete para compensar déficit de par del corte pesado, no se
toman las rpm sin contrapeso como velocidad admisible y se separa el escenario
de acabado a Ø60,0 mm. La repetibilidad de transferencia y descarga queda
como ensayo físico fuera de este cierre.

La inducción cuenta 807,914 s de ciclo en máquina sin seleccionar ficha comercial.
El revenido en horno conserva el **R de estudio = 26.664,863 s** (suma de carga,
calentamiento, permanencia continua ≥ 3.600 s a 150–180 °C en aire, enfriamiento
exterior y descarga para una pieza). R no es un ciclo medido, no ocupa la máquina
de inducción y no fija el número de hornos.
La ocupación compartida, el lote y la carga efectiva de horno no están definidos;
el número de hornos y la capacidad del conjunto térmico quedan sin determinar.
No se divide R por un lote supuesto ni se suma íntegro a inducción. La presión
de ducha del ejemplo tampoco cualifica el fluido de estudio. El paso desde el
banco de conductos a inducción conserva la
[retención por cobertura interior no demostrada](rutas-fabricacion.md#desarrollo-preliminar-de-desbarbado-y-cig-03-a-cig-06):
los puestos equivalentes calculados no garantizan la continuidad de esa ruta.

El lavado final CIG-06 utiliza 202 s por ciclo para una cesta de seis cigüeñales
(ocupación equivalente 202/6 s = 33,667 s/pieza). Se prevé un puesto de lavado
capaz de absorber la cadencia, sin que una cesta para seis signifique seis lavadoras.

### Integración de la línea de cigüeñal en el emplazamiento

La implantación espacial del cigüeñal estructura el flujo en un recorrido funcional
lineal con separación entre áreas sucias, térmicas y limpias:

1. **Envolvente de CIG-02M y puestos de mecanizado previo:** solo el torno
   excéntrico CIG-02M dispone de envolvente geométrica de dibujo (longitud entre
   platos ≥ 900 mm, volteo sobre bancada mayor que Ø523,555 mm y sobre carro
   ≥ 380 mm, dos anillos Ø180 mm con carcasas Ø240 mm y estación M-R1 con brida
   Ø80 mm). Las demás filas de mecanizado (extremos, apoyos, taladrado profundo
   y bancos de conductos) representan la función sin fijar caja de puesto; una
   ficha de catálogo o comparador no aporta huella instalada ni carga admisible.
   El sector previo requiere canaletas de evacuación de viruta pesada de acero
   42CrMo4, segregada de las corrientes de viruta de fundición y aluminio.
2. **Interfaz de desengrase y zona térmica:** parada de desengrase y secado
   previo para garantizar ausencia total de viruta o refrigerante antes de entrar
   a la zona térmica. Batería de puestos de inducción localizada y hornos de
   revenido con extracción de humos y vahos, separada de las zonas de mecanizado.
3. **Zona de acabado y rectificado CBN:** rectificadoras orbitales CIG-04
   dispuestas en batería con lunetas y microfiltración dedicada de refrigerante,
   sin que la muela Ø650 mm defina por sí sola la huella de la máquina.
4. **Zona de equilibrado y lavado final:** equilibradoras dinámicas (manteniendo
   como requisito conjunto de medida, sujeción y nueva medida, sin asumir que el
   residual calculado sea el valor de liberación) y buffer de formación de lote
   para la lavadora CIG-06. Bajo la hipótesis de cadencia de línea a = 67,68 s
   (tiempo por pieza buena sin variabilidad), la espera teórica de formación
   del lote de seis piezas resultaría 2,5a ≈ 169 s (máximo 5a ≈ 338 s); no se
   fija un intervalo de llegada físico medido.
5. **Zona limpia y expedición:** control tridimensional final CMM y metrología
   de liberación CIG-07, aceitado anticorrosión y carga en bastidores protegidos.

El contraste externo del criterio usa [Cesarotti y otros, diseño de sistemas con OEE](https://doi.org/10.5772/56089):
carga anual dividida entre tiempo disponible por equipo, con las pérdidas
que correspondan. La [OPC Foundation](https://reference.opcfoundation.org/specs/OPC-40501-1/c-2-4)
distingue disponibilidad, efectividad y calidad; ninguna de esas fuentes
justifica introducir un factor universal en este caso. Los factores 0,8–1,5
de las rutas son sensibilidad de duración, no OEE.

El resultado reproducible (`data/fabricacion/resultados/recuento-puestos.json`)
conserva los recuentos por calendario y las huellas de las entradas.
Se recalcula la tabla y el JSON con
`scripts/uv.ps1 run --locked python scripts/calcular_recuento_puestos.py`.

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
| Dos familias | Secuencias en paralelo con salida al extremo de liberación | Cada familia necesita su propio retorno; no se propone cruzar una con la otra para cerrar la U |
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

Todavía no puede afirmarse una orientación cardinal óptima porque no hay
parcela elegida. Se propone resolverla por este orden:

1. Situar el frente logístico hacia el acceso de mercancías y el frente de
   personas hacia el acceso peatonal.
2. Mantener las dos familias conectadas a entrada y salida y conservar la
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

## Orden de desarrollo y estudio económico

Las rutas y el recuento nominal alimentan la revisión del encaje. El estudio
económico comparará inversión, transformación y coste completo por familia.
La atención del personal depende de las tareas y la automatización: una
máquina no equivale a un operario. Los gastos compartidos se asignarán por
uso, sin imponer un reparto a partes iguales. El coste unitario no bloquea
las relaciones funcionales del esquema conceptual.

## Decisiones y datos pendientes

**Decisiones del caso que se conservan:** alcance, materiales y condición de
entrada, exclusión de montaje de culata, inducción del cigüeñal anterior al
rectificado y lavados dedicados. Sus documentos dueños están enlazados en las
[rutas](rutas-fabricacion.md#base-del-caso).
**Propuestas de este paso:** dos flujos por familia, I inicial, U como
contraste, apoyos comunes condicionados y frentes logístico, público y de
servicio diferenciados. **Supuesto espacial:** la envolvente provisional,
sin superficie asignada por área ni comprobación de suficiencia.

| Pendiente | Qué debe resolver | Qué puede cambiar |
| --- | --- | --- |
| Compatibilidad de apoyos | Fluidos, herramientas, metrología, limpieza y necesidades de atención simultánea | Centralización o apoyos locales y separación entre áreas |
| Parcela y accesos | Frentes utilizables, maniobras, puertas, itinerarios peatonales y acceso de servicio | I/U, giro de la caja y posición de oficinas y áreas sociales |
| Soleamiento y condiciones del lugar | Orientación de huecos, protección solar y relación de tomas de aire con focos y vientos | Fachadas, recintos sensibles y frente de servicio; sigue abierto el norte del esquema |
| Encaje del mismo programa en las dos cajas | Medir recorridos, cruces y acceso a equipos sin duplicar superficies | Forma y dimensiones de la nave; no se conservará la caja a costa de omitir funciones |

Los pendientes propios de cada operación y de calidad se detallan en las
rutas. El recuento nominal de puestos no acredita capacidad industrial;
no se han calculado consumos o costes nuevos ni actualizado los resultados
del emplazamiento.

## Fuentes y alcance de la consulta

Las fuentes utilizadas y sus localizadores están en
fuentes.json (`data/distribucion-planta/fuentes/fuentes.json`).

El contraste técnico adicional de las rutas se documenta en
[rutas preliminares](rutas-fabricacion.md#fuentes-y-límites).
Estos documentos de trabajo y el esquema no modifican por sí solos la memoria.
