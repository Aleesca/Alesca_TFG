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

<!-- recuento-puestos:inicio -->
| Puesto | Operaciones | Residencia equivalente, s/pieza | Unidades iguales |
| --- | --- | ---: | ---: |
| Recepción común de culata, cigüeñal y tapa | CUL-R, CIG-R, TAP-R | 510,600 | 8 |
| Centro de culata | CUL-01.1, CUL-01.2, CUL-01.3, CUL-01.4, CUL-01.5G, CUL-01.5C | 2534,874 | 38 |
| Banco de desbarbado de culata | CUL-02 | 280,000 | 5 |
| Lavado de culata | CUL-03 | 170,000 | 3 |
| Control final de culata | CUL-04 | 660,000 | 10 |
| Torno de extremos | CIG-01, CIG-02E | 891,376 | 14 |
| Torno de CIG-02A (apoyos) | CIG-02A | 457,069 | 7 |
| Torno excéntrico | CIG-02M | 5973,833 | 89 |
| Centro de taladrado | CIG-02T | 461,754 | 7 |
| Banco de conductos | CIG-02D | 1014,133 | 15 |
| Inducción, sin R | CIG-03 | 807,914 | 12 |
| Rectificadora orbital | CIG-04 | 971,540 | 15 |
| Equilibradora | CIG-05 | 499,266 | 8 |
| Lavado de cigüeñal (lote de seis) | CIG-06 | 33,667 | 1 |
| Control final de cigüeñal | CIG-07 | 540,000 | 8 |
| Centro de tapa | TAP-01 (ciclo preliminar condicionado) | 443,272 | 7 |
| Banco de desbarbado de tapa | TAP-02 | 192,295 | 3 |
| Lavado de tapa (lote de cuatro) | TAP-03 | 53,100 | 1 |
| Control y protección de tapa | TAP-04 | 135,600 | 3 |
<!-- recuento-puestos:fin -->

Cada unidad del centro de tapa hace mandrinado y planeado; su residencia
usa el ciclo repetitivo preliminar y la preparación amortizada de la ruta.
Las once filas anteriores quedan como antecedente del subtotal. CIG-02A se
cuenta aparte del torno excéntrico y no hereda su envolvente M-R1.
Los controles auxiliares de cada operación ya están en su residencia;
las filas de control final cuentan CUL-04, CIG-07 y TAP-04; esta última
incluye la protección y salida de tapa.

El recuento anterior es la referencia nominal del centro de culata.
La sensibilidad elegida de disponibilidad 0,85 y salida buena 0,98
(factor 0,833, sin presentarlo como OEE medido) da **45 centros**.
El centro funcional es vertical con indexador A paralelo a la longitud
de culata: acceso superior y orientación +90°/−90° para laterales, más
las posiciones de las guías/cajas en su amarre invertido. Se reservan
recorridos de 900×650×800 mm, mesa útil de 700 mm y giro libre Ø450 mm;
no se selecciona una configuración comercial a partir del comparador.

### Balance condicionado de la tapa

La tapa utiliza el programa existente: 300.000 piezas buenas/año, con
sensibilidades 240.000 y 360.000, calendario 2025, tres turnos nominales de
ocho horas, sin fines de semana y cierre BASE del 1 al 21 de agosto.
Los festivos ya están incorporados en las aperturas por emplazamiento;
no descontarlos de nuevo.

El balance canónico `data/fabricacion/resultados/balance-tapa.json`,
reproducible con `scripts/calcular_balance_tapa.py`, aplica como sensibilidad
0,85 de disponibilidad y 0,98 de salida buena. El ciclo repetitivo de
442,072 s más 1,2 s de preparación amortizada da **siete centros nominales
u ocho con pérdidas** en V300000. Cinco centros solo cubrían el subtotal
anterior de 228,85 s y no se adoptan como dotación de esta ruta.

Se reserva como presupuesto espacial cuerpo de centro y cuna de 5×4 m,
con 1,5 m por lateral y 2 m delante/detrás: módulo 8×8=64 m², **512 m²
para ocho centros**. La caja es una elección conservadora de proyecto
para los recorridos y accesos, no una dimensión de catálogo ni la copia
de una máquina de culata seleccionada. Se descarta el cuerpo inicial
3,5×3 m como fundamento de encaje sin comparador suficiente.

Los 324 s manuales del centro representan cinco equivalentes por turno
si se usa toda la apertura y la sobreproducción por calidad. Una fracción
manual utilizable independiente de 0,85 eleva esa reserva a seis. Para la
ruta de tapa completa, con operaciones finales, preparación y las cargas
de auditoría presupuestadas como manuales, resultan 14 equivalentes por
turno bajo ese margen. Es carga de cobertura; no plantilla contractual ni
asignación demostrada de atención simultánea. No se reutiliza la
disponibilidad de máquina como si midiera rendimiento del personal.

