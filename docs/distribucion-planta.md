# Propuesta de organización espacial de la planta

> **Estado vigente:** **`U-50` comercial** (`193,0 × 125,2 m`, `24.163,60 m²` en
> planta baja / `25.603,60 m²` construidos con `P2+P3` de `SUP-08`, `125`
> puestos base + reserva condicional `OP-95`, `50` centros dedicados `CUL-01`
> `9+21+20`, `6` centros `TAP-01 E1` con ATC, `2` tornos `OP-20`, `5` lavadoras
> `CUL-03`, `4` centros `OP-30–50` comp. `Komatsu GPM320`, almacenes `5N/5N ·
> 3,60 m` bajo `10,0–10,5 m` libres y `14` pares totales de manutención;
> registrado en `data/distribucion-planta/resultados/encaje-comercial.json` y
> [encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html),
> con contraste dinámico en `data/fabricacion/resultados/contraste-manutencion-comercial-iu.json`)
> es la **[configuración interior de referencia](#decisión-de-configuración-interior-de-referencia-i-50-comercial-frente-a-u-50-comercial)**
> por el flujo en U y el frente logístico único al oeste.
> **`I-50` comercial** (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²`
> construidos) queda como antecedente comparado y sus registros no se retiran. Las tablas y
> encajes de `48` centros compartidos `CUL-01` / `TAP-01 E0` (`8` centros) / `1
> OP-20` / almacenes `3N/2N` / nave bruta de `29.250,00 m²` PB
> (`recuento-puestos.json`, `balance-tapa.json` y `encaje-espacial-iu.json`, más
> [esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html))
> se conservan en este documento únicamente como **antecedentes reproducibles de
> cálculo** y referencia paramétrica previa.

Esta propuesta organiza el mecanizado, el tratamiento térmico local, el lavado
y el control de culatas, tapas de culata y cigüeñales, sus almacenes y sus
servicios (`recuento-puestos.json` para culata y tapa; `ruta-tiempos-ciguenal.json`
para `OP-10..OP-140`). Como planta externa especializada, las piezas liberadas
se embalan y expiden desde `ALM-PT` vía `SUP-01-07-OP-OUT` hacia la fábrica del
cliente (sin reserva de interfaz de montaje ni ensayo de motor). No incluye
gimnasio, dotación cerrada de CMM, nómina industrial oficial (pendiente en
[dimensionado de plantilla](dimensionado-plantilla.md)) ni proyecto de detalle
PCI/RSCIEI. La referencia `U-50` comercial y el antecedente `I-50` comercial
quedan verificados en geometría, grafo de pasillos y contraste dinámico de
manutención con `SUP-08`
(`960,00 m²` PB / `2.400,00 m²` construidos) y fachada directa de muelles; no
fijan una implantación definitiva en parcela ni sustituyen la elección del
emplazamiento ni la simulación estocástica.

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

Para dimensionar `SUP-08` sin falsificar la nómina pendiente en
[dimensionado de plantilla](dimensionado-plantilla.md) (que sigue en `null`),
se adopta una **hipótesis de diseño auditable en tres capas**: (1) **`96`
operarios directos/turno** del escenario precomercial (`TAP-01 E0`, `1 OP-20`,
`48 CUL-01`; `89` polivalentes, `124` bajo `H-RES-01`), pendiente de conciliar
con los **`94` puestos directos** del contraste comercial, sobre la referencia
`U-50` comercial, en
`plans/intenciones-plantilla-sup08-aparcamiento.md` (conservando `52–61` como
cota parcial previa); (2) **`12` indirectos/turno** (`4` mantenimiento, `3`
calidad/`SUP-03`, `4` intralogística/muelles, `1` utillaje/`SUP-04`), total
**`108` personas/turno** (`324` equiv. en 3 turnos antes de absentismo y
solapes); y (3) **`42` puestos diurnos** en oficinas/recepción (`P2+P3` y PB)
más **`15–20` visitas/externos** (punta de relevo `~180–210` operarios + `42`
oficina + `15–20` externos).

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
[decisión de configuración interior](#decisión-de-configuración-interior-de-referencia-i-50-comercial-frente-a-u-50-comercial).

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

### Comparación de centros compartidos y dedicados en CUL-01

Se compara un parque común frente a tres grupos dedicados bajo la secuencia
`CUL-BRUTO → CUL-A → CUL-CIERRES` (`CUL-A` en un amarre; guía/caja localizadas
en `CUL-CIERRES`; el parque común exige asignar campañas según el útil montado).
Usando `tiempos-ruta-estudio.json#/operaciones/1..6`, reglajes por `20` piezas y
takt `67,68 s` nominal / `56,871888 s` condicionado (`303.461` entradas,
`5.640 h/año`, `A = 0,85`), se suma antes del techo en común y por grupo en
dedicado:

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

### Capacidad de CUL-01 con 49 y 50 centros

El [contraste determinista](../scripts/contrastar_flujo_culata.py) inyecta
`9.000` piezas a `CUL-BRUTO` cada `56,871888 s` efectivos (`1` reglaje/20
entradas por grupo, reserva de personal disponible, intercambio inmediato de
vacías, sin averías ni rechazos) y mide salidas de `CUL-CIERRES` en
`[1.000, 8.000)` (`7.000` objetivo = `63,300 piezas/h` efectiva; caso corto con
`1` par compartido y largos con `1` par/enlace y acumulados `20/80/130 s` y
`25/95/150 s`):

| Ensayo | Salidas con 49 | Cambio de inventario con 49 | Salidas con 50 | Cambio de inventario con 50 |
| --- | ---: | ---: | ---: | ---: |
| Recorrido corto, 1 plaza por extremo | 6.834 | +166 | 7.000 | 0 |
| Recorrido corto, 2 plazas por extremo | 7.000 | 0 | 7.000 | 0 |
| Recorrido corto, 3 plazas por extremo | 7.000 | 0 | 7.000 | 0 |
| Recorridos largos, 3 plazas por extremo | 7.000 | 0 | 7.000 | 0 |
| Recorrido corto, 3 plazas, +10 s por entrada en `CUL-A` | 6.951 | +49 | 7.000 | 0 |

Con `1` plaza, `49` centros sufren `29,307 s/ent.` de bloqueo en `CUL-A` (los
`50` cumplen incluso con `29,517 s` de bloqueo); con `3` plazas y `+10 s` de
sensibilidad en `CUL-A`, los `49` desplazan bloqueo a `CUL-BRUTO` y en serie
ampliada (`36.000` entradas, ventana `[2.000, 34.000)`) caen a `31.768 / 32.000`
(`+232` piezas; balance estático `20 × 56,871888 / (1.135,726 + 10) = 99,28 %`),
frente a `32.000` exactas con `50`.

**Adoptar 50 centros (`9 + 21 + 20`) como referencia de diseño y presupuesto**
(`49` como comparación): el centro adicional eleva el margen estático de `CUL-A`
de **`1,712` a `58,584 s/entrada`** y pasa el límite a `CUL-CIERRES`
(**`43,998 s/entrada`**, `+42,286 s` sobre el grupo limitante; `+64 m²` hasta
`3.200 m²` de módulos más esperas). Este parque de `50` no cabe en las bahías
del antecedente `48` (`bloqueo_encaje_cul01_dedicado`: en `I` faltan `128 m²`;
en `U` A/B admiten `8` y C/D/E `16`, reparto `1+2+2` sin arista común y `4,2 m`
no fija la misión de `60 s`), resuelto a continuación junto con el [ensayo de
parada en CUL-A](#parada-puntual-en-cul-a).

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_flujo_culata.py
```

### Resolución del encaje dedicado de 50 centros (I-50 y U-50)

`resolver_encaje_cul01_dedicado_50` (`data/distribucion-planta/resultados/encaje-espacial-iu.json#/solucion_cul01_dedicado_50`)
encaja `9+21+20` en la envolvente previa de `29.250,00 m²` PB (`30.690,00 m²`
constr.) sumando `+128,00 m²` (`3.200,00 m²` en `CUL-01`), `4` zonas `ESP-CUL-*`
(`6,0 × 4,0 m = 96,00 m²`, plazas `3+1` de `1,20 × 1,00 m`) y `BASE-MAN-CUL`
(`24,00 m²`) hasta `19.738,18 m²` netos PB (`21.178,18 m²` constr.). En **`I-50`**
(`residuo 11,60 %`) desplaza `TRUNK-SEP-FE +4,5 m` al Norte (conservando
`OP-70 ↔ OP-90 = 24,36 m` y segregación Al/Fe `5,0 m`), sitúa `CUL-BRUTO` en `C`
(`9`), `CUL-A` en `A+B+D` (`8+6+7`) y `CUL-CIERRES` en `E+F+G` (`9+10+1`) y
cierra `PED-N-AL` con cruce `CR-I-08`; en **`U-50`** (`residuo 11,44 %`)
sustituye ramales Norte por horizontales `BR-U-H0..H2` (`4,2 m`) con `CUL-BRUTO`
al Sur (`4+5`), `CUL-A` (`7+14` + esperas/`BASE-MAN-CUL` en `BR-U-H0`) y
`CUL-CIERRES` al Norte (`6+14`, `C-01 = 6,86 m`), conservando compatibilidad con
`49` al retirar `CUL-A-D2` (`1` ud) en `I-50` o acortar `CUL-A-S` (`7→6`) en `U-50`.

El barrido paramétrico (`v ∈ {1,0; 1,5; 2,0} m/s` borde-a-borde, maniobras
`15/15/10/10 s`, takt `4` piezas con `f = 0,85` = `227,488 s`, `ROUND_CEILING`)
queda bajo el techo general de `10 km/h` (`2,78 m/s`) y giro de la [NTP 714 del
INSST (2005)](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/20-serie-ntp-numeros-681-a-715-ano-2005/ntp-714-carretillas-elevadoras-automotoras-ii-principales-peligros-y-medidas-preventivas)
(cubierto por oferta tipo [Jungheinrich ERE](https://www.jungheinrich.es/productos/carretillas-nuevas/transpaletas/transpaletas-electricas/ere-120-125-225-230-482544)
de `6–14 km/h` y tiempos orientativos de [Free Logistics](https://www.free-logistics.com/index.php/es/Fichas-Tecnicas/Generalidades/Tiempos-estandares-de-operaciones-en-Logistica.html),
descartando `VDI 3561 Blatt 2`); como `v_min = 2,54 m/s ≈ 9,14 km/h` en `U-50`
con `1` par roza el límite de `10 km/h` con giros a `90°`, **se cierra `U-50` con
`2` pares dedicados**:

| Variante | Enlace | Eje (acc / ida / ret, m) | Borde-a-borde (acc / ida / ret, m) | Ciclo acoplado borde-a-borde | Misión acoplada `v = 1,5 m/s` (`toma/ent/vuelta`) | Pares `f = 0,85` (`1,0 / 1,5 / 2,0 m/s` acopl.) |
| --- | --- | --- | --- | ---: | --- | --- |
| `I-50` | `L1: BRUTO→A` | `33,8 / 12,2 / 21,6` | `38,4 / 17,2 / 26,2` | `111,2 m` | `40,60 / 67,07 / 124,14 s` (`54,57 %`) | `2 / 1 / 1` (`v_min = 1,43 m/s`, `1,4276` exacto) |
| `I-50` | `L2: A→CIERRES` | `13,6 / 12,2 / 13,6` | `18,2 / 17,2 / 18,2` | `70,8 m` | `27,13 / 53,60 / 97,20 s` (`42,73 %`) | Suma `1,5 m/s`: `221,34 s` (`97,30 %`) |
| `U-50` | `L1: BRUTO→A` | `43,7 / 31,7 / 12,0` | `48,3 / 36,3 / 16,2` | `169,2 m` | `47,20 / 86,40 / 162,80 s` (`71,56 %`) | `2 / 2 / 2` (`v_min = 2,54 m/s`, `2,5336` exacto) |
| `U-50` | `L2: A→CIERRES` | `32,0 / 36,5 / 68,5` | `36,2 / 40,7 / 72,7` | `153,8 m` | `39,13 / 81,26 / 152,53 s` (`67,05 %`) | Suma `1,5 m/s`: `315,33 s` (`138,62 %`) |

En circuito cerrado ([`simular_cunas_cerradas`](../scripts/contrastar_flujo_culata.py),
`9.000` entradas, `[1.000, 8.000)`, tope `3+1 = 4` cunas/extremo, reposición
`BASE-MAN-CUL +20 s`), `3` cunas/enlace bastan para `50` centros pero disparan
`441` retornos vacíos (`350` en ventana) con `49` y bajan `U-50` a `6.999` a
`1,0 m/s`; por ello el suelo determinista común es `4` cunas/enlace (`8` totales)
y se fija una flota estructural de **`8` cunas/enlace (`16` totales: `4` en
`ESP-OUT` + `4` en base)**, con la que todos los casos `>= 4` (`1,0` y `1,5 m/s`
con `2` pares y `1,5 / 2,0 m/s` con `1` en `I-50`) cumplen `7.000` salidas, `ΔWIP
= 0`, bloqueo nulo y `pico_dest_vacias = [1, 1]`.

Como las distancias módulo `8×8 m ↔ ESP-*` alcanzan `8,00–72,80 m` en `I-50`
(medias `33,60–39,76 m`) y `1,00–86,10 m` en `U-50` (medias `38,68–49,52 m`) —`6–62 s`
solo ida a `1,38 m/s` (`83 m/min`) frente a los límites de la [Guía INSST MMC
2024](https://www.insst.es/documentacion/material-normativo/guia-tecnica-para-la-evaluacion-y-prevencion-de-los-riesgos-relativos-a-la-manipulacion-manual-de-cargas)
(`<= 1 m`, alerta `> 10 m` y reducción `10.000 → 6.000 kg/turno`)—, **se cierra
el criterio operativo** de dotar soporte local en cada módulo `8×8 m` (conservando
`1.140 s/pieza` y `26`/`33` operarios para `50` centros) y asignar el pasillo a
manutención.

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

Cada parque se contrasta frente a su corrida nominal con `26` operarios y su
dotación local estable: `(1, 1, 1, 1)` en `I-50` y `(1, 1, 1, 2)` en `U-50`.
Tras `1.800` intervalos se detiene un puesto común durante `2.684,874 s`
(`44,7 min`, hipótesis `S3` sobre el reloj efectivo que ya incluye `A = 0,85`) y
se mide hasta la entrada `8.000` en descarga libre de `CUL-CIERRES` (vuelta a
cadencia = dos bloques consecutivos de `20` intervalos iguales o superiores al
nominal; absorción = igualar y sostener saldo):

| Encaje | Centros totales | Atraso máximo (piezas) | Vuelta a cadencia (h) | Atraso al cierre (piezas) | Absorción exacta sostenida (h) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `I-50` | 49 | 8 | 1,78 | 0 | Sin confirmar |
| `I-50` | 50 | 4 | 0,83 | 2 | Sin confirmar |
| `U-50` | 49 | 6 | 2,10 | 0 | Sin confirmar |
| `U-50` | 50 | 4 | 1,15 | 0 | 96,88 |

Con `50` centros el atraso en cortes tras el primer bloque (`12 min`) no supera
`2` piezas (`4` máx. vs `6–8` con `49`), conservándose en los cuatro casos
piezas, cunas, cola de entrada nula y bloqueo nulo (el rebote de una pieza en
`U-50` `50` fija `96,88 h`). **Se cierra el diseño de referencia con `50` centros
(`9 + 21 + 20`)**: eleva el margen estático de `CUL-A` de `1,712` a **`58,584
s/entrada`**, cubriendo los `+10 s/entrada` de sensibilidad; la selección
comercial deberá confirmar ciclos y reglajes ofertados. Resultados en SQLite:
`data/distribucion-planta/resultados/parada-cul-a.json`.

```sh
bash scripts/uv.sh run --locked python scripts/contrastar_parada_cul_a.py
```

### Capacidad de lavado, control y auditoría de culata

Según la [secuencia de lavado y liberación](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata)
(`303.461` entradas, `4.794 h` efectivas/unidad = `5.640 × 0,85`, reglaje c/20
piezas incluido):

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

Para pedir capacidad a `SUP-03` se estudian auditoría dimensional/textura c/20
piezas y extracción por lote de lavado de hasta `300` piezas/lavadora (más
eventos de arranque, cambios o incidencias manteniendo identificación;
sensibilidad `300` y `900 s`/muestra):

| Recurso de SUP-03 | Demanda periódica de culata | Capacidad requerida en esta hipótesis |
| --- | --- | ---: |
| CMM | Hasta 15.174 muestras/año, a 300 s de ocupación por muestra | 1.264,5 h/año |
| Rugosímetro | Hasta 15.174 muestras/año | 252,9 h/año por cada 60 s de ocupación por muestra |
| Extracción y análisis de aluminio | Hasta 1.016 muestras/año, a 900 s por muestra | 254,0 h/año de conjunto |

El redondeo por `5` lavadoras suma a lo sumo `4` muestras al techo `303.461 /
300`. Sumando la carga cuantificada de tapa, la sensibilidad periódica total
alcanza **`2.528,9 h/año` de CMM y `506,9 h/año` de extracción de aluminio**
(`< 1` equipo de cada tipo sobre `4.794 h`, pendiente de cargas restantes,
eventos, calendario propio, plazo de respuesta, solapes internos, horas de
personal y segregación de extracción de acero).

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
[decisión `I-50` frente a `U-50` comercial](#decisión-de-configuración-interior-de-referencia-i-50-comercial-frente-a-u-50-comercial).

Sin parcela elegida, la orientación cardinal se resolverá por este orden: (1)
orientar frentes logístico y de personas a sus respectivos accesos; (2)
conectar las tres familias a entrada/expedición sin mezclar flujos; y (3)
ajustar oficinas, comedor y huecos a soleamiento, vistas y vientos. Conforme a
[IDAE, Guía técnica de luz natural, §4.2.4, pp. 40–41](https://www.idae.es/sites/default/files/documentos/publicaciones_idae/documentos_10055_gt_aprovechamiento_luz_natural_05_c7e314e8.pdf),
los huecos Norte aportan iluminación constante con menor ganancia solar que Este
y Oeste (estudio de luz difusa y protección solar; criterio de fachadas, no eje
universal de nave).

### Parque de partida para el inventario comercial

El parque de diseño adopta **`50` centros dedicados `CUL-01` (`9+21+20`)** y
**`TAP-01 E1`** con ATC (`6` centros, `144 s` manuales/pieza, `384 m²`; ver [ruta
E1](rutas-fabricacion.md#ciclo-repetitivo-preliminar-de-la-tapa)). Con `1 OP-20`
mantenía `124` puestos (`94` Al + `30` Fe + reserva `OP-95`) y `19.610,18 m²`
netos PB / `21.050,18 m²` construidos bajo la envolvente previa de `29.250,00 m²`
(`encaje-espacial-iu.json#/solucion_cul01_dedicado_50/programa_espacial_variante_50`;
el ensayo previo `I-50` sin compactar de `234 × 125 m` a `4,2 m` tampoco cabía
en PLATEA/PLAZA). Al pasar a `2` tornos `OP-20`, el [inventario
comercial](inventario-equipos-comerciales.md) y `encaje-comercial.json` fijan
como **línea base única de estudio (`125` puestos base + reserva `OP-95`)**:
`50` centros `CUL-01`, `6` `TAP-01 E1`, `2` tornos `OP-20` (`8,389 × 6,500 m`/ud.),
`5` lavadoras `CUL-03` (`7,254 × 6,780 m`/ud.), `4` centros `OP-30–50` con
`Komatsu GPM320` (`9,80 × 8,68 m`, o `WFL M35/M40`), almacenes **`5N/5N` con
pasillo retráctil de `3,60 m`** bajo `10,0–10,5 m` libres (`ALM-PT`: `3.956,04
m²`, `66,6 × 59,4 m`; `ALM-ENT`: `1.204,16 m²`, `42,4 × 28,4 m`; ahorro neto de
**`4.862,98 m²`** frente a `3N/2N · 4,2 m`, ver [estanterías y manutención](inventario-equipos-comerciales.md#estanterías-y-manutención))
y `WIP-CIG-2B` con **enfriamiento forzado de `60 min` (`3.600 s`) y `3` cestas
(`108` piezas)** en `40 m²` ([criterio](criterio-modelado-evaluacion.md#dotación-y-reservas-que-pasan-a-comprobación-de-encaje)).

### Programa espacial de comparación con 48 centros y E0

Resumen del **antecedente paramétrico de comparación** (`48` centros compartidos
`CUL-01`, `TAP-01 E0`, `1 OP-20`, `KOMATSU-GPM240` y `3N/2N · 4,2 m`; `124`
puestos base + `OP-95`, sin duplicar pasillos troncales/internos ni `SUP-02`),
almacenado bloque a bloque en `data/distribucion-planta/resultados/encaje-espacial-iu.json#/programa_espacial`:

| Macrocategoría (`encaje-espacial-iu.json#/programa_espacial`) | Composición principal | Superficie neta (m²) |
| --- | --- | ---: |
| Producción (`124` base + `OP-95`) | `94` Al (`CUL-01` `48` uds `3.072,00`, `TAP-01 E0` `8` uds `512,00`, `CUL-03` `245,00`, etc.) + `30` Fe (`1 OP-20`, `4 OP-30-50`, etc.) + `1 OP-95` (`42,25`, `freq = 0`) | 5.901,00 |
| Almacenes (`3N/2N · 4,2 m`) | `ALM-PT` (`7.023,96 m²`, `1.607` bast./fam.) + `ALM-ENT` (`2.999,22 m²`, `1.251` pos. / `1.260` inst.) | 10.023,18 |
| Playas de muelles (`IN/OUT`) | `SUP-01-07-OP-IN` (`504,00 m²`) + `SUP-01-07-OP-OUT` (`600,00 m²`), adosadas sin troncal interpuesto | 1.104,00 |
| WIP y cuarentenas | `6` buffers `WIP-*` (`232,00 m²`, incl. `WIP-TAP-1` = `6` bast. `SUP-02`) + `7` recintos `Q-*` (`130,00 m²`) | 362,00 |
| Apoyos técnicos (`SUP-03/04/05-06`) | `SUP-03` (`240,00`, `ISO 16232:2018` pendiente de texto íntegro), `SUP-04` (`360,00`) y `SUP-05-06` (`540,00`, `3` aleaciones + lodos CBN; central de fluidos sin seleccionar) | 1.140,00 |
| Bloque social/oficinas (`SUP-08`) | `PB` (`960,00 m²`) + `P2+P3` (`1.440,00 m²`; sector independiente `RD 164/2025` art. 4) | 960,00 *(PB)* / 2.400,00 *(constr.)* |
| **Total neto (`42` bloques canónicos)** | **Excede por sí solo la envolvente previa de `12.000,00 m²`** | **19.490,18** *(PB)* / **20.930,18** *(constr.)* |

Este bloque **no representa la línea base comercial vigente**, compactada a
**`14.845,43 m²` netos en PB** (**`16.285,43 m²` construidos** con `SUP-08`,
`125` puestos base + `OP-95`, `5N/5N · 3,60 m`) en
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
frente a **`6` cruces (`CR-I-COM-01..06`) en `I-50` comercial** y **`8`
(`CR-U-COM-01..08`) en `U-50` comercial**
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
[decisión `I-50` frente a `U-50` comercial](#decisión-de-configuración-interior-de-referencia-i-50-comercial-frente-a-u-50-comercial).

### Consecuencias sobre emplazamiento, sensibilidad en altura y transporte aéreo

En la **etapa previa sin compactar (`29.250,00 m²` PB / `30.690,00 m²` constr.,
`3N/2N · 4,2 m`)**, ninguna de las dos candidaturas activas de
[definición del emplazamiento](definicion-emplazamiento.md) admitía la nave en PB:

| Candidatura | Parcela (m²) | Techo ocupación PB (m²) | Edificabilidad total (m²) | Consecuencia verificada (previa `29.250 m²` PB vs comercial compactada) |
| --- | ---: | ---: | ---: | --- |
| `ESP-ARA-01` · PLATEA `LI-1.7` | 35.200,36 | 24.640,25 | 35.200,36 | Excedía techo PB en `4.609,75 m²` (`+4.510,36 m²` en edif.); con `I-50`/`U-50` comercial cumple techo PB (`+865,73`/`+476,65 m²`), **sin cabida para exteriores** |
| `ESP-ARA-03` · PLAZA `ALI-30` | 33.773,00 | 25.329,75 | 40.529,00 | Excedía techo PB en `3.920,25 m²` (`+9.839,00 m²` en edif.); con `I-50`/`U-50` comercial cumple techo PB (`+1.555,23`/`+1.166,15 m²`), **sin cabida para exteriores** |

**Sensibilidad en altura (`3N/2N → 5N/3N` a `4,2 m`):** elevando los niveles
con `1.607`/`1.251` bastidores y `+1.440,00 m²` de `P2+P3`, los almacenes bajan
de `10.023,18 m²` (`3N/2N`, nave `29.250,00 / 30.690,00 m²`) a `8.368,56 m²`
(`S1: 4N/2N`), `7.455,06 m²` (`S2: 4N/3N`) y **`6.519,84 m²` (`S3: 5N/3N`**,
ahorro `3.503,34 m²`, nave **`25.746,66 m²` PB / `27.186,66 m²` constr.**); ver
[cribado en altura](../specs/especificacion-parcela.md#cribado-con-almacenamiento-en-altura)
y `data/distribucion-planta/resultados/encaje-espacial-iu.json#/envolvente_y_emplazamiento`.

Superada esa etapa, el **redibujo comercial compactado (`5N/5N · 3,60 m` sobre
`125` puestos base + `OP-95`, `14.845,43 m²` netos PB / `16.285,43 m²` constr.)**
compara en paridad **`I-50` comercial** y **`U-50` comercial**:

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

En `I-50` comercial, acero Row 1 y apoyos `SUP-03/05-06/04` se sirven desde
`TRUNK-CIG`, retirando `CR-I-07/08`; en `U-50` comercial, `PED-E` cruza tres
ejes (`CR-U-COM-06..08`). El `97,98 %` de `CUL-CIERRES` es del reparto local
anterior. En la U comercial, la revalidación local con medios `(1,1,1,1)` deja
ese tramo al `87,53 %` y el máximo local en la entrada de `CUL-A` al `88,21 %`.
El contraste de manutención no mide esa utilización. Ambas tienen **cero fondos
de saco en `BR-*`**. En `I`, `TRUNK-E-INT` mide `37,5 m` con bolsa `19,5×16,0 m`.
En `U`, `TRUNK-DIV-W` mide `66,6 m` en X y tiene `42,4 m` en fondo de saco.
La banda Sur usa `P_S =
ceil(A_aparcamiento / L_nave)` (`41/49 m` en `I`; `44/52 m` en `U`; `43 m` en
`I` daría `49.985,52 m² < 50.000 m²`). Aunque cumplen techo PB y edificabilidad
de PLATEA y PLAZA, dejan solo `1.109–2.926 m²` libres antes de patios `32 m`,
vial PCI y retranqueos. Registro y plano sin desplazamiento:
`data/distribucion-planta/resultados/encaje-comercial.json` y
[encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html);
quedan abiertos la capacidad residual de la retráctil a `7,2 m` y el recogido
de bastidor a ras de suelo.

### Decisión de configuración interior de referencia (I-50 comercial frente a U-50 comercial)

Integrando la geometría en paridad (`encaje-comercial.json`, [plano HTML](../data/distribucion-planta/resultados/encaje-comercial.html))
con el contraste dinámico simétrico de [`contraste-manutencion-comercial-iu.json`](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-50-y-u-50-comerciales):

| Criterio de decisión (`5N/5N · 3,60 m · E1 · 2 OP-20`) | `I-50` comercial (antecedente comparado) | `U-50` comercial (referencia) | Lectura comparativa |
| --- | --- | --- | --- |
| **(a) Flota total requerida** | `3+4+1 = 8` pares + `6` locales `CUL-01` = **`14` pares** (`Al 64,31 %`, carga `5,132`; mínima `2+4+1` entrega `7.919 / 7.937 / 7.922`, `−1` culata sobre `7.920` con `0,54 h-máq.` bloqueo) | `3+4+1 = 8` pares + `6` locales `CUL-01` = **`14` pares** (`Al 71,27 %`, carga `5,188`; mínima `3+3+1` satura `Fe` al `99,07 %`, cae a `7.896` cigüeñales y `27,45 h-máq.` bloqueo) | Paridad de flota base. La holgura de aluminio y el margen de la flota mínima quedan en la I vigente |
| **(b) Distancias anuales y estabilidad** | **`40.047,95 km/año` ida** (`80.095,90` i+v); vuelta al ritmo `7,78..19,16 h` (`base` acero: `63,300 pz/h` con saldo `2` en las tres averías de acero); espera en `G-07` (`3` plazas): `0,00 h` por destino / `0,34 h` por medio | `43.000,97 km/año` ida (`86.001,94` i+v, **`+7,37 %`**); vuelta al ritmo `7,78..19,16 h` y absorción estricta en `10,63 / 39,06 / 16,32 h` en acero; espera en `G-07` (`3` plazas): `0,00 h` por destino / `0,06 h` por medio | La I recorre `2.953,02 km/año` menos de ida. La U absorbe las tres averías de acero con flota base y saldo `0`; la I base deja saldo `2` en esas tres |
| **(c) Seguridad, cruces y muelles** | **`OP-70 ↔ OP-90 = 34,56 m`**; **`6` cruces** (`CR-I-COM-01..06`); muelles desacoplados (`42,0 m` O / `12,0 m` E); `TRUNK-E-INT` (`37,5 m`) con bolsa `19,5×16,0 m` | `OP-70 ↔ OP-90 = 6,00 m`; **`8` cruces** (`CR-U-COM-01..08`); playa Oeste común (`12,0 / 12,0 m`, `5,0 m` div.); `TRUNK-DIV-W` de `66,6 m` en X con `42,4 m` en fondo de saco | La I vigente separa más `OP-70` de `OP-90`, cataloga menos cruces y desacopla los muelles |
| **(d) Huella bruta y parcela exterior** | **`204,6 × 116,2 m` (`23.774,52 m²` PB / `25.214,52 m²` constr.)**; caja cribado **`49.408,32 m²`** (`52.792,32 m²` sens.; `49.985,52 m²` con `43 m`) | `193,0 × 125,2 m` (`24.163,60 m²` PB / `25.603,60 m²` constr.); caja cribado **`44.151,20 m²`** (`46.652,80 m²` sens.) | La I ahorra `389,08 m²` de nave. La U reduce la caja de cribado en `5.257,12 m²` y es la referencia de búsqueda |

Se adopta **`U-50` comercial (`193,0 × 125,2 m`, `24.163,60 m²` PB /
`25.603,60 m²` construidos)** como **configuración interior de referencia** por
el flujo en U y el frente logístico único al oeste. **`I-50` comercial
(`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²` construidos)** queda como
antecedente comparado y sus registros no se retiran. El cribado de parcela se
orienta a la caja de la U, **`241,0 × 183,2 m` (`44.151,20 m²` base;
`46.652,80 m²` en sensibilidad `35 m` / `334` plazas; `o >= 54,73 %`,
`e >= 0,5799` en base)**
([ficha de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-50-comercial)).
Ni `PLATEA` ni `PLAZA` admiten los exteriores de ninguna de las dos.

Hecho, sin redibujo. La U vigente no supera a la I en separación
`OP-70↔OP-90` (`6,00 m` frente a `34,56 m`), cruces catalogados (`8` frente a
`6`), ida (`43.000,97` frente a `40.047,95` km/año), aluminio con flota base
`3+4+1` (`71,27 %` y `2,138` pares frente a `64,31 %` y `1,929` pares), mínima
de acero `3+3+1` (`99,07 %` Fe, `7.896` cigüeñales y `27,45 h-máq.` de bloqueo,
frente a la mínima I `2+4+1`), `TRUNK-DIV-W` de `66,6 m` en X con `42,4 m` en
fondo de saco, fachadas de muelle de `12,0 m` y `12,0 m` en la misma playa
oeste, y planta baja mayor en `389,08 m²`.

La U vigente sí queda por delante en la caja de cribado (`44.151,20 m²` frente
a `49.408,32 m²`), en kilómetros de cigüeñal (`20.721,14` frente a
`22.566,72`), en utilización base de acero (`74,43 %` y `2,976` pares frente a
`76,91 %` y `3,075`) y de térmico (`7,42 %` y `0,074` pares frente a `12,74 %`
y `0,127`), en la absorción estricta de las tres averías de acero con flota
base y saldo `0` (`10,63 h`, `39,06 h` y `16,32 h`) mientras la I base deja
saldo `2` en esas tres, y en la espera sin medio de `G-07` (`0,06 h` frente a
`0,34 h`). En el subtotal cuantificado de ida, la U supera a la I en culata
(`+2.868,79` km/año), en la logística de entrada (`+1.944,73` km/año) y en
tapa (`+107,87` km/año). Ese subtotal no incluye los km anuales en `ND` de
`Q-S-CUL`, `Q-S-CIG-120`, `Q-S-CIG-140`, `QT-01`, `QT-02`, `QT-03`, `QT-04`,
`QT-05A`, `QT-05B`, `QT-05C` y `W-03B`. `C-01` a `C-04` miden igual en las dos
(`25,4 m`, `6,0 m`, `11,59 m` y `2,37 m`). `C-05` mide `43,1 m` en I y
`129,7 m` en U (`+2.165,00` km/año). `G-08`, de `WIP-CIG-2B` a `OP-90`, mide
`25,0 m` en U y `99,7 m` en I.

El refuerzo `4+5+1` corre, en I y en U, una nominal y las averías
`CUL_metrologia`, `TAP_lavadora` y `CIG_OP30_50`. En la avería `CIG_OP30_50` de
la I el cigüeñal cierra con saldo `0` y la absorción desde la reparación es de
`22,00 h`. `CIG_OP20` y `CIG_OP90` no están en esas averías. No hay serie de
`36.000` entradas ni parque de `49` centros sobre esta geometría comercial.

Hipótesis, sin cifra nueva. Sigue habiendo un solo frente oeste y un solo
patio. No se vuelve a fachadas opuestas, no se añade un segundo patio de
`32 m` y no se ensancha la nave para convertir `34,56 m` en ancho de pasillo.
El ajuste de prueba es: apoyar `REC-AL` en `OP-IN` y `ALM-ENT`; trasladar el
racimo `WIP-CUL-1`, `CUL-02`, `CUL-03` y `CUL-04` junto con `CUL-CIERRES` hacia
`ALM-PT`, sin mover solo `CUL-04`, y acortar también `L-04` y `L-05` si hace
falta para la holgura de aluminio; desolarpar `OP-70` y `OP-90` en X con
objetivo de comprobación por encima de `34,56 m` entre bordes, manteniendo
`WIP-CIG-2B` junto a `OP-90`; dejar un solo cruce peatonal de la banda de
acero allí donde hoy `PED-E` cruza tres cabeceras, conservar el cruce del
pliegue en U del cigüeñal, y no borrar el cruce de playa hasta que las
maniobras dejen de cruzarse; prolongar el divisor de `5,0 m` al patio único
para separar envolventes, sin tomar el frente de `16 m` como prueba de que la
playa común ya supera a la I; abrir `TRUNK-DIV-W` en `x = 0` o retirarlo del
tráfico ordinario y, si queda un fondo de saco, usar bolsa del orden de la ya
medida en la I (`19,5 × 16,0 m`) y recalcular la caja de parcela.

Aseos. El `RD 486/1997`, artículo 9 y anexo V-A, apartados 2.4.º y 2.6.º,
exige locales de aseo y retretes con lavabo en las proximidades de los puestos
y no fija metros. Las búsquedas en el catálogo AENORmas por «retrete»,
«servicios higienicos» y «aseo» no devolvieron una UNE de lugares de trabajo
que fije esa distancia. Esas tres búsquedas no agotan el catálogo. El extremo
opuesto a `SUP-08` llevará un retrete con lavabo. No es un segundo vestuario,
no reparte `SUP-08` por producción y no fija un ratio nuevo. Vestuarios,
duchas y comedor siguen en `SUP-08`.

No se abren la segregación Al/Fe de `5,0 m`, los almacenes `5N/5N` con pasillo
de `3,60 m`, los `50` centros `9+21+20` ni `SUP-08` en tres plantas. Los seis
pares locales siguen en `(1,1,1,1)` salvo que la DES del ajuste nuevo pida
otro reparto.

Hasta rehacer el encaje y el contraste siguen vigentes `43.000,97` km/año,
`71,27 %` de aluminio, `6,00 m`, `8` cruces y la mínima `3+3+1` fallida. El
ajuste solo se dará por mejor que la I si la ida baja de `40.047,95` km/año,
el aluminio base baja del `64,31 %` con `3` pares, la separación `OP-70`/`OP-90`
supera `34,56 m`, los cruces catalogados bajan de `6`, las playas oeste quedan
sin envolvente de maniobra común, `TRUNK-DIV-W` queda sin fondo confinado, el
cigüeñal sigue por debajo de `22.566,72` km/año y `G-07` sin medio sigue por
debajo de `0,34 h`. La mínima `3+3+1` solo se da por invertida con un ensayo
nuevo. La fase de plantilla, nómina, `SUP-08` y aparcamiento sigue `VDI 5200
Blatt 1` sobre esta referencia, sin dar por recalculado el ajuste.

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

El antecedente agregado (`recuento-puestos.json` y `ruta-tiempos-ciguenal.json`)
reúne `124` puestos condicionados (`94` de aluminio con recepción común única
—incluyendo `48` `CUL-01` compartidos y `8` `TAP-01 E0`— más `30` de cigüeñal
con `1` torno `OP-20`, dejando fuera `OP-95` y la dotación de apoyos), frente a
la línea base comercial/diseño adoptada (`50` centros dedicados `CUL-01`, `6`
`TAP-01 E1`, `2` tornos `OP-20` y **`U-50` comercial** en
[parque de partida para el inventario comercial](#parque-de-partida-para-el-inventario-comercial)
y [reparto dedicado de 50](#capacidad-de-cul-01-con-49-y-50-centros)). Se
conservan los criterios y límites vigentes ya fijados en
[recuento nominal de puestos](#recuento-nominal-de-puestos) y
[apoyos compartidos y efectos de las rutas](#apoyos-compartidos-y-efectos-de-las-rutas)
(segregación Al/Fe, filtración CBN dedicada en `OP-90`, lavados dedicados,
central de fluidos sin seleccionar, extracción dedicada en `SUP-03` sin verificar
blanco y lotes de preparación `20 / 200 / 1.000`).

## Decisiones y datos pendientes

**Decisiones vigentes y antecedentes trazados:** se conservan el alcance y
materiales de las tres familias sin montaje de motor (documentos dueños en
[rutas](rutas-fabricacion.md#base-del-caso)), la segregación Al/Fe (`5,0 m`),
el parque comercial (`125` puestos base + `OP-95`, `5N/5N · 3,60 m`) y la
selección de **`U-50` comercial (`193,0 × 125,2 m`, `24.163,60 m²` PB /
`25.603,60 m²` construidos)** como **configuración interior de referencia** (con
`I-50` comercial como antecedente comparado, sin retirar sus registros),
almacenes adosados sin troncal interpuesto y `SUP-08` en tres plantas
(`encaje-comercial.json`; el antecedente previo de `29.250,00 m²` /
`19.490,18 m²` PB permanece en `encaje-espacial-iu.json`).

| Pendiente | Qué debe resolver | Qué puede cambiar |
| --- | --- | --- |
| Ajuste de la referencia `U-50` comercial (**referencia cerrada; cifras de ventaja abiertas**) | **Cerrado como referencia:** `U-50` comercial por flujo en U y frente oeste único (`14` pares totales en `base`, limitantes `metrologia_culata`, `lavadora_tapa`, `turn_mill_OP30_40_50`, `WIP-CIG-2B` de `3` plazas / `60 min`). La U vigente no sustituye las cifras de la I en kilómetros, holgura de aluminio, separación, cruces, playa ni mínima de acero hasta rehacer encaje y contraste. Siguen por verificar las interferencias dinámicas en pasillo, maniobras físicas `WIP` y retorno de portapiezas | El ajuste de prueba de la decisión. No reabre Al/Fe `5,0 m`, `5N/5N · 3,60 m`, los `50` centros ni `SUP-08` en tres plantas. Los pares locales siguen en `(1,1,1,1)` salvo que la DES nueva pida otro reparto |
| Central de fluidos, `SUP-03`, `CUL-03` e `ISO 16232:2018` | Selección de central; dotación CMM, lotes de auditoría abiertos y consulta íntegra de `ISO 16232:2018` (vista previa `<= 10 %` blanco y `VDA 19.1` ya contrastados); oferta OEM de `CUL-03` (`566,9 mm`) y marcas comerciales | Superficie/entorno de `SUP-03` y adjudicación de marcas; se conservan la separación Al/Fe, lavados y recepciones |
| Emplazamiento, altura de estanterías y PCI/RSCIEI | Selección definitiva de parcela para `U-50` comercial (caja orientativa `44.151,20 m²` base / `46.652,80 m²` sens.). Si el fondo de saco de `TRUNK-DIV-W` pasa a bolsa, recalcular esa caja antes de seguir citando `44.151,20 m²`. Comprobar contorno útil, techos sobre superficie computable y maniobras. `PLATEA` y `PLAZA` siguen sin exteriores completos. Holguras y losa `5N/5N` a `3,60 m` (`UNE-EN 15620/15512/15635`), capacidad residual retráctil a `7,2 m`, sectorización y acometidas `RD 164/2025` | Retícula de pilares y cubierta a `10,0–10,5 m`. El frente de `16 m` es sensibilidad de tres puertas, no prueba de que la playa común ya supere a la I. El antecedente `I-50` conserva su caja de `49.408,32 m²` / `52.792,32 m²` |
| Detalle arquitectónico `SUP-08`, aparcamiento y nómina oficial | Validación de `SUP-08` sobre `U-50` comercial, retrete con lavabo en el extremo opuesto, aparcamiento y plantilla por turno (`VDI 5200 Blatt 1`) en [dimensionado de plantilla](dimensionado-plantilla.md), `SI 3-4`, cabina `UNE-EN 81-70` y cocina (`P <= 20 kW`) | Distribución interior de oficinas, plazas de aparcamiento y nómina. Vestuarios, duchas y comedor siguen en `SUP-08`; el retrete nuevo no es un segundo vestuario ni un ratio nuevo |

Los pendientes propios de cada operación y de calidad se detallan en las
rutas. Siguen pendientes la comprobación dinámica de capacidad industrial, la
elección definitiva de parcela y la valoración de costes.

## Fuentes y alcance de la consulta

Las referencias de envolvente están en `data/distribucion-planta/fuentes/fuentes.json`
y `data/distribucion-planta/fuentes/envolvente-nave-fuentes.json`. El marco
normativo verificado (`10` documentos BOE/CTE/INSST, `8` normas UNE/EN/ISO y la
ficha/vista previa de `ISO 16232:2018` + `VDA 19.1`, pendiente de texto íntegro)
reside en `data/distribucion-planta/fuentes/normativa-implantacion-iu.json`. La
configuración interior de referencia (`U-50` comercial; `I-50` comercial queda
como antecedente comparado), su plano a escala y su contraste dinámico de
manutención residen en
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
