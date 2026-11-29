# Rutas de fabricación de culata, tapa y cigüeñal

Las rutas de culata y tapa desarrollan los bloques de la
[organización espacial](distribucion-planta.md). Son recorridos funcionales
candidatos, con escenarios de tiempos por operación.
El recuento nominal de puestos se consulta en la distribución; no selecciona
equipos. Las capacidades discretas de espera intermedia (`WIP-CUL-1`,
`WIP-TAP-1`, `WIP-CIG-1/2A/2B/3`, `ESP-CUL-*`) y las envolventes de puesto
comerciales ya están definidas a nivel de estudio en
`data/distribucion-planta/resultados/encaje-comercial.json` y en el
[criterio de modelado y evaluación](criterio-modelado-evaluacion.md#capacidad-de-manutención-y-esperas-en-i-50),
quedando pendientes la ingeniería física de contenedores/maniobras y las
envolventes definitivas de fabricante.
Cada bloque puede contener varias operaciones
y amarres; una flecha no representa un transportador elegido.

El documento reúne las rutas de [culata](#culata), [tapa de culata](#tapa-de-culata)
y [cigüeñal](#cigüeñal). La tapa se mecaniza como pieza independiente;
montarla sobre la culata queda fuera de esta fase. La ruta del cigüeñal sobre
[Ciguenal.step](../data/cad/Ciguenal.step) y la concesión de galerías `CIG-5`
aprobada por el usuario desarrollan abajo la secuencia `OP-10` a `OP-140`,
controles, tiempos y sensibilidad reproducibles.

Los enlaces remiten a datos, comprobaciones o fuentes que justifican lo escrito.
La decisión y su límite se explican aquí; consultar una referencia permite
comprobar su fundamento. Los códigos de herramienta son referencias comerciales
para identificar el producto, no nombres de operaciones.

Su desarrollo en fichas y la comprobación de los amarres siguen el
[contexto de fabricación](diseno-fabricacion-estudio.md#método-de-definición-y-comprobación).

## Base del caso

La [frontera de trabajo](criterio-modelado-evaluacion.md#alcance-del-estudio) mantiene el mecanizado y el
control de las piezas del caso con sus auxiliares. Montaje y ensayo del motor
quedan fuera de esta fase; la salida conserva una interfaz futura con ellos.

El [documento del caso](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md),
apartados de materiales y tratamientos, registra las decisiones del usuario:

- **Culata:** cuerpo de AlSi7MgCu0.5 T5 fundido por gravedad y recibido en esa
  condición. Se mecanizan cuerpo y alojamientos; no se instalan asientos,
  guías, válvulas, levas, tapa ni colector. Fundición y condición térmica de
  entrada pertenecen al proveedor.
- **Cigüeñal:** la pieza de referencia es [Ciguenal.step](../data/cad/Ciguenal.step)
  en acero forjado 42CrMo4 +QT; la ruta nominal `OP-10` a `OP-140` parte de la
  [preforma nominal adoptada](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal)
  e incorpora la concesión de cuatro taladros rectos pasantes `Ø5 mm` en `CIG-5`
  y corrección radial de equilibrado en los arcos `Ø160 mm` de contrapesos (`OP-130`).

Los identificadores CUL remiten a los bloques de
producción preliminar (`data/emplazamiento/produccion-preliminar.json`).
Ese archivo registra una línea final dedicada de lavado individual para
culata. No se transfieren aquí sus referencias
de máquinas como equipos seleccionados ni sus hipótesis como capacidad probada.

**Estado de las secuencias:** se conservan las funciones aceptadas. El orden
de estudio de superficies, transferencias de amarre y controles de parada
toma los alojamientos y las cajas de CUL-E-02. CUL-E-01, revisión geométrica
2, se conserva como copia histórica de entrega. El [diseño de estudio](diseno-fabricacion-estudio.md)
recoge PF-CUL-J como preforma nominal, los contactos de útil, las cargas y los
límites numéricos de control, con sus comprobaciones. La cualificación industrial y
la conformidad de piezas físicas no se deducen de esos cálculos.
El desglose siguiente relaciona cada operación candidata con las zonas de
[PF-CUL-01](diseno-fabricacion-estudio.md#antecedentes-geométricos)
o con una función de la ruta. Las tablas de secuencia concretan la precedencia
dentro de CUL-01. Las superficies de amarre se concretan en
contactos de estudio; no son útiles comerciales seleccionados. Las columnas
de datos pendientes incluyen definición aún incompleta y comprobaciones de cada función:
los objetivos del estudio están en su documento dueño. Una operación
situada y calculada no acredita una pieza fabricada conforme.

CUL-5 y CUL-6 siguen fuera del mecanizado de entrega salvo justificación de
otra función; les corresponden limpieza y control. CUL-01.3 consume PF-CUL-J
y el plato funcional Ø63, sin el recorrido de extremo incompatible anterior.

Las mediciones CAD (`data/fabricacion/mediciones-cad-operaciones-fusion.json`)
y el estado intermedio de culata (`data/fabricacion/cierre-geometria-proceso.json#/intencion_2`)
respaldan referencias y accesos. Para el montaje invertido hay que retirar
la reserva local que invade cada zapata antes de usarla. Los índices de cara
pertenecen a la revisión medida, no identifican caras de otra importación.

Las consultas de corte (`data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json`),
los comparadores de máquinas (`data/emplazamiento/fuentes/maquinas-candidatas-mecanizado.json`)
y la estimación inicial de planeado (`data/fabricacion/fuerzas-planeado-preliminares.json`)
conservan sus entradas y límites. Catálogo no significa propiedad medida,
equipo elegido ni fuerza completa del caso. Las operaciones y tiempos de la
tapa están en su apartado; los subtotales preliminares (`data/fabricacion/subtotales-tiempos-preliminares.json`)
son antecedentes y no se suman a la ruta vigente. Su cálculo se conserva en el
historial Git.

## Culata

La reserva y recepción de PF-CUL-J se definen en el
[suministro nominal](diseno-fabricacion-estudio.md#definición-lateral-adoptada-para-la-culata);
las huellas de junta pertenecen a la [definición de piezas](definicion-tecnica-piezas.md#interfaces-laterales-del-estudio).
CUL-01.3 usa un único plato funcional Ø63 para ambas huellas y los apoyos B.

**Secuencia de CUL-01.3.** En CUL-A, sobre el plano inferior A terminado,
localizar mediante el extremo y el lateral opuesto al corte. Mantener las
bridas superiores fuera del barrido y retraer los topes del lado trabajado.
Terminar y controlar el primer lateral antes de usarlo como referencia del
segundo. Las dos huellas B existentes quedan terminadas por el mismo plato;
no requieren cepillado, electroerosión ni una segunda herramienta lateral.

Se concreta un centro vertical con indexador A paralelo a X de la culata:
A=0 para cierres y distribución, A=+90°/−90° para los laterales. El recorrido
se expresa en coordenadas de pieza: entrar en Y desde X=−70, Z=37,2 mm,
cortar hacia X=−533,5 y retirar en Y. La reserva nominal es 2,0 mm;
2,4 mm es el máximo presupuestado al sumar la variación de suministro de
0,4 mm, no el espesor medido en el sólido. Se hacen dos capas por lado,
de hasta 1,2 mm. Antes del indexado, retirar el frente a 500 mm del eje.
La caja reservada al útil conceptual, 700×360 mm y Z=−60…100 mm,
da radio de giro acotado de 205,9 mm y margen de parque de 294,1 mm.
Son cotas de planificación, sin diseño constructivo ni estudio dinámico.

**Tiempo nominal.** Se eligen 3.000 rpm y fz=0,10 mm con cinco filos:
vf=1.500 mm/min. Las cuatro pasadas de 463,5 mm suman **74,16 s de corte**.
Son condiciones de estudio, no recomendaciones transferidas de la 245 ni
datos medidos. Se asignan 40 s a aproximaciones y retornos, 40 s al indexado
0→+90→−90→0, 12 s al cambio de herramienta y 60 s al palpado/control.
Sin duplicar la manipulación compartida con CUL-01.2, CUL-01.3 ocupa
**226,16 s/pieza**. La preparación de lote se conserva separada.
Los factores 0,8–1,5 son sensibilidad de tiempo, no confianza estadística.

El objetivo de inspección conserva planitud 0,05 mm, posición ±0,10 mm y
Ra≤1,6 µm. El control incluye las huellas y la relación con A antes de
transferir. Son requisitos nominales de entrega; cualificar el proceso y
medir piezas reales pertenece a la implantación industrial.

**Alcance del cierre.** Se adopta una definición nominal para alimentar la
simulación de eventos discretos y el dimensionamiento. Se conservan las
operaciones, herramientas, secuencias y controles ya definidos de inferior,
cierres, distribución, guías/cajas, desbarbado, lavado y control final;
CUL-01.3 sustituye el escenario incompatible. No se ejecutan ni se exigen
para este cierre análisis de cargas, rigidez o FEM, diseño constructivo del
útil, homologación de fundición ni cualificación industrial. Los resultados
mecánicos anteriores conservan su propio alcance y no son una lista de
tareas que reabrir.

Los ensayos anteriores de
cilindros (`data/fabricacion/comprobacion-desahogo-lateral-culata.json`),
disco fino (`data/fabricacion/acceso-junta-lateral-culata.json`) y
cepillado (`data/fabricacion/cepillado-junta-lateral-culata.json`)
conservan las configuraciones y sus límites. No se usan para dimensionar:
la combinación Ø76/Ø25 y sus 12 s de desahogo quedan sustituidos por la
interfaz funcional y el recorrido descritos arriba.

```mermaid
flowchart TD
    R[Recepción: identificación y comprobación de preforma] --> A{¿Entrada liberada?}
    A -- Sí --> S[Almacén de preformas de culata]
    A -- No o pendiente --> Q[Retención de recepción]
    Q -. Solo tras aceptación .-> S
    S --> C[CUL-01: referencias, amarres y mecanizado del cuerpo]
    C --> D[CUL-02: desbarbado, integrado o dedicado]
    D --> W[Espera candidata antes del lavado]
    W --> L[CUL-03: lavado individual, aclarado y secado]
    L --> K[CUL-04: control de liberación e identificación]
    K --> B{¿Conforme y liberada?}
    B -- Sí --> P[Protección y bastidor en CUL-04]
    P --> E[Almacén de terminado y expedición]
    B -- No o pendiente --> N[Retención de calidad junto a detección]
    N --> J[Decisión de calidad: aceptar, recuperar o rechazar]
    J -. Recuperación no adoptada .-> U[Sin ruta de reparación]
    J -. Aceptación documentada sin recuperación .-> B
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

Los controles intermedios de `CUL-01` retienen la pieza no conforme o
pendiente junto a la detección, antes del lavado y fuera del flujo de cunas
conformes de `ESP-CUL-*`. El diagrama no impone esperar al final para
detectar una desviación. No hay arco de retorno a un mecanizado anterior
ni tasa de recuperación.

### Secuencia de CUL-01 y transferencia de referencias

La tabla reúne secuencia, herramienta, amarre y parada. Los valores son
escenarios nominales, sin colas. El [diseño](diseno-fabricacion-estudio.md#objetivos-de-aceptación-y-controles)
es dueño de los requisitos de entrega; los tiempos (`data/fabricacion/tiempos-ruta-estudio.json`)
conservan el desglose. No instalar guías/asientos ni mecanizar sus conjugados
externos en esta planta. CUL-5/CUL-6 no reciben operaciones por inferencia de su forma.
Los cierres y caras parciales de distribución no reciben el Ra de otra zona.

| Paso | Operación y herramienta/recurso | Referencia y amarre | Control que detiene el avance | Proceso / residencia (s) |
| --- | --- | --- | --- | --- |
| Recepción CUL-R | Identificar y liberar la preforma.<br>Durómetro y control del suministro; puesto de recepción | Sin amarre de mecanizado. Caso MAN-CUL. | Cumplir la [recepción](diseno-fabricacion-estudio.md#suministro-nominal-y-recepción) antes de abastecer. | 120 / 210 |
| 1 · CUL-01.1 | Plano de unión inferior CUL-1<br>CoroMill Dura Ø25 H10F, Weldon Ø25; centro BT40, VF-4SS como comparador | Sujetar sobre zonas exteriores de fundición en bruto correspondientes a parte superior y laterales, dejando libre el plano inferior (CUL-BRUTO). Transferir al plano inferior obtenido como datum A. Caso CUL-BRUTO. | Comprobar continuidad de las zonas de apoyo, planitud 0,05 mm y 0,02/100 mm, y Ra ≤0,8 µm, antes de invertir | 178,7 / 410,7 |
| 2 · CUL-01.2 | Caras de cierre superiores CUL-1<br>CoroMill 245 Ø125 y Ø76 con árboles correspondientes; fresa Ø10 para despeje local | En amarre CUL-A sobre plano inferior terminado, con tope longitudinal y orientación lateral. Planear cierres superiores dejando terminadas las huellas Ø12 mm para el apoyo posterior Caso CUL-A. | Comprobar planitud 0,03 mm y perfil respecto de A 0,05 mm. Comprobar repetibilidad al amarrar | 32,7 / 276,7 |
| 3 · CUL-01.3 | Huellas completas de escape/admisión y referencias B<br>Plato funcional Ø63, huellas de junta y B; indexador A | CUL-A sobre A; tope lateral opuesto y extremo. Plato funcional Ø63, dos capas por lado; A=+90°/−90°. El mismo plato termina el disco de referencia Caso CUL-A. | Planitud 0,05 mm, posición ±0,10 mm y Ra≤1,6 µm; controlar antes de transferir | 74,2 / 226,2 |
| 4 · CUL-01.4 | Catorce caras parciales de distribución CUL-4<br>Fresa esférica funcional Ø5, interpolación de las catorce superficies parciales | En el mismo amarre CUL-A, fresar caras parciales de distribución dejando libre su acceso superior. Para el paso siguiente, invertir sobre zonas de cierre superior terminadas y transferir la referencia Caso CUL-A. | Comprobar perfil total 0,03 mm. No aceptar un alojamiento cerrado a partir de superficies parciales sin sus cierres | 395,8 / 587,8 |
| 5 · CUL-01.5G | Mecanizar los ocho alojamientos de guía antes de las cajas del mismo eje.<br>Broca Ø5,8 y escariador especial Ø6,005 en pinza de precisión | Apoyar en zonas de cierre superior terminadas (CUL-CIERRES), con localización lateral y longitudinal en caras ya utilizadas, dejando libre el acceso desde la parte inferior. Reorientar para cada familia de ejes inclinados. Mantener la localización de cada conjunto al pasar del alojamiento a su caja Caso CUL-CIERRES. | Comprobar Ø6,000–6,010, Ø31,000–31,020 o Ø35,000–35,020 mm, coaxialidad diametral 0,030, fondo ±0,03 mm y Ra ≤0,8 µm. Conservar el exterior Ø12 | 114,1 / 560,1 |
| 5 · CUL-01.5C | Terminar cada caja y fondo anular después de su alojamiento de guía.<br>Apertura Ø20 y perfiladores UT-CUL-P31/P35 en sus pinzas definidas | Apoyar en zonas de cierre superior terminadas (CUL-CIERRES), con localización lateral y longitudinal en caras ya utilizadas, dejando libre el acceso desde la parte inferior. Reorientar para cada familia de ejes inclinados. Mantener la localización de cada conjunto al pasar del alojamiento a su caja Caso CUL-CIERRES. | Comprobar Ø6,000–6,010, Ø31,000–31,020 o Ø35,000–35,020 mm, coaxialidad diametral 0,030, fondo ±0,03 mm y Ra ≤0,8 µm. Conservar el exterior Ø12 | 117,4 / 473,4 |
| 6 · CUL-02 | Cierre de CUL-01 → CUL-02<br>Rascador, fresa rotativa Ø3 y cepillo sin abrasivo desprendible; banco | Descargar sobre apoyos que protejan los planos y alojamientos terminados; mantener identificación de pieza y estado de control Caso MAN-CUL. | Retener antes del lavado cualquier pieza con resultado dimensional pendiente o no conforme; CUL-02 debe verificar rebabas en aristas, bocas y fondos accesibles antes de pasar a CUL-03 | 120 / 280 |
| CUL-03 | Lavado individual, aclarado y secado.<br>Cámara funcional individual, colector y apoyos laterales | Útil que permita acceso y drenaje. Caso MAN-CUL. | Verificar limpieza según el diseño; el método y el equipo no están cualificados. | 140 / 200 |
| CUL-04 y salida | Control final, identificación y liberación.<br>Banco asistido, calibres asignados y bastidor. Auditorías en SUP-03. | Conservar referencias e identificación. Caso MAN-CUL. | Retener si falta conformidad; proteger para expedición. | 0 / 630 |

### Acabado de las ocho cajas con perfilador especial

Se elige apertura helicoidal coaxial con fresa funcional Ø20 R0,2, dejando
Ø30,8/34,8, y acabado con los perfiladores propios UT-CUL-P31/P35.
El perfilado comparte eje con la guía y termina pared, fondo y transiciones
R0,080 exterior/R0,020 interior. Las condiciones iniciales de estudio son
120 m/min y 0,02 mm/rev para perfilado; no son recomendaciones medidas.
El diseño del perfilador (`data/fabricacion/perfilador-cajas.json`) conserva
geometría, precorte, condiciones y comprobaciones. Sus modelos de
[escape](../data/cad/herramientas/perfilador-cajas-31.step) y
[admisión](../data/cad/herramientas/perfilador-cajas-35.step) no son herramientas comerciales.

CoroBore 825/BR20 queda como contraste descartado: el radio de su plaquita
no reproduce las transiciones elegidas. Los límites de catálogo (`data/fabricacion/acceso-cajas.json#/dictamen_catalogo`)
y la selección (`data/fabricacion/seleccion-herramientas-cajas.json`)
conservan el fundamento. No reducir una herramienta comercial ni extrapolar
condiciones para declarar el acceso. La capacidad de fabricación, corte y
control del perfilador debe sostenerse antes de adoptar su proceso.

### Desarrollo preliminar de CUL-02

En CUL-02 se identifican y eliminan las rebabas de las superficies
mecanizadas, las bocas y los fondos accesibles, protegiendo las referencias y
los alojamientos terminados. Se inspeccionan las aristas y se retira el
residuo generado antes de entregar la pieza a lavado. La elección de una
herramienta y la cobertura de las cavidades interiores requieren identificar
accesos y límites de arista; la inspección visual exterior no acredita el
interior. El proceso puede integrarse en CUL-01 o en el lavado únicamente
si se demuestra compatible con la geometría y el control.

### Lavado, descarga y liberación de culata

**CUL-03.** Usar una cámara acuosa individual dedicada a culata, con
aspersión, colector dirigido a las ocho guías, aclarado, drenaje y secado.
Prever recirculación filtrada, maniobra asistida y una cuna de apoyos
laterales que deje libre el plano de junta y permita el escurrido a 15°.
La cámara funcional de estudio es de 700 × 400 × 250 mm para la culata de
566,9 mm de largo y 14,194 kg. Los pasos `CUL-3`, `CUL-5` y `CUL-6`
siguen pendientes de definir. La configuración se basa en
`soluciones-procesos-posteriores.json#/lavado/culata`.

La persona carga la cámara, descarga la pieza seca sobre un apoyo limpio
y entrega a CUL-04 conservando la identificación. La carga y descarga
ocupan 30 s cada una en el presupuesto de estudio, con la descarga
estimada por simetría con la carga. Las cinco fases
automáticas suman 140 s (40 + 5 + 20 + 15 + 60). El registro preliminar de
170 s termina antes de la descarga. El ciclo vigente de CUL-03 es de
200 s y usa 30 s originalmente imputados a la manipulación de CUL-04.

**CUL-04.** En cada pieza, verificar identidad, registro conforme del
lavado, estado visual de las superficies accesibles, ausencia visible de
viruta y humedad y conformidad de los controles de paso. Usar un banco
asistido con cuna limpia, iluminación y medios de identificación,
protección y colocación en bastidor. Usar comprobación dimensional en
puesto cuando el plan de control le asigne una característica y un calibre
cualificado. Conservar las comprobaciones de CUL-01 y CUL-02 en sus puntos
de paso. CUL-04 autoriza la salida al bastidor de terminado o retiene la
pieza o el lote si hay desviaciones o resultados pendientes.

**SUP-03.** Auditar por muestreo con CMM la geometría de planos, caras
parciales, guías y cajas, incluidas las relaciones de posición y
coaxialidad aplicables. Comprobar la textura de las superficies
especificadas con rugosímetro. Comprobar por extracción
el residuo y las partículas, con filtración, secado, balanza y análisis
del filtro. El circuito de extracción para aluminio se mantiene separado
del de acero. Aplicar los [criterios de estudio](diseno-fabricacion-estudio.md#objetivos-de-aceptación-y-controles),
incluidos 5 mg por culata como máximo, los límites por tamaño de partícula
y la comprobación del blanco, la recuperación y el decaimiento del método.
Usar una muestra de limpieza separada si la manipulación metrológica
puede alterar el resultado. La espera de liberación ocurre fuera del
equipo de ensayo. Registrar el destino de la muestra y contabilizar en
producción cualquier baja o relavado que exija el ensayo.

La [reserva de capacidad](distribucion-planta.md#capacidad-de-lavado-control-y-auditoría-de-culata)
incluye una hipótesis de muestreo periódico y de comprobaciones de
arranque y tras incidencias. Para cerrar los intervalos y tiempos
hacen falta los programas de medición y ensayo y la cualificación
del proceso y de los equipos.

## Cigüeñal

La [ficha de la pieza](definicion-tecnica-piezas.md#ficha-de-cigüeñal) es
dueña de la geometría y del estado de sus requisitos. El objetivo es el STEP
original, no una revisión con galerías distintas. En Fusion se ha comprobado
un cuerpo sólido de 176 caras, envolvente 726,70 × 152,00 × 160,00 mm y
volumen 3.549,812 cm³; el STEP tiene SHA-256
`e9eb888a9c65774c80baf6cd9ce2c836f8f3cb75e2c498be157e1a37f189d2ae`.
La coincidencia de estas magnitudes no establece por sí sola identidad BRep
entre el archivo y el documento abierto. La masa del acabado no es la del
forjado. Las referencias A, B y C de la ficha describen la geometría; no son
datums de fabricación o inspección aprobados.

La ruta nominal `OP-10` a `OP-140` cubre las 176 caras del sólido (`60` mecanizadas,
`24` interiores bajo la concesión aprobada de cuatro taladros rectos pasantes `Ø5 mm`
sin tapones y `92` conservadas del forjado incluidos los 17 collares `Ø71 mm`).
Cada operación parte de un estado previo verificado y solo utiliza referencias ya creadas:

### Fichas de operaciones y transferencias (`OP-10` a `OP-140`)

| OP | Máquina funcional | Estado previo → posterior | Referencias, sujeción y arrastre | Herramienta, condiciones y secuencia | Control de transferencia |
| :---: | --- | --- | --- | --- | --- |
| `OP-10` | Puesto de recepción y END (`CIG-R`) | Bruto `42CrMo4 +QT` (`30,413 kg`, `3.899.069 mm³`) → Preforma liberada | Sin amarre de corte; cuna de recepción por colada y lote (`UNE-EN 10204:2006 3.1`). | Control documental, dureza `HBW 100 %`, reservas (`CIG-R`), END MT/UT y probeta sacrificable por lote. | **PC-CIG-1:** retener lote si falla `+QT`, integridad o reserva mínima (`L+U ≤ y ≤ H−U`). |
| `OP-20` | Torno de preparación de pistas | Bruto `Ø69 mm` en apoyos → Tres pistas `Ø64,8 × 20 mm` en `x = −355, −602, −110 mm` | Garras sobre bruto `Ø69` en `−602` y `−110` para `−355`; luego sobre pista `−355` y bruto `−110` para `−602`; finalmente sobre `−355` y `−602` para `−110`. | Placa de torneado `ISO P` (`P2.5.Z.HT` hipótesis `vc = 180 m/min`, `ap = 2,1 mm`, `fn = 0,25 mm/rev`). Entrada radial/axial, desbaste de pista de `20 mm`, retirada. | Comprobar diámetro `Ø64,8 ± 0,05 mm` y salto de pistas (`0,40 mm` radiales conservados para distorsión y CBN). |
| `OP-30` | Torno multi-eje / turn-mill *(compartido con `OP-40` y `OP-50`)* | Tres pistas `Ø64,8 mm` → Resto de 5 apoyos a `Ø64,8 mm`, hombros `0,5 mm` axial y acuerdos `R1,5` con reserva | Amarre sobre pistas `Ø64,8` de `−602` y `−110` con luneta en pista central `−355` (flecha `1,295 µm` vs `10,238 µm` sin luneta). | Torneado en eje principal (`vc = 180 m/min`, `fn = 0,25 mm/rev`); desbaste y semiacabado sin tocar los `0,40 mm` finales de pistas ni los collares `Ø71`. | Verificar anchuras previas de hombros y reserva radial `≥ 0,40 mm` en los 5 apoyos. |
| `OP-40` | El mismo turn-mill *(2 fases excéntricas, husillo parado al indexar)* | Apoyos `Ø64,8 mm`; muñequillas `Ø65 mm` → 4 muñequillas a `Ø60,8 mm` y acuerdos/hombros con reserva; eje `C` fijado | Apoyos `Ø64,8` en extremos; **arrastre mecánico positivo obligatorio** en brazo/contrapeso o doble agarre sincronizado (`177,59 N·m` peor caso en `e = 44 mm`). | Fresado exterior por disco (`ap = 2,1 mm`, `fz = 0,18 mm`, corredores `34 mm` verificados en Fusion sin colisión). Secuencia: fase `0°` (`F163/F103`), parada, indexado `180°` (`F147/F125`), retirada. | **PC-CIG-2:** comprobar `Ø60,8 mm`, excentricidad `44,0 mm` y fase `0°/180°` antes de `OP-50`. |
| `OP-50` | El mismo turn-mill *(eje principal, sin desmontar)* | Apoyos `Ø64,8`, muñequillas `Ø60,8` → Brida `F003`, nariz `F069`, cono `F067` y hombro `F068` a cota de semiacabado (`0,30 mm` acabado); extremos con reserva `3 mm` | Apoyos `Ø64,8`; eje de fase ya materializado en muñequillas semiacabadas. | Torneado CNC con despeje previo del anillo `x ∈ [−76; −75]`, `r ∈ [18; 30] mm` en `F068` (elimina colisión de soporte en `F068–F069`); descarga final del turn-mill. | Verificar `0,30 mm` de acabado en brida/nariz/cono y despeje en `F068` antes de liberar del torno. |
| `OP-60` | Centro de taladrado *(compartido con `OP-110`)* | Semiacabado `Ø64,8 / Ø60,8 mm` → 4 taladros rectos pasantes `CIG-5` `Ø5 mm` sin tapones | Pistas `Ø64,8`, tope axial provisional y una muñequilla para fase `C`. Bocas en material que `OP-90` rebajará `0,40 mm`. | Fresado breve de 4 asientos planos en muñequilla (`12 s`), broca integral [CoroDrill® 865 `Ø5 mm`](https://www.industrysourcing.com/article/boosting-production-inclined-oil-holes-crankshafts?email=%5BEMAIL%5D) (`vc = 80 m/min`, `f = 0,22 mm/rev`, recorrido `128,8 / 121,3 mm` + `6,5 mm`). | **PC-CIG-3:** verificar paso libre con galga/aire en las 4 redes y ausencia de desviación o rotura de broca. Obstrucción o rotura va a `REJ`; la desviación sin obstrucción ni rotura se retiene junto a `OP-60`. |
| `OP-70` | Celda de inducción *(útil propio)* | Semiacabado con galerías taladradas → Capa endurecida en 9 pistas (`F174, F155, F139, F111, F095, F163, F147, F125, F103`) | Muñones libres en caliente sobre útil dedicado de inducción (no reutiliza amarre de torno ni suma peso a lunetas). | Inductores dedicados con guarda `1,5–2,5 mm` respecto a acuerdos `R1,5` y ducha polimérica; brida y nariz fuera de inducción. | **PC-CIG-4:** control de receta/energía por pista y ausencia de grietas térmicas antes del horno. |
| `OP-80` | Horno de revenido *(lote de 36 piezas)* | Piezas templadas superficialmente → Tensiones aliviadas (`≥53 HRC` final objetivo) | Cestas de 36 piezas con separadores que protegen apoyos. | Ciclo térmico `150–180 °C`, `60 min` de meseta (`4.500 s` horno + `540 s` carga/descarga = `140,0 s/pz` eq. (`140,6 s/pz` con prep.)) y enfriamiento en aire. | **PC-CIG-5:** dureza por pieza (`≥53 HRC` objetivo tras rectificado), ausencia de fisuras y alabeo pre-rectificado (`< 0,10 mm` presupuesto). |
| `OP-90` | Rectificadora CNC CBN *(+ `OP-95` condicional si `Ra > 0,25 µm`)* | Semiacabado `Ø64,8 / Ø60,8 mm` revenido → Apoyos `Ø64,000`, muñequillas `Ø60,000`, hombros y `17` acuerdos `R1,5` | Arrastre y puntos de amarre sobre pistas con **luneta obligatoria** sobre apoyo existente. | Muela CBN `Ø500 mm` con esquinas perfiladas `R1,5 mm` (ancho `34 / 41 mm` verificado en Fusion). Secuencia `US6878043B1`: desbaste apoyos → desbaste muñequillas → acabado muñequillas → acabado apoyos los últimos. | **PC-CIG-6:** diámetro, redondez `≤ 0,005`, conicidad `≤ 0,010`, excentricidad `44±0,02`, fase `±0,05°`, `R1,5` y `Ra ≤ 0,25 µm` (`OP-95` superacabado aparte si supera `0,25 µm`, sin consumir los `0,30 mm`). |
| `OP-100` | Torno de acabado de extremos | Apoyos y muñequillas rectificados; extremos con `3 mm` → Longitud `726,70 mm`, brida `Ø152`, nariz `Ø32`, cono `F067`, rincón `F068–F069` | Amarre en pinzas protegidas sobre apoyos rectificados `F174/F095` (`Ø64,000`) y cara axial intermedia. | Refrentado a `x = −656,7` y `+70 mm` (`3 mm` por extremo); acabado de brida, nariz, cono y rincón vivo `F068–F069` con placa `r_ε = 0,20 mm` (`ISO 13715 [0;+0,20] mm`). | Comprobar longitud total `726,70 ± 0,20 mm`, perfil de cono `F067`, `F068` y ausencia de rebaba/intrusion en `F069`. |
| `OP-110` | El mismo centro de `OP-60` *(2.º programa, mismo útil si brida y bocas libres)* | Brida refrentada a `16,70 mm` (`F002/F170`) → 10 agujeros pasantes `Ø10 ± 0,075 mm` en `Ø119 mm` | Datum `A` en apoyos rectificados `F174/F095`, `B` en `F002` y `C` en `F163` (libre acceso de 10 entradas/salidas). | Broca Nachi `AQRVDS Ø10 mm` (`2.500 rpm`, `840 mm/min`, soluble). Reutiliza `46,122 s` incrementales de `taladrado-brida-ciguenal.json` + `25 s` carga/palpado. | Auditoría primera pieza y c/20 piezas (`Ø10`, posición `Ø0,20 mm`, `Ra ≤ 3,2 µm`); `30 s` de paso manual contabilizados en `OP-140`. |
| `OP-120` | Puesto de desbarbado + lavadora técnica | Pieza mecanizada completa → Aristas `ISO 13715`, bocas `[−0,30;−0,05] mm`, residuo `≤ 5,0 mg` | Cuna de apoyo protegido sin contacto metálico en muñones acabados. | Desbarbado mecánico/cepillado de `8` bocas `CIG-5`, `20` bocas de brida y aristas exteriores; lavado dirigido por boquillas en galerías, aclarado y secado térmico. | **PC-CIG-7:** inspección visual exterior e interior por boroscopio `100 %`; auditoría gravimétrica/granulométrica `ISO 16232` por lote (`≤ 1,5 mg` en galerías). |
| `OP-130` | Equilibradora dinámica bifásica + taladro radial | Pieza limpia y seca → Desequilibrio residual `≤ 15,0 g·mm/plano` | Apoyo sobre rodillos protegidos en apoyos `F174/F095` y lectura angular de fase `C`. | Medición en 2 planos + taladrado radial autorizado `Ø8–12 mm` solo en arcos exteriores `Ø160 mm` de contrapesos (`F017/F027/F055/F065`, `F029/F039/F045/F048`, ligamento `≥ 8 mm` a `CIG-5`), desbarbado y re-lavado puntual. | Repetir medición bifásica tras corrección; retener si no alcanza `≤ 15,0 g·mm/plano` o invade zona prohibida. |
| `OP-140` | Puesto de control final y protección | Pieza equilibrada y limpia → Pieza liberada, aceitada y en bastidor (o retenida/rechazada) | Cunas no abrasivas conservando trazabilidad de lote y pieza. | Incluye los `30 s` manuales de paso/aspecto de los 10 taladros de brida, comprobación final `100 %` en línea, marcaje láser/punteado en brazo autorizado, aceite anticorrosivo y capuchones en apoyos y bocas. | **PC-CIG-8:** liberación formal si todos los `PC-CIG` y auditorías CMM/metalografía/limpieza del lote están conformes; segregar no conformes. |

### Controles de parada, cuarentena y flujo de calidad (`PC-CIG-1` a `PC-CIG-8`)

Toda parada separa inmediatamente pieza **conforme**, **retenida** (cuarentena física identificada junto al punto de detección) o **rechazada** (segregada fuera del flujo). No se autoriza recuperación silenciosa ni liberación por promedio:

```mermaid
flowchart TD
    IN[Preforma 42CrMo4 +QT y cert. 3.1] --> PC1{PC-CIG-1: Recepción OP-10\nHBW 100%, reservas, MT/UT}
    PC1 -- Conforme --> M1[OP-20 a OP-50: Pistas y semiacabado]
    PC1 -- No conforme --> Q1[Retención/Rechazo de lote en recepción]
    M1 --> PC2{PC-CIG-2: Pistas, Ø60,8, fase C}
    PC2 -- Conforme --> OP60[OP-60: 4 galerías CIG-5 Ø5]
    PC2 -- Desviado --> Q2[Cuarentena / ajuste previo]
    OP60 --> PC3{PC-CIG-3: Paso libre galerías}
    PC3 -- Conforme --> OP70[OP-70 y OP-80: Inducción + Revenido]
    PC3 -- Obstruida / rotura --> REJ[Rechazo / análisis de causa]
    OP70 --> PC4{PC-CIG-4 y PC-CIG-5:\nReceta, >=53 HRC, sin fisuras, alabeo}
    PC4 -- Conforme --> OP90[OP-90: Rectificado CBN]
    PC4 -- Fisura o alabeo > límite --> REJ
    OP90 --> PC6{PC-CIG-6: Ø64/Ø60, redondez,\nexcentricidad, fase, R1,5, Ra<=0,25}
    PC6 -- Ra > 0,25 um con Ø en cota --> OP95[OP-95 condicional: Superacabado]
    OP95 --> PC6
    PC6 -- Conforme --> OP100[OP-100 y OP-110: Extremos y brida]
    PC6 -- Fuera de cota --> REJ
    OP100 --> OP120[OP-120: Desbarbado y lavado]
    OP120 --> PC7{PC-CIG-7: Boroscopio bocas\ny residuo ISO 16232}
    PC7 -- Rebaba o suciedad --> OP120
    PC7 -- Conforme --> OP130[OP-130: Equilibrado y corrección arcos Ø160]
    OP130 --> PC8{PC-CIG-8: <=15 g·mm/plano,\npaso brida 30 s, control final}
    PC8 -- Conforme --> OUT[Protección apoyos/bocas y bastidor terminado]
    PC8 -- No conforme --> Q3[Segregación del no conforme]
```

### Consulta común de tiempos

La vista `scripts/vista_entradas_fabricacion.py` consulta directamente los
cuatro registros canónicos vigentes (`data/fabricacion/tiempos-ruta-estudio.json`,
`data/fabricacion/resultados/balance-tapa.json`,
`data/fabricacion/resultados/ruta-tiempos-ciguenal.json` y
`data/fabricacion/resultados/recuento-puestos.json`). Se ejecuta desde la raíz con
`scripts/uv.ps1 run --locked python scripts/vista_entradas_fabricacion.py`
en PowerShell o `scripts/uv.sh run --locked python scripts/vista_entradas_fabricacion.py`
en Unix. Cada fila indica su origen y puntero (`#/`); un `ND` o guion no equivale
a cero.

La primera tabla expone el ciclo físico por estación o lote y el ciclo equivalente
por pieza **sin preparación**, junto con los campos existentes de recurso compartido,
caso o estado previo, proceso, auxiliares, control dentro del ciclo y espera de lote
o estado del registro. La segunda tabla recoge cada grupo de preparación e hipótesis
de amortización por lote o campaña; el recuento suma esa preparación una sola vez.
La tercera tabla resume apoyos adicionales, esperas de lote y límites de residencia
presentes en los registros. Las rutas y registros dueños conservan el detalle de
controles, retenciones y supuestos; la vista no sustituye esos antecedentes ni
determina dotación de personal.

#### Relación entre filas, rutas, recursos compartidos y esperas de lote

El orden de impresión no define precedencias; la secuencia efectiva y los puntos de
parada siguen los diagramas de esta página y los registros enlazados:

| Familia | Secuencia de ruta y precedencia | Recursos compartidos | Ciclo físico frente a carga equivalente y espera de lote | Campos ausentes (`ND`) y cálculo que impiden |
| --- | --- | --- | --- | --- |
| **Culata** (`tiempos-ruta-estudio.json`) | `CUL-R` (`MAN-CUL`) → `CUL-01.1` (`CUL-BRUTO`) → `CUL-01.2` → `CUL-01.3` → `CUL-01.4` (`CUL-A`) → `CUL-01.5G` → `CUL-01.5C` (`CUL-CIERRES`) → `CUL-02` → `CUL-03` → `CUL-04`. | `recepcion` (`CUL-R`, `TAP-R`, `345,6 s/pz` conjunta en `recuento-puestos.json#/puestos/0`); `centro_culata` (`CUL-01.1`..`CUL-01.5C`, `2.534,874 s` sin prep.). | Todas las filas se modelan pieza a pieza (`piezas_simultaneas = 1`); `residencia_secuencial_s_sin_colas = 3.854,874 s`. `CUL-03` ocupa `200 s`, con `140 s` automáticos y `60 s` de manipulación. `CUL-04` ocupa `630 s`. El traslado de la descarga conserva la suma de ambos ciclos. | La ruta conserva los ciclos de estación. El catálogo aporta las reservas de atención y el modelo calcula la espera en una ventana determinista. |
| **Tapa** (`balance-tapa.json`) | `TAP-R` → `TAP-01` (`ciclo_preliminar_no_liberado`, Escenario 0 en `#/comparativa_escenarios_TAP_01/0`) → `TAP-02` → `TAP-03` → `TAP-04`. | `recepcion` (`TAP-R`, `CUL-R` en `recuento-puestos.json#/puestos/0`). La fila representa la corrida de referencia E0. El inventario comercial adopta E1 según la comparación de escenarios de esta página. | `TAP-03` distingue ciclo físico **`210,0 s / cesta de 4`**, carga equivalente **`52,500 s/pz`** (`53,100 s/pz` con prep.) y espera de formación de lote de **`166,227 s`** (`#/residencia_fisica_serie_s/TAP_03_espera_formacion_lote_3_intervalos_s`), que eleva su residencia física a **`376,827 s`** (`1.238,593 s` en serie) **sin ocupar la lavadora**. `TAP-01` sigue condicionado a `revision_estabilizada` (`mecanica-tapa.json`). | Faltan claves separadas `estado_previo`, `proceso_s`, `auxiliares_s` y `control_s` por fila en `balance-tapa.json#/operaciones_finales_hipotesis/*` (los tiempos residen en `desglose_s` y `manual_s_pieza`). Impide cruzar el desglose automático/manual por subtarea de forma uniforme con `CUL` y `CIG`. |
| **Cigüeñal** (`ruta-tiempos-ciguenal.json`) | `OP-10` → `OP-20` → `OP-30` → `OP-40` → `OP-50` → `OP-60` → `OP-70` → `OP-80` → `OP-90` (y rama condicional `OP-95`) → `OP-100` → `OP-110` → `OP-120` → `OP-130` → `OP-140`. | `turn_mill_OP30_40_50` (`OP-30`, `OP-40`, `OP-50`, amarre continuo); `centro_taladrado_OP60_110` (`OP-60` y `OP-110` no contiguas); `recepcion_ciguenal` queda aparte de `recepcion`. | `OP-80` distingue ciclo físico **`5.040,0 s / cesta de 36`** frente a carga equivalente **`140,000 s/pz`** (`140,600 s/pz` con prep.). La suma en serie (`6.260,09 s`) excluye espera para formar cesta y enfriamiento en aire (`#/resumen_pieza/limite_residencia`). `OP-95` (~`35–45 s/pz`, `1` unidad) es condicional si `Ra > 0,25 µm` (`#/nota_superacabado_condicional`). | Faltan en el registro tiempo de espera de cesta y enfriamiento de `OP-80` —aunque el estudio comercial `I-45`/`U-45` ya adopta la hipótesis de **enfriamiento forzado en aire de `60 min` (`3.600 s`) con `3` plazas de cesta (`108` piezas) en `WIP-CIG-2B`** ([dotación y reservas](criterio-modelado-evaluacion.md#dotación-y-reservas-que-pasan-a-comprobación-de-encaje))—, campo `control_s` separado por fila y desglose interno de `operario_s`/`auxiliares_s` en `#/operaciones/*`. Impide cerrar la residencia física completa en el registro y las concurrencias de atención. |

#### Atención manual de culata

`tiempos-ruta-estudio.json` no contiene un campo `operario_s`; la vista deja
`Manual s/pz = ND` en todas las filas de culata. A partir de `tiempos-ruta-estudio.json#/operaciones/*`,
`operaciones-estudio.json` y `soluciones-procesos-posteriores.json#/lavado/culata/tiempos_s`,
las tareas y sus solapes posibles quedan acotados así:

- **Puestos de atención directa sin solape separado:** `CUL-R` (`210 s`: `120 s` de `proceso` con `modelo: manual` en `operaciones-estudio.json#/operaciones/0`, `30 s` manipulación, `60 s` control sin separar END/probeta por lote), `CUL-02` (`280 s` en banco manual: `120 s` proceso, `10 s` cambios, `30 s` manipulación, `120 s` control sin separar solape visual) y `CUL-04` (`630 s`: `30 s` manipulación y `600 s` control sin desglosar CMM automática frente a intervención manual, rugosímetro, extracción ni bastidor).
- **Centro de mecanizado (`CUL-01.1`..`CUL-01.5C`, `2.534,874 s`):** suman `270,0 s/pz` de `manipulacion` (`90 s` en `.1`, `.2` y `.5G`; `0 s` en `.3/.4` y en `.5C`) y `1.544,874 s` de `proceso` más aproximación, indexado y cambios (`912,874 + 340 + 40 + 252 s`). El modelo suma esas partidas en serie y sin solape; no dice si la máquina está parada ni si el `proceso` puede coincidir con otra estación. Permanecen sin desagregar `720,0 s/pz` de `control` (`90+90+60+120+180+180 s`). El registro no separa palpado en husillo y verificación manual, ni reparte la descarga entre `CUL-01.5G` (`90 s` de manipulación) y `CUL-02` (`30 s`).
- **Lavadora (`CUL-03`, `200 s`):** `soluciones-procesos-posteriores.json#/lavado/culata/tiempos_s` identifica **`30 s` de carga** manual y `140 s` de ciclo automático desatendido (`40+5+20+15+60 s`). Por simetría de maniobra, la ruta imputa **`30 s` de descarga** como hipótesis de diseño y los descuenta de los `60 s` de manipulación del registro de origen de `CUL-04`. Las preparaciones amortizadas fila a fila suman `450,0 s/pz` (`tiempos-ruta-estudio.json#/totales/CUL/preparacion_amortizada_s_pieza`) y tampoco separan intervención manual. Esa suma repite el lote en las filas que comparten caso; el recuento por grupo está más abajo.
- **Reserva de atención:** el catálogo cuantifica **2.170 s-persona por entrada**
  con hipótesis explícitas. La atención efectiva de los controles sigue
  indeterminada. Las preparaciones se contabilizan aparte en el
  [dimensionado de plantilla](dimensionado-plantilla.md#carga-suplementos-y-dotación).

#### Catálogo de fases de atención

El [generador de fases](../scripts/catalogar_fases_atencion.py) publica en
SQLite `data/fabricacion/resultados/fases-atencion.json`. El catálogo ordena
las fases de las 29 operaciones vigentes y reúne las preparaciones en sus 24
grupos. Las fases de `TAP-03` y `OP-80` se expresan por cesta física. Los
tiempos de preparación y formación de cesta se gestionan por separado.
`OP-95` conserva su condición de rama opcional fuera del ciclo nominal.
Para regenerar el catálogo se usa
`scripts/uv.ps1 run --locked python scripts/catalogar_fases_atencion.py`.

`TAP-01` adopta E1 (144 s manuales) para el inventario comercial.
El catálogo de fases conserva E0 (324 s manuales) para reproducir los
contrastes publicados. E1 mantiene manuales los
amarres y las referencias e introduce cuatro cambios ATC de 12 s como
hipótesis. Está sujeto a la revisión estabilizada del amarre y a verificar el
preajuste y la envolvente de los cuatro conjuntos. Cada cronograma concilia
con su propio ciclo sin redondear. El catálogo guarda aparte la diferencia
con el ciclo a tres decimales que usa el motor de referencia.

La reserva de una persona se declara en `manual`. Cada fase conserva la
fuente, la categoría de evidencia y el criterio de reparto cuando procede.
Los controles agregados de culata y las preparaciones se representan con
reserva íntegra para el modelo de estudio. Su atención efectiva sigue por
determinar. El control final de culata y el resto de control y protección de
`OP-140` identifican sus bloques pendientes de deslinde con el laboratorio.

Las sesiones experimentales de Martinez y colaboradores orientan la
separación entre preparación, ejecución NC e interrupciones. Los repartos
del catálogo se justifican con los presupuestos y la secuencia del estudio.
[Martinez et al., datos de mecanizado con cambios de preparación](https://pmc.ncbi.nlm.nih.gov/articles/PMC12185752/)

##### Desglose del método humano (controles de culata, reglajes y `OP-20`)

El [análisis de método humano y `SUP-03`](../scripts/analizar_metodo_humano_sup03.py) publica `data/fabricacion/resultados/metodo-humano-sup03.json` conservando intacto el catálogo conservador `fases-atencion.json` (`dedicado_86` y `polivalente_72`):

- **Controles de culata (`1.500,0 s/entrada` en reserva íntegra):** desglosados en **`780,0 s/entrada` (`52,0 %`) de atención humana efectiva** y **`720,0 s/entrada` (`48,0 %`) de operación automática de equipo** (solapable con otras estaciones):
  - `CUL-R` (`60,0 s`) y `CUL-02` (`120,0 s`): `100 %` humanos (inspección visual, calibre/endoscopio, trazabilidad y probeta amortizada).
  - `CUL-01` (`720,0 s` en seis suboperaciones): `480,0 s` (`66,7 %`) de palpado CNC automático en máquina y `240,0 s` (`33,3 %`) de verificación manual con galgas y registro SPC al liberar el amarre.
  - `CUL-04` (`600,0 s`): `240,0 s` (`40,0 %`) de banco automático de estanqueidad y `360,0 s` (`60,0 %`) de inspección visual, galgas pasa/no-pasa, rugosidad en puesto y liberación (sin duplicar auditorías CMM/ISO 16232 de `SUP-03`).
- **Reglajes amortizados (24 grupos):** separan intervención humana SMED y ciclo de prueba/purga automático:
  - **Culata** (`300,0 s/pz` por grupos): `247,5 s/pz` (`82,5 %`) humanos y `52,5 s/pz` (`17,5 %`) automáticos (`75 %` humano en centros CNC, `50 %` en `CUL-03`, `100 %` en puestos manuales).
  - **Tapa** (`3,300 s/pz`): `2,700 s/pz` (`81,8 %`) humanos y `0,600 s/pz` (`18,2 %`) automáticos.
  - **Cigüeñal** (`16,200 s/pz`): `13,350 s/pz` (`82,4 %`) humanos y `2,850 s/pz` (`17,6 %`) automáticos.
- **Torno `OP-20` (`54,0 s`) y reserva `OP-20-RES` (`54,53 m²`):** se define un **cargador pórtico (*gantry loader*) de doble pinza integrado** (capacidad `>= 50 kg` para la forja de `30,413 kg`, con cunas de entrada/salida y contrapunto hidráulico CNC). Los `54,0 s` se reparten en `9,0 s` de carga asistida/verificación manual + `6,0 s` de transferencia/amarre automático del pórtico + `24,0 s` de refrentado y centrado CNC + `6,0 s` de desamarre/extracción automática del pórtico + `9,0 s` de inspección rápida y retirada manual (`18,0 s` humanos, `12,0 s` de transferencia automática resueltos sin reserva de persona). `OP-20-RES` permanece como reserva espacial condicional sin máquina ni operario asignado.

#### Atención de cigüeñal (`434,0 s/entrada`)

La suma `434,0 s/entrada` de `ruta-tiempos-ciguenal.json#/resumen_pieza/trabajo_operario_directo_s_pieza`
concilia exactamente las catorce operaciones (`#/operaciones/0..13`), pero no separa
tareas dentro de cada estación ni permite convertir ese total directamente en número de operarios:

- **Conciliación exacta por operación:** `OP-10` `110,0` (de `120,0 s`) + `OP-20` `18,0` (de `54,0 s`) + `OP-30` `15,0` (de `60,0 s`) + `OP-40` `0,0` (de `100,0 s`, mismo amarre) + `OP-50` `12,0` (de `54,0 s`; `27,0 s` totales en `turn_mill_OP30_40_50`) + `OP-60` `15,0` (de `100,77 s`) + `OP-70` `15,0` (de `76,0 s`) + `OP-80` `15,0 s/pz` eq. (de `140,0 s/pz` eq.) + `OP-90` `18,0` (de `190,0 s`) + `OP-100` `15,0` (de `68,0 s`) + `OP-110` `15,0` (de `71,12 s`; los `30 s` de paso de brida van en `OP-140`) + `OP-120` `75,0` (de `150,0 s`) + `OP-130` `15,0` (de `64,0 s`) + `OP-140` `96,0` (de `96,0 s`) = **`434,0 s/entrada`**.
- **Lo que el registro no contiene:** no hay intervalos de atención simultánea. `OP-10` (`110,0 s`), `OP-120` (`75,0 s`) y `OP-140` (`96,0 s`) superan el takt efectivo de `56,872 s/entrada` (`ruta-tiempos-ciguenal.json#/programa/takt_efectivo_con_eta_A_s`). Eso impide cubrir la atención registrada de esa estación, para cada entrada, con una sola persona dentro del takt. No fija cuántas personas coinciden ni en qué intervalo. En `OP-80` se presupone atención durante los `540 s` de carga y descarga por cesta de `36` (`15 s/pieza`). El supuesto anterior de `10 s/pieza` queda como sensibilidad (`429 s/entrada` en total). El control de alabeo carece de cronometraje separado. Tampoco reparte `operario_s` de `OP-10`, `OP-120` y `OP-140` entre manipulación, control y ensayo por lote. Por ello `434,0 s/entrada` no se convierte en plantilla.

#### Preparaciones y cambios de referencia (escenario condicionado)

La preparación se imputa al abrir cada lote del grupo, con un contador de
planta. Los tamaños vigentes son hipótesis de periodicidad. Se usan `20` piezas
para los siete grupos de culata, `200` para `OP-10` y `OP-140` y `1.000` para
tapa y las demás operaciones de cigüeñal. Las cestas de proceso siguen su
propia regla: una culata, cuatro tapas en `TAP-03` y 36 cigüeñales en `OP-80`.

- **Culata (siete grupos en `recuento-puestos.json#/preparaciones_culata_hipotesis`, `45+45+45+60+30+30+45 = 300,0 s/pz` sobre lote hipotético de `20`):** una preparación por caso, no por fila. `CUL-A` entra una vez (`45,0 s/pz` para `CUL-01.2/.3/.4`) y `CUL-CIERRES` una vez (`60,0 s/pz` para `CUL-01.5G/.5C`). En `centro_culata` eso es `45+45+60 = 150,0 s/pz`, sin duplicar `auxiliares_s` por pieza (`manipulacion`, `cambios`, `indexado_A`, `control`). Los `450,0 s/pz` de `tiempos-ruta-estudio.json#/totales/CUL/preparacion_amortizada_s_pieza` suman las diez filas y cuentan tres veces `CUL-A` y dos veces `CUL-CIERRES`. Los grupos y el lote de `20` siguen siendo **hipótesis de estudio**, no eventos acreditados de una línea monoproducto `V300000`. No resuelven qué máquinas de `centro_culata` quedan dedicadas por amarre frente a reajuste periódico, ni los solapes de reglaje entre grupos. El escenario sigue condicionado.
- **Tapa (campaña de `1.000` piezas, `3,300 s/pz` totales):** `TAP-R` (`600 s`), `TAP-01` (`1.200 s`), `TAP-02` (`300 s`), `TAP-03` (`600 s`) y `TAP-04` (`600 s`). En `TAP-01`, la preparación del útil por campaña (`1,200 s/pz`) no duplica los `24,0 s` de comprobación manual de referencias ni los `300,0 s` de cambios de barra/aprietes incluidos dentro del ciclo preliminar de `442,072 s` (`balance-tapa.json#/preparacion_centro_s_campana`). Falta acreditar si existe cambio real de referencia en línea dedicada.
- **Cigüeñal (`11.400 s` de `prep_lote_s`, `16,2 s/pz` amortizados):** `OP-30`, `OP-40` y `OP-50` comparten un amarre continuo. `ruta-tiempos-ciguenal.json#/operaciones/2..4` reúne los tres presupuestos anteriores de `600 s` en un reglaje de estudio de `1.800 s / 1.000 = 1,800 s/pz` al inicio de `OP-30`. Los `214 s` de ciclo mantienen la secuencia y la carga equivalente del puesto de `215,80 s/pz`. En `centro_taladrado_OP60_110` (`OP-60`: `900 s / 1.000`; `OP-110`: `600 s / 1.000`), queda sin resolver si las máquinas se dedican por paso o alternan programa. En `OP-10` (`900 s / 200`) y `OP-140` (`300 s / 200`), coexisten `prep_lote_s` y la amortización por lote sin comprobar si solapan tareas de arranque.

Ninguna fila de preparación de culata, tapa o cigüeñal afirma un cambio de referencia de lote o de campaña, y ninguna acredita el número de reglajes físicos. Los lotes de `20`, de `1.000` y de `200`, y los lavados de tapa (`4`), culata (`1`) y `OP-120` (`1`), siguen sin unificarse. La ocupación de preparación y el balance conjunto permanecen condicionados.

Como referencia para completar ese criterio, la cualificación profesional
`UC0593_3`, recogida en el anexo IV de la [Orden PRA/1879/2016](https://www.boe.es/eli/es/o/2016/12/09/pra1879),
contempla la puesta a punto junto con la operación y la máquina al calcular
tiempos. Es un criterio de competencia profesional, no una regla que establezca
el número de reglajes reales de estas rutas ni una campaña de 20 piezas.

#### Controles, apoyos auxiliares (CMM y extracción) y puertas de liberación

- **Tapa (separación ya cuantificada, no volver a sumar):** `TAP-04` (`135,0 s` ciclo + `0,6 s` prep.) integra inspección 100 % en línea, identificación y protección (`45 s` incluidos). Aparte figuran las auditorías compartidas de laboratorio en `balance-tapa.json#/auditoria_compartida_hipotesis`: **CMM `300 s` cada `20` piezas (`15,0 s/pz` = `1.264,4 h/año`)** y **extracción gravimétrica ISO 16232 `900 s` cada `300` piezas (`3,0 s/pz` = `252,9 h/año`)**, total **`1.517,3 h/año`** con `capacidad_libre_acreditada: false`. Liberación/retención en `PC-TAP-1`..`PC-TAP-5` (`Q-TAP-1..3`, `REJ-TAP`).
- **Culata (`CUL-04` y `CUL-R`, sin desglose en registro):** `CUL-04` (`630 s` sin prep.: `30 s` manipulación + `600 s` `control` en `tiempos-ruta-estudio.json#/operaciones/9`) agrupa CMM, rugosímetro, extracción de limpieza y protección/bastidor sin desglose de tiempo por apoyo y con frecuencia industrial sin fijar (`operaciones-estudio.json#/operaciones/9`: *"limpieza por muestreo no fijado industrialmente"*). `CUL-R` (`210 s`) tampoco separa END/probeta por lote de la inspección 100 %. Puerta de liberación final en `CUL-04` (retención junto a detección, sin ruta de reparación).
- **Cigüeñal (`OP-140` y controles de lote):** el ciclo de `96,0 s` comprende `78,0 s` de proceso y `18,0 s` auxiliares. El desglose del proceso asigna `30,0 s` al control visual de los diez taladros de brida y `48,0 s` al resto de control y protección. Los `30,0 s` proceden de `taladrado-brida-ciguenal.json#/auxiliares_hipotesis/control_pasante_visual_diez_agujeros_s` y se imputan una sola vez, en `OP-140`. Con la preparación amortizada de `1,5 s/pieza`, la ocupación asciende a `97,5 s/pieza`. Los `48 s` permanecen en `OP-140`. La conformidad de las auditorías de lote se consulta en `PC-CIG-8`.
El catálogo registra estas seis auditorías en `laboratorio_compartido`, fuera
de las fases de estación. Los ciclos de `CUL-04`, `TAP-04` y `OP-140` conservan
`630`, `135` y `96 s/pieza` en la estación. Los `600 s` de culata y los `48 s`
de cigüeñal no se descuentan hacia `SUP-03`. La carga de equipo ya cuantificada
allí es la de tapa, `1.517,3 h/año`. La CMM de brida sigue prevista en la primera
pieza y cada `20` piezas, sin identificar ese lote con los de `1.000` o `200` y
sin duración de equipo en el registro. La extracción de `OP-120` no tiene tamaño
de lote en el registro. Esas auditorías de cigüeñal no añaden horas ni equipos
al DES. La demanda periódica de culata sigue siendo la sensibilidad ya usada
para pedir capacidad en el [presupuesto de SUP-03](distribucion-planta.md#carga-de-laboratorio-para-el-estudio).

La conformidad se consulta en la puerta de liberación correspondiente. Una
pieza o lote puede seguir retenido tras el ensayo mientras se espera el
resultado. Esa espera se imputará aparte de la ocupación del equipo y la
atención humana. Para tapa, la reserva íntegra de una persona durante cada
ensayo solo sirve como sensibilidad. La carga cuantificada de equipo sigue
limitada a tapa. La carga conjunta no tiene valor. La extracción de `SUP-03`
se adopta dedicada por corriente, aluminio frente a acero, sin número de
equipos y sin uso compartido. La compatibilidad física seguiría exigiendo
segregación o limpieza y control del blanco; esa verificación queda fuera
de este cierre.

La microdureza de `OP-70`/`OP-80` pertenece al ensayo metalográfico y no tiene
horas en el balance de recursos. Esos ensayos y los de
recepción permanecen fuera de las `1.517,3 h/año`: los `110 s` de `OP-10` y
los `60 s` de control de `CUL-R` siguen en la estación.

### Tiempos reproducibles, recursos compartidos y sensibilidad

El cálculo reproducible (`scripts/calcular_ruta_ciguenal.py`, registro `data/fabricacion/resultados/ruta-tiempos-ciguenal.json`) desglosa ciclo, preparación amortizada, trabajo directo y ocupación equivalente para el programa de [rendimiento de fabricación](rendimiento-produccion.md) (**300.000 piezas buenas/año**; `303.461` entradas con `η = 0,9906`) en `5.640 h/año` (`takt nominal de entradas = 66,908104 s/pz`; disponibilidad técnica de máquina **VDI 3423 `A_T = 99,6 %`** y factor manual **`f = 0,85`** únicamente en puestos manuales):

| Recurso funcional (sin duplicación) | Operaciones asignadas | Ocupación eq. (`s/pz`) | Operario (`s/pz`) | Unidades nom. | Parque base (`VDI 3423` / DES) | Sensibilidad `[0,80×..1,35×]` |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Recepción y END (`recepcion_ciguenal`, manual) | `OP-10` | 124,50 | 110,0 | 2 | 3 | `2..3` |
| Torno de pistas (`torno_pistas_OP20`) | `OP-20` | 55,20 | 18,0 | 1 | 1 *(+ reserva `OP-20-RES`)* | `1..2` |
| Turn-mill principal (`turn_mill_OP30_40_50`) | `OP-30, OP-40, OP-50` | **215,80** | 27,0 | **4** | **4** | **`3..5`** |
| Centro de taladrado (`centro_taladrado_OP60_110`) | `OP-60, OP-110` | 173,39 | 30,0 | 3 | 3 | `3..4` |
| Celda de inducción (`celda_induccion_OP70`) | `OP-70` | 77,20 | 15,0 | 2 | 2 | `1..2` |
| Horno revenido 36 pz/cesta (`horno_revenido_OP80`) | `OP-80` (`5.040 s` ciclo/cesta) | 140,60 | 15,0 | 3 | 3 | `2..3` |
| Rectificadora CBN (`rectificadora_cbn_OP90`) | `OP-90` (`OP-95` aparte si entra) | 191,50 | 18,0 | 3 | 4 *(3 techo + 1 DES)* | `3..4` |
| Torno de extremos (`torno_extremos_OP100`) | `OP-100` | 68,90 | 15,0 | 2 | 2 | `1..2` |
| Desbarbado y lavado (`desbarbado_lavado_OP120`) | `OP-120` | 150,60 | 75,0 | 3 | 3 | `2..4` |
| Equilibradora (`equilibradora_OP130`) | `OP-130` | 64,90 | 15,0 | 1 | 2 *(1 techo + 1 DES)* | `1..2` |
| Control final y protección (`control_final_OP140`, manual) | `OP-140` (incl. `30 s` brida) | 97,50 | 96,0 | 2 | 2 | `2..3` |
| **Total familia cigüeñal** | **`OP-10`..`OP-140`** | **1.360,09** | **434,0** | **26** | **29** *(27 techo + 2 DES)* | **Suma convencional: `6.260,09 s` (`104,33 min`; banda `21..34` uds)** |

La suma convencional en serie (`6.260,09 s`) incluye preparación amortizada y no incluye espera de formación de cesta ni enfriamiento exterior; no representa la residencia física completa. La diferencia respecto de la ocupación equivalente (`1.360,09 s/pieza`) procede principalmente del horno de revenido: `5.040 s` de ciclo por cesta de `36`, más `0,6 s/pieza` de preparación amortizada, frente a `140,60 s/pieza` de carga. Los tiempos son hipótesis de estudio: con la banda `0,80×..1,35×`, la suma de las unidades por recurso va de `21` a `34`. En el registro vigente `ruta-tiempos-ciguenal.json` (`29` unidades en acero, con **`1` torno `OP-20` en servicio** y reserva interior `OP-20-RES` sin activar), la mayor carga por unidad condicionada del parque corresponde a `OP-60/110` (`57,80 s/unidad`, frente a `55,20 s` de `OP-20` y `53,95 s` de `OP-30–50`), y el comportamiento bajo avería y manutención queda validado dinámicamente para **`I-45` y `U-45` comerciales** ([contraste simétrico en `I-45` y `U-45`](criterio-modelado-evaluacion.md#contraste-simétrico-de-continuidad-y-manutención-en-i-45-y-u-45-comerciales)). Si `PC-CIG-6` encuentra `Ra` superior a `0,25 µm` con los diámetros en cota, se añade una unidad condicional de `OP-95`, fuera del parque base, con una banda de unos `35–45 s/pieza`, sin frecuencia ni trabajo humano y sin alterar el stock de `0,30 mm`. Si el diámetro queda fuera de cota, la pieza no pasa a superacabado.

### Notas de soporte de proceso (inducción, brida, rectificado y superacabado)

El tratamiento local elegido para el caso se orienta a endurecer las pistas de
los cinco apoyos y las cuatro muñequillas después del mecanizado previo y antes
del rectificado. Como hipótesis nominal de estudio se adopta, después del
acabado, dureza superficial **≥53 HRC** y profundidad **0,7–1,5 mm hasta
450 HV**, medida desde la superficie en una sección perpendicular. No se
atribuye por defecto la misma capa a los acuerdos. Tras la inducción se incluye
un alivio a **150–180 °C durante 60 min de meseta**, seguido de enfriamiento en aire.

[Ovako](https://steelnavigator.ovako.com/steel-grades/42crmo4/pdf?variantIDs=50)
indica para su 42CrMo4 aptitud para inducción y una dureza superficial mínima de
53 HRC, y recomienda el alivio en ese intervalo de temperatura. Adoptar ese
valor para el forjado acabado, los 60 min de meseta y la banda residual con
umbral 450 HV son hipótesis propias de estudio, no propiedades garantizadas.
Como antecedente general, la
[patente US20190143398A1](https://patents.google.com/patent/US20190143398A1/en)
describe 1,5–3 mm antes de rectificado y al menos 0,5 mm tras acabado, sin
prescribir un umbral HV ni valores para este acero o esta pieza. La capa previa
debe presupuestar la retirada y distorsión del acabado.
La dureza superficial y la ausencia de fisuras se controlan por pieza; el
perfil de microdureza se mide en sección de una pieza o probeta representativa
tras el acabado. Se mide la deformación antes de rectificar. La especificación
no acredita por sí sola fatiga o desgaste de servicio. Sus datos se registran
en `data/fabricacion/resultados/especificacion-induccion-ciguenal.json` mediante
`scripts/registrar_induccion_ciguenal.py`.

Para los diez agujeros de brida se adopta taladrar después de refrentar las dos
caras hasta F002 y F170: la entrada se realiza sobre una cara mecanizada y se
dispone de la referencia axial B. Como
referencia de herramienta se usa la broca de metal duro Nachi AQRVDS
`9198601000`, Ø10 mm, punta de 135° y longitud de corte 43 mm. El
[catálogo](https://www.nachi.de/media/2023-05-02_ne-23016_tool_aquarevo_micro_bro_en_web.pdf)
indica para la columna de 42CrMo4 a 20–30 HRC 2.500 rpm y 840 mm/min con
refrigerante soluble; esa dureza se toma como hipótesis de cálculo, no como
propiedad certificada del lote.

El espesor nominal entre las caras es 16,7 mm. Una punta cónica ideal añade
`5/tan(67,5°) = 2,071 mm`; con 1 mm adicional de salida supuesto, el avance
es 19,771 mm por agujero. Los diez avances suman
`10 × 19,771 / 840 × 60 = 14,1 s`. El nominal previo de 16,3 s correspondía
al taladrado de la preforma antes de refrentar y ya no se usa para esta
secuencia. Reducir a la mitad el avance duplica la nueva partida a 28,2 s.
Para la transferencia se plantea localizar el eje A sobre los apoyos extremos
premecanizados F174 y F095, tomar la posición axial en F002 refrentada y
orientar la pieza mediante F163 para materializar C. El amarre debe dejar libres
las diez entradas y salidas; la envolvente de broca y soporte supuesto se ha
comprobado contra la pieza, no contra el útil. Tras posicionar cada agujero se
avanza, se atraviesa la brida y se retira la broca; se desbarban ambas caras.
El [criterio de estudio](definicion-tecnica-piezas.md#requisitos-propuestos-y-pendientes-1)
incluye diámetro, posición, textura y ausencia de rebaba. Se controla el paso
y las bocas en cada pieza y se comprueban diámetro, posición y textura en la
primera pieza de cada lote y cada 20 piezas como hipótesis; una pieza que no
pase se retiene para revisión.

Para estudiar la ocupación incremental se añaden como hipótesis 2 s por agujero
para posicionamiento, aproximación y retirada, y 12 s para cambio de herramienta
como en CUL-01.3: **46,1 s por pieza** incluyendo los 14,1 s de avance. Se
reservan además **30 s de trabajo manual** en un puesto de control separado,
tras liberar la máquina, para comprobar el paso y el aspecto de los diez
agujeros; las mediciones de auditoría se contabilizan aparte.
Estas cifras no incluyen carga, amarre, palpado ni preparación de lote compartidos;
un ciclo con retiradas adicionales para evacuar viruta requiere sumarlas. La
comprobación geométrica de los cilindros y su alcance figuran
en el [diseño de estudio](diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal);
el cálculo reproducible se registra en
`data/fabricacion/resultados/taladrado-brida-ciguenal.json` mediante
`scripts/calcular_taladrado_brida_ciguenal.py`.

Para desarrollar el acabado, la patente [US6878043B1](https://patents.google.com/patent/US6878043B1/en)
describe el rectificado de un cigüeñal de acero tratado en un amarre: desbaste
de apoyos, desbaste de muñequillas cuando procede, acabado de muñequillas y,
después, acabado de apoyos. Plantea un apoyo de luneta sobre un muñón y una
muela CBN como opción. Es un precedente para ordenar el estudio; no acredita
el amarre, el acceso a los acuerdos R1,5 ni los tiempos de esta pieza. Para
la textura de estudio se considera también un superacabado posterior: existen
[cabezales de piedra o cinta para cigüeñales](https://attachments.supfina.com/en/werkstuecke-en/51-workpieces/345-kurbelwelle-en.html).
La elección y el tiempo deben corresponder a las condiciones concretas del
proceso y al control de Ra.

### Restricción de las galerías

Los cuatro conjuntos de paredes del STEP contienen tramos Ø5 mm con
transiciones curvas. La continuidad superficial descrita en la ficha no
demuestra un procedimiento de fabricación, caudal o limpieza. Una broca
convencional de eje recto no reproduce por sí sola una trayectoria curva.
El cribado siguiente explica por qué se aprobó la
[concesión CIG-5](definicion-tecnica-piezas.md#concesión-geométrica-aprobada-para-fabricación-cig-5).
`OP-60` aplica cuatro taladros rectos pasantes sin tapones. La reproducción
exacta de las redes curvas del STEP original y la validación funcional de las
bocas reubicadas siguen pendientes.

La inspección de las caras tóricas en el documento abierto de Fusion da los
siguientes radios de la superficie matemática, en milímetros:

| Conjunto | Cara | Radio mayor | Radio menor |
| --- | --- | ---: | ---: |
| CIG-5-1 | F070 | 12,0695 | 2,5 |
| CIG-5-1 | F073 | 15,0 | 2,5 |
| CIG-5-4 | F089 | 12,0 | 2,5 |
| CIG-5-4 | F092 | 15,0 | 2,5 |

La lectura corresponde al cuerpo de 176 caras del documento abierto; se ha
contrastado F070 con su tipo, caja y radios registrados en
`data/definicion-piezas/resultados/interfaces-fusion.json#/ciguenal/wall_faces/F070`.
Las otras transiciones de CIG-5-2 y CIG-5-3 son NURBS: no se les atribuye
un radio de curvatura constante. Los radios matemáticos no son tolerancias ni
demuestran acceso, guiado, evacuación o acabado de un electrodo.

El cribado geométrico guardado en
`data/definicion-piezas/resultados/fabricabilidad-fusion.json#/ciguenal`
rechaza un cilindro recto Ø5 entre las bocas de cada conjunto por impactos
intermedios en caras ajenas: F097, F119, F038 y F157, respectivamente. La
comprobación usó un rayo central y 16 periféricos; no es una comprobación
continua del volumen ni del ligamento. Las prolongaciones de tres tramos
rectos tampoco reproducen los codos y pueden necesitar accesos y cierres que
no figuran en el objetivo. Estas alternativas no son una ruta para el STEP.

La electroerosión curva es una vía experimental a estudiar. [Ota et al. (2018)](https://doi.org/10.1299/jsmemmt.2018.12.B07)
describen conductos de alrededor de 5 mm con electrodo esférico y vibración en
aluminio y carburo cementado; el resumen accesible no fija un radio aplicable
a esta pieza. [Ota et al. (2015)](https://www.jstage.jst.go.jp/article/pscjspe/2015A/0/2015A_5/_pdf)
ensayan un conducto curvo en acero SKD11 con esfera Ø7 mm: no cabe extrapolar
ese electrodo al Ø5 del objetivo. Para 42CrMo4 martensítico,
[Zander et al.](https://doi.org/10.1002/maco.201910928) estudian la
integridad superficial tras electroerosión, con capa refundida y tensiones
residuales; no estudian galerías curvas. Estas referencias justifican evaluar
la tecnología y sus efectos superficiales, pero no seleccionan un proceso ni
demuestran la geometría, el estado +QT o la productividad de este caso.

[Yamaguchi et al. (2015)](https://www.jstage.jst.go.jp/article/jsmelem/2015.8/0/2015.8__1104-1_/_pdf)
ensayan en una aleación de zinc un electrodo esférico suspendido: con bola
Ø3 mm obtienen agujeros de aproximadamente Ø3,5 mm y muestran curvas de
hasta 45° mediante inclinación de la pieza. Para estas curvas parten de un
tramo recto de 15 mm y comunican tiempos posteriores a la inclinación de
5.100 a 6.970 s. Son resultados experimentales en otro material y geometría;
no acreditan la accesibilidad ni la reproducción de las cuatro redes del
cigüeñal y no se trasladan como tiempos de producción.

Como alternativa de investigación, las patentes
[US2419408A](https://patents.google.com/patent/US2419408/en) y
[JP2817319B2](https://patents.google.com/patent/JP2817319B2/en) describen
taladros rectos inclinados o combinados para lubricación de cigüeñales. Son
precedentes, no prueba de compatibilidad con este sólido ni autorización para
cambiarlo. Antes de elegir esa alternativa hay que comprobar la envolvente de
la herramienta, salida, ligamentos e intersecciones en la pieza, y resolver la
aceptación funcional de cualquier geometría distinta. El catálogo de
[Gühring](https://guhring.com/media/catalogs/PCD_Automotive_2018_EN_Internet.pdf)
ilustra operaciones de taladro de aceite de cigüeñal; no prescribe condiciones
para esta pieza ni acredita el mecanizado de sus codos.

Como cribado previo se había comparado en Fusion una red de tres cilindros rectos Ø5 mm
por cada comunicación, con dos entradas por las bocas originales y una entrada
diagonal adicional (`data/definicion-piezas/resultados/candidata-taladros-ciguenal-fusion.json`). El código del ensayo se conserva en el historial Git. Ese ensayo prolongaba `200 mm` la diagonal hasta abrir salidas no admisibles sobre muñequillas acabadas y sobre el cilindro `Ø72 mm` de contrapeso `F014`, y su suma de `5.804,000 mm³` no descontaba el relleno de los codos originales.

Sobre el estado realmente taladrado (semiacabado `Ø64,8 / Ø60,8 mm` derivado de `preforma-ciguenal-reservas-axiales.step`), la comprobación BRep en Fusion (`scripts/evaluar_concesion_galerias_ciguenal_fusion.py` y `scripts/registrar_concesion_galerias_ciguenal.py`, registro `data/definicion-piezas/resultados/concesion-galerias-ciguenal-fusion.json`) cierra `OP-60` en dos pasos:

1. **Rechazo geométrico de taladros ciegos y diagonales:** entrar por las bocas originales con vástago `Ø5 mm` y porta `Ø16 × 60 mm` colisiona con los brazos y contrapesos (`44,0–690,6 mm³` de interferencia del vástago y `1.359,8–8.401,5 mm³` del porta, especialmente en `F125/F147` frente al contrapeso `R80`); la variante diagonal con salida por cara de brazo tampoco aloja el porta `Ø16 × 60 mm` en el vano de `45 mm` y añade un tapón ausente en el objetivo.
2. **Concesión geométrica aprobada para `OP-60` (`4` taladros rectos pasantes `Ø5 mm`, `0` tapones):** cada red pasa en línea recta desde la muñequilla hasta la generatriz opuesta del apoyo principal (`y = 0`, reubicando `180°` cuatro bocas), deja exactamente dos cuerpos exteriores en el booleano contra preforma y semiacabado, conserva ligamentos positivos sin solape entre redes y presenta **`0,0 mm³` de interferencia** con el porta `Ø16 × 60 mm` a `8` y `10 mm` de vuelo fuera de `Ø60,8 mm`. Las coordenadas, longitudes, márgenes, ligamentos detallados y el balance volumétrico completo figuran en la [concesión geométrica aprobada para fabricación (`CIG-5`)](definicion-tecnica-piezas.md#concesión-geométrica-aprobada-para-fabricación-cig-5) y en `data/definicion-piezas/resultados/concesion-galerias-ciguenal-fusion.json` (`#/option_c_4straight_approved` y `#/option_c_totals`).

La operación de taladrado se asigna a `OP-60` en el centro de taladrado mediante broca de metal duro integral para agujeros inclinados tipo [Sandvik CoroDrill® 865 Ø5 mm](https://www.industrysourcing.com/article/boosting-production-inclined-oil-holes-crankshafts?email=%5BEMAIL%5D), con condiciones nominales de partida de catálogo para acero ISO P (`vc = 80 m/min`, `f = 0,20–0,28 mm/rev`, adoptando `0,22 mm/rev` como hipótesis nominal de ciclo). La fuente documenta capacidad industrial en producción en serie de cigüeñales para agujeros inclinados de `Ø5–8 mm`, pero el caso concreto a `Ø5 mm` citado en el artículo corresponde a fundición `GGG80`, por lo que las condiciones de corte sobre `42CrMo4 +QT`, la vida de herramienta y el fresado/chaflanado previo de entrada en plano inclinado (`28,269°` / `33,964°`) requieren validación de proceso, así como la verificación hidráulica y de fatiga de las bocas reubicadas en el motor.

## Tapa de culata

La tapa llega como una pieza de aluminio obtenida por inyección a alta presión,
con material adicional en las superficies que se mecanizan. La ruta amplía
siete taladros pasantes de Ø7 a Ø10 mm y planea las nueve superficies que
forman la junta con la culata. Ambas operaciones se realizan en el mismo
centro de mecanizado. El montaje posterior de tapa y culata no forma parte de esta ruta.

La [ficha de la tapa](definicion-tecnica-piezas.md#ficha-de-tapa-de-culata)
identifica la pieza de entrada y la geometría final. El
[diseño de estudio](diseno-fabricacion-estudio.md) define cómo localizarla y
sujetarla durante el corte. La consulta de herramientas de la tapa (`data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json`)
conserva las recomendaciones de catálogo y sus límites.

### Material y consulta ToolGuide

- **Material prescrito:** EN 1706 AC-46000-D-F, EN AC-Al Si9Cu3(Fe), inyección a alta presión, estado F.
- **Rótulo en CoroPlus ToolGuide:** `L-2630` bajo `Estándares de materiales → Nacional → UNE`, grupo `N1.3.C.AG`, dureza nominal `80 HB` (alias unívocos en pantalla: `EN AC-46000`, `AlSi9Cu3` y `G-AlSi9Cu3`).
- **Procedencia de las herramientas:** CoroPlus Tool Library es el catálogo
  de conjuntos de herramienta. Se consultaron por separado la fresa de
  planeado y el conjunto de mandrinado. Las referencias elegidas aparecen
  en la tabla de operaciones; tenerlas en el catálogo no acredita por sí
  solo su montaje físico o funcionamiento en la máquina.

### Operaciones y parámetros de corte

Mandrinar es ampliar y terminar un agujero existente mediante una herramienta
de corte. Planear es mecanizar una superficie plana; aquí, las caras de unión
con la culata. La tabla siguiente separa cortes y manipulaciones del amarre.

La referencia funcional del puesto de tapa es un centro de mecanizado universal
de 28 kW y 18.000 1/min. Hace tanto el mandrinado como el planeado con el cabezal,
las barras y la fresa ya elegidos; no hay una mandrinadora aparte.
La máquina del mandrinado es una asignación de este estudio, no una
recomendación devuelta por ToolGuide.

1. **Ampliación y mandrinado de los 7 taladros pasantes ($\varnothing 7\text{ mm} \to \varnothing 10\text{ mm}$, profundidad $11,5\text{ mm}$):**
   - ToolGuide no devolvió herramienta. El cierre es CoroBore® 824 XS. El cabezal `C3-R824XS06-016` ajusta 1 mm en radio. La barra `CXS-06-06 030TC05` tiene mango de 6 mm, $D_\min = 6\text{ mm}$ y anchura funcional 3 mm, así que corta de $\varnothing 6\text{ mm}$ a $\varnothing 8\text{ mm}$. La barra `CXS-06-08 030TC05` tiene el mismo mango y $D_\min = 8\text{ mm}$, y con el mismo ajuste llega a $\varnothing 10\text{ mm}$. El asiento admite `TCEX 05 01 01L-F`; esa plaquita no existe en H10. Se usa `TCEX 05 01 01L-F 1125`.
   - La ficha de la 1125 publica, para el grupo que muestra, $a_p = 0,05\text{–}0,80\text{ mm}$, $f_n = 0,05\text{ mm/rev}$ y $v_c = 200\text{ m/min}$. Con $a_p \le 0,80\text{ mm}$ hacen falta tres pasadas: $\varnothing 7 \to 8\text{ mm}$ ($0,50\text{ mm}$), $\varnothing 8 \to 9,6\text{ mm}$ ($0,80\text{ mm}$) y $\varnothing 9,6 \to 10\text{ mm}$ ($0,20\text{ mm}$). La longitud de corte es 12,5 mm. Los siete taladros de cada pasada suman 13,20 s, 15,83 s y 16,49 s. El cambio de barra y el segundo ajuste del cabezal usan los mismos 30 s de manipulación. ToolGuide no devolvió máquina.

2. **Planeado de la junta sobre las 9 caras coplanarias (sobreespesor $1,5\text{ mm}$):**
   - El metal a mecanizar sobre las 9 caras suma un área de $47.050,75\text{ mm}^2$, lo que representa un volumen de corte efectivo de:
     $$V = 47.050,75\text{ mm}^2 \times 1,5\text{ mm} = 70.576,1\text{ mm}^3 = 70,576\text{ cm}^3$$
   - Con la tasa de arranque de viruta $Q = 1.270\text{ cm}^3\text{/min}$ ($21,167\text{ cm}^3\text{/s}$) obtenida en ToolGuide para la fresa **CoroMill® 245 `R245-160Q40-12H`** con 16 plaquitas **`R245-12 T3 E-AL H10`** ($v_c = 830\text{ m/min}$, $v_f = 6.260\text{ mm/min}$, centro de mecanizado universal 28 kW, 18000 1/min), la **residencia de corte del metal es $3,33\text{ s}$** ($70,576 / 21,167 = 3,334\text{ s}$). Los $9,344\text{ s}$ corresponden al hueco del rectángulo envolvente ($566,9 \times 270\text{ mm}$) recorrido a avance de trabajo ($6.260\text{ mm/min}$), no al aire entre caras. *(Segunda recomendación de contraste: CoroMill® 200 `RA200-114R38-13M` con 10 plaquitas `RCKT 13 04 00-WM H10F`).*
   - La pasada es única, de $1,5\text{ mm}$. El disco del apriete de $7.500\text{ N}$ mide $\varnothing 12\text{ mm}$ ($113\text{ mm}^2$). A la misma tasa, esa huella son $0,008\text{ s}$ y el resto de las nueve caras, $3,326\text{ s}$. El traslado de ese apriete ocupa $30\text{ s}$. Cada manipulación manual de amarre de esta ruta usa ese mismo tiempo de estudio.

### Antecedente de TAP-01: subtotal de corte y manipulación

Esta secuencia dio el subtotal histórico de 228,85 s. Para la ocupación del
centro, usa el [ciclo repetitivo preliminar](#ciclo-repetitivo-preliminar-de-la-tapa).

| Fase / Op. | Operación | Referencia y amarre | Herramienta | Plaquita | Máquina | Condiciones de corte | Residencia (s) |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| 1 | Amarre | A, tres contactos en el plano de entrada; B, dos contactos en la cara de normal exterior −X; C, un contacto. Tres aprietes de 2.500 N sobre la junta | — | — | — | Manual, 30 s por manipulación | 30,0 |
| 2 | Mandrinado $\varnothing 7 \to 8\text{ mm}$, siete taladros | A, B y C. Los tres aprietes de 2.500 N siguen puestos | `C3-R824XS06-016` + `CXS-06-06 030TC05` | `TCEX 05 01 01L-F 1125` | Centro de mecanizado universal 28 kW, 18 000 1/min | $v_c = 200\text{ m/min}$, $f_n = 0,05\text{ mm/rev}$, $a_p = 0,50\text{ mm}$ | 13,20 |
| 3 | Cambio a la barra de $\varnothing 8\text{ mm}$ | Mismo amarre | `CXS-06-08 030TC05` en el mismo cabezal | La misma plaquita | — | Manual, 30 s | 30,0 |
| 4 | Mandrinado $\varnothing 8 \to 9,6\text{ mm}$, siete taladros | Mismo amarre | `C3-R824XS06-016` + `CXS-06-08 030TC05` | `TCEX 05 01 01L-F 1125` | Centro de mecanizado universal 28 kW, 18 000 1/min | $v_c = 200\text{ m/min}$, $f_n = 0,05\text{ mm/rev}$, $a_p = 0,80\text{ mm}$ | 15,83 |
| 5 | Ajuste del cabezal a $\varnothing 10\text{ mm}$ | Mismo amarre | El mismo | La misma plaquita | — | Manual, 30 s | 30,0 |
| 6 | Mandrinado $\varnothing 9,6 \to 10\text{ mm}$, siete taladros | Mismo amarre | `C3-R824XS06-016` + `CXS-06-08 030TC05` | `TCEX 05 01 01L-F 1125` | Centro de mecanizado universal 28 kW, 18 000 1/min | $v_c = 200\text{ m/min}$, $f_n = 0,05\text{ mm/rev}$, $a_p = 0,20\text{ mm}$ | 16,49 |
| 7 | Retirar los tres aprietes y poner el de 7.500 N en la posición 1 | $(−114,100; −39,250; 86,950)\text{ mm}$. A, B y C se mantienen | — | — | — | Manual, 30 s | 30,0 |
| 8 | Planeado de la junta fuera del disco de la posición 1 | Pasada única de 1,5 mm. La segunda recomendación es CoroMill® 200 `RA200-114R38-13M` | CoroMill® 245 `R245-160Q40-12H` | `R245-12 T3 E-AL H10`. Segunda: `RCKT 13 04 00-WM H10F` | Centro de mecanizado universal 28 kW, 18 000 1/min | $n = 1.620\text{ rpm}$, $v_c = 814,6\text{ m/min}$, $f_z = 0,2415\text{ mm/diente}$, $v_f = 6.260\text{ mm/min}$, $a_p = 1,5\text{ mm}$ | 3,32 |
| 9 | Traslado del apriete de 7.500 N a la posición 2 | $(−9,700; −33,650; 86,163)\text{ mm}$. A, B y C se mantienen | — | — | — | Manual, 30 s | 30,0 |
| 10 | Planeado de la huella $\varnothing 12\text{ mm}$ de la posición 1 | Misma pasada de 1,5 mm. Huella $113\text{ mm}^2$ | CoroMill® 245 `R245-160Q40-12H` | `R245-12 T3 E-AL H10` | Centro de mecanizado universal 28 kW, 18 000 1/min | Las de la fila 8 | 0,01 |
| 11 | Desamarre y descarga | Se retiran los aprietes | — | — | — | Manual, 30 s | 30,0 |

$$\sum = 30 + 13,20 + 30 + 15,83 + 30 + 16,49 + 30 + 3,32 + 30 + 0,01 + 30 = \mathbf{228,85\text{ s}}$$

### Alcance del subtotal y operaciones de salida de la tapa

Los **228,85 s son únicamente un subtotal histórico de corte efectivo (`V/Q`) y seis
manipulaciones** (`180 s`), no el ciclo activo ni la base para dimensionar puestos. El ciclo
repetitivo preliminar vigente de `TAP-01` (**`442,072 s/pieza`**, o **`443,272 s/pieza`** de
ocupación equivalente incluida la preparación amortizada de campaña), etiquetado explícitamente como
**`ciclo_preliminar_no_liberado`**, completa ese alcance según se tabula inmediatamente debajo en
el [ciclo repetitivo preliminar](#ciclo-repetitivo-preliminar-de-la-tapa). Los `180 s` manuales
iniciales ya incluyen amarre inicial en A/B/C (cuyos `30 s` siguen siendo hipótesis por verificar
para esa colocación completa), cambio de barra, ajuste radial, los dos traslados de apriete y el
desamarre con descarga; no añadir otra descarga. Son tiempos por pieza, salvo que una organización
por lotes distinta se defina y compruebe expresamente. La profundidad de corte de `12,5 mm` ya
contiene `1 mm` adicional sobre los `11,5 mm` de entrada; antes de añadir aproximación debe
repartirse ese milímetro entre entrada y salida para evitar contarlo dos veces.

Los 45,52 s de mandrinado (tres pasadas de 13,20 s, 15,83 s y 16,49 s sobre
los siete taladros) adoptan $v_c = 200\text{ m/min}$ y $f_n = 0,05\text{ mm/rev}$
como hipótesis de estudio procedente de la ficha de TCEX 05 01 01L-F 1125 (grupo
ISO M), justificada por la ausencia de calidad H10 para el microasiento CXS.
La descripción de [CoroBore 824 XS](https://www.sandvik.coromant.com/en-us/tools/boring-and-reaming-tools/fine-boring-tools/corobore-824-xs)
y las [indicaciones de aplicación](https://www.sandvik.coromant.com/en-us/knowledge/boring/how-to-apply-boring)
no certifican esos valores para aluminio ISO N AC-46000. Se conservan como hipótesis
técnica de proyecto, señalando el ensayo de taller como comprobación necesaria
para validar desgaste y formación de filo de aportación.

La lectura de la preforma en Fusion confirma 2.102,632887 cm³, 143 caras y
siete cilindros Ø7 con ejes (0; 0,139173; 0,990268), paralelos a la normal
de junta. CoroPlus Tool Library muestra el conjunto C3-R824XS06-016 con
CXS-06-06 030TC05, calidad 1125 y longitud utilizable 30 mm. Esa lectura
no valida alcance sin colisiones, refrigeración ni el acoplamiento al husillo.
Hace falta orientar la pieza o el husillo para mecanizar según esos ejes;
no basta prescribir un centro vertical sin esa orientación.

Los parámetros de planeado se consolidan para el avance de `6.260 mm/min` (Ø160 mm, 16 plaquitas,
$n = 1.620\text{ min}^{-1}$): velocidad de corte $v_c = 814,6\text{ m/min}$ y avance por diente
$f_z = 0,2415\text{ mm/diente}$ (frente a los nominales de pantalla $830\text{ m/min}$ y
$0,242\text{ mm}$). El tiempo de planeado se calcula por la longitud real de trayectorias a avance
de trabajo, incluidos tramos en aire, entradas, retiradas y enlaces (`3.282,578 mm` = `31,462 s`),
no mediante `V/Q` (`3,33 s`) ni por el hueco de caja (`9,344 s`, menor que dos tramos rectos de
`566,9 mm`, `10,867 s`). Para un disco de corte Ø160 y un apriete idealizado Ø12, sus centros
requieren al menos `86 mm` de separación en proyección si sus alturas interfieren, antes de añadir
holgura y considerar el cuerpo real del apriete y el portaherramientas; la exclusión revisada
`R100` resuelve el contorno alrededor de `JI1` y el traslado entre `JI1/JI2` conserva las
referencias A/B/C en equilibrio unilateral. El cálculo presupuesta el ciclo sin constituir un
programa NC liberado ni validar colisiones continuas en CAM.

### Ciclo repetitivo preliminar de la tapa

Se mantiene un cabezal con cambios de barra y reglajes por pieza. El útil
orienta la pieza +8° alrededor de X, con transformación
`xm=x; ym=y cos8°−z sen8°; zm=y sen8°+z cos8°`.
Los ejes de taladro quedan paralelos a Z. La ruta abierta pasa por
`(179,375;−80,376)`, `(179,375;125,624)`, `(−83,525;125,624)`,
`(−83,525;−80,376)`, `(−320,025;−92,376)`, `(−320,025;157,624)` y
`(−365,025;157,624)` mm: 1.206,704 mm. La segunda pasada invierte el
orden; la tercera repite la primera. El avance va de z=80,141 a 92,641 mm,
repartiendo el milímetro adicional entre 0,5 mm de entrada y 0,5 mm de salida.

Se propone plano rápido z=55,641 y punto de acceso/cambio P=(0;0;0),
como coordenadas funcionales relativas a esta definición, no coordenadas
de máquina liberadas. El rápido supuesto es 40 m/min. Cada pasada vuelve
a P para permitir la intervención manual. La comprobación de referencias
es manual en el útil, presupuestada en 24 s; no supone una sonda montada
en husillo con cambios de herramienta omitidos.

El planeado se calcula por trayectoria a 6.260 mm/min, sin sumar V/Q.
El centro describe cuatro rectas para las bandas superior, inferior a
derecha/izquierda y resaltes, un círculo R100 alrededor de JI1 y, tras
trasladar el apriete a JI2, un segmento perpendicular a JI1–JI2 de 640 mm.
Las coordenadas y los enlaces se conservan en el módulo de cálculo interno
`scripts/calcular_ciclo_tapa.py` y en `/mecanizado_preliminar` del balance
canónico. Las entradas de las
rectas y del arco parten de fuera de la caja de material a la cota de
corte; no se propone penetración axial de la fresa en metal.

La exclusión revisada R100 reserva 4 mm ante una envolvente R90 y zapata
Ø12; respecto al corte nominal Ø160 conserva un residual R20. El segundo segmento
barre ese residual con distancia mínima de 104,553 mm a JI2. La longitud
a avance es 3.282,578 mm. Se comprobó la cobertura ideal de tres bandas
envolventes con malla de 2 mm: distancia máxima de 53,353 mm al recorrido,
menor que 80 mm incluso añadiendo 1,415 mm de radio de celda. Es una
comprobación geométrica de cobertura, no simulación física de colisiones.

| Bloque de TAP-01 | Tiempo de estudio, s/pieza | Naturaleza |
| --- | ---: | --- |
| Seis manipulaciones originales | 180,000 | Hipótesis conservada |
| Ajuste a Ø9,6, cambio a fresa y vuelta a barra/Ø8 | 120,000 | Cuatro intervenciones de 30 s; cierra el estado de la pieza siguiente |
| Referencias en el útil | 24,000 | Presupuesto manual |
| Mandrinado de tres pasadas | 45,522 | Fórmula con condiciones de corte aún por validar para ISO N |
| Trayectorias de planeado, incluido residual | 31,462 | Longitud/avance supuesto |
| Rápidos y accesos a P | 16,088 | Longitud/40 m/min, sin atribuir ese rápido a fabricante |
| Aceleración y arranques de husillo | 25,000 | Reserva temporal explícita, pendiente de simulación o cronometraje |
| **Ciclo repetitivo preliminar** | **442,072** | Ocupación del centro; incluye 324 s manuales |

La preparación del útil por campaña se presupuesta aparte en 1.200 s por
1.000 tapas, equivalente a 1,2 s/pieza; no sustituye los reglajes manuales
por pieza ya incluidos. La ocupación para capacidad de `E0` era 443,272 s/pieza.
La variante de cuatro conjuntos preajustados en ATC (`E1`, `310,072 s` de ciclo,
`311,272 s` de ocupación, `144 s` manuales y `5` centros validados bajo VDI 3423 / DES; `6` en el histórico previo con `0,85`) queda
**adoptada como línea base del inventario y del encaje comercial `U-45-COM` e `I-45-COM`** (sujeta
a montajes, preparación y verificación de envolvente propios), mientras que `E0`
permanece en `balance-tapa.json` como antecedente histórico cuantificado.

El ciclo revisa el contacto JA2 para evitar la estrecha condición de
Ø18,6 mm de su posición anterior. Se propone JA2=(160;−55) mm en el plano
de junta, equivalente a (160;−43,241661;87,510905) mm en el CAD de entrada,
con los mismos 2.500 N. Fusion comprueba centro y 72 puntos del perímetro
de su disco Ø12 sobre la cara 5, en su plano real z=80,641179 mm.
Con los apoyos originales, el equilibrio de precarga da reacciones
A1=2.647,026 N, A2=2.437,739 N y A3=2.415,234 N; las laterales permanecen
3.000, 3.000 y 2.000 N. Todas son positivas y las presiones quedan por
debajo de los 80 MPa de estudio. La variante usada en este ciclo está en
`/revision_JA2` del balance y la posición anterior en el
[registro de amarre base](diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio).
No se ha aplicado fuerza de corte, peso, fricción ni deformación.

La separación mínima entre un eje y las zapatas JA es ahora 29,072 mm:
una envolvente hipotética Ø40 de cabezal deja 3,072 mm radiales ante la
zapata Ø12. Para conservar el planeado, la envolvente radial real de fresa
y portaherramientas en la altura del apriete debe quedar dentro de R90
para conservar el margen de 4 mm con la nueva exclusión R100.
Ninguna de esas envolventes se acredita solo con el código comercial o
el mango Capto C3. Si no se
cumplen, hay que cambiar herramienta, ubicación/forma del apriete o
trayectoria y recalcular el ciclo. También quedan por comprobar los
cuerpos completos de apoyos y aprietes laterales, el husillo y el traslado
sin pérdida de referencias. No se declara el conjunto libre de colisiones.

Se reserva funcionalmente centro con cuna a 8°, recorridos al menos
800×700×500 mm y mesa útil para pieza, apoyos y aprietes. Las trayectorias
incluyen entradas que exceden la caja de pieza; 567 mm de pieza no bastan
para elegir carrera X. La referencia 28 kW/18.000 min⁻¹ no selecciona
máquina; la interfaz del husillo exige adaptación comprobada al conjunto.

### Validación digital y alcance de los ensayos pendientes

Se dispone de los modelos exportados de CoroPlus para mandrinado
([`tapa-mandrinado.stp`](../data/cad/herramientas/tapa-mandrinado.stp): `C3-R824XS06-016`,
`CXS-06-06 030TC05`, `TCEX 05 01 01L-F 1125`) y planeado
([`tapa-planeado.stp`](../data/cad/herramientas/tapa-planeado.stp): cuerpo `R245-160Q40-12H` con
16 plaquitas `H10`, sin portafresa). Su procedencia, huella y mediciones en Fusion se recogen en
`data/fabricacion/resultados/validacion-tapa.json` (el script de captura
`scripts/fusion_validar_fresa_tapa.py` se retiró tras registrar la huella) y se publican en SQLite
mediante:

```powershell
.\scripts\uv.ps1 run --locked python scripts/validar_fabricacion_tapa.py
```

En mandrinado, las copias transitorias del cabezal desplazado conservadoramente `1 mm` hacia
`JA1`, `JA2` revisado y `JA3` arrojan volumen de intersección nulo en 63 poses discretas (siete
ejes, tres cotas axiales y tres zapatas para el primer montaje a `Ø8`), sin certificar barrido
continuo, rotación completa, segunda barra, husillo, cuerpos completos de apriete ni sujeción
bajo fuerza de corte. En planeado, la criba alrededor de `JI1` invalida el arco `R90` y valida la
trayectoria vigente **`R100`** sin intersección en las doce poses angulares; con el vértice de las
plaquitas sobre el plano de corte (`z = 82,141 mm`), el frente metálico del cuerpo queda en
**`z = 80,057 mm`** (fuera de la preforma bruta hacia el husillo). El detalle dimensional en Fusion
y la auditoría mecánica/OCCT completa (`data/fabricacion/resultados/mecanica-tapa.json`) se
mantienen en el [diseño de estudio](diseno-fabricacion-estudio.md#auditoría-mecánica-del-amarre-base-colisiones-y-revisión-estabilizada):
al detectar dicha auditoría colisión de la zapata lateral base con el cilindro de fresa y flexión
excesiva bajo `JI1`, el amarre de `TAP-01` permanece condicionado a aplicar
**`revision_estabilizada`** (reubicación de zapatas laterales, secuencia solapada `JI1+JI2` y
contrapuntos) antes de liberar CAM o fabricación. El barrido continuo y el portaherramientas
completo se reservan a CAM y taller.

La norma **UNE-EN ISO 13715:2019** rige la indicación y dimensionamiento de bordes.
Se adopta como prescripción funcional de estudio el matado de aristas en el
intervalo [−0,20; 0,0] mm en las 14 bocas de taladro y en el contorno de junta,
asegurando bordes sin filo cortante ni desprendimiento de virutas hacia la distribución,
sin invadir destructivamente el ancho de sellado de las nueve caras coplanarias.

No se han realizado ensayos físicos de corte, lavado, extracción, secado,
rigidez o cronometraje. Las tolerancias dimensionales, geométricas, de acabado
y de limpieza se incorporan como decisiones funcionales del TFG para definir la
ruta, el utillaje y los controles, distinguiéndolas de las pruebas de taller.
El registro de validación conserva esas comprobaciones y sus fuentes.

Se establece la siguiente secuencia funcional posterior como propuesta de
estudio. El presupuesto temporal se calcula en `scripts/calcular_balance_tapa.py`
y se conserva en `data/fabricacion/resultados/balance-tapa.json` con estado explícito
**`ciclo_preliminar_no_liberado`**. Esa ejecución también actualiza
`/programa_comun/ampliacion_tapa` en `data/emplazamiento/envolvente-planta-preliminar.json`.
Son hipótesis
de proyecto sujetas a cronometraje y prueba de proceso; no tiempos de proveedor
ni valores heredados de culata. Se presupone una campaña de 1.000 tapas para
amortizar preparación, separada del lote de cuatro tapas del lavado.

| Operación | Recurso y método propuesto | Control y frecuencia propuesta | Tiempo y fundamento |
| --- | --- | --- | --- |
| Recepción TAP-R | Área común, posición identificada de tapa; comprobar lote, material, reserva y daños | Documentación por lote y examen visual por pieza; verificación de sobreespesor 1,5 mm en junta (`s_min − U ≥ 1,10 mm`) | 90 s/pieza: 20 manipulación + 45 visual/trazabilidad + 25 medición; preparación 600 s/campaña (`90,6 s` eq.) |
| Mecanizado `TAP-01` | Centro único (base `E1` ATC 4 conjuntos preajustados), A/B/C y herramientas de la tabla; pieza orientada 8° respecto de la configuración CAD | Referencias tras carga y tras traslado de aprietes; primera pieza tras reglaje y cambio de herramienta | **Escenario activo `E1` ATC: ciclo `310,072 s/pieza`**, **ocupación `311,272 s/pieza`** (`144 s` manuales). Antecedente `E0`: `442,072 s` ciclo / `443,272 s` ocupación |
| Desbarbado TAP-02 | Banco con soporte que preserve la junta; rascado localizado de las 14 bocas y bordes de las nueve caras, sin asignar chaflán dimensional | Visual por pieza de rebabas, rayas y aristas; matado de borde [−0,20; 0,0] mm según ISO 13715 | 191,995 s/pieza: 25 manipulación + 35 bocas + 87,995 contorno + 9 aspiración + 5 cambios + 30 visual; preparación 300 s/campaña (`192,295 s` eq.) |
| Lavado, aclarado y secado TAP-03 | Cámara acuosa dedicada, drenaje y secado de ambas caras y taladros; química compatible con aluminio | Visual por pieza de viruta libre, humedad y manchas; auditoría gravimétrica ISO 16232 cada 300 piezas | 210 s/lote de cuatro: 80 carga/descarga + 35 lavado + 20 aclarado + 15 drenaje + 60 secado; `53,1 s/pieza` de ocupación, `20 s/pieza` manual (`376,827 s` residencia incl. `166,227 s` espera de lote); preparación 600 s/campaña |
| Control final TAP-04 | Soporte de metrología, medición de siete diámetros y posiciones, plano común de junta y rugosidad; CMM, calibres y rugosímetro | 100 % visual, calibres pasa/no pasa para Ø10 H11 (`+0,090/0,000 mm`), comparadores para planitud (≤ 0,05 mm) y rugosímetro (Ra ≤ 1,6 µm junta, Ra ≤ 3,2 µm taladros); auditoría CMM cada 20 piezas | 90 s/pieza de comprobaciones: 20 visual + 22 referencias/plano + 28 diámetros + 20 rugosidad; preparación 600 s/campaña para el conjunto TAP-04 |
| Identificación y protección, incluida en TAP-04 | Identificar lote, revisión y estado en portapiezas; separadores y cubierta limpia sin contacto con junta; bastidor de planta | Por pieza, comprobar identificación, sequedad, protección y estado de liberación | 45 s/pieza de manipulación, identificación y protección; **TAP-04 completo `135,6 s/pieza`** eq. (`135 s` proceso + `0,6 s` prep.). No sumar de nuevo esos 45 s |

El contorno exterior medido en Fusion sobre el STEP de entrega suma
4.399,730 mm (nueve planos de junta, solo bucles exteriores; los taladros
se cuentan por sus 14 bocas). La velocidad de rascado de 50 mm/s y los
2,5 s/boca son hipótesis: el contorno exige 87,995 s, en lugar de asignar
el mismo tiempo a caras de perímetro muy distinto. La accesibilidad del
útil y el estado de arista deben comprobarse sin alterar la junta.

Para lavado se estudian cuatro tapas de canto, inclinadas 15°, paso
175 mm. Una caja conservadora de pieza 567×270×86 mm, con 50 mm libres
por extremo de la envolvente del lote, cabe aritméticamente en una cámara
800×800×600 mm. Esa comprobación no demuestra acceso de chorros, drenaje
o secado. [NOYEN Compact 800](https://www.noyen.com/machines/compact-800/)
publica cesta de esas dimensiones y cuerpo exterior 3.800×2.600×2.950 mm;
no publica un ciclo que valide los 210 s propuestos. Se prevé transferir la
cesta apoyada en carro, sin atribuir una elevación manual del lote al operario.
Con llegada regular, la espera máxima de formación es tres intervalos
entre tapas (`166,227 s` para una llegada regular con intervalo `443,272 / 8 = 55,409 s`);
no se añade esa espera a la ocupación de la lavadora, pero sí computa en la
residencia física total en serie (**`1.238,593 s`** = `20,64 min`).

Las auditorías propuestas añaden `300 s` CMM cada 20 piezas (`15 s/pieza`) y `900 s`
de extracción cada 300 piezas (`3 s/pieza`), equivalente sobre `303.461 entradas/año`
a **`1.264,4 h/año` de CMM y `252,9 h/año` de extracción (`1.517,3 h/año` de laboratorio)**.
Son carga adicional compartida del laboratorio; no se presume capacidad libre.
El tiempo de extracción presupuestado no prueba recuperación o eficacia
del método. Un cambio de frecuencia o método modifica la carga.

El lavado sigue al desbarbado. Manipular después con guantes y apoyos limpios;
si un control o retoque recontamina la pieza, repetir la limpieza necesaria
antes de liberarla. Retener no conformes en posición segregada junto a su
detección, con identificación y bloqueo de expedición; no se define reparación.

La [limpieza acuosa industrial de tapas HPDC documentada por NOYEN](https://www.noyen.com/case-study/final-cleaning-of-aluminum-covers-and-housings-for-car-electronic-control-unit-ecu/)
apoya estudiar lavado, aclarado y secado, pero corresponde a otras piezas.
Conforme a [ISO 16232:2018](https://www.iso.org/standard/70267.html), se adopta
un límite gravimétrico residual de estudio de masa total ≤ 3,0 mg/tapa (partículas
metálicas < 100 µm y no metálicas < 200 µm). Quedan fijadas en el estudio las
prescripciones funcionales de diámetros (**Ø10 H11, `+0,090 / 0,000 mm` según ISO 286-2**), localización (Ø0,20 mm respecto a A|B|C),
planitud de junta (≤ 0,05 mm), cota mecanizada (N·x = 82,141 ± 0,10 mm), rugosidad
(Ra ≤ 1,6 µm en junta y Ra ≤ 3,2 µm en taladros), aristas ([−0,20; 0,0] mm) y limpieza (≤ 3,0 mg).
El control dimensional en puesto y las auditorías de laboratorio CMM/gravimétrica
cierran la cadena de aseguramiento de calidad, reservando a taller la cualificación física
de penetración de chorros y cronometraje in situ.

#### Controles de parada, cuarentena y flujo de calidad de la tapa (`PC-TAP-1` a `PC-TAP-5`)

```mermaid
flowchart TD
    IN[Preforma AC-46000 HPDC] --> PC1{"PC-TAP-1: Recepción TAP-R\nReserva s_min−U≥1,10 mm, Ø7≤7,50"}
    PC1 -- Conforme --> OP1[TAP-01: Mandrinado Ø7→Ø10 H11 + Planeado R245]
    PC1 -- No conforme --> QT1[Q-TAP-1: Retención lote recepción]
    OP1 --> PC2{"PC-TAP-2: Primera pieza / ajuste\nPlanitud ≤0,05, N·x=82,141±0,10, P/NP Ø10 H11"}
    PC2 -- Desviado --> AJ[Reajuste / parada amarre]
    AJ --> OP1
    PC2 -- Conforme --> OP2[TAP-02: Desbarbado 14 bocas y 4.399,7 mm]
    OP2 --> PC3{"PC-TAP-3: Visual rebabas / aristas\nISO 13715 [−0,20; 0,0] mm, sin rayado junta"}
    PC3 -- Rebaba / defecto leve --> OP2
    PC3 -- Daño en junta --> REJ[REJ-TAP: Cuarentena / segregación rechazo]
    PC3 -- Conforme --> OP3[TAP-03: Lavado acuoso lote 4 tapas]
    OP3 --> PC4{"PC-TAP-4: Secado + Auditoría ISO 16232\nResiduo ≤3,0 mg, <100/<200 µm c/300 pz"}
    PC4 -- Humedad o residuo alto --> OP3
    PC4 -- Conforme --> OP4[TAP-04: Control final, Ra, CMM c/20 pz y protección]
    PC4 -- Lote fuera de límite --> QT2[Q-TAP-2: Cuarentena lote lavado]
    OP4 --> PC5{"PC-TAP-5: Liberación final\n100 % P/NP, planitud, Ra, trazabilidad"}
    PC5 -- Conforme --> OUT[Bastidor terminado liberado]
    PC5 -- No conforme --> QT3[Q-TAP-3: Segregación no conforme]
```

#### Resumen reproducible de recursos, residencia, sensibilidad y escenarios de `TAP-01`

Para el programa de [rendimiento de fabricación](rendimiento-produccion.md) (`300.000` buenas/año; `303.461` entradas con `η = 0,9906`), apertura `5.640 h/año` (`takt nominal = 66,908104 s/entrada`), **VDI 3423 `A_T = 99,6 %`** en máquina CNC y **`f = 0,85`** únicamente en puestos manuales (tabla activa `E1` de `balance-tapa.json`):

| Operación | Ocupación eq. (`s/pz`) | Residencia física (`s/pz`) | Operario (`s/pz`) | Unidades nom. | Parque vigente (`VDI 3423` / `f`) | Sensibilidad `[0,80×..1,35×]` | Superficie (`m²`) |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| `TAP-R` (manual) | `90,600` | `90,600` | `90,000` | `2` | `2` *(en común: 7)* | `2..3` | `21,0` *(incremento `21,0`)* |
| **`TAP-01` (E1 activo, ATC)** | **`311,272`** | `311,272` | `144,000` | **`5`** | **`5`** | **`4..7`** | **`320,0`** |
| `TAP-02` (manual) | `192,295` | `192,295` | `191,995` | `3` | `4` | `3..5` | `36,0` |
| `TAP-03` (lote `4`) | `53,100` | `397,363` | `20,000` | `1` | `1` | `1..2` | `49,0` |
| `TAP-04` (manual) | `135,600` | `135,600` | `135,000` | `3` | `3` | `2..4` | `31,5` |
| **Total familia tapa (`E1`)** | **782,867** | **1.127,130** | **580,995** | **14** | **15** | — | **`1.517,3 h/año` lab. (`CMM` + ext.)** |

El parque vigente y `recuento-puestos.json` adoptan **E1** (`balance-tapa.json#/comparativa_escenarios_TAP_01/1`), mientras E0 (`443,272 s`, `7 nom / 7 VDI 3423`, `8` bajo histórico `0,85`) se conserva solo como antecedente preliminar sin ATC. Su aplicación al proceso sigue condicionada a la revisión estabilizada del amarre y a verificar el preajuste, la envolvente y el tiempo de los cuatro conjuntos de herramientas en el centro elegido.

| Escenario `TAP-01` | Estado | Ciclo (`s`) | Ocupación (`s`) | Manual (`s`) | CNCs nom / `VDI 3423` *(hist. `0,85`)* | Superficie (`m²`) | Alcance técnico |
| :---: | --- | ---: | ---: | ---: | :---: | ---: | --- |
| 0 | Antecedente sin ATC | `442,072` | `443,272` | `324,0` | `7 / 7` *(8)* | `448` *(512 hist.)* | 1 cabezal + cambios/reglajes manuales (`amarres` base con salvedades). |
| **1** | **Escenario activo (DES / `U-45-COM`)** | `310,072` | `311,272` | `144,0` | **`5 / 5`** *(6)* | **`320`** | ATC `4` conjuntos preajustados (`−180 s` manual, `+48 s` ATC). |
| 2 | Cuantificado (sin activar) | `260,072` | `261,272` | `84,0` | `4 / 4` *(5)* | `256` | ATC `4` conjuntos + doble actuador automático `JI1/JI2` solapado. |
| 3 | Cuantificado (sin activar) | `248,072` | `249,272` | `60,0` | `4 / 4` *(5)* | `256` | Escenario 2 + palpado por sonda (`12 s`) + contrapuntos `CP1/CP2` (`F139/F140`). |

## Fichas de operación y escenario de ruta completa

Las tablas de [culata](#secuencia-de-cul-01-y-transferencia-de-referencias) y
[tapa](#ciclo-repetitivo-preliminar-de-la-tapa) recogen las secuencias de estudio
que se usan para reproducir las rutas. Las entradas de operación (`data/fabricacion/operaciones-estudio.json`)
contienen condiciones, auxiliares, comparadores y limitaciones por fila.
Los requisitos se consultan en el diseño, sin convertir una ficha de catálogo
en máquina seleccionada o propiedades de lote.

CUL-01.3 consume PF-CUL-J y el plato funcional Ø63; su cierre nominal puede
alimentar el dimensionado según el alcance confirmado.

### Casos mecánicos, tiempos y condiciones de adopción

Los casos de amarre (`data/fabricacion/casos-comprobacion-amarres.json#/definicion_operativa`)
son dueños de estados, contactos, cargas, posiciones y condiciones de contorno.
Los límites de rigidez permanecen en los registros dueños y en
[rigidez de amarres](diseno-fabricacion-estudio.md#estado-de-las-comprobaciones-de-rigidez).
El cierre nominal de culata excluye cargas, rigidez y FEM según el
[alcance de la fase](diseno-fabricacion-estudio.md#alcance-del-cierre-nominal-de-culata).

Los totales de ruta (`data/fabricacion/tiempos-ruta-estudio.json#/totales`)
son la referencia numérica de residencia y ocupación por recurso. Culata
consume CUL-01.3 con PF-CUL-J. No se suman de nuevo subtotales históricos.

Cada fila separa corte, aproximación, cambios, manipulación y control.
El registro conserva preparación por fila; el recuento agrupa los reglajes
compartidos como hipótesis explícita y los prorratea por campaña.
La sensibilidad 0,8–1,5 explora duración y no cubre errores de modelo o colisiones.
Quedan fuera colas, retención y transporte interpuesto sin definir.
Sumar residencias de recursos distintos no produce una cadencia de planta.
El [recuento de puestos](distribucion-planta.md#recuento-nominal-de-puestos)
incluye la preparación amortizada de tapa y la preparación agrupada de culata.
Mantiene los términos abiertos y no selecciona equipos.

Para recalcular los tiempos desde las entradas guardadas y publicar
`tiempos-ruta-estudio.json` en SQLite:

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_ruta_completa.py
```

## Esperas, calidad y retornos comunes

| Punto candidato | Motivo funcional | Regla |
| --- | --- | --- |
| Recepción pendiente | Documentación, identificación o inspección sin resolver | Retener separado de preformas liberadas; la devolución al proveedor se decide fuera del flujo disponible |
| Entrada de cada familia | Abastecimiento y desacoplamiento de la logística | Posiciones identificadas por familia; capacidad y prioridad por definir |
| Entre bloques | Diferencias de ciclo, transferencia, avería o control | Capacidades discretas (`WIP-CUL-1`, `WIP-TAP-1`, `WIP-CIG-1/2A/2B/3`, `ESP-CUL-*`) y envolventes comerciales ya definidas a nivel de estudio en `data/distribucion-planta/resultados/encaje-comercial.json` y [criterio de modelado](criterio-modelado-evaluacion.md#capacidad-de-manutención-y-esperas-en-i-50) sin crear un buffer obligatorio tras cada máquina; pendientes ingeniería física de contenedores/maniobras y envolventes definitivas de fabricante |
| Antes y después del lavado | Disponibilidad del lavado y recepción de la descarga | Distinguir pieza sucia de limpia y proteger la salida; tamaños de espera ya definidos a nivel de estudio (`WIP-CUL-1`, `WIP-TAP-1`, `WIP-CIG-2A/2B/3` en `encaje-comercial.json` y `criterio-modelado-evaluacion.md`), pendientes la ingeniería física de contenedores/maniobras y las envolventes definitivas de fabricante |
| Retención de calidad | Pieza o lote sin liberar | Retirarla del flujo conforme, bloquear consumo y expedición, y aplicar la clase de su puerta |
| Producto terminado | Pieza liberada pendiente de pedido o entrega | Conservar protección y estado; sin mezclar pendiente de control con disponible |

No se adopta un catálogo de defectos ni una ruta de reparación. La pieza no conforme se retiene. No hay porcentajes de rechazo ni tiempos de decisión. El rechazo se segrega y recibe un destino autorizado; no se trata automáticamente como viruta de mecanizado.

Cada espera `ESP-CUL-*` reserva tres plazas de cuna llena y una de intercambio de cunas vacías para el flujo conforme. La pieza retenida por calidad queda fuera de esas plazas. El DES de reparto local no añade por esa retención una parada de CNC. La espera de un resultado de auditoría ya previsto retiene la pieza o el lote y no reserva puesto, equipo ni persona. Los `210 s` de `CUL-R`, los `630 s` de `CUL-04` y los `96 s` de `OP-140` permanecen en su puesto. `SUP-03` conserva aparte las `1.517,3 h/año` de tapa.

| Puerta | Condición | Clase y destino |
| --- | --- | --- |
| `CUL-R` | Preforma o lote sin liberar | **Retención** en recepción, separada de lo liberado. Pasa al almacén de preformas solo tras aceptación. |
| `CUL-01` | Desviación en un control intermedio | **Retención** junto a la detección, antes del lavado. |
| `CUL-02` | Dimensión pendiente o no conforme, o rebaba tras el control | **Retención** antes de `CUL-03`. |
| `CUL-03` | Lavado, aclarado o secado no conforme | **Retención** junto a la detección. La cualificación física del método queda fuera del TFG. |
| `CUL-04` | Resultado pendiente o en revisión | **Retención** junto a la detección. La aceptación documentada vuelve a la puerta de liberación. |
| `CUL-04` | Rechazo confirmado | **Segregación** al destino autorizado. Sin ruta de reparación. |
| `PC-TAP-1` | Lote de recepción no conforme | **Retención** en `Q-TAP-1`. La rama conforme sigue a `TAP-01`. |
| `PC-TAP-2` | Primera pieza desviada | **Vuelta** a `TAP-01` tras el reajuste del amarre. |
| `PC-TAP-3` | Rebaba o defecto leve, con junta intacta | **Vuelta** a `TAP-02`. |
| `PC-TAP-3` | Daño en la junta | **Segregación** a `REJ-TAP`. |
| `PC-TAP-4` | Humedad o residuo alto | **Vuelta** a `TAP-03`. |
| `PC-TAP-4` | Lote fuera de límite | **Segregación** a `Q-TAP-2`. |
| `PC-TAP-5` | No conforme en la liberación final | **Segregación** a `Q-TAP-3`. |
| `PC-CIG-1` | Grieta, pliegue de forja o discontinuidad interna que intercepta una superficie final o el corredor `CIG-5` | **Sin recuperación**. Rechazo automático en recepción. |
| `PC-CIG-1` | Resto sin liberar, incluidos `+QT`, integridad, reserva y banda de guarda | **Retención** del lote en recepción. |
| `PC-CIG-2` | Desviación de pistas, muñequillas, excentricidad o fase | **Retención** en cuarentena. Sin retorno a `OP-20`..`OP-50`. |
| `PC-CIG-3` | Obstrucción o rotura de broca | **Sin recuperación**, a `REJ`. |
| `PC-CIG-3` | Desviación de broca sin obstrucción ni rotura | **Retención** junto a `OP-60`. |
| `PC-CIG-4` | Grieta térmica | **Sin recuperación**, a `REJ`. |
| `PC-CIG-4` | Fallo de receta o de energía sin grieta | **Retención** junto a `OP-70`, antes del horno. |
| `PC-CIG-5` | Fisura o alabeo por encima del límite | **Sin recuperación**, a `REJ`. |
| `PC-CIG-5` | Dureza fuera de criterio, sin fisura ni alabeo fuera de límite | **Retención** junto a `OP-80`. |
| `PC-CIG-6` | `Ra > 0,25 µm` con los diámetros en cota | **Vuelta** por `OP-95` y nueva comprobación en `PC-CIG-6`. |
| `PC-CIG-6` | Cota geométrica no conforme | **Sin recuperación**, a `REJ`. No pasa por `OP-95`. |
| `OP-110` | Auditoría de brida no conforme | **Retención** de la pieza para revisión. |
| `PC-CIG-7` | Rebaba o suciedad en la inspección visual o el boroscopio | **Vuelta** a `OP-120`. |
| `OP-130` | Desequilibrio fuera de `≤ 15,0 g·mm/plano` tras la corrección, o zona prohibida | **Retención** junto a `OP-130`. |
| `PC-CIG-8` | No conformidad final de pieza o lote, incluida la limpieza | **Segregación** en `Q3`. Sin relavado. |

El programa mantiene las `303.461` entradas por familia (`η = 0,9906` y reserva estadística descrita en [rendimiento de fabricación](rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas)). `OP-95`, `OP-120`, `TAP-01`, `TAP-02` y `TAP-03` vuelven a ocuparse cuando ocurre el retorno dibujado; el registro no aporta frecuencias, así que el DES no suma esas vueltas a las entradas ni añade una tasa.

## Fuentes y límites

Los precedentes de JLR y GROB y su alcance están en el
registro de ejemplos industriales de distribución (`data/distribucion-planta/fuentes/fuentes.json`).
Respaldan estudiar mecanizado, lavado y control dentro de cada familia, pero
no transfieren geometría, ciclo ni estaciones al caso. En particular, la
instalación de asientos/guías del ejemplo GROB queda fuera de nuestra ruta.

Las copias, citas y localizadores de los ejemplos de Menon e IIC se conservan
en el registro de fuentes de rutas (`data/distribucion-planta/fuentes/rutas-fuentes.json`).

| Fuente y pasaje | Aportación al recorrido | Límite de la aplicación |
| --- | --- | --- |
| [Menon: ejemplo de taller de mecanizado](https://www.menon.in/machinshop.html); apartado de características | Declara líneas de culata, taladrado robotizado y lavado, además de carga/descarga automatizada | La página reúne culatas y bloques; no permite asignar todos sus taladros a nuestra culata ni copiar sus capacidades |
| [IIC: mecanizado y montaje de culatas](https://www.oemsupplier.com/project/cylinder-head-manufacturing-and-assembly/), recepción, mecanizado, inspección y limpieza | Describe recepción e identificación de fundiciones, varias operaciones de mecanizado, verificación y limpieza de culatas | Incluye ensamblaje y pruebas de otra frontera; no obliga a instalar componentes ni a reproducir su plan de inspección |

Estas evidencias respaldan las familias de operaciones desarrolladas. La propuesta de posición relativa de los apoyos y la
comparación I/U siguen siendo razonamientos del diseño; las fuentes no
demuestran su optimalidad. El orden de estudio y las transferencias de
amarre de este documento son propuestas propias apoyadas en las superficies
de entrega, no prescripciones de esas fuentes. La recuperación de
calidad no está adoptada.
