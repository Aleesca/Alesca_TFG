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

La nave de 12.000 m² ensayada para dos familias resultó insuficiente al
incorporar la tapa. El programa de tres familias anterior a la compactación
sumaba más de 19.000 m² netos antes de pasillos. Las alternativas I y U se
compararon con una huella común de 29.250 m², también anterior al redibujo
comercial.

Consulta `data/distribucion-planta/resultados/encaje-espacial-iu.json` y
el [plano histórico a escala](../data/distribucion-planta/resultados/esquema-general.html).
Los comparadores de nave de Toyota, Baolide y Wagnerplanung y los límites
de su uso están en `data/distribucion-planta/fuentes/envolvente-nave-fuentes.json`.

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

La envolvente de diseño de `SUP-08` reserva **108 personas de taller por turno**
(96 directos y 12 indirectos en la hipótesis inicial), **42 puestos diurnos**
de oficinas y recepción, y **15–20 plazas para visitas y externos**. La
[validación de aforos y relevo](#validación-de-aforos-aparatos-y-relevo-de-sup-08)
comprueba esa envolvente frente al perfil operativo adoptado.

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

### Operación de los cruces en U-45-COM

Aplicar estas reglas en las ocho intersecciones del registro
`encaje-comercial.json#/layouts/U-45/cruces_catalogados`.

| Cruce | Regla de paso |
| --- | --- |
| `CR-U-COM-01`, frente oeste | Admitir una maniobra a la vez y dar prioridad a la salida lista. Admitir servicio simultáneo con ambos vehículos atracados. Aplicar la [regla de citas](#jornada-punta-del-frente-oeste-u-45-com) al agotar las esperas. |
| `CR-U-COM-02/03`, recepción y retorno de aluminio | Ceder al tráfico de `TRUNK-MID1/2`. Entrar con el cruce despejado y posición de descarga disponible. Conservar la separación Al/Fe. |
| `CR-U-COM-04`, ida y retorno de cigüeñal | Autorizar un solo movimiento cuando se solapen trayectorias de equipos cargados. Comprobar el hueco de recepción, incluido `WIP-CIG-3` en la reentrada `OP-100 → OP-110 → WIP-CIG-3 → OP-120`. |
| `CR-U-COM-05`, vestuarios, y `06–08`, corredor este | Conservar las barreras y concentrar el tránsito en los pasos protegidos. Dar prioridad peatonal y detener el vehículo antes del paso ocupado. Situar las esperas fuera del barrido. |

La implantación debe comprobar el barrido y la visibilidad con el medio y
la carga definitiva, el espacio de espera antes del cruce y la llegada de
peatones en los relevos. El ensayo del frente oeste sí contrasta la cola
de vehículos. Los cruces interiores conservan pendiente la comprobación
de concurrencia y de capacidad con la circulación real.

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
los resultados de culata, tapa y cigüeñal y calcula utilización y margen.
El dimensionado comercial usa el reloj nominal de **66,908104 s/entrada**
y el [parque validado con VDI 3423 y DES](#parque-de-partida-para-el-inventario-comercial).
El [cálculo de entradas](rendimiento-produccion.md) recoge demanda, calidad y
reserva estadística. Para regenerar `recuento-puestos.json` en SQLite y
actualizar la tabla inferior, verificar antes las rutas,
`cadencia-objetivo.json` y `balance-tapa.json`:

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_recuento_puestos.py
```

En el **antecedente con `F_cap = 0,85`**, el reloj efectivo era de
`56,872 s/entrada` (`5.640 × 3.600 × 0,85 / 303.461`). El cálculo recorría
todas las etapas con cada entrada, con calidad y capacidad efectiva ya
aplicadas. Con `48` `CUL-01` compartidos, `8` `TAP-01 E0` y `1 OP-20`,
todos los márgenes estáticos son positivos (capacidad equivalente restante, no
esperas admisibles ni capacidad transferible), siendo los limitantes `CUL-04`
(`675 s/entrada` en `12` puestos, `98,91 %`, margen `7,463 s`), `CUL-01` (`48`
uds, `98,35 %`, `3.072 m²`, margen `44,977 s`), `TAP-01 E0` (`8` uds, `97,42 %`,
margen `11,703 s`) y `OP-20` (`1` ud, `97,06 %`, margen `1,672 s`). El [balance
de lavado y control de culata](#capacidad-de-lavado-control-y-auditoría-de-culata)
imputa la descarga a `CUL-03` (`5` uds) y la lavadora de tapa (`1` ud, `93,4 %`)
conserva `3,772 s/entrada`. La recepción común suma culata y tapa antes del
techo (`345,6 s/juego`, `7` uds, margen `52,503 s`); `recepcion_ciguenal` queda
aparte (`124,5 s/entrada`, `3` uds, margen `46,116 s`). La etapa comercial
anterior al contraste VDI 3423 estudió `50` centros dedicados `CUL-01`
(`9+21+20`), `6` centros `TAP-01 E1` y `2` tornos `OP-20`. El
[inventario comercial](inventario-equipos-comerciales.md#equipos-de-producción-y-auxiliares)
recoge los comparadores de equipo.

La atención manual no equivale al número de máquinas (`324 s/entrada` en `TAP-01
E0` + operaciones finales; `434 s/entrada` `operario_s` en cigüeñal; `2.170` de
ciclo + `300 s-persona` de preparación en culata, contrastados en ventana de
`540` entradas en [dimensionado de plantilla](dimensionado-plantilla.md)).
La auditoría de tapa añade `1.264,4 h/año` de CMM y `252,9 h/año` de extracción
fuera del ciclo de control. El [dimensionado de laboratorio](#carga-de-laboratorio-para-el-estudio)
reúne las cargas de estudio de las tres familias.

El límite nominal de la tabla calcula `techo(300.000 ×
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

En `balance-tapa.json#/comparativa_escenarios_TAP_01/0`,
el antecedente **`TAP-01 E0`** registra `442,072 s` de ciclo +
`1.200 s/1.000` de preparación = `443,272 s/entrada` (`324,0 s` manuales;
sensibilidad `[0,80×..1,35×]` `7..11`), resultando **`8` centros (`512 m²`,
`97,42 %`, margen `11,703 s`, `7` nominales como cota inferior)** y **`6`
operarios equivalentes** (`techo(303.461 × 324,0 / (5.640 × 3.600 × 0,85))`).
En la línea base comercial vigente ([parque de
partida](#parque-de-partida-para-el-inventario-comercial), [inventario
comercial](inventario-equipos-comerciales.md), `encaje-comercial.json`) rige
**`TAP-01 E1` (ATC de `4` conjuntos preajustados)**: `310,072 s` (`311,272 s`
ocupación, `144,0 s` manuales), **`5` centros y `320 m²`**. El escenario
previo con `F_cap = 0,85` obtenía `6` centros y `384 m²`.

El recurso funcional conserva cuna a `8°`, recorridos `800×700×500 mm`, módulo
`8×8 = 64 m²` (`5×4 m` + bandas `1,5/2 m`, sin selección comercial) y exigencia
obligatoria de `revision_estabilizada` (`CP1/CP2` en `F139/F140` y zapatas
`B1/B2` desplazadas) antes de la liberación CAM. Las operaciones finales suman
`116,5 m²`: `4` bancos `TAP-02` (`3..5`, `3×3 m`), `1` lavadora `TAP-03` (`1..2`,
`7×7 m` con cuerpo `4×3 m`) y `3` puestos `TAP-04` (`2..4`, `3,5×3 m`). El
lavado ocupa `53,1 s/pieza` equivalentes (`210 s` por cesta de `4` más
`0,6 s/pieza` de preparación). La
[ruta de tapa](rutas-fabricacion.md#resumen-reproducible-de-recursos-residencia-sensibilidad-y-escenarios-de-tap-01)
distingue esa ocupación de la residencia con la espera de formación de cesta.
El cribado previo a `F_cap = 0,85` dejaba `15,0 s/cesta` de margen
(`3,77 s/pieza`), con `49 m²` si se añadía una segunda unidad. Falta contrastar receta,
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

Los `7` puestos equivalentes de `REC-AL` incluyen culata y tapa. El
[contraste de jornada](#jornada-punta-del-frente-oeste-u-45-com) separa el
servicio de un camión del tiempo de control y liberación por calidad.

### Jornada punta del frente oeste U-45-COM

El [cálculo de citas](../scripts/comprobar_jornada_muelles_u45.py) ensaya
**15 visitas de recepción y 15 de expedición en 24 h**, con una puerta por
flujo. Se toma la entrega de culata como base y se supone una unidad de
estudio de 12 piezas por bastidor de 1,20 × 1,00 m para las tres familias.
Las cargas de acero, tapa y terminado se deben verificar con sus embalajes
reales, taras, estiba y reparto de masa. El máximo de 26 bastidores por
vehículo es una sensibilidad de capacidad, condicionada a esa misma
comprobación.

| Flujo | Carga de estudio por familia en el día punta | Secuencia en la puerta |
|---|---|---|
| Recepción | 108 bastidores, 1.296 preformas (3 viajes de 22 y 2 de 21). Por viaje de 22, masa neta aproximada de 4,07 t de culata, 8,03 t de cigüeñal o 1,53 t de tapa. | Descargar preformas, comprobar identificación y cargar hasta 22 vacíos de entrada de esa familia en el mismo camión. |
| Expedición con entregas durante el cierre | Hasta 101 bastidores, 1.212 piezas (1 viaje de 21 y 4 de 20). | Descargar vacíos de terminado y cargar producto liberado de esa familia. Se ensaya un retorno máximo igual a la carga expedida. |
| Expedición con entregas suspendidas durante el cierre | Hasta 107 bastidores, 1.284 piezas (2 viajes de 22 y 3 de 21). | Misma secuencia, con preparación de carga antes de la cita. |

Tomando 06:00 como origen, `IN` cita cada 90 min de 06:00 a 03:00 y
`OUT` hace lo mismo de 06:45 a 03:45. Cada puerta recorre cinco veces
la secuencia culata, cigüeñal y tapa. El servicio de estudio dura **55 min
en `IN` y 45 min en `OUT`**, incluidos los intercambios de vacíos y el
control logístico, con **8 min por movimiento** de entrada o salida.
La playa se ocupa por turnos, con prioridad a la salida lista y entrada
por antigüedad entre las puertas disponibles. En empate prima la cita
anterior. Se admite servicio simultáneo
con ambos vehículos atracados. Las cifras presuponen puertas dotadas durante
las 24 h, carga/descarga efectiva de las unidades y autorización de acceso
antes de ocupar una plaza. La portería y la dotación de muelles se deben
comprobar con los tiempos y horarios de implantación.

| Sensibilidad | Máximo de esperas simultáneas | Espera máxima | Última salida desde el inicio |
|---|---:|---:|---:|
| Citas base | 0 | 0 min | 22 h 46 min |
| Coincidencia de las citas IN de 12:00 y OUT de 12:45 a las 12:45 | 1 | 32 min | 22 h 46 min |
| Misma coincidencia con 60/50 min de servicio y 10 min por maniobra | 1 | 45 min | 23 h 15 min |
| Citas en hora con 70/60 min de servicio y 12 min por maniobra | 2, una por flujo | 56 min | 23 h 44 min |
| Misma demora de 45 min con 70/60 min de servicio y 12 min por maniobra | 4 | 205 min | 26 h 11 min |
| Cuatro citas seguidas concentradas a las 13:30 con ese servicio prolongado | 5 | 250 min | 26 h 56 min |
| Un solo vehículo admitido entre playa y puertas, tiempos base | 10 | 614 min | 33 h |

Las dos plazas absorben el día punta con citas y el solape con servicio
extendido. La combinación de demora y servicio prolongado rebasa la espera
y arrastra salidas a la jornada siguiente. En ese caso, retrasar la salida
de origen o reasignar citas antes de que llegue el camión. Si la previsión
agota una plaza por flujo o pierde el margen de fin de jornada, liberar la
siguiente cita cuando haya una posición confirmada. Comprobar el retorno a
la cadencia antes de reponer el calendario completo. La [ficha de
parcela](../specs/especificacion-parcela.md#operación-y-barrido-del-frente-oeste)
recoge las trayectorias y las condiciones geométricas de esta regla.

**Liberación y cuarentena.** Una entrega completa de 22 bastidores solicita
26,4 m² netos de 24 m² de `Q-REC-AL`; un lote pendiente que abarque dos
entregas de 22 requeriría 52,8 m². Escalonar las citas permite descargar
si el lote entrante cabe junto al saldo pendiente y se confirma
cuándo queda libre la zona. Ensayar como límite **6 bastidores pendientes
por familia de aluminio**, 7,2 m² netos cada una, con 9,6 m² brutos de margen
conjunto para separación, paso y acceso. Es una asignación de estudio.
Confirmar la disposición y la manutención en el recinto de 4 × 6 m antes de
usar esas plazas. En `Q-REC-FE` (24 m²), ensayar el mismo tope inicial de 6
bastidores con el embalaje de acero y su propio acceso.

Antes de autorizar el envío, Calidad comprueba la documentación y el saldo
segregado de **todos los bastidores del lote**. Si el lote pendiente supera
el saldo, se retiene en origen hasta que esté liberado o haya capacidad
verificada para retenerlo entero. Se puede dividir el viaje conservando la
trazabilidad si el lote completo sigue controlado y cada parte pendiente
cabe hasta la decisión de liberación. Si el resultado desfavorable se
detecta en puerta y el lote no cabe, bloquear su descarga y acordar retorno
o retención segregada fuera del muelle. En un supuesto extremo en el que
todos los viajes de culata deban dividirse en grupos de hasta 6, se pasa de
5 a al menos 18 viajes de culata al día. Superaría las 15 citas totales de
recepción del ensayo. Conservar las cinco citas requiere un acuerdo de
control en origen y mantener los controles de confirmación y la liberación
por Calidad según la [recepción de culata](diseno-fabricacion-estudio.md#recepción-liberación-y-retorno-de-los-bastidores-de-culata).

Con las operaciones actuales, culata requiere 17,9–18,7 h-persona de
`REC-AL` por viaje (255 s/pieza). A 1.296 piezas/día, culata y tapa suman
124,4 h-persona/día con 255 y 90,6 s/pieza, respectivamente. Siete puestos
equivalen a 168 h brutas en 24 h si se dotan los tres turnos. A fracción
manual 0,85 quedan 142,8 h, sin cargar tareas adicionales ni confirmar la
liberación a tiempo. Incluso siete puestos con toda su capacidad en
paralelo necesitarían 2 h 40 min para revisar 264 culatas. La ocupación del
muelle de 55 min depende de separar la descarga de ese control o de
completar tareas en origen con el procedimiento aprobado. Verificar antes
de adoptar la operación dónde se mantiene el material hasta liberar y que
el saldo conforme protege una jornada de producción.

**Vacíos de entrada.** Preparar por flujo los retornos compatibles fuera de
los carriles y del barrido, con hasta 22 unidades de una familia por
intercambio (26,4 m² netos a un nivel). Una recogida diaria omitida suma
hasta 108 vacíos de esa familia (129,6 m² netos adicionales). Si ya hay 22 en
preparación, el máximo de la contingencia asciende a 130 (156,0 m² netos
antes de pasillos). Los 201 huecos de vacíos de terminado de esa familia
pertenecen a otro circuito. Con 26 huecos de carga comprobados para vacíos y
5 visitas diarias se devuelven hasta 130 al día: frente a 108 nuevos, el
exceso de 108 tarda cinco jornadas en salir. Si se omite la recogida de las
tres familias, se acumulan hasta 324 unidades adicionales; la tolerancia
geométrica de `ALM-ENT` sobre el programa es de 29 posiciones
(1.280 − 1.251). Evitar el fallo por citas de recogida confirmadas o habilitar
reserva segregada y viajes de contingencia con su propia cita.

### Reserva espacial de CUL-01

El módulo de estudio es **`8×8 m = 64 m²`** (cuerpo/indexador `5×4 m`, bandas
`1,5 m` laterales y `2 m` delante/detrás, sin multiplicador ni marca). El
[encaje de los centros dedicados](#resolución-del-encaje-dedicado-de-45-centros-i-45-y-u-45)
aplica ese módulo al parque de referencia. Bancos, lavado, control, almacenes
y pasillos troncales se dimensionan aparte.

### Comparación de centros compartidos y dedicados en CUL-01 (antecedente preliminar `A = 0,85`)

La dedicación por amarre preserva referencias, evita cambios de útil entre
grupos y permite dimensionar el equipo de cada etapa. Con el reloj efectivo
del antecedente, se compararon 48 centros compartidos y 49 dedicados.
El escaso margen del amarre `CUL-A` motivó ensayar 50. La revisión
`a013163` conserva la tabla y las sensibilidades de reglaje. El
[contraste de 44 y 45 centros](#capacidad-de-cul-01-con-44-y-45-centros)
fija el parque sobre reloj nominal.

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
validación **VDI 3423 / DES** ([contraste de disponibilidad](criterio-modelado-evaluacion.md#contraste-monte-carlo-sobre-reloj-nominal-con-leyfallo-operativa))
adoptan **`45` centros dedicados (`8 + 19 + 18`)** al takt nominal de entradas
**`66,908104 s/entrada`** (`37,65 h/año` de holgura estática total en `CUL-01`,
frente al antecedente histórico de `48/50` centros con `A = 0,85` y reloj
efectivo `56,871888 s`). En `44` centros (`8+18+18`), `CUL-A` opera estable sin
bloqueo pero con holgura estrecha ante fallos; **`45` centros (`8 + 19 + 18`)**
absorbe paradas puntuales `S3` de `CUL-A` (`2.684,874 s`) con `+0,0 %` en
makespan (`wip_max = 2` piezas en DES y saldo al cierre `0` en `parada-cul-a.json`).

### Resolución del encaje dedicado de 45 centros (I-45 y U-45)

El encaje previo alojó 45 centros en módulos de 8 × 8 m, cuatro esperas
`ESP-CUL-*` y la base `BASE-MAN-CUL`, con **19.129,18 m² netos en PB**.
En U, el ciclo de traslados entre esperas requiere dos pares a
`1,5 m/s`. El circuito cerrado verificó 16 cunas, ocho por enlace,
con cuatro plazas por extremo y soporte local en máquina.

Geometría, distancias y sensibilidades en
`data/distribucion-planta/resultados/encaje-espacial-iu.json#/solucion_cul01_dedicado_45`.

### Reparto local de culata y contraste sin averías (44 y 45 centros en I-45 y U-45)

El [ensayo](../scripts/simular_reparto_local_culata.py) usa cuatro pares
locales y dos entre esperas, 26 personas directas y soporte local de dos
piezas por centro. Con 45 centros, las dos geometrías completan 7.000
salidas en el corte de medida sin bloqueo. Con 44, I queda dos piezas por
debajo y U cumple en ausencia de averías.

Consulta `data/distribucion-planta/resultados/reparto-local-culata.json`.
La [parada puntual](#parada-puntual-en-cul-a) comprueba el margen adicional
que justifica el centro 45.

#### Circuito de portapiezas de CUL-01

Cada enlace usa ocho cunas identificadas y conserva su propio saldo. El
ensayo local `U-45_45` parte por enlace de cuatro vacías en origen y cuatro
en `BASE-MAN-CUL`. Priorizar el retorno de una vacía desde el destino en la
misma misión que entrega una llena. Hacer un retorno independiente si el
origen se queda sin vacías o para desatascar y vaciar el circuito. Si el
origen no puede recibir el retorno, devolverlo a la base. En cada extremo
se mantienen tres posiciones para cunas llenas y una de intercambio.

En `9.000` piezas sin averías, el ensayo registra `2.248` retornos acoplados
y uno independiente por enlace, sin rebasar las posiciones de extremo.
El máximo de la base es de cuatro vacías por enlace, con una cota conjunta
de `9,60 m²` netos frente a `24 m²` brutos. Tras el vaciado se concilian las
ocho cunas de cada enlace. La comprobación documenta el circuito local.
Para cerrar su encaje físico faltan el acceso y la maniobra en la base y
el contraste conjunto con averías y tráfico. El piloto integrado contabiliza
el tiempo de retorno del medio. El [ensayo local](../scripts/simular_reparto_local_culata.py)
controla además la identidad y la ocupación de las cunas.

### Parada puntual en CUL-A

Se detiene un centro activo durante `2.684,874 s` tras 1.800 intervalos.
Con 45 centros, I y U cierran con saldo cero. Con 44 quedan tres piezas
pendientes en I y dos en U. Esta sensibilidad respalda el reparto
**`8 + 19 + 18`**.

El [productor](../scripts/contrastar_parada_cul_a.py) publica déficit,
recuperación, asignación de flota y saldo en
`data/distribucion-planta/resultados/parada-cul-a.json`.

### Capacidad de lavado, control y auditoría de culata

Según la [secuencia de lavado y liberación](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata)
(`303.461` entradas, `4.794 h` efectivas/unidad = `5.640 × 0,85`, reglaje c/20
piezas incluido; la fila `4 / 5` de `CUL-03` se conserva como condicionante
de disponibilidad `A = 0,85` frente al parque comercial de `4` lavadoras):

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
| Extracción Fe (`EXT-FE`) | CIG `PC-CIG-7` c/300 (`1.012` muestras/año, `1.200 s`/muestra, segregada; hipótesis de serie/lote único para las `3` unidades `OP-120`) | `337,3` | `7,04 %` | `202,4` | `1` |
| Metalografía y dureza | CIG `OP-70`/`OP-80` c/1.000 (`304` muestras/año, `3.600 s`/muestra) | `304,0` | `6,34 %` | `202,7` | `1` |
| **Total atención humana `SUP-03`** | Periódica (`2.433,0 h/año`) + `+15 %` blancos VDA 19.1, arranques y calibración | — | `58,36 %` (1 téc./turno) | **`2.797,9`** | **`1` téc./turno** |

El redondeo actualizado a `4` lavadoras `CUL-03` reduce la sensibilidad de extracción de aluminio de `506,9` a **`506,6 h/año`** (`253,75 h/año` de culata), manteniendo el CMM conjunto de aluminio en **`2.528,9 h/año`**. Todos los equipos quedan cubiertos con `1` unidad mínima en 3 turnos (y con `1` técnico dedicado en `SUP-03` por turno al `58,4 %` de ocupación).

#### Retención de auditorías

Asignar dentro de `Q-CUL`, `Q-TAP` y `Q-CIG-FIN` la retención de las piezas
pendientes de liberación al final de cada ruta. En relación con los
[códigos de las rutas](rutas-fabricacion.md#esperas-calidad-y-retornos-comunes),
`Q-CUL` cubre la retención y segregación final en `CUL-04`; `Q-TAP` agrupa el
cierre de `TAP-04` (`Q-TAP-3`) y la retención tras lavado de `TAP-03`
(`Q-TAP-2`), mientras `Q-TAP-1` corresponde a `Q-REC-AL` y `REJ-TAP` se segrega
junto a `TAP-02`; y `Q-CIG-FIN` corresponde a `Q3` (`PC-CIG-8`), mientras `Q1`
corresponde a `Q-REC-FE`, `PC-CIG-6`/`PC-CIG-7` a `Q-CIG-90`/`Q-CIG-120` y los
rechazos `REJ` sin recuperación se segregan en el punto de detección hacia
destino autorizado. Dentro de cada zona identificar las
posiciones por familia, lote y estado. Mantener separados los rechazos y
las piezas en investigación, con acceso a la muestra sin mover el producto
liberado. Las cuarentenas de recepción y las retenciones intermedias siguen
en sus puntos de detección.

El [piloto con lavado dedicado](criterio-modelado-evaluacion.md#averías-con-lavado-dedicado)
da picos de `13` muestras en cola en total y `9` ante CMM (`8` en `A996_base`). Para piezas
retenidas se compara el máximo por familia en nominal, paradas aisladas y
réplicas de avería. El cómputo de reserva supone un bastidor de estudio de
`12` piezas y `1,20 × 1,00 m`. La fila geométrica coloca el lado de `1,00 m`
en la longitud mayor, sin holguras ni superficie de maniobra.

| Zona | Recinto dibujado (m) | Pico retenido (pz) | Bastidores mínimos por piezas | Huella mínima (m²) | Huecos máximos en una fila |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Q-CUL` | 4 × 7,5 | 63 | 6 | 7,2 | 7 |
| `Q-TAP` | 4 × 5 | 72 | 6 | 7,2 | 5 |
| `Q-CIG-FIN` | 4 × 7,5 | 62 | 6 | 7,2 | 7 |

La huella de las piezas entra en la superficie bruta. Tras ampliar `Q-CIG-FIN`
de `4 × 4 m` a `4 × 7,5 m` (`30,0 m²`, ocupando la banda libre al sur de
`TRUNK-CIG-M` con `0,60 m` a `OP-140`, `1,00 m` a `OP-130` y `5,50 m` de
separación Al/Fe sobre `TRUNK-SEP-FE`, sin variar la envolvente de nave),
`Q-CIG-FIN` aloja hasta `7` bastidores en una fila (`84` piezas), cubriendo el
pico de `62` piezas (`6` bastidores) igual que `Q-CUL`. En `Q-TAP` (`4 × 5 m`),
el pico bajo colas acotadas y CRN alcanza `72` piezas (`6` bastidores en
`A996_base`; `67` en `A980_ZF`), superando la fila única de `5` huecos y
requiriendo doble fila o ajuste de soporte en fase de detalle. Para
cerrar el encaje hacen falta el soporte real, la distribución y la maniobra
con los lotes segregados. Tanto el cálculo de `SUP-03` (`1.012` muestras/año)
como el piloto DES agrupan en una serie única de `300` piezas tanto las `4`
lavadoras de `CUL-03` (mientras el [plan de estudio](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata)
muestrea por cámara) como las `3` unidades de `OP-120` del parque comercial; si
en calificación industrial se muestreara por unidad en `OP-120`, subiría a
`<= 1.014` muestras/año y exigiría segregar por máquina en `Q-CIG-120`. Esa
diferencia impide convertir los picos de retención en capacidad confirmada de
lotes por cámara.

Para contar huecos, sumar por separado los soportes parciales de cada lote
y estado. Reservar sitio para las muestras pendientes de ensayo y para su
retorno o disposición. Si el resto del lote afectado no cabe, Calidad
bloquea la liberación y se detiene el avance a ese punto antes de agotar la
reserva. Los huecos de producto terminado liberado no se asignan a esa
retención.

## Entradas de dimensionamiento para el cigüeñal

La [tabla de recursos del cigüeñal](rutas-fabricacion.md#tiempos-reproducibles-recursos-compartidos-y-sensibilidad)
reúne ocupación, atención manual, unidades y sensibilidad por puesto. El
[parque comercial](#parque-de-partida-para-el-inventario-comercial) incluye
29 puestos base de cigüeñal y reserva espacio para `OP-95` y `OP-20-RES`. Los registros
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
dedicadas en `encaje-espacial-iu.json#/solucion_cul01_dedicado_45/programa_espacial_variante_45`). El
[inventario comercial](inventario-equipos-comerciales.md) y `encaje-comercial.json`
implantan esta **línea base única (`116` puestos base + `OP-95` + reservas
interiores planificadas `OP-20-RES` y bandas `RES-*` hasta `422,53 m²` netos;
la diferencia neta de planta baja frente al programa `U-50` de `125` puestos,
`14.845,43 m²`, es `521,71 m²`; los `535,71 m²` medían esa diferencia cuando
el redibujo estaba en `14.309,72 m²`, antes de ampliar `Q-CIG-FIN`)**, junto con `Komatsu
GPM320` (`9,80 × 8,68 m`), almacenes **`5N/5N` con pasillo retráctil de `3,60 m`**
bajo `10,0–10,5 m` libres (`ALM-PT`: `3.956,04 m²`, `66,6 × 59,4 m`; `ALM-ENT`:
`1.204,16 m²`, `42,4 × 28,4 m`; ahorro neto de **`4.862,98 m²`** frente a
`3N/2N · 4,2 m`), **`4` plazas (`48` piezas) en `WIP-CIG-1`** y **`WIP-CIG-2B`
con enfriamiento forzado de `60 min` (`3.600 s`) y `3` cestas (`108` piezas)**
en `40 m²` ([criterio](criterio-modelado-evaluacion.md#dotación-y-reservas-que-pasan-a-comprobación-de-encaje)).

### Programa espacial previo a la compactación comercial

Con 116 puestos y almacenes `3N/2N` a 4,2 m, el programa previo sumaba
**19.009,18 m² netos en PB** y **20.449,18 m² construidos**. El desglose
está en `data/distribucion-planta/resultados/encaje-espacial-iu.json#/programa_espacial`.
Para el encaje de referencia, consulta
`data/distribucion-planta/resultados/encaje-comercial.json#/programa_comercial`.

### Contraste en igualdad de programa y superficie (`I` vs `U`)

El ensayo inicial mantuvo el mismo programa y huella de 29.250 m² en
ambos esquemas. Adosar los almacenes a los muelles y separar tráfico
peatonal y rodado son condiciones que pasan al redibujo comercial.
Los resultados de aquella revisión están en `79ace70` de Git. La
[decisión de configuración](#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)
recoge la comparación vigente.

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
`116` puestos base + `OP-95` + `OP-20-RES` y reservas interiores `422,53 m²` netos; diferencia neta `521,71 m²` frente al programa `U-50` de `14.845,43 m²`; los `535,71 m²` medían esa diferencia con el redibujo en `14.309,72 m²`; programa vigente `14.323,72 m²` netos PB / `15.763,72 m²` constr.)**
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
| **(d) Huella bruta y parcela exterior** | Menor huella de nave | Menor caja exterior de cribado | La playa común reduce la superficie de parcela que se debe buscar |

Se adopta **`U-45` comercial** como **configuración interior de referencia**
por el flujo en U y el frente logístico único al oeste. **`I-45` comercial**
queda como antecedente comparado. La
[ficha de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial)
fija la caja de cribado, sus sensibilidades y los techos urbanísticos exigidos.
Ni `PLATEA` ni `PLAZA` admiten los exteriores de ninguna de las dos.

Ambas configuraciones (`U-45-COM` e `I-45-COM`) han sido redibujadas y
contrastadas en igualdad de condiciones en `encaje-comercial.json` y
`contraste-manutencion-comercial-iu.json`. Con la retirada de `0,85` como
disponibilidad de máquina, las reservas interiores de flexibilidad permanecen
dentro de la envolvente (`OP-20-RES`, `RES-TAP-01`,
`RES-CUL-BRUTO`, `RES-CUL-A`, `RES-CUL-CIERRES`, `RES-OP-60`, `422,53 m²` netos).
La diferencia neta de planta baja frente al programa `U-50` de `125` puestos
(`14.845,43 m²`) es `521,71 m²`. Los `535,71 m²` medían esa diferencia cuando
el redibujo estaba en `14.309,72 m²`, antes de ampliar `Q-CIG-FIN`.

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

## Plazas de espera con lavado dedicado

En el [piloto integrado](criterio-modelado-evaluacion.md#averías-con-lavado-dedicado),
las `23` esperas de manutención que tienen límite respetan la capacidad en
nominal, paradas aisladas y réplicas aleatorias. `15` llegan al límite en
algún caso. La tabla muestra el pico de plazas reservadas, que incluye el
material que todavía viaja hacia el destino. Los máximos de cada fila
pueden ocurrir en momentos distintos.

| Espera | Pico/capacidad (pz) |
| --- | ---: |
| `WIP-CUL-1` | 8/24 |
| `WIP-TAP-1` | 24/24 |
| `WIP-CIG-1` | 48/48 |
| `WIP-CIG-2A` | 40/72 |
| `WIP-CIG-2B` | 108/108 |
| `WIP-CIG-3` | 8/24 |
| Cuatro extremos `ESP-CUL-*` | 12/12 por extremo |

La capacidad finita del modelo acota el material en esos puntos y puede
bloquear la entrega. Además de esas `23` plazas de manutención, el piloto acota
físicamente a **`12` piezas (`3` cunas de `4`)** con bloqueo propagado aguas
arriba las tres colas antes abiertas: entrada a `CUL-03` (`lavadora_culata`),
entrada a `TAP-02` (`banco_tapa`) y entrada agrupada a `OP-60/110`
(`centro_taladrado_OP60_110`), manteniendo abierta la salida de `OP-60/110` para
evitar bloqueo circular en el flujo reentrante. En nominal de `18.000` entradas
y en las réplicas de `A996_base` y `A980_ZF`, las tres respetan el tope
(`12/12`, `4/12` nominal y `12/12` en averías para `TAP-02`, y `12/12` en
`OP-60/110`) con vaciado completo y sin sustituir `RES-OP-60` ni invadir el
pasillo de `4,2 m`. Las [retenciones de auditoría](#retención-de-auditorías)
tienen reserva aparte.

## Decisiones y datos pendientes

| Pendiente | Qué debe resolver | Qué puede cambiar |
| --- | --- | --- |
| Encaje operativo de la línea base `U-45` comercial | Los ensayos acotan las [plazas de manutención](#plazas-de-espera-con-lavado-dedicado), el [circuito local de portapiezas](#circuito-de-portapiezas-de-cul-01) y el frente oeste. Quedan por contrastar las maniobras y la concurrencia de equipos y peatones en cruces interiores. En [`Q-TAP`](#retención-de-auditorías), los picos de `72` piezas en `A996_base` y `67` en `A980_ZF` requieren seis bastidores (huella de `7,2 m²` en un recinto de `20 m²`). Queda por detallar la doble fila o el soporte con maniobra y lotes segregados. Con cinco huecos en fila única se agotaría la retención y Calidad detendría el avance. La [dotación de mantenimiento de estudio](dimensionado-plantilla.md#cobertura-de-mantenimiento-por-turno) cubre `A996_base` y resulta insuficiente en `A980_ZF` cuando los fallos se concentran por especialidad. | Las reservas interiores (`OP-20-RES` y `RES-*`) son candidatas para comprobar el encaje antes de cambiar la envolvente |
| Central de fluidos, `SUP-03`, `CUL-03` e `ISO 16232:2018` | Selección de central; dotación CMM, lotes de auditoría abiertos y consulta íntegra de `ISO 16232:2018` (vista previa `<= 10 %` blanco y `VDA 19.1` ya contrastados); oferta OEM de `CUL-03` (`566,9 mm`) y marcas comerciales | Superficie/entorno de `SUP-03` y adjudicación de marcas; se conservan la separación Al/Fe, lavados y recepciones |
| Emplazamiento, altura de estanterías y PCI/RSCIEI | Selección definitiva de parcela para `U-45` comercial (caja orientativa `44.151,20 m²` base / `46.652,80 m²` sens.). Si el fondo de saco de `TRUNK-DIV-W` pasa a bolsa, recalcular esa caja antes de seguir citando `44.151,20 m²`. Comprobar contorno útil, techos sobre superficie computable y maniobras. `PLATEA` y `PLAZA` siguen sin exteriores completos. Holguras y losa `5N/5N` a `3,60 m` (`UNE-EN 15620/15512/15635`), capacidad residual retráctil a `7,2 m`, sectorización y acometidas `RD 164/2025` | Retícula de pilares y cubierta a `10,0–10,5 m`. El frente de `16 m` es sensibilidad de tres puertas. El antecedente `I-45` conserva su caja de `49.408,32 m²` / `52.792,32 m²` |
| Detalle arquitectónico de `SUP-08`, aparcamiento y nómina anual | La [validación de `SUP-08`](#validación-de-aforos-aparatos-y-relevo-de-sup-08) da 7 plazas de holgura frente al turno operativo. Quedan el detalle de oficinas y del retrete con lavabo en el extremo opuesto, `SI 3-4`, cabina `UNE-EN 81-70` y cocina (`P <= 20 kW`). Comprobar la [dotación urbanística de aparcamiento](../specs/especificacion-parcela.md#implantación-exterior) y cerrar la [nómina anual](dimensionado-plantilla.md#equivalencia-en-nómina) al elegir parcela y convenio | Distribución interior, dotación definitiva de aparcamiento y nómina |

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
