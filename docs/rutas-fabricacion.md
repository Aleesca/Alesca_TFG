# Rutas de fabricación de culata, tapa de culata y cigüeñal

Estas rutas desarrollan los bloques de la [organización espacial](distribucion-planta.md).
Son recorridos funcionales candidatos, con escenarios de tiempos por operación.
El recuento nominal de puestos se consulta en la distribución; no selecciona
equipos. Las capacidades de espera y las cajas de puesto siguen sin completar.
Cada bloque puede contener varias operaciones
y amarres; una flecha no representa un transportador elegido.

El documento reúne tres rutas: [culata](#culata), [tapa de culata](#tapa-de-culata)
y [cigüeñal](#cigüeñal). La tapa se mecaniza como pieza independiente;
montarla sobre la culata queda fuera de esta fase.

Los enlaces remiten a datos, comprobaciones o fuentes que justifican lo escrito.
La decisión y su límite se explican aquí; consultar una referencia permite
comprobar su fundamento. Los códigos de herramienta son referencias comerciales
para identificar el producto, no nombres de operaciones.

Su desarrollo en fichas y la comprobación de los amarres siguen el
[contexto de fabricación](diseno-fabricacion-estudio.md#método-de-definición-y-comprobación).

## Base del caso

La [frontera de trabajo](criterio-inicial-modelado-evaluacion.md#alcance-del-estudio) mantiene el mecanizado y el
control de ambas familias con sus auxiliares. Montaje y ensayo del motor
quedan fuera de esta fase; la salida conserva una interfaz futura con ellos.

El [documento del caso](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md),
apartados de materiales y tratamientos, registra las decisiones del usuario:

- **Culata:** cuerpo de AlSi7MgCu0.5 T5 fundido por gravedad y recibido en esa
  condición. Se mecanizan cuerpo y alojamientos; no se instalan asientos,
  guías, válvulas, levas, tapa ni colector. Fundición y condición térmica de
  entrada pertenecen al proveedor.
- **Cigüeñal:** preforma forjada de 42CrMo4 +QT recibida del proveedor.
  Inducción localizada dentro de planta después del mecanizado previo y
  antes del rectificado final, con controles asociados. Nitrocarburizado y
  rolado quedan fuera del BASE. No se añade un horno para obtener el +QT.

Los identificadores CUL y CIG remiten a los bloques de
producción preliminar (`data/emplazamiento/produccion-preliminar.json`).
Ese archivo registra una línea final dedicada de lavado individual para
culata y otra por lotes para cigüeñal. No se transfieren aquí sus referencias
de máquinas como equipos seleccionados ni sus hipótesis como capacidad probada.

**Estado de las secuencias:** se conservan las funciones aceptadas. El orden
de estudio de superficies, transferencias de amarre y controles de parada
toma los alojamientos y las cajas de CUL-E-02. CUL-E-01, revisión geométrica
2, sigue siendo la copia de entrega y no se sobrescribe. El cigüeñal de este
orden es P-CIG-5-C. El [diseño de estudio](diseno-fabricacion-estudio.md)
define PF-CUL-02/PF-CIG-02, contactos nominales de útil, cargas y límites
numéricos de control, con sus comprobaciones. La cualificación industrial y
la conformidad de piezas físicas no se deducen de esos cálculos.
El desglose siguiente relaciona cada operación candidata con las zonas de
[PF-CUL-01 y PF-CIG-01](diseno-fabricacion-estudio.md#antecedentes-geométricos)
o con una función de la ruta. Las tablas de secuencia concretan la precedencia
dentro de CUL-01 y CIG-01/CIG-02. Las superficies de amarre se concretan en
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
son antecedentes y no se suman a la ruta vigente.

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
    B -- Sí --> P[Protección y bastidor de producto terminado]
    P --> E[Almacén de terminado y expedición]
    B -- No o pendiente --> N[Retención de calidad junto a detección]
    N --> J[Decisión de calidad: aceptar, recuperar o rechazar]
    J -. Recuperación no adoptada .-> U[Sin ruta de reparación]
    J -. Aceptación documentada sin recuperación .-> B
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

Los controles intermedios que se definan dentro de CUL-01 pueden derivar
material a retención antes del lavado; el diagrama no impone esperar al final
para detectar una desviación. El retorno discontinuo representa una posibilidad
sujeta a decisión, sin tasa de recuperación ni autorización automática.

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
| CUL-03 | Lavado individual, aclarado y secado.<br>Cámara funcional individual, colector y apoyos laterales | Útil que permita acceso y drenaje. Caso MAN-CUL. | Verificar limpieza según el diseño; el método y el equipo no están cualificados. | 170 / 170 |
| CUL-04 y salida | Control final, identificación y liberación.<br>Metrología, extracción de limpieza, identificación y bastidor | Conservar referencias e identificación. Caso MAN-CUL. | Retener si falta conformidad; proteger para expedición. | 0 / 660 |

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

### Desarrollo preliminar de CUL-02 y CUL-03

En CUL-02 se identifican y eliminan las rebabas de las superficies
mecanizadas, las bocas y los fondos accesibles, protegiendo las referencias y
los alojamientos terminados. Se inspeccionan las aristas y se retira el
residuo generado antes de entregar la pieza a lavado. La elección de una
herramienta y la cobertura de las cavidades interiores requieren identificar
accesos y límites de arista; la inspección visual exterior no acredita el
interior. El proceso puede integrarse en CUL-01 o en el lavado únicamente
si se demuestra compatible con la geometría y el control.

En CUL-03, cargar individualmente sin apoyar sobre superficies críticas;
lavar las superficies y los pasos accesibles, aclarar, drenar y secar antes
de CUL-04. La línea individual es la hipótesis de la planta. EcoCflex 3L es
un comparador, no un equipo seleccionado: faltan la orientación, el útil y
la demostración de limpieza de esta pieza. La extracción, la masa y la
clasificación de partículas se evalúan con los criterios del
[diseño de estudio](diseno-fabricacion-estudio.md); la limpieza de máquina
no sustituye la validación del método de extracción, blanco y recuperación.
La ocupación preliminar de lavado (`data/fabricacion/ocupacion-lavado-preliminar.json`)
distingue la residencia de la pieza de la ocupación específica del recurso y
conserva las hipótesis del ciclo; no incluye formación de lote.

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

### Ruta de fabricación de la tapa de culata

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

Los **228,85 s son un subtotal de cortes y seis manipulaciones**, no el
ciclo completo del centro. Los 180 s manuales incluyen el amarre inicial,
el cambio de barra, el ajuste radial, los dos cambios de apriete y el
desamarre con descarga. No añadir otra descarga. Se asigna al amarre inicial
la colocación de la pieza en A/B/C; sus 30 s siguen siendo una hipótesis,
pendiente de verificar para esa tarea completa. No contienen preparación
del útil por lote, reglaje comprobado, palpado ni desplazamientos automáticos.
Falta presupuestar el ajuste a Ø9,6 tras cambiar de barra y el cambio del
conjunto de mandrinar a la fresa. El ciclo repetitivo debe incluir también
el retorno desde fresa montada y cabezal a Ø10 hasta el estado inicial
de mandrinado a Ø8 de la pieza siguiente. Son tiempos por pieza, salvo
que una organización por lotes distinta se defina y compruebe expresamente.
Los 12,5 mm ya contienen 1 mm adicional sobre los 11,5 mm de entrada;
antes de añadir aproximación debe repartirse ese milímetro entre entrada
y salida para evitar contarlo dos veces.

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

Los parámetros de planeado se consolidan en el punto coherente de estudio
adoptado para el avance de 6.260 mm/min: con Ø160 mm, 16 plaquitas y régimen
$n = 1.620\text{ min}^{-1}$, la velocidad de corte es $v_c = 814,6\text{ m/min}$
y el avance por diente $f_z = 0,2415\text{ mm/diente}$ (frente a los valores
nominales de pantalla $v_c = 830\text{ m/min}$ y $f_z = 0,242\text{ mm}$).
Los 31,462 s del ciclo repetitivo provienen de la longitud real de trayectorias
de trabajo (3.282,578 mm) a 6.260 mm/min; los 3,33 s calculados con
$Q = 1.270\text{ cm}^3/\text{min}$ miden el volumen de metal arrancado, no el barrido.
Tampoco los 9,344 s de hueco constituyen un barrido: dos tramos rectos de 566,9 mm
sumarían 10,867 s a 6.260 mm/min, incluso antes de entradas y enlaces.

El planeado se calcula por la longitud de trayectoria a avance de
trabajo, incluidos los tramos en aire, y con las entradas, retiradas y
enlaces correspondientes. El cociente V/Q no permite obtenerla. Para un
disco de corte Ø160 y un apriete idealizado Ø12, sus centros requieren
al menos 86 mm de separación en proyección si sus alturas interfieren,
antes de añadir holgura y considerar el cuerpo real del apriete y el
portaherramientas. La exclusión revisada R100 proporciona 7,556 mm de holgura
libre frente a las puntas de plaquita de radio 86,444 mm y la zapata JI1.
El traslado entre JI1/JI2 conserva las referencias A/B/C en equilibrio
unilateral. El cálculo funcional presupuesta el ciclo sin constituir un
programa NC de máquina liberado.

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
Las coordenadas y los enlaces se conservan en `scripts/calcular_ciclo_tapa.py`
y en `/mecanizado_preliminar` del balance canónico. Las entradas de las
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
por pieza ya incluidos. La ocupación para capacidad es 443,272 s/pieza.
La variante de cuatro conjuntos preajustados queda como alternativa sin
adoptar; requiere montajes y preparación propios.

El ciclo revisa el contacto JA2 para evitar la estrecha condición de
Ø18,6 mm de su posición anterior. Se propone JA2=(160;−55) mm en el plano
de junta, equivalente a (160;−43,241661;87,510905) mm en el CAD de entrada,
con los mismos 2.500 N. Fusion comprueba centro y 72 puntos del perímetro
de su disco Ø12 sobre la cara 5, en su plano real z=80,641179 mm.
Con los apoyos originales, el equilibrio de precarga da reacciones
A1=2.647,026 N, A2=2.437,739 N y A3=2.415,234 N; las laterales permanecen
3.000, 3.000 y 2.000 N. Todas son positivas y las presiones quedan por
debajo de los 80 MPa de estudio. Se conserva el antecedente del 07-11;
la variante vigente para este ciclo está en `/revision_JA2` del balance.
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

Se dispone del [modelo detallado de mandrinado exportado de CoroPlus](../data/cad/herramientas/tapa-mandrinado.stp),
con C3-R824XS06-016, CXS-06-06 030TC05 y TCEX 05 01 01L-F 1125.
Su procedencia, huella y mediciones están en
`data/fabricacion/resultados/validacion-tapa.json`, producido por
`scripts/validar_fabricacion_tapa.py`. Fusion mide la caja del cabezal
entre (−16;−16;−36) y (16;16;19) mm en su referencia de ensamblaje;
la punta de plaquita está en z=−66,999900 mm. Esa caja no se identifica
con un cilindro completo ni con el volumen de giro del portaherramientas.

La intersección de copias transitorias del cabezal con JA1, JA2 revisado
y JA3 da volumen nulo en 63 posiciones: siete ejes, tres cotas axiales y
tres zapatas. El cálculo desplaza conservadoramente el cabezal 1 mm hacia
cada zapata para el primer montaje a Ø8. Este resultado verifica esas
posiciones del modelo, sin certificar barrido continuo, rotación completa,
segunda barra, husillo, fresa, portafresa ni cuerpos completos de apriete.
No sustituye la comprobación de sujeción bajo fuerza de corte.

La [fresa exportada de CoroPlus](../data/cad/herramientas/tapa-planeado.stp)
incluye el cuerpo R245-160Q40-12H y sus 16 plaquitas H10, sin portafresa.
Fusion encuentra vértices a radios 85,500 mm en el cuerpo y 86,444 mm
en las plaquitas: el diámetro nominal de corte Ø160 no describe la
envolvente completa. La intersección con JI1 en doce posiciones angulares
del arco R90 es positiva en las doce, con máximo 0,072313 cm³, para la
colocación descrita en el registro (`data/fabricacion/resultados/validacion-tapa.json`; el script de captura `scripts/fusion_validar_fresa_tapa.py` se retiró tras registrar la huella).
Ese arco queda invalidado. Las mismas
doce posiciones en R100 no intersectan la zapata. La trayectoria vigente
se revisa a R100 y se recalculan ciclo y capacidad. El contraste del datum axial
identifica que el CRP (Cutting Reference Point) de corte de las plaquitas H10
está en z = −63,005061 mm y el frente preciso del cuerpo en z = −63,571094 mm;
al colocar el CRP en el plano de corte de junta z = 82,141 mm, el frente del cuerpo
queda retranqueado 0,566 mm hacia el husillo (z = 81,575 mm). La exclusión radial
R100 proporciona una holgura libre de 7,556 mm frente a las puntas de plaquita
(radio real 86,444 mm) y la zapata JI1 (Ø12 mm en z80,641 mm), superando el margen
de 4 mm adoptado. El barrido continuo y el portaherramientas se reservan a CAM/taller.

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
y se conserva en `data/fabricacion/resultados/balance-tapa.json`. Son hipótesis
de proyecto sujetas a cronometraje y prueba de proceso; no tiempos de proveedor
ni valores heredados de culata. Se presupone una campaña de 1.000 tapas para
amortizar preparación, separada del lote de cuatro tapas del lavado.

| Operación | Recurso y método propuesto | Control y frecuencia propuesta | Tiempo y fundamento |
| --- | --- | --- | --- |
| Recepción TAP-R | Área común, posición identificada de tapa; comprobar lote, material, reserva y daños | Documentación por lote y examen visual por pieza; verificación de sobreespesor 1,5 mm en junta | 90 s/pieza: 20 manipulación + 45 visual/trazabilidad + 25 medición; preparación 600 s/campaña |
| Mecanizado | Centro único, A/B/C y herramientas de la tabla; pieza orientada 8° respecto de la configuración CAD | Referencias tras carga y tras traslado de aprietes; primera pieza tras reglaje y cambio de herramienta | Subtotal 228,85 s; ciclo repetitivo TAP-01 442,072 s/pieza, ocupación 443,272 s/pieza |
| Desbarbado TAP-02 | Banco con soporte que preserve la junta; rascado localizado de las 14 bocas y bordes de las nueve caras, sin asignar chaflán dimensional | Visual por pieza de rebabas, rayas y aristas; matado de borde [−0,20; 0,0] mm según ISO 13715 | 191,995 s/pieza: 25 manipulación + 35 bocas + 87,995 contorno + 9 aspiración + 5 cambios + 30 visual; preparación 300 s/campaña |
| Lavado, aclarado y secado TAP-03 | Cámara acuosa dedicada, drenaje y secado de ambas caras y taladros; química compatible con aluminio | Visual por pieza de viruta libre, humedad y manchas; auditoría gravimétrica ISO 16232 cada 300 piezas | 210 s/lote de cuatro: 80 carga/descarga + 35 lavado + 20 aclarado + 15 drenaje + 60 secado; 52,5 s/pieza de ocupación, 20 s/pieza manual; preparación 600 s/campaña |
| Control final TAP-04 | Soporte de metrología, medición de siete diámetros y posiciones, plano común de junta y rugosidad; CMM, calibres y rugosímetro | 100 % visual, calibres pasa/no pasa para Ø10 H11, comparadores para planitud (≤ 0,05 mm) y rugosímetro (Ra ≤ 1,6 µm junta, Ra ≤ 3,2 µm taladros); auditoría CMM cada 20 piezas | 90 s/pieza de comprobaciones: 20 visual + 22 referencias/plano + 28 diámetros + 20 rugosidad; preparación 600 s/campaña para el conjunto TAP-04 |
| Identificación y protección, incluida en TAP-04 | Identificar lote, revisión y estado en portapiezas; separadores y cubierta limpia sin contacto con junta; bastidor de planta | Por pieza, comprobar identificación, sequedad, protección y estado de liberación | 45 s/pieza de manipulación, identificación y protección; TAP-04 completo 135 s/pieza. No sumar de nuevo esos 45 s |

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
entre tapas; no se añade esa espera a la ocupación de la lavadora.

Las auditorías propuestas añaden 300 s CMM cada 20 piezas y 900 s de
extracción cada 300 piezas: 15 y 3 s/pieza equivalentes, respectivamente.
Son carga adicional del laboratorio; no se presume capacidad libre.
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
prescripciones funcionales de diámetros (Ø10 H11), localización (Ø0,20 mm respecto a A|B|C),
planitud de junta (≤ 0,05 mm), cota mecanizada (N·x = 82,141 ± 0,10 mm), rugosidad
(Ra ≤ 1,6 µm en junta y Ra ≤ 3,2 µm en taladros), aristas ([−0,20; 0,0] mm) y limpieza (≤ 3,0 mg).
El control dimensional en puesto y las auditorías de laboratorio CMM/gravimétrica
cierran la cadena de aseguramiento de calidad, reservando a taller la cualificación física
de penetración de chorros y cronometraje in situ.

## Cigüeñal

**Base geométrica aclarada por el usuario:** la pieza objetivo es
[`data/cad/Ciguenal.step`](../data/cad/Ciguenal.step). Las rutas y cifras que
siguen se desarrollaron con P-CIG-5-C, que difiere del original en las cuatro
redes internas; son antecedentes hasta contrastar su aplicación al original.
En particular, la secuencia y el tiempo de los taladros CIG-02T no se dan
por válidos para las galerías originales. Fusion confirma que la preforma de
estudio contiene el original y que las posiciones y radios nominales de los
ocho acuerdos de muñequilla coinciden; esto no demuestra la equivalencia del
resto de la pieza ni valida por sí solo la fabricación. La comparación se
reproduce con [el script de Fusion](../scripts/fusion_comparar_original_ciguenal.py).

```mermaid
flowchart TD
    R[Recepción: identificación de forjado y condición +QT] --> A{¿Entrada liberada?}
    A -- Sí --> S[Almacén de preformas de cigüeñal]
    A -- No o pendiente --> Q[Retención de recepción]
    Q -. Solo tras aceptación .-> S
    S --> C[CIG-01: referencias, centrado y extremos]
    C --> M[CIG-02: mecanizado; cuatro redes rectas sujetas a aceptación funcional]
    M --> D[Desbarbado local; limpieza previa si procede]
    D --> I[CIG-03: inducción localizada y temple; refrigeración y controles]
    I --> Rv[CIG-03: revenido posterior y controles]
    Rv --> H{¿Apto para acabado?}
    H -- Sí --> G[CIG-04: rectificado final y control pertinente]
    G --> B[CIG-05: medida de desequilibrio y corrección autorizada]
    B --> F[Espera candidata de formación de lote]
    F --> L[CIG-06: lavado por lotes, aclarado y secado]
    L --> K[CIG-07: control de liberación e identificación]
    K --> V{¿Conforme y liberado?}
    V -- Sí --> P[Protección, bastidor, almacén de terminado y expedición]
    H -- No o pendiente --> N[Retención de calidad]
    V -- No o pendiente --> N
    N --> J[Decisión de calidad y destino autorizado]
    J -. Recuperación no adoptada .-> U[Sin ruta de reparación ni catálogo de defectos]
    J -. Aceptación documentada .-> T[Continuación por el punto habilitado de la ruta]
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

No hay punto de reincorporación adoptado. Una pieza retenida se queda retenida; no vuelve por una ruta de reparación. Los controles intermedios
de CIG-01, CIG-02, CIG-04 y CIG-05 pueden detener el avance sin esperar al final.
El diagrama omite esas derivaciones intermedias para facilitar su lectura.

### Secuencia de CIG-01/CIG-02 y controles posteriores

Mecanizar apoyos antes de las muñequillas y conservar reserva para inducción
y rectificado. No añadir centros, roscas, enderezado o superacabado por analogía.
La tabla reúne las fichas nominales; sus tiempos y casos mantienen las
condiciones de adopción indicadas más abajo. La corrección de equilibrado
forma parte del proceso, no es recuperación de calidad.

| Paso | Operación y herramienta/recurso | Referencia y amarre | Control que detiene el avance | Proceso / residencia (s) |
| --- | --- | --- | --- | --- |
| Recepción CIG-R | Identificar y liberar la preforma.<br>Durómetro, documentación +QT y metrología de recepción | Sin amarre de mecanizado. Caso MAN-CIG. | Cumplir la [recepción](diseno-fabricacion-estudio.md#suministro-nominal-y-recepción) antes de abastecer. | 120 / 210 |
| 1 · CIG-01 | Preparar extremos y fresar cuatro cajeras R3 sacrificiales<br>SDJCR 2020K 07 y DCMT PM 4335; Plura HD Ø4, torno de extremos con eje C y herramienta motorizada axial | Primera sujeción sobre zonas del forjado correspondientes a CIG-1, con orientación por un brazo, pendiente del plano de forja. Preparar la referencia de brida, invertir y sujetar sobre su cilindro y cara para preparar el extremo opuesto. No se presuponen centros de torno Caso CIG-EXT. | Comprobar forma y relación entre cilindros de referencia, posición de las caras axiales y repetibilidad al invertir; controlar las cajeras antes del montaje. | 173,3 / 628,3 |
| 2 · CIG-02A | Premecanizar los cinco apoyos antes de pasar a las muñequillas.<br>DSDNN 2020K 12 y SNMG PR 4425; doble plato y lunetas | Centrar y sujetar por las referencias preparadas de los extremos; apoyar adicionalmente donde se justifique para limitar flexión. Eje principal de giro de apoyos Caso CIG-TOR. | Comprobar forma, redondez y alineación de los cinco apoyos principales; diámetro premecanizado Ø64,6 mm y posición axial. La reserva de rectificado es 0,30±0,05 mm radial | 105,1 / 457,1 |
| 3 · CIG-02M | Premecanizar las cuatro muñequillas tras los apoyos; conservar reserva para inducción y rectificado.<br>SDJCR 1212K 07-S y DCMT 07 02 04-PM 4335; doble plato excéntrico a 240 rpm, solo hasta Ø60,6 mm | Centrar y sujetar por las referencias preparadas de los extremos, con apoyo en lunetas orbitales sobre anillos excéntricos; orientar por fase angular excéntrica Caso CIG-EXC. | Comprobar transferencia excéntrica del utillaje, alineación, excentricidad nominal 44±0,02 mm, fase ±0,05° y reserva radial de rectificado 0,30±0,05 mm hasta Ø60,6 mm | 4809,1 / 6736,3 |
| 4 · CIG-02E | Completar caras y diámetros de brida y extremo CIG-3/CIG-4 tras los muñones<br>Conjunto DCMT, inversión sobre apoyos premecanizados | Recentrar sobre apoyos principales ya mecanizados, con referencia axial en una cara de extremo; cambiar la sujeción para liberar cada extremo. Verificar la transferencia desde las referencias iniciales antes de retirar material en ellas Caso CIG-EXT. | Comprobar relación de caras y diámetros de los extremos con el eje de apoyos y las cotas axiales. Las fijaciones solo se mecanizan cuando su interfaz esté definida; no se deducen roscas | 121,4 / 425,4 |
| 5 · CIG-02T | Redes 1 → 2 → 3 → 4 de CIG-5; en cada red: taladro ciego desde apoyo → taladro ciego desde muñequilla<br>CoroDrill 861 Ø5 y 930-V40-S-06-068; centro indexable con refrigeración interior | Sujetar sobre apoyos principales fuera de las bocas, localizar axialmente en la cara de brida y fijar la fase por una muñequilla. Reorientar para cada eje de taladrado sin perder esas referencias; los dos tramos parten de sus bocas funcionales Caso CIG-TAL. | Comprobar Ø4,95–5,05 mm, entrada, dirección, profundidad y comunicación. La tabla no asigna Ra. El fondo real exige nueva comprobación si cambia respecto del modelo | 39,8 / 461,8 |
| 6 · CIG-02D | Tras completar los dos taladros de cada pareja: desbarbar su intersección y ambas bocas → completar desbarbado del resto de zonas mecanizadas<br>UT-CIG-DEB-01, piloto corto, óptica funcional, purga, filtro y aire seco; banco de conductos | Conservar acceso por las dos bocas funcionales mediante apoyo y orientación en las referencias anteriores. No añadir acceso auxiliar ni tapón. La orientación de manipulación no acredita un método de desbarbado interior Caso CIG-DEB. | Comprobar aristas e intersección y retirada de residuos con un método verificable aún por validar. Si no puede comprobarse el interior, retener antes de inducción; una comunicación abierta no demuestra ausencia de rebabas | 610,1 / 1014,1 |
| 7 · CIG-03 | Tras liberar el mecanizado previo y la condición de limpieza: inducción localizada → temple y refrigeración → revenido posterior y controles → autorización para rectificar<br>Inductores por familia, fuente y giro funcionales de la receta preliminar; horno de revenido | Proponer centrado por apoyos y localización axial por cara de extremo, dejando libres las zonas que deban tratarse mediante cambios de apoyo. El útil de inducción no está cualificado Caso CIG-TERM. | Comprobar 54–58 HRC y dejar capa para un d450 final ≥2,0 mm tras retirada local de 0,15–0,45 mm, que incluye reserva radial 0,30±0,05 mm y recentrado máximo 0,10 mm. La receta y el ensayo no se cualifican. Retener si el resultado impide el acabado | 567,9 / 807,9 + R |
| 8 · CIG-04 | Rectificado de apoyos y muñequillas autorizado tras CIG-03<br>CBN Ø650, 45 m/s; rectificadora orbital y lunetas, sin centros añadidos | Retomar las referencias de extremos verificadas después del tratamiento; cambiar apoyos para acceder a cada superficie conservando el eje y la fase. No se presupone rectificado entre centros Caso CIG-RECT. | Comprobar diámetros, forma, posición, Ra ≤0,20 µm y d450 final ≥2,0 mm. Retener antes de equilibrar si el resultado no está aceptado | 611,5 / 971,5 |
| 9 · CIG-05 | Medida de desequilibrio → corrección autorizada en CIG-6 → nueva medida cuando se retire material<br>Equilibradora funcional y fresa Sandvik 2P342-0400-PA P2BM Ø4 para cuatro bolsillos nominales Ø7,4 × 4 mm (1 en plano 1, 3 en plano 2) | Apoyar sobre los apoyos rectificados autorizados y localizar axialmente sin dañarlos; sujeción y conjunto de medida pendientes. Mantener identificación y referencia angular para la corrección Caso CIG-EQ. | Comprobar desequilibrio residual y respeto de zonas y límites de retirada; no pasar a formación de lote con corrección o comprobación pendientes | 153,2 / 445,2 |
| 10 · CIG-06 | Formar lote, lavar, aclarar y secar; proteger hasta control.<br>Cesta funcional de seis; PowerJet 960 comparador dimensional | Cargar con apoyos que protejan muñones y permitan acceso de limpieza y drenaje de CIG-5. La unidad de carga no está cualificada Caso MAN-CIG. | Comprobar el objetivo de limpieza del estudio, residuo ≤1 mg y límites de partícula, además del secado y la identificación. No se repiten los controles ya integrados | 202 / 202 por lote |
| 10 · CIG-07 y salida | Control final e identificación tras el lavado; liberar sin repetir los controles integrados.<br>Metrología final CMM, extracción, marcado y protección anticorrosión | Apoyar sobre muñones limpios y protegidos; revisar los resultados de forma, posición, Ra y d450 obtenidos en CIG-04. Caso MAN-CIG. | Inspección final y revisión de registros para liberación, marcado trazable y transferencia a bastidor de producto terminado con cunas elastoméricas | 0 / 540 |

Para el escenario de CIG-05 se selecciona la CoroMill Plura
2P342-0400-PA P2BM: [Sandvik](https://epublications.sandvik.coromant.com/frontend/mvc/elementVersion/doublePage?elementId=1261361&pageNumbers=60%2C61&type=save&versionNumber=11)
indica Ø4, cuatro labios, longitud útil 9 mm, mango Ø6 y chaflán de esquina
0,1 mm a 45°. La [familia](https://www.sandvik.coromant.com/en-gb/tools/milling-tools/solid-carbide-end-mills/coromill-plura/solid-carbide-end-mill-for-heavy-duty-milling/how-to-use-plurahd)
admite corte al centro e indica rampa máxima 7°. La consulta ToolGuide de
cavidad redonda Ø7,4 × 4 mm en 42CrMo4 de referencia a 311 HB presenta esta
fresa como primera solución, con fresado helicoidal a 12.500 rpm, avance de
centro 567 mm/min y dos pasadas axiales de 2 mm. Su rampa indicada de 10,61°
supera los 7° de la guía de familia; no se traslada esa rampa al escenario.
La consulta y sus condiciones se conservan en `data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-equilibrado-cig-05.json`.
El centro de mecanizado de 28 kW y 18.000 rpm usado por ToolGuide es un
comparador, no la equilibradora seleccionada. No se ha demostrado el acceso
del conjunto. El chaflán deja
material en la unión pared–fondo respecto al CAD de arista viva, de modo que
los residuales del CAD no se atribuyen directamente al mecanizado con esta
fresa. La verificación de desequilibrio tras corregir sigue siendo necesaria.
Como sensibilidad, el [cálculo analítico del chaflán](../scripts/calcular_chaflan_equilibrado.py)
supone una transición 0,1×45° completa y densidad homogénea del estudio:
conserva 0,1152 mm³ por bolsillo respecto al cilindro ideal. Sumando su
contribución a los vectores del CAD, los residuales serían 26,174 y
36,244 g·mm, frente a límites de lectura de 53,08 y 46,134 g·mm. Son
resultados nominales de sensibilidad, no una nueva medición ni un CAD
corregido; no verifican el acceso ni el perfil real del bolsillo.

Para estimar el tiempo se mantienen 10.000 rpm y avance del centro de
400 mm/min como hipótesis de estudio, inferiores a los valores de la consulta;
el cociente nominal de 0,01 mm/diente no acredita el avance de corte efectivo
en la interpolación interior. En cada bolsillo se
entra radialmente 1,7 mm a la superficie, se baja 4 mm en cuatro vueltas
helicoidales de paso 1 mm y se completa una vuelta al fondo. El radio del
centro es 1,7 mm y el ángulo de la hélice es 5,35°. Los cuatro recorridos
suman 221,176 mm y 33,176 s de corte, más dos medidas de 60 s y 292 s de
auxiliares: 445,176 s de residencia. Los retornos, indexaciones y control
siguen en los auxiliares, sin sumarse al recorrido de corte. El tiempo propio
de ToolGuide (2,260 s por cavidad) corresponde a su estrategia y no se suma.
El escenario de 445,176 s no es un ciclo medido ni una recomendación directa
de Sandvik. El tiempo anterior
con fresa Ø10 no era compatible con los bolsillos Ø7,4.

El [desarrollo de cajeras y dientes](diseno-fabricacion-estudio.md#cajeras-y-dientes-de-arrastre-del-cigüeñal)
incorpora una vez 162,363 s de fresado y auxiliares de estudio en CIG-01,
además del torneado equivalente. CIG-02E prevé retirar esas cajeras y la reserva local del cono del quinto apoyo; el
recorrido equivalente de 180 mm no acredita el tiempo específico de esa
transición ni el amarre sobre apoyos Ø64,6 mm. La criba local de tres pasadas
del mango no sustituye la comprobación del conjunto y del labio. CIG-02M usa
una estimación por eventos descrita abajo, sin cambio a 08-PM. Los totales y recuentos derivados son
escenarios parciales de estudio, pendientes de completar la transición CIG-02E.
En CIG-04 se calculan los extremos terminados Ø152/32 mm, con longitudes de
contacto hipotéticas de 16,7/40 mm por verificar después del tratamiento.

Para estudiar la transferencia de CIG-02E se proponen dos sujeciones sobre los
apoyos Ø64,6, centradas en las bandas X=[−625,−610] y [−135,−120] mm. Con
los extremos todavía capturados se mide eje y origen axial; los nuevos apoyos
toman carga antes de soltar el extremo opuesto a la brida. Tras bloquear se
repiten las medidas. La cara de brida preparada sirve inicialmente de referencia
axial; antes de retirarla o eliminar las cajeras se debe definir un elemento
conservado que la sustituya y medir su relación con ella. El presupuesto A/C
corresponde a excentricidad y fase: no establece un límite axial ni acepta por
sí mismo esta transferencia de extremos. Después se liberaría la brida y se
repetiría el control, siempre que la referencia alternativa quede definida y
conservada. La criba geométrica de dos anillos asociada al
[diseño de estudio](diseno-fabricacion-estudio.md#reserva-local-de-la-transición-del-quinto-apoyo)
no demuestra que este amarre transmita el par o resista las cargas, ni define
el dispositivo axial, su tolerancia ni la maniobra completa. La transferencia es una propuesta
pendiente de comprobación, no un cambio de los tiempos adoptados.

La [definición descriptiva](definicion-tecnica-piezas.md#ficha-de-cigüeñal) sitúa B en
la cara final F002 de brida y fija la fase C con la muñequilla F163. El tope
preparado B0 que se pierde al mecanizar la brida está en X=−658,7 mm; B está
en X=−656,7 mm. Como sustituta se propone la cara terminada de nariz B′ en
X=70 mm. Fusion identificó las caras de H4 y objetivo y sus huellas en la
comprobación histórica de referencias (script de captura retirado; alcance
de reproducción en el [diseño](diseno-fabricacion-estudio.md#alcance-del-cierre-y-reproducción)).
Las distancias nominales B0–B′ y B–B′ serían 728,7 y 726,7 mm, respectivamente.
Existe también una cara en X=−640 mm en ambos modelos, pero no se ha
comprobado como alternativa de localización ni como superficie conservada.

Para estudiar la transferencia, medir eje A, B0 y fase C con ambos extremos
capturados; cargar las dos sujeciones sobre apoyos y repetir la medida bajo
apriete. Liberar la nariz, volver a medir y mecanizar su cara B′; registrar la
relación B′–B0 y la fase antes de liberar la brida. Situar entonces el tope
axial en B′, comprobar A, B′ y C, terminar la brida y medir B–B′ y C antes
de descargar. La medida de B′ debe ser independiente del contacto del tope.
Esta secuencia es una propuesta: faltan acceso, rigidez y presión del tope,
incertidumbre y límite axial para juzgar el resultado. El presupuesto A/C no
los proporciona. Las cajeras dejan de arrastrar antes de terminar el refrentado;
el mecanismo sustituto y su par transmisible también quedan por definir. Hasta
resolver estos puntos y comprobar el filo activo, no se adopta la trayectoria
ni se declara inviable el proceso.

El [método de verificación virtual](verificacion-virtual-ciguenal.md) concreta
las entregas geométricas, la criba condicional de arrastre sobre apoyos y el
control de la cadena axial. No traslada el par C6 a CIG-02E ni adopta las
pinzas o una incertidumbre sin evidencia.

La [propuesta parcial P1](verificacion-virtual-ciguenal.md#propuesta-parcial-p1-contacto-de-nariz-y-transferencia-sin-perder-arrastre)
concreta el contacto nominal del arco de nariz y una separación axial continua
local respecto a las bandas. Mantiene el rincón vivo sin resolver y condiciona
la liberación de cada extremo a disponer de apoyo, arrastre y referencia
sustitutos comprobados. No adopta trayectoria ni útil, no acredita capacidad
en giro ni aceptación axial y no añade ni sustituye tiempos equivalentes.

La entrada de CIG-02E conserva 180 mm equivalentes a Ø80 mm, vc=149 m/min y
fn=0,15 mm/rev: 121,447 s de proceso más 304 s de auxiliares dan 425,447 s
de residencia. La preparación se amortiza aparte en 60 s/pieza. El equivalente
abarca también los extremos y la retirada de cajeras; una estimación de la sola
transición no puede añadirse íntegra ni sustituirlo sin separar esos recorridos.


El primer taladro desde el apoyo es una convención de proceso. El segundo
crea la intersección y debe preceder a su desbarbado. La numeración de redes
no exige otro amarre por red. Conservar el contorno autorizado y no ocupar
con contactos las bocas o superficies en corte, tratamiento o medida.
Los puntos de parada no añaden por sí solos buffers ni retornos físicos.
El lavado final sigue al equilibrado para no generar viruta en pieza liberada;
si se necesita limpieza intermedia, debe justificarse por separado.

### Comprobación continua de las cuatro redes

La comprobación continua de P-CIG-5-C (`data/fabricacion/conductos-y-equilibrado-nominal.json`)
completa el cribado discreto: bajo la envolvente de errores considerada y
punta nominal de 140°, las redes comunican sin salidas exteriores adicionales.
La sensibilidad con punta ideal de al menos 120° (`data/fabricacion/envolvente-punta-120-fusion.json`)
conserva los márgenes geométricos de esa hipótesis. No es una tolerancia de
fabricante ni una validación de la broca o del proceso real.

El criterio de ligamento aceptado por el usuario se limita a informar
salidas, distancia mínima e incertidumbre, sin imponer espesor resistente ni
evaluar servicio. La distancia mínima a exterior y su incertidumbre siguen
sin determinar: la comunicación positiva entre taladros y la ausencia de
salidas adicionales no proporcionan esa distancia. Las distancias de caras
del cribado anterior tampoco se aceptan como ligamento. Por ello la ruta
conserva la geometría de estudio sin declarar cerrada esa comprobación. El CAD
no calcula caudal o fatiga ni acredita ausencia de rebabas; la cualificación
mantiene el control interior y la comprobación de entradas y fondos desde
las referencias mecanizadas. Los nudos, estaciones y envolventes se consultan
en el [diseño](diseno-fabricacion-estudio.md#comunicaciones-y-acceso-de-herramientas),
sin volver a copiarlos en esta ruta.

### Desarrollo preliminar de desbarbado y CIG-03 a CIG-06

Las propuestas, sus hipótesis, los recursos funcionales y los cálculos están
registrados en soluciones de procesos posteriores (`data/fabricacion/soluciones-procesos-posteriores.json`).
Son condiciones iniciales de ingeniería para el estudio; los resultados
físicos, la capacidad de proceso y los tiempos de producción no son medidas.

| Operación | Solución de estudio y control |
| --- | --- |
| CIG-02 · desbarbado | Cuchilla radial especial UT-CIG-DEB-01, desde ambas bocas, con la condición pedida de 40 N constantes en el muelle, corte al retroceder, volumen recogido, filtro, silueta y aire con testigo seco. Esa fuerza no es el contacto medido. Una rebaba adherida fuera de la silueta no queda detectada. Las probetas de 75,342°, 83,509° y 87,441° se seccionan al preparar la cuchilla. Los píxeles de 0,15 mm son muestreo geométrico si hay contraste. El ciclo calculado no acredita que esas comprobaciones se hayan ejecutado. La evacuación previa a la inducción exige desengrase y eliminación total de viruta para evitar riesgo de ignición o adherencias en el temple, sin fijar una estación independiente ni aplicar el límite de 1 mg como umbral de entrada a CIG-03. |
| CIG-03 · inducción | Media caña por familia, giro a 60 rpm sobre el muñón tratado y temple de polímero en agua antes de 0,5 s. La hipótesis de baño sale de un cigüeñal de ejemplo en 42CrMo: PAG al 5–10 % y presión de ducha 0,45±0,05 MPa. Se conserva como hipótesis del ejemplo: el límite de aplicación registrado del manual UCON recomienda en general <0,138 MPa y no ratifica este intervalo ni la compatibilidad de UCON A. No constituye una receta de baño cualificada. GH publica unos 10 kHz y 100–400 kW instalados para máquinas no seleccionadas; no se selecciona convertidor. La receta de zona sigue en 3,587 MW/m² y 13,102 s: profundidad austenizada calculada 3,202 mm. Los 17 acuerdos del sólido de estudio miden 1,500 mm. La probeta física no se ejecuta. El revenido posterior es preceptivo para alivio tensional y tenacidad: R conserva sus cinco tramos calculados (carga 60,8 s, calentamiento 13.954,717 s, permanencia continua ≥ 3.600 s a 150–180 °C en aire, enfriamiento exterior 8.988,546 s y descarga 60,8 s, sumando R_estudio = 26.664,863 s fuera de la ocupación de inducción y sin determinar número de hornos). |
| CIG-04 · rectificado | Muela CBN vitrificada Ø650 mm, 45 m/s y avance inicial 0,004 mm/rev, sin invadir el acuerdo de radio 1,500 mm. El aporte continuo y orientado de refrigerante sobre apoyos y hombros es crítico para prevenir daño térmico o quemaduras de rectificado. El control de estudio prescribe ataque metalográfico binario en probeta (empleando por analogía el ataque de revenido superficial con Nital de ISO 14104) y perfil de dureza Vickers. El objetivo de acabado Ra ≤ 0,20 µm y capa templada remanente d450 ≥ 2,0 mm son especificaciones de diseño a homologar mediante ensayo físico en pieza real. |
| CIG-05 · equilibrado | Medir dos planos y corregir dentro de las zonas comprobadas. Para el CAD nominal, la corrección elegida (`data/fabricacion/equilibrado-estudio.json`) emplea un bolsillo de fondo plano en el primer plano (x = −556,25 mm a 255°) y tres en el segundo (x = −153,75 mm a 244°, 255° y 270°), todos de Ø7,4 × 4 mm, manteniendo margen ≥ 4 mm a caras exteriores y conductos de engrase. Con Utotal = 110,24 g·mm como límite de grado para G = 2,5 mm/s a 6.000 min⁻¹ (límites de aceptación de la lectura de 53,08 y 46,13 g·mm con incertidumbre asignada del 10 %, sin medición realizada), los residuales calculados del CAD tras corrección son 26,127 y 36,103 g·mm. El residual calculado no sustituye la medición física; la geometría de estudio no autoriza por sí sola la retirada en pieza real. |
| CIG-06 · lavado | Lote de seis cigüeñales con distribución y orientación que asegure drenaje libre de las cuatro redes CIG-5; ciclo de 202 s (33,667 s/pieza) en lavadora de cabina tipo PowerJet 960 con aclarado y secado. Los límites de limpieza técnica del estudio (residuo extraíble ≤ 1,0 mg/cigüeñal, partículas metálicas < 100 µm y no metálicas < 200 µm) se formulan como especificación de ingeniería para el circuito de lubricación, cuya extracción, ensayo en blanco (≤ 10 %), recuperación (≥ 90 %) y decaimiento (≤ 10 %) se rigen por la metodología de ISO 16232 / VDA 19.1. |

Las referencias de equipo y sus límites están en
producción preliminar (`data/emplazamiento/produccion-preliminar.json`).
En las soluciones de procesos posteriores (`data/fabricacion/soluciones-procesos-posteriores.json`)
el talón de UT-CIG-DEB-01 se pide a 40 N constantes en 0,275 mm de
retracción. Guía, rozamiento y apoyo no están definidos, así que esa cifra
no es la fuerza de contacto. El calibre y la probeta juzgarán pared y filo.
La medición nominal del 2026-11-04 deja la semiextensión
máxima de arista en 3,238 mm, cubierta por los 4,2 mm pasados el nudo. Esa
misma carrera cubre la semiextensión analítica en Ø4,95 mm y en Ø5,05 mm; el
sólido medido sigue siendo el nominal. El cono de 0,910 mm vale solo para el
apoyo de la red 1. Las ocho bocas dan 0 mm de curva oculta en la muestra, y
eso no prueba la detección. Probeta, volumen recogido, filtro, calibre y
testigo seco son controles necesarios, pero no suficientes para liberar la
parada: la pieza queda retenida aunque pasen, porque no se ha justificado la
cobertura de rebabas adheridas fuera de silueta en las cuatro intersecciones.
UT-CIG-DEB-01 se conserva como propuesta de estudio. Para levantar la retención
se necesita justificar un método de eliminación y comprobación que cubra la
arista completa de cada cruce, además de la evacuación y secado de las cuatro
redes. Los casos de aplicación HEULE y XEBEC aportados no validan esta geometría
ni su inspección. No se añaden accesos ni se exige ejecutar ensayos físicos para
documentar este límite. El tiempo calculado no incluye resolver esa retención
y el banco no acredita capacidad de paso a CIG-03.
Estas estimaciones no habilitan por sí solas la producción ni garantizan una
pieza conforme.
## Fichas de operación y escenario de ruta completa

Las tablas de [culata](#secuencia-de-cul-01-y-transferencia-de-referencias),
[tapa](#ruta-de-fabricación-de-la-tapa-de-culata) y
[cigüeñal](#secuencia-de-cig-01cig-02-y-controles-posteriores) son las fichas
únicas de cada ruta. Las entradas de operación (`data/fabricacion/operaciones-estudio.json`)
contienen condiciones, auxiliares, comparadores y limitaciones por fila.
Los requisitos se consultan en el diseño, sin convertir una ficha de catálogo
en máquina seleccionada o propiedades de lote.

CUL-01.3 consume PF-CUL-J y el plato funcional Ø63; su cierre nominal puede
alimentar el dimensionado según el alcance confirmado. CIG-02M consume
el premecanizado hasta Ø60,6, no el acabado a Ø60,0. ST-30LY es comparador
de extremos, sin atribuirle el montaje excéntrico. Si se sustituye la broca
en retirada comercial, hay que respetar envolvente, punta y suministro,
y comprobar de nuevo lo que cambie. No se afirma disponibilidad actual.

El protocolo de conductos (`data/fabricacion/soluciones-procesos-posteriores.json`)
es dueño del desbarbado, purga, secado, óptica, filtro, probeta y criterios
de retención. UT-CIG-DEB-01 y su piloto son candidatos; la consigna de muelle
no es una fuerza de contacto medida. La óptica y la probeta no detectan
por sí solas una rebaba fuera de silueta. Un fallo de cualquiera de esos
controles deja la pieza fuera de inducción; que todos pasen tampoco levanta
la retención por cobertura interior no demostrada descrita arriba. No se añade boca auxiliar ni tapón.
COFA-X no cubre toda la ventana; no se adopta flujo abrasivo sin flujo guiado,
retirada de medio y limpieza definidos.

El tiempo de inducción contiene hipótesis de temple y enfriamiento: no deducir
temperatura segura, HRC o d450 de esas duraciones. R incluye carga, calentamiento,
permanencia, enfriamiento y descarga; no omitirlo por alcanzar la dureza.
El rectificado conserva los acuerdos, el control de daño térmico y la capa final.
El equilibrado de cuatro bolsillos es el escenario CAD: en pieza física,
medir, comprobar las correcciones necesarias y volver a medir.

### Casos mecánicos, tiempos y condiciones de adopción

Los casos de amarre (`data/fabricacion/casos-comprobacion-amarres.json#/definicion_operativa`)
son dueños de estados, contactos, cargas, posiciones y condiciones de contorno.
El equilibrio del cigüeñal (`data/fabricacion/equilibrio-amarres-ciguenal.json`)
comprueba sus hipótesis rígidas; no acredita capacidad ni deformación tras descargar.
CIG-EXT, CIG-TOR, CIG-TAL, CIG-DEB, CIG-TERM y CIG-RECT conservan casos propios:
el equilibrio entre V no sustituye el torneado, rectificado o montaje excéntrico.
Fricción, contactos de forja y luneta, fuerza real del talón y ducha no se
obtienen de dimensiones o presiones de catálogo. Sus límites permanecen en
los registros dueños y en [rigidez de amarres](diseno-fabricacion-estudio.md#estado-de-las-comprobaciones-de-rigidez).
Los modelos elásticos escritos no se han ejecutado. El cierre nominal de
culata excluye cargas, rigidez y FEM según el [alcance de la fase](diseno-fabricacion-estudio.md#alcance-del-cierre-nominal-de-culata).

Los totales de ruta (`data/fabricacion/tiempos-ruta-estudio.json#/totales`)
son la referencia numérica de residencia y ocupación por recurso. Culata
consume CUL-01.3 con PF-CUL-J; cigüeñal consume el premecanizado desarrollado
de CIG-02M hasta Ø60,6, excluyendo el antecedente axial y el acabado a Ø60,0.
El escenario térmico (`data/fabricacion/tiempos-ruta-estudio.json#/escenario_bano_horno_calculado`)
añade R por separado. No se suman de nuevo subtotales históricos.

Cada fila separa corte, aproximación, cambios, manipulación y control.
La preparación se amortiza por lote, sin descontar agrupaciones no definidas.
en CIG-06 se presupuestan 900 s cada 24 piezas (cuatro cestas), hipótesis
de planificación próxima al lote de 20 piezas de las operaciones individuales.
Esta preparación se añade una vez a la ocupación del puesto y es distinta de
la carga y descarga ya incluidas en los 202 s de cada cesta.
La sensibilidad 0,8–1,5 explora duración y no cubre errores de modelo o colisiones.
En lavado CIG, la residencia de cada pieza es la del ciclo de seis; la
ocupación específica divide ese ciclo entre seis. La formación de lote añade
espera: con llegadas equiespaciadas cada a segundos, media 2,5a y máximo 5a.
No se fija a. Quedan fuera colas, retención y transporte interpuesto sin definir.
Sumar residencias de recursos distintos no produce una cadencia de planta.
El [recuento de puestos](distribucion-planta.md#recuento-nominal-de-puestos)
incluye la preparación amortizada de cigüeñal y tapa, pero no la de culata.
Mantiene los términos abiertos y no selecciona equipos.

Reproducción de los tiempos desde las entradas guardadas:

```powershell
& scripts/uv.ps1 run --locked python scripts/calcular_ruta_completa.py
```

## Desarrollo pendiente del montaje excéntrico CIG-02M

Este apartado distingue el cierre nominal de estudio de su cualificación física.
La geometría (`data/fabricacion/geometria-montaje-excentrico-fusion.json`)
conserva estados, transformaciones y pruebas; la
comprobación reproducible (`data/fabricacion/comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F`)
conserva el cierre B/D/E/F y sus hipótesis. Se reproduce con
`scripts/calcular_montaje_excentrico.py`. Las firmas identifican la revisión
medida; no acreditan revisiones posteriores ni permiten reutilizar Fxxx sin contraste.

La secuencia de estudio es M1 → M4 → M2 → M3, con dos fases colineales
0/180/180/0. Las cuatro orientaciones de carga de CIG-EXC no son cuatro fases
distintas. El cambio se hace con husillo detenido y enclavado, manteniendo
ambos extremos capturados y al menos tres apoyos cerrados. Una luneta fija
sobre el eje principal impide el giro excéntrico: se requieren apoyos orbitales.

| Área | Decisión y límite de estudio | Evidencia dueña |
| --- | --- | --- |
| A · referencias | Conservar ejes, excentricidad y fase entre estados; medir antes y después de transferencia y descarga | Presupuesto A/C (`data/fabricacion/geometria-montaje-excentrico-fusion.json#/transferencia_referencias_AC`) |
| B · agarre y apoyos | El cierre con las cargas de C6 sustituye el déficit de par del corte pesado hipotético. No se aumenta el apriete para hacer cumplir. El reparto torsional y los cambios de anillos están calculados, sin cualificación física | Cierre B/D/E/F (`data/fabricacion/comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F`) |
| C · acceso y corte | SDJCR 1212K 07-S: 04-PM para premecanizado; 08-PM para el escenario de acabado. Invertir la orientación requiere retirar al corredor y relevar con M-R1; una orientación fija no cubre el cilindro | C1–C6 (`data/fabricacion/geometria-montaje-excentrico-fusion.json#/c_pendientes_c1_c6_1212`) |
| D · contrapesado | Dos planos y estados H0–H4, con nominal de 240 rpm en intervalo de estudio 180–300 rpm. No interpretar las rpm calculadas sin contrapeso como velocidad admisible | Cierre B/D/E/F (`data/fabricacion/comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F`) |
| E · envolvente | Unidad funcional M-R1 con brida Ø80; no es una torreta comercial seleccionada ni se atribuye al Haas ST-30LY | Montaje completo (`data/fabricacion/cierre-geometria-proceso.json#/intencion_3`) |
| F · tiempos | El total consume solo el premecanizado a Ø60,6, dejando reserva para inducción y rectificado. El acabado a Ø60,0 se conserva como escenario separado | Tiempos desarrollados (`data/fabricacion/tiempos-ruta-estudio.json#/ciguenal_sin_montaje_excentrico_acreditado/propuesta_excentrica_desarrollada_A_F`) |

C1–C6 comprueba superficies y reserva, conjunto comercial, acabado, pasadas
intermedias, montaje y fuerzas/rigidez del mango en su frontera de estudio.
Los barridos guardados distinguen muestreo, booleanos y holguras: una
intersección nula en poses discretas no garantiza por sí sola un barrido continuo.
La sombra de los ocho hombros (`data/fabricacion/cierre-geometria-proceso.json#/intencion_3/sombra`)
queda fuera del objetivo final; no ordena cambiar la preforma.
El contraste de los STEP actuales con las ocho sombras se realizó en Fusion
(script de captura retirado)
y se registra en `data/fabricacion/resultados/sombras-hombros-estados.json`.
En H0 cada sombra contiene 222,011449 mm³ de material; en H1 se anulan las
dos de M1, en H2 las de M4, en H3 las de M2 y en H4 las de M3. Las ocho
intersecciones con H4 y con el objetivo son nulas al redondear a 0,000001 mm³.
Esos estados son sólidos ideales: la desaparición booleana del material no
demuestra que el barrido de la herramienta de la ruta pueda retirarlo. La
formación del hombro requiere contrastar el recorrido con el material inicial
y la reserva del acuerdo; no basta con el diámetro cilíndrico de H4.

El contraste local en Fusion (script de captura retirado)
importa la preforma de estudio, H0, H4 y el objetivo actuales e identifica sus
huellas en la salida. En cada muñequilla usa una ventana coaxial de radio 40 mm
y longitud 50 mm: las diferencias preforma−H0 y H0−preforma son vacías, igual
que objetivo−H4. La coincidencia se limita a esas ventanas y a las booleanas
calculadas; no demuestra por sí sola una trayectoria ni la contención global.
En los ocho hombros se reconocen superficies tóricas con el mismo centro y
radio mayor 31,5 mm: el radio menor es 1,2 mm en H4 y 1,5 mm en el objetivo.
La diferencia nominal entre las superficies completas es 0,3 mm normal; aún
deben comprobarse sus recortes, transiciones y reserva útil de rectificado.
La cifra de seis decimales de la sombra es redondeo, no tolerancia del método:
el cierre de volumen de las restas locales presenta diferencias de hasta
0,386 mm³ con la propiedad de volumen empleada. Por tanto, esas restas no
justifican seis decimales de precisión en mm³ ni reparten el material del
hombro. H0 y H4 son estados ideales, no estados obtenidos por corte.
La [API de Fusion](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/BRepBody_getPhysicalProperties.htm)
distingue niveles de precisión para las propiedades físicas; no establece con
ellos una tolerancia dimensional de fabricación. Como referencia de escala,
0,386 mm³ es aproximadamente el 0,013 % de los 2.951 mm³ de diferencia
calculada H4−objetivo en la ventana de M3; esa relación no determina el
espesor local. La reserva nominal 0,30±0,05 mm es una hipótesis del proceso
de estudio y se contrasta dimensionalmente.

La comprobación en Fusion de los STEP actuales y el conjunto comercial
(script de captura retirado, resultado
`data/fabricacion/resultados/ascenso-hombros-ciguenal.json`) muestrea ocho
ángulos en cada uno de los ocho hombros. En las poses de 16,512° la plaquita
no intersecta el estado previsto; a 20° intersecta 0,000025 mm³ y a 32,7438°,
0,004563 mm³. El portaherramientas da intersección nula en las poses muestreadas.
El volumen positivo en la plaquita impide considerar el ascenso hasta 32,7438°
compatible con la forma H1–H4 que se pretende conservar.

Una segunda criba sustrae de una sombra de M1 el sólido completo de la plaquita
en seis ángulos de ascenso y doce giros de pieza por ángulo: de 222,011449 mm³
quedan 218,186188 mm³. Es un muestreo discreto del sólido entero, no un barrido
continuo de la arista ni una simulación de arranque. El recorrido actual no
justifica la retirada ideal de la sombra ni permite asignarla al rectificado;
el tiempo de estudio que presupuesta el ascenso debe interpretarse con este
límite. Falta definir y comprobar un recorrido o herramienta que resuelva el
hombro conservando la geometría requerida.

### Cribas de alternativas para acuerdos y hombros

#### Perfilado comercial previo a inducción (escenario de estudio)

Como alternativa de proceso se propone perfilar ambos lados de cada muñequilla
antes de CIG-03 y reservar a CIG-04 el acabado del llano y del acuerdo. En
CoroPlus Tool Library se han formado dos conjuntos de perfilado con mangos
`C2R-RS12-LE12DB` y `C2R-RS12-RE12DB`, ambos con la plaquita
`C2I-E2N-0200-RO 1225`; la biblioteca ofrece la plaquita en ambos asientos.
Los modelos detallados exportados están en
`data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local/`.
La biblioteca indica sección de mango de 12 mm, ancho de corte de 2 mm,
radio de punta 1 mm y profundidad máxima de corte de 12 mm. Un radio de
punta menor que R1,2 permite plantear el perfil sin equiparar los dos radios.
Las fichas de Sandvik identifican el [portaherramientas](https://www.sandvik.coromant.com/en-gb/product-details?c=C2R-RS12-LE12DB)
y la [plaquita](https://www.sandvik.coromant.com/en-gb/product-details?c=C2I-E2N-0200-RO%201225).
El modelo comercial y sus dimensiones no acreditan por sí solos el acceso al
conjunto del cigüeñal. Una primera pose ensayada en Fusion usaba un eje de
plaquita equivocado y no se adopta. Con la orientación corregida, la
[comprobación reproducible](../scripts/fusion_comprobar_perfilador_hombros.py)
sitúa el mango y la plaquita en ambos lados de las cuatro muñequillas: para
cuatro posiciones sobre el acuerdo y cuatro fases de pieza, usando el mango
correspondiente a cada lado y el objetivo original, no encuentra
intersección con el objetivo. Las distancias mínimas observadas son 0,55 mm
para el mango y 0,296 mm para la plaquita. Las poses son discretas; no incluyen
el material intermedio, la máquina ni los enlaces y no demuestran por sí
solas el acceso completo. La calidad y las condiciones deben contrastarse para
42CrMo4 +QT.

Para evaluar su efecto en la planta sin atribuir a Sandvik un ciclo calculado,
Fusion ha generado dos trayectorias de ranurado local para M1 a partir de capa
9 y del objetivo H1, mediante una representación CAM aproximada del conjunto
R1 × 2 mm; la ventana recortada no representa los demás elementos del montaje.
Con 240 rpm y 0,05 mm/vuelta para corte, entrada y salida —hipótesis, no
recomendaciones de Sandvik para el material— sus avances suman 102,36 mm y
511,82 s para los dos lados. El
[script](../scripts/fusion_generar_perfilado_hombro.py) los reproduce y genera
ambas operaciones con la opción de fallo ante colisión, sin errores de
generación. La simulación local mostró una advertencia de colisión: el
resultado de generación no la resuelve ni acredita una secuencia completa.

El [presupuesto exploratorio](../scripts/calcular_perfilado_hombros.py)
repite esos recorridos de M1 en las cuatro muñequillas, supone rápidos a
3.000 mm/min y añade 440 s de maniobras y cambios: por cada muñequilla se
supone cambiar del torno a un perfilador, pasar al perfilador opuesto y
restablecer el del torno. El incremento es 2.506 s/pieza y la carga, con
preparación, 9.362 s/pieza: 139 puestos nominales o 165 con la hipótesis de
entradas y disponibilidad del recuento. Incluye el
ascenso ya presupuestado, parte de recorridos en vacío y maniobras supuestas;
no es un tiempo optimizado ni un ciclo adoptado. El escenario no sustituye
todavía los datos ni el recuento vigente.

#### SDJCR inclinada 30° (descartada)

Una criba alternativa en Fusion (script de captura retirado)
gira el conjunto SDJCR R0,4 30° en el plano axial-radial alrededor del centro
de nariz, con signo opuesto para cada lado. No es el índice 0/180° de M-R1
ni la guiñada ensayada alrededor del mango. Para cada hombro, con pasos de
5° sobre el arco H1–H4, el máximo solape calculado de la plaquita con el
estado posterior es aproximadamente 0,000005 mm³ y el mango no da volumen
de intersección. Los puntos teóricos de contacto están en un arco del STEP
de radio 0,396875 mm, entre una cara plana y una cónica, en las poses de
los ocho hombros. Esa identificación geométrica de la nariz no asegura por
sí sola incidencia ni arranque. Contra el estado de entrada a cada muñequilla
el mango intersecta entre aproximadamente 18 y 85 mm³: debe retirarse ese
material antes de las poses correspondientes. Con los STEP candidatos de la
novena capa la intersección se reduce a unos 1,6–4,2 mm³ en las poses
muestreadas, sin desaparecer. Esos sólidos son estados de estudio y la
intersección no prueba que se hayan alcanzado ni que una pasada adicional sea
inviable. Son pruebas discretas, no un barrido continuo, una secuencia viable
ni una nueva orientación de M-R1 acreditada.

En el centro del corredor de M1 (Rc=100 mm), el giro de relevo de 180°
alrededor de +Y lleva la plaquita y el mango de una de esas poses inclinadas
a la otra: las diferencias booleanas entre ambos sólidos son vacías en ambos
sentidos. La prueba acredita esa correspondencia cinemática de extremos, no
el asiento inclinado, la trayectoria de giro ni la holgura de la estación.

Al girar la pieza alrededor del eje de cada muñequilla, con la herramienta
en la pose inicial del arco, el mango intersecta el estado posterior ideal en
unos 4.273 mm³ por hombro: a 90° de giro para M1 y M4 y a 270° para M2 y M3.
Se comprobaron ambos lados y las fases 0°, 90°, 180° y 270°. Esta colisión
afecta al material que debe conservarse, por lo que la orientación de 30°
con el mango completo queda descartada para el giro de pieza planteado. No
la resuelve eliminar solo material sobrante ni el relevo de la estación.
El rectificado del acuerdo y una trayectoria alternativa siguen pendientes.

#### Soporte acodado y extensión cilíndrica previa (criba preliminar)

Para eliminar el roce del mango sobre el candidato de capa 9 antes de entrar al
acuerdo, una extensión cilíndrica en Fusion (script de captura retirado)
ensaya retirar idealmente, después de capa 9, la corona exterior a R30,3 mm
hasta los extremos del llano, a 19 mm de cada centro: 1,2 mm adicionales por
lado respecto a los 17,8 mm del estado candidato. La corona no intersecta
el estado posterior ideal. Con la SDJCR neutra y el material ideal actualizado
en cada avance, las muestras cada 0,1 mm y cada 30° de giro no muestran
intersección del mango con ese material ni de plaquita o mango con el estado
posterior, en los ocho lados. La banda de 1,2 mm contiene aproximadamente
521 mm³ por hombro en la capa 9 ideal y debe retirarse por capas, no
atribuirse a una única pasada ligera. Una criba adicional de nueve radios
entre 32,25 y 30,30 mm en los ocho hombros, con material ideal actualizado,
paso axial 0,2 mm y fases 0°, 90°, 180° y 270°, no encuentra solape de mango
con stock ni de mango o plaquita con el estado posterior. No comprueba los
enlaces entre capas ni demuestra que el filo real genere la retirada ideal;
capa 9 es un estado candidato sin enlaces ni relevo, no una pasada ya
acreditada. El presupuesto existente ya cuenta 19,00 mm de cilindrado en la
capa 9 y 19,19 mm en las capas 2–8; cualquier revisión de tiempos debe
comparar los recorridos realmente incluidos antes de añadir longitud o
auxiliares.

Como alternativa preliminar para el perfilado del hombro sobre ese stock
despejado, una criba de soporte acodado en Fusion (script de captura retirado)
recorta geométricamente la cabeza del mismo STEP a 60 mm de la nariz y
añade una conexión transversal, un mango radial, un bloque de 36 mm y una
brida Ø80 mediante sólidos simples. En ambos hombros de las cuatro
muñequillas, para ángulos del acuerdo 0°, 30°, 60° y 90° y fases de pieza
cada 30°, esos cuerpos no intersectan los estados posteriores ideales ni el
sólido resultante de la extensión cilíndrica. Las envolventes se solapan
entre sí en la unión, sin que eso defina una unión fabricable. Contra los
STEP candidatos de capa 9 sin extender, la cabeza todavía intersecta hasta
unos 3,9 mm³ en esas muestras; los demás cuerpos no dan intersección.
Tampoco intersectan los cuerpos las envolventes cilíndricas llenas Ø240 × 20 mm
de las cinco posiciones de luneta en las cuatro poses del acuerdo; esas
envolventes abarcan anillos y carcasas idealizados, no la luneta completa.
Es una hipótesis geométrica, no un portaherramientas comercial ni una
selección: faltan comprobar filo e incidencia, estación completa, entrada,
retirada, rigidez y comportamiento entre muestras.

El relevo de esa envolvente (script de captura retirado) se ha muestreado en
Rc=100 mm, con la pieza detenida y los estados posteriores ideales, cada 15°
de giro de la estación. Plaquita, cabeza, conexión, mango, bloque y brida no
intersectan la pieza ni los cilindros llenos Ø240 × 20 mm de las cinco lunetas
en esas muestras para las cuatro posiciones. No se han comprobado los estados
reales durante cada relevo, otros componentes de la máquina ni la holgura
entre muestras; tampoco se acredita la construcción. En la criba de entrada
correspondiente (script de captura retirado), la pieza permanece primero en
la fase 0°: se ensaya el movimiento radial Rc100→33 en el centro y el
desplazamiento axial hasta el hombro. Para los ocho lados las muestras no dan
intersección con el stock ideal despejado ni con el estado posterior. Si se
gira la pieza durante esos enlaces aparecen interferencias importantes; por
tanto, esa entrada se plantea con el husillo detenido. Ya en el hombro, la
bajada Rc33→30,697 muestra intersección de la plaquita con el stock, pero no
de los demás cuerpos, y no da intersección con el estado posterior en las
cuatro fases muestreadas. Se trata de una posible entrada de corte: debe
identificarse el filo que retira el material y comprobarse el arranque y la
parada en posición segura. La prueba usa fases y pasos discretos, sin incluir
los anillos ni la pieza con su material intermedio real; no acredita la
entrada completa.

#### Muela perfilada y sensibilidad en CIG-04 (criba condicional)

La misma muela de estudio se ha contrastado también directamente con los cuatro
STEP candidatos de capa 9, sin suponer que el torneado haya producido H4. El
[script de Fusion](../scripts/fusion_comparar_muela_capa9.py) compara una
ventana local de 41 mm y radio 35 mm por muñequilla. La envolvente ideal del
perfil retira unos 4.689 mm³ por ventana y no intersecta el objetivo. El
exceso local respecto al objetivo tras esa resta es de 589–643 mm³: unos
546–596 mm³ están dentro de R30, donde el objetivo incluye conductos que se
taladran posteriormente a CIG-02M; quedan unos 43–47 mm³ fuera de ese cilindro
sin identificar en esta comparación. Estos volúmenes son indicativos, no
tolerancias ni prueba de un ciclo de rectificado.

Con la muela completa idealizada, en los cuatro candidatos y las fases cada
30°, hay intersección con el material a 2,0 mm de la posición final y no se
detecta a 2,5 mm. Esa distancia es de desplazamiento radial del centro de la
muela: no es espesor de capa templada ni profundidad local de corte. Los STEP
de capa 9 son estados geométricos propuestos, no material obtenido mediante un
programa CNC; la comprobación tampoco acredita la máquina ni la carga térmica.
Como contraste puntual en M1, a 18,5 mm del centro de la muñequilla y hacia
+Y, el candidato llega aproximadamente a R32,5 mm frente a R30,0 mm del
objetivo. Si ese estado se mantuviera hasta después de la inducción, la
retirada local en esa sección superaría la reserva radial de 0,30 mm del
llano. Por ello no se debe adoptar el plongée perfilado posterior al temple
con el tiempo anterior sin definir primero el perfil que recibe la inducción.

Para examinar esa transferencia sin cambiar aún CIG-04, una criba de muela
perfilada en Fusion (script de captura retirado) supone la muela Ø650 mm ya
contemplada, con un llano de 38 mm y bordes R1,5 mm. En las cuatro muñequillas,
el sólido de revolución ideal del perfil no intersecta el objetivo y retira
unos 2.683–2.684 mm³ por ventana local de H4; la muela completa tampoco
intersecta el objetivo en las fases muestreadas cada 30°. El sólido ideal es
un barrido geométrico del perfil, no una simulación de rectificado ni una
comprobación continua de la muela completa. Queda una diferencia local
H4−objetivo de unos 139–152 mm³, de los que unos 123–134 mm³ están dentro
del cilindro final R30. En cada muñequilla, ese volumen interior coincide con
la prolongación del cilindro Ø5 mm de un conducto del objetivo; el taladrado
corresponde a CIG-02T, después de CIG-02M. No debe atribuirse esa diferencia
interior a material exterior del acuerdo ni a la muela. El resto de la
diferencia local no queda asignado por esta coincidencia.

El [folleto de Berco RTM 270](https://www.yumpu.com/en/document/view/47040769/rtm-270-b-berco-spa)
describe el rectificado de diámetros y acuerdos mediante un accesorio y el
perfilado de la muela; no verifica esta geometría ni identifica una máquina
adecuada al montaje. La asignación, muela real, sujeción, enlaces y tiempos
del rectificado de acuerdos siguen sin decidir.

En las cuatro posiciones y fases cada 30°, la muela supuesta aún intersecta
H4 cuando su centro está 2,0 mm radialmente por fuera de la posición final;
a 2,5 mm no da intersección en esas muestras. Por ello la aproximación radial
y su tiempo no pueden reducirse sin más a los 0,30 mm del llano. La distancia
de desplazamiento de la muela no equivale al espesor local retirado ni
demuestra que haya que rectificar 2 mm de profundidad normal. Deben
comprobarse la secuencia, la carga de los bordes y su efecto térmico.

Como sensibilidad, si los cuatro recorridos perfilados de 2,5 mm se hicieran
completos al avance de partida vigente de 0,004 mm/vuelta y a la velocidad de
pieza de 0,35 m/s sobre Ø60,6, sustituyendo los cuatro recorridos de 0,30 mm
ya presupuestados, el incremento cinemático sería aproximadamente 1.197 s
por cigüeñal. Con los demás términos sin cambios, la carga de CIG-04 pasaría
de 1.092 a unos 2.288 s/pieza, incluida preparación amortizada: 34 puestos
nominales frente a 17, o 40 frente a 20 con la misma hipótesis de pérdidas.
Es una comparación condicionada, no el ciclo ni el recuento adoptados: incluye
al avance de trabajo el tramo inicialmente libre y no define avance de bordes,
perfilado de muela, calor ni auxiliares nuevos. No se añade a los cuatro
plongées existentes otra retirada completa del llano.

### Condiciones de corte y auxiliares de CIG-02M

El contraste registrado para 04-PM sitúa la pasada axial por capas de 0,25 mm
y la capa final de 0,20 mm por debajo de su profundidad mínima de referencia;
la apertura también usa un avance inferior al mínimo registrado. El modelo
estima para la apertura 18,03 N y 9,986 µm, y para la pasada axial de 0,25 mm
84,50 N y 99,863 µm. Estas cifras no determinan la forma de la viruta. La
velocidad a 240 rpm queda por debajo del intervalo de referencia registrado,
cuya fuente específica requiere contraste. -PF queda como alternativa
documental que requiere revisar referencia, calidad y radio de punta, sin
sustitución automática de la plaquita.

Para presupuestar auxiliares se fija el orden +/− de las dos semipasadas de
cada una de las nueve capas, en M1→M4→M2→M3. El
[inventario reproducible](../scripts/calcular_auxiliares_ciguenal.py) queda en
`comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F/area_F_secuencia_y_tiempos/inventario_auxiliares`:
72 arranques, 72 paradas orientadas y enclavamientos en θ=0°, 71 relevos
M-R1, tres transferencias de pareja de anillos y una inversión de fase.
No es el mínimo teórico de indexados ni un programa NC. Cada relevo conserva
la 04-PM; el cambio a 08-PM y el acabado Ø60,0 tienen consumo cero en esta ruta.

Tras R1 hasta Rc=33 mm —ya contado en el corte—, parar y enclavar, retornar
R2 al centro de la muñequilla y retirar R3 hasta Rc=100 mm; indexar M-R1 y
confirmar bloqueo antes de volver por R3/R2. Liberar C y arrancar antes de
la siguiente entrada de corte. Entre muñequillas, efectuar en ese corredor
las transferencias de apoyos y el control de referencia; el apoyo sustituto
toma carga antes de abrir el anterior, manteniendo los extremos capturados.
Controlar fase, excentricidad y diámetro en cada muñequilla.

La última semipasada termina en M3, fase 180°, anillos 3–4 y signo M-R1 −;
la siguiente pieza comienza en M1, fase 0°, anillos 1–2 y signo +. El ciclo
repetitivo necesita por tanto un relevo adicional de retorno, además de los
71 internos, y restablecer fase, apoyos y posición. Los centros nominales
recorren 684 mm entre muñequillas y distan 228 mm entre M3 y M1; no son por
sí mismos una trayectoria ni un tiempo de máquina. La descarga y la carga
podrían solaparse con parte del retorno; el presupuesto siguiente los cuenta
en serie para no depender de ese solape.

El cálculo anterior de la primera capa contaba una sola penetración radial por muñequilla.
Tras retirar e invertir para la segunda semipasada también hay que volver
desde Rc=33 mm hasta la profundidad de trabajo. Se presupuesta al mismo avance
de 0,01 mm/vuelta que la primera, sin suponer recorrido en vacío: añade 35,313 s
al corte de las cuatro muñequillas. No se afirma que toda esa entrada corte.

El [presupuesto reproducible](../scripts/calcular_auxiliares_ciguenal.py)
sustituye las provisiones anteriores. Cuenta en serie:

- Aproximación: 144 recorridos R3 de 67 mm y 912 mm entre centros, a una
  velocidad media supuesta de 3000 mm/min, más 72 posicionamientos R2 de 2 s:
  355,2 s. Los centros son una aproximación del recorrido, no un programa NC.
- Cambios: 72 secuencias de arranque 2 s, parada orientada 3 s, bloqueo y
  liberación C de 1 s cada uno, y 72 relevos M-R1 de 4 s, incluido el retorno:
  792 s. Cada relevo incluye desbloqueo, giro, bloqueo y confirmación.
- Manipulación: tres transferencias de apoyos de 60 s, dos cambios de fase
  de 90 s (ida y retorno) y 60 s de carga y descarga: 420 s.
- Control: cuatro controles de 90 s: 360 s. Total auxiliar: 1927,2 s.

Son hipótesis de planificación, no tiempos medidos, límites garantizados ni
prestaciones de un modelo comercial. El presupuesto incluye retorno y carga
sin solapes; R1 ya está en corte. No añade el acabado ni un cambio de plaquita.

Para desarrollar esa secuencia se elige como arquitectura de estudio un
accionamiento eléctrico coordinado de C1–C2 con frenado controlado por el
propio accionamiento y retención hidráulica una vez confirmada la parada.
Para M-R1 se elige giro por motor y enclavamiento hidráulico con dentado
frontal, con confirmación de las dos posiciones 0°/180°. La corredera de fase
se mueve y enclava con C detenido. El principio de giro eléctrico y bloqueo
hidráulico existe en [torretas SAUTER](https://www.sauter-feinmechanik.com/index.php?L=2&id=26);
el [catálogo de torreta de corona](https://www.sauter-feinmechanik.com/fileadmin/user_upload/downloads/kataloge/PI-25.3_e_view.pdf)
advierte que los tiempos dependen del motor, utillaje y transmisión. Estas
referencias no identifican una torreta comercial compatible con M-R1 ni un
freno o un accionamiento de husillo dimensionados para este montaje.

Con la inercia supuesta de 0,400 kg·m² y 240 rpm, la energía cinética es
126,3 J; una rampa lineal hipotética de 2 s requiere 5,027 N·m de par inercial.
Aplicarla también a 72 arranques y 72 paradas supondría 288 s, antes de
asentamiento y confirmaciones. Es una comparación cinemática, no una duración
acreditada ni un suplemento que deba sumarse a las provisiones actuales.
Para seleccionar componentes concretos y validar tiempos faltan inercia y
envolvente reales del conjunto móvil, curva de par y frenado, movimiento
de la corredera y tiempos de bloqueo, control y movimientos bajo carga.

La [UNE-EN ISO 23125:2015, versión corregida 2016-03-15](https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/pdf/UNE/N0055172),
consultada en español el 11-11-2026 mediante
[Catoute](https://catoute.unileon.es/view/action/uresolver.do?operation=resolveService&package_service_id=13081111650005772&institutionId=5772&customerId=5770&VE=true),
fundamenta la actuación manual del portapieza con husillos parados y la
vigilancia del apriete/recorrido (5.2.3), la prevención de movimientos
imprevistos (5.8) y la validación de velocidades al reiniciar (6.2.5).
No fija duraciones ni certifica el útil, sus enclavamientos o su integración.

La envolvente funcional única exige entre platos ≥900 mm, volteo sobre bancada
mayor que Ø523,555208 mm y sobre carro ≥380 mm; sincronismo C1–C2 ≤±0,002°,
bloqueo en θ=0°, dos anillos Ø180 con carcasas Ø240 y estación M-R1 indexable
0/180° en Rc=100 mm. El mínimo anterior Ø520 no contiene la brida Ø80 medida.
La brida Ø69,650 (`data/fabricacion/cierre-geometria-proceso.json#/intencion_3/brida_dentro_de_260`)
es una alternativa geométrica que no sustituye ese montaje. No hay margen
físico añadido a la envolvente medida ni máquina comercial seleccionada.

Los ensayos SDJCR 2020, cabeza fija y M-R2 co-radial estrecho se conservan en
el JSON geométrico como descartes: interferencia de cabeza/mango, falta de
cobertura con orientación única o colisión de la estación pasiva. Las auditorías
corrigieron recorridos parciales sin invalidar los choques realmente observados.
Las referencias A/C y las pruebas C4 previas permiten interpretar cómo se
obtuvo el cierre; sus tiempos y diagnósticos intermedios no son estados vigentes.
El registro CIG-EXC conserva como antecedente los tiempos anteriores de
5.973,833 s y 6.732,099 s. El balance usa el desarrollo del área F:
6.736,345 s hasta Ø60,6 mm; 7.494,611 s con acabado Ø60,0 es alternativa
excluida. Ninguno de esos tiempos es un ciclo medido.

### Transferencia medible y aceptación de estudio A/C

El presupuesto A/C (`data/fabricacion/geometria-montaje-excentrico-fusion.json#/transferencia_referencias_AC`)
se reproduce con [calcular_transferencia_excentrico.py](../scripts/calcular_transferencia_excentrico.py).
Suma límites absolutos y una sola banda de incertidumbre; no modifica la
aceptación del diseño ni acredita repetibilidad de un instrumento.

Con giro parado y extremos capturados: limpiar y estabilizar; medir ejes
sobre dos apoyos separados y origen axial; obtener excentricidad/fase de los
centros de muñequilla y medir en ambos extremos. Ajustar y volver a medir
al bloquear y precargar. El soporte sustituto toma carga antes de retirar
el anterior. Comparar los mismos puntos tras transferir y descargar,
sin compensar errores de signos opuestos ni contar dos veces sincronismo.
Antes de CIG-02E verificar referencias antes de retirar cajeras sacrificiales.
Si se excede la cuota, detener y reajustar; repetir control tras inducción y rectificado.

Se exige CMM o sistema equivalente validado para ese volumen y giro bajo
carga, con incertidumbre suficiente; certificado o resolución aislados no
lo prueban. La validación física necesita montajes/descargas repetidos con
cargas y temperaturas representativas y un protocolo estadístico, no una
transferencia nominal única. Contactos y repetibilidad siguen pendientes.

## Datos del baño y del horno

R es la suma de cinco tramos para una pieza, no un ciclo medido ni una
trayectoria térmica única. El [cálculo térmico](../scripts/calcular_bano_horno.py)
usa las condiciones de baño y horno (`data/fabricacion/condiciones-bano-horno.json`);
los resultados (`data/fabricacion/soluciones-procesos-posteriores.json#/bano_horno`)
y el escenario de ruta (`data/fabricacion/tiempos-ruta-estudio.json#/escenario_bano_horno_calculado`)
son la referencia numérica, sin convertir R/B en ocupación industrial sin lote y recurso.
La suma es una envolvente de tramos: subida y permanencia usan aire mínimo
a 174 °C; el enfriamiento parte de 180 °C aunque el tramo previo termine por
debajo. No representa una evolución térmica continua ni una cota superior
validada para cualquier instalación.
La permanencia exige 3.600 s continuos en 150–180 °C desde que la carga
representativa alcanza el mínimo prescrito. Una salida de banda no completa
esa permanencia. Uniformidad en cámara vacía no verifica la carga real.

El manual UCON, p. 22, tabla 11, distingue ducha abierta (generalmente
<20 psig, 0,138 MPa) y sumergida (>40 psig), con variación según el diseño.
Esas condiciones no son intercambiables ni demuestran equivalencia con
0,45±0,05 MPa del ejemplo. El registro de
`condiciones-bano-horno.json#/bano/referencia_propiedades` conserva la
referencia de propiedades al 10 % vol y su límite de aplicación. Se mantiene
la hipótesis de presión del ejemplo sin seleccionar UCON A para ella ni
deducir h(T), HRC o d450 del caudal térmico calculado. La mezcla y ducha
permanecen sin cualificar; no se cambia el tiempo de estudio por esta comparación.

La configuración PNR/horno/Festo (`data/fabricacion/catalogos-bano-horno.json`)
y su verificación (`data/fabricacion/verificacion-catalogos-bano-horno.json`)
conservan referencias e interfaces. Son comparadores de estudio, sin compra
ni cualificación. Presión no es caudal; datos con agua no acreditan PAG;
cobertura ideal no demuestra impacto ni transferencia térmica. Los plazos
de auxiliares requieren confirmaciones y detención si fallan. Mantener masas,
centrado y montaje térmico presupuestados; la variante de carrera tiene su
propio R y no sustituye automáticamente la referencia.

## Esperas, calidad y retornos comunes

| Punto candidato | Motivo funcional | Regla propuesta y pendiente |
| --- | --- | --- |
| Recepción pendiente | Documentación, identificación o inspección sin resolver | Retener separado de preformas liberadas; la devolución al proveedor se decide fuera del flujo disponible |
| Entrada de cada familia | Abastecimiento y desacoplamiento de la logística | Posiciones identificadas por familia; capacidad y prioridad por definir |
| Entre bloques | Diferencias de ciclo, transferencia, avería o control | Dibujar posiciones cuando se conozcan operaciones; no crear un buffer obligatorio tras cada máquina |
| Antes y después de inducción | Disponibilidad del proceso, condición térmica y autorización para acabar | Tiempo y condiciones de manipulación por especificar; no fijar una espera de enfriamiento arbitraria |
| Antes y después del lavado | Disponibilidad del lavado, formación de lote en cigüeñal y recepción de la descarga | Distinguir pieza sucia de limpia y proteger la salida; tamaños de espera sin dimensionar |
| Retención de calidad | Resultado no conforme o pendiente de decisión | Identificar y bloquear consumo y expedición. No hay catálogo de defectos ni ruta de reparación. La corrección de desequilibrio no cuenta como recuperación |
| Producto terminado | Pieza liberada pendiente de pedido o entrega | Conservar protección y estado; sin mezclar pendiente de control con disponible |

No se adopta un catálogo de defectos ni una ruta de reparación. La pieza no conforme se retiene. No hay porcentajes de rechazo ni tiempos de decisión. Una corrección de desequilibrio prevista dentro del proceso no es una recuperación de calidad. El rechazo se segrega y recibe un destino autorizado; no se trata automáticamente como viruta de mecanizado.

## Fuentes y límites

Los precedentes de JLR y GROB y su alcance están en el
registro de ejemplos industriales de distribución (`data/distribucion-planta/fuentes/fuentes.json`).
Respaldan estudiar mecanizado, lavado y control dentro de cada familia, pero
no transfieren geometría, ciclo ni estaciones al caso. En particular, la
instalación de asientos/guías del ejemplo GROB queda fuera de nuestra ruta.

Se contrastan además cuatro fuentes primarias, abiertas el 2026-10-26. Las
copias, citas y localizadores se conservan en
registro de fuentes de las rutas (`data/distribucion-planta/fuentes/rutas-fuentes.json`).

| Fuente y pasaje | Aportación al recorrido | Límite de la aplicación |
| --- | --- | --- |
| [Menon: ejemplo de taller de mecanizado](https://www.menon.in/machinshop.html); apartado de características | Declara líneas de culata, taladrado robotizado y lavado, además de carga/descarga automatizada | La página reúne culatas y bloques; no permite asignar todos sus taladros a nuestra culata ni copiar sus capacidades |
| [IIC: mecanizado y montaje de culatas](https://www.oemsupplier.com/project/cylinder-head-manufacturing-and-assembly/), recepción, mecanizado, inspección y limpieza | Describe recepción e identificación de fundiciones, varias operaciones de mecanizado, verificación y limpieza de culatas | Incluye ensamblaje y pruebas de otra frontera; no obliga a instalar componentes ni a reproducir su plan de inspección |
| [ALFING: fabricación de cigüeñales grandes](https://mafade.alfing.de/en/products/crankshafts/crankshafts-for-large-engines); mecanizado, acabado y montaje | Enumera fresado, torneado, taladrado profundo, desbarbado, rectificado y equilibrado; describe lavado y comprobación de suciedad residual | Son cigüeñales grandes y procesos variables; no se transfieren tamaño, máquinas, dentado o montaje de accesorios al caso |
| [AVL Schrick: procesos de fabricación de cigüeñales](https://www.avl.com/en/locations/avl-schrick-performance-components/theory-behind-our-expertise); apartado de cigüeñales | Sitúa tratamiento térmico, incluida inducción, antes de acabados como rectificado y desbarbado | Refuerza una precedencia ya elegida; no acredita la receta del caso ni obliga a incorporar nitruración |

Estas evidencias respaldan las familias de operaciones y la precedencia
tratamiento–acabado. La propuesta de posición relativa de los apoyos y la
comparación I/U siguen siendo razonamientos del diseño; las fuentes no
demuestran su optimalidad. El orden de estudio y las transferencias de
amarre de este documento son propuestas propias apoyadas en las superficies
de entrega, no prescripciones de esas fuentes. La recuperación de
calidad no está adoptada. La receta inicial de inducción es una propuesta de estudio; no está cualificada.

Los STEP comerciales y sus diagnósticos se identifican en el JSON geométrico
del montaje excéntrico. Sus pruebas intermedias se interpretan con el cierre
de estudio y los límites del [apartado CIG-02M](#desarrollo-pendiente-del-montaje-excéntrico-cig-02m).
