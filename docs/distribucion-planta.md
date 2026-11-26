# Propuesta de organización espacial de la planta

> **Estado vigente:** **`I-50` comercial** (`204,6 × 116,2 m`, `23.774,52 m²` en
> planta baja / `25.214,52 m²` construidos con `P2+P3` de `SUP-08`, `125`
> puestos base + reserva condicional `OP-95`, `50` centros dedicados `CUL-01`
> `9+21+20`, `6` centros `TAP-01 E1` con ATC, `2` tornos `OP-20`, `5` lavadoras
> `CUL-03`, `4` centros `OP-30–50` comp. `Komatsu GPM320`, almacenes `5N/5N ·
> 3,60 m` bajo `10,0–10,5 m` libres y `14` pares totales de manutención;
> registrado en `data/distribucion-planta/resultados/encaje-comercial.json` y
> [encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html),
> con contraste dinámico en `data/fabricacion/resultados/contraste-manutencion-comercial-iu.json`)
> es la **[configuración interior de referencia cerrada](#decisión-de-configuración-interior-de-referencia-i-50-comercial-frente-a-u-50-comercial)**,
> con **`U-50` comercial** (`193,0 × 125,2 m`, `24.163,60 m²` PB / `25.603,60 m²`
> construidos) como contingencia documentada de parcela compacta. Las tablas y
> encajes de `48` centros compartidos `CUL-01` / `TAP-01 E0` (`8` centros) / `1
> OP-20` / almacenes `3N/2N` / nave bruta de `29.250,00 m²` PB
> (`recuento-puestos.json`, `balance-tapa.json` y `encaje-espacial-iu.json`, más
> [esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html))
> se conservan en este documento únicamente como **antecedentes reproducibles de
> cálculo** y referencia paramétrica previa.

Esta propuesta organiza el mecanizado, el tratamiento térmico local, el
lavado y el control de culatas, tapas de culata y cigüeñales, sus almacenes
y sus servicios. El bloque automático de `recuento-puestos.json` conserva el
desglose reproducible de partida de culata y tapa, mientras que las entradas de
dimensionamiento del cigüeñal (`OP-10..OP-140`) se incorporan desde
`ruta-tiempos-ciguenal.json` en la sección dedicada de este documento. Como
planta externa especializada en la fabricación de estas tres familias, las
piezas liberadas se embalan y expiden desde `ALM-PT` a través de
`SUP-01-07-OP-OUT` hacia la fábrica del cliente, donde se realizan el montaje y
ensayo del motor (sin reserva de interfaz de montaje en planta). No incluye
gimnasio, dotación cerrada de CMM, nómina industrial oficial (pendiente en
[dimensionado de plantilla](dimensionado-plantilla.md)) ni proyecto de detalle
PCI/RSCIEI. La configuración interior `I-50` comercial queda verificada en
geometría, grafo de pasillos y contraste dinámico de manutención con el bloque
social/oficinas de tres plantas (`SUP-08`: `960,00 m²` en planta baja y
`2.400,00 m²` construidos) y la fachada directa de muelles de `ALM-ENT` y
`ALM-PT` incorporados; no fija una implantación definitiva aprobada en parcela ni
sustituye la elección del emplazamiento ni la simulación estocástica de planta y
plantilla.

Las [rutas de fabricación](rutas-fabricacion.md) desarrollan las precedencias,
los controles, las esperas y las decisiones de calidad de culata, tapa y
cigüeñal. La tapa y el cigüeñal entran como familias propias de mecanizado
y recuento de puestos; su montaje conjunto sobre el motor queda fuera. La
línea base comercial compactada (`14.845,43 m²` netos en PB y `16.285,43 m²`
construidos con `P2+P3` de `SUP-08`, huella `23.774,52 m²` PB en `I-50`
comercial) reside en `data/distribucion-planta/resultados/encaje-comercial.json`
y [encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html);
el antecedente paramétrico previo sin compactar (`19.490,18 m²` netos en planta
baja, `20.930,18 m²` construidos y contraste `I` frente a `U` en `29.250,00 m²`
PB / `30.690,00 m²` construidos), junto con el catálogo inicial de cruces y la
matriz Manhattan con paso directo almacén–playa de muelle, se conserva en
`data/distribucion-planta/resultados/encaje-espacial-iu.json` y
[esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html),
apoyados en el marco normativo de
`data/distribucion-planta/fuentes/normativa-implantacion-iu.json`.

## Envolvente provisional de la nave y comprobación de suficiencia

Como antecedente histórico de partida, la fase previa de dos familias comparó
dos cajas de ensayo de una sola planta de **120 × 100 m** y **150 × 80 m**
(**12.000,00 m²** brutos) junto a una plantilla de `10.831,46 m²` en
`data/emplazamiento/envolvente-planta-preliminar.json` (`antecedente_distribuido_con_stock_recepcion_950_no_programa_vigente`).
Con el programa vigente ampliado a tres familias y **300.000 piezas buenas/año
por familia** (`303.461` entradas con `η = 0,9906`), la comprobación cuantitativa
en `encaje-espacial-iu.json` demuestra que **12.000 m² son insuficientes**: los
42 bloques funcionales canónicos suman ya **19.490,18 m² netos en planta baja
antes de pasillos troncales, ramales y corredores peatonales** (`10.023,18 m²`
de almacenes `3N/2N` + `5.901,00 m²` de producción con `OP-95` + `1.104,00 m²` de
playas de muelles + `362,00 m²` de WIP y cuarentenas + `2.100,00 m²` de apoyos
incluyendo `960,00 m²` en PB de `SUP-08`, más `1.440,00 m²` elevados en `P2+P3`
hasta **`20.930,18 m²` construidos netos**).

Para contrastar `I` frente a `U` en igualdad de programa y de huella bruta sin
recortar funciones ni pasillos tras alojar `SUP-08` (`3` plantas) y adosar los
almacenes a su fachada de muelles, se adoptan dos envolventes comunes de
estudio de **29.250,00 m² en planta baja** (**`30.690,00 m²` construidos totales**
incluyendo `1.440,00 m²` de `P2+P3`): **234,0 × 125,0 m** (`I`, relación `1,872:1`)
y **195,0 × 150,0 m** (`U`, relación `1,300:1`). Este aumento respecto a
`12.000 m²` y respecto a la caja previa de `28.000 m²` traslada consecuencias
directas sobre ocupación PB y edificabilidad total de las candidaturas de
[definición del emplazamiento](definicion-emplazamiento.md), recogidas más abajo.

Las tres referencias externas siguientes se conservan únicamente como
contraste histórico de formas y distinción de superficies, sin escalar
edificios por producción ni adoptar sus alturas:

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

Las filas de personas conservan relaciones de organización. El desglose de
locales y la condición de fachada de los almacenes están en el criterio de
autor siguiente. Ese criterio no sustituye las cifras de `SUP-08`.

La disposición del almacén de entrada y del de salida no obliga a construir
dos edificios. Pueden ser zonas diferenciadas de un mismo conjunto logístico.
El criterio de autor exige, además, que cada almacén quede pegado a la fachada
de sus muelles para la carga y la descarga directa al camión. Este criterio de
fachada directa ya queda cumplido en `encaje-espacial-iu.json` y en la línea
base vigente de `encaje-comercial.json`, según se detalla en
[fachada de muelles resuelta sin troncal interpuesto](#fachada-de-muelles-resuelta-sin-troncal-interpuesto-i-vs-u).
Las relaciones entre lavado, controles y fluidos de las tres familias se
detallan en [apoyos compartidos](#apoyos-compartidos-y-efectos-de-las-rutas).

La separación de personas y vehículos se adopta como criterio de organización.
La [guía de transporte interno de HSE](https://www.hse.gov.uk/workplacetransport/)
respalda la segregación de recorridos. Se utiliza como buena práctica
preventiva, sin atribuirle carácter de normativa española. El esquema prevé
accesos peatonales diferenciados y conexiones controladas con producción.

## Criterio de autor del bloque social y de la fachada de muelles

El autor fija el programa de personas y oficinas en tres plantas y exige que
el almacén de entrada y el de producto terminado queden en la fachada de sus
muelles, de modo que camión y playa se vinculen directamente con el almacén
correspondiente. El croquis de la primera planta es un ejemplo de organización
funcional (su cuadrícula no da escala ni sustituye un proyecto de edificación).
Ambos criterios han sido dimensionados e **incorporados ya en la geometría y el
cálculo de `encaje-espacial-iu.json`** y del plano a escala.

### Programa e implantación de tres plantas en `SUP-08` (`2.400,00 m²` construidos)

Para dimensionar `SUP-08` sin falsificar la nómina industrial pendiente en
[dimensionado de plantilla](dimensionado-plantilla.md) (que sigue en `null`),
se adopta una **hipótesis de diseño auditable en tres capas**:

1. **Producción directa por turno:** **`96` operarios directos/turno** en el
   escenario base simulado de `540` entradas (`89` con polivalencia total sin
   desplazamiento; `124` bajo reserva `H-RES-01` por ciclo y preparación). Esta
   cifra de `96` operarios directos/turno corresponde a la hipótesis de diseño
   precomercial (`TAP-01 E0`, `1` torno `OP-20` y `48` centros `CUL-01`), y queda
   pendiente de conciliar con los **`94` puestos directos de estudio** de `I-50`
   comercial (`TAP-01 E1`, `2` tornos `OP-20` y `50` centros `CUL-01`) en
   `plans/intenciones-plantilla-sup08-aparcamiento.md`. Se conserva la cota
   previa `52–61` solo como referencia parcial de carga.
2. **Indirectos de taller por turno (hipótesis de diseño):** **`12` puestos**
   (mantenimiento `4`, calidad/`SUP-03` `3`, intralogística/muelles `4` y
   utillaje/`SUP-04` `1`), elevando la dotación de taller a **`108` personas por
   turno** (`324` equivalentes nominales en 3 turnos antes de absentismo y
   solapes de relevo).
3. **Personal diurno de oficinas, dirección y recepción:** **`42` puestos fijos
   y de uso** repartidos entre `P2`, `P3` y recepción de planta baja, más una
   concurrencia externa estimada de **`15–20` visitas, auditorías y catering**
   (punta de relevo en vestuarios y comedor: `~180–210` operarios + `42`
   oficina + `15–20` externos).

Con esta base, `SUP-08` se implanta en la esquina peatonable Sur-Este (fachada
Sur `y = 0`) con `960,00 m²` en planta baja y `720,00 m²` en cada planta alta
(**`2.400,00 m²` construidos totales**), respetando el esquema del croquis y los
requisitos normativos verificados en `RD 486/1997`, `RD 164/2025` art. 4 y CTE
`DB-SI`/`DB-SUA`:

- **Primera planta (`PB`, `960,00 m²` = `720,00 + 180,00 + 60,00 m²`):**
  cuerpo principal de `36,0 × 20,0 m` (`SUP-08-PB`, `720,00 m²`) con acceso
  lateral desde producción por su flanco izquierdo (`PED-PROD-W`) hacia un
  pasillo distribuidor que separa sin atravesarlos los bloques por sexos de
  **ducha, vestuario y baño** (`230,00 m²` vestuarios H/M, `80,00 m²` duchas
  incl. PMR y `80,00 m²` aseos H/M/visitas incl. PMR, siguiendo la recomendación
  FAQ INSST `1` retrete/`15` mujeres, `1` retrete+urinario/`25` hombres y `1`
  ducha/`10` usuarios simultáneos y `CTE DB-SUA 9 §1.2.6` con giro `Ø 1,50 m` y
  paso `>= 1,20 m`). La columna derecha aloja recepción/espera de visitas
  (`60,00 m²`) y núcleo vertical con **ascensor accesible (`UNE-EN 81-70`) y
  `2` escaleras** (`50,00 m²`; evacuación `CTE DB-SI 3` y `DB-SUA 1`), junto a
  un **botiquín/local de primeros auxilios de `20,00 m²`** próximo a taller con
  acceso para camilla (`RD 486/1997` Anexo VI para `> 50` trabajadores) y
  distribuidor/instalaciones (`200,00 m²`). Al Sur del cuerpo de vestuarios y
  aseos (fuera de la columna de recepción) sobresale en una sola planta el
  **comedor (`SUP-08-COM`, `18,0 × 10,0 m = 180,00 m²`, `84` plazas a `2,14 m²/plaza`)**,
  capaz de atender en dos turnos hasta `168` servicios de relevo, y contigua bajo
  el comedor la **cocina/office más estrecha (`SUP-08-OFF`, `10,0 × 6,0 m = 60,00 m²`)**
  con acceso exterior directo de catering por `y = 0` y potencia de cocinado
  con ignición limitada a `P <= 20 kW` para no alcanzar riesgo especial bajo
  en `CTE DB-SI 1` Tabla 2.1.
- **Segunda planta (`P2`, `720,00 m²` sobre cuerpo `36,0 × 20,0 m`):** no invade
  la cubierta de comedor ni cocina y se comunica exclusivamente por el núcleo
  vertical de `2` escaleras + ascensor (`50,00 m²`) sin cruzar vestuarios.
  Reúne las estancias definidas por el autor: oficina de ingenieros en planta
  abierta (`260,00 m²`), sala de recursos humanos (`55,00 m²`), salas de
  reuniones grandes (`95,00 m²`), salas pequeñas de recepción y entrevistas
  (`45,00 m²`), sala de archivos (`35,00 m²`), baños separados de hombres y
  mujeres con dotación accesible PMR (`50,00 m²`) y distribuidor/IT (`130,00 m²`),
  dando cabida a `22` puestos fijos de oficina técnica e ingeniería/RRHH.
- **Tercera planta (`P3`, `720,00 m²` sobre `P2`):** aloja puestos y despachos
  de dirección (`140,00 m²`), despachos individuales para ingenieros senior
  (`120,00 m²`), los perfiles nombrados de economía, **ADE / Administración**
  (resolución de la sigla `"ADI"` como `4` puestos contables/administrativos y de
  control) y finanzas (`180,00 m²` sin imponer compartimentación departamental
  rígida), sala de apoyo y visitas (`65,00 m²`), baños compartidos de planta
  incl. PMR (`45,00 m²`), archivo (`40,00 m²`), núcleo vertical (`50,00 m²`) y
  distribuidor/reprografía (`80,00 m²`), reuniendo `19` puestos fijos de dirección
  y perfiles económicos/administrativos (`42` totales con recepción PB). Al
  exceder `250 m²`, el conjunto `SUP-08` cumple `CTE DB-SI` como **sector de
  incendios independiente de la nave industrial** (`RD 164/2025`, art. 4).

### Fachada de muelles resuelta sin troncal interpuesto (`I` vs `U`)

`ALM-ENT` y `ALM-PT` quedan adosados directamente a su fachada exterior de
muelles y en contacto directo con su playa logística, manteniendo las secuencias
de verificación previa (`REC-AL`, `OP-10`) y expedición sin pasillo troncal
entre almacén y muelle:

- **En `I` (`234,0 × 125,0 m`):** `ALM-ENT` (`x = 0..51,8; y = 0..57,9 m`) y
  `SUP-01-07-OP-IN` (`x = 0..12,0; y = 57,9..99,9 m`) ocupan la fachada Oeste
  (`x = 0`) con `12,0 m` de contacto directo y verificación contigua en `REC-AL`
  y `OP-10` tras `TRUNK-W-REC`/`TRUNK-W-INT`. En la fachada Este (`x = 234`),
  `ALM-PT` (`x = 168,6..234,0; y = 0..107,4 m`) limita directamente por su borde
  Norte con `SUP-01-07-OP-OUT` (`50,0 m` de frente común), pasando el vial
  `TRUNK-E` por el lado Norte sin interponerse entre almacén y muelle.
- **En `U` (`195,0 × 150,0 m`):** se mantiene el frente logístico Oeste (`x = 0`)
  con `ALM-PT` (`y = 0..65,4 m`) en contacto directo con `SUP-01-07-OP-OUT` (`50,0 m`),
  separados `5,0 m` por `TRUNK-DIV-W` respecto de
  `SUP-01-07-OP-IN` y `ALM-ENT` (`42,0 m` de frente común al Norte), enlazados con
  `REC-AL` y `OP-10` a través de `TRUNK-MID1`; además, el nuevo encaje traslada
  `SUP-03`, `SUP-05-06` y `SUP-04` a la fachada Norte exterior (`y = 140..150 m`).

### Aspectos arquitectónicos y laborales que permanecen acotados para detalle

Quedan fuera del alcance de esta fase espacial (reservados a proyecto básico y
de ejecución): la tabiquería interior de despachos en `P2/P3`, la especificación
eléctrica final de equipos de office (`P <= 20 kW`), la dimensión nominal de
cabina del ascensor (`UNE-EN 81-70`) y comprobación literal completa de
evacuación `SI 3-4`, el estudio específico de soleamiento y vientos, y el cierre
de la nómina industrial en [dimensionado de plantilla](dimensionado-plantilla.md).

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

En esta **base de cálculo reproducible de partida** (`recuento-puestos.json` y
`balance-tapa.json`), con la preparación de culata incluida según la hipótesis
descrita abajo, el centro compartido de culata usa aproximadamente `98,35 %` de
`48` unidades y conserva `44,977 s` por entrada; el centro de tapa en Escenario 0
(`TAP-01 E0`) usa `97,42 %` de `8` unidades y el torno de pistas del cigüeñal
(`OP-20`) `97,06 %` de `1` unidad. Estos valores no acreditan capacidad dinámica
ni constituyen la configuración comercial vigente: en la **línea base comercial
vigente** adoptada en el
[parque de partida para el inventario comercial](#parque-de-partida-para-el-inventario-comercial),
en [inventario comercial](inventario-equipos-comerciales.md) y en
`encaje-comercial.json` rigen **`50` centros dedicados `CUL-01` (`9+21+20`)**,
**`TAP-01 E1` de `6` centros con ATC**, **`2` tornos `OP-20` (al `48,53 %` por
unidad)** y **`4` centros `OP-30–50` con comparador `Komatsu GPM320`** (escalón
inmediato superior frente al `GPM240` descartado por volteo `240 < 248 mm`). La
recepción de culata y tapa se agrega antes del techo; la de cigüeñal permanece
separada hasta acreditar compatibilidad y reparto.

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

La vista reproduce las cargas y recuentos de esa base de cálculo de partida (`48`
centros compartidos / `TAP-01 E0` / `1 OP-20`) sin diferencias que requieran
sustituir los registros reproducibles. Todos los márgenes de ese parque
condicionado inicial son positivos bajo sus hipótesis, siendo sus candidatos
limitantes por utilización el control final de culata (`98,91 %`), el centro de
tapa `E0` (`8` uds.) y el torno `OP-20` unitario (`97,06 %`), con márgenes de
`7,463`, `11,703` y `1,672 s/entrada`, respectivamente (margen corregido en la
línea base comercial vigente al adoptar `TAP-01 E1` de `6` centros y `2` tornos
`OP-20` al `48,53 %`). El `98,91 %` es la carga de `675 s/entrada` de `CUL-04`
dividida entre doce veces el takt de referencia (`5.640 h`, disponibilidad
`0,85` y `303.461` entradas). El centro de culata conserva un margen de `44,977 s/entrada`.
El [balance de lavado y control de culata](#capacidad-de-lavado-control-y-auditoría-de-culata)
imputa la descarga de la cámara a CUL-03 y conserva cinco lavadoras y doce
puestos equivalentes de control final.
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

En el registro de cálculo reproducible `balance-tapa.json` (`estado_ciclo_activo =
ciclo_preliminar_no_liberado`), la base de cálculo conserva como **Escenario 0
(`TAP-01 E0`)** el ciclo preliminar de tapa de `442,072 s` y la preparación de
`1.200 s` por campaña de `1.000` piezas: `443,272 s` de ocupación por entrada
(`324,0 s` manuales por pieza; sensibilidad `[0,80×..1,35×]` de `7..11` centros).
La dotación para entregar `300.000` buenas depende de las entradas que resulte
necesario procesar: `303.461` por familia con reserva binomial. Los nominales de
la tabla (`7` centros) son límites inferiores de carga; no constituyen una
adopción de éxito 1. Ese balance `E0` da **ocho centros de tapa (`512 m²`,
`97,42 %` de uso)**, con `11,703 s` por pieza de margen respecto del ciclo
presupuestado y **seis operarios equivalentes en centro** (`techo(303.461 ×
324,0 / (5.640 × 3.600 × 0,85))`, con fracción manual `0,85`, sin margen personal
ni atención simultánea acreditada), cifra que corresponde al antecedente
precomercial y **no es el estado comercial activo**. En la **línea base
comercial vigente** adoptada en el
[parque de partida para el inventario comercial](#parque-de-partida-para-el-inventario-comercial),
en [inventario comercial](inventario-equipos-comerciales.md) y en
`encaje-comercial.json` rige el **Escenario 1 (`TAP-01 E1`, ATC de `4` conjuntos
preajustados)** —que solo figura sin activar en el registro de cálculo `E0` de
`balance-tapa.json`—, reduciendo el ciclo a **`310,072 s`** (`311,272 s` de
ocupación, `144,0 s` manuales) y bajando la dotación a **`5` nominales / `6`
condicionados (`384 m²`, `−128 m²` y `3` equivalentes de trabajo manual para el
conjunto de centros)**.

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

### Efecto del abastecimiento de culata en planta

El [plan de entregas de PF-CUL-J](diseno-fabricacion-estudio.md#entregas-y-reserva-de-pf-cul-j)
usa las 216 posiciones de preforma liberada ya presupuestadas para culata
en ALM-ENT. Incluyen 108 bastidores de ciclo y 108 de reserva. Si se
mantuviesen dos jornadas de reserva por encima del ciclo, harían falta
323 posiciones de preforma de culata, con lo que el total de referencia
subiría de 1.251 a 1.358 frente a 1.260 previstas. Dimensionar aparte la
recepción, la cuarentena y la estancia de los vacíos de entrada.

Una entrega base de 21–22 bastidores requiere 25,2–26,4 m² de
huella a un nivel antes de pasillos. La reserva `Q-REC-AL` de 24 m²,
compartida con tapa, queda por debajo de esa huella. La cuarentena se
debe comprobar por el máximo de lotes simultáneamente pendientes y sus
bastidores, incluidos los que lleguen en envíos distintos. Si falta
capacidad segregada, reprogramar el envío o mantener el lote pendiente
en origen. Disponer el flujo de liberadas hacia ALM-ENT desde `REC-AL`.

Los siete puestos equivalentes de `REC-AL` incluyen culata y tapa.
El presupuesto de culata (255 s por entrada con reglajes) equivale a
91,5 h de puesto por jornada de producción, o 17,9–18,7 h de puesto
por entrega base. La cifra agrega controles
unitarios y por lote. Para comprometer las entregas hay que comprobar
qué tareas realiza el proveedor, cuándo están disponibles los puestos
y cuánto tarda cada lote en liberarse. Los movimientos de muelle
dependen del solape con tapa, cigüeñal y recogida de vacíos.

La devolución de bastidores de entrada en el vehículo de reposición
requiere espacio de espera para los vacíos inspeccionados. Comprobar
en la playa la huella de una recogida base de hasta 22 bastidores
(26,4 m² a un nivel antes de pasillos). Un día productivo de recogida
omitida puede acumular unos 108 vacíos
adicionales de culata. Las 201 posiciones de vacíos de terminado de
culata responden a otro circuito. Dimensionar el espacio de retorno
con el calendario de recogida confirmado y comprobar las maniobras
de descarga y recarga.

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

### Comparación de centros compartidos y dedicados en CUL-01

Se comparan un parque común capaz de ejecutar cualquiera de los tres amarres
y tres grupos de centros con útil y programa dedicados. En ambos casos la
pieza pasa por `CUL-BRUTO → CUL-A → CUL-CIERRES`. Las operaciones de `CUL-A`
permanecen en el mismo amarre. La guía y su caja se mecanizan con la misma
localización en `CUL-CIERRES`. En el parque común se tendría que programar
la asignación de cada amarre según el útil realmente montado. La agrupación
actual del modelo supone centros fungibles en cada despacho.

Se utilizan las residencias de `tiempos-ruta-estudio.json#/operaciones/1..6`
y se conserva en ambos casos el mismo presupuesto de reglaje por 20 piezas.
Se divide la carga por 67,68 s en nominal y por 56,871888 s con 303.461
entradas, 5.640 h/año y disponibilidad de máquina 0,85. Se toma el techo
por grupo si es dedicado y se suman las cargas antes del techo si el parque
es común.

| Parque o grupo | Ciclo, s/entrada | Reglaje, s/entrada | Carga, s/entrada | Centros nominales | Centros condicionados | Ocupación condicionada |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Compartido | 2.534,874 | 150 | 2.684,874 | 40 | 48 | 98,35 % |
| Dedicado a CUL-BRUTO | 410,708 | 45 | 455,708 | 7 | 9 | 89,03 % |
| Dedicado a CUL-A | 1.090,726 | 45 | 1.135,726 | 17 | 20 | 99,85 % |
| Dedicado a CUL-CIERRES | 1.033,440 | 60 | 1.093,440 | 17 | 20 | 96,13 % |
| Total dedicado | 2.534,874 | 150 | 2.684,874 | 41 | 49 | 99,85 % en CUL-A |

El mínimo condicionado dedicado ocupa 3.136 m² de módulos locales, 64 m²
más que el parque común. Los 20 centros de `CUL-A` admiten apenas **1,712 s
adicionales por entrada**. Un centro adicional en ese grupo lleva a 50
centros y 3.200 m², con `CUL-CIERRES` como grupo más cargado (96,13 %).
Si `CUL-BRUTO` baja a 44,267 s de reglaje por entrada o menos, el reparto
8 + 20 + 20 cabe en los 48 módulos con las demás hipótesis fijas. Al
suprimir todos los reglajes recurrentes como sensibilidad, la opción
dedicada baja a 40 nominales y 47 condicionados (8 + 20 + 19), y la
compartida a 38 y 45. El reparto de 47 también resulta si se conserva la
duración de los reglajes y se espacia su frecuencia a una vez por 200
piezas en cada grupo (4,5 + 4,5 + 6 s/entrada). Es una sensibilidad. Para
adoptar una frecuencia menor con útil fijo hay que justificar las
verificaciones de primera pieza, el desgaste y la recuperación tras
incidencias.

El parque común de 48 centros admite **44,977 s adicionales por entrada**
de ocupación media antes de exigir un centro más. Para contrastar su
viabilidad hay que asignar campañas a centros con útil compatible y
contabilizar el cambio completo, recuperación de referencia, verificación
de primera pieza y esperas por transferencia que retengan máquina. Este
presupuesto estático comparte margen con las demás pérdidas de ocupación.
El [catálogo RÖHM EASYLOCK](https://www.roehm.biz/fileadmin/content/pdf/products/en/2018_02_EASYLOCK_zero_point_clamping_system_en.pdf)
sitúa el intercambio de su palé en segundos y declara una repetibilidad
de acople inferior a 0,005 mm. Es una referencia para estudiar el cambio
rápido. El tiempo de cambio del conjunto útil-programa y la conformidad
de la primera culata se deben determinar para el proceso propuesto.

Se toma la **dedicación por amarre como configuración preferente de diseño**
por la continuidad de referencias y porque evita alternar útiles entre
amarres en cada centro. Permite especificar los equipos por amarre, por
ejemplo distinguir el planeado de `CUL-BRUTO` del indexado lateral de
`CUL-A`. El [contraste de capacidad](#capacidad-de-cul-01-con-49-y-50-centros)
fija el reparto de referencia para simulación y presupuesto. La implantación
y los escenarios publicados de 48 centros son la referencia agregada.
El supuesto de dotación y la comparación de atención se recogen en el
[dimensionado de plantilla](dimensionado-plantilla.md#atención-en-centros-compartidos-y-dedicados-de-cul-01).

### Traspasos entre amarres de CUL-01

Los centros mecanizan de una en una. En ambos traspasos se agrupan hasta
cuatro culatas del mismo estado de mecanizado en una cuna identificada, con
alojamientos individuales y manipulación asistida. La cuna reúne salidas
del grupo. Se despacha al completarse y se admite una última cuna parcial
al cerrar la serie. El peso de las cuatro culatas antes de la tara es de
56,8 a 62,6 kg, según la
[unidad de carga del estudio](#intralogística-unidades-de-transferencia-y-matriz-od-manhattan).
El lote de transporte es independiente del reglaje cada 20 entradas.

| Traspaso | Recogida tras | Entrega para | Superficies terminadas que se protegen |
| --- | --- | --- | --- |
| `CUL-BRUTO → CUL-A` | Descarga de `CUL-01.1` | Carga de `CUL-01.2` | Plano inferior que sirve de referencia A |
| `CUL-A → CUL-CIERRES` | Descarga de `CUL-01.4` | Carga de `CUL-01.5G` | Plano inferior y caras terminadas de cierre y laterales |

Para el ensayo de recorridos cortos se toma una misión de **60 s** por
enlace con un conductor y un medio de manutención. Se asignan 15 s a cada tramo:
acceso desde una base común y recogida de la cuna, ida cargada, depósito
en destino y retorno a la base. Desde el inicio del servicio, el hueco en
origen se libera a los 15 s, las piezas quedan disponibles a los **45 s**
y el medio y conductor se liberan a los 60 s. La ventana de 30–120 s del
[ensayo H-TRANS-01](dimensionado-plantilla.md#ensayos-de-servicios-y-límites-del-cierre)
sirve para sensibilidad. Los tiempos de recorrido y maniobra se deberán
comprobar con la posición de la base, los puntos de entrega y el circuito
de cunas vacías. El [caso de la línea Ford EcoBoost en Valencia](https://doi.org/10.1177/0954405411393665)
aporta un precedente de control del retorno de portapiezas entre zonas. Los
tiempos y las cunas de CUL-01 son hipótesis propias del proyecto.

La descarga de cada centro a su punto de espera y la carga, orientación y
amarre en el centro siguiente se imputan a sus respectivas fases de 45 s
del [catálogo de atención](rutas-fabricacion.md#catálogo-de-fases-de-atención).
Hay que comprobar cómo se reúnen las salidas de máquinas distribuidas
en el punto de recogida. Toda maniobra o recorrido local que exceda la
reserva de 45 s se imputa al recurso que lo atiende o queda retenido. La
misión comienza tras la descarga y termina fuera de máquina. Su ocupación
directa adicional de CNC es 0 s en este supuesto. La espera por falta de
hueco en origen retiene la máquina hasta que pueda descargar. Los
controles y la trazabilidad se mantienen
según la [ruta de culata](rutas-fabricacion.md#culata).

Con 303.461 entradas y una serie continua se cuentan 75.866 misiones por
enlace, incluida la última parcial. Ambos enlaces suman **2.528,9 h/año**
de medio y la misma atención de conductor, el **44,84 %** de 5.640 h abiertas
si los comparte un par exclusivo. A 30 y 120 s serían 1.264,4 y 5.057,7
h/año (22,42 % y 89,68 %). Dos piezas por cuna con la misma misión de
60 s exigirían unas 5.057,7 h/año. Como caso de recorridos más largos,
130 s en el primer enlace y 150 s en el segundo darían 5.900,7 h/año y
requerirían al menos dos pares medio–conductor por carga media. El límite
de una pareja en apertura completa es **267,63 s** para la suma de las
dos misiones. Los picos de salida, los relevos y la concurrencia con otros
recorridos condicionan la cobertura real antes de alcanzar ese límite. Con
el factor de cobertura humana `f = 0,85`, 120 s por enlace ya ocuparían el
105,50 % de la apertura de un conductor.

### Esperas entre amarres de CUL-01

Cada traspaso tiene una cola de salida y otra de entrada. Como reserva
inicial se disponen **tres plazas de cuna por extremo**. Cada extremo admite
hasta **12 piezas**. Una cuna parcial ocupa una plaza completa y una cuna
en viaje tiene su plaza de destino reservada. Se cuenta cada pieza una
sola vez, con un máximo de 24 por enlace entre salida, viaje y entrada.
Una pieza retenida en su CNC sigue ocupando máquina.

| Plazas de cuna por extremo | Capacidad por extremo | Cobertura ideal con el extremo lleno | Huella neta por enlace |
| ---: | ---: | ---: | ---: |
| 1 | 4 piezas | 3,79 min | 4,80 m² |
| 2 | 8 piezas | 7,58 min | 7,20 m² |
| **3** | **12 piezas** | **11,37 min** | **9,60 m²** |
| 4 | 16 piezas | 15,17 min | 12,00 m² |

La cobertura ideal multiplica las piezas disponibles por el intervalo de
56,871888 s y supone consumo uniforme. Tres plazas cubren, llenas, una
interrupción de alimentación de diez minutos bajo ese supuesto. Una ráfaga
de demanda o una cuna aún en camino pueden agotar antes el extremo receptor.
La huella usa una caja de estudio de 1,20 × 1,00 m por plaza, tomada del
bastidor de almacén como reserva geométrica. Incluye una plaza adicional
para intercambio de vacías en cada extremo. Los dos enlaces reservan
**19,20 m² netos** en total para tres plazas por extremo, antes de accesos,
maniobras y circulación. Hace falta verificar la cuna, las posiciones
locales de cada grupo y cuántas cunas vacías exige el retorno. Esta reserva
se cuenta aparte del `WIP-CUL-1`, situado después de `CUL-01`.

Se despacha la cuna elegible que primero se completó, con orden fijo para
empates. Un viaje requiere un par libre, cuna lista y plaza reservable en
destino. En la recogida se libera la plaza de salida. En destino se toma
una pieza cada vez y la plaza se libera al sacar la última. Si destino
queda lleno, la cuna sigue en origen y el medio puede atender el otro enlace.
La comprobación numérica representa la extracción al arrancar el CNC de
destino y supone que la cuna vacía puede salir de su plaza en ese instante.
Si el resguardo de intercambio está ocupado, el hueco se libera al retirar
efectivamente la cuna. Hay que comprobar ese circuito.
Un centro se bloquea si termina y carece de hueco para descargar. Un centro
disponible se queda sin alimentación si su cola de entrada carece de piezas
entregadas, aunque haya alguna en tránsito. Las piezas retenidas por calidad
se segregan del flujo de cunas conformes.

Para comprobar las tres plazas se contrastan picos simultáneos de cuna y de
piezas, tiempos de bloqueo y de falta de alimentación, y caudal de salida
durante el régimen. Los reglajes y las llegadas por tandas pueden producir
rachas de espera con un balance medio favorable. El [estudio de colas con
máquinas paralelas y buffers finitos de TU Eindhoven](https://pure.tue.nl/ws/files/1908995/573919.pdf)
da el precedente del bloqueo tras servicio. Las plazas son hipótesis de
CUL-01.

En una corrida de 540 entradas con 49 centros y el recorrido corto, una
plaza por extremo produce bloqueo en `CUL-BRUTO` y `CUL-A`. Con dos o tres
plazas desaparece en esa corrida, con máximos en origen de 6 y 8 piezas,
respectivamente en el primer y segundo enlace, y dos plazas de destino
ocupadas o reservadas en ambos. Se conservan tres como reserva para el
contraste de capacidad y las perturbaciones de alimentación.

### Capacidad de CUL-01 con 49 y 50 centros

El [contraste determinista](../scripts/contrastar_flujo_culata.py) usa los
ciclos publicados y contabiliza un reglaje por cada 20 entradas iniciadas
en cada grupo. Llegan 9.000 piezas a `CUL-BRUTO`, una cada 56,871888 s de
reloj efectivo. Se cuentan salidas de `CUL-CIERRES` en los intervalos
`[1.000, 8.000)`, con objetivo de 7.000 entradas y salidas, equivalente a
63,300 piezas/h efectiva. La diferencia de entradas y salidas da el cambio
de inventario dentro del tramo, incluida la cola de entrada.

| Ensayo | Salidas con 49 | Cambio de inventario con 49 | Salidas con 50 | Cambio de inventario con 50 |
| --- | ---: | ---: | ---: | ---: |
| Recorrido corto, 1 plaza por extremo | 6.834 | +166 | 7.000 | 0 |
| Recorrido corto, 2 plazas por extremo | 7.000 | 0 | 7.000 | 0 |
| Recorrido corto, 3 plazas por extremo | 7.000 | 0 | 7.000 | 0 |
| Recorridos largos, 3 plazas por extremo | 7.000 | 0 | 7.000 | 0 |
| Recorrido corto, 3 plazas, +10 s por entrada en `CUL-A` | 6.951 | +49 | 7.000 | 0 |

El caso corto utiliza un par medio–conductor compartido. Los casos largos
dedican un par a cada enlace. Los tiempos acumulados de recogida, entrega
y retorno son `20/80/130 s` y `25/95/150 s`, respectivamente. El reloj
efectivo fija el ritmo del ensayo. Los CNC tienen disponibles sus reservas
de atención y el modelo supone intercambio inmediato de cunas vacías.
Se aíslan los tres amarres de `CUL-01` de las demás operaciones, averías y
rechazos. El incremento de 10 s representa una ocupación sistemática
adicional de `CUL-A`, por ejemplo por maniobras locales, como sensibilidad.

Con una plaza, los 49 centros acumulan 29,307 s de bloqueo de `CUL-A` por
entrada. Con dos o tres plazas desaparece el bloqueo en el recorrido corto.
Los 50 centros sostienen el objetivo incluso con una plaza, con 29,517 s
de bloqueo de `CUL-A` por entrada. Con tres plazas y 10 s adicionales en
`CUL-A`, el bloqueo de los 49 se desplaza a `CUL-BRUTO` y el segundo
traspaso deja más tiempo sin piezas a `CUL-CIERRES`. Al ampliar la serie a
36.000 entradas y medir en `[2.000, 34.000)`, ambos parques dan 32.000
salidas en los dos recorridos con tres plazas. Con los 10 s adicionales,
los 49 dan 31.768 salidas y acumulan 232 piezas. Los 50 dan 32.000.
El balance estático de `CUL-A` con 49 y esos 10 s de más da
`20 × 56,871888 / (1.135,726 + 10) = 99,28 %` del objetivo, del mismo orden
que las 31.768 de 32.000 salidas del ensayo ampliado.

**Adoptar 50 centros (9 + 21 + 20) como referencia de diseño y presupuesto**,
con 49 (9 + 20 + 20) como alternativa de comparación. Ambos parques
sostienen el objetivo en los casos directos con
tres plazas. El centro adicional eleva el margen estático de `CUL-A` de
**1,712 a 58,584 s de ocupación por entrada**. Es la diferencia entre
`número de centros × 56,871888 s` y la carga de 1.135,726 s por entrada
en ese amarre. Con 50, el grupo limitante es
`CUL-CIERRES`, con **43,998 s de margen por entrada**. El margen del grupo
limitante aumenta 42,286 s, mientras el caudal de los casos directos está
fijado por la alimentación del ensayo. El presupuesto de máquinas reserva
64 m² adicionales, de 3.136 a 3.200 m² de módulos, más las esperas y
maniobras que se dimensionan aparte.

El [ensayo de parada puntual en CUL-A](#parada-puntual-en-cul-a) completa
la comparación con reparto local y cunas finitas. La reserva de tres
plazas por extremo es el punto de partida. El parque agregado de 48
queda como referencia de los resultados de implantación ya publicados.

Esos 50 centros no encajan limpios en las bahías publicadas. La
comprobación `bloqueo_encaje_cul01_dedicado` no modifica el programa de
48. En I faltan 128 m²: las holguras de 0,5 m y 3,5 m no admiten otra
fila de 8 m. En U, sin mover pasillos, A y B no pasan de 8 módulos y
C, D y E caben hasta 16. Ninguna bahía admite 20 ni 21, así que el
reparto de las cinco bahías es 1+2+2, y ningún par de bahías de
`CUL-01` comparte arista. Con filas pares, un solo amarre por bahía no
llena 50 plazas sin hueco. La comprobación no cierra un recorrido de
traspaso: 4,2 m es el ancho del ramal, no la misión, y la misión de
60 s sigue siendo hipótesis.

El contraste base de cunas abiertas entre amarres se reproduce en Unix con el
siguiente comando.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_flujo_culata.py
```

### Resolución del encaje dedicado de 50 centros (I-50 y U-50)

Sin alterar el programa base de 48 ni editar la memoria,
`resolver_encaje_cul01_dedicado_50` resuelve el bloqueo de `9+21+20` dentro de
la misma envolvente bruta de `29.250,00 m²` PB (`30.690,00 m²` construidos con
`P2+P3` de `SUP-08`). El programa funcional neto de esta variante suma
`19.738,18 m²` en PB (`21.178,18 m²` construidos) al incorporar los `+128,00 m²`
de las dos máquinas adicionales (`3.200,00 m²` en `CUL-01`), cuatro zonas de
espera `ESP-CUL-*` de `6,0 × 4,0 m` (`96,00 m²` totales para alojar las `3+1`
plazas de `1,20 × 1,00 m` por extremo más acceso) y `BASE-MAN-CUL` (`24,00 m²`)
para la base de manutención y retorno de cunas:

- **En `I-50` (`234,0 × 125,0 m`, residuo `11,60 %`):** `TRUNK-SEP-FE` se
  desplaza `+4,5 m` al Norte (`y = 82,5..87,5 m`), llevando la zona Norte de
  aluminio a `40,0 m` (`5` filas de `8,0 m`) y ajustando los apoyos de fachada
  Norte a `12,0 m` de fondo (`y = 113,0..125,0 m`, conservando `OP-70 ↔ OP-90` en
  `24,36 m` y segregación Al/Fe de `5,0 m`). `CUL-BRUTO` (`9` uds) ocupa la bahía
  Norte-Oeste `C`, `CUL-A` (`21` uds) las bahías `A+B+D` (`8+6+7`) y
  `CUL-CIERRES` (`20` uds) las bahías `E+F+G` (`9+10+1`), sin mezcla de amarres.
  El corredor peatonal Este cierra en continuo con `PED-N-AL` (`x = 162,1..163,6 m`,
  al Este de `Q-CUL`, `CUL-03` y `CUL-04`) y cruces actualizados `CR-I-04`
  (`TRUNK-AL-C`), `CR-I-06` (`TRUNK-SEP-FE`), `CR-I-08` (`BR-CIG 4,2 m` en
  `[162,85, 97,6]`) y `CR-I-07` (`TRUNK-N-E 5,3 m` en `[162,85, 110,35]`).
- **En `U-50` (`195,0 × 150,0 m`, residuo `11,44 %`):** no mueve ningún bloque
  ajeno a `CUL-01`. Sustituye los ramales verticales de la zona Norte de `CUL-01`
  por tres ramales pasantes horizontales `BR-U-H0..H2` (`4,2 m`) entre `BR-U1N`
  y `BR-U4`: `CUL-BRUTO` (`9` uds) queda al Sur (`A+B` = `4+5`), `CUL-A` (`21`
  uds) ocupa dos bandas horizontales (`7+14`) con la banda de esperas y
  `BASE-MAN-CUL` en `BR-U-H0`, y `CUL-CIERRES` (`20` uds) ocupa las dos bandas
  Norte (`6+14`) descargando junto a `WIP-CUL-1` (`C-01 = 6,86 m`).
- **Compatibilidad con `49` (`9+20+20`):** usa exactamente los mismos pasillos y
  esperas retirando `CUL-A-D2` (`1` ud) en `I-50` o acortando `CUL-A-S` de `7` a
  `6` uds en `U-50`.

Las distancias medidas sobre el grafo de pasillos son estrictamente positivas en
todos los tramos. La sensibilidad paramétrica de tiempos adopta `v ∈ {1,0; 1,5;
2,0} m/s` (`3,6–7,2 km/h`) y maniobras fijas (`15 s` recogida llena, `15 s`
entrega llena, `10 s` recogida vacía y `10 s` depósito vacía) sobre la distancia
borde-a-borde, comparadas frente al takt de `4` piezas con `f = 0,85` (`227,488 s`)
y redondeo al alza a dos decimales (`ROUND_CEILING`) en la velocidad mínima `v_min`.
El rango `1,0–2,0 m/s` queda acotado con margen respecto al techo preventivo general
de `10 km/h` (`2,78 m/s`) y reducción en giros de la
[NTP 714 del INSST (2005, vigente)](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/20-serie-ntp-numeros-681-a-715-ano-2005/ntp-714-carretillas-elevadoras-automotoras-ii-principales-peligros-y-medidas-preventivas)
(sin atribución a `NTP 1131`) y está cubierto por equipos eléctricos europeos
comerciales (p. ej. [Jungheinrich ERE 120/125/225/230](https://www.jungheinrich.es/productos/carretillas-nuevas/transpaletas/transpaletas-electricas/ere-120-125-225-230-482544),
velocidades punta de `6 / 9 / 12,5 / 14 km/h`). En consecuencia, el umbral teórico
de `U-50` con un solo par (`v_min = 2,54 m/s ≈ 9,14 km/h`) queda demasiado próximo
al límite general de `10 km/h` para pasillos de `4,2 m` con giros a `90°`, por lo
que se **cierra `U-50` con `2` pares dedicados**. En maniobras en suelo, `15 s` por
toma/depósito concuerda con la tabla orientativa de
[Free Logistics](https://www.free-logistics.com/index.php/es/Fichas-Tecnicas/Generalidades/Tiempos-estandares-de-operaciones-en-Logistica.html)
(`15 s` toma / `13,8 s` depósito en carretilla frontal; `18 s` en transpaleta),
descartando `VDI 3561 Blatt 2` (transelevadores en gran altura) y manteniendo los
`10 s` de cuna vacía y las velocidades efectivas en giro acotados a oferta OEM:

| Variante | Enlace | Eje (acc / ida / ret, m) | Borde-a-borde (acc / ida / ret, m) | Ciclo acoplado borde-a-borde | Misión acoplada `v = 1,5 m/s` (`toma/ent/vuelta`) | Pares `f = 0,85` (`1,0 / 1,5 / 2,0 m/s` acopl.) |
| --- | --- | --- | --- | ---: | --- | --- |
| `I-50` | `L1: BRUTO→A` | `33,8 / 12,2 / 21,6` | `38,4 / 17,2 / 26,2` | `111,2 m` | `40,60 / 67,07 / 124,14 s` (`54,57 %`) | `2 / 1 / 1` (`v_min = 1,43 m/s`, `1,4276` exacto) |
| `I-50` | `L2: A→CIERRES` | `13,6 / 12,2 / 13,6` | `18,2 / 17,2 / 18,2` | `70,8 m` | `27,13 / 53,60 / 97,20 s` (`42,73 %`) | Suma `1,5 m/s`: `221,34 s` (`97,30 %`) |
| `U-50` | `L1: BRUTO→A` | `43,7 / 31,7 / 12,0` | `48,3 / 36,3 / 16,2` | `169,2 m` | `47,20 / 86,40 / 162,80 s` (`71,56 %`) | `2 / 2 / 2` (`v_min = 2,54 m/s`, `2,5336` exacto) |
| `U-50` | `L2: A→CIERRES` | `32,0 / 36,5 / 68,5` | `36,2 / 40,7 / 72,7` | `153,8 m` | `39,13 / 81,26 / 152,53 s` (`67,05 %`) | Suma `1,5 m/s`: `315,33 s` (`138,62 %`) |

La función [`simular_cunas_cerradas`](../scripts/contrastar_flujo_culata.py)
verifica la conservación física de piezas y cunas en circuito cerrado con retorno
acoplado de cuna vacía (`IN → OUT`) sobre una serie de `9.000` entradas,
midiéndose `salidas`, `Δ WIP` y bloqueos en la ventana `[1.000, 8.000)`. Impone
el tope físico `3+1 = 4` cunas por extremo (`plazas = 3`, `plazas_vacias_extremo = 1`,
retención de cunas con `0` piezas dentro de las `3` plazas si el hueco de
intercambio está ocupado) y aloja en `BASE-MAN-CUL` el excedente inicial y los
desbordamientos, imputando `20 s` adicionales (`10 s` recogida en base + `10 s`
depósito en origen) en cada reposición desde base. En el parque de `50` centros
(`9+21+20`), **`3` cunas por enlace (`6` totales)** ya alcanzan `7.000` salidas,
`Δ WIP = 0`, bloqueo nulo y cero retornos independientes (`v = 1,0` y `1,5 m/s`);
en el de `49` centros (`9+20+20`), en cambio, `3` cunas disparan `441` retornos
vacíos independientes en `L1` sobre la serie completa de `9.000` entradas (`350`
dentro de la ventana `[1.000, 8.000)`) y reducen `U-50` a `1,0 m/s` a `6.999`
salidas con `Δ WIP = +1` y bloqueo en `L1/L2` en dicha ventana. Por ello, el suelo determinista común sin
bloqueo ni retorno independiente para ambos parques (`49` y `50`) es **`4` cunas
por enlace (`8` totales)**, y para dotar la reserva `3+1` completa se fija una
flota estructural de **`8` cunas por enlace (`16` totales)** (`4/enlace` en
`ESP-OUT` y `4/enlace` en `BASE-MAN-CUL`). En todos los casos `>= 4` (`I-50` y
`U-50`, `2` pares dedicados a `1,0` y `1,5 m/s`, y `1` par compartido en `I-50`
a `1,5` y `2,0 m/s` con `8` cunas/enlace, incluida la reposición desde base
registrada en `I-50` con `49` centros a `1,5 m/s`) se cumplen `7.000` salidas,
`Δ WIP = 0` y bloqueo nulo en la ventana `[1.000, 8.000)`, manteniendo
`pico_dest_vacias = [1, 1]` y sin rebasar `4` cunas totales por extremo a lo
largo de toda la serie.

Al desplegar cada bloque `CUL-01-*` en sus módulos individuales de `8×8 m`, las
distancias hasta su espera `ESP-*` abarcan rangos de `8,00` a `72,80 m` (medias
`33,60–39,76 m`) en `I-50` y de `1,00` a `86,10 m` (medias `38,68–49,52 m`) en
`U-50`. La [Guía técnica de manipulación manual de cargas del INSST (ed. 2024)](https://www.insst.es/documentacion/material-normativo/guia-tecnica-para-la-evaluacion-y-prevencion-de-los-riesgos-relativos-a-la-manipulacion-manual-de-cargas)
establece como referencia preventiva no transportar cargas manualmente más de
`1 m`, advierte de grandes demandas físicas por encima de `10 m` y reduce el
límite de masa acumulada en turno de `8 h` de `10.000 kg` (`≤ 10 m`) a
`6.000 kg` (`> 10 m`); además, a una marcha orientativa sin carga de `1,38 m/s`
(`83 m/min`, Free Logistics), `8–86 m` solo ida equivalen ya a `6–62 s` antes de
vuelta y manipulación. Con este respaldo preventivo queda **cerrado el criterio
operativo** de mantener una cuna/soporte local en cada módulo de `8×8 m`
(preservando la reserva de plantilla de `1.140 s/pieza` con desplazamiento nulo y
picos de `26` operarios en grupo común o `33` separados para `50` centros) y
asignar el traslado en pasillo a manutención. El módulo inicial verificó los
enlaces `ESP-* ↔ ESP-*` (`encaje-espacial-iu.json`), el subapartado siguiente
incorpora el reparto interno determinista `8×8 m ↔ ESP-*` sin averías y quedan
para la fase siguiente las perturbaciones con fallo común y la simulación
estocástica (nómina oficial en `null`).

El encaje de `50` centros (`I-50` y `U-50`) y su barrido DES de cunas cerradas
se reproducen en Unix con el siguiente comando.

```sh
bash scripts/uv.sh run --locked python scripts/calcular_encaje_espacial_iu.py
```

### Reparto local de culata y contraste sin averías (49 y 50 centros en I-50 y U-50)

La fase siguiente al enlace entre esperas incorpora el reparto local entre los
módulos individuales de `8×8 m` y las esperas `ESP-*` de `CUL-01` para los
cuatro casos comparables: `49` (`9+20+20`) y `50` (`9+21+20`) centros en `I-50`
y `U-50`, usando los parques de `50` centros de `data/distribucion-planta/resultados/encaje-espacial-iu.json`,
`CUL-A-D2_0_0` en `I-50` y la retirada del extremo este `CUL-A-S_6_0` en `U-50`
(criterio de poda no fijado unívocamente por dicho encaje y contrastado aparte
con la retirada del extremo oeste `CUL-A-S_0_0`), sin añadir nuevos pasillos ni
nuevas esperas y antes de inyectar averías o el recargo `+10 s` en `CUL-A`.

La modelación distingue explícitamente qué procede de datos o referencias ya
fijadas y qué corresponde a hipótesis de diseño u operativas adoptadas para
cerrar el ensayo:

| Elemento | Clasificación | Valor y justificación de referencia o estudio |
| :--- | :--- | :--- |
| Ciclos, reglajes y fases de `CUL-01` | **Dato registrado (mecanizado) + hipótesis de diseño (fases manuales y reglajes)** | Mecanizado de `data/fabricacion/tiempos-ruta-estudio.json` + fases/reglajes de `data/fabricacion/resultados/fases-atencion.json` y `data/fabricacion/resultados/recuento-puestos.json`: `CUL-BRUTO` (`410,708 s`, prep. `900 s / 20`), `CUL-A` (`1.090,726 s`, prep. `900 s / 20`) y `CUL-CIERRES` (`1.033,440 s`, prep. `1.200 s / 20`); carga y amarre `45 s`, controles reservados íntegros (`90 / 270 / 360 s`) y desamarre/descarga `45 s` por amarre (`1.140 s-persona/pieza`, `77,10 %` de carga teórica en `26` operarios al takt de `56,871888 s`). Conserva el contador de lote cada `20` piezas por grupo de [simulacion_determinista.py](../scripts/simulacion_determinista/simulacion_determinista.py) (un contador por máquina sumaría `~10` reglajes, `~1,0 s/entrada` en `CUL-A` de `20` centros frente a `1,712 s/entrada` de margen estático, y en `CUL-BRUTO` de `9` centros el contador determinista por grupo concentra reglajes en un subconjunto de máquinas). |
| Serie, takt efectivo y ventana | Referencia verificada | Serie de `9.000` entradas a `CUL-BRUTO` con intervalo efectivo `56,871888 s` (`63,300167 piezas/h`) y medida en ventana `[1.000, 8.000)` (`7.000` entradas objetivo). |
| Plantilla directa en `CUL-01` | Referencia verificada | `26` operarios directos en grupo común sobre los tres amarres (`dedicado_96` en [dimensionado-plantilla.md](dimensionado-plantilla.md)), desplazamiento nulo al operar contra soporte local y atención FCFS. |
| Esperas `ESP-*`, base, enlace cerrado y poda `49` | Referencia verificada (poda `U-50` declarada) | `4` esperas `ESP-*` de `3+1` plazas (`3` llenas + `1` intercambio vacía; máx. `4` cunas), `BASE-MAN-CUL`, `8` cunas/enlace de `4` piezas (`16` totales), `2` pares dedicados inter-esperas a `1,5 m/s` (bajo techo de `10 km/h`, INSST NTP 714) y maniobras `15 s` llena / `10 s` vacía (`+20 s` reposición base). Poda de `49`: `CUL-A-D2_0_0` en `I-50` y extremo este `CUL-A-S_6_0` en `U-50` (sensibilidad oeste `CUL-A-S_0_0`). |
| Soporte local por puesto en módulo `8×8 m` | Referencia (`8×8 m`) + **hipótesis de estudio (`2` piezas)** | `data/distribucion-planta/resultados/encaje-espacial-iu.json` fija un soporte local junto al puesto (`<= 1 m`, INSST MMC 2024 y RD 487/1997 para `14,2–15,6 kg/culata`). Se fija como **hipótesis de estudio** capacidad `2` piezas por soporte (`~0,7×0,6 m = 0,42 m²` en la banda frontal de `2,0 m`), contrastada con sensibilidad a `1` pieza; en `[1.000, 8.000)` el pico observado es `1` y la `2.ª` plaza solo se ocupa en `CUL-A` bajo saturación de `U-50_49` a `36.000` entradas. |
| Tiempo de transferencia pieza a pieza | **Hipótesis de estudio** | `15 s/pieza` de manipulación asistida entre carro/cuna de `4` piezas y soporte local frente al módulo `8×8 m` (una parada de `4` piezas suma `60 s`, coherente con `15 s` de maniobra en suelo y `45 s` de manipulación de puesto). |
| Medios locales dedicados | **Hipótesis de estudio** | `4` pares locales `(1, 1, 1, 1)` (`1` por interfaz: `CUL-BRUTO -> ESP-CUL-B-OUT`, `ESP-CUL-A-IN -> CUL-A`, `CUL-A -> ESP-CUL-A-OUT`, `ESP-CUL-C-IN -> CUL-CIERRES`), que con los `2` pares inter-esperas suman `6` pares base en `CUL-01`; se contrastan `(1, 2, 2, 1)` en `CUL-A` y `(1, 1, 1, 2)` en `CUL-CIERRES` (`5` locales / `7` totales). |
| Métrica espacial e itinerario multiparada | **Hipótesis de estudio** | Cada módulo `8×8 m` y cada espera opera a través de un **único puerto frontal fijo** sobre el pasillo vehicular de menor distancia borde-a-borde a sus esperas de servicio (peso `ancho_pasillo / 2`), evitando atajos entre caras opuestas en módulos de esquina (p. ej. `CUL-CIERRES-S` entre `BR-U-H1` y `BR-U-H2`). Conserva paridad exacta con `distancias_traspaso` y los cuatro tramos locales de `U-50`, quedando la media de eje de `CUL-CIERRES` en `I-50` en `39,80 m` (frente a `39,76 m` multi-puerto de `encaje-espacial-iu.json`). El itinerario multiparada resuelve el TSP exacto (`<= 4` paradas) mínimo en borde, conservando el orden de prioridad del despacho en empates exactos. |

Reglas operativas aplicadas en el motor DES ([simular_reparto_local_culata.py](../scripts/simular_reparto_local_culata.py)):

1. **Admisión y liberación de máquinas**: cada entrada en `CUL-BRUTO` pasa sin espera a la CNC libre con mayor tiempo ocioso (desempate por índice espacial). En `CUL-A` y `CUL-CIERRES`, una máquina libre con soporte de entrada ocupado retira una pieza y libera esa plaza de soporte inmediatamente al arrancar la máquina (antes del reglaje o espera de operario). Al terminar `desamarre_y_descarga`, `CUL-CIERRES` descarga libre; `CUL-BRUTO` y `CUL-A` descargan al soporte de salida si hay hueco (`< cap_soporte_local`), o quedan en estado `BLOQUEADA` reteniendo máquina y pieza hasta que el recolector retire una pieza del soporte.
2. **Acopio local (`CNC -> ESP-OUT`)**: se despacha con `>= 4` piezas no reservadas (o remanente al vaciado final incluso si queda una CNC `BLOQUEADA`), hueco reservable en `ESP-OUT` (`< 3`) y cuna vacía disponible en `ESP-OUT` o en `BASE-MAN-CUL`. Selecciona pieza a pieza por prioridad (`BLOQUEADA` en cabecera primero y FIFO global estricto por instante de disponibilidad); parte de `ESP-OUT` (`+10 s` toma) o de `BASE-MAN-CUL` (`+d_base/v + 10 s`), recoge en ruta TSP `15 s/pieza` y entrega la cuna en `ESP-OUT` (`15 s`). `espera_despacho_s` mide desde `t_4 = max(ts lote)` hasta el despacho.
3. **Enlace entre esperas (`ESP-OUT <-> ESP-IN`)**: aplica la política cerrada `3+1` de [contrastar_flujo_culata.py](../scripts/contrastar_flujo_culata.py) (misiones con `ESP-IN < 3`, toma en `15 s`, retorno acoplado con `1` vacía en `ESP-IN` en `10 s`, reserva desde `BASE-MAN-CUL` si `orig_vacias == 0` y retorno independiente estricto solo cuando `orig_vacias == 0`, **más rescate explícito de emergencia** únicamente si una cuna de `0` piezas retenida bloquea `ESP-IN` lleno a `3` plazas o al vaciado final). Si al volver la cuna vacía `ESP-OUT` alcanza `4`, la cuna pasa a `BASE-MAN-CUL` tras recorrer su tramo real de retorno (`+t_ret_o`).
4. **Reparto local (`ESP-IN -> CNC`)**: se despacha con cuna llena en `ESP-IN` cuando hay huecos suficientes en los soportes de entrada del grupo destino, priorizando CNC `LIBRE` vacía primero y luego menor ocupación y menor fin estimado al arranque (`1` pieza por máquina antes de repetir máquina). La cuna sigue ocupando su plaza en `ESP-IN` durante los `15 s` de toma inicial; al regresar vacía a `ESP-IN`, reserva y deposita en `10 s` en intercambio (`dest_vacias < 1`) o como cuna `0` piezas (`dest_cunas < 3`, distinguiendo reservas de retenciones efectivas), o bien desvía directo a `BASE-MAN-CUL` si `ESP-IN` alcanza `3+1 = 4`.

Los resultados completos se almacenan en SQLite bajo el identificador lógico
`data/distribucion-planta/resultados/reparto-local-culata.json`: la referencia
entre esperas recuperada coincide punto por punto con la tabla publicada
(`7.000` salidas, `ΔWIP = 0`, `bloqueo = 0`, `0` retornos independientes de
vacía), y los cuatro casos comparables con `(1, 1, 1, 1)` pares locales completan
la ventana `[1.000, 8.000)` con `7.000` salidas exactas y `ΔWIP = 0`:

| Caso (`(1, 1, 1, 1)` local) | Salidas `[1k, 8k)` | Déficit / Cola ent. | `ΔWIP` / `WIP medio [mín–máx]` | Hambre (`B / A / C`) [s/ent.] | Espera pers. (`B / A / C`) [s/ent.] | U inter (`L1 / L2`) [%] | U local (`B / A_in / A_out / C`) [%] | Indep. / Ret. `0` efec. vent. (`L1` ; `L2`) |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `I-50` `50` (`9+21+20`) | `7.000` | `0` / `0` | `0` / `64,122` [`62–67`] | `56,116` / `58,404` / `43,940` | `0,023` / `0,176` / `0,080` | `54,57` / `42,73` | `80,62` / `85,27` / `87,61` / `87,45` | `0` / `1.358` ; `0` / `1.149` |
| `I-50` `49` (`9+20+20`) | `7.000` | `0` / `0` | `0` / `65,494` [`63–69`] | `56,088` / `1,546` / `43,798` | `0,051` / `0,080` / `0,069` | `54,57` / `42,75` | `80,62` / `85,55` / `87,44` / `88,71` | `0` / `1.493` ; `0` / `863` |
| `U-50` `50` (`9+21+20`) | `7.000` | `0` / `0` | `0` / `67,010` [`63–74`] | `56,103` / `58,398` / `43,883` | `0,036` / `0,188` / `0,085` | `71,56` / `67,05` | `83,77` / `87,24` / `85,12` / `97,98` | `0` / `1.300` ; `0` / `1.455` |
| `U-50` `49` (`9+20+20`) | `7.000` | `0` / `0` | `0` / `72,792` [`65–89`] | `56,104` / `1,651` / `43,723` | `0,035` / `0,081` / `0,065` | `71,56` / `67,27` | `83,77` / `85,47` / `87,01` / `98,63` | `0` / `1.148` ; `10` / `1.034` |

Lectura comparativa y hallazgos de capacidad:

- **Hambre de `CUL-A`**: la columna es la suma del tiempo ocioso de todo el grupo partida por las `7.000` entradas de la ventana: `58,404 s` en `I-50` y `58,398 s` en `U-50` con `21` centros, y `1,546 s` en `I-50` y `1,651 s` en `U-50` con `20`. No es la espera de una pieza ni el tiempo de ciclo. La diferencia entre esos parques es `56,858 s` en `I-50` y `56,747 s` en `U-50`, frente al takt de un centro, `56,872 s`. Por máquina y por entrada al grupo son `2,781 s` frente a `0,077 s` en `I-50` y `0,083 s` en `U-50`. El tiempo disponible por entrada es el takt por el número de centros, `1.137,44 s` con `20` y `1.194,31 s` con `21`. El hambre representa el `4,89 %` simulado (`4,91 %` estático) de ese tiempo con `21` centros y el `0,14–0,15 %` con `20`. Se aproxima al margen estático de `58,584 s` y `1,712 s` porque el bloqueo es `0 s`. La diferencia recoge la espera de personal, `0,08–0,19 s` por entrada, y el desfase de la ventana: el proceso medido queda en `1.090,700–1.090,810 s` frente a `1.090,726 s`, y la preparación en `44,998–45,006 s` frente a `45 s`. La utilización activa pasa de `95,09–95,10 %` a `99,85–99,86 %`. El [ensayo de parada](#parada-puntual-en-cul-a) mide aparte la respuesta al perder un centro.
- **Cumplimiento en `[1.000, 8.000)`, plazas físicas y vaciado exacto**: los cuatro casos cierran `[1.000, 8.000)` con `7.000` salidas, `ΔWIP = 0`, `bloqueo = 0,0 s/entrada`, `cola_entrada = 0` en toda la serie, `limites_plazas_respetados = true` y vaciado exacto de `9.000` piezas y `8+8 = 16` cunas. Separando cunas llenas físicas de reservas y vacías iniciales (`ESP-OUT` arranca con `4` vacías en serie), en ventana el pico físico de llenas en `ESP-*` es `1` en los cuatro extremos de `I-50`, sube a `3` en `ESP-CUL-C-IN` de `U-50_50` y alcanza `3` tanto en `ESP-CUL-A-OUT` como en `ESP-CUL-C-IN` de `U-50_49` (`4` cunas totales en `U-50`); los soportes locales mantienen `pico_por_cnc = 1` en `[1.000, 8.000)` en los cuatro casos, de modo que la sensibilidad `soporte_local_1_pieza` resulta idéntica en esa ventana.
- **Contención por `26` operarios**: frente a un pico de `30` operarios simultáneos con dotación ilimitada (en ventana y en serie), los `26` operarios en común trabajan al `77,10–77,11 %` (coherente con la carga teórica del `77,10 %`) y generan entre `356` (`I-50_49`, media `3,916 s`) y `556` (`U-50_50`, media `3,891 s`) demoras breves (`0,023–0,188 s/entrada`), absorbidas en el margen estático de los tres amarres. Bajo `personal_ilimitado`, `I-50_49` y `U-50_50` cierran en `6.999` (`ΔWIP = +1`) por cuantización de frontera, mientras `U-50_49` ya sufre congestión en `[1.000, 8.000)` (`6.991` salidas, `déficit = 9`, `u_loc_C = 99,67 %`, `31` retornos independientes y `36` desvíos).
- **Retornos de vacías respecto al contraste entre esperas**: en `I-50_50`, `I-50_49` y `U-50_50` la ventana `[1.000, 8.000)` registra `0` retornos independientes y `0` desvíos a base (conservando la utilización inter-esperas acoplada teórica de `54,57 / 42,73–42,75 %` en `I-50` y `71,56 / 67,05 %` en `U-50`), aunque sí aparecen retenciones temporales de cuna `0` piezas (`863–1.493` efectivas en ventana) por solape entre llegadas inter-esperas y entregas locales. En `U-50_49`, la congestión en `L2` dispara `10` rescates independientes, `12` desvíos de repartidor a base y `13` reposiciones desde base en ventana (`BASE-MAN-CUL:L2` llega a `min_vacias = 0`).
- **Cuello real en `ESP-CUL-C-IN -> CUL-CIERRES` de `U-50` (no en `CUL-A`)**: al impedir atajos a través de módulos de esquina, el medio local limitante de `U-50` pasa a ser **`ESP-CUL-C-IN -> CUL-CIERRES`**, con utilización del **`97,98 %` en `U-50_50`** (holgura libre de vehículo `~2,0 %`, espera media de despacho en `ESP-IN` `94,366 s`, máx. `456,110 s`) y **`98,63 %` en `U-50_49`** (holgura libre `~1,4 %`, recorrido medio `209,01 m` y máx. `368,40 m` con desvíos, espera en `ESP-IN` `247,201 s` media y `674,207 s` máx., `454` diferimientos por `ESP-IN` lleno y `59` de acopio por `ESP-OUT` lleno). En `U-50_49`, los dos medios de `CUL-A` se quedan en `85,47 %` y `87,01 %` (con borde máximo `84,7 m` en `BR-U-H1` y `75,3 m` sobre `CUL-A-S_5_0` en `TRUNK-S-E`, al estar retirado `CUL-A-S_6_0`). Debe distinguirse esta holgura de vehículo del margen estático de CNC en `CUL-A` (`1,712 s/entrada ≈ 0,15 %`).
- **Divergencia de `U-50_49` a `36.000` entradas y estabilización con `(1, 1, 1, 2)`**: en el contraste prolongado de `36.000` entradas (`[2.000, 34.000)`) con `(1, 1, 1, 1)`, **`I-50_50`** (`31.999` salidas, `ΔWIP = +1`, `WIP 62–67`), **`I-50_49`** (`32.002`, `ΔWIP = -2`, `WIP 62–69`) y **`U-50_50`** (`32.001`, `ΔWIP = -1`, `WIP 63–74`, `u_loc_C = 97,86 %`) permanecen acotados con `bloqueo = 0` y `cola = 0`; en cambio, **`U-50_49` diverge linealmente**: cae a `31.927` salidas (`déficit = 73`, `ΔWIP = +73`, cortes desde `69` en `2.000` hasta `142` en `34.000`, `pico = 144`), lleva `ESP-CUL-C-IN -> CUL-CIERRES` al `99,63 %` con `53` retornos independientes y `82` desvíos a base, llena las `2` plazas por soporte de `CUL-A` (`pico_por_cnc = 2`) e inflige **`1,105 s/entrada` de bloqueo en `CUL-A`**. La poda oeste `CUL-A-S_0_0` en `[1.000, 8.000)` cierra con `7.002` salidas (`WIP 65–75`, `0` indep., `0` desvíos), pero mantiene `u_loc_C = 98,75 %`; reforzar `CUL-A` con `(1, 2, 2, 1)` solo baja `CUL-A` a `42,07–43,85 %` dejando saturado `CUL-CIERRES` en `U-50` (`98,44 % / 96,77 %`, `46 / 83` indep., `12 / 2` desvíos). En cambio, reforzar **`CUL-CIERRES` con `(1, 1, 1, 2)`** (`5` pares locales / `7` totales en `CUL-01`) baja la utilización de `ESP-CUL-C-IN -> CUL-CIERRES` a `49,13 % / 48,75 %` en `[1.000, 8.000)` (`7.000 / 6.998`, `0` indep., `0` desvíos) y **estabiliza por completo ambos parques de `U-50` a `36.000` entradas** (`U-50_50`: `32.001` salidas, `ΔWIP = -1`, `WIP 63–68`, `u_loc_C = 48,86 %`; `U-50_49`: `31.999` salidas, `ΔWIP = +1`, `WIP 64–71`, `u_loc_C = 49,30 %`, `bloqueo = 0,0 s/entrada`, `0` indep., `0` desvíos). Conviene notar con rigor que los cierres de `6.998–6.999` o `31.999` en las sensibilidades responden a cuantización de frontera de `±1–2` piezas entre llegadas periódicas y lotes (`4` y `20`), no a deriva sostenida ni tampoco a cumplimiento literal exacto de `7.000`.

```sh
bash scripts/uv.sh run --locked python scripts/simular_reparto_local_culata.py
```

### Parada puntual en CUL-A

Se compara cada parque con su corrida nominal, con 26 operarios y la
dotación local estable de cada encaje. `I-50` usa `(1, 1, 1, 1)` y
`U-50` usa `(1, 1, 1, 2)`, con el segundo par en la alimentación de
`CUL-CIERRES`. Tras 1.800 intervalos de alimentación se interrumpe una fase
automática en un puesto común a ambos parques de cada encaje. La pieza
queda en el centro y se reanuda la fase al restablecer el servicio. La
parada dura 2.684,874 s (44,7 min), la hipótesis S3, aplicada como estrés
adicional en el reloj efectivo, que ya incorpora una disponibilidad de 0,85.

El ensayo termina en la salida de `CUL-CIERRES` con descarga libre. La
medición se hace con la alimentación en marcha. La vuelta a cadencia se
confirma cuando dos bloques consecutivos de 20 intervalos completos tras
la reparación igualan o superan las salidas de sus bloques nominales. La
absorción exige alcanzar al nominal y mantener el saldo en los cortes
siguientes hasta la entrada 8.000. Los tiempos se cuentan desde la
reparación en horas efectivas.

| Encaje | Centros totales | Atraso máximo (piezas) | Vuelta a cadencia (h) | Atraso al cierre (piezas) | Absorción exacta sostenida (h) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `I-50` | 49 | 8 | 1,78 | 0 | Sin confirmar |
| `I-50` | 50 | 4 | 0,83 | 2 | Sin confirmar |
| `U-50` | 49 | 6 | 2,10 | 0 | Sin confirmar |
| `U-50` | 50 | 4 | 1,15 | 0 | 96,88 |

Con 50 centros, desde el primer corte tras la reparación (12 min) el
atraso en cortes se mantiene en dos piezas o menos. Con 49 supera las
dos piezas en ambos encajes. La absorción exacta es sensible al desfase
entre salidas por lotes. En `U-50` con 50, un último rebote de una pieza
fija las 96,88 h de la tabla. En los cuatro casos se conservan piezas y
cunas, con cola de entrada y bloqueo de CNC nulos y ocupaciones dentro de
las plazas.

**Se cierra el diseño de referencia con 50 centros (`9 + 21 + 20`).** El
centro adicional en `CUL-A` reduce el atraso máximo en ambos encajes y
eleva el margen estático de `1,712` a `58,584 s/entrada`, suficiente para
cubrir los `10 s/entrada` de la sensibilidad independiente ya publicada.
El cierre se aplica al diseño y al presupuesto del estudio, bajo los ciclos
y reglajes modelados. La selección comercial requiere confirmar esos
tiempos y los requisitos de implantación con el equipo ofertado.

Los resultados están en SQLite bajo el identificador lógico
`data/distribucion-planta/resultados/parada-cul-a.json`.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_parada_cul_a.py
```

### Capacidad de lavado, control y auditoría de culata

El dimensionado sigue la [secuencia de lavado y liberación](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata).
Con 303.461 entradas al año, cada unidad dispone de 4.794 h de estudio
(`5.640 × 0,85`). Las cargas de CUL-03 y CUL-04 incluyen un reglaje
por cada 20 piezas. Las capacidades anuales de la tabla se redondean a
la pieza más próxima.

| Recurso | Ciclo + reglaje, s/entrada | Entradas por hora efectiva y unidad | Entradas anuales por unidad | Nominal / condicionado | Uso condicionado |
| --- | ---: | ---: | ---: | ---: | ---: |
| CUL-03, cámara individual | 200 + 30 | 15,65 | 75.037 | 4 / **5** | 80,88 % |
| CUL-04, puesto equivalente | 630 + 45 | 5,33 | 25.568 | 10 / **12** | 98,91 % |

Cuatro lavadoras requieren reducir la ocupación a **227,488 s/entrada**
(2,512 s menos). Con el ciclo de 200 s, eso deja 27,488 s por entrada
para reglajes. Con cinco, el margen es de 54,359 s/entrada. Los doce
puestos equivalentes de CUL-04 dejan 7,463 s/entrada. Para bajar a once
habría que acreditar una carga de línea de 625,591 s/entrada o menos
con el mismo calendario. Los 600 s de control de CUL-04 son un presupuesto
agregado. Solo tras conciliar cada tarea con ese presupuesto se puede
imputar su tiempo a SUP-03 y recalcular el puesto de línea. La espera de
resultado se contabiliza como retención de piezas.

Para estudiar la compra, la [aplicación de BAUFOR en automoción](https://www.baufor.com/en/applications/automotive-parts-washers.html)
acredita que su oferta contempla culatas, aclarado y secado. El
[caso industrial de MecWash](https://www.mecwash.com/sectors/automotive/)
describe chorros dirigidos a través del útil para culatas. La oferta
específica debe acreditar la envolvente con cuna, accesos, ciclo
completo con maniobras y limpieza y secado según el plan de control.
Los 500 mm de pieza máxima de EcoCflex 3L quedan por debajo de los 566,9 mm
de la culata. El cribado nominal de cámara de la MWX600 está en el
[inventario comercial](inventario-equipos-comerciales.md): admite la caja
de estudio en las cotas publicadas y no sustituye la receta de 140 s ni
una oferta de ciclo. El módulo espacial sigue siendo una reserva de estudio.

#### Carga de laboratorio para el estudio

Para pedir capacidad a SUP-03 se estudia **una auditoría dimensional y
de textura cada 20 piezas** y **una extracción por lote trazable de
lavado de hasta 300 piezas por lavadora**. Añadir comprobaciones al
arrancar o tras cambios que afecten al resultado, incidencias de lavado
o desviaciones de control. Mantener las piezas afectadas identificadas
hasta la decisión de calidad. Las frecuencias son hipótesis de
dimensionado a revisar según capacidad del proceso, método de ensayo y
requisitos de aceptación. Los presupuestos de 300 y 900 s por muestra
se usan como sensibilidad a partir del orden de magnitud de tapa.

| Recurso de SUP-03 | Demanda periódica de culata | Capacidad requerida en esta hipótesis |
| --- | --- | ---: |
| CMM | Hasta 15.174 muestras/año, a 300 s de ocupación por muestra | 1.264,5 h/año |
| Rugosímetro | Hasta 15.174 muestras/año | 252,9 h/año por cada 60 s de ocupación por muestra |
| Extracción y análisis de aluminio | Hasta 1.016 muestras/año, a 900 s por muestra | 254,0 h/año de conjunto |

Los recuentos redondean el último bloque de piezas. Para la extracción,
la suma de los cinco redondeos por lavadora añade a lo sumo cuatro
muestras al techo de `303.461 / 300`. Quedan por añadir las muestras
motivadas por eventos. Las 254 h corresponden al conjunto del
ensayo. La carga de cabina, filtración, secado, balanza y análisis de
partículas se obtiene con los tiempos de uso de cada medio y sus solapes.

Con la carga ya cuantificada de tapa, la sensibilidad suma **2.528,9
h/año de CMM** y **506,9 h/año de ensayo de extracción de aluminio**.
Si se aplica la misma apertura efectiva de 4.794 h, el presupuesto
periódico queda por debajo de una unidad de cada tipo. El número final de
equipos depende de las otras cargas compatibles, del calendario propio
del laboratorio y del plazo de respuesta. Separar las horas de equipo de
la intervención de personal y mantener segregada la extracción de acero.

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

## Forma del flujo y orientación (`I` frente a `U` en igualdad de programa)

La comparación histórica de esta tabla partió de un programa común de `43`
bloques canónicos (`19.202,18 m²` netos y `28.000,00 m²` brutos en una planta). Comparó la
alternativa en **`I` (250,0 × 112,0 m)** —avance longitudinal entrada→salida— y
la alternativa en **`U` (200,0 × 140,0 m)** —retorno hacia el frente logístico
Oeste—. En ese antecedente ambos almacenes quedaban separados de la fachada de
muelles y `SUP-08` era de una planta. Posteriormente se evaluaron las
[cajas paramétricas intermedias de `29.250 m²`](#envolvente-provisional-de-la-nave-y-comprobación-de-suficiencia),
con almacenes adosados a fachada y `SUP-08` de tres plantas, hasta cerrar la
configuración interior de referencia en la
[decisión `I-50` frente a `U-50` comercial](#decisión-de-configuración-interior-de-referencia-i-50-comercial-frente-a-u-50-comercial).

| Relación que se compara | I (`250 × 112 m`): avance de entrada a salida | U (`200 × 140 m`): retorno al frente logístico Oeste |
| --- | --- | --- |
| Recepción y expedición | Muelles separados en extremos opuestos (`X=0..12` IN y `X=238..250` OUT); facilita tráfico unidireccional de camiones | Muelles separados internamente por `5,0 m` (`TRUNK-DIV-W`), pero concentrados en fachada Oeste; riesgo remanente exterior (`CR-U-01`) |
| Familias en paralelo y segregación Al/Fe | `TRUNK-MID2` (`5,0 m`) + `TRUNK-SEP-FE` (`5,0 m`) separan aluminio (`X <= 120,5`) y acero (`X >= 125,5`); flujo `OP-10` conectado al resto de línea pero en cabecera Oeste de acero | Aluminio Sur-Este (`Y <= 109,2`) y cigüeñal en lazo Norte (`Y >= 114,2`, ida Este y vuelta Oeste) separados por `TRUNK-SEP-FE` (`5,0 m`); acceso `REC-AL` aislado en `X <= 12,0` |
| Producto limpio y retornables | `OP-140` descarga junto a `ALM-PT` sin retorno hacia cabecera bruta; vacíos entran por `SUP-01-07-OP-IN`; `OP-100` mira a `OP-30-50` a través de `BR-CIG` (`4,2 m`) solo como adyacencia de calidad sin retorno al desbaste | `OP-140`, `CUL-04` y `TAP-04` convergen directamente hacia `ALM-PT`; virutas de Al hacia `SUP-05-06` comparten borde con `OP-140` (`CR-U-05`); `OP-95` ocupa bahía de reserva puenteada entre `OP-90` y `OP-100` |
| Apoyos técnicos | `SUP-05-06`, `SUP-04`, `SUP-03`, `Q-CIG-90` y `OP-95` sobre fachada exterior Norte (`Y=96..112 m`) conectados a `TRUNK-N-E` | `SUP-05-06` en fachada Norte exterior; `SUP-03` y `SUP-04` en núcleo semicentral **sin fachada exterior directa** (`CR-U-03`) |
| Desacoplamiento `OP-70 ↔ OP-90` | Separación de `22,50 m` entre inducción/polímero (`OP-70`) y rectificado CBN (`OP-90`) | Separación menor de `5,80 m` entre `OP-70` y `OP-90` a través de `TRUNK-N` |

Todavía no puede afirmarse una orientación cardinal óptima porque no hay
parcela elegida. Se propone resolverla por este orden:

1. Situar el frente logístico hacia el acceso de mercancías y el frente de
   personas hacia el acceso peatonal.
2. Mantener las tres familias conectadas a entrada y salida de expedición sin
   mezcla de flujos.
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

### Parque de partida para el inventario comercial

El inventario toma **50 centros dedicados de `CUL-01`** (9 para
`CUL-BRUTO`, 21 para `CUL-A` y 20 para `CUL-CIERRES`) y adopta
**`TAP-01 E1`** con ATC, 6 centros, 144 s manuales por pieza y 384 m²
de módulos de estudio. Con una unidad de referencia en `OP-20`, el parque
de partida es de **124 puestos** (94 de aluminio, incluida la recepción
común, y 30 de acero) más la reserva condicional `OP-95`. Frente a
`I-50/U-50` con E0, E1 libera 128 m² netos de módulo y deja
**19.610,18 m² netos** en PB y **21.050,18 m² netos construidos** con
las dos plantas elevadas de `SUP-08`. Estas cifras conservan las esperas
dedicadas y la base de manutención del programa de 50 sobre la envolvente bruta
previa de `29.250,00 m²` del dibujo anterior de `encaje-espacial-iu.json`,
previamente al redibujo comercial compactado. Consultar [la ruta E1](rutas-fabricacion.md#ciclo-repetitivo-preliminar-de-la-tapa)
y `encaje-espacial-iu.json#/solucion_cul01_dedicado_50/programa_espacial_variante_50`.
Los comparadores, sus dimensiones de catálogo y las condiciones de selección
están en el [inventario comercial](inventario-equipos-comerciales.md).
Esos 124 puestos y esos 19.610,18 m² netos siguen siendo el programa de
una unidad de `OP-20`. La referencia de estudio de ese inventario pasa a
dos tornos y mantiene cinco lavadoras (**125 puestos base + reserva `OP-95`**).
El ensayo intermedio previo de `I-50` sin compactar (`234 × 125 m`, ya sustituido en el registro `encaje-comercial.json` por el redibujo compactado en paridad) mantuvo el pasillo de contrapesada de `4,2 m` y no recuperó cabida en PLATEA ni en PLAZA.

Para el contraste simétrico de los redibujos comerciales de `I-50` y `U-50` y
su simulación con `MotorManutencion` se fija como **línea base única de estudio**:
`50` centros dedicados en `CUL-01`, `6` centros `TAP-01 E1` (ATC), `2` tornos
`OP-20` (`8,389 × 6,500 m` por unidad), `5` lavadoras `CUL-03` (`7,254 × 6,780 m`
por unidad), `4` centros `OP-30–50` con comparador compatible en el escalón
inmediato superior (`Komatsu GPM320`, `9,80 × 8,68 m`, o `WFL M35/M40`),
almacenes selectivos **`5N/5N` con pasillo de retráctil de `3,60 m`** bajo
altura libre común de `10,0–10,5 m` (`ALM-PT`: `3.956,04 m²`, `66,6 × 59,4 m`;
`ALM-ENT`: `1.204,16 m²`, `42,4 × 28,4 m`; ahorro neto de `4.862,98 m²` frente
a `3N/2N` a `4,2 m`, ver [inventario comercial](inventario-equipos-comerciales.md#estanterías-y-manutención))
y playa ventilada `WIP-CIG-2B` con **enfriamiento forzado de `60 min` (`3.600 s`)
y `3` posiciones de cesta (`108` piezas)** dentro de los `40 m²` ya reservados
([criterio de enfriamiento](criterio-modelado-evaluacion.md#dotación-y-reservas-que-pasan-a-comprobación-de-encaje)).

### Programa espacial de comparación con 48 centros y E0

Esta tabla reproduce **únicamente el antecedente paramétrico de comparación**
registrado en `encaje-espacial-iu.json` y `recuento-puestos.json` (`48` centros
compartidos `CUL-01` al `98,35 %`, `TAP-01 E0` de `8` centros al `97,42 %`, `1`
torno `OP-20` al `97,06 %`, comparador histórico `KOMATSU-GPM240` en `OP-30-50`
y almacenes `3N/2N` con pasillos de `4,2 m`), con `124` puestos base condicionados
(`94` aluminio con recepción común contada una sola vez + `30` cigüeñal) más la
reserva condicional `OP-95` (`1` unidad, `42,25 m²`). **No representa la línea
base comercial vigente** adoptada en el
[parque de partida para el inventario comercial](#parque-de-partida-para-el-inventario-comercial),
en [inventario comercial](inventario-equipos-comerciales.md) y en
`encaje-comercial.json` (`125` puestos base + `OP-95`, `14.845,43 m²` netos en
PB: `50` centros dedicados `CUL-01` `9+21+20`, `TAP-01 E1` de `6` centros con
ATC, `2` tornos `OP-20` al `48,53 %`, `5` lavadoras `CUL-03`, `4` centros
`OP-30–50` con `Komatsu GPM320` y almacenes `5N/5N · 3,60 m`). No duplica bandas
locales dentro de pasillos troncales ni pasillos internos de `4,2 m` dentro de
almacenes ni los `6` bastidores WIP de tapa de `SUP-02`:

| Bloque | Categoría / Criterio | Uds | Módulo (m) | Superficie (m²) | Evidencia y nota técnica |
| --- | --- | ---: | --- | ---: | --- |
| `REC-AL` | Cat. B banco ergonómico asistido | 7 | 3,5 × 3,0 | 73,50 | `dato_registrado` · Recepción común culata+tapa con ayuda mecánica (`RD 487/1997`) |
| `CUL-01` | Cat. A célula (`5×4 m` + bandas `1,5/2,0 m`) | 48 | 8,0 × 8,0 | 3.072,00 | `dato_registrado` · Antecedente compartido `98,35 %` (`recuento-puestos.json`); la línea base comercial adopta `50` dedicados (`9+21+20`). Extracción en origen (`BASEQUIM 031`) |
| `CUL-02` | Cat. B banco ergonómico asistido | 6 | 4,0 × 3,0 | 72,00 | `hipotesis_de_diseno` · Ayuda mecánica/polipasto prevista como hipótesis preventiva de diseño para culatas `14,2–15,6 kg` (`RD 487/1997`; Guía INSST 2024 Tabla 2: ref. `15/20/25 kg`) |
| `CUL-03` | Cat. A célula (`4×3 m` + bandas `1,5/2,0 m`) | 5 | 7,0 × 7,0 | 245,00 | `hipotesis_de_diseno` · Módulo de reserva `7,0 × 7,0 m` (`7,254 × 6,780 m` en redibujo comercial `MWX600`); la oferta del ciclo instalado sigue pendiente. `EcoCflex 3L` descartada (`500 < 566,9 mm`) |
| `CUL-04` | Cat. B banco ergonómico asistido | 12 | 4,0 × 3,5 | 168,00 | `hipotesis_de_diseno` · Control de liberación, calibres asignados y salida a bastidor |
| `TAP-01` (`E0`) | Cat. A célula (`5×4 m` cuna 8° + bandas) | 8 | 8,0 × 8,0 | 512,00 | `dato_registrado` · Antecedente `E0` (`balance-tapa.json`, `97,42 %`, `324 s` manuales/pieza); la línea base comercial adopta `TAP-01 E1` (`6` uds. con ATC) |
| `TAP-02` | Cat. B banco ergonómico asistido | 4 | 3,0 × 3,0 | 36,00 | `dato_registrado` · Desbarbado ISO 13715 con extracción localizada |
| `TAP-03` | Cat. A célula (`4×3 m` + bandas + cestas 4) | 1 | 7,0 × 7,0 | 49,00 | `dato_registrado` · Lavadora acuosa por cestas de cuatro |
| `TAP-04` | Cat. B banco ergonómico asistido | 3 | 3,5 × 3,0 | 31,50 | `dato_registrado` · Control dimensional y protección en bastidor de 12 |
| `OP-10` | Cat. B banco ergonómico asistido | 3 | 5,0 × 4,0 | 60,00 | `hipotesis_de_diseno` · Brazo/polipasto mecánico para forja `30,413 kg` (`> 25 kg`, techo de la Tabla 2 INSST 2024 / `RD 487/1997`) |
| `OP-20` | Cat. A célula (comp. `HAAS-ST30L`) | 1 | 8,0 × 6,0 | 48,00 | `hipotesis_de_diseno` · Antecedente precomercial `1` ud. (`97,06 %`, `4,75×1,78` + bandas); la línea base comercial adopta `2` tornos (`48,53 %`/ud., `8,389 × 6,500 m`) |
| `OP-30-50` | Cat. A célula (comp. `KOMATSU-GPM240`) | 4 | 9,5 × 8,0 | 304,00 | `hipotesis_de_diseno` · Fila histórica `GPM240` (`6,40×4,00`); descartado por volteo (`240 < 248 mm`) y sustituido en la línea base comercial por `Komatsu GPM320` (`9,80 × 8,68 m`, o `WFL M35/M40`) |
| `OP-60-110` | Cat. A célula (comp. `MOLLART`) | 4 | 8,0 × 6,0 | 192,00 | `hipotesis_de_diseno` · Filtrado taladrina alta presión y cuna larga |
| `OP-70` | Cat. A célula + periféricos locales | 2 | 7,5 × 7,5 | 112,50 | `hipotesis_de_diseno` · Generador HF, enfriador, tanque polímero y campana |
| `OP-80` | Cat. A célula horno por cestas de 36 | 3 | 8,0 × 7,5 | 180,00 | `hipotesis_de_diseno` · Carga/descarga mecánica de cestas (`~1.095 kg` netos) |
| `OP-90` | Cat. A célula (`JUNKER` + filtración CBN) | 4 | 9,5 × 8,0 | 304,00 | `hipotesis_de_diseno` · Comparador `JUNKER-JUCRANK6S` (`4,10×3,75 m` cuerpo → `7,10×7,75 m` con bandas) + `~21 m²` filtrado aceite/lodos CBN |
| `OP-100` | Cat. A célula acabado sobre apoyos rectificados | 2 | 8,0 × 6,0 | 96,00 | `hipotesis_de_diseno` · Ubicada aguas abajo de `OP-90` sobre cunas no abrasivas |
| `OP-120` | Cat. A célula lavado HP galerías `CIG-5` | 3 | 8,5 × 7,5 | 191,25 | `hipotesis_de_diseno` · Colector dirigido y secado vacío (`<= 1,5 mg` galerías) |
| `OP-130` | Cat. A célula (comp. `CEMB-ZBK200-TA`) | 2 | 6,0 × 6,0 | 72,00 | `hipotesis_de_diseno` · Cuerpo `2,9×1,8` + taladrado radial y aspiración seca |
| `OP-140` | Cat. B banco ergonómico asistido | 2 | 5,0 × 4,0 | 40,00 | `hipotesis_de_diseno` · Boroscopio, calibre brida, aceitado protector |
| `OP-95` (cond.) | Cat. A célula superacabado condicional | 1 | 6,5 × 6,5 | 42,25 | `reserva_condicionada` · Fuera de las `30` uds cigüeñal; entra si `PC-CIG-6` detecta `Ra > 0,25 µm` en cota (fuera de línea en `I`; bahía puenteada entre `OP-90` y `OP-100` en `U`; `freq = 0`) |
| **Subtotal Prod.** | **124 base (`5.858,75 m²`) + 1 `OP-95`** | **125** | — | **5.901,00** | Conserva lotes de preparación `20` (culata), `200/1.000` (cigüeñal) y `1.000` (tapa) |
| `ALM-PT` | Almacén terminado 3 familias (`3N`) | — | 107,4 × 65,4 | 7.023,96 | `dato_registrado` · 10 pasillos internos `4,2 m` incluidos (`1.607` bast./familia) |
| `ALM-ENT` | Almacén preformas + vacíos (`2N`) | — | 57,9 × 51,8 | 2.999,22 | `dato_registrado` · Cubre `1.251` pos. (`1.260` inst.) con pasillos `4,2 m` incluidos |
| `SUP-01-07-OP-IN` | Playa cubierta muelles entrada | — | 12,0 × 42,0 | 504,00 | `hipotesis_de_diseno` · Adosada directamente a la fachada de muelles y contigua a `ALM-ENT` (`12,0 m` en `I` / `42,0 m` en `U`) y `REC-AL` sin troncal interpuesto (`~323` bast./día preformas + hasta `~301` vacíos/día = `~624 mov/día`); pendiente pico y nº muelles (`UNE-EN 1398`) |
| `SUP-01-07-OP-OUT` | Playa cubierta preparación y expedición | — | 12,0 × 50,0 | 600,00 | `hipotesis_de_diseno` · Adosada directamente a fachada de muelles y contigua al frente largo de `ALM-PT` (`50,0 m`) sin troncal interpuesto (`~301` bast. PT/día en `249` días, sin retorno de vacíos); pendiente pico/puertas |
| `WIP-CUL-1`, `WIP-TAP-1` | Buffers discretos Al (`4×12` + `4×8 m`) | — | Varios | 80,00 | `hipotesis_de_diseno` · `WIP-TAP-1` absorbe los `6` bastidores de `SUP-02` sin duplicidad |
| `WIP-CIG-1/2A/2B/3` | Buffers discretos Fe (`9×4`, `5×8`, `5×8`, `4,5×8`) | — | Varios | 152,00 | `hipotesis_de_diseno` · `WIP-CIG-2A` formación cesta `4->36` (`40 m²`); `WIP-CIG-2B` playa interior ventilada de enfriamiento en aire ambiente dentro de nave (`40 m²`) |
| `Q-REC-AL/FE`, `Q-CUL`, `Q-TAP`, `Q-CIG-90/120/FIN` | Cuarentenas localizadas (`7` recintos) | — | Varios | 130,00 | `hipotesis_de_diseno` · Cada recinto contiguo a su punto de detección (`Q-CIG-90` `4×2` en `I` / `2×4` en `U`; `Q-CIG-120` `2×4`; `Q-CIG-FIN` `16 m²` junto a `OP-140`) |
| `SUP-03` | Laboratorio CMM y extracción Al/Fe | — | Varios | 240,00 | `reserva_condicionada` · Fachada Norte exterior en `I` y `U`; extracción segregada Al/Fe como hipótesis preventiva (no cláusula ISO); blanco `<= 10 %` y `VDA 19.1`; sin nº CMM, plantilla, lotes ni `20 °C`; `ISO 16232:2018` pendiente de texto íntegro |
| `SUP-04` | Herramientas, utillajes, repuestos, mant. | — | Varios | 360,00 | `hipotesis_de_diseno` · Fachada Norte exterior en `I` y `U`; acceso común a las tres familias |
| `SUP-05-06` | Virutas segregadas, lodos CBN y salas téc. | — | Varios | 540,00 | `hipotesis_de_diseno` · Fachada Norte exterior en `I` y `U`; central común de fluidos **sin seleccionar**; 3 aleaciones + lodos separados |
| `SUP-08` | Bloque social, comedor/office y oficinas (`3` plantas) | — | `PB`: `36×20 + 18×10 + 10×6` | **960,00** *(PB)* / **2.400,00** *(total)* | `hipotesis_de_diseno` · `960,00 m²` en PB (`720` vestuarios/duchas/aseos incl. PMR/botiquín `20 m²`/recepción + `180` comedor `84` plazas + `60` cocina `P <= 20 kW` abierta a `y = 0`) + `1.440,00 m²` en `P2+P3` sobre `36×20 m` (sector administrativo `RD 164/2025` art. 4); dimensionado para base `96` directos + `12` indirectos taller + `42` oficina (`ADI -> ADE`), manteniendo `null` la nómina de [dimensionado de plantilla](dimensionado-plantilla.md) |
| **Total neto** | **42 bloques canónicos (`49` rect. `I` / `48` `U`; sin pasillos)** | — | — | **19.490,18** *(PB)* / **20.930,18** *(constr.)* | **Excede por sí solo la envolvente previa de `12.000,00 m²`** |

### Contraste en igualdad de programa y superficie (`I` vs `U`)

Ambos esquemas encajan los `42` bloques canónicos (`49` rectángulos funcionales
en `I` y `48` en `U` al desagregar `SUP-08` en `PB`, comedor y office, y `CUL-01`
en sub-bahías; `19.490,18 m²` netos en PB / `20.930,18 m²` construidos con
`P2+P3`) dentro de **`29.250,00 m²` brutos en planta baja** (**`30.690,00 m²`
construidos totales**). Treinta y nueve de los cuarenta y dos bloques canónicos (`46`
rectángulos en `I`, `45` en `U`) conectan físicamente con pasillos vehiculares
(`>= 4,2 m`), mientras los tres recintos de planta baja de `SUP-08` (`SUP-08-PB`,
`SUP-08-COM`, `SUP-08-OFF`) mantienen acceso peatonal exclusivo (`ped_only`). La
red vehicular es conexa, **carece de fondos de saco en todos los ramales internos
de máquinas (`BR-*`)**, incorpora `2` pasos directos de `2,00 m` entre almacenes
y playas de muelle contiguos sin troncal interpuesto (`ALM-ENT ↔ OP-IN` y
`ALM-PT ↔ OP-OUT`) y guarda separación física estricta Al vs Fe
(`5,0 m`, `TRUNK-SEP-FE`):

| Concepto de superficie / geometría | Alternativa `I` (`234,0 × 125,0 m`) | Alternativa `U` (`195,0 × 150,0 m`) | Observación técnica |
| --- | ---: | ---: | --- |
| Bloques funcionales netos en PB (42 canónicos) | 19.490,18 m² (66,63 %) | 19.490,18 m² (66,63 %) | Paridad exacta de programa PB (+`1.440,00 m²` `P2+P3` -> `20.930,18 m²` netos) |
| Pasillos vehiculares troncales (`5,0–5,8 m`) y ramales (`4,2–4,5 m`) | 5.792,00 m² (`17` tramos) | 5.745,05 m² (`17` tramos) | No duplica pasillos internos de `ALM-PT`/`ALM-ENT` |
| Corredores peatonales (`1,5 m`) | 167,10 m² (`6` tramos) | 262,05 m² (`4` tramos) | Separación física peatón–vehículo (`RD 486/1997`, `ISO 14122-2`) |
| **Residuo geométrico de empaquetado (PB)** | **3.800,72 m² (12,99 %)** | **3.752,72 m² (12,83 %)** | Huecos residuales del empaquetado; **no equivale a retícula de pilares ni patio exterior de tráiler** |
| **Superficie construida total incl. `P2+P3`** | **30.690,00 m²** | **30.690,00 m²** | `29.250,00 m²` huella PB + `1.440,00 m²` plantas altas de `SUP-08` |
| Contacto directo almacén–playa en fachada de muelles | `ENT–IN`: `12,0 m` · `PT–OUT`: `50,0 m` | `ENT–IN`: `42,0 m` · `PT–OUT`: `50,0 m` | Cero viales troncales interpuestos entre almacenes y playas exteriores |
| Separación `OP-70` (inducción) ↔ `OP-90` (aceite CBN) | **24,36 m** | **6,30 m** | Desacoplamiento térmico/riesgo a favor de `I` (`U` solo deja `6,30 m` tras `TRUNK-CIG-M`) |
| Limitaciones constructivas abiertas | Retirada de cuerpos `5×4 m` por ramales `4,2 m` exige ventana de parada (`RD 1215/1997`); paso peatonal entre zona Al y Fe sobre cabeceras Este | Igual límite `5×4 m` en ramales `4,2 m`; `SUP-03/04/05-06` ya quedan en fachada Norte exterior (`y = 140..150 m`) | Ambas alternativas requieren verificar retícula de pilares, sectorización `RD 164/2025` (incl. sector `SUP-08`) y patio exterior |

Catalogación explícita de todos los cruces puntuales inevitables e interfaces paralelas continuas de segregación (`RD 486/1997`):

| ID | Coordenadas (m) | Flujos implicados | Tratamiento / riesgo remanente |
| --- | --- | --- | --- |
| `CR-I-01` | `(17,00, 60,40)` | Transferencia `SUP-01-07-OP-IN -> REC-AL / ALM-ENT` vs `TRUNK-W-REC / TRUNK-W-HOR` | Regulación en esquina de recepción Al con espejos sin invadir paso directo `ALM-ENT ↔ OP-IN` |
| `CR-I-02` | `(54,30, 64,90)` | Recepción acero/barras hacia `OP-10 / WIP-CIG-1` vs tráfico Al N–S en `TRUNK-W-INT` (`5,0 m`) | Cruce ortogonal señalizado con prioridad para barras de forja sobre `TRUNK-W-INT` |
| `CR-I-03` | `(137,60, 80,50)` | Viruta Al cerrada (`CUL-01/TAP-01 -> SUP-05-06`) vs acero en `TRUNK-SEP-FE` (`5,0 m`) | Contenedores cerrados por lote con franja horaria controlada hacia zona Norte |
| `CR-I-04` | `(162,85, 40,00)` | Peatones `PED-SUP-N / PED-SUP-E -> PED-N-CIG1` vs extremo Este `TRUNK-AL-C` (`5,0 m`) | Paso peatonal balizado con barrera de retención y espejo (`RD 486/1997`) |
| `CR-I-05` | `(91,00, 93,10)` | Maniobras cigüeñal (`OP-70/OP-60-110/OP-100 -> OP-90`) y retirada equipos `5×4 m` sobre `BR-CIG` (`4,2 m`) | Regulación de prioridad/sentido alterno sobre `BR-CIG` y despeje programado en mantenimiento (`RD 1215/1997`) |
| `CR-I-06` | `(162,85, 80,50)` | Peatones `PED-SUP-E -> PED-N-CIG1` vs desembocadura Este de `TRUNK-SEP-FE` (`5,0 m`) | Paso peatonal protegido con quitamiedos y señalización prioritaria en cabecera |
| `CR-I-07` | `(162,85, 105,90)` | Peatones `PED-N-CIG2 -> PED-N-CIG3` vs desembocadura Este de `TRUNK-N-E` (`5,4 m`) | Paso peatonal protegido en encuentro `PED-N-CIG / TRUNK-N-E` con control visual en giro |
| `CR-U-01` | `(6,00, 79,90)` | Muelles Oeste `OUT` (Sur) y `IN` (Norte) en la misma fachada | Separación física interior `5,0 m` (`TRUNK-DIV-W`) con contacto directo a almacenes; **riesgo remanente exterior** |
| `CR-U-02` | `(60,40, 84,15)` | Recepción aluminio `SUP-01-07-OP-IN -> REC-AL` vs `TRUNK-MID1` (`5,0 m`) | Paso balizado sobre `TRUNK-MID1` respetando paso directo `ALM-ENT ↔ OP-IN` |
| `CR-U-03` | `(109,90, 89,90)` | Retornos aluminio `TAP-01/CUL-04/TAP-04 -> ALM-PT` vs tráfico transversal `TRUNK-MID2 / BR-CORE` | Regulación de intersección en eje `TRUNK-MID2` manteniendo segregación Al vs Fe |
| `CR-U-04` | `(135,00, 123,90)` | Reentrada acabada `OP-100 -> WIP-CIG-3 -> OP-120` (cunas no abrasivas) vs `OP-60-110 -> OP-70` y lodos `OP-90 -> SUP-05-06` en `TRUNK-CIG-M` | Flujo regulado y segregado dentro de la pierna acero sin invadir aluminio |
| `CR-U-05` | `(156,75, 40,00)` | Peatones salida PB vestuarios (`PED-PROD-W / PED-SUP-W`) vs `TRUNK-S-E` (`5,0 m`) | Paso peatonal balizado con barrera de retención y espejo junto a acceso Sur de `CUL-01` (`RD 486/1997`) |
| `CR-U-06` | `(194,25, 110,50)` | Peatones corredor `PED-E` vs desembocadura Este de `TRUNK-SEP-FE` (`5,0 m`) | Paso perimetral Este protegido con quitamiedos en cabecera de `TRUNK-SEP-FE` |
| `CR-U-07` | `(194,25, 123,90)` | Peatones `PED-E` hacia zona Norte acero/apoyos vs desembocaduras `TRUNK-CIG-M` y `TRUNK-N` | Paso balizado y protegido con señalización de prioridad y control visual |

- **Interfaces paralelas continuas de segregación (`RD 486/1997`):** además de los cruces puntuales, los bordes largos paralelos sin paso transversal —en `I`, `PED-PROD-W / PED-SUP-N || SUP-08-PB / TRUNK-AL-C` y `PED-N-CIG1..3 || TRUNK-E-INT`; y en `U`, el frente de acceso de `SUP-08-PB || TRUNK-S-E` y el corredor perimetral `PED-E || BR-U4 / enlaces CIG`— requieren barandilla/defensa física continua, dejando pasos únicamente en las cabeceras catalogadas.

### Intralogística, unidades de transferencia y matriz O–D Manhattan

La red de cálculo proyecta puertos en **todos los pasillos vehiculares
adyacentes (`>= 4,2 m`)** más **pasos directos de `2,00 m`** entre cada
almacén y playa contigua en fachada de muelles (`S-01`, `S-02`),
eliminando desvíos artificiales de extremo de pasillo y anulando la antigua
penalización por vial troncal interpuesto. Al ubicarse cada puerto en el
centroide de frente de células largas sin subdividir, algunos traspasos contiguos
(p. ej. `G-09` o `G-10`) miden el recorrido entre centroides por pasillo, sesgo
local que no altera la lectura macro dominada por `L-01..L-06`, `C-01` y
`Q-S-TAP-*`. Los almacenes `ALM-PT` y `ALM-ENT` conservan igual recorrido interior
de pasillo (`4,2 m`) en ambas geometrías, que se cancela en `Δ(U − I)`.

Unidades de carga y transferencia adoptadas:
- **Bastidor de almacén (`12` piezas, `1,20 × 1,00 m`):** `25.289 viajes/año`
  en entrada y `25.000 viajes/año` en salida por familia. Para cigüeñal,
  `propuesta-embalaje-ciguenal.json` registra orientación longitudinal de
  `726,7 mm` en patrón `[1, 4, 3]` (`332,26 kg` netos terminado / `~365 kg`
  forja; encaje interior propio y tara pendientes de validar).
- **Bandeja interoperación / cuna no abrasiva (`4` piezas):** `75.866
  viajes/año` por familia (`56,8–62,6 kg` culata, `22,3–23,1 kg` tapa,
  `110,8–121,7 kg` cigüeñal netos; tras `OP-90` siempre cunas no abrasivas sobre
  apoyos principales). Superan los pesos de referencia de la Tabla 2 INSST
  (`15/20/25 kg`) y requieren manipulación asistida (`RD 487/1997`).
- **Cesta térmica `36` piezas (`WIP-CIG-2A -> OP-80 -> WIP-CIG-2B -> OP-90`):**
  `8.430 viajes/año` (`~1.095 kg` netos en forja). `OP-70 -> WIP-CIG-2A` circula aún en
  bandejas de `4` (`75.866 viajes/año`).
- **Contenedor viruta/lodo (`500 kg` estudio):** `883` (`~441,02 t/año`
  `AlSi7MgCu0.5` proxy `PF-CUL-02`), `123` (`~61,15 t/año` `EN AC-46000`) y
  `1.654` (`~826,78 t/año` remoción bruta `42CrMo4 +QT` en `W-03A`; los lodos
  CBN en `W-03B` miden distancia con frecuencia `ND` para no duplicar masa).

| Grupo de flujo (`Pares` / criterio) | `I` (km/año ida) | `U` (km/año ida) | `Δ (U − I)` (km) | Lectura y límites |
| --- | ---: | ---: | ---: | --- |
| Logística entrada (`L-01`, `L-02`, `L-03A`: `IN->OP-10`, `L-03B`: `OP-10->ALM-ENT`) | 2.104,05 | 6.484,10 | +4.380,05 | **Ventaja de `I`**: `IN -> REC-AL -> ALM-ENT` (`14,25` + `6,75 m`) e `IN -> OP-10` (`10,10 m`) quedan agrupados en fachada Oeste; en `U`, el frente compartido Oeste alarga `L-01..L-03A` (`43,65 / 36,15 / 88,30 m`) |
| Culata (`L-04`, `C-01..C-05`) | 11.626,80 | 13.276,73 | +1.649,93 | **Ventaja de `I`**: `ALM-ENT -> CUL-01` es inmediato al Sur-Oeste (`44,33 m` en `I` frente a `148,75 m` en `U`) |
| Tapa de culata (`L-05`, `T-01..T-05`) | 6.799,29 | 5.191,93 | −1.607,36 | **Ventaja de `U`**: `TAP-01` queda junto a `ALM-ENT` (`L-05 = 20,30 m` vs `70,85 m` en `I`) |
| Cigüeñal (`L-06`, `G-02..G-15`) | 16.997,52 | 19.393,17 | +2.395,65 | `I` alinea descarga hacia `ALM-PT` en extremo Este (`G-15` y `G-08` más contenidos); `U` asume retorno completo al Oeste |
| Expedición y retornables (`S-01`, `S-02`) | 150,00 + 150,00 | 150,00 + 150,00 | 0,00 | Ambos pares caen a paso directo **`2,00 m`** sin troncal interpuesto (`300,00 km/año` totales simétricos en `I` y `U`) |
| Muestreos `SUP-03` (`Q-S-TAP-CMM` + `Q-S-TAP-EXT` desde `TAP-03`; resto `ND`) | 3.128,55 | 1.471,77 | −1.656,78 | `Q-S-TAP-CMM` (`15.174`) y `Q-S-TAP-EXT` (`1.012`) son **cota superior sin agrupación en lote**; favorecen el frente Norte de `U` (`90,35` vs `193,80 m`) |
| Residuos (`W-01`, `W-02`, `W-03A`; `W-03B = ND`) y `COND-01/02` (`freq = 0`) | 341,18 | 201,38 | −139,80 | `W-03B` (`OP-90 -> SUP-05-06` en `ND` sin duplicar masa): `22,88 m` en `I` frente a `121,00 m` en `U` |
| **Total cuantificado (ida / ida y vuelta `2×`)** | **41.297,39 / 82.594,78** | **46.319,08 / 92.638,16** | **+5.021,69 (+12,16 %)** | Permanecen en **`ND`**: `Q-S-CUL`, `Q-S-CIG-120/140`, `QT-01..05C`, `W-03B` |

El detalle completo de los `52` pares (`L-*`, `C-*`, `T-*`, `G-*`, `S-*`,
`COND-01/02`, `Q-S-*`, `QT-*`, `W-*`) y las posiciones candidatas de buffer
discreto (`WIP-CUL-1`, `WIP-TAP-1`, `WIP-CIG-1`, `WIP-CIG-2A/2B`, `WIP-CIG-3`)
reside en `encaje-espacial-iu.json#/intralogistica_y_distancias` y en el HTML a
escala. Con los `7` recintos de cuarentena contiguos a su punto de detección
(`QT-05A = 2,00 m / 20,00 m`, `QT-05B = 14,75 m / 14,25 m`, `QT-05C = 5,50 m /
5,10 m`) y los almacenes en fachada directa de muelles (`S-01 = S-02 =
2,00 m`), la alternativa `I` resulta ahora `5.021,69 km/año` más corta en
recorrido cuantificado (`+12,16 %` en `U`), manteniendo mayor separación
`OP-70↔OP-90` (`24,36 m` vs `6,30 m`), mientras `U` acorta tapas (`L-05`),
muestreos (`Q-S-TAP-*`) y residuos agregados e integra fachada Norte para
`SUP-03/04/05-06`: en aquel estadio paramétrico previo la elección quedaba
abierta (cerrada después en la
[decisión `I-50` frente a `U-50` comercial](#decisión-de-configuración-interior-de-referencia-i-50-comercial-frente-a-u-50-comercial)).

### Consecuencias sobre emplazamiento, sensibilidad en altura y transporte aéreo

En la **etapa previa sin compactar (`3N/2N · 4,2 m` de `encaje-espacial-iu.json`)**,
ninguna de las dos candidaturas activas de
[definición del emplazamiento](definicion-emplazamiento.md) admitía en una sola
planta la huella bruta común de **`29.250,00 m²` en PB (`30.690,00 m²`
construidos totales con `P2+P3` de `SUP-08`)**:

| Candidatura | Parcela (m²) | Techo ocupación PB (m²) | Edificabilidad total (m²) | Altura máx. | Consecuencia verificada (etapa previa `29.250 m²` PB / `3N/2N`) |
| --- | ---: | ---: | ---: | ---: | --- |
| `ESP-ARA-01` · PLATEA `LI-1.7` | 35.200,36 | 24.640,25 | 35.200,36 | — | Supera su techo de ocupación PB (déficit `4.609,75 m²` frente a `29.250 m²`), pero **mantiene `+4.510,36 m²` de margen en edificabilidad total** (`35.200,36 > 30.690,00`); estudiar mayor altura/entreplantas |
| `ESP-ARA-03` · PLAZA `ALI-30` | 33.773,00 | 25.329,75 | 40.529,00 | — | Supera su techo PB (déficit `3.920,25 m²` frente a `29.250 m²`), pero **mantiene `+9.839,00 m²` de margen en edificabilidad total** (`40.529,00 > 30.690,00`); viable en edificabilidad si se compacta la huella |

Al aplicar el **redibujo comercial compactado (`5N/5N · 3,60 m` en
`encaje-comercial.json`, detallado más abajo)**, la huella cae a
**`23.774,52 m²` PB (`I-50` comercial)** / **`24.163,60 m²` PB (`U-50`
comercial)**, de modo que **sí cumple el techo de ocupación PB** en ambas
parcelas (`+865,73` / `+1.555,23 m²` en `I-50`; `+476,65` / `+1.166,15 m²` en
`U-50`), pero **sigue sin admitir los exteriores completos** (patios de `32 m`,
vial PCI, retranqueos y aparcamiento: `49.408,32 m²` base en `I-50` y
`44.151,20 m²` en `U-50`).

Sensibilidad exacta de huella en planta al elevar niveles de estantería
(`disponer` con pasillo `4,2 m` y `1.607` / `1.251` bastidores, conservando
`1.440,00 m²` de `P2+P3` en `SUP-08`):

| Caso | Niveles `ALM-PT` / `ALM-ENT` | `ALM-PT` (m²) | `ALM-ENT` (m²) | Suma almacenes (m²) | Ahorro suelo vs `3N/2N` (m²) | Nave aprox. PB (m²) | Total construido con `P2+P3` (m²) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Base histórica previa | `3N / 2N` | 7.023,96 | 2.999,22 | 10.023,18 | 0,00 | 29.250,00 | 30.690,00 |
| Sensibilidad `S1` | `4N / 2N` | 5.369,34 (`82,1×65,4`) | 2.999,22 | 8.368,56 | 1.654,62 | 27.595,38 | 29.035,38 |
| Sensibilidad `S2` | `4N / 3N` | 5.369,34 | 2.085,72 (`54,6×38,2`) | 7.455,06 | 2.568,12 | 26.681,88 | 28.121,88 |
| Sensibilidad `S3` | `5N / 3N` | 4.434,12 (`67,8×65,4`) | 2.085,72 | 6.519,84 | 3.503,34 | 25.746,66 | 27.186,66 |

La [ficha de parcela](../specs/especificacion-parcela.md#cribado-con-almacenamiento-en-altura)
contrasta S2 y S3 con los techos de ocupación y con la reserva inicial de
aparcamiento y espera. Superado aquel primer ensayo sin compactar (`29.250 /
28.500 m²`), el redibujo comercial en paridad de `I-50` y `U-50` sobre el
programa común de **125 puestos base + reserva `OP-95`** (`14.845,43 m²` netos
en PB / `16.285,43 m²` netos construidos con `P2+P3` de `SUP-08`) adopta
almacenes **`5N/5N` con pasillo de retráctil de `3,60 m`** (`ALM-PT` `66,6 ×
59,4 m = 3.956,04 m²`; `ALM-ENT` `42,4 × 28,4 m = 1.204,16 m²`; ahorro neto de
**`4.862,98 m²`** frente a `3N/2N` a `4,2 m`), `TAP-01 E1` (`6` uds), `2` tornos
`OP-20` (`8,389 × 6,500 m`/ud.), `5` lavadoras `CUL-03` (`7,254 × 6,780 m`/ud.,
frente íntegro de `36,27 m` a `BR-AL5`), `4` centros `OP-30–50` con envolvente
`Komatsu GPM320` (`9,80 × 8,68 m`/ud.) y `WIP-CIG-2B` (`40 m²`, `3` cestas = `108`
piezas):

| Magnitud de encaje comercial compactado (`5N/5N · 3,60 m`) | `I-50` comercial | `U-50` comercial |
| --- | ---: | ---: |
| Dimensiones de nave (m) | `204,6 × 116,2` | `193,0 × 125,2` |
| Superficie bruta PB / construida con `SUP-08` (m²) | `23.774,52 / 25.214,52` | `24.163,60 / 25.603,60` |
| Separación Al/Fe y `OP-70 ↔ OP-90` (m) | `5,00` / `34,56` | `5,00` / `6,00` |
| Contacto almacén–muelle exterior (`OP-IN` / `OP-OUT`, m) | `42,0` O / `12,0` E (desacoplados) | `12,0` O / `12,0` O (frente común, `5,0 m` div.) |
| Contacto interior almacén–playa (`ENT–IN` / `PT–OUT`, m) | `12,0` / `50,0` (sin troncal) | `42,0` / `50,0` (sin troncal) |
| Cruces puntuales catalogados | `6` (`CR-I-COM-01..06`) | `8` (`CR-U-COM-01..08`) |
| Recorrido O–D cuantificado ida / i+v (km/año) | `40.047,95 / 80.095,90` | `43.000,97 / 86.001,94` (`+7,37 %`) |
| Revalidación `CUL-01` local (`6` pares `(1,1,1,1)`) | Invariante (`dx = −23,4 m`; diff `0,0 m`) | DES `comprobar=True`: `7.000/7.000`, déficit `0`, util. máx. `88,21 %` |
| Margen techo PB en `PLATEA` / `PLAZA` (m²) | `+865,73` / `+1.555,23` (cumple techo PB) | `+476,65` / `+1.166,15` (cumple techo PB) |
| Rectángulo exterior cribado base / sensibilidad (m²) | `49.408,32` / `52.792,32` | `44.151,20` / `46.652,80` |

En `I-50` comercial los bloques de acero Row 1 quedan enrasados al troncal
`TRUNK-CIG` y los apoyos `SUP-03/05-06/04` se sirven directamente desde ese eje,
conservando `6` cruces puntuales (`CR-I-COM-01..06`) y retirando los antiguos
`CR-I-07` y `CR-I-08`. En `U-50` comercial el corredor peatonal `PED-E` cruza
por separado `TRUNK-SEP-FE` (`CR-U-COM-06`), `TRUNK-CIG-M` (`CR-U-COM-07` en
`y = 98,5 m`) y `TRUNK-N` (`CR-U-COM-08` en `y = 112,7 m`), mientras la
reordenación de `CUL-01` (`CUL-A-A/B` y `BASE-MAN-CUL` al Sur, manteniendo `9+21+20`
en bahías separadas) elimina el antiguo cuello del `97,98 %` en `CUL-CIERRES` y
permite operar sin paradas con los mismos `4+2 = 6` pares internos. En ambas
naves hay **cero fondos de saco en ramales internos de máquina (`BR-*`)**,
aunque persisten sendos extremos troncales perimetrales heredados de los planos
previos: `TRUNK-E-INT` en `I` (`37,5 m` al Sur de `TRUNK-AL-C` hasta fachada Sur
para servir el frente de `ALM-PT`, con bolsa contigua de maniobra de `19,5 ×
16,0 m` al Sur de `SUP-08-PB`) y `TRUNK-DIV-W` en `U` (`42,4 m` al Oeste de
`TRUNK-MID1` confinado entre `OP-OUT` y `OP-IN` hasta fachada Oeste). Para la
banda Sur de aparcamiento se aplica `P_S = ceil(A_aparcamiento / L_nave)`
(`41 m` base / `49 m` sensibilidad en `I`; `44 m` / `52 m` en `U`; mantener la
banda histórica fija de `43 m` en `I` daría `49.985,52 m²`, aún `< 50.000 m²`).
Aunque ambas huellas cumplen el techo PB y edificabilidad de `PLATEA LI-1.7` y
`PLAZA ALI-30`, ninguna cabe con el programa exterior (quedan apenas `1.109–
2.926 m²` antes de patios `32 m`, vial PCI y retranqueos). El registro y plano a
escala con marcadores sin desplazamiento residen en
`data/distribucion-planta/resultados/encaje-comercial.json` y
[encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html);
la capacidad residual de la retráctil a `7,2 m` y la recogida de bastidor a
ras de suelo permanecen como condiciones operativas abiertas de detalle.

### Decisión de configuración interior de referencia (I-50 comercial frente a U-50 comercial)

Al integrar los resultados geométricos en paridad del registro SQLite `data/distribucion-planta/resultados/encaje-comercial.json` ([plano HTML](../data/distribucion-planta/resultados/encaje-comercial.html))
con el contraste dinámico simétrico de [`contraste-manutencion-comercial-iu.json`](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-50-y-u-50-comerciales)
sobre los cuatro criterios de decisión acordados:

| Criterio de decisión (`5N/5N · 3,60 m · E1 · 2 OP-20`) | `I-50` comercial (referencia elegida) | `U-50` comercial (contingencia compacta) | Lectura comparativa |
| --- | --- | --- | --- |
| **(a) Flota total requerida** | `3+4+1 = 8` pares + `6` locales `CUL-01` = **`14` pares** (`Al 64,31 %`, carga `5,132`; mínima `2+4+1` entrega `7.919 / 7.937 / 7.922`, `−1` culata sobre `7.920` con `0,54 h-máq.` bloqueo) | `3+4+1 = 8` pares + `6` locales `CUL-01` = **`14` pares** (`Al 71,27 %`, carga `5,188`; mínima `3+3+1` satura `Fe` al `99,07 %`, cae a `7.896` cigüeñales y `27,45 h-máq.` bloqueo) | Paridad de flota base, con mayor holgura de aluminio (`6,96` puntos) y margen ante flota mínima a favor de `I-50` |
| **(b) Distancias anuales y estabilidad** | **`40.047,95 km/año` ida** (`80.095,90` i+v); vuelta al ritmo `7,78..19,16 h` (`base` acero: `63,300 pz/h` con saldo `2` frente al nominal `7.922`; saldo `0` con `4+5+1`); espera en `G-07` (`3` plazas): `0,00 h` por destino / `0,34 h` por medio | `43.000,97 km/año` ida (`86.001,94` i+v, **`+7,37 %`**); vuelta al ritmo `7,78..19,16 h` y absorción estricta en `10,63 / 39,06 / 16,32 h` en acero; espera en `G-07` (`3` plazas): `0,00 h` por destino / `0,06 h` por medio | Ahorro de `2.953,02 km/año` ida (`5.906,04` i+v) en `I-50` e igual vuelta al ritmo en `base`, mientras `U-50` completa la absorción estricta con flota base y en `I-50` `base` quedan `2` piezas de saldo frente al nominal en las tres averías de acero (saldo `0` con refuerzo `4+5+1`) |
| **(c) Seguridad, cruces y muelles** | **`OP-70 ↔ OP-90 = 34,56 m`**; **`6` cruces** (`CR-I-COM-01..06`); muelles desacoplados (`42,0 m` O / `12,0 m` E); `TRUNK-E-INT` (`37,5 m`) con bolsa `19,5×16,0 m` | `OP-70 ↔ OP-90 = 6,00 m`; **`8` cruces** (`CR-U-COM-01..08`); playa Oeste común (`12,0 / 12,0 m`, `5,0 m` div.); `TRUNK-DIV-W` (`42,4 m`) confinado | Ventaja neta de `I-50` en separación térmica/viruta CBN, menor número de cruces y operación independiente IN/OUT |
| **(d) Huella bruta y parcela exterior** | **`204,6 × 116,2 m` (`23.774,52 m²` PB / `25.214,52 m²` constr.)**; caja cribado **`49.408,32 m²`** (`52.792,32 m²` sens.; `49.985,52 m²` con `43 m`) | `193,0 × 125,2 m` (`24.163,60 m²` PB / `25.603,60 m²` constr.); caja cribado **`44.151,20 m²`** (`46.652,80 m²` sens.) | `I-50` ahorra `389,08 m²` de nave y exige `o >= 48,12 %`, con `+5.257,12 m²` de diferencia entre cajas de parcela base por el doble patio |

Se selecciona **`I-50` comercial (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²`
construidos)** como **configuración interior de referencia** para alimentar la
fase siguiente de diseño de detalle conforme a `VDI 5200 Blatt 1` (desglose de
plantilla directa e indirecta, nómina, `SUP-08` y aparcamiento definitivo). No
añade flota respecto a `U-50` (`14` pares totales), aporta mejor reserva en
aluminio (`64,31 %` frente a `71,27 %`), ahorra `2.953,02 km/año` ida en tráfico
interno, multiplica por casi seis la separación física entre inducción `OP-70`
y rectificado CBN en aceite `OP-90` (`34,56 m` frente a `6,00 m`), reduce a
`6` los cruces puntuales y desacopla los patios exteriores de recepción (`42,0 m`
Oeste) y expedición (`12,0 m` Este).

La selección de `I-50` comercial orienta el cribado hacia una parcela apta para
el rectángulo exterior de **`288,6 × 171,2 m` (`49.408,32 m²` base; `52.792,32 m²`
en sensibilidad de `35 m` y `334` plazas)**, o contorno equivalente de ocupación
`>= 48,12 %` y edificabilidad `>= 0,5103 m²/m²` en base (`>= 45,03 %` / `0,4776`
en sensibilidad), verificando por separado contorno útil, techos sobre
superficie computable, retranqueos y maniobras, con doble patio de `32 m` al
Oeste y al Este, enlace pesado perimetral por el Norte separado del acceso social
al Sur y reserva de ampliación de fachada en `OP-OUT` si se requieren `>= 3`
puertas (`3 × 4 m + 2 m` por extremo `= 16 m`); los detalles quedan fijados en la
[ficha de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-i-50-comercial).
Se mantiene **`U-50` comercial (`193,0 × 125,2 m`) como contingencia documentada
de parcela compacta o frente logístico único** (parcelas útiles entre
`~44.151` y `49.408 m²`), condicionada a mitigar explícitamente la proximidad
`OP-70 ↔ OP-90` (`6,00 m`), programar las maniobras en la playa Oeste compartida,
restringir o ampliar los frentes de `12,0 m` y dotar regla operativa o portón de
servicio para el tramo confinado `TRUNK-DIV-W` (`42,4 m`). Ni `PLATEA LI-1.7` ni
`PLAZA ALI-30` admiten los exteriores de ninguna de las dos configuraciones.

Subir de `3N/2N` a `4N–5N/3N` exige comprobar en detalle las holguras verticales
`Y3` (`100 mm` a `6 m` / `125 mm` a `9 m`, `UNE-EN 15620:2022`), cálculo estructural de segundo orden (`φ_uls >= 1/500`, `Qph`, impacto `2,5/1,25 kN` y deformación de losa, `UNE-EN 15512:2021+A1:2024`), inspección `PRSES`/experta `<= 12 meses` (`UNE-EN 15635:2010`), `Ast` de carretilla retráctil/transelevador, gálibo bajo cercha y protección PCI/RSCIEI (`RD 164/2025`).

**Nota cualitativa sobre transporte aéreo y entreplantas:** elevar únicamente
buffers WIP aporta como máximo **`<= 232 m²`** de ahorro directo en planta baja;
una reducción significativa de huella exige combinar estanterías más altas con
entreplantas técnicas (`SUP-03/04`, además de las plantas `P2+P3` de `SUP-08` ya
contabilizadas) o transporte aéreo por monorraíl/pórtico.
La [referencia visual ilustrativa](https://www.youtube.com/watch?v=ZkQfKeqALyE)
muestra el concepto industrial de flujo elevado, con carácter **estrictamente
visual y no normativo**. Cualquier solución aérea o en entreplanta queda
condicionada a: `UNE-EN 619:2022` (§4.2.6 resguardos/bandejas contra caída de
cargas; §4.20.8.1–4 `>= 1,0 m` en puertas/pasos/escaleras, `>= 0,5 m` lateral
hasta `2,5 m` y vertical sobre máquinas/tráfico, `<= 0,2 m/s` sobre puestos),
`UNE-EN ISO 14122-1/2/3:2017` (jerarquía de acceso, `h >= 2.100 mm`,
`w >= 800/1.000 mm`, barandillas `1.100 mm` si caída `> 500 mm` y rodapié
`>= 100 mm`), `RD 1215/1997` Anexo II y `RD 164/2025` (rociadores).

### Marco normativo verificado y pendientes

| Norma / fuente | Origen verificado | Cláusulas y límites clave aplicados al encaje |
| --- | --- | --- |
| `RD 164/2025` (`BOE-A-2025-7190`) | BOE (en vigor `10/05/2025`, deroga `RD 2267/2004`; art. 4) | Nuevo RSCIEI; exige cumplimiento de CTE DB-SI y **sector independiente del industrial cuando una actividad administrativa subsidiaria supere `250 m²`** (`SUP-08` suma `2.400 m²` en `3` plantas). Sectorización y rociadores de la nave (`23.774,52 m²` PB en `I-50` comercial; `29.250,00 m²` PB en el antecedente `encaje-espacial-iu.json`; `OP-70`, `OP-90`, `SUP-05-06`) pendientes de carga de fuego real |
| `RD 486/1997` (`BOE-A-1997-8669`) | BOE Anexo I.5 | Puertas exteriores `>= 0,80 m`, pasillos `>= 1,00 m` y separación física segura vehículos–peatones (`1,5 / 4,2 / 5,0 m` verificables por evaluación de riesgos) |
| `RD 486/1997` + FAQ INSST (`SOCIAL-486-1997`) | BOE Anexos V.A.2 y VI; FAQ INSST Guía Técnica (3.ª ed., marzo 2015) | **Local de primeros auxilios obligatorio con `> 50` trabajadores** próximo a puestos, acceso camilla y botiquín/fuente potable (`20 m²` en PB de `SUP-08`). El FAQ INSST aporta recomendación no prescriptiva de `1` retrete/`15` mujeres, `1` retrete + `1` urinario/`25` hombres y `1` ducha/`10` operarios simultáneos (sin ratios legales de comedor ni cotejo literal PVD `RD 488/1997` / URL directa de descarga) |
| `CTE DB-SI` (`SI 1`) | Ministerio ([DB-SI 04/03/2025](https://www.codigotecnico.org/pdf/Documentos/SI/DBSI.pdf) y [Comentarios](https://www.codigotecnico.org/pdf/Documentos/SI/DccSI.pdf)) | Tabla 1.1 sectorización administrativa subsidiaria (`500 m²` general; `250 m²` en almacenamiento/industrial art. 4 `RD 164/2025`). Tabla 2.1 cocinas: riesgo especial bajo `20 < P <= 30 kW`, medio `30 < P <= 50 kW`, alto `P > 50 kW`; por ello se acota el office PB a `P <= 20 kW` en aparatos de cocción susceptibles de ignición (`calientaplatos/frigoríficos/lavavajillas` excluidos en comentarios, sin presumir exención universal literaria) |
| `CTE DB-SI` (`SI 3`) | Ministerio ([DB-SI 04/03/2025](https://www.codigotecnico.org/pdf/Documentos/SI/DBSI.pdf)) | Tabla 2.1 ocupación (`10 m²/p` oficinas y servicio bar/cafetería; `2 m²/p` vestíbulos/público adm.; `40 m²/p` archivos/almacén; nula aseos), recorridos (`25 m` general; excepciones `35/50 m` Tabla 3.1) y Tabla 5.1 (escalera no protegida descendente adm. hasta `h <= 14 m`, protegida hasta `28 m`). Pendiente densidad específica de público sentado en comedor y dimensionado íntegro `SI 3-4` (`2` escaleras previstas por seguridad) |
| `CTE DB-SUA` (`SUA 1` y `SUA 9`) | Ministerio ([DB-SUA 14/06/2022](https://www.codigotecnico.org/pdf/Documentos/SUA/DBSUA.pdf) y [Comentarios](https://www.codigotecnico.org/pdf/Documentos/SUA/DcmSUA.pdf)) | `SUA 1 §4.2.1–4.2.2` huella `>= 28 cm`, contrahuella `13–18,5 cm` (`<= 17,5 cm` uso público/sin ascensor), `54 <= 2C+H <= 70 cm`, anchura `>= 1,00 m` comunicando zona accesible. `SUA 9 §1.2.6` `>= 1` aseo accesible/`10` inodoros y en vestuario `1` cabina + `1` aseo + `1` ducha accesibles/`10` uds, giro `Ø 1,50 m` y paso libre `>= 1,20 m` en baterías. Pendientes cotas finales de cabina `UNE-EN 81-70` y barandillas |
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

## Balance agregado de comparación

Este balance agregado de comparación suma los puestos condicionados de partida
publicados en `recuento-puestos.json` y `ruta-tiempos-ciguenal.json`. Culata y
tapa reúnen `94`: recepción común `7`, centro de culata `48`, banco `6`, lavado
`5`, control final `12`, centro de tapa `8`, banco de tapa `4`, lavado de tapa
`1` y control de tapa `3`. La recepción común entra una vez. El cigüeñal aporta
las `30` de `OP-10` a `OP-140`. El total es `124`. Quedan fuera `OP-95` y la
dotación de los apoyos compartidos.

Este balance utiliza `TAP-01 E0` con 8 centros condicionados y ciclo
preliminar. La selección y el presupuesto de módulos parten del
[parque de partida para el inventario comercial](#parque-de-partida-para-el-inventario-comercial).

La separación de circuitos de acero y de aluminio, la filtración dedicada de
aceite y lodos CBN en `OP-90`, los lavados dedicados y las dos recepciones
quedan como están escritos arriba. La central común de fluidos sigue sin
seleccionar. La organización de herramientas, útiles y repuestos es común y la
preparación es específica por familia. El mantenimiento común no fija plantilla.

Los lotes de preparación de `20`, `200` y `1.000`, con la agrupación por caso
ya usada en el recuento, se conservan. El balance sigue condicionado. Los
48 centros corresponden a este balance agregado. Para el presupuesto y la
simulación de diseño se toma el [reparto dedicado de 50](#capacidad-de-cul-01-con-49-y-50-centros),
que usa otro criterio que el antecedente de 50 con reglajes por operación.

La extracción de `SUP-03` se adopta como hipótesis de diseño dedicada por
corriente, aluminio frente a acero, sin número de equipos. El uso compartido
no queda autorizado. La compatibilidad física, por segregación o por limpieza
y blanco, sigue sin verificar.

## Decisiones y datos pendientes

**Decisiones del caso que se conservan:** alcance, materiales y condición de
entrada de culata, tapa y cigüeñal (`42CrMo4 +QT`), y exclusión del montaje del
motor. Las tres familias disponen de ruta desarrollada, recuento de puestos
reproducible (`124` puestos base condicionados + reserva condicional `OP-95`),
programa espacial neto completo (`19.490,18 m²` en PB / `20.930,18 m²`
construidos con `P2+P3` de `SUP-08`) e implantaciones paramétricas comparables
`I` (`234,0×125,0 m`) y `U` (`195,0×150,0 m`) en `encaje-espacial-iu.json`. Sus
documentos dueños están enlazados en las [rutas](rutas-fabricacion.md#base-del-caso).
**Propuesta y decisión de layout:** tres flujos separados por familia (con
segregación de aluminio y acero `5,0 m`), cierre comparativo en paridad sobre
el parque comercial (`125` puestos base + `OP-95`, `5N/5N · 3,60 m`) y selección
de **`I-50` comercial (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²`
construidos)** como **configuración interior de referencia** (conservando `U-50`
comercial como contingencia de parcela compacta), con almacenes adosados a
fachada de muelles sin troncal interpuesto, bloque social `SUP-08` de tres
plantas sobre hipótesis de aforo de tres capas y frentes logístico, público y
de servicio diferenciados. Los antecedentes paramétricos previos de `29.250,00 m²`
permanecen trazados en `encaje-espacial-iu.json`.

| Pendiente | Qué debe resolver | Qué puede cambiar |
| --- | --- | --- |
| Elección `I` vs `U` y flota base comercial (**cerrado en interior**) | **Cerrado:** elegida **`I-50` comercial** (`14` pares totales en `base`, limitantes `metrologia_culata`, `lavadora_tapa`, `turn_mill_OP30_40_50`, `WIP-CIG-2B` de `3` plazas / `60 min`). Quedan por verificar las interferencias dinámicas en pasillo, maniobras físicas `WIP` y retorno de portapiezas | Capacidad física detallada de contenedores/WIP, selección de medios comerciales y reglas operativas de pasillo sin reabrir `I-50` como referencia interior |
| Central de fluidos, `SUP-03`, `CUL-03` e `ISO 16232:2018` | Selección de central; dotación CMM, lotes de auditoría abiertos y consulta íntegra de `ISO 16232:2018` (vista previa `<= 10 %` blanco y `VDA 19.1` ya contrastados); oferta OEM de `CUL-03` (`566,9 mm`) y marcas comerciales | Superficie/entorno de `SUP-03` y adjudicación de marcas; se conservan la separación Al/Fe, lavados y recepciones |
| Emplazamiento, altura de estanterías y PCI/RSCIEI | Selección definitiva de parcela para `I-50` comercial (caja orientativa de cribado de `49.408,32 m²` base / `52.792,32 m²` sens., comprobando por separado contorno útil, techos sobre superficie computable y maniobras, frente a insuficiencia exterior de PLATEA/PLAZA); holguras y losa `5N/5N` a `3,60 m` (`UNE-EN 15620/15512/15635`), capacidad residual retráctil a `7,2 m`, sectorización y acometidas `RD 164/2025` | Retícula de pilares, solución estructural de cubierta a `10,0–10,5 m`, ampliación o giro de `OP-OUT` (`12 m` -> `16 m`), y activación condicionada de la contingencia `U-50` comercial si la parcela útil elegida se acota a `44.151–49.408 m²` |
| Detalle arquitectónico `SUP-08`, aparcamiento y nómina oficial | Validación final de `SUP-08`, dimensionado definitivo de aparcamiento y cierre de plantilla por turno (controles culata, reglajes, `SUP-03`, mantenimiento y logística exterior conforme a `VDI 5200 Blatt 1`) en [dimensionado de plantilla](dimensionado-plantilla.md), `SI 3-4`, cabina `UNE-EN 81-70` y cocina (`P <= 20 kW`) | Distribución interior de oficinas/vestuarios, plazas definitivas de aparcamiento y nómina industrial final sobre la geometría `I-50` comercial |

Los pendientes propios de cada operación y de calidad se detallan en las
rutas. Siguen pendientes la comprobación dinámica de capacidad industrial, la
elección definitiva de parcela y la valoración de costes.

## Fuentes y alcance de la consulta

Las referencias de envolvente están en `data/distribucion-planta/fuentes/fuentes.json`
y `data/distribucion-planta/fuentes/envolvente-nave-fuentes.json`. El marco
normativo verificado (`10` documentos BOE/CTE/INSST, `8` normas UNE/EN/ISO y la
ficha/vista previa de `ISO 16232:2018` + `VDA 19.1`, pendiente de texto íntegro)
reside en `data/distribucion-planta/fuentes/normativa-implantacion-iu.json`. La
configuración interior comercial cerrada (`I-50` comercial frente a `U-50`
comercial), su plano a escala y su contraste dinámico de manutención residen en
`data/distribucion-planta/resultados/encaje-comercial.json`,
[encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html)
y `data/fabricacion/resultados/contraste-manutencion-comercial-iu.json`. El modelo
paramétrico previo (`48` centros / `E0` / `3N/2N`) y su plano interactivo a
escala se conservan en
`data/distribucion-planta/resultados/encaje-espacial-iu.json` y
[esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html).

El contraste técnico adicional de las rutas se documenta en
[rutas preliminares](rutas-fabricacion.md#fuentes-y-límites).
Estos documentos de trabajo y el esquema no modifican por sí solos la memoria.
