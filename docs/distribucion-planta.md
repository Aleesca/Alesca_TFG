# Propuesta de organización espacial de la planta

> **Estado vigente:** **`U-45` comercial** (`193,0 × 125,2 m`, `24.163,60 m²`
> PB / `25.603,60 m²` construidos con `SUP-08`, `116` puestos base + `OP-95` +
> `OP-20-RES` + bandas `RES-*`, `5N/5N · 3,60 m` bajo `10,0–10,5 m` libres y
> `encaje-comercial.json`,
> [encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html)
> y `contraste-manutencion-comercial-iu.json`) es la
> **[configuración interior de referencia](#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)**
> por el flujo en U y el frente logístico único al oeste. **`I-45` comercial**
> (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²` constr.) queda como
> antecedente comparado; el escenario paramétrico previo (`3N/2N`, `29.250,00 m²`
> PB en `encaje-espacial-iu.json` y [esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html))
> se conserva únicamente como antecedente reproducible.

La dotación operativa se consulta en el [dimensionado AGV/AMR](intralogistica-automatizada.md).
Las comparaciones de layouts y el piloto integrado conservan las flotas
tripuladas con las que se ejecutaron.

Organiza el mecanizado, tratamiento térmico local, lavado y control de culatas,
tapas y cigüeñales (`300.000` piezas buenas/año por familia, `recuento-puestos.json`
y `ruta-tiempos-ciguenal.json`), sus almacenes y servicios. Como planta externa
especializada, expide desde `ALM-PT` vía `SUP-01-07-OP-OUT` hacia la fábrica
del cliente (sin montaje, ensayo de motor, gimnasio, CMM cerrada ni proyecto
PCI/RSCIEI; plantilla en [dimensionado de plantilla](dimensionado-plantilla.md);
parcela en [definición del emplazamiento](definicion-emplazamiento.md#estado-de-la-decisión);
precedencias y retenciones en [rutas](rutas-fabricacion.md)).

## Envolvente de la nave vigente (`U-45-COM`)

`U-45-COM` cierra la envolvente en **`193,0 × 125,2 m`** (`24.163,60 m²` PB /
`25.603,60 m²` construidos), frente a `I-45-COM` (`204,6 × 116,2 m`) en
`encaje-comercial.json`; comparadores en
`data/distribucion-planta/fuentes/envolvente-nave-fuentes.json`.

## Criterio de organización

**Distribución por familias de producto** (culata, tapa y cigüeñal) con
segregación estricta aluminio/acero, manteniendo abiertos proveedores e
implantación detallada. Precedentes de principio (no muestra estadística):
[JLR (2014)](https://media.jaguarlandrover.com/news/2014/10/jaguar-land-rover-opens-its-state-art-engine-manufacturing-centre)
(líneas separadas culata/cigüeñal),
[GROB Mannheim (2017)](https://www.grobgroup.com/en/news-media/detail/article/inauguration-of-the-new-grob-cylinder-head-machining-line-for-hgv-engine-platforms/)
(módulos/especiales en familia) y
[FFG/MAG (2020)](https://ffg-ea.com/en/companies/press/releases/digital-factory/)
(mecanizado, lavado y medición integrados).

## Layout general propuesto

Flujo legible de entrada a salida con las tres familias en paralelo (esquema
funcional no a escala):

| Área | Ubicación relativa propuesta | Relación que interesa conservar |
| --- | --- | --- |
| Recepción de materiales | Extremo de entrada, junto al acceso de mercancías | Conectar descarga, comprobación y preformas sin cruzar producto terminado |
| Preformas y suministros | Entre recepción y entradas de las tres familias | Posiciones por familia y estado; abastecimiento sencillo |
| Retornables | Próximos a recepción y devolución al transporte | Inspección y acondicionamiento propios; separar vacíos de disponibles |
| Producción de culatas | Bloque longitudinal propio (aluminio) | Secuencia coherente y acceso a herramientas, mantenimiento y control |
| Producción de tapas de culata | Bloque propio (aluminio) paralelo a culata | Recepción común y puestos propios hasta control final |
| Producción de cigüeñales | Bloque longitudinal propio (acero +QT), separado del aluminio | Flujo `OP-20..OP-140`, cunas no abrasivas y segregación ferrosa/CBN |
| Lavado y control de liberación | En cada ruta, próximos a salida cuando sean finales | Proteger pieza limpia antes de almacenar; no duplicar controles integrados |
| Metrología y calidad | Próximas a las tres familias, en recinto protegido | Reducir traslado de muestras; aislar de vibración, suciedad y calor |
| No conformes y cuarentena | Posiciones controladas junto al punto de detección | Separar estados; impedir consumo o expedición sin decisión |
| Producto terminado | Tras liberación y junto a expedición | Distinguir almacenamiento de preparación y carga |
| Expedición | Extremo de salida conectado al acceso logístico | Evitar retorno de terminado por el mecanizado |
| Herramientas, útiles y repuestos | Posición accesible desde las tres familias | Apoyar producción sin invadir recorridos de material |
| Mantenimiento | Próximo a las tres familias y acceso de servicio | Facilitar intervención y retirada de equipos |
| Fluidos, virutas y residuos | Borde de servicio próximo a generadores | Retirada independiente de limpio y personas; corrientes segregadas |
| Salas técnicas | Perímetro de servicio | Acceso de conservación sin cruzar oficinas o comedor |
| Recepción de visitas | Frente público desde acceso peatonal | Visitas a administración sin entrar en producción |
| Oficinas, despachos y reuniones | Junto a recepción de visitas | Conectar oficina técnica con calidad y taller por acceso controlado |
| Vestuarios y aseos de personal | Transición acceso trabajadores–producción | Cambio de ropa, aseos PMR y aseos de visitas separados |
| Comedor y descanso | Frente de personas, aislado del taller | Acceso peatonal sin cruzar descarga o residuos |
| Primeros auxilios | Junto a acceso de personal, localizable | Atención y acceso exterior |
| Conexión futura a montaje y ensayo | Lado de salida de producto liberado | Conservar interfaz logística sin desarrollar esas actividades |

Las filas de personas no sustituyen `SUP-08`; almacenes adosados a muelles
sin troncal interpuesto ([fachada de muelles](#fachada-de-muelles-resuelta-sin-troncal-interpuesto-u-45-com-frente-a-i-45-com);
apoyos en [apoyos compartidos](#apoyos-compartidos-y-efectos-de-las-rutas));
separación peatón–vehículo apoyada preventivamente en
[HSE](https://www.hse.gov.uk/workplacetransport/) sin rango normativo español.

## Núcleos de aseos de taller

`U-45` refuerza la planta baja de `SUP-08` con dos núcleos de `6,0 × 4,0 m`. No
son vestuarios ni reparten `SUP-08`.

| Núcleo | Ubicación | Puerta | Cabinas | Superficie requerida / disponible |
| --- | --- | --- | --- | ---: |
| `ASEO-T2` | Junto a expedición (`x = 60,6–66,6`, `y = 67,4–71,4`) | A `TRUNK-DIV-W` | `2` y `1` accesible | `24 / 24 m²` |
| `ASEO-T3` | Extremo noreste (`x = 185,5–191,5`, `y = 115,2–119,2`) | A `PED-E` | `1` y `1` accesible | `20 / 24 m²` |

Cada cabina tiene lavabo y cierre propio, con uso separado, para que una cabina
ocupada o en limpieza no bloquee el núcleo. Las puertas son correderas y no
invaden el pasillo. Se prevé extracción mecánica a cubierta. Faltan el trazado de
saneamiento, su pendiente o bombeo y el caudal de ventilación.

Las rutas se calculan a `1,2 m/s` por troncales y por los corredores
`PED-PROD-W`, `PED-SUP-N` y `PED-E`, unidos en `CR-U-COM-05..08`, usando un ramal
de máquinas solo para salir del puesto contiguo. No incluyen el recorrido
interior de los aseos
(`buscar_contexto.py --leer data/distribucion-planta/resultados/encaje-comercial.json --pointer /aseos_taller`).
Requieren una franja peatonal señalizada en los troncales. `OP-60/110`, `OP-70` y
`OP-80` siguen `TRUNK-CIG-M` hasta `PED-E` y pasan ante la embocadura de
`BR-CIG-E2`, que necesita paso señalizado.

No se ha calculado cuántas personas usan cada núcleo a la vez: `ASEO-T3` también
es el más próximo para `OP-30/50`, `OP-90`, `CUL-02` y `CUL-03`.

| Origen | Recta a `SUP-08` (m) | Solo `SUP-08`, ida (m / s) | Con los núcleos, ida (m / s) | Ida y vuelta (s) | Destino |
| --- | ---: | ---: | ---: | ---: | --- |
| `OP-10` | `112,65` | `190,30 / 159` | `58,00 / 48` | `97` | `ASEO-T2` |
| `OP-140` | `110,80` | `162,10 / 135` | `39,80 / 33` | `66` | `ASEO-T2` |
| `REC-AL-1` | `97,83` | `146,50 / 122` | `14,20 / 12` | `24` | `ASEO-T2` |
| `TAP-04` (peor de tapa) | `55,24` | `107,40 / 90` | `95,10 / 79` | `158` | `ASEO-T2` |
| `OP-60/110` | `66,88` | `183,00 / 153` | `86,70 / 72` | `145` | `ASEO-T3` |
| `OP-70` | `65,50` | `160,30 / 134` | `64,00 / 53` | `107` | `ASEO-T3` |
| `OP-80` | `65,50` | `135,90 / 113` | `39,60 / 33` | `66` | `ASEO-T3` |
| `SUP-04` | `79,20` | `173,70 / 145` | `49,00 / 41` | `82` | `ASEO-T3` |
| `OP-30/50` (ida máxima) | `72,77` | `211,80 / 177` | `100,80 / 84` | `168` | `ASEO-T3` |

Como criterio de proyecto, sin valor legal, se pide una ida de `90 s` como
máximo. **La cumplen todos los puestos**, con un máximo de `84 s`.

`ASEO-T2` se elige entre tres huecos por la ida máxima desde `OP-10`, `OP-140`,
recepción y tapa: junto a expedición `95,1 m`, junto a tapa `102,9 m` y esquina
noroeste `112,9 m`. `ASEO-T3` se elige por los cuatro puestos que quedaban fuera
del criterio, `OP-60/110`, `OP-70`, `OP-80` y `SUP-04`: junto a `TRUNK-N` su ida
máxima es `86,7 m`, contra la fachada norte `92,7 m` y en el hueco de `4 m` entre
`SUP-05-06` y `SUP-04` `131,9 m`, que no cumple.

## Criterio de autor del bloque social y de la fachada de muelles

El autor fija el bloque de personas/oficinas en tres plantas y exige `ALM-ENT`
y `ALM-PT` en la fachada de sus muelles sin troncal interpuesto, ambos
incorporados a `encaje-comercial.json`.

### Programa e implantación de tres plantas en `SUP-08` (`2.400,00 m²` construidos)

Envolvente para **108 personas de taller/turno**, **42 puestos diurnos** y
**15–20 visitas/externos**, en la esquina Sur-Este (`y = 0`) con **`960,00 m²`
PB + `720,00 m²` `P2` + `720,00 m²` `P3` = `2.400,00 m²` construidos** como
**sector de incendios independiente** (`> 250 m²`, `RD 164/2025` art. 4, `CTE DB-SI`):

- **`PB` (`960,00 m²`):** cuerpo `36,0 × 20,0 m` (`720,00 m²`, `PED-PROD-W`) con
  vestuarios (`230,00 m²`), duchas (`80,00 m²`), aseos (`80,00 m²`, `RD
  486/1997` + FAQ INSST + `CTE DB-SUA 9` giro `Ø 1,50 m`, paso `>= 1,20 m`),
  recepción (`60,00 m²`), núcleo vertical (`2` escaleras + ascensor `UNE-EN
  81-70`, `50,00 m²`), **botiquín `20,00 m²`** con acceso camilla y
  distribuidor (`200,00 m²`); al Sur sobresalen **comedor** (`SUP-08-COM`,
  `180,00 m²`, `84` plazas / `168` en 2 turnos) y **cocina/office** (`SUP-08-OFF`,
  `60,00 m²`, catering `y = 0`, `P <= 20 kW`, `CTE DB-SI 1` Tabla 2.1).
- **`P2` y `P3` (`720,00 m²` cada una):** sin invadir comedor/office ni cruzar
  vestuarios. `P2` (`22` puestos: ingeniería `260,00 m²`, RRHH, reuniones,
  archivo, PMR, IT) y `P3` (`19` puestos: dirección, senior, economía, **ADE /
  Administración** `"ADI" = 4`, finanzas, apoyo, archivo, PMR, reprografía; `42`
  totales con PB). Desglose en `encaje-espacial-iu.json#/programa_espacial/apoyos`.

La producción lejana tiene además dos
[núcleos de aseos](#núcleos-de-aseos-de-taller).

#### Validación de aforos, aparatos y relevo de `SUP-08`

La [validación de `SUP-08`](../scripts/distribucion_planta/validar_sup08.py)
(`buscar_contexto.py --leer data/distribucion-planta/resultados/validacion-sup08.json --pointer /comprobaciones`,
`--pointer /conciliacion_relevo` y `--pointer /aforos_y_recintos_pb`) deriva el
dictamen de la dotación [`cov4`](dimensionado-plantilla.md#refuerzo-adoptado-para-el-plazo-cov4)
(`90` personas/turno: `80` directos con `4+3` y `10` indirectos), su nómina y las rutas del
encaje. Es una comprobación de la dotación inicial y de los
[núcleos de taller](#núcleos-de-aseos-de-taller). El indicador de duchas de
`validar_sup08.py` aplica una ratio de aparatos por grupo. Para comprobar
tiempos y colas y evaluar la nueva plantilla se utiliza el
[contraste de P07](#encaje-de-la-plantilla-ampliada).

##### Relevo escalonado

Organización de estudio para no juntar los dos turnos completos:

- **Entrega presencial de `10 min`** en `7` puestos por turno: `2` de lavado
  continuo `CUL-03`, `1` de tratamiento térmico `OP-70/80`, laboratorio,
  verificador, coordinador y mantenedor eléctrico/CNC.
- **Resto de puestos:** parte de turno escrito en el puesto, incidencias
  trasladadas por el coordinador y entrante en su puesto a la hora del relevo.
- **Cuatro grupos** de igual tamaño con relevo a `−30`, `−10`, `+10` y `+30 min`
  de la hora de referencia. Cada persona mantiene turno de `8 h`. La asignación
  de funciones a grupos queda para el cuadrante.
- **Entrada:** `5 min` desde el aparcamiento, `10` de vestuario y `4` de marcha.
  **Salida:** `4` de marcha, `5` de vestuario, `8` de ducha, `7` de vestuario y
  `5` hasta el aparcamiento. La ruta más larga desde `SUP-08` son `185 s`.
  Cambio de ropa y marcha se suponen fuera del tiempo efectivo.

| Punta simultánea (personas) | Diseño `108` | `108` sin escalonar, todos con entrega |
| --- | ---: | ---: |
| Vestuario | `53` | `108` |
| Ducha | `27` | `108` |
| Puesto o marcha | `135` | `216` |
| Edificio, sin el trayecto al aparcamiento | `164` | `216` |
| Recinto, con ese trayecto | `189` | `216` |
| Paso por tornos en un minuto y sentido (capacidad `60`) | `27` | `108` |

Las puntas con `90` personas, menores que las de diseño, están en
`/conciliacion_relevo/cov4/punta_simultanea`.

Como precedentes, el [convenio de la FNMT de 2010](https://www.boe.es/boe/dias/2010/02/02/pdfs/BOE-A-2010-1643.pdf#page=10)
prevé entrega en el puesto con un solape de `15 min`, y el
[convenio de Repsol Lubricantes y Especialidades de 2023](https://www.boe.es/buscar/doc.php?id=BOE-A-2023-12191)
compensa aparte el tiempo de relevo. Ninguno fija el régimen de esta planta.

El modelo supone cobertura continua. La asignación efectiva de grupos y
competencias se debe conciliar con el cuadrante. Para el
[aparcamiento](../specs/especificacion-parcela.md#implantación-exterior) se
contrasta también la coincidencia completa.

**Pausa y horas.** El mínimo para jornada continuada de más de seis horas son
`15 min` ([Convenio del Metal de Cuenca, art. 26](https://www.asprometal.es/convenios_colectivos/16/582-ConvenioCuenca2025-2028.pdf#page=7);
[ET art. 34.4](https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430#a34)). El
[dimensionado de relevistas](dimensionado-plantilla.md#relevistas-de-pausa)
reserva `40 min` (`10+20+10`) de descanso dentro de la presencia de `8 h`, con entrega
previa y marcha por separado. Su cómputo efectivo se supone pactado.
Las ocho oleadas del ensayo inicial ya no reducen los puestos disponibles.

El solape íntegro de `80` puestos × `10 min` × `705` turnos serían
`9.400,0 h/año`, por encima del exceso contratado en directos.
El selectivo requiere `352,5 h` directas y `470 h` indirectas, frente a excesos
de `5.036` y `11.012 h`, ya verificadas en el
[cuadrante por rol](dimensionado-plantilla.md#cuadrante-anual-por-rol) y
recogidas en [costes](costes-fabricacion.md#subactividad-operativa-eje-operativo--proceso)
(`352,5 h` y `5.655,24 €/año` en nómina directa). El piloto DES sigue simulando
el solape de `10 min` en todos los puestos.

##### Dotación sanitaria, vestuarios y taquillas

El [RD 486/1997, anexo V-A.2, apartados 6 a 10](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8669#anv)
exige retretes con lavabo próximos a los puestos, acceso fácil, suficiencia según
el uso simultáneo y separación por sexos o utilización separada. No fija una
distancia máxima ni un número de inodoros.

La dotación fija toma por sexo el máximo de los repartos `70H/30M` y `50H/50M`,
según los ratios del
[INSST](https://www.insst.es/materias/riesgos/seguridad-en-el-trabajo/lugares-trabajo/faq)
(lavabos por diez como supuesto) y la proporción accesible del
[DB-SUA 9, §1.2.6](https://www.codigotecnico.org/pdf/Documentos/SUA/DccSUA.pdf#page=57).
Se adopta la de diseño, con `108` personas. La planta baja de `SUP-08` la cubre
sin contar los núcleos de taller, que se añaden por proximidad.

| Recinto de `PB` | `108` de diseño (adoptada) | Superficie disponible |
| --- | --- | ---: |
| Aseos de taller | `10` inodoros (`4` H, `4` M, `2` accesibles), `4` urinarios, `14` lavabos; `70,8 m²` | `80 m²`, `76,8` con la cabina de visitas |
| Duchas | `16` (`8` H, `6` M, `2` accesibles); `72,0 m²` | `80 m²` |
| Vestuarios | `38` plazas H y `27` M simultáneas; `130 m²` | `230 m²` |

Lo que pide la dotación de `90` está en `/aforos_y_recintos_pb/dotacion_fija_cov4`
y `/aforos_y_recintos_pb/vestuarios/cov4`.

Como alternativa a la separación fija, bastan cabinas completas de uso separado y
lavabos comunes: `8` cabinas (`1` accesible, `53,0 m²`) para `89` personas y `11`
(`2` accesibles, `65,5 m²`) para `108`. Falta confirmar que los ratios se apliquen
así.

Sin escalonar, los vestuarios pedirían `260 m²` y no cabrían. Las `16` duchas
obligan a esperar incluso en la punta escalonada de diseño si todas las
personas que llegan se duchan.

**Inodoros del edificio y accesibilidad.** El DB-SUA 9 exige un aseo accesible
por cada `10` inodoros instalados o fracción, contados sin distinguir sexos.
Oficinas y visitas no tenían aparatos definidos. Se supone una cabina accesible
para visitas en `PB` y, por planta de oficinas, los ratios anteriores más una
accesible, con las `20` visitas en `P2`.

| Recinto | Uso | Inodoros | Accesibles |
| --- | --- | ---: | ---: |
| `SUP-08` `PB`, vestuarios | Taller | `10` | `2` |
| `ASEO-T2` | Taller | `3` | `1` |
| `ASEO-T3` | Taller | `2` | `1` |
| `SUP-08` `PB`, visitas | Visitas | `1` | `1` |
| `SUP-08` `P2` (`42` personas; `41,9 / 50 m²`) | Oficinas y visitas | `5` | `1` |
| `SUP-08` `P3` (`19` personas; `31,2 / 45 m²`) | Oficinas | `3` | `1` |
| **Total** (exigidos `3` accesibles) | `15` taller y `9` resto | `24` | `7` |

Cada vestuario dispone de una cabina de vestuario, un aseo y una ducha
accesibles. El itinerario accesible va de los vestuarios a `ASEO-T3` por
`PED-PROD-W`, `PED-SUP-N` y `PED-E`, de `1,5 m` (mínimo `1,20 m`), y sube a `P2`
y `P3` por el ascensor. Hasta `ASEO-T2` usa la franja de los troncales, que debe
tener al menos `1,20 m`. En proyecto quedan los cruces sin escalón, las
pendientes y los giros de `Ø 1,50 m` en aseos y vestíbulos.

#### Encaje de la plantilla ampliada

Se mantiene la envolvente de estudio y se reasignan los puestos del
[programa de superficies](../scripts/distribucion_planta/calcular_encaje_espacial_iu.py)
(`programa_espacial/apoyos`). Se compara la [ingeniería ordinaria y de
arranque](ingenieria-planta.md) con los [servicios diurnos](servicios-planta.md).

| Planta | Reparto propuesto sin alterar el núcleo vertical |
| --- | --- |
| PB | Un puesto de recepción en los 60 m² de recepción y espera. La segunda persona alterna con la primera desde el apoyo administrativo de P3. Admitir un grupo cada vez al mostrador. |
| P2 | Ingeniería en los 260 m² de oficina abierta y RR. HH. en su sala de 55 m². Conservar 95 m² de reuniones para las visitas y 45 m² de entrevistas. Derivar el exceso de ingeniería a P3 antes de ocupar salas o pasillos. |
| P3 | Dirección en despacho. Control, administración, compras, planificación y prevención en la zona económica y de administración. Apoyo a recepción en la sala de apoyo y refuerzos de ingeniería en los despachos técnicos. |

El anfitrión sale de la plantilla presente. Al reunir grupos en P2 hay que
incluir también a los anfitriones procedentes de otras plantas. Para conservar
el límite de ocupación de P2, escalonar la subida o asignar anfitriones de
esa planta. Reservar sala y recorrido antes de confirmar la visita. El número
de puestos de trabajo no acredita aforo de reunión ni evacuación.

##### Presencia y servicios comunes

Ejecutar desde la raíz con `scripts/uv.ps1 run --locked python` seguido de
[contrastar_presencia_p07.py](../scripts/distribucion_planta/contrastar_presencia_p07.py)
o [redistribuir_sup08_p07.py](../scripts/distribucion_planta/redistribuir_sup08_p07.py)
con su ruta. En el primero, elegir en `casos/<mandos>/alternativas` la flota de
[P05](costes-manutencion.md). El segundo usa `casos/<mandos>/<flota>`.
Ambos mantienen los relevistas por zonas de P02. Se sustituye el grupo de
conductores completo, incluidos sus relevistas, y se añaden los mandos de P03.
El caso adoptado tiene tres conductores residuales y
comparte un relevo de almacén entre ENT y PT, cuyo
[recorrido cabe](costes-manutencion.md) en el tiempo reservado.

Con diez mandos, la referencia automática de dos conductores alcanza
186, 165 y 137 personas en el recinto por la mañana, tarde y noche. El
tripulado adoptado, con tres residuales, alcanza 193, 172 y 144
(`presencia_por_turno`). Son máximos fuera del relevo. Incluyen vigilancia
en garita y limpieza aunque se externalicen. Se cuentan oficinas de 08 a 16 h
y hasta 20 visitantes de 09 a 13 h. No se han reservado plazas adicionales
para contratas puntuales. Antes de citarlas descontar su presencia del margen
de la franja, incluidos sus vehículos y servicios higiénicos.

La reserva y el tamaño de grupo son decisiones operativas. Por ejemplo,
[SEAT Martorell](https://seatfactoryvisit.com/es/) programa grupos de 10 a
15 personas con transporte propio. En U-45 se mantiene el ensayo de cuatro
grupos de cinco de [servicios de planta](servicios-planta.md#visitantes-y-garita).
La coincidencia de los cuatro grupos queda condicionada a la disponibilidad
de acompañantes y de sala. Se aplica el criterio de uso simultáneo del
[RD 486/1997, anexo V](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8669#anv).

En `oficinas_por_planta`, los puestos de PB/P2/P3 pasan de 1/17/10 a
1/22/17 si coinciden los doce refuerzos de arranque. PB y P2 agotan sus
puestos en arranque. Los aseos de P2 admiten el escenario con visitas
(41,9 m² de 50) y P3 requiere 31,2 m² de 45. La cabina accesible de visitas
de PB se incluye en el balance sanitario inferior.

En `comedor` se contrastan dos servicios de 84 plazas (168) con una comida por
persona de taller, limpieza y oficinas: en el caso tripulado faltan 4 servicios
en operación (172) y 16 en arranque (184). La [resolución del Bloque D](../scripts/distribucion_planta/resolver_bloque_d_u45.py)
(`data/distribucion-planta/resultados/bloque-d-sup08-u45.json#/comedor`)
construye la **línea temporal continua minuto a minuto (`06:00–18:00`)**
combinando las pausas `10+20+10` de los turnos de **mañana y tarde** (sin
reiniciar el índice de relevistas de manutención) y las llegadas individuales
al comedor tras fin de puesto, marcha, vestuario y cola de duchas (`13:28–15:20`
en `tripulado_3_residuales_4_almacen`, `84` plazas máximas en todo minuto).
Durante la mañana la punta simultánea de pausa es de **`34` plazas** (`30` en
la pausa larga, `50–54` libres sobre `84`); por la tarde (`14:00–16:00`) los
relevos de pausa alcanzan **`25` plazas**, lo que impide sentar a `70` salientes
a la vez a las `14:30`. Para un menú de `45 min` sin superar nunca `84` plazas
hacen falta **tres tandas salientes** además de oficinas (`13:00–13:45`, `40`
en arranque, punta `59`): **`14:00–14:45` (`32`), `14:45–15:30` (`61`, punta
`84`) y `15:30–16:15` (`51`, punta `76`)**, con las `20` visitas aparte en
`12:00–12:45` (punta `45`). En admisión continua FIFO tras la ducha, la espera
máxima en comedor es de `13 min` y la última comida termina a las `16:05`.
La ida máxima desde taller (`185 s`) queda dentro de los `240 s` reservados al
titular. Reservar al vigilante con sustitución en garita, ubicar las pausas de
limpieza fuera de pico (`<= 2` plazas extra en `13:00–13:45`) y confirmar el
horario de catering/office (`P <= 20 kW`) de `08:30` a `16:15`. Para el
replanteo interior, `UNE-EN 17210:2021` y `CEN/TR 17621:2021` (§11.3.10 y
§17.8.2–§17.8.3, consultados en AENORmás) fijan recorridos accesibles libres
`>= 1,20 m`, separación entre mesas/sillas adyacentes de `1,00–1,20 m`, mesas a
`740–800 mm` de altura (hueco libre inferior `>= 700 × 600 × 900 mm`) y
mostradores a doble altura (`950–1.100 mm` y `740–800 mm`).

##### Vestuarios, espera y superficie

El escalonamiento industrial tiene precedentes. En mayo de 2020 se
documentaron entradas en dos grupos y salidas por tandas hacia vestuarios
([La Tribuna de Automoción, PDF pp. 13 y 15](https://www.feneval.com/wp-content/uploads/2020/05/Tribuna-de-la-automocion.pdf#page=13)).
Eran medidas excepcionales. Aquí se comparan la entrega simultánea, los
cuatro grupos iniciales y ocho cada diez minutos de −35 a +35. Estos grupos
son de cambio de turno y no sustituyen a los relevistas de pausa. Los
relevistas entran desfasados de −56 a +56 min
(`relevistas-pausa-u45.json#/zonas_separadas/hipotesis/desfases_relevistas_min`).
En el paso inicial de diez minutos (`−35` a `+35`), el primer y el último grupo
titular chocaban `3 min` con los relevistas de `±40` y elevaban la punta de
duchas a `20` (`+4` sobre `16`). Al **reespaciar los ocho grupos a `−28..+28`
(paso `8 min`)** con las competencias y entregas presenciales repartidas
(`data/distribucion-planta/resultados/bloque-d-sup08-u45.json#/duchas_y_taquillas`),
se evita el solape con los relevistas y la punta baja a **`14` duchas unisex
(déficit `0` sobre `16`; `13` en automático)** y `41` plazas de vestuario sin
cola. Con reparto `70H/30M` queda una espera máxima de `8 min` en un solo
hombre por grupo (`10 H` frente a `9` cabinas); solo un reparto de **diez
grupos** (`−65, −31..+32, +65`) elimina también esa espera en ambos sexos
(`8 H / 4 M` y `6 H / 6 M`, `0 min` en `70/30` y `50/50`).

Las 373 taquillas previstas siguen siendo insuficientes en nómina física:
faltan `109` en la referencia automática (`482`) y `134` en el tripulado con
relevo compartido (`507`, `taquillas/margen`). Conforme al
[RD 486/1997, anexo V-A.2.3.º](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8669#anv),
oficinas (`28/40`), visitas (`20`) y vigilancia (`5`) **ya están excluidas**
(solo precisan colgadores o armarios), pero toda la nómina física restante
requiere taquilla individual con llave (`#/duchas_y_taquillas/taquillas_auditoria_rd486`).
La alternativa de taquilla simple en dos alturas para los `51` puestos de mando,
calidad y coordinación ahorra `5,0 m²` de huella,
pero no elimina el déficit de plazas. Es
un **déficit de mobiliario, no de envolvente** bajo `paso 8`: usando la envolvente por sexo
separada en `paso 8`, las `507` taquillas dobles dejan **`+26,6 m²` de margen**
en los **`230 m²`** actuales de vestuario.

La [taquilla de referencia con separación de ropa](https://tustaquillas.com/taquillas-metalicas/taquilla-de-ropa-limpia-y-ropa-sucia)
mide 0,40 × 0,50 m en planta y 1,90 m de alto. En `relevo` se contrasta
añadir solo las nuevas si el módulo de vestuario ya incluye las de diseño
o reservar la huella de todas si no las incluye. La segunda lectura puede
duplicar parte del área. Ambas requieren replantear bancos, puertas,
circulación y accesibilidad antes de contratar obra.


**Cambio mínimo propuesto.** Conservar la envolvente y ensayar ocho grupos
antes de ampliar. En el caso de diez mandos y relevo compartido de almacén,
la coincidencia completa exigiría 91,8 m² adicionales incluso contando solo
las taquillas nuevas. Con cuatro grupos sobran 30,2 m² en esa lectura, pero
faltan 44,4 m² al reservar todas las huellas. Con ocho grupos y huella
completa en el paso previo de `10 min` (`−35..+35`) el margen conjunto pasa a
**`−4,4 m²`** (`relevo/ocho_grupos/variantes/completa`), por lo que la envolvente **solo cabe adoptando el paso `8 min`**
(`−28..+28`), que reduce la punta de duchas a `14 <= 16` y conserva `+26,6 m²`
en vestuario. El balance local de la lectura estática INSST (`n = 144`: `21`
duchas, `12` inodoros, `5` urinarios y `19` lavabos) requiere obra si se aplica
al total de turno en lugar de la punta escalonada; el
[coste de equipamiento](costes-fabricacion.md#equipamiento-adicional-de-sup-08)
recoge los `24.995,30 €` de taquillas y aparatos como escenario conservador
condicionado al criterio estático INSST. La confirmación con organismo/propiedad
del criterio INSST (punta frente a total de turno), las redes, la ventilación,
las divisiones y la accesibilidad constructiva quedan fuera del alcance digital del TFG.

Para dimensionar cada vestuario se toma su mayor ocupación entre `70/30` y
`50/50`, con espera dentro del vestuario y todas las duchas accesibles en
servicio. La asignación explícita de los `107` titulares y `37` relevistas a
los ocho grupos (`#/duchas_y_taquillas/asignacion_referencia_tripulado_8g`)
reparte las `7` entregas presenciales (una por grupo) y alterna las cinco
parejas de mandos; las entradas de ocho grupos sin solape dejan `47`
pasos/min de margen en los tornos de entrada y `46` en los de salida, frente a `60` por
sentido. Falta confirmar las
llegadas reales a tornos y el encaje de los pasos accesibles de `1,20 m`.
Consultadas en AENORmás `UNE-EN 17210:2021` y `CEN/TR 17621:2021` (§11.4.2,
§12.2.2, §12.4.3 y §18.8.2; sustituyen a las anuladas `UNE 41523:2001` y
`UNE-ISO 21542:2012`), se verifica que las normas europeas de edificios
industriales no fijan ratios de duchas ni taquillas por trabajador (siguen
regidos en España por el RD 486/1997 y la Guía Técnica del INSST), pero sí
exigen para el replanteo interior taquillas accesibles entre `500` y `1.100 mm`
de altura, círculo de maniobra libre de `1,50 m` frente a puertas, inodoros y
lavabos, y duchas accesibles con asiento abatible `>= 450 × 450 mm`
(`450–500 mm` de alto) y mezclador termostático.

##### Aparcamiento y continuidad de recorridos

El relevo de las 14 h incluye oficinas y se separa de las visitas. Se usa
la dotación de limpieza de la mañana en ambos lados del relevo como cota
conservadora. La cota estática superior de ocho grupos con un coche por
persona y sumando puntas por sexo no simultáneas (en paso `10`, sin cola de
duchas) da `247` plazas en operación y `259` en arranque (`+14` sobre `273`).

**Decisión.** Se sustituye la regla estática de dos turnos completos más
visitas simultáneas como requisito de obra por la **comprobación minuto a
minuto con ocho grupos de cambio de turno, relevistas desfasados, cola real de
duchas (`70/30`, `8 min` para hombres) y visitas separadas de la franja
`13:30–14:30`**
(`data/distribucion-planta/resultados/bloque-d-sup08-u45.json#/aparcamiento`).
La regla estática (`290` en operación / `300` en arranque a `α = 0,85`,
déficit `−17` y `−27` sobre `273`; `349` en arranque a `α = 1,00`) solo se
activa como contingencia si la parcela o el planeamiento la exigen
urbanísticamente o si se pierde el control de citas de visitas. La consulta en
AENORmás de `UNE-EN 17210:2021` y `CEN/TR 17621:2021` (§8.3–§8.5) confirma que
la normativa europea fija criterios de accesibilidad y geometría —distancia a
la entrada `<= 50 m`, recomendación de `16 + 4` plazas accesibles por cada
`100` adicionales por encima de `200` (`20` plazas accesibles sobre `273`,
además del mínimo legal CTE DB-SUA 9, y `5 %` o al menos `1` en recarga
eléctrica), con plaza de `3,90 × 5,40 m` o `6,30 m` para dos plazas con zona de
transferencia compartida de `1,50 m`—, pero no fija una regla de dotación total
de plazas por turno. Con el modelo
dinámico caben las `273` plazas actuales en operación y en arranque —incluidos
retrasos uniformes de salida de hasta **`+45 min` a `α = 0,85`** (margen `+8`
en arranque) y sin retraso a `α = 1,00` (**`+7`** con `ocho_sin_solape_paso8`
y **`+14`** con `ocho_actual_paso10`)—. Con `α = 1,00` en arranque, el **primer
minuto exacto de retraso uniforme que provoca déficit** sobre `273` es
**`+1 min`** en `paso 8` (`279`, déficit `−6`) y **`+13 min`** en `paso 10`.
Si todos los salientes se quedasen a comer `+45 min` en `SUP-08` antes de
retirar el coche, la demanda en arranque alcanzaría `265` a `α = 0,85`
(`+8`) pero **`311` a `α = 1,00` (`−38`)**: a plena ocupación de vehículos el
menú post-turno exige que no retenga a todo el turno saliente en el
aparcamiento durante el solape con entrantes. Ante retrasos colectivos o
contratas puntuales a `α = 1,00`, debe aplicarse control previo de acceso y
descontar sus vehículos del margen.
La [especificación de parcela](../specs/especificacion-parcela.md#implantación-exterior)
separa el itinerario de visitas del registro de camiones. Se conservan las
[cuatro esperas de I-12](#jornada-punta-del-frente-oeste-u-45-com).

El [contraste de manutención](intralogistica-automatizada.md#encaje-de-la-manutención-en-u-45)
mantiene los recorridos. El balance social no libera suelo de taller para
aparcar vehículos o montar cargadores.

**Reservas de manutención.** La [comprobación geométrica](../scripts/distribucion_planta/comprobar_reservas_u45.py)
(`data/distribucion-planta/resultados/reservas-u45.json`) sobre el suelo libre
de U-45 (3.283 m² en 26 polígonos) encuentra 50 módulos de 4,0 × 4,6 m con
frente a un pasillo vehicular y a 3 m de corredores y cruces peatonales,
repartidos en 15 polígonos. Cubren las 11 necesidades (reserva y cargador de
cada una de las cinco subflotas, más el rescate de P06) sin dejar ninguna sin
sitio y **evitando asignar puestos fijos al fondo de saco `TRUNK-DIV-W`** (se
ubican en `TRUNK-MID2` y `TRUNK-SEP-FE`); los accesos por subflota y la
asignación están en `cobertura_de_necesidades`. Los márgenes de giro a 90° con
la banda peatonal de 1,2 m son de 1,1 m (MiR), 1,0 m (MP2000) y **−0,4 m
(`ALM_5N`, `Ast <= 3,40 m`)** en los ramales de 4,2 m (1,4 / 1,3 / −0,1 m en
`BR-U-E`) y de 1,9 / 1,8 / **+0,4 m** en los troncales de 5,0 m. Las puertas
de transferencia de 2,0 m son de **paso recto** (`tipo_paso = paso_recto`, no
giro a 90°). El módulo es el área frontal del cargador; la envolvente y el
radio de giro efectivos de cada vehículo (sin consulta a ofertantes) y la
verificación constructiva de salidas de evacuación quedan fuera del alcance
digital del TFG.


### Fachada de muelles resuelta sin troncal interpuesto (`U-45-COM` frente a `I-45-COM`)

`ALM-ENT` y `ALM-PT` contactan directamente con su playa: en `U-45-COM` frente
Oeste común (`ALM-PT` `50,0 m` int. con `OP-OUT`, `TRUNK-DIV-W` `5,0 m`,
`ALM-ENT` `42,0 m` int. con `OP-IN`; `12,0 m` ext./flujo); en `I-45-COM`, Oeste
(`42,0 m` ext. / `12,0 m` int.) y Este (`12,0 m` ext. / `50,0 m` int.).

### Aspectos arquitectónicos y laborales que permanecen acotados para detalle

Para proyecto básico/ejecución: tabiquería `P2/P3`, potencia eléctrica final
de office (`P <= 20 kW`), cabina `UNE-EN 81-70`, cálculo literal `SI 3-4`,
soleamiento/vientos y nómina en [dimensionado de plantilla](dimensionado-plantilla.md).

## Esquema de bloques y recorridos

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

Seis recorridos funcionales:

| Flujo | Origen y destino propuestos | Condición de organización |
| --- | --- | --- |
| Materiales de entrada | Descarga → recepción y comprobación → preformas liberadas → entrada de cada familia | El material pendiente de recepción queda retenido; los suministros llegan a su punto de uso sin atravesar el almacén de producto limpio |
| Piezas en proceso | Operaciones de la misma familia → espera o control que corresponda → operación siguiente | Identificar pieza y estado; prever transferencias y posiciones de espera sin fijar todavía su capacidad |
| Producto liberado | Control final conforme → protección → almacén de terminado → expedición o futura interfaz | El material sin liberación no comparte posiciones de disponible; el producto protegido no retorna por el recorrido de virutas |
| Retornables | Consumo de preformas o descarga → inspección/acondicionamiento → vacíos disponibles → abastecimiento o devolución al transporte | Separar vacíos, embalajes dañados y unidades con piezas; la compatibilidad de bastidores entre entrada y salida está pendiente |
| Residuos y fluidos usados | Punto generador → recogida segregada → almacenamiento temporal en el borde de servicio → retirada | No mezclar automáticamente virutas de aluminio y acero ni corrientes de fluidos; evitar su paso por producto limpio, metrología y zonas sociales |
| Personas | Acceso público → recepción/oficinas; acceso de personal → vestuarios y circulación protegida → puesto, comedor o primeros auxilios | Las visitas a producción requieren acceso controlado; situar y resolver los cruces inevitables con manutención antes de fijar pasillos |

Se evitarán cruces descarga–peatón, expedición–preformas, residuos–producto
limpio, retirada de equipos–circulación y retornos entre familias.

### Operación de los cruces en U-45-COM

Reglas para `encaje-comercial.json#/layouts/U-45/cruces_catalogados`:

| Cruce | Regla de paso |
| --- | --- |
| `CR-U-COM-01`, frente oeste | Una maniobra a la vez, con prioridad para la salida lista. El [dimensionado DES del frente oeste](#jornada-punta-del-frente-oeste-u-45-com) adopta **`4` muelles (`2 IN + 2 OUT`)** dentro de los `12,0 m` de cada frente, manteniendo la [hipótesis de servicio del emplazamiento](definicion-emplazamiento.md#accesos-preliminares) para llegadas ocasionales de EMS/dúo sin coincidencia en muelle. |
| `CR-U-COM-02/03`, recepción y retorno de aluminio | Ceder al tráfico de `TRUNK-MID1/2`. Entrar con el cruce despejado y posición de descarga disponible. Conservar la separación Al/Fe. |
| `CR-U-COM-04`, ida y retorno de cigüeñal | Autorizar un solo movimiento cuando se solapen trayectorias de equipos cargados. Comprobar el hueco de recepción, incluido `WIP-CIG-3` en la reentrada `OP-100 → OP-110 → WIP-CIG-3 → OP-120`. |
| `CR-U-COM-05`, vestuarios, y `06–08`, corredor este | Conservar las barreras y concentrar el tránsito en los pasos protegidos. Dar prioridad peatonal y detener el vehículo antes del paso ocupado. Situar las esperas fuera del barrido. |

En implantación hay que comprobar barrido, visibilidad, espera previa y
concurrencia peatonal en relevos en los cruces interiores.

## Apoyos compartidos y efectos de las rutas

Compartir función auxiliar no vuelve intercambiables máquinas ni corrientes:

| Función | Propuesta | Condición o efecto sobre los bloques |
| --- | --- | --- |
| Recepción, expedición y admin. logística | Comunes con posiciones por familia y estado | Recorridos y preparación distinguibles entre entrada y salida |
| Metrología y calidad | Apoyo común protegido; controles en puesto | Muestras puntuales al laboratorio; controles integrados (p. ej. `OP-140`) contados una vez |
| Herramientas, útiles y mantenimiento | Comunes, con preparación por familia | Comprobar atención y acceso; no fija plantilla ni útiles comunes |
| Lavado final | Dedicado: individual culata, lote `4` tapa, dirigido cigüeñal (`OP-120`) | No fusionar Al/Fe ni mezclar baños; el lote en tapa introduce espera |
| Limpieza de conductos | Lavado interior y comprobación pre-liberación | Boquillas dirigidas en galerías `CIG-5` (`≤ 1,5 mg`); no basta lavar exterior |
| Inducción, revenido, CBN y equilibrado | Células dedicadas en cigüeñal (`OP-70/80/90/130`) | Extracción térmica/vapores, filtrado CBN y cunas no abrasivas; `OP-95` condicional si `PC-CIG-6` da `Ra > 0,25 µm` en cota |
| Electricidad, aire, fluidos y filtración | Redes comunes vs auxiliares locales | Compatibilidad CBN/taladrina decide centralización; sin central elegida |
| Virutas, residuos, retornables y cuarentena | Gestión común con segregación física | Al, acero +QT, lodos CBN y estados de calidad separados |
| Servicios al personal y oficinas | Bloque común junto a accesos peatonales | Relación con taller por circulación protegida y accesos controlados |

## Puestos de las rutas

Un comparador comercial no fija la caja definitiva ni selecciona marca:

| Puesto | Función en la ruta | Envolvente y comparador vigente |
| --- | --- | --- |
| Centro de culata | Mecanizado `CUL-01.1..01.5` | `Lagun L2000` (`2.000×820×820 mm`, `56,08 m² <= 64,00 m²` en `U-45`; [inventario](inventario-equipos-comerciales.md#equipos-de-producción-y-auxiliares)) |
| Centro de tapa | Mandrinado y planeado (`TAP-01 E1` ATC) | Comparador unificado `Lagun L2000` (`12.000 rpm` opcional para primer mandrinado a `~9.095 rpm`, sin exigir `18.000 1/min`; `56,08 m² <= 64,00 m²`; [inventario](inventario-equipos-comerciales.md#equipos-de-producción-y-auxiliares)) |
| Lavado | `CUL-03` (cámara individual) y `TAP-03` (lote de 4) | `MecWash Maxi 600 / MWX600` y `TEIJO` ([inventario](inventario-equipos-comerciales.md#preselección-para-dimensionar-las-estaciones-críticas)) |

## Recuento nominal de puestos

La vista `scripts/fabricacion/vista_balance_fabricacion.py` reúne las tres
familias sobre el reloj nominal de **66,908104 s/entrada** y el
[parque validado](#parque-de-partida-para-el-inventario-comercial). Regenerar
`recuento-puestos.json` tras verificar rutas, `cadencia-objetivo.json` y
`balance-tapa.json`:

```powershell
.\scripts\uv.ps1 run --locked python scripts/fabricacion/calcular_recuento_puestos.py
```

La atención manual difiere de las máquinas (`144 s/entrada` en `TAP-01 E1` +
finales; `434 s/entrada` en cigüeñal; `2.170 + 300 s-p` en culata;
[plantilla](dimensionado-plantilla.md)), y la auditoría de tapa añade
`1.264,4 h/año` de CMM y `252,9 h/año` de extracción en `SUP-03`. El límite nominal
calcula `techo(300.000 × residencia / (5.640 × 3.600))` (`PF-CUL-J`, `Ø63`;
lotes `20 / 1.000 / 200-1.000`; reglaje culata `150 s` sobre `2.537,067 s`):

<!-- recuento-puestos:inicio -->
| Puesto | Operaciones | Carga equivalente, s/pieza | Límite nominal | Dotación validada (VDI 3423 / DES) |
| --- | --- | ---: | ---: | ---: |
| Recepción común de culata y tapa | CUL-R, TAP-R | 345,600 | 6 | 7 |
| Centro de culata | CUL-01.1, CUL-01.2, CUL-01.3, CUL-01.4, CUL-01.5G, CUL-01.5C | 2687,067 | 40 | 45 |
| Banco de desbarbado de culata | CUL-02 | 310,000 | 5 | 6 |
| Lavado de culata | CUL-03 | 230,000 | 4 | 4 |
| Control final de culata | CUL-04 | 675,000 | 10 | 12 |
| Centro de tapa | TAP-01 (E1 ATC validado DES) | 314,058 | 5 | 5 |
| Banco de desbarbado de tapa | TAP-02 | 192,295 | 3 | 4 |
| Lavado de tapa (lote de cuatro) | TAP-03 | 53,100 | 1 | 1 |
| Control y protección de tapa | TAP-04 | 135,600 | 3 | 3 |
<!-- recuento-puestos:fin -->

### Balance condicionado de la tapa

Sobre **300.000 buenas/año** (`303.461` entradas con `η = 0,9906` y reserva
`613` en [rendimiento](rendimiento-produccion.md), `5.640 h/año`, averías VDI
3423 en DES y `f = 0,85` solo en manuales), rige **`TAP-01 E1` (ATC `4`
conjuntos)**: `312,858 s` ciclo / `314,058 s` ocupación / `144,0 s` manuales,
**`5` centros y `320 m²`**, con `revision_estabilizada` (`CP1/CP2`, `B1/B2`)
antes de CAM; operaciones finales en `116,5 m²` (`4` `TAP-02`, `1` `TAP-03` a
`53,1 s/pz`, `3` `TAP-04`). Ver `buscar_contexto.py --leer data/fabricacion/resultados/balance-tapa.json --pointer /comparativa_escenarios_TAP_01`
y `--pointer /operaciones_finales_hipotesis`.

### Ampliación del programa de emplazamiento por la tapa

Aporta `~61,1 t/año` de viruta `AC-46000`, `2` puestos en recepción común (`7`
totales, `+21 m²`), **`1.517,3 h/año` en `SUP-03`** (`1.264,4 h` CMM + `252,9 h`
extracción, `balance-tapa.json#/auditoria_compartida_hipotesis`) y `6`
bastidores WIP en `SUP-02`. En `U-45-COM` (`5N/5N · 3,60 m`), `ALM-PT` ofrece
`1.620` huecos/familia (`>= 1.607`) en `3.956,04 m²` y `ALM-ENT` `1.280` huecos
(`>= 1.251`) en `1.204,16 m²`.

### Efecto del abastecimiento de culata en planta

El [plan de entregas de PF-CUL-J](diseno-fabricacion-estudio.md#entregas-y-reserva-de-pf-cul-j)
reserva 109 posiciones de protección y hasta 120 de ciclo en `ALM-ENT`. Una entrega completa
de `26` bastidores (`31,2 m²`) rebasa los `24 m²` de `Q-REC-AL` y exige comprobar
lotes pendientes o retener en origen.

**La reposición cabe en el almacén.** El [balance de reposición](../scripts/simulacion/comprobar_reposicion_u45.py)
sigue los bastidores minuto a minuto durante los doce años del
[contraste anual](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
con cobertura continua. Repone el consumo real de la primera máquina
(`reposicion-consumo-real-u45.json`). Los registros que pedían al ritmo de admisión,
`reposicion-u45.json` y `reposicion-cobertura-continua-u45.json`, quedan como
antecedentes.
Cruza las [citas](../scripts/distribucion_planta/comprobar_jornada_muelles_u45.py),
los servicios de muelle con `2 IN + 2 OUT` y la cola registrada cada hora.
La resolución horaria toma el máximo de cada hora. Las tres preformas disponen
de 673 posiciones: los 1.280 huecos menos cuatro de transferencia y
los 603 vacíos de terminado.

La cola no es solo de culata. Con bajas llega a 12 bastidores de culata y
a 28 de cigüeñal, que esperan en `ALM-ENT` entre `OP-10` y `OP-20`
(`reposicion-consumo-real-u45.json#/cola_max_bastidores`). Mientras una pieza espera,
su bastidor sigue lleno y ocupa su posición. Como esa cola cuenta como existencia, los
pedidos bajan cuando crece y no se suma al nivel. En los doce años, con 8 h de aviso,
el máximo conjunto es de 661 posiciones, la suma de los tres niveles, 12 menos que las
673 (`#/plan`). Se usan las 24 réplicas del DES de muelles.

Esos picos no son los mayores conocidos, y la cola de tapa de los doce años está
infravalorada porque faltaba la espera ante `TAP-01`. Por eso el balance se repitió, con la
cola completa, para las tres semillas de menos margen
(`reposicion-colas-criticas-u45.json`). El cigüeñal llega a 94 bastidores y la tapa a 40
(`#/cola_max_bastidores`), y **el máximo sigue en 661 posiciones** (`#/plan`). La tapa
liberada baja hasta 98 bastidores y el cigüeñal hasta 106 (103 en los doce años), por
debajo de los 109 de protección de una jornada, sin dejar la línea parada. No se repiten los doce años: estas colas son más desfavorables.
Las cifras de cortes y averías que siguen salen de este registro.

**Regla para autorizar o diferir una carga.** La unidad de cuenta es el
bastidor identificado, y cada uno se cuenta una vez.

1. Por familia se suman los bastidores que aún no ha tomado la primera máquina y los
   envíos ya autorizados. Se incluyen los retenidos por Calidad y los que esperan en
   `ALM-ENT` después de `CUL-R`, `TAP-R` u `OP-10`. Es la
   posición de inventario de una política de nivel objetivo (Silver, Pyke y Thomas,
   *Inventory and Production Management in Supply Chains*, 4.ª ed., 2017, cap. 6).
   Solo se repone lo consumido, como en un sistema
   [*pull*](https://www.lean.org/lexicon-terms/pull-production/) con
   [supermercado](https://www.lean.org/lexicon-terms/supermarket/), también en la recepción de
   piezas compradas ([Harris, Harris y Wilson, *Making Materials Flow*](https://www.lean.org/wp-content/uploads/2021/01/making-materials-flow-part1.pdf)).
2. Se autoriza lo que falte hasta 229 en culata y 216 en tapa y cigüeñal,
   con un máximo de 26 bastidores por entrega. El resto queda en origen.
3. La autorización se da entre 6 y 8 h productivas antes de la cita. Un aviso más
   corto también cabe: sin aviso el máximo es de 664 posiciones
   (`#/ocupacion_por_aviso_h`). El
   límite superior deja 4 h de holgura sobre las 16 h si se libera en 4 h.
4. Antes de que salga el camión se comprueba que sus bastidores caben en los
   huecos libres más los vacíos que se llevará. Si no caben, se difiere el
   exceso. Los cuatro huecos de transferencia no se usan.

**Avería de 24 h o más en una máquina única.** Si se paran `OP-20` o `TAP-03`, la cola
crece en `ALM-ENT` y hay dos casos (`#/averia_maquina_unica`, en `S4`):

- *Los envíos aún se pueden cambiar.* La regla deja de pedir y el almacén no pasa de
  664 posiciones, ni con 48 h de parada.
- *Los envíos ya son firmes o están en camino.* Siguen llegando y faltan hasta 59
  posiciones con 24 h de parada, unos 3 remolques, y 167 con 48 h, unos 7.

Ese es el caso sin respaldo. Con las
[medidas adoptadas](criterio-modelado-evaluacion.md#averías-largas-en-op-20-y-tap-03),
listas en 8 h, y todos los envíos firmes queda así (`#/averia_con_respaldo`):

| Avería | Sin respaldo | Con respaldo |
| --- | ---: | ---: |
| `OP-20`, 24 y 48 h | 3 y 7 remolques | Ninguno, con `OP-20-RES` |
| `TAP-03`, 24 h | 3 remolques | 14 posiciones, 1 remolque |
| `TAP-03`, 48 h | 7 remolques | 54 posiciones, 3 remolques |

**No hace falta un almacén externo de preformas, pero sí las cuatro esperas de pesados** de
la [variante recomendada](definicion-emplazamiento.md#accesos-preliminares), que pasan a ser
un requisito. Lo que está en camino o es firme espera cargado en ellas y los envíos
posteriores se quedan en origen. El tercer remolque solo guarda dos bastidores de más,
hasta unas 11 h, pero en ese rato queda una plaza libre para las incidencias de
muelle, que en `S4` llegan a pedir dos. Ese solape no se ha simulado: si coincide, se
aplaza una cita. Una avería de `TAP-03` de más de 48 h se cubre con el lavado externo.

El plazo firme se acuerda con el proveedor. Los manuales consultados van desde los
2 días laborables de [ZF](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=549)
hasta los 5–10 días de
[Autoneum](https://autoneum.com/content/content-images/Documents/Guidelines-and-Policies/BG-EU/Archive/BGEU-Supplier-Logistics-Manual-SLM-October-2019-EN.pdf)
para proveedores europeos.
[RESRG](https://www.resrgautomotive.com/fileadmin/user_upload/docs/RESRG_EMEA_Logistics_guideline_purchased_parts_EN.pdf)
usa el tránsito más 2 días y, ante una parada imprevista del cliente final, pide al
proveedor guardar la mercancía salvo la que ya viaja. ZF tampoco cambia lo que está en
tránsito. Con cualquiera de esos plazos, los envíos de las primeras 24–48 h ya son
firmes, así que las 6–8 h de la regla anterior resultan más exigentes que lo habitual en
estos manuales. **Revisión de contingencia:** en los casos calculados con respaldo
(`OP-20` con `OP-20-RES` y `TAP-03` con `CUL-03`), el
[plan único de emergencias](criterio-modelado-evaluacion.md#plan-único-de-emergencias-y-contingencias-iatf-16949-6123)
absorbe los envíos firmes en tránsito (`24–48 h`) en `ALM-ENT` y las cuatro esperas
de pesados del patio (hasta `3` remolques en `TAP-03` 48 h con respaldo, frente a `7`
sin respaldo que exceden las `4` esperas), reteniendo en origen los envíos posteriores;
el aviso en `6–8 h` queda como objetivo de comunicación temprana. Para el caso distinto
de falta de preformas (corte de suministro), el `661/673` de la prueba conjunta conserva
el perfil nominal de entregas y el traslado a `ALM-PT` queda pendiente de balance conjunto.
Las órdenes pueden transmitirse con el formato
[VDA 4984](https://www.vda.de/en/news/publications/publication/4984---data-transfer-of-delivery-instructions-v3.0-2022-03).

El horario de cinco citas no cambia. En marcha normal, la entrega que cubre el
hueco de 6 h entre jornadas va completa y las otras cuatro llevan de 20 a 22
bastidores. Los viajes y el total diario son los mismos que con 22 por camión.

**Plazo y retraso admisibles.** El aviso más la liberación, sin contar la
estancia en muelle, no debe pasar de 16 h para conservar 109 bastidores de
culata liberados en los cuatro escenarios de muelle, incluidos los retrasos
de `S4`. A partir de 40 h la línea se quedaría sin material en `S4`
(`#/plazo_max_h`).

**Horas sin camiones que se toleran.** Tras un corte, las tres familias comparten
las dos puertas de entrada, abiertas las 24 h, junto con las citas normales, y los llenos
se retiran de `OP-IN` a `390` bastidores al día como máximo. Las cifras que siguen
corresponden a los niveles de reposición sin las
[existencias adicionales adoptadas](#efecto-del-abastecimiento-de-culata-en-planta), que
cubren dos cortes de `48 h` separados `15` jornadas.
Entra primero la familia con menos bastidores. Cada visita ocupa la puerta entera,
`118,9 min` en `S4` con la descarga y la carga `1:1` de vacíos. El corte se prueba empezando a cualquier hora del año, con la
trayectoria crítica (`#/recuperacion_dos_puertas/escenarios/S4_estres_combinado`).
Son las condiciones que deben acordarse con el proveedor:

- *Camiones retenidos que llegan al acabar el corte.* Se soportan 22 h sin que
  pare ninguna línea. Tras 24 h se pierden `1,3 h` y la cola de camiones se absorbe en
  unas 156 h.
- *Entregas canceladas.* Se soportan 18 h. Con una jornada completa, 15 citas de
  entrada, se pierden `2,2 h`. La reserva se repone con las
  citas normales en 3–6 jornadas (`#/por_carga_camion/26/entregas_canceladas`).
- *Dos cortes de 24 h con camiones retenidos.* Con 12 h entre ambos se pierden `20,3 h`,
  con 24 h, `17,8 h`, y con 48 h, `13,0 h`, porque la cola del primero tarda casi siete
  días en absorberse.

Limita el cigüeñal. Pedir al ritmo de admisión soportaba 26 y 24 h, porque la cola se
sumaba a la reserva. Con la nueva regla la reserva se mide ante la primera máquina y la
cola forma parte de ella, así que un corte justo tras vaciarse una cola encuentra menos
material. Se acepta esa pérdida, pequeña frente al margen del plazo, para que una avería
no desborde el almacén.

**Las 22 y 18 h se aceptan y pasan al contrato.** Las existencias adicionales son para
cortes excepcionales y no relajan la entrega normal. Se pide al proveedor no estar más de 18 h seguidas sin entregar
y guardar en su planta una reserva propia para enviarla si falla su producción. Es una
exigencia habitual: [ZF Gotha](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=940)
(§D.4) pide tres días laborables a cargo del proveedor y
[Antolín](http://www.antolin.com/sites/default/files/slm-01_supplier_logistics_manual_0.pdf),
de tres a cinco. Esa reserva no ayuda si se corta el transporte. En ese caso valen
las horas perdidas que siguen.

**Horas perdidas en cortes más largos.** En `S4`, 36, 48 y 60 h sin camiones hacen
perder como mucho `14,5`, `27,7` y `41,4 h` con camiones retenidos, y
`17,2`, `28,2` y `42,5 h` si las entregas se cancelan. La pérdida iguala el margen de
la semilla crítica con 55 h sin camiones si quedan retenidos y con 53 h si se cancelan.
Es una comparación de horas, no un año simulado con ese corte. Cuánto de la pérdida
absorbe el plazo se ve en los
[años con cortes](criterio-modelado-evaluacion.md#decisión-sobre-una-campaña-de-fiabilidad).

**Carga de hasta 26 bastidores.** Se adopta para poder recuperar la reserva.
Con 22 por camión, las cinco citas traen 110 bastidores diarios para un consumo
de 109: la recuperación tarda hasta 164 jornadas y dos cancelaciones llegan
a costar 30,4 h de admisión (`#/por_carga_camion/22/entregas_canceladas`).
[Ivanov (2019, §5.2)](https://doi.org/10.1016/j.cie.2018.10.043) describe el
mismo efecto en otra red: sin capacidad de sobra no se recupera lo atrasado.
Un [estudio en SEAT Martorell](https://hdl.handle.net/2117/100571) propone
completar camiones a medio llenar con material del día siguiente, aunque
excluye las urgencias.

- *Espacio.* Los 26 bastidores ocupan 13,00 × 2,40 m de los 13,62 × 2,48 m
  interiores de un [semirremolque estándar](https://www.lkw-walter.com/uk/en/products-and-services/combined-transport/equipment).
- *Peso.* El cigüeñal es el caso más pesado, con 365 kg netos por bastidor. Con
  una tara de 205 kg, la mayor de los bastidores metálicos de un
  [catálogo de Tenneco](https://tspinfo.tenneco.com/SupplierManual/Packaging%20manual_EU_July_2014_Final.pdf#page=47),
  más grandes que estos, son unas 14,8 t, por debajo de las 23,4 t admitidas en el estudio de SEAT.
- *Sujeción.* Con 0,8 g de frenada y rozamiento 0,45 (UNE-EN 12195-1:2011),
  esas 14,8 t empujan con 50,8 kN, algo más que los 50 kN que resiste como
  máximo el frontal de una carrocería `L` (UNE-EN 12642:2017). Se adoptan
  alfombrillas antideslizantes de goma bajo los bastidores en todas las
  entregas de preformas (cada día hay un camión completo por familia en marcha
  normal); con rozamiento de cálculo 0,6, el empuje baja a 29,0 kN frente a
  los 50 kN del frontal `L`. La carrocería `XL` certificada queda como
  alternativa equivalente si el transportista no pone alfombrillas. El hueco
  trasero de unos 62 cm se calza o se amarra siempre: el
  [RD 563/2017](https://www.boe.es/buscar/act.php?id=BOE-A-2017-6512)
  considera deficiencia una separación de más de 15 cm a la pared que sujeta.
  Las alfombrillas o la carrocería `XL` las aporta el transportista y la planta
  lo comprueba antes de aceptar la carga; si falta, no se carga completo. Su
  coste no está valorado porque los
  [costes de fabricación](costes-fabricacion.md#frontera-capas-y-bloques) toman
  la preforma a salida de fábrica, sin flete.
- *Descarga.* El balance alarga los 70 min de cita (descarga de llenos y carga de
  vacíos) en proporción a los bastidores que pasan de 22, hasta 83 min, y cuenta
  siempre ese añadido al ritmo de `S4`, un `15 %` más lento. Con ese
  tiempo en todas las entradas, los tres conductores residuales llegan al `73,6 %`
  de uso en `S4`
  (`conductores-residuales-u45.json#/escenarios/S4_estres_combinado/recuperacion_26_bastidores`).

Si el transportista no acepta los 26, la alternativa es un viaje urgente
adicional tras cada cancelación, que no está ensayado.

**Compromisos que habría que acordar.** El cálculo los supone y no los
demuestra:

- Con el proveedor, recibir avisos de incidencia en `6–8 h` como objetivo de
  coordinación temprana —manteniendo la operatividad del plan de emergencias con
  las primeras `24–48 h` de envíos ya firmes— y enviar solo lotes
  con la tracción ya aceptada. Un laboratorio externo declara
  [unos 3 días laborables](https://besgroup.com/services/testing/destructive-testing/mechanical-testing/tensile-testing/)
  para ese ensayo, más que la reserva completa.
- Con Calidad, terminar los demás controles de recepción en 4 h. Retener una
  entrega de 26 bastidores equivale a perder 5,7 h de cobertura. Las 4 h
  cubren el control documental y la aceptación del lote. La comprobación
  unitaria de `CUL-R` se hace después, al ritmo de la línea, y ya está en el
  DES. Los bastidores esperan en su posición mientras tanto.
- Con el transportista, respetar la cita, avisar del retraso y aportar las
  alfombrillas antideslizantes o una carrocería `XL` certificada, con el hueco
  trasero calzado o amarrado; la planta lo comprueba antes de aceptar la carga
  y, si falta, no se carga completo. Los retrasos ensayados llegan a 90 min,
  más la espera en playa y muelle. Siguen por confirmar el reparto de la carga
  entre ejes con 26 bastidores, para el que no se ha encontrado diagrama, la
  carrocería certificada si sustituye a las alfombrillas, los puntos de amarre
  y la tara real del bastidor. Es una limitación del estudio.

**Retirada de vacíos.** Se adopta como operación normal que el camión que
entrega se lleve los vacíos, en una ruta dedicada con cinco viajes diarios por
familia. Un [conductor de automoción](https://www.thetruckersreport.com/truckingindustryforum/threads/false-information-about-accident-history.2495769/)
describe viajes de vuelta con bastidores vacíos. El
[manual logístico de Faurecia](https://www.forvia.com/sites/default/files/2024-02/Supplier%20Logistics%20Manual%20for%20%20the%20United%20States.pdf#page=14)
asigna la devolución a quien tenga a su cargo el transporte, así que se
incluye en ese contrato. El balance no ensaya viajes sin retirada. En el pico,
26 vacíos sin recoger superarían el espacio (661 + 26 frente a 673).

**Traslado de vacíos de terminado a `ALM-PT` (recalculado tras la prueba conjunta).**
[`evaluar_traslado_vacios_alm_pt_u45.py`](../scripts/simulacion/evaluar_traslado_vacios_alm_pt_u45.py)
(`data/fabricacion/resultados/traslado-vacios-alm-pt-u45.json`, claves `/alm_pt`,
`/reposicion` y `/retractiles`) evalúa trasladar los `603` bastidores vacíos de
terminado desde `ALM-ENT` (donde solo quedaban `12` posiciones libres en la base
previa) a una zona físicamente separada de `ALM-PT`, sobre las tres semillas de
`4+3` al `98,0 %` en `#/contraste_crn` y `24` réplicas `S4` de muelles con `48 h`
de envíos firmes:

- *Espacio (`#/alm_pt` y `#/reposicion`):* `ALM-PT` pasa a `3.036` de `4.860`
  huecos (`62,5 %`, `1.820` libres tras `4` de transferencia), **condicionado a
  la parada conjunta de agosto** (sin ella harían falta `5.424` y no cabría).
  `ALM-ENT` pasa de `673` a `1.276` huecos disponibles netos de P&D.
- *Existencias adicionales adoptadas (`#/reposicion`):* la estimación inicial de `30–40`
  bastidores/familia (`117.925–157.234 €`) **no cubre** dos cortes de `48 h`
  (`20,9–32,2 h` perdidas en `j30`/`j200` y `63,0–69,1 h` en el peor momento).
  Para cubrir **dos cortes de `48 h` en cualquier fecha del año con cero pérdida
  de admisión** (cortes separados al menos `15` jornadas), **se adopta el reparto
  asimétrico de `184` bastidores adicionales de culata, `193` de tapa y `134` de
  cigüeñal** (`#/reposicion/reserva_adoptada_S4`), el mínimo sin pérdida, `179/188/129`
  (`#/reposicion/ajuste_por_familia_S4`), más `5` por familia, una hora de consumo
  (el reparto simétrico necesario, de `187`, desbordaba `ALM-ENT` con envíos firmes, con tope de
  `178`). Este reparto cabe en `ALM-ENT` (`1.172` en consumo real y
  `1.251 <= 1.276` con envíos firmes, y `1.238` ante una avería de `TAP-03` de `48 h` con
  respaldo; sin él, una avería de `48 h` en `OP-20` o `TAP-03` con envíos firmes pide
  `1.349–1.351` y deja `3` remolques en las esperas del patio,
  `#/reposicion/averias_con_reserva_adoptada`) con un inmovilizado de **`649.103,64 €`** (valor de
  existencias, sin bastidores metálicos; como contraste, `105` bastidores/familia
  y `412.738,20 €` solo cubrían las fechas `j30`/`j200`). No se han simulado
  años completos con estos niveles: en el balance de las tres semillas críticas
  ninguna línea se queda sin preformas, así que los cortes no quitan admisión a la producción
  ya simulada (`#/contraste_crn`). El balance no acopla con las líneas las esperas de
  manutención durante la recuperación.
- *Carga de retráctiles y gestión consensuada de vacíos de preforma (`#/retractiles`):*
  los `150.000` ciclos/año de retornables de `ALM-ENT` son todos vacíos de
  terminado del cliente (los `150.000` de `ALM-PT` son producto terminado lleno).
  Al moverlos a `ALM-PT`, la carga pasa de `1,25 / 0,88` a `0,65 / 1,75` puestos
  equivalentes (ENT / PT): **`2+2`** (`87,7 %` teórico, `90,3 %` en DES en `ALM-PT`)
  y **`pool 4`** (`92,3 %` / `86,3 %`) incumplen el umbral del `85 %`. El traslado
  **se adopta con reparto `1+3`** (`1` ENT + `3` PT; `66,9 / 60,1 %` en factor `1,0`
  y `83,7 / 75,2 %` en `1,25`), manteniendo relevo, reserva y una **regla de respaldo
  cruzado** `ALM-PT → ALM-ENT` (`120 s` de traslado) únicamente ante doble avería
  simultánea que deje parada la retráctil de `ALM-ENT`
  ([efecto](servicio-manutencion.md)).
  Respecto a los `~75.867` bastidores vacíos/año de preforma (`151.734` ciclos/año
  no incluidos en el modelo de retráctiles), **se descarta subirlos a `ALM-ENT 5N`
  (`2+3`)** —inviable por espacio con `184/193/134` (`25` huecos libres frente a
  `66–90` vacíos en tránsito) y contrario a la práctica OEM/Tier-1
  ([Bosch SLM 6.0, 2024](https://assets.bosch.com/media/global/bosch_group/purchasing_and_logistics/information_for_business_partners/downloads/logistics_docs/supplier-manual.pdf);
  [VW, 2021](https://agr.auto/purchase/Verpackungs-_und_Behaelterregeln_von_Volkswagen.pdf);
  [Mercedes-Benz, 2025](https://docmaster.supplier.mercedes-benz.com/DMPublic/en/doc/ALD00001049.2025-02.EN.pdf);
  [Daimler Truck, 2025](https://supplier.daimlertruck.com/fileadmin/user_upload/EN_Supplier_Load_Carrier_Guideline_LC_Management_Europe_11-2025.pdf))—
  y **se adopta un esquema híbrido en suelo**:
  1. *Flujo ordinario (`1:1` en `OP-IN`):* los bastidores vacíos generados tras
     `L-04/05/06` (`CUL-01`, `TAP-01`, `WIP-CIG-1`) vuelven en el mismo viaje de
     AGV que trajo el lleno a un **carril de retorno cubierto en suelo en
     `OP-IN`**, se inspeccionan y se cargan `1:1` en el camión de entrega con la
     contrapesada de muelle, sin los `151.734` ciclos/año de retráctil.
     **Cada camión se lleva todos los vacíos listos que le caben, hasta `26`,
     aunque traiga menos llenos**, y así debe figurar en el contrato. Con esa regla
     los vacíos superan las `117` posiciones del carril en `S4` durante `45 h` al año
     como mucho, al vaciarse la cola de una avería, con un pico de `205`
     (`salvaguardas-retractiles-u45.json#/reserva_adoptada_s4/vacios_en_suelo_max`).
     El exceso va a huecos `5N`, que el balance de `ALM-ENT` ya cuenta como ocupados.
     El [replanteo](../scripts/distribucion_planta/replantear_op_in_u45.py)
     (`replanteo-op-in-u45.json`) **cabe a `1` altura en los `504 m²`**: `56`
     posiciones para los dos frentes de `26` llenos, `117` de vacíos (por encima
     de las `102` previstas con un camión `90 min` tarde), `6` puestos de inspección y
     dañados y paso peatonal de `1,20 m` al norte. El
     AGV llena cada calle de vacíos desde `TRUNK-MID1` y la contrapesada la vacía
     por el oeste, sin coincidir en ella. En `S4` una familia puede superar las `39`
     posiciones de un reparto igual, así que las `9` calles se reparten según la necesidad y no de forma fija. El polígono
     `2` no hace falta, y además el cargador asignado de Fe solo deja `1,0 m` de
     acceso. Los llenos caben sin holgura: con `22`
     bastidores por camión y uno `90 min` tarde se ocupan las `56` posiciones, y con
     `26` harían falta `65` (`#/ocupacion_llenos`), por lo que en una recuperación cada
     camión espera a que quepa su carga. A
     `2–3` alturas cabrían `234–351`, solo si se certifica el apilado.
     Los anchos salen de la [NTP 434, 1998](https://www.cso.go.cr/legislacion/notas_tecnicas_preventivas_insht/NTP%20434%20-%20Superficies%20de%20trabajo%20seguras%20%28I%29.pdf)
     (doble sentido, `2 × 1,2 + 1,40 = 3,8 m` en el pasillo central; peatones,
     `1,20 m`) y de la separación lateral de `0,20 m` y de testero de `0,10 m` de
     [AGILOX](https://www.agilox.net/media/agilox-ocf-datasheet-en.pdf). El
     pasillo de vacíos queda con `4,3 m` libres. En el central, dos contrapesadas se
     cruzan, pero una que gira hacia los llenos corta el paso a la otra, espera que el
     DES de muelles no incluye. El frente de `4,0 m` ante las puertas solo sirve con
     niveladoras en caseta exterior, y el paso peatonal necesita barrera junto a la
     segunda puerta. Las calles de vacíos tienen `13` posiciones de fondo y `1,4 m` de
     luz. **Al comprar los AGV se exige almacenamiento en bloque con esas separaciones y
     bastidor de `1,2 × 1,0 m` y `1.000 kg`.** El AGILOX OCF 1200 lo declara en su ficha
     (`1,0 × 1,2 m`, `1.500 kg`), aunque no se ha encontrado su precio. Alcanza `1,4 m/s` como máximo. La
     subflota de Fe necesita `1,32 m/s` de media en marcha normal y `1,37 m/s` en una
     recuperación, sin usar la reserva ([tráfico](intralogistica-automatizada.md#encaje-de-la-manutención-en-u-45)). El MiR1200 con el
     que se valora la flota no lo cumple: pide `0,30 m` entre laterales y `0,25 m` entre
     testeros en una sola fila, y solo da datos con europalé
     ([ficha, p. 7](https://www.konicaminolta.com.au/wp-content/uploads/2025/06/MiR1200-Pallet-Jack-Specifications-2.101.pdf#page=7)).
     Con sus separaciones cabrían `88` vacíos, más que los `83` de un camión `90 min`
     tarde, pero el pasillo central bajaría a `3,2 m`, insuficiente para la contrapesada
     (`replanteo-op-in-u45.json#/con_separaciones_del_mir1200`). La
     [Linde E14–E20, 2025](https://www.linde-mh.com/media/Datasheets/EN_ds_e14_e20_1251_en_b_0825_view.pdf)
     mide `1,09–1,16 m` de ancho y necesita `3,31–3,54 m` de pasillo con palé de `1,2 × 0,8 m`
     tomado a lo largo, unos `3 cm` más con el bastidor de `1,0 m`, así que cabe en los `3,8 m`. Dentro de una
     calle le quedan `12–16 cm` por lado en `16,9 m` de fondo, y necesita horquillas de `1.200 mm`.
     La flota de taller queda en `6` Al + `6` Fe, con la toma y el depósito de la ficha del
     MiR1200 y el AGV de aluminio que devuelve los vacíos a `OP-IN`
     ([tráfico](intralogistica-automatizada.md#encaje-de-la-manutención-en-u-45)).
  2. *Contingencia en cortes de `24–48 h`:* los `327–654` vacíos sin recogida
     llenan lo que quede libre del carril y, si está lleno, caben todos en los
     **huecos `5N`** que libera el consumo durante el corte, otros `327–654`
     ([comprobación](../scripts/simulacion/comprobar_salvaguardas_retractiles_u45.py),
     `salvaguardas-retractiles-u45.json`). En el corte la retráctil de `ALM-ENT`
     no carga más, porque ubica un vacío en lugar de cada lleno que no llega. En la
     recuperación trabaja al `80,4 %` con las `15` citas diarias a `26`
     bastidores, y al ritmo de las dos puertas (`21,6`) se satura. Por eso, **tras un
     corte un camión entra cuando su carga cabe en las `56` posiciones de llenos, que
     se vacían a `390` bastidores al día**. Con esa regla la reserva adoptada cubre
     sin pérdida un corte de `48 h` con camiones retenidos en `S4`, y en el peor momento
     quedan aún `5` bastidores de tapa, una hora de consumo. La cola se absorbe en `288 h`, `12` jornadas, menos de las `15`
     que separan dos cortes. Repartir los camiones por igual desde el primero dejaba
     sin material a la tapa. Los AGV pueden devolver a la vez los vacíos guardados
     en `5N`. Con tiempos humanos un `25 %` mayores se satura incluso con `15`.
     Por eso, **durante la recuperación una de las tres retráctiles de `ALM-PT` trabaja
     en `ALM-ENT` dos horas por turno, con su conductor**, en dos tramos fuera de sus
     pausas. Así `ALM-ENT` queda al `80,8 %` y `ALM-PT` al `82,6 %` como mucho, sin
     más personal ni equipos. A cambio, el p95 de espera en `ALM-PT` sube de `0,2–4,5 min` a
     `7–15 min`, con un máximo de `1,1 h`; en `ALM-ENT` es de `7–31 min`, con un máximo de `1,4 h` (`#/retractiles/recuperacion_citas_normales_completas`,
     `1+3_con_respaldo_y_apoyo`).
  3. *Conductores residuales y requisitos:* el intercambio completo `1:1` satura a
     dos conductores en `S4`, por lo que se activa el
     [**3.º conductor residual**](dimensionado-plantilla.md#dos-frente-a-tres-conductores)
     (`+20.400 €` de contrapesada y `+117.322,80 €/año` en nómina, más económico y
     versátil que `2+3`). En compra y seguridad se exige
     placa de carga y apilabilidad certificada (`1` altura en suelo hasta certificar;
     `≤ 3` alturas según [NTP 1112](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/32-serie-ntp-numeros-1101-a-1135-ano-2018/ntp-1.112-seguridad-en-el-almacenamiento-de-materiales-mediante-paletizado-y-apilado-sobre-el-suelo);
     prohibido mover pilas de `3–5` bastidores como bloque con horquilla salvo
     diseño certificado según [HSE HSG246](https://www.hse.gov.uk/pubns/books/hsg246.htm)),
     retirada contractual `1:1` e interfaz AGV–`OP-IN` segregada de peatones. El
     diseño, la tara y la placa del bastidor de preforma siguen pendientes del
     fabricante.
- *Cruces y limpieza:* evita cruzar `TRUNK-DIV-W` con vacíos procedentes de
  `OP-OUT`, y exige segregar físicamente y señalizar la zona de vacíos
  (inspección y acondicionamiento) respecto al producto terminado limpio. El DES
  de muelles ya recibe por la salida los vacíos del cliente.

### Jornada punta del frente oeste U-45-COM

El [DES de muelles](../scripts/simulacion/dimensionar_muelles_des_u45.py)
evalúa la recepción y la expedición bajo el programa `V300000` con
`15 IN + 15 OUT` citas por jornada. Usa `24` réplicas independientes de
`235` jornadas productivas consecutivas y `5` de calentamiento, con semilla `20261209`
y las mismas llegadas y servicios entre variantes de dotación. El [cribado
determinista](../scripts/distribucion_planta/comprobar_jornada_muelles_u45.py)
es la referencia para verificar la jornada nominal de `1 IN + 1 OUT`.

**Horario de camiones.** Los muelles siguen la semana de producción, de domingo
a las 22 h a viernes a las 22 h, con las citas repartidas en las 24 h. El minuto
0 de cada jornada son las 22 h, hora de la primera cita de entrada. La
recepción nocturna y la del domingo tienen precedentes en el sector, pero no son
lo más habitual en los horarios publicados que se han consultado:

- *A favor.* [Škoda](https://www.dean-international.com/cs?Itemid=1000000000000&catid=39&format=&id=88&option=com_dropfiles&task=frontfile.download)
  abre la recepción central de camiones de Mladá Boleslav y Vrchlabí de domingo
  a las 22 h a viernes a las 22 h (reglas para transportistas, v. 1.5, 2024,
  p. 9, en copia de un transportista). Cada punto de descarga puede tener su
  propio horario. [Tenneco Kecskemét](https://tspinfo.tenneco.com/SupplierManual/20111214_Logistikrichtlinie_Tenneco_Englisch.pdf)
  recibe piezas compradas desde el domingo a las 22 h y sin interrupción hasta
  el sábado a las 6 h (2011, p. 35). [ZF Hannover](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=616)
  abre 24 h de lunes a viernes.
- *En contra.* La recepción de fundición de [ZF Passau](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=667)
  abre de 6 a 22 h, y [HATZ](https://einkauf.hatz-diesel.de/images/Lieferantendokumente/Supply_Chain_Lastenheft_der_Motorenfabrik_Hatz_GmbH__CoKG.pdf),
  fabricante de motores, solo de día.
- *Condición.* Proveedores y transportistas deben aceptar las citas nocturnas.
  No se ha encontrado el horario oficial de recepción de ninguna planta española.
  [Alemania](https://www.gesetze-im-internet.de/stvo_2013/__30.html) restringe el
  tráfico pesado los domingos hasta las 22 h, así que un camión que venga de
  allí no llegaría a la primera cita de la semana.

La playa permite una maniobra simultánea y da prioridad a las salidas. Se
ensayan `2` y `4` posiciones físicas de `20 × 4 m`. Cuando están llenas,
un camión sin acceso directo a puerta queda en retención externa y vuelve
a solicitar entrada cada `10 min`. La espera conserva la hora original.
La retención representa una política de portería y reprogramación que exige
un punto habilitado o control en origen. El puesto de garita que la aplicaría se
valora en los [costes complementarios](costes-fabricacion.md#costes-complementarios-del-cierre). El almacenamiento de preformas y
producto terminado conserva sus propias cotas de acopio y debe verificar
la superficie útil de transferencia en el detalle.

La bolsa polivalente de tres operarios por turno cubre ambos frentes, con
pausas escalonadas de `20 min` y prioridad a la carga y descarga. La campaña
añade `S-01/S-02` tras cada camión de salida como trabajo separado del tráiler y
aplica la carga de residuos y la bolsa de apoyo de la [intralogística
automatizada](intralogistica-automatizada.md). La avería cierra la puerta a
nuevas entradas. Si ya hay un camión atracado, la reparación empieza al
completar su servicio y liberar la puerta.

Cada camión descarga y carga sus `22` bastidores: `70 min` en las entradas y
`46 min` en las salidas, más preparación y cierre
([origen de los tiempos](dimensionado-plantilla.md#dos-frente-a-tres-conductores)).
El caso normal `S1` usa desviación de cita de `12 min` y `CV = 0,15` en ese
servicio. `S2` añade incidencias de tráfico (retraso de
`30–90 min` en el `25 %`, media de `1,5` camiones sin cita por jornada y
`CV = 0,25`). `S3` ensaya averías prolongadas (`4 h` de reparación media
y un intervalo medio de `30` jornadas por puerta). `S4` combina incidencias
con servicio un `15 %` más largo, maniobras de `10 min` y disponibilidad de
puerta del `98 %`. Las distribuciones son hipótesis de estudio. Los
precedentes justifican el método; los registros reales de portería, báscula y
SGA para calibrarlo no existen en fase académica y quedan fuera del alcance
digital del TFG. [Gattuso y Cassone](https://doi.org/10.1016/j.sbspro.2012.09.773) · [Neagoe et al.](https://vbn.aau.dk/ws/portalfiles/portal/332159430/136036_Modelling_the_supply_chain_impact_of_a_digital_terminal_appointment_systems.pdf)

Se propone **`2 IN + 2 OUT`** para el estudio y su valoración en `4.1`
(`data/distribucion-planta/resultados/dimensionado-muelles-des-u45.json`,
`/escenarios_estocasticos` y `/escenarios_estocasticos_4_plazas`):

- **Una sola puerta no basta.** En la entrada, las `15` visitas diarias ocuparían
  más de una jornada completa
  (`/entradas_repositorio/ocupacion_puerta_unica_pct`). Con una en la salida, el
  72 % de las visitas de `S4` se desvía y la cola no se recupera.
- **Con `2+2`** la espera media en `S4` es de `6,7 min`, con un p95 de `36,2 min`.
  Se desvía el `0,44 %` de las visitas con dos plazas de espera y el `0,0006 %`
  con cuatro. En `S1` y `S3` la espera media no llega a `1 min`.
- **`3+3`** baja la espera media a `2,8 min`, sin una necesidad que lo justifique.

En `S4`, el `40 %` de las jornadas termina a las 22 h con alguna visita citada sin
salir, porque la carga de vacíos alarga las entradas. Incluye tráileres en
servicio o llegadas tardías: la cola elegible a esa hora aparece en el `2,6 %` de
las jornadas. La parada aislada de una puerta de `IN` o `OUT` durante `8 h` deja la
otra del mismo flujo en servicio.

El cribado cinemático de salidas coloca dos ejes separados `6,0 m` en cada frente de
`12,0 m`. Con tres vehículos atracados y dos esperas ocupadas, el giro hacia
el sur de las puertas al norte de cada pareja usa `3,0 m` de avance alineado,
alcanza `31,59 m` de fondo en la playa de `32 m` y deja `2,27 m` al vehículo
contiguo. El [plano AutoTURN de I-12](../data/emplazamiento/resultados/tarancon-autoturn-piloto.dwg)
contiene el giro al sur desde los cuatro muelles y su prolongación hasta el
interior del lindero de calle París. El tramo AutoTURN es el bloque de
maniobra junto al muelle. La prolongación está dibujada como polilínea auxiliar.
La tabla mide ambos en las coordenadas del escenario convencional, trasladando
los paneles EMS y dúo-tráiler `390 m` y `780 m` al oeste respectivamente.

| Salida | Fondo del bloque AutoTURN (m) | Fondo del corredor prolongado (m) | Distancia mínima del corredor a las cuatro esperas (m) | Distancia mínima del corredor al PCI oeste (m) |
| --- | ---: | ---: | ---: | ---: |
| `OUT-1` · MdF 2016 ES (`9782` / `10E36`) | 31,883 | 31,950 | 24,331 | 17,550 |
| `OUT-2` · MdF 2016 ES (`A53F` / `10E42`) | 34,883 | 34,950 | 21,341 | 14,550 |
| `IN-1` · MdF 2016 ES (`AB03` / `10E4F`) | 31,883 | 31,950 | 24,339 | 17,550 |
| `IN-2` · MdF 2016 ES (`B19C` / `10E5C`) | 34,883 | 34,950 | 21,340 | 14,550 |
| `OUT-1` · Custom EMS Fliegl-Schmitz 390 (`C17F` / `10F13`) | 40,992 | 41,610 | 14,676 | 7,890 |
| `OUT-1` · Custom Duo Krone Schmitz 390 (`D856` / `10F1F`) | 48,573 | 48,050 | 8,241 | 1,450 |

El fondo se mide desde la fachada `x = -77 m`. Los convencionales
(`16,50 m`) salen con las puertas contiguas ocupadas en el ensayo. En
`OUT-2` e `IN-2` necesitan `3,0 m` de avance recto y rebasan la playa de
`32 m` del cribado. Los cuatro giros caben en el patio de `49 m` de I-12.

La variante dibujada de I-12 sitúa el patio de `49 m` en
`x = [-126; -77] m`, la recta oeste del PCI en `x = [-132,5; -126,5] m`
y las cuatro esperas en paralelo al lindero inclinado. El vial perimetral
(`1135A` y `1135B` en el panel convencional) tiene `6,0 m` en recta
y cuatro curvas de radios `5,3/12,5 m` con `7,2 m` libres. El anillo queda
dentro de la parcela y sin invadir nave, ampliación ni esperas. Comparte
`4,13 m²` de pavimento con el patio en la esquina suroeste, fuera de los
seis corredores de salida. En la maniobra junto al muelle, el
`EMS de 25,25 m` deja `8,008 m` al borde del patio y el `dúo-tráiler de
32,10 m`, `0,427 m`. El margen mínimo en `x` entre el bloque del
dúo-tráiler y la banda oeste de PCI es `0,927 m`. El conjunto de
maniobra y prolongación alcanza `41,610 m` para el EMS y `48,573 m`
para el dúo-tráiler. Los seis corredores prolongados cruzan el tramo **sur**
del vial PCI (`y = [-41,6; -35,6] m`), cuya coordinación operativa en obra/uso
real queda fuera del alcance digital del TFG. Las llegadas de EMS y dúo-tráiler se
estudian en ventana exclusiva; los vehículos contiguos de los paneles de
AutoTURN sirven de contraste geométrico.

El DWG conserva el acceso interior convencional en AutoTURN
(`U45_AT_ACCESO_CONV`) y el ensayo exploratorio de retroceso en `OUT-2`
(`U45_AT_ATRAQUE_OUT2_CONV`). Las capas `U45_CIN_*` contienen ensayos
cinemáticos de apoyo con el articulado de `16,49 × 2,55 m`:

- El acceso interior (`11368`) queda dentro de la parcela y cruza el
  PCI sur en `15,49 m²`. La interfaz de `2,55 m` de ancho (`11416`)
  prolonga el extremo del barrido hasta el lindero. Para enlazar con
  calle París faltan bordillos, ancho, rasantes y geometría del entronque.
- Los cuatro retrocesos (`11369`–`1136C`) llegan alineados desde una
  pose prealineada. Ocupan hasta `32,58 m` de fondo, dejan al menos `2,59 m`
  a los camiones atracados contiguos y quedan fuera del PCI. Falta enlazar
  esa pose con la llegada desde el vial exterior.
- Las salidas (`1136D`–`11370`) y las entradas recalculadas
  (`11401`–`11404`) libran las plazas vecinas ocupadas. En las entradas
  la separación mínima a la caja de una plaza vecina es `6,355 m` en
  `E1` y `0,616 m` en `E2`–`E4`. Las cuatro entradas cruzan el
  PCI oeste (`20,74–27,83 m²`), al igual que las salidas de `E1`–`E3`.
  Cada plaza puede ocuparse y liberarse con las otras tres ocupadas.
  La capacidad geométrica de cuatro esperas del DES se conserva.

El panel convencional dibuja la acera de salida de los muelles y su paso
sobre el PCI sur (`11409`), las zonas de resguardo de ambos cruces y el
enlace este de `2,50 m` hasta la fachada sur de `SUP-08-PB` (`11407`).
Ese enlace deja `14,50 m` al área de catering y llega a fachada sin
presuponer un hueco de acceso. La acera requiere coordinar el despiece de
las plazas y el hueco de entrada. Si ocupa un módulo adicional de la
primera fila, la banda conserva `273` plazas y `9` PMR. Los márgenes dependen
del [turno y la flota](#encaje-de-la-plantilla-ampliada). Para conservar las `274` del cribado
puede recuperarse un módulo en el margen longitudinal de las filas
restantes, sujeto al replanteo de los pasos protegidos.

Los cuatro muelles tienen un foso de estudio de `2,00 × 2,50 m`, un
labio de `0,40 m`, zonas de retención dibujadas (`1140C`–`1140F`) y
pares de guías de `3,00 m` a `5,00 m` del tope. La separación
`2,625 m` se mide como luz libre entre guías. El primer eje de referencia
del semirremolque queda a `5,61 m` del tope en posición atracada, dentro
del tramo longitudinal de la guía. Una rampa de `2,50 m` al `12,5 %`
salva teóricamente `0,31 m` en altura. La selección de la rampa y la
retención se verifica con la altura de caja, la sección real y el ancho
exterior de neumáticos durante la maniobra.

Las reservas `H1`–`H3` (`11410`, `11412`, `11414`) alojan una
huella de `16,49 × 3,00 m` dentro de la parcela y a `2,00 m` del PCI.
La comprobación de solapes confirma espacio para detenerse. Las reservas
son de estudio porque falta verificar su conexión con cada trayectoria:
`H2` queda fuera de varios corredores de salida y `H3` solo se
superpone al corredor de entrada de `E2`. Se requiere una ruta hasta el
punto de detención de cada cruce antes de implantar el paso alternado con
prioridad de bomberos. El vial queda libre de espera y estacionamiento.

El estudio del TFG queda cerrado para el dimensionado de los cuatro
muelles, las cuatro esperas y el contraste geométrico interior de I-12.
La implantación real requiere verificar la continuidad de las maniobras
desde calle París, la disponibilidad del PCI en los cruces y el detalle
constructivo del acceso peatonal y de los equipos de muelle.
[Cribado geométrico](../scripts/distribucion_planta/comprobar_maniobras_u45.py) ·
[Valoración del patio de 49 m](costes-fabricacion.md#patio-oeste-y-vial-pci-de-i-12) ·
[NTP 1076 del INSST](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/31-serie-ntp-numeros-1066-a-1101-ano-2016/ntp-1.076-muelles-de-carga-y-descarga-seguridad)

### Reserva espacial de CUL-01

Módulo de estudio **`8×8 m = 64 m²`** (cuerpo `5×4 m`, bandas `1,5/2,0 m`, sin
marca).

### Traspasos entre amarres de CUL-01

Cada enlace agrupa hasta `4` culatas (`56,8–62,6 kg`, manipulación asistida):

| Traspaso | Recogida tras | Entrega para | Superficies protegidas |
| --- | --- | --- | --- |
| `CUL-BRUTO → CUL-A` | `CUL-01.1` | `CUL-01.2` | Plano inferior (referencia A) |
| `CUL-A → CUL-CIERRES` | `CUL-01.4` | `CUL-01.5G` | Plano inferior, caras de cierre y laterales |

A `60 s`/misión ([H-TRANS-01](dimensionado-plantilla.md#ensayos-de-servicios-y-límites-del-cierre);
[Ford Valencia](https://doi.org/10.1177/0954405411393665)), ambos enlaces suman
`75.866` misiones/año = **`2.528,9 h/año`** (`44,84 %`; `1.264,4` a `30 s` y
`5.057,7 h/año` a `120 s`), con **`3` plazas de cuna llena por extremo (`12` pz,
`19,20 m²` netos totales)** + `1` de vacías, despacho FIFO y retirada al
arrancar destino ([TU Eindhoven](https://pure.tue.nl/ws/files/1908995/573919.pdf)).

### Capacidad de CUL-01 con 44 y 45 centros

El [contraste determinista](../scripts/simulacion/contrastar_flujo_culata.py) y
VDI 3423 / DES adoptan **`45` centros dedicados (`8 + 19 + 18`)** al takt
`66,908104 s/entrada` (`37,65 h/año` de holgura estática), absorbiendo paradas
`S3` en `CUL-A` (`+0,0 %` makespan).

### Reparto local de culata y contraste sin averías (44 y 45 centros en I-45 y U-45)

Con `4` pares locales y `2` entre esperas (`26` directos), se distinguen dos
registros SQLite:

- **Ensayo local inicial (`buscar_contexto.py --leer data/distribucion-planta/resultados/reparto-local-culata.json --pointer /casos_reparto_local`):**
  con `45` centros, `I-45_45` y `U-45_45` completan **`7.000/7.000`** salidas sin
  bloqueo (`44` centros deja `I-45_44` en `6.998/7.000`).
- **Revalidación sobre `U-45-COM` compactado (`buscar_contexto.py --leer data/distribucion-planta/resultados/encaje-comercial.json --pointer /layouts/U-45/revalidacion_local_cul01`):**
  con distancias del redibujo y `comprobar=True` (`6` pares `(1,1,1,1)`),
  registra **`6.999/7.000` salidas (`deficit = 1`, `variacion_wip = 1`, `WIP
  52–58`)**, **`0` bloqueos**, util. máx. `84,22 %` y vaciado `9.000/9.000`.

#### Circuito de portapiezas de CUL-01

Cada enlace usa `8` cunas identificadas (`4` vacías en origen y `4` en
`BASE-MAN-CUL`), priorizando retorno acoplado (`<= 4` vacías en base, `9,60 m²`
netos `<= 24 m²`; `1.750` acoplados y `0` independientes en la revalidación de
`encaje-comercial.json`); la verificación física del acceso en base y del
tráfico con averías en pasillo queda fuera del alcance digital del TFG.

### Parada puntual en CUL-A

Parada de `2.687,067 s` tras `1.800` intervalos sobre el primer puesto `CUL-A`
que está cortando en ese instante (`CUL-A-A_1_0` en I, `CUL-A-N_4_0` en U;
`buscar_contexto.py --leer data/distribucion-planta/resultados/parada-cul-a.json
--pointer /casos`). Con `44` y `45` centros el saldo al cierre queda entre `−1`
y `0`, con un déficit máximo de `4` a `5` piezas. Esta parada ya no distingue
`44` de `45`; **`8 + 19 + 18`** se apoya en la reserva `N-1` validada por DES.

### Capacidad de lavado, control y auditoría de culata

En [lavado y liberación](rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata)
(`303.461` entradas, `5.640 h/año`): **`4` cámaras `CUL-03`** (`230 s`,
`85,94 %`) y **`12` puestos `CUL-04`** (`675 s`, `84,07 %` nom. / `98,91 %` a
`f = 0,85`). `EcoCflex 3L` (`500 mm`) queda descartada frente a `566,9 mm`;
`MWX600` admite la caja ([inventario](inventario-equipos-comerciales.md)).

#### Carga de laboratorio para el estudio

El [análisis de `SUP-03`](../scripts/plantilla/analizar_metodo_humano_sup03.py)
(`buscar_contexto.py --leer data/fabricacion/resultados/metodo-humano-sup03.json --pointer /laboratorio_sup03`)
evalúa `3` turnos (`4.794 h/año` a `A = 0,85`) con extracción segregada `EXT-AL`
y `EXT-FE` (`VDA 19.1 / ISO 16232`, blanco `<= 10 %`): **`1` CMM compartida**
(`3.540,5 h/año`, `73,85 %`; `1.264,4 h` TAP + `1.264,5 h` CUL + `1.011,6 h` CIG),
`1` rugosímetro (`404,7 h`), `1` `EXT-AL` (`506,6 h` con `4` `CUL-03`), `1`
`EXT-FE` (`337,3 h`) y `1` metalografía (`304,0 h`), cubiertos por **`1`
técnico/turno (`2.797,9 h/año`, `58,36 %`)**.

En `EXT-FE`, `PC-CIG-7` toma una pieza por lote de 300 entre las tres
lavadoras `OP-120`. Muestrear además cada lavadora, como en `CUL-03`, podría
añadir hasta dos muestras al año sobre la misma cabina y el mismo técnico por turno.

**Primera pieza buena en la apertura del domingo (`22:00`).** Sobre las `4.794 h/año`
efectivas, la CMM conserva `1.253,5 h/año` libres (`26,15 %`) y el técnico dispone
del `15 %` de reserva para blancos, arranques y calibraciones sobre las `2.432,96 h/año`
periódicas (`364,9 h/año` en `metodo-humano-sup03.json#/laboratorio_sup03/carga_humana_total`,
con `41,64 %` libre total). En las `53` aperturas anuales, medir en CMM una primera pieza por
familia (`300 + 300 + 240 s = 14 min` de CMM y `5,7 min` de técnico por apertura)
consume solo `12,4 h/año` de CMM (`74,11 %` total) y `5,0 h/año` de técnico. En
cambio, pasar por la única CMM la primera pieza simultánea de las `64` máquinas
CNC al abrir requeriría `4,5–5,0 h` y bloquearía el arranque. Por ello, el
arranque por máquina se libera con verificación en puesto (calibres/utillajes de
`CUL-04`, `TAP-04`, `OP-140` y control en máquina), mientras `SUP-03` ejecuta las
primeras piezas de apertura por familia/etapa crítica (`3–6` piezas, `14–28 min`
de CMM) y atiende con prioridad las verificaciones tras cambio de herramienta o
avería ([calidad del proceso](rutas-fabricacion.md#capacidad-de-proceso-primera-pieza-buena-y-contención)).
La secuencia exacta minuto a minuto con los blancos diarios de `EXT-AL` y `EXT-FE`
y la llegada de las primeras muestras queda pendiente de definir en el plan de control.

#### Retención de auditorías

Correspondencia de recintos (`Q-CUL` ↔ `CUL-04`; `Q-TAP` ↔ `Q-TAP-2/3`,
`Q-TAP-1` en `Q-REC-AL`, `REJ-TAP` junto a `TAP-02`; `Q-CIG-FIN` ↔ `Q3/PC-CIG-8`,
`Q1` en `Q-REC-FE`, `PC-CIG-6/7` en `Q-CIG-90/120`; [piloto](criterio-modelado-evaluacion.md#averías-con-lavado-dedicado)
con `13` muestras en cola total / `9` en CMM): con bastidores de `12` pz (`1,20 ×
1,00 m`) y `0,10 m` de holgura entre ellos, `Q-CUL` (`4 × 7,5 m`, `6` huecos)
cubre `63` pz (`6` bast.) y `Q-CIG-FIN` (`4 × 7,5 m = 30,0 m²`, `5,50 m` Al/Fe)
cubre `62` pz (`6` bast.). Muestrear `OP-120` por unidad exigiría segregar en
`Q-CIG-120`. Sin hueco para el lote, Calidad bloquea la liberación.

`Q-TAP` (`4 × 5 m`) alcanza `72` pz en `A996_base` y `67` en `A980_ZF`, `6`
bastidores en ambos casos. Una fila solo admite `4` con esa holgura. El
[encaje](../scripts/distribucion_planta/calcular_encaje_comercial.py) sitúa los
`6` (`72` pz) dentro del recinto: `4` con retirada frontal desde `BR-AL2S`
(al este, `x = 98,6–99,8`, `y = 5,0–9,3`) y `2` desde `TRUNK-S-AL` (al sur,
`x = 95,8–97,9`, `y = 5,0–6,2`). Cada uno sale sin mover otro ni atravesar otro
recinto. Faltan la anchura de maniobra del equipo y la regla de parada en esos
pasillos (`--pointer /retencion_q_tap`). El piloto solo
ensaya una avería de la CMM de `45 min`: una parada mucho más larga podría llenar
los `6` bastidores y bloquear la descarga de tapa.

## Entradas de dimensionamiento para el cigüeñal

Los `29` puestos base + `OP-95` + `OP-20-RES` (`ruta-tiempos-ciguenal.json`,
`mecanica-ciguenal.json`; [recursos](rutas-fabricacion.md#tiempos-reproducibles-recursos-compartidos-y-sensibilidad))
fijan: `OP-20` al `82,50 %` (+ `OP-20-RES`), turn-mill `OP-30–50` al `80,63 %`,
`OP-95` condicional solo si `PC-CIG-6` da `Ra > 0,25 µm` en cota; envolvente
`726,70 × 152 × 160 mm` (`27,69 kg` / forja `30,413 kg`, volteos `Ø160` y
`Ø248 mm`); segregación física ferrosa/CBN/inducción y cunas no abrasivas tras
`OP-90`; `OP-80` en cestas de `36` pz (`5.040 s/cesta` + `0,6 s/pz`) y `OP-130`
(`<= 15,0 g·mm/plano`, `Ø8–Ø12 mm` en contrapesos, ligamento `>= 8 mm`).

## Forma del flujo y orientación (`U-45-COM` frente a `I-45-COM`)

Orientación ligada a [parcelas](definicion-emplazamiento.md#cuatro-alternativas-de-implantación-u-45-com);
huecos Norte en oficinas/comedor para luz difusa
([IDAE, §4.2.4, pp. 40–41](https://www.idae.es/sites/default/files/documentos/publicaciones_idae/documentos_10055_gt_aprovechamiento_luz_natural_05_c7e314e8.pdf)).

### Parque de partida para el inventario comercial

Parque aprobado (**VDI 3423 + DES**, `66,908104 s/entrada`): **`45` `CUL-01`
(`8+19+18`)**, **`4` `CUL-03`**, **`5` `TAP-01 E1` ATC** (`320 m²`), **`1`
`OP-20`** (+ `OP-20-RES`), **`3` `OP-60/110`**, **`4` `OP-90`** y **`2`
`OP-130`** (**`116` puestos base (`87` Al + `29` Fe) + `OP-95` + `OP-20-RES`** y
bandas `RES-*` `422,53 m²`; programa `14.323,72 m²` netos PB / `15.763,72 m²`
constr.), con `Komatsu GPM320`, **`5N/5N · 3,60 m`** (`ALM-PT` `3.956,04 m²`,
`ALM-ENT` `1.204,16 m²`), `4` plazas (`48` pz) en `WIP-CIG-1` y `WIP-CIG-2B`
(`60 min`, `3` cestas = `108` pz en `40 m²`).

- **Elevación de fresa en `OP-30/40/50` (encaje en `U-45-COM`):** las cuatro `GPM320` ocupan el bloque `39,2 × 8,68 m` (`x = 79,6–118,8 m`, `y = 101,5–110,18 m`), lindando al sur con el troncal `TRUNK-CIG-M` (`6,0 m`). Se prevén **dos plumas giratorias de columna de `250 kg` con polipasto eléctrico**, una por cada par de máquinas (`19,6 m` por par), con la columna en el pasillo intermedio de `3,0 m` entre cuerpos (`1,5 + 1,5 m`). Desde la línea media de profundidad (`y = 105,84 m`), el alcance horizontal hasta el **centro geométrico** de cada máquina es de `4,90 m` (`≤ 5,0 m` del brazo consultado), pero **no demuestra alcance hasta los dos husillos** de la `GPM320` (pendiente del plano de máquina del fabricante) y el brazo de `5,0 m` sobresaldría `0,66 m` sobre `TRUNK-CIG-M` (`4,34 m` al borde sur) al girar hacia el pasillo, por lo que se exige **tope mecánico de giro o retranqueo de columna `≥ 0,66 m` al norte** y comprobar la huella del pie de columna. Como la `GPM320` mide `3,05 m` de alto y el brazo del [modelo Vetter de 5,0 m](https://www.ttools-shop.de/produkt/vetter-krantechnik-250kg-50m-saeulenschwenkkran-ps-verbundanker-system-elektrokettenzug/) queda a `2,5 m`, se requiere columna más alta o acceso frontal a la puerta de cambio de fresa. El anclaje químico sin zapata exige hormigón `C20/25` de al menos `170 mm`, requisito trasladado al proyecto de solera (espesor aún no definido).

### Intralogística, unidades de transferencia y encaje comercial compactado

Puertos en pasillos `>= 4,2 m` y pasos `2,00 m` almacén–playa (`S-01`, `S-02`).
Unidades: **bastidor** (`12` pz, `1,20 × 1,00 m`, `25.289` ent. / `25.000`
sal./año/fam.; cigüeñal `332,26 / ~365 kg`), **bandeja/cuna** (`4` pz, `75.866`
viajes/año/fam., manipulación asistida `RD 487/1997`), **cesta térmica** (`36`
pz, `8.430` viajes/año, `~1.095 kg`) y **contenedor viruta/lodo** (`500 kg`:
`883` / `123` / `1.654` para `441,02` / `61,15` / `826,78 t/año`).

Resumen del redibujo compactado (`buscar_contexto.py --leer data/distribucion-planta/resultados/encaje-comercial.json --pointer /programa_comercial`,
`--pointer /layouts/U-45` y `--pointer /layouts/I-45`):

- **`U-45-COM` (`193,0 × 125,2 m`, `24.163,60 m²` PB / `25.603,60 m²` constr.):**
  frente Oeste común (`12,0 m` ext., `42,0/50,0 m` int.), `OP-70 ↔ OP-90 = 6,00 m`,
  sep. Al/Fe `5,00 m`, `8` cruces (`CR-U-COM-01..08`), `TRUNK-DIV-W` (`66,6 m`,
  `42,4 m` fondo de saco), `0` fondos de saco en `BR-*`, `43.144,57 km/año` ida,
  caja exterior `44.151,20 / 46.079,20 m²` (`P_S = 44/52 m`) y revalidación
  `CUL-01` (`comprobar=True`, `(1,1,1,1)`: `6.999/7.000`, `WIP 52–58`, bloq. `0`,
  util. máx. `84,22 %`).
- **`I-45-COM` (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²` constr.):**
  muelles desacoplados (`42,0 m` O / `12,0 m` E), `OP-70 ↔ OP-90 = 34,56 m`, `6`
  cruces, `TRUNK-E-INT` (`37,5 m` + bolsa `19,5×16,0 m`), `40.731,52 km/año` ida
  y caja exterior `49.408,32 / 51.717,12 m²` (`P_S = 41/49 m`).

Retráctil `7,2 m` cribada con `BT Reflex RRE200H` en
[estanterías y manutención](inventario-equipos-comerciales.md#estanterías-y-manutención).

### Decisión de configuración interior de referencia (I-45 comercial frente a U-45 comercial)

Integrando `encaje-comercial.json` ([plano HTML](../data/distribucion-planta/resultados/encaje-comercial.html))
con [`contraste-manutencion-comercial-iu.json`](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)
(`--pointer /comparativa_resumen_iu` en la copia del almacén del commit `e183a78`).
La comparación con `I-45` y con el parque `U-50` es un registro cerrado, calculado
con `15 s` de recogida y de depósito; el contraste vigente cubre solo `U-45` y, con
los tiempos de ficha de los AGV de taller, pide `4+5+1 + 6` = `16` pares
(`#/layouts/U-45/flota_total_con_cul01_local`).

| Criterio (`5N/5N · 3,60 m · E1 · 1 OP-20 + res.`) | `I-45` comercial (antecedente) | `U-45` comercial (referencia) | Lectura comparativa |
| --- | --- | --- | --- |
| **(a) Flota total** | `2+4+1 + 6` = **`13` pares** (`Al 84,22 %`, `Fe 65,40 %`; mín. `12` sin bloq.) | `3+3+1 + 6` = **`13` pares** (`Al 61,88 %`, `Fe 83,42 %`; mín. `12` sin bloq.) | Paridad (`13` base, `12` mín.); reparto `61,88 / 83,42 %` valida `U-45` |
| **(b) Distancias y estabilidad** | **`40.731,52 km/año`** ida (`81.463,04` i+v); vuelta `9,29..15,98 h` (`saldo 0`); `G-07` `0,00 h` | `43.144,57 km/año` ida (`86.289,14` i+v, `+5,92 %`); vuelta `9,29..26,02 h`; `WIP-CIG-1` `36 <= 48`; `G-07` `0,00 h` | La I recorre `2.413,05 km/año` menos de ida; ambas sin bloqueo |
| **(c) Seguridad, cruces y muelles** | `OP-70 ↔ OP-90 = 34,56 m`; `6` cruces (`CR-I-COM-01..06`); muelles desacoplados (`42,0 O / 12,0 E`); bolsa `19,5×16,0 m` | `OP-70 ↔ OP-90 = 6,00 m`; `8` cruces (`CR-U-COM-01..08`); frente O común (`12,0/12,0 m`, `5,0 m` div.); `TRUNK-DIV-W` `66,6 m` (`42,4 m` saco) | La I separa más `OP-70/90`, tiene menos cruces y desacopla muelles |
| **(d) Huella y parcela** | Menor huella de nave | Menor caja exterior de cribado | El frente común reduce la parcela a buscar |

Se adopta **`U-45` comercial** como **configuración interior de referencia**
por el flujo en U y el frente logístico único al oeste; **`I-45` comercial**
queda como antecedente comparado (`521,71 m²` menos PB que `U-50`; `535,71 m²`
antes de ampliar `Q-CIG-FIN`). La [ficha de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial)
fija la caja de cribado y [definición del emplazamiento](definicion-emplazamiento.md#cuatro-alternativas-de-implantación-u-45-com)
las cuatro alternativas elegidas.

**Condiciones `5N`/aéreo:** subir a `5N` exige holguras
`Y3` (`100/125 mm`, `UNE-EN 15620:2022`), segundo orden (`UNE-EN 15512:2021+A1:2024`),
inspección `PRSES` `<= 12 meses` (`UNE-EN 15635:2010`), `Ast` y PCI (`RD
164/2025`), y cualquier monorraíl/pórtico ([referencia](https://www.youtube.com/watch?v=ZkQfKeqALyE))
se sujeta a `UNE-EN 619:2022`, `UNE-EN ISO 14122-1/2/3:2017`, `RD 1215/1997` y
`RD 164/2025`.

### Marco normativo verificado y pendientes

Resumen agrupado (desglose cláusula a cláusula en
`data/distribucion-planta/fuentes/normativa-implantacion-iu.json` bajo
`#/fuentes_boe_insst_verificadas`, `#/fuentes_une_verificadas` y
`#/normas_pendientes_acceso_integro`):

| Ámbito normativo | Normas y fuentes verificadas | Cláusulas clave y aspectos pendientes |
| --- | --- | --- |
| PCI y sectorización | `RD 164/2025` (`BOE-A-2025-7190`, art. 4); `CTE DB-SI` (`SI 1`, `SI 3`, 04/03/2025) | `SUP-08` (`2.400 m² > 250 m²`) sector independiente; office `P <= 20 kW`; `2` escaleras (`h <= 14 m`). Pendientes: carga de fuego, rociadores (`OP-70/90`, `SUP-05-06`), comedor y cálculo `SI 3-4` |
| Seguridad, ergonomía y equipos | `RD 486/1997` + INSST; `CTE DB-SUA` (`1/9`); `RD 487/1997`; `RD 681/2003` + `BASEQUIM 031`; `RD 1215/1997` | Puertas `>= 0,80 m`, pasillos `>= 1,00 m`, segregación peatón–vehículo (`1,5/4,2/5,0 m`), botiquín `20 m²`, ratios INSST y `SUA 9` (`Ø 1,50 m`, cabina `UNE-EN 81-70` pend.); ayuda mecánica (`15/20/25 kg`) obligatoria en cigüeñal/bandejas/bastidores/cestas y preventiva en culatas; extracción/ATEX condicional; mantenimiento en parada (`5×4 m`) |
| Estanterías, manutención y accesos | `UNE-EN 15620:2022`; `15635:2010`; `15512:2021+A1:2024`; `619:2022`; `1398:2010`; `ISO 14122-1/2/3:2017` | `X3–X6 = 75 mm`, `Y3 = 100/125 mm`, `Z1 >= 100 mm`, `Ast + >= 200 mm`, doble sentido `>= 3,30 m`; segundo orden (`φ_uls >= 1/500`, `Qph`, impacto `2,5/1,25 kN`, losa); `PRSES` e inspección `<= 12 meses`; transportadores `<= 0,2 m/s`; rampas `<= 12,5 %`; pasarelas (`h >= 2.100 mm`, barandilla `1.100 mm`) |
| Limpieza técnica | **`ISO 16232:2018`** (pendiente texto íntegro) + `VDA 19.1` (§4.2.1/§5) | Vista previa verificada (blanco `<= 10 %`); `VDA 19.1` no exige sala `ISO 14644` si el blanco cumple; separación Al/Fe en `SUP-03` como hipótesis preventiva hasta cotejo íntegro |

## Orden de desarrollo y estudio económico

Marco económico en [costes de fabricación](costes-fabricacion.md) (sin cerrar
importes aquí; gastos compartidos por uso).

## Plazas de espera con lavado dedicado

En el [piloto integrado](criterio-modelado-evaluacion.md#averías-con-lavado-dedicado),
las `23` esperas finitas respetan su tope (`13` lo alcanzan: `WIP-CUL-1` `8/24`,
`WIP-TAP-1` `24/24`, `WIP-CIG-1` `48/48`, `WIP-CIG-2A` `36/72`, `WIP-CIG-2B`
`108/108`, `WIP-CIG-3` `8/24` y `ESP-CUL-*` `12/12` pz/extremo), igual que las
tres colas acotadas a `12` pz (`CUL-03` `12/12`, `TAP-02` `4/12` nom. / `12/12`
av., `OP-60/110` `12/12`, salida de `OP-60/110` abierta) con vaciado completo.

En el corte anual se añaden los
[cuatro límites de culata](criterio-modelado-evaluacion.md#cola-de-cul-02-y-ocupación-del-personal-directo):
soportes en la banda frontal de `CUL-01` y tres cunas más en el bloque de `WIP-CUL-1`.

## Límites fuera del alcance digital y sin consulta externa

El Bloque D cerró en digital el comedor, duchas, taquillas, aparcamiento minuto
a minuto y cuadrante de recepción y anfitriones (`bloque-d-sup08-u45.json`).
Permanecen explícitamente fuera del alcance digital del TFG (al requerir
ensayo físico, consulta a proveedores/fabricantes, texto normativo de pago o
confirmación municipal):

| Ámbito | Límite fuera del alcance digital / sin consulta externa | Efecto acotado |
| --- | --- | --- |
| Encaje operativo y pruebas físicas | Maniobras y concurrencia física peatón–equipo en cruces, verificación real de los `6` bastidores de [`Q-TAP`](#retención-de-auditorías), eventual paso de `TRUNK-DIV-W` a bolsa y pruebas FAT/SAT en nave | Reservas interiores (`OP-20-RES` y `RES-*`) mantenidas como envolvente |
| Proveedores y normas de acceso no íntegro | Central de fluidos, dotación definitiva de CMM y lotes de auditoría, adjudicación comercial de marcas, cotización OEM `CUL-03` (`566,9 mm`), compatibilidad térmica real de útiles y texto íntegro de **`ISO 16232:2018`** | Separación preventiva Al/Fe conservada en `SUP-03` |
| Nave, `SUP-08`, `5N` y confirmación municipal/PCI | Placa residual real (`RRE200H` cribada), losa y holguras `5N/5N · 3,60 m` (`UNE-EN 15620/15512/15635`), redes, ventilación, divisiones, accesibilidad constructiva, carga de fuego y sectorización `RD 164/2025`, cálculo `SI 3-4`, cabina **`UNE-EN 81-70`** y confirmación municipal | Hipótesis de retícula, cubierta (`10,0–10,5 m`) y sector `SUP-08` cerradas a nivel conceptual |

Las rutas detallan cada operación; la [definición del emplazamiento](definicion-emplazamiento.md#estado-de-la-decisión)
recoge los límites del encaje.

## Fuentes y alcance de la consulta

Referencias de envolvente en `data/distribucion-planta/fuentes/fuentes.json` y
`envolvente-nave-fuentes.json`; marco normativo (`10` BOE/CTE/INSST, `8`
UNE/EN/ISO, `ISO 16232:2018` + `VDA 19.1`) en
`data/distribucion-planta/fuentes/normativa-implantacion-iu.json`. Configuración
vigente `U-45` (y antecedente `I-45`) en
`data/distribucion-planta/resultados/encaje-comercial.json`,
[encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html)
y `data/fabricacion/resultados/contraste-manutencion-comercial-iu.json`;
dimensionado DES de muelles en
`data/distribucion-planta/resultados/dimensionado-muelles-des-u45.json`;
antecedente `3N/2N` en `encaje-espacial-iu.json` y
[esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html);
contraste de rutas en [rutas preliminares](rutas-fabricacion.md#fuentes-y-límites).
Estos documentos no modifican por sí solos la memoria.
