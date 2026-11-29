# Propuesta de organización espacial de la planta

> **Estado vigente:** **`U-45` comercial** (`193,0 × 125,2 m`, `24.163,60 m²` en
> planta baja / `25.603,60 m²` construidos con `P2+P3` de `SUP-08`, `116`
> puestos base + reserva condicional `OP-95` + reserva interior `OP-20-RES` y
> bandas `RES-*`, `45` centros dedicados `CUL-01` `8+19+18`, `5` centros
> `TAP-01 E1` con ATC, `1` torno `OP-20`, `4` lavadoras `CUL-03`, `4` centros
> `OP-30–50` comp. `Komatsu GPM320`, `3` unidades `OP-60/110`, almacenes `5N/5N ·
> 3,60 m` bajo `10,0–10,5 m` libres y `13` pares totales de manutención;
> registrado en `data/distribucion-planta/resultados/encaje-comercial.json` y
> [encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html),
> con contraste dinámico en `data/fabricacion/resultados/contraste-manutencion-comercial-iu.json`)
> es la **[configuración interior de referencia](#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)**
> por el flujo en U y el frente logístico único al oeste.
> **`I-45` comercial** (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²`
> construidos) queda como antecedente comparado y sus registros no se retiran. Las tablas y
> encajes del escenario paramétrico previo (`48/50` centros `CUL-01`, `TAP-01 E0`
> `8` centros, `A = 0,85`, almacenes `3N/2N`, nave bruta de `29.250,00 m²` PB en
> `recuento-puestos.json`, `balance-tapa.json` y `encaje-espacial-iu.json`, más
> [esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html))
> se conservan en este documento únicamente como **antecedentes reproducibles de
> cálculo** y referencia paramétrica previa.

Esta propuesta organiza el mecanizado, el tratamiento térmico local, el lavado
y el control de culatas, tapas de culata y cigüeñales, sus almacenes y sus
servicios (`recuento-puestos.json` para culata y tapa; `ruta-tiempos-ciguenal.json`
para `OP-10..OP-140`). Como planta externa especializada, las piezas liberadas
se embalan y expiden desde `ALM-PT` vía `SUP-01-07-OP-OUT` hacia la fábrica del
cliente (sin reserva de interfaz de montaje ni ensayo de motor). No incluye
gimnasio, dotación cerrada de CMM ni proyecto de detalle PCI/RSCIEI (el
dimensionado de plantilla se recoge en [dimensionado de plantilla](dimensionado-plantilla.md)).
La referencia `U-45` comercial y el antecedente `I-45` comercial
quedan verificados en geometría, grafo de pasillos y contraste dinámico de
manutención con `SUP-08` (`960,00 m²` PB / `2.400,00 m²` construidos) y fachada
directa de muelles; no fijan una implantación definitiva en parcela ni
sustituyen la elección del emplazamiento ni la simulación estocástica completa
de planta.

Las [rutas de fabricación](rutas-fabricacion.md) fijan precedencias, controles,
esperas y decisiones de calidad. La línea base comercial compactada reside en
`data/distribucion-planta/resultados/encaje-comercial.json` y
[encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html);
el antecedente paramétrico previo sin compactar y la matriz Manhattan se
conservan en `data/distribucion-planta/resultados/encaje-espacial-iu.json` y
[esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html),
apoyados en `data/distribucion-planta/fuentes/normativa-implantacion-iu.json`.

## Envolvente provisional de la nave y comprobación de suficiencia

La fase previa de dos familias comparó cajas de una planta de **120 × 100 m** y
**150 × 80 m** (**12.000,00 m²** brutos; plantilla `10.831,46 m²` en
`data/emplazamiento/envolvente-planta-preliminar.json`,
`antecedente_distribuido_con_stock_recepcion_950_no_programa_vigente`). Con el
programa vigente de tres familias (**300.000 piezas buenas/año por familia**,
`303.461` entradas con `η = 0,9906` y reserva binomial de `613` en
[rendimiento de producción](rendimiento-produccion.md)), **`12.000 m²` resultan
insuficientes**: los `42` bloques históricos de `encaje-espacial-iu.json` suman
ya **`19.490,18 m²` netos en PB** (**`20.930,18 m²` construidos** con `P2+P3`
de `SUP-08`, desglosados en el
[programa espacial de comparación](#programa-espacial-de-comparación-con-48-centros-y-e0))
antes de pasillos. Para contrastar `I` frente a `U` en igualdad de programa y
huella tras alojar `SUP-08` y adosar los almacenes a muelles, se adoptaron
envolventes previas de **29.250,00 m² PB** (**`30.690,00 m²` construidos**):
**234,0 × 125,0 m** (`I`, `1,872:1`) y **195,0 × 150,0 m** (`U`, `1,300:1`), en
sustitución de la caja previa de `28.000 m²`, trasladando requisitos directos a
[definición del emplazamiento](definicion-emplazamiento.md).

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

Se propone una **distribución por familias de producto** para culata, tapa y
cigüeñal (**300.000 piezas buenas/año por familia**, `recuento-puestos.json` y
`ruta-tiempos-ciguenal.json`), compartiendo servicios auxiliares donde proceda
bajo segregación estricta de aluminio y acero. Dentro de cada familia los
puestos siguen la secuencia operativa de su ruta; siguen abiertos los
proveedores de equipos y la implantación detallada.

Referencias industriales que apoyan esta organización (como precedentes de
principio, no muestra estadística ni modelo copiable):

- [JLR, Engine Manufacturing Centre, 2014](https://media.jaguarlandrover.com/news/2014/10/jaguar-land-rover-opens-its-state-art-engine-manufacturing-centre):
  líneas diferenciadas de culata y cigüeñal con lavado y controles en recorrido
  (su montaje y otros componentes quedan fuera del TFG).
- [GROB, línea de culatas de Mannheim, 2017](https://www.grobgroup.com/en/news-media/detail/article/inauguration-of-the-new-grob-cylinder-head-machining-line-for-hgv-engine-platforms/):
  combina módulos de mecanizado, máquinas especiales y transfer dentro de una familia.
- [FFG/MAG, Digital Factory, 2020](https://ffg-ea.com/en/companies/press/releases/digital-factory/):
  trata conjuntamente mecanizado, automatización, lavado y medición al estudiar
  el flujo (el bloque motor citado no entra en el TFG).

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

Las filas de personas conservan relaciones organizativas (sin sustituir las
cifras de `SUP-08`). Los almacenes de entrada y salida pueden integrar un mismo
conjunto logístico, siempre pegados a su fachada de muelles sin troncal
interpuesto, criterio cumplido en `encaje-espacial-iu.json` y `encaje-comercial.json`
([fachada de muelles](#fachada-de-muelles-resuelta-sin-troncal-interpuesto-i-vs-u);
apoyos en [apoyos compartidos](#apoyos-compartidos-y-efectos-de-las-rutas)). La
separación peatón–vehículo con accesos diferenciados se apoya preventivamente en
la [guía de transporte interno de HSE](https://www.hse.gov.uk/workplacetransport/)
sin atribuirle carácter normativo español.

## Criterio de autor del bloque social y de la fachada de muelles

El autor fija el programa de personas y oficinas en tres plantas y exige que
el almacén de entrada y el de producto terminado queden en la fachada de sus
muelles, de modo que camión y playa se vinculen directamente con el almacén
correspondiente. El croquis de la primera planta es un ejemplo de organización
funcional (su cuadrícula no da escala ni sustituye un proyecto de edificación).
Ambos criterios han sido dimensionados e **incorporados ya en la geometría y el
cálculo de `encaje-espacial-iu.json`** y del plano a escala.

### Programa e implantación de tres plantas en `SUP-08` (`2.400,00 m²` construidos)

Para dimensionar `SUP-08` como envolvente edilicia conservadora antes del cierre
de nómina en [dimensionado de plantilla](dimensionado-plantilla.md) (que cierra
`86` dedicados y `72` polivalentes en directo, más `116` puestos instalados bajo
`H-RES-01`), se mantiene el **diseño en tres capas** originalmente adoptado:
(1) envolvente de **`96` operarios directos/turno** de la hipótesis previa (`>= +10`
plazas de holgura por turno frente a `86` dedicados y `+24` frente a `72`
polivalentes); (2) **`12` indirectos/turno** (`4` mantenimiento, `3`
calidad/`SUP-03`, `4` intralogística/muelles, `1` utillaje/`SUP-04`), total
**`108` personas/turno** (`324` equiv. en 3 turnos antes de absentismo y
solapes); y (3) **`42` puestos diurnos** en oficinas/recepción (`P2+P3` y PB)
más **`15–20` visitas/externos** (punta de relevo hasta `~180–210` operarios +
`42` oficina + `15–20` externos, conservando `52–61` como cota parcial previa).

`SUP-08` ocupa la esquina Sur-Este (`y = 0`) con **`960,00 m²` PB + `720,00 m²`
`P2` + `720,00 m²` `P3` = `2.400,00 m²` construidos**, constituyendo **sector de
incendios independiente** (`> 250 m²`, `RD 164/2025` art. 4, `CTE DB-SI`):

- **Primera planta (`PB`, `960,00 m²`):** cuerpo principal `36,0 × 20,0 m`
  (`720,00 m²`, acceso `PED-PROD-W`) con vestuarios (`230,00 m²`), duchas
  (`80,00 m²`) y aseos (`80,00 m²`) separados por sexo incl. PMR según FAQ INSST
  (`1` retrete/`15` M, `1+1` urinario/`25` H, `1` ducha/`10` usuarios) y `CTE
  DB-SUA 9 §1.2.6` (giro `Ø 1,50 m`, paso `>= 1,20 m`), recepción (`60,00 m²`),
  núcleo vertical (`2` escaleras + ascensor `UNE-EN 81-70`, `50,00 m²`, `DB-SI 3`
  / `DB-SUA 1`), **botiquín de `20,00 m²`** con acceso camilla (`RD 486/1997`
  Anexo VI `> 50` trab.) y distribuidor (`200,00 m²`). Al Sur sobresalen en una
  planta el **comedor** (`SUP-08-COM`, `18,0 × 10,0 m = 180,00 m²`, `84` plazas,
  `168` en 2 turnos) y la **cocina/office** (`SUP-08-OFF`, `10,0 × 6,0 m =
  60,00 m²`, acceso catering `y = 0`, potencia con ignición `P <= 20 kW` bajo
  `CTE DB-SI 1` Tabla 2.1).
- **Plantas `P2` y `P3` (`720,00 m²` cada una sobre `36,0 × 20,0 m`):** no
  invaden comedor/office y se comunican por el núcleo vertical sin cruzar
  vestuarios. `P2` (`22` puestos) reúne ingeniería abierta (`260,00 m²`), RRHH,
  reuniones, archivo, baños PMR y distribuidor/IT; `P3` (`19` puestos) reúne
  dirección, ingenieros senior, economía, **ADE / Administración** (`"ADI"` = `4`
  puestos contables/administrativos y de control), finanzas, sala de apoyo,
  archivo, baños PMR y reprografía (`42` totales con recepción PB). El desglose
  completo por estancia reside en `encaje-espacial-iu.json#/programa_espacial/apoyos`.

El extremo de la nave opuesto a este bloque lleva un retrete con lavabo. No es
un segundo vestuario, no reparte `SUP-08` por producción y no fija un ratio
nuevo. Vestuarios, duchas y comedor siguen en `SUP-08`. La condición y su base
están en la
[decisión de configuración interior](#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial).

#### Validación de aforos, aparatos y relevo de `SUP-08`

La [validación de `SUP-08`](../scripts/validar_sup08.py) (`data/distribucion-planta/resultados/validacion-sup08.json`) contrasta el programa de `2.400,00 m²` con la cobertura operativa real por turno sobre `U-45` (`101` personas/turno = `78` directos polivalentes + `23` indirectos conciliados):

- **Capacidad de turno y encaje:** los `101` operarios/turno encajan dentro de la envolvente de `108` (`+7` plazas de holgura). Las etiquetas históricas de sensibilidad `89`/`124` de `encaje-espacial-iu.json` quedan superadas por `72`/`78` directos, `101` operativos y `116` instalados (`H-RES-01`). **No requiere redibujo de `SUP-08` ni de su encaje en `U-45`.**
- **Conciliación de relevo (`2 × 108 = 216` frente a `~180–210`):** con `10 min` de solape en puesto y escalonamiento de llegada/salida en `25 min`, el relevo completo aritmético es `202` (operativo) y `216` (envolvente), mientras la punta simultánea efectiva en el bloque y accesos se sitúa en **`182` (operativo, `90 %`)** y **`190–205` (envolvente, `88–95 %`)**, conciliando la banda `~180–210` del programa.
- **Aparatos y superficies (`RD 486/1997` Anexo V, Guía Técnica INSST y `CTE DB-SUA 9`):**
  - *Vestuarios (`230,00 m²`):* `349` taquillas dobles operativas (`373` envolvente con `+15 %` rotación) y `216,0 m²` requeridos en punta (`<= 230,00 m²`).
  - *Duchas (`80,00 m²`):* ratio `1/10` -> `14` cabinas totales (`8` H + `4` M + `2` PMR en `70/30`; `6` H + `6` M + `2` PMR en paritario `50/50`), `63,0 m² <= 80,00 m²`.
  - *Aseos y lavabos (`80,00 m²`):* `12` lavabos (`1/10`), `9` inodoros (`1/25` H, `1/15` M + `2` PMR) y `4` urinarios (`62–64 m² <= 80,00 m²` en ambos repartos por sexo).
  - *Comedor (`180,00 m²`, `84` plazas / `168` servicios en `2` sentadas):* a `2,14 m²/plaza`, cubre la demanda punta de mediodía tanto al `80 %` (`115` comensales) como al `100 %` (`143` operativos / `150` envolvente) sin ampliar `SUP-08-COM` ni `SUP-08-OFF` (`P <= 20 kW`).
  - *Accesos:* `2` tornos bidireccionales por sentido evacúan la entrada de `108` personas en `< 2 min` (`1,8 min`).

### Fachada de muelles resuelta sin troncal interpuesto (`I` vs `U`)

`ALM-ENT` y `ALM-PT` quedan adosados a su fachada de muelles y en contacto
directo con su playa logística (`REC-AL`/`OP-10` y expedición sin troncal
interpuesto):

- **En `I` (`234,0 × 125,0 m`):** al Oeste (`x = 0`), `ALM-ENT` y
  `SUP-01-07-OP-IN` comparten `12,0 m` directos junto a `REC-AL`/`OP-10`; al
  Este (`x = 234`), `ALM-PT` linda `50,0 m` al Norte con `SUP-01-07-OP-OUT`
  pasando `TRUNK-E` por el Norte sin interponerse.
- **En `U` (`195,0 × 150,0 m`):** el frente Oeste (`x = 0`) reúne `ALM-PT`
  (`50,0 m` directos con `OP-OUT`) separado `5,0 m` por `TRUNK-DIV-W` de `OP-IN`
  y `ALM-ENT` (`42,0 m` directos al Norte, enlazados a `REC-AL`/`OP-10` vía
  `TRUNK-MID1`), con `SUP-03/04/05-06` en fachada Norte (`y = 140..150 m`).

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

Conviene mantener próximos entrada–recepción, lavado final–control–protección y
terminado–expedición, con metrología accesible pero protegida y mantenimiento
sin invadir el flujo de producto. Se evitarán los cruces descarga–peatón,
expedición–preformas, residuos–producto limpio, retirada de equipos–circulación y
retornos entre familias; los inevitables exigen tratamiento en implantación (el
esquema funcional no los resuelve por sí solo).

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

La vista `scripts/vista_balance_fabricacion.py` (`scripts/uv.ps1 run --locked
python scripts/vista_balance_fabricacion.py` o `scripts/uv.sh` en Unix) reúne
los dos resultados vigentes y calcula utilización y margen sin crear un segundo
registro. Para `300.000` buenas/año por familia (`303.461` entradas con `η =
0,9906` extrapolado de Toyota y reserva binomial de `613` en
[rendimiento de producción](rendimiento-produccion.md)) y apertura menor
`5.640 h/año` (`5.640–5.664 h/año` en `cadencia-objetivo.json`,
año base de calendario 2025 (`calendario-2025.json`), `67,68 s/pieza buena`, disponibilidad
`0,85`), la capacidad unitaria es `56,872 s/entrada` (`5.640 × 3.600 × 0,85 /
303.461`); todas las entradas recorren todas las etapas sin descontar de nuevo
`η` ni disponibilidad. Para regenerar `recuento-puestos.json` en SQLite y
actualizar la tabla inferior (tras verificar rutas, `cadencia-objetivo.json` y
`balance-tapa.json`):

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_recuento_puestos.py
```

En la **base reproducible de partida** (`recuento-puestos.json` y
`balance-tapa.json`: `48` `CUL-01` compartidos / `8` `TAP-01 E0` / `1 OP-20`),
todos los márgenes estáticos son positivos (capacidad equivalente restante, no
esperas admisibles ni capacidad transferible), siendo los limitantes `CUL-04`
(`675 s/entrada` en `12` puestos, `98,91 %`, margen `7,463 s`), `CUL-01` (`48`
uds, `98,35 %`, `3.072 m²`, margen `44,977 s`), `TAP-01 E0` (`8` uds, `97,42 %`,
margen `11,703 s`) y `OP-20` (`1` ud, `97,06 %`, margen `1,672 s`). El [balance
de lavado y control de culata](#capacidad-de-lavado-control-y-auditoría-de-culata)
imputa la descarga a `CUL-03` (`5` uds) y la lavadora de tapa (`1` ud, `93,4 %`)
conserva `3,772 s/entrada`. La recepción común suma culata y tapa antes del
techo (`345,6 s/juego`, `7` uds, margen `52,503 s`); `recepcion_ciguenal` queda
aparte (`124,5 s/entrada`, `3` uds, margen `46,116 s`). Por el contrario, en la
**línea base comercial vigente** ([parque de
partida](#parque-de-partida-para-el-inventario-comercial), [inventario
comercial](inventario-equipos-comerciales.md) y `encaje-comercial.json`) rigen
**`50` centros dedicados `CUL-01` (`9+21+20`)**, **`6` `TAP-01 E1` con ATC**,
**`2` tornos `OP-20` (`48,53 %`/ud.)** y **`4` `Komatsu GPM320`** (frente a
`GPM240` descartado por volteo `240 < 248 mm`).

La atención manual no equivale al número de máquinas (`324 s/entrada` en `TAP-01
E0` + operaciones finales; `434 s/entrada` `operario_s` en cigüeñal; `2.170` de
ciclo + `300 s-persona` de preparación en culata, contrastados en ventana de
`540` entradas en [dimensionado de plantilla](dimensionado-plantilla.md), donde
las dotaciones sin justificar siguen sin cifra y `H-RES-01` no constituye nómina
adoptada). `CUL-04` y `OP-140` no desglosan el tiempo por equipo común, y la
auditoría de tapa añade `1.264,4 h/año` de CMM y `252,9 h/año` de extracción
(`balance-tapa.json#/auditoria_compartida_hipotesis`,
`capacidad_libre_acreditada = false`, sin doble cómputo en ciclos de control),
manteniendo abierto el margen de laboratorio.

Este balance es **condicionado, no validado**: calcula `techo(300.000 ×
residencia equivalente / (5.640 × 3.600))` («unidades» = puestos equivalentes en
bancos y control), incorpora la [ruta nominal de culata](rutas-fabricacion.md#culata)
(`PF-CUL-J`, `Ø63`, sin desahogo previo) y conserva criterios heterogéneos de
lote (`20` culata, `1.000` tapa, `200/1.000` cigüeñal; lavado tapa en cestas de
`4` vs individual culata) sin precedencias ni acreditación dinámica de colas,
buffers o layout. Para culata supone un reglaje cada `20` piezas por grupo
(`CUL-R`, `CUL-01.1`, `CUL-01.2/.3/.4` en amarre `CUL-A`, `CUL-01.5G/.5C` en
`CUL-CIERRES`, `CUL-02..04`), añadiendo `45 + 45 + 60 = 150 s/pieza` a
`2.534,874 s` (contar `6` filas daría `300 s` y `50` uds; excluirlos daría `45`
uds, sin validación CAM/taller). En sensibilidad, culata oscila en `39..70` uds
(`0,8×..1,5×` ciclo con `150 s` fijos; `1,35×` da `63`), mientras tapa y cigüeñal
aplican `0,8×..1,35×` sobre carga con preparación (no son distribuciones de
probabilidad).

<!-- recuento-puestos:inicio -->
| Puesto | Operaciones | Carga equivalente, s/pieza | Límite nominal | Dotación validada (VDI 3423 / DES) |
| --- | --- | ---: | ---: | ---: |
| Recepción común de culata y tapa | CUL-R, TAP-R | 345,600 | 6 | 7 |
| Centro de culata | CUL-01.1, CUL-01.2, CUL-01.3, CUL-01.4, CUL-01.5G, CUL-01.5C | 2684,874 | 40 | 45 |
| Banco de desbarbado de culata | CUL-02 | 310,000 | 5 | 6 |
| Lavado de culata | CUL-03 | 230,000 | 4 | 4 |
| Control final de culata | CUL-04 | 675,000 | 10 | 12 |
| Centro de tapa | TAP-01 (E1 ATC validado DES) | 311,272 | 5 | 5 |
| Banco de desbarbado de tapa | TAP-02 | 192,295 | 3 | 4 |
| Lavado de tapa (lote de cuatro) | TAP-03 | 53,100 | 1 | 1 |
| Control y protección de tapa | TAP-04 | 135,600 | 3 | 3 |
<!-- recuento-puestos:fin -->

Cada centro de tapa realiza mandrinado y planeado con su ciclo preliminar y
preparación amortizada; los controles auxiliares permanecen en sus ciclos y los
finales en `CUL-04` y `TAP-04` (incluida protección y salida). El centro funcional
de culata es vertical con indexador A paralelo a la pieza (acceso superior,
`+90°/−90°` y guías/cajas invertidas), recorridos `900×650×800 mm`, mesa
`700 mm` y giro `Ø450 mm`, sin selección comercial a partir del comparador.

### Balance condicionado de la tapa

El programa vigente exige **300.000 piezas buenas/año por familia** bajo el
año base de calendario 2025 (`calendario-2025.json`), con tres turnos nominales de
ocho horas, sin fines de semana, cierre BASE del 1 al 21 de agosto y festivos ya
descontados (`303.461` entradas con `η = 0,9906` y reserva binomial de `613` en
[rendimiento de producción](rendimiento-produccion.md); disponibilidad de máquina
y fracción manual utilizable `0,85` independientes de `η`).

En `balance-tapa.json` (`estado_ciclo_activo = ciclo_preliminar_no_liberado`),
el antecedente **Escenario 0 (`TAP-01 E0`)** mantiene `442,072 s` de ciclo +
`1.200 s/1.000` de preparación = `443,272 s/entrada` (`324,0 s` manuales;
sensibilidad `[0,80×..1,35×]` `7..11`), resultando **`8` centros (`512 m²`,
`97,42 %`, margen `11,703 s`, `7` nominales como cota inferior)** y **`6`
operarios equivalentes** (`techo(303.461 × 324,0 / (5.640 × 3.600 × 0,85))`).
En la línea base comercial vigente ([parque de
partida](#parque-de-partida-para-el-inventario-comercial), [inventario
comercial](inventario-equipos-comerciales.md), `encaje-comercial.json`) rige
**`TAP-01 E1` (ATC de `4` conjuntos preajustados)**: `310,072 s` (`311,272 s`
ocupación, `144,0 s` manuales), **`5` nominales / `6` condicionados (`384 m²`,
`−128 m²`, `3` equivalentes manuales)**.

El recurso funcional conserva cuna a `8°`, recorridos `800×700×500 mm`, módulo
`8×8 = 64 m²` (`5×4 m` + bandas `1,5/2 m`, sin selección comercial) y exigencia
obligatoria de `revision_estabilizada` (`CP1/CP2` en `F139/F140` y zapatas
`B1/B2` desplazadas) antes de la liberación CAM. Las operaciones finales suman
`116,5 m²`: `4` bancos `TAP-02` (`3..5`, `3×3 m`), `1` lavadora `TAP-03` (`1..2`,
`7×7 m` con cuerpo `4×3 m`) y `3` puestos `TAP-04` (`2..4`, `3,5×3 m`). El
lavado (`210 s` por cesta de `4` + `0,6 s/pieza` = `53,1 s/pieza`; residencia
`376,827 s` incl. `166,227 s` de espera de formación) solo conserva **`+7,1 %` de
margen** (`15,0 s/cesta` = `3,77 s/pieza`), por lo que cualquier desviación al
alza exigiría una segunda unidad (`+49 m²`); falta contrastar receta,
separación en cesta y acceso de chorros.

### Ampliación del programa de emplazamiento por la tapa

Flujo funcional: recepción común identificada → centro de tapa → desbarbado →
lavado/aclarado/secado → control → protección → `ALM-PT` → expedición (con
cuarentenas junto a detección y segregación de viruta `AC-46000`: `0,2015
kg/pieza`, `~61,1 t/año` sobre `303.461` entradas). Recepción común suma
`255 + 90,6 = 345,6 s/juego` (`6` nominales / `7` condicionados en
`recuento-puestos.json`, `+2` puestos = `21 m²` a `10,5 m²/puesto` sin duplicar
culata). **El laboratorio compartido `SUP-03` asume una carga adicional de
`15 s/pieza` en CMM (c/20) y `3 s/pieza` en extracción (c/300), equivalentes a
`1.264,4 h/año` de CMM y `252,9 h/año` de extracción gravimétrica (`1.517,3 h/año`
totales)**, cuya absorción con culata y cigüeñal no está acreditada (sin equipo,
dotación ni adopción de `110–180 m²` o `20 °C`; fracción manual `0,85`
independiente de máquina; lavado dedicado sin asumir compatibilidad química).

Los `6` bastidores WIP de tapa (`12` piezas, `1,20×1,00 m`, `3×4`, separadores
sin contacto con junta; `~69,4 kg` entrada / `~67,0 kg` terminado con `5,7822` /
`5,5807 kg/pieza`; tara y estructura por validar) ocupan posiciones exclusivas en
`SUP-02` sin duplicarlo. La disposición selectiva segrega por posición; exigir
columna vertical completa consume `2×techo(bastidores/2)` (`1.254` posiciones
para `1.251`, cubiertas en las `1.260` presupuestadas). El flujo de producto
terminado y retorno depende de jornadas de entrega y bastidores finales (sin
escalar vacíos automáticamente por rechazo interno ni aplicar doble techo, con
retorno real pendiente). Así, el antecedente `3N/2N` conserva `ALM-PT` en
`7.023,96 m²` (`107,4×65,4 m`, `1.607` bastidores/familia) y `ALM-ENT` en
`2.999,22 m²` (`1.260` posiciones para `1.251` requeridas = `3×(216+201)` en
`validacion-tapa.json` frente a `1.248` nominales en `balance-tapa.json`), sin
que los encajes previos de dos familias validen el programa de tres.

### Efecto del abastecimiento de culata en planta

El [plan de entregas de PF-CUL-J](diseno-fabricacion-estudio.md#entregas-y-reserva-de-pf-cul-j)
consume las `216` posiciones de preforma de culata presupuestadas en `ALM-ENT`
(`108` de ciclo + `108` de reserva); mantener dos jornadas sobre el ciclo
elevaría la necesidad a `323` posiciones (`1.358` totales frente a `1.260`
previstas). Una entrega base (`21–22` bastidores) exige `25,2–26,4 m²` netos a
un nivel antes de pasillos, por encima de `Q-REC-AL` (`24 m²` compartida con
tapa): la cuarentena debe comprobarse al máximo de lotes simultáneos pendientes
(reprogramando envíos o reteniendo en origen si falta capacidad segregada) y
disponer el flujo hacia `ALM-ENT` desde `REC-AL`.

Los `7` puestos equivalentes de `REC-AL` incluyen culata (`255 s/entrada` con
reglajes = `91,5 h/jornada` o `17,9–18,7 h/entrega base`) y tapa; comprometer
entregas requiere confirmar qué tareas ejecuta el proveedor, disponibilidad de
puestos y tiempo de liberación, además del solape de muelles con tapa, cigüeñal
y retorno. La recogida base de hasta `22` vacíos de entrada (`26,4 m²` en playa;
un día omitido acumula `~108` vacíos adicionales) es circuito distinto de las
`201` posiciones de vacíos de terminado y exige validar el calendario de
recogida y las maniobras de carga/descarga.

### Reserva espacial de CUL-01

El módulo de estudio es **`8×8 m = 64 m²`** (cuerpo/indexador `5×4 m`, bandas
`1,5 m` laterales y `2 m` delante/detrás, sin multiplicador ni marca). Según
`recuento-puestos.json`, este bloque suma **`2.560 m²`** (`40` nominales) y
**`3.072 m²`** (`48` compartidos, aparte bancos, lavado, control, almacenes y
pasillos troncales; la antigua referencia `MAG` no se suma). Esta reserva de
bloque rebasa por sí sola una nave previa de `1.100 m²` y no acredita encaje ni
sustituye la simulación dinámica.

### Comparación de centros compartidos y dedicados en CUL-01 (antecedente preliminar `A = 0,85`)

En el antecedente preliminar previo a `VDI 3423` (hoy sustituido por `45`
centros dedicados `8+19+18` bajo `VDI 3423` y reloj nominal `66,908104 s`), se
comparó un parque común frente a tres grupos dedicados bajo la secuencia
`CUL-BRUTO → CUL-A → CUL-CIERRES` (`CUL-A` en un amarre; guía/caja localizadas
en `CUL-CIERRES`; el parque común exige asignar campañas según el útil montado).
Usando `tiempos-ruta-estudio.json#/operaciones/1..6`, reglajes por `20` piezas y
el antiguo takt condicionado por `A = 0,85` (`56,871888 s`, `303.461` entradas,
`5.640 h/año`), se sumó antes del techo en común y por grupo en dedicado:

| Parque o grupo | Ciclo, s/entrada | Reglaje, s/entrada | Carga, s/entrada | Centros nominales | Centros condicionados | Ocupación condicionada |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Compartido | 2.534,874 | 150 | 2.684,874 | 40 | 48 | 98,35 % |
| Dedicado a CUL-BRUTO | 410,708 | 45 | 455,708 | 7 | 9 | 89,03 % |
| Dedicado a CUL-A | 1.090,726 | 45 | 1.135,726 | 17 | 20 | 99,85 % |
| Dedicado a CUL-CIERRES | 1.033,440 | 60 | 1.093,440 | 17 | 20 | 96,13 % |
| Total dedicado | 2.534,874 | 150 | 2.684,874 | 41 | 49 | 99,85 % en CUL-A |

El mínimo dedicado (`49` uds, `3.136 m²`, `+64 m²` sobre el común) deja apenas
**`1,712 s/entrada`** de margen en `CUL-A`; añadir un centro lleva a `50` uds
(`3.200 m²`) y desplaza el límite a `CUL-CIERRES` (`96,13 %`). Si `CUL-BRUTO`
bajara a `<= 44,267 s` de reglaje, el reparto `8+20+20` cabría en `48` módulos;
espaciar reglajes a `200` piezas (`4,5+4,5+6 s`) o suprimirlos llevaría a `47`
dedicados (`8+20+19`) o `45` compartidos, sujeto a justificar primera pieza,
desgaste e incidencias. El parque común de `48` conserva **`44,977 s/entrada`**
estáticos compartidos con cambios útiles, recuperación y esperas (el [catálogo
RÖHM EASYLOCK](https://www.roehm.biz/fileadmin/content/pdf/products/en/2018_02_EASYLOCK_zero_point_clamping_system_en.pdf)
sirve de referencia de intercambio con `< 0,005 mm` de repetibilidad, pendiente
de medir para este proceso).

Se adopta la **dedicación por amarre como configuración preferente de diseño**
para mantener continuidad de referencias, evitar cambios de útil entre amarres
y especificar equipos por amarre (p. ej. planeado en `CUL-BRUTO` vs indexado
en `CUL-A`). El [contraste de capacidad](#capacidad-de-cul-01-con-49-y-50-centros)
fija el reparto de diseño; los escenarios de `48` quedan como referencia
agregada y la atención se detalla en [dimensionado de plantilla](dimensionado-plantilla.md#atención-en-centros-compartidos-y-dedicados-de-cul-01).

### Traspasos entre amarres de CUL-01

Cada centro mecaniza una pieza, y ambos traspasos agrupan hasta `4` culatas
(`56,8–62,6 kg` netos según [unidad de carga](#intralogística-unidades-de-transferencia-y-matriz-od-manhattan))
en cunas identificadas con manipulación asistida (despacho al completarse o
última parcial; independiente del reglaje c/20):

| Traspaso | Recogida tras | Entrega para | Superficies terminadas que se protegen |
| --- | --- | --- | --- |
| `CUL-BRUTO → CUL-A` | Descarga de `CUL-01.1` | Carga de `CUL-01.2` | Plano inferior que sirve de referencia A |
| `CUL-A → CUL-CIERRES` | Descarga de `CUL-01.4` | Carga de `CUL-01.5G` | Plano inferior y caras terminadas de cierre y laterales |

El ensayo base toma una misión hipótesis de **`60 s`** por enlace (`15 s`
acceso/toma, `15 s` ida cargada, `15 s` depósito —disponible a los **`45 s`**— y
`15 s` vuelta; sensibilidad `30–120 s` en [H-TRANS-01](dimensionado-plantilla.md#ensayos-de-servicios-y-límites-del-cierre)),
precedente de retorno controlado en [Ford EcoBoost Valencia](https://doi.org/10.1177/0954405411393665).
Carga, orientación, amarre y descarga se imputan a las fases de `45 s` del
[catálogo de atención](rutas-fabricacion.md#catálogo-de-fases-de-atención) (toda
maniobra local adicional recae en el puesto o queda retenida; `0 s` directos de
CNC salvo bloqueo por falta de hueco, conservando controles de
[culata](rutas-fabricacion.md#culata)).

Sobre `303.461` entradas continuas resultan `75.866` misiones/enlace: ambos
enlaces a `60 s` suman **`2.528,9 h/año`** (`44,84 %` de `5.640 h` para un par
exclusivo; `1.264,4` y `5.057,7 h/año` a `30` y `120 s`, o con `2` piezas/cuna
a `60 s`). Con `130 s` y `150 s` subirían a `5.900,7 h/año` (`>= 2` pares). El
techo teórico de un par a apertura completa es **`267,63 s`** para la suma de
ambos enlaces, pero picos, relevos y concurrencia limitan antes: con `f = 0,85`,
`120 s` por enlace ya alcanza el `105,50 %`.

### Esperas entre amarres de CUL-01

Cada enlace dispone de colas finitas con reserva inicial de **`3` plazas de cuna
por extremo** (`12` piezas/extremo, máx. `24` por enlace entre salida, viaje y
entrada; una parcial ocupa plaza entera; una retenida en CNC sigue ocupando
máquina):

| Plazas de cuna por extremo | Capacidad por extremo | Cobertura ideal con el extremo lleno | Huella neta por enlace |
| ---: | ---: | ---: | ---: |
| 1 | 4 piezas | 3,79 min | 4,80 m² |
| 2 | 8 piezas | 7,58 min | 7,20 m² |
| **3** | **12 piezas** | **11,37 min** | **9,60 m²** |
| 4 | 16 piezas | 15,17 min | 12,00 m² |

Con `56,871888 s/pieza`, `3` plazas llenas cubren ~`10 min` de consumo uniforme
(no garantizan ráfagas). Usando `1,20 × 1,00 m` por plaza más `1` plaza de
intercambio de vacías por extremo, los dos enlaces reservan **`19,20 m²` netos**
(antes de accesos y aparte de `WIP-CUL-1`). Se despacha FIFO por cuna completa
con par libre y plaza reservable en destino; la retirada al arrancar el CNC de
destino supone liberación de la cuna vacía o comprobación de ocupación del
resguardo de intercambio (precedente de bloqueo tras servicio en [TU
Eindhoven](https://pure.tue.nl/ws/files/1908995/573919.pdf); retenidas de
calidad se segregan). En `540` entradas con `49` centros y recorrido corto, `1`
plaza bloquea `CUL-BRUTO` y `CUL-A`, mientras con `2` o `3` desaparece el
bloqueo (picos de `6` y `8` piezas en origen y `2` plazas en destino),
conservándose `3` plazas como reserva ante perturbaciones.

### Capacidad de CUL-01 con 44 y 45 centros

El [contraste determinista](../scripts/contrastar_flujo_culata.py) y la
validación **VDI 3423 / DES** ([contraste de disponibilidad](criterio-modelado-evaluacion.md#revisión-metodológica-de-disponibilidad-vdi-3423-y-contraste-des))
adoptan **`45` centros dedicados (`8 + 19 + 18`)** al takt nominal de entradas
**`66,908104 s/entrada`** (`37,65 h/año` de holgura estática total en `CUL-01`,
frente al antecedente histórico de `48/50` centros con `A = 0,85` y reloj
efectivo `56,871888 s`). En `44` centros (`8+18+18`), `CUL-A` opera estable sin
bloqueo pero con holgura estrecha ante fallos; **`45` centros (`8 + 19 + 18`)**
absorbe paradas puntuales `S3` de `CUL-A` (`2.684,874 s`) con `+0,0 %` en
makespan (`wip_max = 2` piezas en DES y saldo al cierre `0` en `parada-cul-a.json`).

### Resolución del encaje dedicado de 45 centros (I-45 y U-45)

`solucion_cul01_dedicado_45` (`data/distribucion-planta/resultados/encaje-espacial-iu.json#/solucion_cul01_dedicado_45`)
encaja `8+19+18` en la envolvente previa de `29.250,00 m²` PB (`30.690,00 m²`
constr.) sumando `2.880,00 m²` en `CUL-01`, `4` zonas `ESP-CUL-*` (`6,0 × 4,0 m
= 96,00 m²`, plazas `3+1` de `1,20 × 1,00 m`) y `BASE-MAN-CUL` (`24,00 m²`) hasta
`19.129,18 m²` netos PB (`20.569,18 m²` constr.). En **`I-45`** (`residuo
13,69 %`) sitúa `CUL-BRUTO` (`8`), `CUL-A` (`19`) y `CUL-CIERRES` (`18`) con
`OP-70 ↔ OP-90 = 24,36 m` y segregación Al/Fe `5,0 m`; en **`U-45`** (`residuo
13,52 %`) opera sobre ramales horizontales `BR-U-H0..H2` (`4,2 m`), conservando
compatibilidad directa con `44` centros al retirar `CUL-A-D2_0_0` en `I-45` o
acortar `CUL-A-S_4_0` en `U-45`.

Con takt nominal `4` piezas de `267,632 s` (`ROUND_CEILING` sobre `66,908104 s`,
`v ∈ {1,0; 1,5; 2,0} m/s`, maniobras `15/15/10/10 s`, bajo el techo `10 km/h` de
INSST NTP 714 y oferta [Jungheinrich ERE](https://www.jungheinrich.es/productos/carretillas-nuevas/transpaletas/transpaletas-electricas/ere-120-125-225-230-482544)),
`U-45` presenta `v_min = 1,21 m/s` (simple) y `1,93 m/s` (acoplado) con `1` par
y **se opera con `2` pares dedicados inter-esperas** (`I-45` tiene `v_min =
0,66 / 1,09 m/s`):

| Variante | Enlace | Borde-a-borde (acc / ida / ret, m) | Ciclo acoplado borde-a-borde | Pares nominales (`1,0 / 1,5 m/s` acopl.) |
| --- | --- | --- | ---: | --- |
| `I-45` | `L1: BRUTO→A` | `38,4 / 17,2 / 26,2` | `111,2 m` | `2 / 1` (`v_min = 1,09 m/s`) |
| `I-45` | `L2: A→CIERRES` | `18,2 / 17,2 / 18,2` | `70,8 m` | — |
| `U-45` | `L1: BRUTO→A` | `48,3 / 36,3 / 16,2` | `169,2 m` | `2 / 2` (`v_min = 1,93 m/s`) |
| `U-45` | `L2: A→CIERRES` | `36,2 / 40,7 / 72,7` | `153,8 m` | — |

En circuito cerrado (`9.000` entradas, `[1.000, 8.000)`, tope `3+1 = 4` cunas/extremo,
reposición `BASE-MAN-CUL +20 s`), **`8` cunas/enlace (`16` totales: `4` en `ESP-OUT` + `4` en base)**
mantienen `7.000` salidas, `ΔWIP = 0`, bloqueo nulo y `pico_dest_vacias = [1, 1]`
en todos los casos (`3`, `4` y `8` cunas/enlace). Se mantiene soporte local en
cada módulo `8×8 m` (criterio INSST MMC 2024 frente a recorridos medios de
`36–54 m` en pasillo).

```sh
bash scripts/uv.sh run --locked python scripts/calcular_encaje_espacial_iu.py
```

### Reparto local de culata y contraste sin averías (44 y 45 centros en I-45 y U-45)

La simulación acoplada completa en DES ([`simular_reparto_local_culata.py`](../scripts/simular_reparto_local_culata.py))
evalúa `44` (`8+18+18`) y `45` (`8+19+18`) centros en `I-45` y `U-45` sobre reloj
nominal (`66,908104 s/entrada`, `53,805 piezas/h`), soporte local `2` piezas
(`15 s/pieza` transferencia local), `4` pares locales `(1, 1, 1, 1)` + `2`
inter-esperas (`1,5 m/s`), `26` operarios directos comunes y puerto frontal fijo
único por módulo `8×8 m`. Los resultados en `data/distribucion-planta/resultados/reparto-local-culata.json`
muestran estabilidad completa sin bloqueos:

| Caso (`(1, 1, 1, 1)` local) | Salidas `[1k, 8k)` | Déficit / Cola ent. | `ΔWIP` / `WIP medio [mín–máx]` | Hambre (`B / A / C`) [s/ent.] | Espera pers. (`B / A / C`) [s/ent.] | U inter (`L1 / L2`) [%] | U local (`B / A_in / A_out / C`) [%] |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `I-45` `45` (`8+19+18`) | `7.000` | `0` / `0` | `0` / `54,977` [`52–58`] | `79,557` / `135,512` / `110,973` | `0,000` / `0,000` / `0,000` | `46,38` / `36,32` | `69,70` / `79,20` / `82,18` / `73,72` |
| `I-45` `44` (`8+18+18`) | `6.998` | `2` / `0` | `+2` / `54,545` [`52–58`] | `79,557` / `68,587` / `111,048` | `0,000` / `0,004` / `0,000` | `46,38` / `36,32` | `69,70` / `74,63` / `76,80` / `69,49` |
| `U-45` `45` (`8+19+18`) | `7.000` | `0` / `0` | `0` / `56,096` [`53–59`] | `79,554` / `135,525` / `110,855` | `0,003` / `0,004` / `0,003` | `60,83` / `56,99` | `74,35` / `80,61` / `83,12` / `77,25` |
| `U-45` `44` (`8+18+18`) | `7.000` | `0` / `0` | `0` / `55,709` [`53–59`] | `79,529` / `68,620` / `110,880` | `0,027` / `0,027` / `0,045` | `60,83` / `57,01` | `74,35` / `72,54` / `75,21` / `77,26` |

- Todos los casos conservan **`0,0` s/entrada de bloqueo**, **`pico_por_cnc = 1`**,
  **`cola_entrada = 0`**, vaciado exacto de `9.000` piezas y `8+8 = 16` cunas.
- A diferencia del antiguo cuello del `98–99 %` en `U-50`, en `U-45_45` todas las
  utilizaciones locales quedan en `74,35–83,12 %` (y en `36.000` entradas,
  `I-45_45`, `I-45_44`, `U-45_45` y `U-45_44` mantienen `WIP` acotado dentro de
  `6` piezas de amplitud y bloqueo `0,0 s/entrada`).

```sh
bash scripts/uv.sh run --locked python scripts/simular_reparto_local_culata.py
```

### Parada puntual en CUL-A

Cada parque se contrasta frente a su corrida nominal con `26` operarios y su
dotación local: `(1, 1, 1, 1)` en `I-45` y `(1, 1, 1, 2)` en `U-45`. Tras
`1.800` intervalos se detiene un puesto común activo (`CUL-A-A_0_1` en `I-45`;
`CUL-A-N_0_1` en `U-45`) durante `2.684,874 s` (`S3` sobre el reloj nominal
`66,908104 s/entrada`) y se mide hasta la entrada `8.000` en `parada-cul-a.json`:

- **`I-45` (`45` centros):** déficit máximo `4` piezas, saldo al cierre `0`,
  vuelta a cadencia en `4.005,936 s` y absorción en `410.807,206 s` (en `44`
  centros: máx. `5`, saldo `-3`, vuelta `8.020,423 s`).
- **`U-45` (`45` centros):** déficit máximo `5` piezas, **`saldo = 0` al cierre**,
  vuelta a cadencia en `5.344,098 s` y absorción en `386.720,288 s` (frente a
  `44` centros, donde cierra con saldo `2` sin absorber antes de la entrada `8.000`).

**Se consolida `CUL-01` con `45` centros dedicados (`8 + 19 + 18`)**: absorbe
completamente la parada puntual con saldo cero, reduce la utilización de
reparto local a `74–83 %` y encaja dentro de las cajas compactadas `U-45-COM` e `I-45-COM`.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_parada_cul_a.py
```

### Capacidad de lavado, control y auditoría de culata

Según la [secuencia de lavado y liberación](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata)
(`303.461` entradas, `4.794 h` efectivas/unidad = `5.640 × 0,85`, reglaje c/20
piezas incluido; la fila `4 / 5` de `CUL-03` se conserva como condicionante
histórico de `A = 0,85` frente al parque vigente de `4` lavadoras validadas en DES):

| Recurso | Ciclo + reglaje, s/entrada | Entradas por hora efectiva y unidad | Entradas anuales por unidad | Nominal / condicionado | Uso condicionado |
| --- | ---: | ---: | ---: | ---: | ---: |
| CUL-03, cámara individual | 200 + 30 | 15,65 | 75.037 | 4 / **5** | 80,88 % |
| CUL-04, puesto equivalente | 630 + 45 | 5,33 | 25.568 | 10 / **12** | 98,91 % |

Bajar a `4` lavadoras exigiría `<= 227,488 s/entrada` (`-2,512 s`; `5` conservan
`54,359 s` de margen); bajar `CUL-04` a `11` puestos exigiría `<= 625,591
s/entrada` (los `12` dejan `7,463 s` de margen). Los `600 s` de `CUL-04` son
presupuesto agregado: solo tras conciliar tareas puede imputarse tiempo a
`SUP-03` y recalcular la línea (espera de resultado = retención). Para compra,
[BAUFOR](https://www.baufor.com/en/applications/automotive-parts-washers.html) y
[MecWash](https://www.mecwash.com/sectors/automotive/) acreditan oferta para
culatas; `EcoCflex 3L` (`500 mm`) queda descartada frente a `566,9 mm`, mientras
`MWX600` ([inventario comercial](inventario-equipos-comerciales.md)) admite la
caja sin sustituir la receta de `140 s` ni una oferta completa (módulo espacial
como reserva).

#### Carga de laboratorio para el estudio

El [análisis de `SUP-03`](../scripts/analizar_metodo_humano_sup03.py) (`data/fabricacion/resultados/metodo-humano-sup03.json`) cierra la carga de equipo y de atención humana de `SUP-03` en régimen de **3 turnos alineado con producción** (`5.640 h/año` nominales, `4.794 h/año` efectivas a `A = 0,85`), actualizando el redondeo de lavado a las **`4` lavadoras `CUL-03` vigentes** (`ceil(303.461 / 300) + (4 - 1) <= 1.015` muestras/año), incorporando las auditorías de cigüeñal y aplicando la regla de no duplicar controles de estación (`CUL-04`, `TAP-04`, `OP-140`). Conforme a **VDA 19.1 / ISO 16232** (riesgo de contaminación cruzada ferromagnética sobre aluminio y requisito de blanco `<= 10 %` del límite permitido), la extracción técnica se segrega en **dos cabinas independientes (`EXT-AL` y `EXT-FE`)**:

| Recurso de `SUP-03` | Familias y frecuencias | Carga de equipo (h/año) | Uso sobre `4.794 h` | Atención humana (h/año) | Equipos mínimos |
| --- | --- | ---: | ---: | ---: | ---: |
| CMM compartida | TAP c/20 (`1.264,4 h`), CUL c/20 (`1.264,5 h`), CIG brida/apoyos c/20 (`1.011,6 h`) | `3.540,5` (`2.528,9` Al) | `73,85 %` | `1.433,1` | `1` |
| Rugosímetro | CUL c/20 (`252,9 h`), CIG `PC-CIG-6` c/50 (`151,8 h`) | `404,7` | `8,44 %` | `290,8` | `1` |
| Extracción Al (`EXT-AL`) | TAP c/300 (`252,9 h`) + CUL `<= 1.015` muestras/año (`253,75 h`, `4` lavadoras) | `506,6` | `10,57 %` | `304,0` | `1` |
| Extracción Fe (`EXT-FE`) | CIG `PC-CIG-7` c/300 (`1.012` muestras/año, `1.200 s`/muestra, segregada) | `337,3` | `7,04 %` | `202,4` | `1` |
| Metalografía y dureza | CIG `OP-70`/`OP-80` c/1.000 (`304` muestras/año, `3.600 s`/muestra) | `304,0` | `6,34 %` | `202,7` | `1` |
| **Total atención humana `SUP-03`** | Periódica (`2.433,0 h/año`) + `+15 %` blancos VDA 19.1, arranques y calibración | — | `58,36 %` (1 téc./turno) | **`2.797,9`** | **`1` téc./turno** |

El redondeo actualizado a `4` lavadoras `CUL-03` reduce la sensibilidad de extracción de aluminio de `506,9` a **`506,6 h/año`** (`253,75 h/año` de culata), manteniendo el CMM conjunto de aluminio en **`2.528,9 h/año`**. Todos los equipos quedan cubiertos con `1` unidad mínima en 3 turnos (y con `1` técnico dedicado en `SUP-03` por turno al `58,4 %` de ocupación).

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

La comparación inicial partió de `43` bloques (`19.202,18 m²` netos y
`28.000,00 m²` brutos en una planta: **`I` `250,0 × 112,0 m`** vs **`U`
`200,0 × 140,0 m`**, con almacenes separados de muelles y `SUP-08` en una
planta), evidenciando la ventaja de `I` en tráfico unidireccional de camiones y
desacoplamiento `OP-70 ↔ OP-90` (`22,50` vs `5,80 m`) frente a los muelles
concentrados y apoyos semicentrales de `U`. Ese esquema evolucionó a las
[cajas paramétricas intermedias de `29.250 m²`](#envolvente-provisional-de-la-nave-y-comprobación-de-suficiencia)
(almacenes adosados a fachada y `SUP-08` en `3` plantas) y quedó cerrado en la
[decisión `I-45` frente a `U-45` comercial](#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial).

Sin parcela elegida, la orientación cardinal se resolverá por este orden: (1)
orientar frentes logístico y de personas a sus respectivos accesos; (2)
conectar las tres familias a entrada/expedición sin mezclar flujos; y (3)
ajustar oficinas, comedor y huecos a soleamiento, vistas y vientos. Conforme a
[IDAE, Guía técnica de luz natural, §4.2.4, pp. 40–41](https://www.idae.es/sites/default/files/documentos/publicaciones_idae/documentos_10055_gt_aprovechamiento_luz_natural_05_c7e314e8.pdf),
los huecos Norte aportan iluminación constante con menor ganancia solar que Este
y Oeste (estudio de luz difusa y protección solar; criterio de fachadas, no eje
universal de nave).

### Parque de partida para el inventario comercial

El parque de diseño aprobado (**VDI 3423 + DES**, reloj nominal
`66,908104 s/entrada`) adopta **`45` centros dedicados `CUL-01` (`8+19+18`)**,
**`4` lavadoras `CUL-03`**, **`5` centros `TAP-01 E1` con ATC** (`144 s`
manuales/pieza, `320 m²`; ver [ruta E1](rutas-fabricacion.md#ciclo-repetitivo-preliminar-de-la-tapa)),
**`1` torno `OP-20` en servicio** (`+ OP-20-RES` como plaza interior de reserva
contigua), **`3` unidades `OP-60/110`**, **`4` rectificadoras `OP-90`** y
**`2` equilibradoras `OP-130`**, sumando **`116` puestos base (`87` aluminio
común + `29` acero) + `OP-95` condicional + `OP-20-RES`**. Con `116` puestos
base, el programa neto sin compactar queda en `19.009,18 m²` PB / `20.449,18 m²`
construidos (`19.129,18 m²` PB / `20.569,18 m²` construidos con esperas locales
dedicadas en `encaje-espacial-iu.json#/solucion_cul01_dedicado_45`). El
[inventario comercial](inventario-equipos-comerciales.md) y `encaje-comercial.json`
implantan esta **línea base única (`116` puestos base + `OP-95` + reservas
interiores planificadas `OP-20-RES` y bandas `RES-*` hasta `422,53 m²` netos /
`~536 m²` brutos liberados frente al antecedente `125`)**, junto con `Komatsu
GPM320` (`9,80 × 8,68 m`), almacenes **`5N/5N` con pasillo retráctil de `3,60 m`**
bajo `10,0–10,5 m` libres (`ALM-PT`: `3.956,04 m²`, `66,6 × 59,4 m`; `ALM-ENT`:
`1.204,16 m²`, `42,4 × 28,4 m`; ahorro neto de **`4.862,98 m²`** frente a
`3N/2N · 4,2 m`), **`4` plazas (`48` piezas) en `WIP-CIG-1`** y **`WIP-CIG-2B`
con enfriamiento forzado de `60 min` (`3.600 s`) y `3` cestas (`108` piezas)**
en `40 m²` ([criterio](criterio-modelado-evaluacion.md#dotación-y-reservas-que-pasan-a-comprobación-de-encaje)).

### Programa espacial vigente (45 centros, E1 y 116 puestos base)

Resumen del programa espacial vigente (`45` centros `CUL-01`, `TAP-01 E1`,
`1 OP-20`, `KOMATSU-GPM240` base en modelo preliminar y `3N/2N · 4,2 m`; `116`
puestos base + `OP-95`, sin duplicar pasillos troncales/internos ni `SUP-02`),
almacenado bloque a bloque en `data/distribucion-planta/resultados/encaje-espacial-iu.json#/programa_espacial`
(conservando el antecedente histórico `48/50` centros y `E0` en la descripción
del bloqueo previo superado):

| Macrocategoría (`encaje-espacial-iu.json#/programa_espacial`) | Composición principal | Superficie neta (m²) |
| --- | --- | ---: |
| Producción (`116` base + `OP-95`) | `87` Al (`CUL-01` `45` uds `2.880,00`, `TAP-01 E1` `5` uds `320,00`, `CUL-03` `196,00`, etc.) + `29` Fe (`1 OP-20`, `4 OP-30-50`, `3 OP-60-110`, etc.) + `1 OP-95` (`42,25`, `freq = 0`) | 5.420,00 |
| Almacenes (`3N/2N · 4,2 m`) | `ALM-PT` (`7.023,96 m²`, `1.607` bast./fam.) + `ALM-ENT` (`2.999,22 m²`, `1.251` pos. / `1.260` inst.) | 10.023,18 |
| Playas de muelles (`IN/OUT`) | `SUP-01-07-OP-IN` (`504,00 m²`) + `SUP-01-07-OP-OUT` (`600,00 m²`), adosadas sin troncal interpuesto | 1.104,00 |
| WIP y cuarentenas | `6` buffers `WIP-*` (`232,00 m²`, incl. `WIP-TAP-1` = `6` bast. `SUP-02`) + `7` recintos `Q-*` (`130,00 m²`) | 362,00 |
| Apoyos técnicos (`SUP-03/04/05-06`) | `SUP-03` (`240,00`, `ISO 16232:2018` pendiente de texto íntegro), `SUP-04` (`360,00`) y `SUP-05-06` (`540,00`, `3` aleaciones + lodos CBN; central de fluidos sin seleccionar) | 1.140,00 |
| Bloque social/oficinas (`SUP-08`) | `PB` (`960,00 m²`) + `P2+P3` (`1.440,00 m²`; sector independiente `RD 164/2025` art. 4) | 960,00 *(PB)* / 2.400,00 *(constr.)* |
| **Total neto (`42` bloques canónicos)** | **Excede por sí solo la envolvente previa de `12.000,00 m²`** | **19.009,18** *(PB)* / **20.449,18** *(constr.)* |

Este bloque recoge el modelo espacial preliminar `3N/2N` antes de compactar;
la **línea base comercial compactada vigente (`U-45-COM` e `I-45-COM`)** ocupa
**`14.309,72 m²` netos en PB** (**`15.749,72 m²` construidos** con `SUP-08`,
`116` puestos base + `OP-95` + `422,53 m²` netos de reservas interiores de
flexibilidad `OP-20-RES` y `RES-*` dentro de las cajas exteriores conservadas,
`5N/5N · 3,60 m`) en
`data/distribucion-planta/resultados/encaje-comercial.json#/programa_comercial`.
Se mantienen vigentes las exclusiones y reservas técnicas: `EcoCflex 3L`
sigue descartada por cota (`500 < 566,9 mm`), `KOMATSU-GPM240` (`240 < 248 mm`)
fue sustituida por `Komatsu GPM320` en la línea comercial y `OP-95` (`42,25 m²`,
`freq = 0`) permanece fuera del parque base salvo que `PC-CIG-6` detecte
`Ra > 0,25 µm` en cota.

### Contraste en igualdad de programa y superficie (`I` vs `U`)

En el antecedente `29.250,00 m²` PB (`30.690,00 m²` constr.), ambos esquemas
encajan los `42` bloques (`19.490,18 m²` PB), con `39` bloques conectados a
pasillos vehiculares conexos (`>= 4,2 m`, sin fondos de saco en `BR-*`), `3`
recintos peatonales en `SUP-08-PB`, `2` pasos directos almacén–playa (`2,00 m`,
sin troncal interpuesto) y segregación Al/Fe (`5,0 m`, `TRUNK-SEP-FE`):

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

El antecedente `29.250 m²` cataloga **`7 + 7` cruces puntuales inevitables**
(`CR-I-01..07` y `CR-U-01..07` en
`data/distribucion-planta/resultados/encaje-espacial-iu.json#/cruces_inevitables`),
frente a **`6` cruces (`CR-I-COM-01..06`) en `I-45` comercial** y **`8`
(`CR-U-COM-01..08`) en `U-45` comercial**
(`data/distribucion-planta/resultados/encaje-comercial.json#/layouts`),
manteniendo en `U` el riesgo remanente exterior por compartir frente Oeste
`IN/OUT` (`CR-U-01` / `CR-U-COM-01`). En todos los bordes largos paralelos sin
paso transversal entre pasillos peatonales y tráfico vehicular o bloques
(`PED-* || TRUNK-* / SUP-08-PB / BR-*`) es obligatoria la **segregación física
continua peatón–vehículo** mediante barandilla/defensa (`RD 486/1997`),
restringiendo el paso a las cabeceras balizadas.

### Intralogística, unidades de transferencia y matriz O–D Manhattan

La red proyecta puertos en todos los pasillos vehiculares adyacentes (`>= 4,2 m`)
más pasos directos de `2,00 m` almacén–playa (`S-01`, `S-02`), sin vial
interpuesto (los pasillos internos de `4,2 m` en `ALM-*` se cancelan en
`Δ(U − I)`; los centroides en células largas introducen solo sesgos locales en
traspasos contiguos como `G-09/G-10`). Unidades de transferencia:
- **Bastidor (`12` piezas, `1,20 × 1,00 m`):** `25.289` entradas / `25.000`
  salidas/año por familia; cigüeñal (`propuesta-embalaje-ciguenal.json`)
  orientado a `726,7 mm` en `[1, 4, 3]` (`332,26 kg` terminado / `~365 kg` forja;
  encaje interior y tara por validar).
- **Bandeja / cuna no abrasiva (`4` piezas):** `75.866 viajes/año` por familia
  (`56,8–62,6 kg` culata, `22,3–23,1 kg` tapa, `110,8–121,7 kg` cigüeñal netos;
  tras `OP-90` cuna no abrasiva sobre apoyos principales; exige manipulación
  asistida por superar Tabla 2 INSST `15/20/25 kg`, `RD 487/1997`).
- **Cesta térmica (`36` piezas, `WIP-CIG-2A -> OP-80 -> WIP-CIG-2B -> OP-90`):**
  `8.430 viajes/año` (`~1.095 kg` netos forja; `OP-70 -> WIP-CIG-2A` en bandejas de `4`).
- **Contenedor viruta/lodo (`500 kg` estudio):** `883` (`~441,02 t/año`
  `AlSi7MgCu0.5`), `123` (`~61,15 t/año` `EN AC-46000`) y `1.654` (`~826,78 t/año`
  `42CrMo4 +QT` en `W-03A`; `W-03B` en `ND` para no duplicar masa).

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

Los `52` pares y buffers discretos constan en
`encaje-espacial-iu.json#/intralogistica_y_distancias` y en el HTML a escala.
Con las `7` cuarentenas contiguas (`QT-05A = 2,00 / 20,00 m`, `QT-05B = 14,75 /
14,25 m`, `QT-05C = 5,50 / 5,10 m`) y `S-01 = S-02 = 2,00 m`, `I` ahorraba
`5.021,69 km/año` ida (`+12,16 %` en `U`) y separaba `OP-70 ↔ OP-90` (`24,36`
vs `6,30 m`), mientras `U` acortaba tapas, muestreos y residuos; esa elección
abierta en aquel antecedente quedó cerrada en la
[decisión `I-45` frente a `U-45` comercial](#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial).

### Consecuencias sobre emplazamiento, sensibilidad en altura y transporte aéreo

En la **etapa previa sin compactar (`29.250,00 m²` PB / `30.690,00 m²` constr.,
`3N/2N · 4,2 m`)**, ninguna de las dos candidaturas activas de
[definición del emplazamiento](definicion-emplazamiento.md) admitía la nave en PB:

| Candidatura | Parcela (m²) | Techo ocupación PB (m²) | Edificabilidad total (m²) | Consecuencia verificada (previa `29.250 m²` PB vs comercial compactada) |
| --- | ---: | ---: | ---: | --- |
| `ESP-ARA-01` · PLATEA `LI-1.7` | 35.200,36 | 24.640,25 | 35.200,36 | Excedía techo PB en `4.609,75 m²` (`+4.510,36 m²` en edif.); con `I-45`/`U-45` comercial cumple techo PB (`+865,73`/`+476,65 m²`), **sin cabida para exteriores** |
| `ESP-ARA-03` · PLAZA `ALI-30` | 33.773,00 | 25.329,75 | 40.529,00 | Excedía techo PB en `3.920,25 m²` (`+9.839,00 m²` en edif.); con `I-45`/`U-45` comercial cumple techo PB (`+1.555,23`/`+1.166,15 m²`), **sin cabida para exteriores** |

**Sensibilidad en altura (`3N/2N → 5N/3N` a `4,2 m`):** elevando los niveles
con `1.607`/`1.251` bastidores y `+1.440,00 m²` de `P2+P3`, los almacenes bajan
de `10.023,18 m²` (`3N/2N`, nave `29.250,00 / 30.690,00 m²`) a `8.368,56 m²`
(`S1: 4N/2N`), `7.455,06 m²` (`S2: 4N/3N`) y **`6.519,84 m²` (`S3: 5N/3N`**,
ahorro `3.503,34 m²`, nave **`25.746,66 m²` PB / `27.186,66 m²` constr.**); ver
[cribado en altura](../specs/especificacion-parcela.md#cribado-con-almacenamiento-en-altura)
y `data/distribucion-planta/resultados/encaje-espacial-iu.json#/envolvente_y_emplazamiento`.

Superada esa etapa, el **redibujo comercial compactado (`5N/5N · 3,60 m` sobre
`116` puestos base + `OP-95` + `OP-20-RES` y reservas interiores `422,53 m²` netos / `~536 m²` brutos, `14.309,72 m²` netos PB / `15.749,72 m²` constr.)**
compara en paridad **`I-45` comercial** y **`U-45` comercial**:

| Magnitud de encaje comercial compactado (`5N/5N · 3,60 m`) | `I-45` comercial | `U-45` comercial |
| --- | ---: | ---: |
| Dimensiones de nave (m) | `204,6 × 116,2` | `193,0 × 125,2` |
| Superficie bruta PB / construida con `SUP-08` (m²) | `23.774,52 / 25.214,52` | `24.163,60 / 25.603,60` |
| Separación Al/Fe y `OP-70 ↔ OP-90` (m) | `5,00` / `34,56` | `5,00` / `6,00` |
| Contacto almacén–muelle exterior (`OP-IN` / `OP-OUT`, m) | `42,0` O / `12,0` E (desacoplados) | `12,0` O / `12,0` O (frente común, `5,0 m` div.) |
| Contacto interior almacén–playa (`ENT–IN` / `PT–OUT`, m) | `12,0` / `50,0` (sin troncal) | `42,0` / `50,0` (sin troncal) |
| Cruces puntuales catalogados | `6` (`CR-I-COM-01..06`) | `8` (`CR-U-COM-01..08`) |
| Recorrido O–D cuantificado ida / i+v (km/año) | `40.731,52 / 81.463,04` | `43.144,57 / 86.289,14` (`+5,92 %`) |
| Revalidación `CUL-01` local (`6` pares `(1,1,1,1)`) | Invariante (`dx = −23,4 m`; diff `0,0 m`) | DES `comprobar=True`: `6.999/7.000` (`WIP 52–58`), bloq. `0`, util. máx. `84,19 %` |
| Margen techo PB en `PLATEA` / `PLAZA` (m²) | `+865,73` / `+1.555,23` (cumple techo PB) | `+476,65` / `+1.166,15` (cumple techo PB) |
| Rectángulo exterior cribado base / sensibilidad (m²) | `49.408,32` / `52.792,32` | `44.151,20` / `46.652,80` |

En `I-45` comercial, acero Row 1 y apoyos `SUP-03/05-06/04` se sirven desde
`TRUNK-CIG`, retirando `CR-I-07/08`; en `U-45` comercial, `PED-E` cruza tres
ejes (`CR-U-COM-06..08`). Al pasar al parque validado `45` centros (`8+19+18`)
sobre reloj nominal (`66,908 s`), la revalidación local de `U-45` con medios
`(1,1,1,1)` reduce el tramo `CUL-CIERRES` al `71,36 %` y el máximo local en
la entrada de `CUL-A` al `84,19 %`, con cero bloqueos en ambos layouts. Ambas
tienen **cero fondos de saco en `BR-*`**. En `I`, `TRUNK-E-INT` mide `37,5 m`
con bolsa `19,5×16,0 m`. En `U`, `TRUNK-DIV-W` mide `66,6 m` en X y tiene `42,4 m`
en fondo de saco. La banda Sur usa `P_S = ceil(A_aparcamiento / L_nave)`
(`41/49 m` en `I`; `44/52 m` en `U`; `43 m` en `I` daría `49.985,52 m² <
50.000 m²`). Aunque cumplen techo PB y edificabilidad de PLATEA y PLAZA, dejan
solo `1.109–2.926 m²` libres antes de patios `32 m`, vial PCI y retranqueos.
Registro y plano sin desplazamiento:
`data/distribucion-planta/resultados/encaje-comercial.json` y
[encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html);
quedan abiertos la capacidad residual de la retráctil a `7,2 m` y el recogido
de bastidor a ras de suelo.

### Decisión de configuración interior de referencia (I-45 comercial frente a U-45 comercial)

Integrando la geometría en paridad (`encaje-comercial.json`, [plano HTML](../data/distribucion-planta/resultados/encaje-comercial.html))
con el contraste dinámico simétrico de [`contraste-manutencion-comercial-iu.json`](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales):

| Criterio de decisión (`5N/5N · 3,60 m · E1 · 1 OP-20 + res.`) | `I-45` comercial (antecedente comparado) | `U-45` comercial (referencia) | Lectura comparativa |
| --- | --- | --- | --- |
| **(a) Flota total requerida** | `2+4+1 = 7` pares + `6` locales `CUL-01` = **`13` pares** (`Al 84,22 %`, `Fe 65,40 %`, carga `4,407`; mínima `2+3+1+6 = 12` cumple `7.920 / 7.926 / 7.922`, bloq. `0,00 h`) | `3+3+1 = 7` pares + `6` locales `CUL-01` = **`13` pares** (`Al 61,88 %`, `Fe 83,42 %`, carga `4,419`; mínima `2+3+1+6 = 12` cumple `7.924 / 7.926 / 7.924`, bloq. `0,00 h`) | Paridad de flota total (`13` base, `12` mínima sin bloqueo). La holgura en aluminio y el reparto `61,88 / 83,42 %` validan `U-45` |
| **(b) Distancias anuales y estabilidad** | **`40.731,52 km/año` ida** (`81.463,04` i+v); vuelta al ritmo `9,29..15,98 h` (`saldo 0` en todas las averías); espera en `G-07` (`3` plazas): `0,00 h` por destino | `43.144,57 km/año` ida (`86.289,14` i+v, **`+5,92 %`**); vuelta al ritmo `9,29..26,02 h`, `WIP-CIG-1` `48 pz` acota `OP-20` en `37` pz; espera en `G-07` (`3` plazas): `0,00 h` por destino | La I recorre `2.413,05 km/año` menos de ida. Ambas operan sin bloqueo con `13` pares |
| **(c) Seguridad, cruces y muelles** | **`OP-70 ↔ OP-90 = 34,56 m`**; **`6` cruces** (`CR-I-COM-01..06`); muelles desacoplados (`42,0 m` O / `12,0 m` E); `TRUNK-E-INT` (`37,5 m`) con bolsa `19,5×16,0 m` | `OP-70 ↔ OP-90 = 6,00 m`; **`8` cruces** (`CR-U-COM-01..08`); playa Oeste común (`12,0 / 12,0 m`, `5,0 m` div.); `TRUNK-DIV-W` de `66,6 m` en X con `42,4 m` en fondo de saco | La I separa más `OP-70` de `OP-90`, cataloga menos cruces y desacopla los muelles |
| **(d) Huella bruta y parcela exterior** | **`204,6 × 116,2 m` (`23.774,52 m²` PB / `25.214,52 m²` constr.)**; caja cribado **`49.408,32 m²`** (`52.792,32 m²` sens.; `49.985,52 m²` con `43 m`) | `193,0 × 125,2 m` (`24.163,60 m²` PB / `25.603,60 m²` constr.); caja cribado **`44.151,20 m²`** (`46.652,80 m²` sens.) | La I ahorra `389,08 m²` de nave. La U reduce la caja de cribado en `5.257,12 m²` y es la referencia de búsqueda |

Se adopta **`U-45` comercial (`193,0 × 125,2 m`, `24.163,60 m²` PB /
`25.603,60 m²` construidos)** como **configuración interior de referencia** por
el flujo en U y el frente logístico único al oeste. **`I-45` comercial
(`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²` construidos)** queda como
antecedente comparado y sus registros no se retiran. El cribado de parcela se
orienta a la caja de la U, **`241,0 × 183,2 m` (`44.151,20 m²` base;
`46.652,80 m²` en sensibilidad `35 m` / `334` plazas; `o >= 54,73 %`,
`e >= 0,5799` en base)**
([ficha de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial)).
Ni `PLATEA` ni `PLAZA` admiten los exteriores de ninguna de las dos.

Ambas configuraciones (`U-45-COM` e `I-45-COM`) han sido redibujadas y
contrastadas en igualdad de condiciones en `encaje-comercial.json` y
`contraste-manutencion-comercial-iu.json`. Con la retirada de `0,85` como
disponibilidad de máquina, los `~536 m²` liberados frente al programa de `125`
puestos se conservan dentro de la envolvente exterior modulada como **reservas
interiores planificadas de flexibilidad** (`OP-20-RES`, `RES-TAP-01`,
`RES-CUL-BRUTO`, `RES-CUL-A`, `RES-CUL-CIERRES`, `RES-OP-60`, `422,53 m²` netos).

En la lectura detallada frente a `I-45-COM`, `U-45-COM` intercambia mayor
recorrido anual en aluminio y entrada (`43.144,57` frente a `40.731,52 km/año`
de ida: `logistica_entrada` `4.273,84` vs `2.329,11`, `culata` `7.984,40` vs
`5.250,40` y `tapa` `7.702,98` vs `7.545,04 km/año`, con `C-01..C-04`
idénticas —`23,07 / 6,00 / 10,01 / 5,99 m`— y `C-05` de `129,7` vs `43,1 m`),
menor holgura `OP-70 ↔ OP-90` (`6,00` vs `34,56 m`), más cruces catalogados
(`8` vs `6`) y `TRUNK-DIV-W` (`66,6 m`, con `42,4 m` en fondo de saco entre
muelles de `12,0 / 12,0 m`), a cambio de acortar el acero (`20.265,95` vs
`22.566,72 km/año`, `G-08` `25,0` vs `99,7 m`), alinear la utilización de
flota base (`3+3+1`: `61,88 %` Al, `83,42 %` Fe, `6,33 %` térmico frente a
`2+4+1`: `84,22 %` Al, `65,40 %` Fe, `10,84 %` térmico) y reducir la caja de
cribado de parcela en `5.257,12 m²`. En averías con flota base, `I-45` cierra
todos los escenarios con saldo `0`, mientras `U-45` cierra en `0` en
`CUL_metrologia`, `TAP_lavadora` (`72,85 h`) y `CIG_OP30_50` (`129,73 h`) y deja
saldo `2` al cierre en `CIG_OP20` y `CIG_OP90` (retorno al ritmo en `12,64` y
`15,98 h`). El flujo operativo de `U-45-COM` mantiene los `6` pares locales
`(1,1,1,1)` de `CUL-01` y los almacenes `5N/5N` (`3,60 m`).

**Aseos.** El `RD 486/1997`, artículo 9 y anexo V-A, apartados 2.4.º y 2.6.º,
exige locales de aseo y retretes con lavabo en las proximidades de los puestos
y no fija metros. Las búsquedas en el catálogo AENORmas por «retrete»,
«servicios higienicos» y «aseo» no devolvieron una UNE de lugares de trabajo
que fije esa distancia. Esas tres búsquedas no agotan el catálogo. El extremo
opuesto a `SUP-08` llevará un retrete con lavabo. No es un segundo vestuario,
no reparte `SUP-08` por producción y no fija un ratio nuevo. Vestuarios,
duchas y comedor siguen en `SUP-08`.

**Condiciones de almacenamiento en altura y nota sobre transporte aéreo:**
subir a `5N` exige verificar holguras `Y3` (`100/125 mm`, `UNE-EN 15620:2022`),
cálculo de segundo orden (`φ_uls >= 1/500`, `Qph`, impacto `2,5/1,25 kN` y
losa, `UNE-EN 15512:2021+A1:2024`), inspección `PRSES` `<= 12 meses` (`UNE-EN
15635:2010`), `Ast`, gálibo bajo cercha y PCI (`RD 164/2025`). Elevar solo WIP
ahorra `<= 232 m²` en PB; un ahorro mayor exige estanterías altas con
entreplantas técnicas (`SUP-03/04`, aparte de `P2+P3` de `SUP-08`) o
monorraíl/pórtico ([referencia visual no
normativa](https://www.youtube.com/watch?v=ZkQfKeqALyE)), condicionados a
`UNE-EN 619:2022` (§4.2.6, §4.20.8.1–4 `>= 1,0 / 0,5 m`, `<= 0,2 m/s`), `UNE-EN
ISO 14122-1/2/3:2017` (`h >= 2.100 mm`, `w >= 800/1.000 mm`, barandilla `1.100
mm`, rodapié `>= 100 mm`), `RD 1215/1997` Anexo II y `RD 164/2025` (rociadores).

### Marco normativo verificado y pendientes

Resumen agrupado de requisitos legales y normativos (el desglose completo
cláusula a cláusula reside en `data/distribucion-planta/fuentes/normativa-implantacion-iu.json`
bajo `#/fuentes_boe_insst_verificadas`, `#/fuentes_une_verificadas` y
`#/normas_pendientes_acceso_integro`):

| Ámbito normativo | Normas y fuentes verificadas | Cláusulas clave y aspectos pendientes |
| --- | --- | --- |
| PCI y sectorización | `RD 164/2025` (`BOE-A-2025-7190`, art. 4, deroga `RD 2267/2004`); `CTE DB-SI` (`SI 1`, `SI 3`, 04/03/2025) | `SUP-08` (`2.400 m² > 250 m²`) constituye sector independiente del industrial; office PB acotado a `P <= 20 kW` (`SI 1` Tabla 2.1); evacuación `SI 3` con `2` escaleras (`h <= 14 m`). Pendientes: carga de fuego real, rociadores de nave (`OP-70/90`, `SUP-05-06`), densidad comedor y cálculo íntegro `SI 3-4` |
| Seguridad, accesibilidad, ergonomía y equipos | `RD 486/1997` + FAQ INSST 2015; `CTE DB-SUA` (`SUA 1/9`); `RD 487/1997` + Guía INSST 2024; `RD 681/2003` + `BASEQUIM 031`; `RD 1215/1997` | Puertas `>= 0,80 m`, pasillos `>= 1,00 m`, segregación física peatón–vehículo (`1,5 / 4,2 / 5,0 m`), botiquín `20 m²` (`> 50` trab.), ratios INSST (`1/15` M, `1+1/25` H, `1/10` duchas) y `SUA 9` (`Ø 1,50 m`, `1/10`, cabina `UNE-EN 81-70` pendiente); ayuda mecánica (`15/20/25 kg`) obligatoria en cigüeñal/bandejas/bastidores/cestas y preventiva en culatas (`14,2–15,6 kg`); extracción localizada y ATEX condicional; mantenimiento en parada (`5×4 m` en `4,2 m`) |
| Estanterías, manutención y accesos | `UNE-EN 15620:2022`; `15635:2010`; `15512:2021+A1:2024`; `619:2022`; `1398:2010`; `UNE-EN ISO 14122-1/2/3:2017` | `X3–X6 = 75 mm`, `Y3 = 75..175 mm` (`100/125 mm`), `Z1 >= 100 mm`, `Ast + >= 200 mm`, doble sentido `>= 3,30 m`; segundo orden (`φ_uls >= 1/500`, `Qph`, impacto `2,5/1,25 kN`, losa); `PRSES` e inspección experta `<= 12 meses` (`1,0 m`: `3/5/10 mm`); transportadores (`>= 1,0/0,5 m`, `<= 0,2 m/s`); rampas `<= 12,5 %`, ancho `>= vía + 0,70 m` (`>= 1,25 m`); pasarelas/escaleras (`h >= 2.100 mm`, barandilla `1.100 mm`, rodapié `>= 100 mm`) |
| Limpieza técnica | **`ISO 16232:2018`** (pendiente texto íntegro) + `VDA 19.1` (§4.2.1/§5) | Catálogo ISO/UNE y vista previa ANSI/ISO verificados (blanco `<= 10 %` del límite requerido); `VDA 19.1` no exige sala limpia `ISO 14644` fija si el blanco cumple. Sin cotejo íntegro no se fijan procedimientos ni blancos por método, y la separación Al/Fe en `SUP-03` queda como hipótesis preventiva |

## Orden de desarrollo y estudio económico

Las rutas y el recuento nominal alimentan la revisión del encaje. El estudio
económico comparará inversión, transformación y coste completo por familia.
La atención del personal depende de las tareas y la automatización: una
máquina no equivale a un operario. Los gastos compartidos se asignarán por
uso, sin imponer un reparto a partes iguales. El coste unitario no bloquea
las relaciones funcionales del esquema conceptual.

## Balance agregado de comparación

El parque vigente (`recuento-puestos.json` y `ruta-tiempos-ciguenal.json`,
validado por VDI 3423 y DES al reloj nominal de `66,908104 s/entrada`) reúne
**`116` puestos base** (`87` de aluminio con recepción común única —incluyendo
`45` `CUL-01` dedicados, `4` `CUL-03` y `5` `TAP-01 E1`— más `29` de cigüeñal
con `1` torno `OP-20-1` en servicio, `3` `OP-60/110`, `4` `OP-90`, `2` `OP-130`,
dejando fuera `OP-95` condicional y la reserva interior `OP-20-RES`), operando
bajo **`U-45` comercial** ([parque de partida para el inventario comercial](#parque-de-partida-para-el-inventario-comercial)).
Se conservan los criterios y límites vigentes ya fijados en
[recuento nominal de puestos](#recuento-nominal-de-puestos) y
[apoyos compartidos y efectos de las rutas](#apoyos-compartidos-y-efectos-de-las-rutas)
(segregación Al/Fe, filtración CBN dedicada en `OP-90`, lavados dedicados,
central de fluidos sin seleccionar, extracción dedicada en `SUP-03` sin verificar
blanco y lotes de preparación `20 / 200 / 1.000`).

## Decisiones y datos pendientes

**Decisiones vigentes y antecedentes trazados:** se conservan el alcance y
materiales de las tres familias sin montaje de motor (documentos dueños en
[rutas](rutas-fabricacion.md#base-del-caso)), la segregación Al/Fe (`5,0 m`),
el parque comercial validado (`116` puestos base + `OP-95` condicional + reserva
interior `OP-20-RES`, `5N/5N · 3,60 m`) y la selección de **`U-45` comercial
(`193,0 × 125,2 m`, `24.163,60 m²` PB / `25.603,60 m²` construidos)** como
**configuración interior de referencia** (con `I-45` comercial como antecedente
comparado, sin retirar sus registros), almacenes adosados sin troncal interpuesto
y `SUP-08` en tres plantas (`encaje-comercial.json`; el modelo previo sin
compactar permanece en `encaje-espacial-iu.json`).

| Pendiente | Qué debe resolver | Qué puede cambiar |
| --- | --- | --- |
| Validación en planta real de la línea base `U-45` comercial | **Cerrado en simulación y geometría:** `U-45` comercial por flujo en U y frente oeste único (`13` pares totales en `base`, `12` en mínima sin bloqueo; limitantes `centro_culata`, `centro_tapa`, `OP-60/110`; `WIP-CIG-1` de `4` plazas / `48` pz y `WIP-CIG-2B` de `3` plazas / `108` pz / `60 min`). Quedan por verificar en fase constructiva las interferencias dinámicas en pasillo, maniobras físicas `WIP` y circuito de retorno de portapiezas | No reabre Al/Fe `5,0 m`, `5N/5N · 3,60 m`, los `45` centros `CUL-01` ni `SUP-08` en tres plantas. Las reservas interiores (`OP-20-RES` + `RES-*`) absorben eventuales variaciones sin tocar la envolvente |
| Central de fluidos, `SUP-03`, `CUL-03` e `ISO 16232:2018` | Selección de central; dotación CMM, lotes de auditoría abiertos y consulta íntegra de `ISO 16232:2018` (vista previa `<= 10 %` blanco y `VDA 19.1` ya contrastados); oferta OEM de `CUL-03` (`566,9 mm`) y marcas comerciales | Superficie/entorno de `SUP-03` y adjudicación de marcas; se conservan la separación Al/Fe, lavados y recepciones |
| Emplazamiento, altura de estanterías y PCI/RSCIEI | Selección definitiva de parcela para `U-45` comercial (caja orientativa `44.151,20 m²` base / `46.652,80 m²` sens.). Si el fondo de saco de `TRUNK-DIV-W` pasa a bolsa, recalcular esa caja antes de seguir citando `44.151,20 m²`. Comprobar contorno útil, techos sobre superficie computable y maniobras. `PLATEA` y `PLAZA` siguen sin exteriores completos. Holguras y losa `5N/5N` a `3,60 m` (`UNE-EN 15620/15512/15635`), capacidad residual retráctil a `7,2 m`, sectorización y acometidas `RD 164/2025` | Retícula de pilares y cubierta a `10,0–10,5 m`. El frente de `16 m` es sensibilidad de tres puertas. El antecedente `I-45` conserva su caja de `49.408,32 m²` / `52.792,32 m²` |
| Detalle arquitectónico `SUP-08`, aparcamiento y nómina oficial | Validación de `SUP-08` sobre `U-45` comercial (`96` directos base conservan `+10` plazas frente a `dedicado_86`), retrete con lavabo en extremo opuesto, aparcamiento (`278–334` plazas cubriendo `H-RES-01` = `318`) y nómina por turno (`VDI 5200 Blatt 1`) en [dimensionado de plantilla](dimensionado-plantilla.md), `SI 3-4`, cabina `UNE-EN 81-70` y cocina (`P <= 20 kW`) | Distribución interior de oficinas, plazas de aparcamiento y nómina. Vestuarios, duchas y comedor siguen en `SUP-08`; el retrete nuevo no es un segundo vestuario ni un ratio nuevo |

Los pendientes propios de cada operación y de calidad se detallan en las
rutas. Siguen pendientes la comprobación dinámica de capacidad industrial, la
elección definitiva de parcela y la valoración de costes.

## Fuentes y alcance de la consulta

Las referencias de envolvente están en `data/distribucion-planta/fuentes/fuentes.json`
y `data/distribucion-planta/fuentes/envolvente-nave-fuentes.json`. El marco
normativo verificado (`10` documentos BOE/CTE/INSST, `8` normas UNE/EN/ISO y la
ficha/vista previa de `ISO 16232:2018` + `VDA 19.1`, pendiente de texto íntegro)
reside en `data/distribucion-planta/fuentes/normativa-implantacion-iu.json`. La
configuración interior de referencia (`U-45` comercial; `I-45` comercial queda
como antecedente comparado), su plano a escala y su contraste dinámico de
manutención residen en
`data/distribucion-planta/resultados/encaje-comercial.json`,
[encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html)
y `data/fabricacion/resultados/contraste-manutencion-comercial-iu.json`. El modelo
preliminar `3N/2N` y su plano interactivo a escala se conservan en
`data/distribucion-planta/resultados/encaje-espacial-iu.json` y
[esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html).

El contraste técnico adicional de las rutas se documenta en
[rutas preliminares](rutas-fabricacion.md#fuentes-y-límites).
Estos documentos de trabajo y el esquema no modifican por sí solos la memoria.