Entre los recursos dedicados, el centro es el cuello de botella del
escenario V300000: ocho centros admiten 451,020 s/pieza frente a 443,272 s
presupuestados. El margen es solo 7,748 s/pieza; superar esa cifra obliga
a un noveno centro (+64 m²), antes de considerar otras alternativas de
organización. No se certifica producción sin resolver las condiciones
de envolvente y método indicadas en la ruta.

Flujo propuesto: recepción común con posición segregada de tapa → centro
de tapa → banco de desbarbado → lavado/aclarado/secado → control → protección
y almacenamiento de terminado → expedición. Las retenciones de calidad
se ubican junto a la detección; no atraviesan el flujo de liberadas.
La preparación de herramientas y útiles abastece lateralmente al centro.

La configuración funcional usa cuna a 8°, recorridos 800×700×500 mm y
mesa para pieza y útil, pendientes de confrontar con el conjunto completo;
28 kW y 18.000 min⁻¹ son una referencia funcional, no una máquina comercial
seleccionada. Recepción,
laboratorio, cuarentena, redes y gestión de residuos pueden compartir
función, pero deben recibir la carga adicional antes de considerarse
capacidad disponible. No se suma una segunda superficie completa de esos
servicios. Se mantiene segregada la viruta de AC-46000 de las otras aleaciones.

