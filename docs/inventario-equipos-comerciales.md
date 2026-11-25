# Inventario comercial preliminar de equipos

El [parque de partida](distribucion-planta.md#parque-de-partida-para-el-inventario-comercial)
usa 50 centros dedicados de culata y seis de tapa con ATC. El inventario
cubre las posiciones del programa espacial, incluidas las que requieren
un útil, un sistema a medida o una oferta de fabricante. Las dimensiones
indicadas son ancho × fondo × alto salvo que se especifique otro orden.
El balance reproducible de tapa y los encajes ya publicados mantienen E0
como entrada de cálculo. Para presupuestar o redibujar desde este inventario,
usar la fila E1 de la comparación `comparativa_escenarios_TAP_01` y los
módulos previstos para seis centros.

## Preselección para dimensionar las estaciones críticas

**OP-20.** Presupuestar dos tornos en paralelo como alternativa de
dimensionamiento. Con 55,20 s de ocupación por pieza y 56,871888 s/entrada
de takt efectivo, la carga estática baja de 97,06 % a 48,53 % por torno
con reparto equilibrado. Con uno solo en servicio vuelve al 97,06 %,
con 1,672 s por entrada de margen estático. La alternativa permite seguir
produciendo durante la parada de un torno y su margen de recuperación
depende del reparto de piezas, las colas y la disponibilidad efectiva.
El ciclo y la recuperación quedan sujetos a verificar la carga asistida,
las tres posiciones de amarre, el control de salto y diámetro, los buffers
y la disponibilidad en el nuevo esquema. Ver [ruta de OP-20](rutas-fabricacion.md#fichas-de-operaciones-y-transferencias-op-10-a-op-140).

Como sensibilidad del número de tornos, se toma el
[contraste de continuidad](criterio-modelado-evaluacion.md#contraste-de-continuidad-de-las-tres-familias)
con traslado nulo, su perfil de atención y `TAP-01 E0`. Se conserva el
fallo de una unidad de `OP-20` durante 2.684,874 s desde la entrada 1.800
y se cambia únicamente el número de tornos. Con 9.000 entradas por familia,
el déficit transitorio máximo de cigüeñales respecto al nominal del mismo
parque pasa de 50 piezas con un torno a 3 con dos. Las cuatro corridas
cierran el balance de piezas. Esta sensibilidad permite presupuestar el
segundo torno y comprobar después el efecto de los recorridos, el
reparto y las esperas con el encaje comercial.

- **Haas ST-30L**, comparador de bancada larga. Recorrido Z de 1.587 mm y
  husillo de 22,4 kW. Publica volteo de 533 mm y diámetro máximo
  de corte de 381 mm con BOT o 349 mm con BMT65. El plano general
  da **5,389 × 2,500 × 2,289 m**
  en operación con iluminación superior (2,070 m de alto sin ella)
  y acota 2,968 m de fondo máximo de servicio y 2,845 m para extraer
  el transportador. Con las bandas de
  estudio de 1,5 m por lateral y 2,0 m delante y detrás, la caja inicial
  es de **8,389 × 6,500 m (54,53 m²) por torno**, antes de comprobar la
  extracción del transportador, el manipulador, la altura de retirada
  y el acceso a mantenimiento. Dos cajas suman 109,06 m² frente al
  módulo histórico de 48 m² para un torno. El plano sitúa las tomas de
  aire y electricidad. Queda por confirmar la potencia de acometida de
  la versión ofertada. [Ficha técnica](https://haascnc.com/reference-container/Technical-Details/Machines/Lathes/st-30l.html) · [Plano, pp. 1–3](https://haascnc.com/content/dam/haascnc/pdp_feed/mld/st-30l-ly-35l-ly_mld_2020-07.pdf) · [Guía de preinstalación](https://haascnc.com/pre-install-guide/st-30l).
- **CMZ TA Z1100**, alternativa de fabricante español. Recorrido Z de
  1.100 mm, diámetro máximo de torneado de 460 mm y robot pórtico
  opcional. El pórtico GL20II admite dos piezas de 10 kg cada una.
  La forja de 30,413 kg requiere otra solución de carga asistida.
  Para CMZ queda por obtener el plano en operación. El plano general
  de Haas permite el cribado de dimensiones. En ambos casos quedan
  la implantación con periféricos, la longitud útil con garras y
  luneta, las tres posiciones de amarre, el volteo
  libre de Ø160 mm sobre el eje principal más garras y útiles,
  y el ciclo completo con carga y descarga.
  [Serie TA](https://www.cmz.com/en/ta-series/) · [Pórtico GL20II](https://www.cmz.com/es/gantry-loader/).

**CUL-03.** Presupuestar cinco cámaras individuales. La ruta requiere
una envolvente funcional de 700 × 400 × 250 mm para la culata de 566,9 mm,
la cuna inclinada y el colector. Requiere comprobar el paso por puerta,
el giro de la carga, la limpieza y el secado con el útil instalado. Con
140 s automáticos, 60 s de maniobras y 30 s de preparación amortizada,
la carga estática de las cinco cámaras es del 80,88 %. A igualdad de
maniobras y preparación, se llega al 100 % a 194,36 s automáticos.
[Ruta y condiciones de CUL-03](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata) ·
[Capacidad en el programa de implantación](distribucion-planta.md#capacidad-de-lavado-control-y-auditoría-de-culata).

- **MecWash Maxi 600**, comparador publicado en catálogo. Cámara
  nominal de 600 × 600 × (800–1.000) mm y cuerpo de
  **3,830 × 2,015 × 2,400 m**. Documenta lavado y aclarado por
  inundación/aspersión, chorros dirigidos con útil y secado por aire y vacío.
  Las bandas de estudio dan **6,830 × 6,015 m (41,08 m²)** antes de
  situar mesa de carga, colector, tratamiento de agua, extracción y
  mantenimiento. Confirmar disponibilidad y carga útil. [Catálogo, pp. 4 y 6](https://www.mecwash.com/downloads/mecwash-brochure.pdf).
- **MecWash MWX600**, candidata de la gama publicada en la web.
  La ficha declara cámara de 600 mm de ancho, 600 mm de alto y
  800–2.000 mm de largo, carga máxima de 200 kg y cuerpo de
  **4,254 × 2,780 × 2,500 m**. Publica giro u oscilación de cesta
  entre 3 y 10 rpm. Con las mismas bandas
  se dibuja una caja de **7,254 × 6,780 m (49,18 m²)** antes de
  periféricos. Para ambos modelos faltan plano de instalación, abertura
  útil, ciclo con la receta de proyecto y acometidas cuantificadas.
  La noticia de lanzamiento anuncia una abertura de 600 × 660 mm
  y da dos cotas de cámara para 1.000 mm de largo (600 × 660 mm
  en el texto y 600 × 600 mm en el pie de foto). Se necesita el
  plano de la configuración para confirmar la cámara útil. En el
  cribado nominal de la abertura se orienta el eje de 700 mm en el
  sentido de entrada y se presenta una sección de 400 × 250 mm
  frente al hueco. Quedan por verificar el paso y el barrido durante
  el giro con la cuna y el colector de las ocho guías, y que el útil
  permita el escurrido a 15°. [Gama MWX](https://www.mecwash.com/industrial-parts-washers/mwx/) ·
  [Abertura anunciada](https://www.mecwash.com/news/company-news/mecwash-unveils-the-mwx600-the-next-generation-in-aqueous-component-cleaning).
- **TEIJO** cita la descarbonización de culatas y bloques antes de
  reacondicionarlos y describe el lavado acuoso con recirculación
  filtrada. Queda por identificar una configuración con dimensiones
  útiles, colector, secado y tiempos compatibles. [Catálogo TEIJO 2025](https://teijo.no/uploads/btrlZiHZ/TEIJO_kuvasto_WEB_ver1-2025.pdf).

## Equipos de producción y auxiliares

Las cantidades corresponden al parque de partida, con dos tornos en el
caso de dimensionamiento de `OP-20`. Este caso suma 125 puestos base y una
reserva `OP-95`. Las cantidades de accesorios, estanterías y carretillas
dependen del encaje y de los recorridos.

| Puesto | Uds. | Datos disponibles | Dato que gobierna la implantación o el proceso |
| --- | ---: | --- | --- |
| `REC-AL`, `CUL-02/04`, `TAP-02/04`, `OP-10/140` | 7 / 6 / 12 / 4 / 3 / 3 / 2 | Bancos con dotación según ruta. | Modelo de ayuda mecánica, masas con útiles, extracción, alcances y gálibo de carga. |
| `CUL-01` | 50 | Haas VF-4SS como comparador del centro vertical, recorridos 1.270 × 508 × 635 mm, husillo 12.000 rpm y cambiador 30+1. [Catálogo, p. 2](https://pub-aem.haascnc.com/content/dam/haascnc/assets/seriesflyers/20.01_vfss_4-pager.pdf). | Plano con indexador, útiles, extracción y mantenimiento por amarre. |
| `CUL-03` | 5 | MecWash Maxi 600 / MWX600. | Confirmar cámara y ciclo con cuna, instalaciones y acceso. |
| `TAP-01` | 6 | Escenario 1, con cuatro conjuntos preajustados en ATC. | Centro compatible con barras, cuna de 8°, amarre estabilizado y cuatro cambios de 12 s. |
| `TAP-03` | 1 | Lavado acuoso por cestas de cuatro. | Equipo y cuna con receta de 210 s por cesta, consumos y medidas de instalación. |
| `OP-20` | 2 | Haas ST-30L / CMZ TA Z1100. | Verificación de ciclo y manipulación con tres posiciones de amarre. |
| `OP-30–50` | 4 | Komatsu GPM240, comparador de fresado interior de cigüeñal, 6,400 × 4,000 × 2,550 m. Su volteo de 240 mm queda por debajo de los 248 mm libres de la preforma sobre el eje excéntrico, antes de añadir garras. [Ficha oficial](https://www.komatsu.com/en-us/products/equipment/machine-tools/crankshaft-processing-machines/gpm240). | Equipo que ejecute la secuencia turn-mill con amarre continuo y gálibo con garras. |
| `OP-60/110` | 4 compartidas | Mollart DrillSprint, 3,000 × 1,500 m para 750 mm de profundidad de taladro, motor de husillo de 7,5 kW y rango Ø2–22 mm con un husillo. La opción de giro admite Ø70 mm con plato o Ø72 mm con cono, frente a los Ø160 mm de envolvente de la preforma. [Especificación, p. 4](https://www.graffmachinetools.com/upload_area/78-baitygundrill/misc/mollart.pdf). | Cuna específica para fijar la pieza, acceso a galerías, caudal de taladrina y equipo de alta presión. |
| `OP-70` | 2 | Inducción con enfriador, tanque de polímero y extracción. [Gama industrial EMA Indutec](https://www.ema-indutec.com/the-company/download/). | Generador, útiles, potencia absorbida, circuito de temple y envolvente de mantenimiento. |
| `OP-80` | 3 | Horno de revenido de 150–180 °C, cesta de 36 piezas (~1.095 kg netos). Nabertherm TR 1050 admite 250 kg y queda excluido. [Serie Nabertherm](https://nabertherm.com/en/products/industrie/thermprozesstechnik/prozesse-unter-luft/heating-cabinets-chamber-ovens/ovens). | Horno y cesta a medida con carga bruta, centro de gravedad, separadores, izado, uniformidad térmica y ciclo de 5.040 s. |
| `OP-90` | 4 | Plataforma JUNKER JUCRANK para rectificado de cigüeñales, comparador de familia. [Catálogo](https://www.junker-group.com/fileadmin/user_upload/Prospekte/JUNKER_JUCRANK_en.pdf). | Configuración de pieza, filtrado CBN de aceite segregado, extracción de neblina y cambio de muelas. |
| `OP-95` | 1 condicional | Reserva de superacabado. | Máquina y ciclo si se activa por `PC-CIG-6`. |
| `OP-100` | 2 | Acabado sobre apoyos rectificados. | Modelo, cuna no abrasiva y planos con accesos. |
| `OP-120` | 3 | Lavado dirigido a alta presión de galerías y secado. LPW ofrece soluciones adaptadas. [Catálogo LPW](https://www.lpw-reinigungssysteme.de/data/uploads/downloads/LPW-More-than-Cleaning.en.pdf). | Equipo que acredite ≤1,5 mg en galerías, ciclo y consumos por receta. |
| `OP-130` | 2 | CEMB ZBK200-TA, comparador de equilibrado automático. El catálogo de familia desglosa el modelo ZBK200/G/TT. [Gama CEMB](https://www.cemb.com/en/industry/balancing-machines-for-special-purpose/crankshafts/) · [Catálogo](https://www.kmc.se/wp-content/uploads/2025/05/CEMB_Crankshafts.pdf). | Capacidad y repetibilidad con la pieza real, corrección radial, ciclo, aspiración seca y acometidas del modelo ofertado. |
| `SUP-03` | Por dimensionar | ZEISS CONTURA, familia de CMM con seis tamaños y opciones táctil y óptica. [Ficha](https://qualityforum.zeiss.com/migration/images/4521_1758ceda87d840003bcdc02d5524183a.pdf). | Volumen de medida con útiles, control ambiental, rugosimetría y cabinas de extracción de limpieza dedicadas para Al y Fe, además de filtración, secado, balanza y análisis de partículas. |
| `SUP-05-06` | Por dimensionar | KNOLL, comparador de sistemas centrales de retorno y filtración. [Catálogo](https://www.knoll-mb.de/fileadmin/Home/Zentralsysteme/KNOLL-Data-sheet-Central-systems-Overall-brochure-EN.pdf). | Red segregada Al/Fe, filtración dedicada de aceite CBN, depósitos, caudales de punta y transporte de viruta y lodos. |

## Estanterías y manutención

- **`ALM-PT 4N–5N` y `ALM-ENT 3N`.** La estantería selectiva
  Mecalux permite acceder individualmente a cada palé. El proyecto
  requiere plano de bastidores, luces, carga por nivel y por puntal,
  losa, protecciones, inspección y coordinación con PCI. Se conserva
  el pasillo de 4,2 m en el cribado hasta comprobar el ancho de
  trabajo con el bastidor real. [Paletización convencional](https://www.mecalux.com/warehouse-racking-and-shelving/pallet-racking) ·
  [Alturas y holguras de estudio](../specs/especificacion-parcela.md#altura-libre-y-ampliación).
- **Retráctil Jungheinrich ETV MC 320 / ETV 216.** Comparadores con
  opciones de elevación de horquillas superiores a 7,5 m. Confirmar
  oferta para España y capacidad residual al nivel superior, con el
  peso, centro de gravedad y orientación del bastidor de 1,20 × 1,00 m.
  En 5N, el apoyo está a 7,20 m antes del sobrelevantamiento. Para
  validar el pasillo se necesita el `Ast` de la combinación real y
  para el gálibo, la mayor cota del mástil extendido o de la carga elevada.
  [ETV MC 320](https://www.jungheinrich.com.au/products/new-forklifts/reach-trucks/etv-mc-320-1686358) ·
  [ETM/ETV 214/216](https://media-live2.prod.scw.jungheinrichcloud.com/resource/blob/1074650/7b72ea47758b84d517dbc1aec7b40981/etm-v-2-specsheet-en-2021-12-pdf-data.pdf).
- **Transpaleta Yale MP20XUX.** Para transporte a nivel de suelo,
  carga nominal de 2.000 kg a 600 mm, elevación de 202 mm,
  1,710–1,830 m de largo y 0,775 m de ancho. `Ast` de 1,910–2,030 m
  con palé transversal de 1.000 × 1.200 mm, según horquillas.
  Batería de 24 V y 210 Ah. Comprobar autonomía, potencia de carga,
  pendiente cargada de hasta 8 %, quiebros con 28 mm de distancia
  al suelo y compatibilidad de horquillas con el bastidor.
  [Ficha EMEA, p. 2](https://www.yale.com/globalassets/coms/yale/emea/documents/pallet-trucks/mp20xux/mp20xux-series-spec-sheet-rev01-en.pdf).

## Acometidas y corrientes residuales

Los valores de potencia de husillo son parciales. El dimensionado eléctrico
requiere potencia conectada por versión, periféricos, cargadores y
simultaneidad de los modos de producción, lavado y tratamientos térmicos.
Para el agua de proceso se necesitan volúmenes de cubas, frecuencia de
renovación, reposición por arrastre y evaporación, y requisitos de calidad.
El efluente se calcula con las purgas y vaciados y su composición tras el
pretratamiento. La frecuencia de renovación y las pérdidas determinan el caudal
de acometida. Quedan pendientes los cuatro totales en
`data/emplazamiento/produccion-preliminar.json`.

Como balance parcial de sólidos, la remoción de material de las tres rutas
suma **1.328,95 t/año** con la hipótesis de producción registrada.
Incluye 441,02 t/año de aluminio de culata (proxy), 61,15 t/año de aluminio
de tapa y 826,78 t/año de acero bruto removido antes de separar la fracción
CBN. Faltan las taras, la humedad y los fluidos retenidos, los reactivos
agotados, los consumibles y otras corrientes para obtener toneladas de
residuos a retirar. [Balance de flujos de residuos](distribucion-planta.md#intralogística-unidades-de-transferencia-y-matriz-od-manhattan).

Los originales accesibles se registran con sus URL y revisiones en
`data/fuentes/catalogo.json` mediante el
[gestor de fuentes externas](gestion-fuentes.md). Las fichas PDF de las
retráctiles enlazadas arriba quedaron pendientes de descarga por HTTP 403.
