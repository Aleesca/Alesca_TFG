# Propuesta de organización espacial de la planta

> **Estado vigente:** **`U-45` comercial** (`193,0 × 125,2 m`, `24.163,60 m²`
> PB / `25.603,60 m²` construidos con `SUP-08`, `116` puestos base + `OP-95` +
> `OP-20-RES` + bandas `RES-*`, `5N/5N · 3,60 m` bajo `10,0–10,5 m` libres y
> `13` pares totales de manutención; `encaje-comercial.json`,
> [encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html)
> y `contraste-manutencion-comercial-iu.json`) es la
> **[configuración interior de referencia](#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)**
> por el flujo en U y el frente logístico único al oeste. **`I-45` comercial**
> (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²` constr.) queda como
> antecedente comparado; el escenario paramétrico previo (`3N/2N`, `29.250,00 m²`
> PB en `encaje-espacial-iu.json` y [esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html))
> se conserva únicamente como antecedente reproducible.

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

El extremo opuesto lleva un retrete con lavabo (no es segundo vestuario ni
reparte `SUP-08`).

#### Validación de aforos, aparatos y relevo de `SUP-08`

La [validación de `SUP-08`](../scripts/distribucion_planta/validar_sup08.py)
(`buscar_contexto.py --leer data/distribucion-planta/resultados/validacion-sup08.json --pointer /aforos_y_recintos_pb`
y `--pointer /conciliacion_relevo`) verifica los `101` operarios/turno de `U-45`
(`78` directos + `23` indirectos `<= 108`, `+7` holgura; **sin redibujo**):
relevo punta `182` (`90 %`) / `190–205` (`88–95 %`); vestuarios `216,0 <=
230,00 m²` (`349`/`373` taquillas); duchas `14` cabinas (`63,0 <= 80,00 m²`);
aseos con `12` lavabos, `9` inodoros y **`65,3 m²` con `4` urinarios en
`70H/30M` y `64,1 m²` con `3` urinarios en `50H/50M` (ambos `<= 80,00 m²`)**;
comedor `180,00 m²` cubre `115–150` comensales; `2` tornos/sentido (`1,8 min`).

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
| `CR-U-COM-01`, frente oeste | Una maniobra a la vez, con prioridad para la salida lista. La [jornada punta ensayada](#jornada-punta-del-frente-oeste-u-45-com) admite dos articulados atracados. La [hipótesis de servicio del emplazamiento](definicion-emplazamiento.md#accesos-preliminares) prevé un articulado en muelle. |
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
lotes `20 / 1.000 / 200-1.000`; reglaje culata `150 s` sobre `2.534,874 s`):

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

### Balance condicionado de la tapa

Sobre **300.000 buenas/año** (`303.461` entradas con `η = 0,9906` y reserva
`613` en [rendimiento](rendimiento-produccion.md), `5.640 h/año`, averías VDI
3423 en DES y `f = 0,85` solo en manuales), rige **`TAP-01 E1` (ATC `4`
conjuntos)**: `310,072 s` ciclo / `311,272 s` ocupación / `144,0 s` manuales,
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
ocupa `216` posiciones en `ALM-ENT` (`108+108`); una entrega de `21–22`
bastidores (`25,2–26,4 m²`) rebasa los `24 m²` de `Q-REC-AL` y exige comprobar
lotes pendientes o retener en origen.

### Jornada punta del frente oeste U-45-COM

El [ensayo de citas](../scripts/distribucion_planta/comprobar_jornada_muelles_u45.py)
prueba **15 `IN` y 15 `OUT` en 24 h** (`5` olas c/`90 min`, `55/45 min` de
servicio, `8 min` de maniobra, `108` bastidores `IN` / `101–107` `OUT`): con `2`
atracados el caso base cierra en `22 h 46 min` con `0` esperas (`32–56 min` con
solapes/servicio extendido; `26 h 11 min–26 h 56 min` si concurre demora de
`45 min`), mientras limitar la playa a `1` vehículo dispara la espera a
`614 min` (`33 h`). `Q-REC-AL` y `Q-REC-FE` (`24 m²`) acotan inicialmente `6`
bastidores pendientes/familia (todo lote sin hueco se retiene en origen); `REC-AL`
demanda `124,4 h-p/día` (`<= 142,8 h` de `7` puestos a `f = 0,85`), exigiendo
separar descarga e inspección; y omitir las recogidas de las `3` familias
acumularía `324` vacíos frente a `29` huecos de margen en `ALM-ENT`.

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
  52–58`)**, **`0` bloqueos**, util. máx. `84,19 %` y vaciado `9.000/9.000`.

#### Circuito de portapiezas de CUL-01

Cada enlace usa `8` cunas identificadas (`4` vacías en origen y `4` en
`BASE-MAN-CUL`), priorizando retorno acoplado (`<= 4` vacías en base, `9,60 m²`
netos `<= 24 m²`; `1.750` acoplados y `0` independientes en la revalidación de
`encaje-comercial.json`), pendiente de acceso físico en base y tráfico con averías.

### Parada puntual en CUL-A

Parada de `2.684,874 s` tras `1.800` intervalos (`buscar_contexto.py --leer
data/distribucion-planta/resultados/parada-cul-a.json --pointer /casos`): `45`
centros cierra en saldo `0` en I y U (vs `3` pendientes en `I-44` y `2` en
`U-44`), respaldando **`8 + 19 + 18`**.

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

#### Retención de auditorías

Correspondencia de recintos (`Q-CUL` ↔ `CUL-04`; `Q-TAP` ↔ `Q-TAP-2/3`,
`Q-TAP-1` en `Q-REC-AL`, `REJ-TAP` junto a `TAP-02`; `Q-CIG-FIN` ↔ `Q3/PC-CIG-8`,
`Q1` en `Q-REC-FE`, `PC-CIG-6/7` en `Q-CIG-90/120`; [piloto](criterio-modelado-evaluacion.md#averías-con-lavado-dedicado)
con `13` muestras en cola total / `9` en CMM): con bastidores de `12` pz (`1,20 ×
1,00 m`), `Q-CUL` (`4 × 7,5 m`, `7` huecos) cubre `63` pz (`6` bast.) y
`Q-CIG-FIN` (ampliada a `4 × 7,5 m = 30,0 m²`, `5,50 m` Al/Fe) cubre `62` pz
(`6` bast.), mientras `Q-TAP` (`4 × 5 m`, `5` huecos en fila) alcanza `72` pz en
`A996_base` (`67` en `A980_ZF`, `6` bastidores) y exige doble fila o ajuste en
detalle; muestrear `OP-120` por unidad exigiría segregar en `Q-CIG-120`. Sin
hueco para el lote, Calidad bloquea la liberación.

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
  caja exterior `44.151,20 / 46.652,80 m²` (`P_S = 44/52 m`) y revalidación
  `CUL-01` (`comprobar=True`, `(1,1,1,1)`: `6.999/7.000`, `WIP 52–58`, bloq. `0`,
  util. máx. `84,19 %`).
- **`I-45-COM` (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²` constr.):**
  muelles desacoplados (`42,0 m` O / `12,0 m` E), `OP-70 ↔ OP-90 = 34,56 m`, `6`
  cruces, `TRUNK-E-INT` (`37,5 m` + bolsa `19,5×16,0 m`), `40.731,52 km/año` ida
  y caja exterior `49.408,32 / 52.792,32 m²` (`P_S = 41/49 m`).

Retráctil `7,2 m` cribada con `BT Reflex RRE200H` en
[estanterías y manutención](inventario-equipos-comerciales.md#estanterías-y-manutención).

### Decisión de configuración interior de referencia (I-45 comercial frente a U-45 comercial)

Integrando `encaje-comercial.json` ([plano HTML](../data/distribucion-planta/resultados/encaje-comercial.html))
con [`contraste-manutencion-comercial-iu.json`](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)
(`buscar_contexto.py --leer data/fabricacion/resultados/contraste-manutencion-comercial-iu.json --pointer /comparativa_resumen_iu`):

| Criterio (`5N/5N · 3,60 m · E1 · 1 OP-20 + res.`) | `I-45` comercial (antecedente) | `U-45` comercial (referencia) | Lectura comparativa |
| --- | --- | --- | --- |
| **(a) Flota total** | `2+4+1 + 6` = **`13` pares** (`Al 84,22 %`, `Fe 65,40 %`; mín. `12` sin bloq.) | `3+3+1 + 6` = **`13` pares** (`Al 61,88 %`, `Fe 83,42 %`; mín. `12` sin bloq.) | Paridad (`13` base, `12` mín.); reparto `61,88 / 83,42 %` valida `U-45` |
| **(b) Distancias y estabilidad** | **`40.731,52 km/año`** ida (`81.463,04` i+v); vuelta `9,29..15,98 h` (`saldo 0`); `G-07` `0,00 h` | `43.144,57 km/año` ida (`86.289,14` i+v, `+5,92 %`); vuelta `9,29..26,02 h`; `WIP-CIG-1` `37 <= 48`; `G-07` `0,00 h` | La I recorre `2.413,05 km/año` menos de ida; ambas sin bloqueo |
| **(c) Seguridad, cruces y muelles** | `OP-70 ↔ OP-90 = 34,56 m`; `6` cruces (`CR-I-COM-01..06`); muelles desacoplados (`42,0 O / 12,0 E`); bolsa `19,5×16,0 m` | `OP-70 ↔ OP-90 = 6,00 m`; `8` cruces (`CR-U-COM-01..08`); frente O común (`12,0/12,0 m`, `5,0 m` div.); `TRUNK-DIV-W` `66,6 m` (`42,4 m` saco) | La I separa más `OP-70/90`, tiene menos cruces y desacopla muelles |
| **(d) Huella y parcela** | Menor huella de nave | Menor caja exterior de cribado | El frente común reduce la parcela a buscar |

Se adopta **`U-45` comercial** como **configuración interior de referencia**
por el flujo en U y el frente logístico único al oeste; **`I-45` comercial**
queda como antecedente comparado (`521,71 m²` menos PB que `U-50`; `535,71 m²`
antes de ampliar `Q-CIG-FIN`). La [ficha de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial)
fija la caja de cribado y [definición del emplazamiento](definicion-emplazamiento.md#cuatro-alternativas-de-implantación-u-45-com)
las cuatro alternativas elegidas.

**Aseos y condiciones `5N`/aéreo:** el extremo opuesto a `SUP-08` lleva retrete
con lavabo (`RD 486/1997`, sin vestuario adicional); subir a `5N` exige holguras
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
las `23` esperas finitas respetan su tope (`15` lo alcanzan: `WIP-CUL-1` `8/24`,
`WIP-TAP-1` `24/24`, `WIP-CIG-1` `48/48`, `WIP-CIG-2A` `40/72`, `WIP-CIG-2B`
`108/108`, `WIP-CIG-3` `8/24` y `ESP-CUL-*` `12/12` pz/extremo), igual que las
tres colas acotadas a `12` pz (`CUL-03` `12/12`, `TAP-02` `4/12` nom. / `12/12`
av., `OP-60/110` `12/12`, salida de `OP-60/110` abierta) con vaciado completo.

## Decisiones y datos pendientes

| Pendiente | Qué debe resolver | Qué puede cambiar |
| --- | --- | --- |
| Encaje operativo `U-45-COM` | Contrastar maniobras y concurrencia peatón–equipo en cruces interiores; detallar doble fila/soporte en [`Q-TAP`](#retención-de-auditorías) (picos `72/67` pz = `6` bastidores en `20 m²` vs `5` huecos en fila); reforzar [mantenimiento](dimensionado-plantilla.md#cobertura-de-mantenimiento-por-turno) si rige `A980_ZF` | Reservas interiores (`OP-20-RES` y `RES-*`) antes de ampliar envolvente |
| Central fluidos, `SUP-03`, `CUL-03` e `ISO 16232` | Selección de central; dotación CMM, lotes de auditoría e `ISO 16232:2018` íntegra; oferta OEM `CUL-03` (`566,9 mm`) y adjudicación de marcas | Superficie/entorno de `SUP-03` y marcas (se conserva separación Al/Fe) |
| Detalle de nave, `5N` y PCI/RSCIEI | Holguras y losa `5N/5N · 3,60 m` (`UNE-EN 15620/15512/15635`), placa residual real (`RRE200H` cribada), sectorización `RD 164/2025` y recálculo si `TRUNK-DIV-W` pasa a bolsa | Retícula de pilares y cubierta (`10,0–10,5 m`) |
| Detalle `SUP-08` y aparcamiento | Oficinas, retrete opuesto, `SI 3-4`, cabina `UNE-EN 81-70`, office (`P <= 20 kW`) y [aparcamiento](../specs/especificacion-parcela.md#implantación-exterior) (`+7` plazas de holgura en turno) | Distribución interior y plazas de aparcamiento |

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
antecedente `3N/2N` en `encaje-espacial-iu.json` y
[esquema-general.html](../data/distribucion-planta/resultados/esquema-general.html);
contraste de rutas en [rutas preliminares](rutas-fabricacion.md#fuentes-y-límites).
Estos documentos no modifican por sí solos la memoria.