El presupuesto de operaciones finales de la [ruta de tapa](rutas-fabricacion.md#alcance-del-subtotal-y-operaciones-de-salida-de-la-tapa)
permite reservar, en V300000 y con las pérdidas supuestas, cuatro bancos
de desbarbado de 9 m², una lavadora de 49 m² y tres puestos de control/protección
de 10,5 m²: **116,5 m² adicionales dedicados**, antes de centros, almacenes
y circulación general. Los módulos son reservas de proyecto: banco 3×3 m;
lavadora cuerpo reservado 4×3 m más 1,5 m a cada lado y 2 m delante/detrás,
7×7 m; control 3,5×3 m con posición de retención local. No acreditan una
implantación comercial. El comparador NOYEN de la ruta justifica revisar
al alza el cuerpo 3×2,5 m inicialmente propuesto para lavado.

Recepción se dimensiona sumando antes del techo los 420 s de las otras
familias y 90,6 s de tapa, incluida su preparación amortizada. La carga
común pasa a 510,6 s por juego de familias: en V300000 son ocho puestos
nominales frente a siete, o diez frente a ocho bajo pérdidas. Se reserva
solo el incremento: 10,5 o 21 m² con ese módulo, sin añadir una recepción
completa de tapa. Las auditorías de laboratorio reciben cargas marginales
de 15 s/pieza en CMM y 3 s/pieza en extracción; su absorción sigue sin
demostrarse. La disponibilidad de máquina no es disponibilidad del personal:
el balance declara por separado una fracción de tiempo manual utilizable
de 0,85, también hipotética, sin deducir una plantilla contractual.

Se propone lavado dedicado a tapa: las lavadoras de culata y cigüeñal
conservan su carga existente. No se afirma incompatibilidad química sin
ensayo ni se utiliza su capacidad como si estuviera vacante. El montaje
de cuatro tapas y el ciclo de 210 s son hipótesis que deben validarse.

### Ampliación del programa de emplazamiento por la tapa

El programa incorpora una reserva preliminar `PROD-TAP` de **628,5 m²**:
512 de centros y 116,5 de operaciones finales. Añade 21 m² marginales
de recepción en el escenario con pérdidas, sin duplicar su bloque común.
Las bandas locales ya están en los módulos; no volver a multiplicarlas
como circulación general. Se reservan seis posiciones de bastidor en WIP
de SUP-02 (dos antes del centro, dos para el lote de lavado y dos de
reserva). Su encaje usa posiciones exclusivas dentro del bloque común,
sin presumir que una posición esté libre ni sumar otro recinto completo.

Como hipótesis logística se conserva el estándar de 12 piezas/bastidor
de 1,20×1,00 m, sin adoptar la variante de 24 tapas. Se estudian tres
pisos de cuatro tapas, con separadores que apoyen en superficies
conservadas y protejan la junta; deben verificarse tara, altura, geometría
y carga de estantería. La masa neta de 12 tapas es aproximadamente 67 kg;
esa masa no demuestra capacidad geométrica ni apilabilidad del retornable.

El cálculo reutiliza la política de entregas continuadas durante cierre,
reserva más dos reposiciones, tres niveles de terminado, dos de entrada
y vacíos y pasillos de 4,2 m. Para V300000 incorpora 1.607 bastidores de
terminado, 213 de preformas y 201 vacíos de tapa. Recalcula la disposición
conjunta en lugar de sumar un almacén aislado:

- Terminado de tres familias: **7.023,96 m²**, incremento de **2.212,90 m²**.
- Entrada y vacíos con seis corrientes segregadas por posición: **2.952,00 m²**,
  incremento de **866,28 m²**.

Las dimensiones resultantes son 107,4×65,4 m y 65,6×45,0 m, respectivamente.
El incremento conjunto de funciones productivas, recepción y almacenamiento
es **3.728,68 m²** en este presupuesto. No es una nueva superficie total
de planta: no vuelve a sumar laboratorios, herramientas, fluidos, oficinas
o pasillos troncales. Sus cargas marginales y el encaje geométrico de los
bloques ampliados deben comprobarse antes de declarar apta una parcela.
La cobertura de preformas conserva el contrato anterior de piezas buenas
equivalentes; no demuestra suministro suficiente ante rechazo de fundición.

La validación de sensibilidad al rendimiento detecta una consecuencia
concreta: aplicando 0,98 a la entrada de tapa, dos jornadas con 235 días
de apertura requieren 2.606 preformas, es decir, 218 bastidores frente
a los 213 del caso de piezas buenas equivalentes. Escalar también los
vacíos de tapa como sensibilidad conservadora da 206 bastidores. Con
las cuatro corrientes anteriores conservadas, la carga conjunta es de
1.252 posiciones frente a las 1.248 de la disposición anterior: faltan
cuatro. La disposición recalculada reserva 2.999,22 m² y 1.260 posiciones,
47,22 m² adicionales al caso de tres familias sin ese rechazo.
Este caso se conserva en `data/fabricacion/resultados/validacion-tapa.json`;
no demuestra rendimiento real de fundición ni ciclo de retorno de vacíos,
ni sustituye silenciosamente el caso base. Su adopción exige mantener
coherentes suministro, calidad y retornables de las tres familias.

El anexo canónico de ampliación está en `/ampliacion_almacenamiento_V300000`
del balance de tapa. La envolvente histórica de dos familias se conserva
como antecedente; su plano no representa la ampliación hasta que se
redibujen esos bloques. El presupuesto permite trasladar la tapa al
emplazamiento sin presentar el encaje físico como ya validado.

### Reserva espacial de CUL-01

Se asigna como hipótesis de proyecto un cuerpo de centro e indexador de
5×4 m. Las bandas explícitas, conservadas del criterio de implantación,
son 1,5 m a cada lado y 2 m delante/detrás. El módulo es **8×8 m = 64 m²**;
no se aplica un multiplicador de superficie ni se atribuye esta caja a
un fabricante. Los resultados de recuento-puestos.json (`data/fabricacion/resultados/recuento-puestos.json`)
dan **2.432 m² para 38 centros**, o **2.880 m² para la sensibilidad de 45**.
Incluyen cuerpo, acceso, servicio y carga locales. Se cuentan aparte
bancos, lavado, control, almacenes y pasillos troncales. La antigua
referencia espacial MAG no se suma como otro parque de CUL-01.

Esta es la reserva de un bloque, no la superficie total de planta ni una
comprobación de encaje en una nave. Por sí sola ya supera una caja total
de 1.100 m²: no se puede mantener aquella hipótesis de nave para este
programa sin revisar el conjunto de funciones y su implantación. La
simulación estudiará variabilidad, disponibilidad, colas y producción;
no convierte la reserva espacial en una distribución construida.

CIG-02M consume **5.973,833 s hasta Ø60,6 mm**, sin el antecedente axial ni el acabado
a Ø60,0 mm. Su tiempo adoptable sigue vacío.

La inducción cuenta 807,914 s **sin R**. La [ruta térmica](rutas-fabricacion.md#datos-del-baño-y-del-horno)
conserva **R de estudio = 26.664,863 s**, suma de carga, calentamiento,
permanencia, enfriamiento exterior y descarga para una pieza. No se añade
íntegro a la máquina de inducción ni se convierte en número de hornos:
no es su ocupación, y la carga compartida sigue sin adoptarse. El resultado
mantiene los cinco tramos y el número de hornos sin determinar.

El lavado de cigüeñal usa 202 s por ciclo de seis, es decir, 202/6 s por
pieza antes de redondear. El lote no significa seis lavadoras. No se añade
la espera de formación de lote, cuyo intervalo de llegada no está fijado.
La tapa tiene recepción compartida y lavado, desbarbado y control/protección
presupuestados en su ruta preliminar. Su ampliación espacial y las
condiciones de validación están en el apartado de tapa de este documento.

Este es un **recuento nominal con residencias de estudio**, sin preparación
amortizada, pérdidas de disponibilidad, velocidad o rechazo. Supone que las
300.000 piezas procesadas son buenas; no acredita esa producción. Preparación,
pérdidas y los términos abiertos deberán incorporarse al dimensionamiento
industrial. La reserva espacial de CUL-01 se calcula arriba; las demás funciones
conservan sus propios alcances y no se convierten en una planta completa.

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
