# Diseño de estudio de preformas, amarres y aceptación

**Cigüeñal: objetivo actualizado.** El usuario ha aclarado que la pieza
válida es [Ciguenal.step](../data/cad/Ciguenal.step). Las referencias a
P-CIG-5-C y sus galerías describen el desarrollo anterior; no equivalen al
original ni autorizan trasladar sus operaciones o tiempos sin revisión.

El caso se concreta como **diseño nominal de estudio para el TFG**, por
decisión del usuario. Las reservas, cargas, tolerancias y límites de este
documento son hipótesis elegidas para calcular y comparar el proceso. No son
datos de un proveedor, resultados de ensayos ni una liberación industrial.
Se mantienen la culata AlSi7MgCu0.5 T5, el cigüeñal 42CrMo4 recibido +QT,
la inducción en planta y el montaje externo de guías y asientos.

Los nominales de este documento no son una adopción de herramientas ni de
condiciones de corte. Las rutas son dueñas de las secuencias y los tiempos.

Los datos de cálculo (`data/fabricacion/estudio-fabricacion.json`) son la
definición numérica del estudio; los
resultados geométricos (`data/definicion-piezas/resultados/estudio-fabricacion-fusion.json`)
y cálculos (`data/definicion-piezas/resultados/estudio-fabricacion-calculos.json`)
recogen las comprobaciones. Las [rutas](rutas-fabricacion.md)
mantienen la secuencia y los puntos de parada.

La ampliación de radios está en
CUL-E-02 (`data/definicion-piezas/resultados/radios-culata-fusion.json`), y los
requisitos de entrada y controles de lote en la
[especificación de suministro](diseno-fabricacion-estudio.md#suministro-nominal-y-recepción).

## Método de definición y comprobación

Definir primero la operación: superficie y requisito, estado y material,
referencias, amarre, máquina funcional, herramienta, condiciones y procedencia.
Después comprobar acceso, estabilidad, contacto y deformación relevante;
solo entonces adoptar condiciones y tiempos en el modelo de planta. Si una
comprobación esencial falla, revisar proceso/amarre; si depende de un dato
inaccesible, reformular o limitar la conclusión. No cerrar un FEM antes de
conocer las operaciones que originan sus cargas ni reducir cargas/cuotas para cumplir.

### Alcance del cierre nominal de culata

El usuario limita ese cierre a geometría, operaciones, amarre conceptual,
controles y tiempos para dimensionado y simulación. No exige cargas, rigidez,
estructuras ni FEM. Los resultados mecánicos anteriores conservan su alcance:
no reabren este encargo ni prueban imposibilidad de fabricación. La cualificación
física, repetibilidad y capacidad estadística industrial no se prometen como
etapa posterior del TFG. Montecarlo no convierte supuestos en medidas.

### Medios y modelos mecánicos

La geometría se analiza mediante MCP Fusion, comprobando cuerpo, documento
y revisión según la [base CAD](../data/cad/README.md#base-para-las-operaciones-de-mecanizado).
ToolGuide aporta recomendaciones y Tool Library conjuntos que deben contrastarse.
La cita permitida (`data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/cita-permitida-2026-10-28.json`)
fija los límites de las durezas de catálogo; no son durezas de suministro ni
kc1 una fuerza del caso. La integración no soporta transferencia automática
de torneado. Comprobar sesión y funciones cuando se ejecuten, sin presuponer
su disponibilidad por una consulta histórica (`data/fabricacion/fuentes/preformas-fabricabilidad/coroplus-preformas.json`).

Para estudios mecánicos justificados, usar el modelo más sencillo que permita
decidir: localización, equilibrio, contacto, esfuerzos y presiones en todos
los amarres. FEM se justifica donde ese modelo no resuelve la deformación
relevante. Representar pieza completa y estado realmente mecanizado, refinando
en superficies medidas y contactos; justificar simplificaciones. Antes de
mallar fijar material, cargas, contactos, salidas, error y aceptación. Exigir
solución terminada, equilibrio, contacto coherente, independencia de malla
y sensibilidad a entradas inciertas. Convergencia del solver no basta.
Comprobar licencia, memoria y funciones; no presuponer GPU ni software/datos de pago.
Las acciones de resultados históricos no son órdenes de reanudar un solver.

## Preformas nominales

Se adoptan PF-CUL-02 y PF-CIG-02. Son sólidos de entrada para el estudio del
mecanizado, no planos de molde, machos, matriz ni suministro contratado.
Las superficies que no se mecanizan conservan el nominal de referencia;
esta idealización no demuestra salidas, llenado, fibra, integridad ni
variación real de fundición o forja. No se escala el cuerpo completo.

| Zona | Entrada nominal elegida | Reserva o transformación |
| --- | --- | --- |
| Culata, inferior y cierres | z = −3 y 83,559146 mm | 3 mm normales a cada plano de entrega |
| Culata, laterales de gases en PF-CUL-02 | y = ±92 mm | 2 mm por lateral hasta ±90 mm; conservar paredes de conductos |
| Culata, guías | Prenúcleos coaxiales Ø3 mm | Mecanizar a Ø6; exterior Ø12 conservado |
| Culata, asientos | Cámaras Ø30/34 de la referencia | Cajas Ø31/35 y fondos modelados. La reserva radial de 0,5 mm es la semidiferencia de esos diámetros de estudio; las cámaras no se desplazan en la preforma |
| Culata, distribución | Catorce superficies parciales Ø9 | Reserva radial de 1 mm hasta las catorce caras Ø11 |
| Cigüeñal, apoyos y muñequillas | Ø69 y Ø65 | Reserva radial de 2,5 mm hasta Ø64/60 |
| Cigüeñal, brida y extremo | Ø156/36; extremos x = −659,7 y 73 mm | 2 mm radiales y 3 mm por cara extrema |
| Cigüeñal, comunicaciones y fijaciones | Zonas macizas | Crear cuatro redes y los diez taladros lisos de brida; no inferir roscas |

La entrada de CUL-01.3 es la
[PF-CUL-J definida en suministro](diseno-fabricacion-estudio.md#definición-lateral-adoptada-para-la-culata).
Los balances siguientes de PF-CUL-02 conservan su alcance histórico.

Fusion comprueba un sólido por preforma, contención completa de la entrega
y diferencia booleana de material positivo. Los STEP se reimportan y se
comparan en ambos sentidos. Los F3D y STEP están en
[data/cad/estudio](../data/cad/estudio/).

Los balances geométricos (`data/definicion-piezas/resultados/estudio-fabricacion-calculos.json`)
usaron densidades hipotéticas y sólidos identificados, no masas máximas de lote.
La culata se comparó contra CUL-E-01: ese balance no se atribuye a CUL-E-02 ni
PF-CUL-J. La columna de cigüeñal corresponde a P-CIG-5-C; el balance contra
entrega v3 es antecedente separado. No usar esas masas históricas para manutención.

Para cada reserva se exige `s − variaciones − saneado − acabado ≥ 0`.
Las partidas son distintas y se suman en peor caso. Por ejemplo, la caja
dispone de 0,5 mm radiales: 0,10 de variación del prenúcleo, 0,10 de
descentrado, 0,05 de localización, 0,10 de saneado y 0,05 de acabado dejan
0,10 mm de margen. Son presupuestos impuestos al estudio, no capacidad
probada del suministro. La contención booleana acredita el nominal; no
acredita automáticamente todos los brutos de una población variable.

### Criterio para dimensionar las reservas

ISO 8062-3:2023, §1, exige dimensiones indicadas y declara que no se aplica
a modelos CAD 3D sin ellas. Sus grados de tolerancia y sobrematerial,
incluida la orientación del anexo B, no eligen automáticamente el grado de
esta culata. ISO 8062-4 ofrece un marco de perfil y referencias generales;
su alcance excluye mecanizar las superficies datum de fundición. No se
declara aplicable ese marco a las referencias mecanizadas propuestas.

La guía FIA distingue modalidad de forja y trata las reservas de acabado,
las salidas y el desarrollo de dimensiones para mecanizado. Sirve para
preparar el acuerdo comprador–forjador. No proporciona una reserva
transferible a este cigüeñal sin modalidad, sección y plano de recepción.

En cada zona se deben enfrentar la envolvente extrema de recepción y la
envolvente necesaria para obtener la entrega, incluyendo variación de
forma/posición, material superficial que deba eliminarse y efectos de
tratamientos. Debe comprobarse que no se cuentan dos veces las mismas
desviaciones. Para un diámetro exterior, la relación nominal es
`D_preforma = D_entrega + 2·s_radial`; para un alojamiento prenucleado,
`D_prenúcleo = D_alojamiento − 2·s_radial`. Cada reserva axial se define
por su cara. Son relaciones geométricas. Los valores de `s` elegidos para
el estudio están en el diseño nominal; no son cadenas de tolerancia de un
suministro ni una capacidad demostrada del proveedor. La contracción del molde o la matriz y los ángulos
de salida pertenecen al diseño del proveedor; no se obtienen escalando el
cuerpo final para simular una preforma recibida.

## Referencias y amarres de estudio

Los contactos y cargas nominales (`data/fabricacion/estudio-fabricacion.json`)
y su comprobación geométrica (`data/definicion-piezas/resultados/estudio-fabricacion-fusion.json`)
son la definición detallada. Localizar, apoyar y sujetar son funciones distintas;
las referencias de proceso no son automáticamente datums de aceptación.

| Pieza | Localización y sujeción de estudio | Condición de uso |
| --- | --- | --- |
| Culata | A: plano inferior en tres contactos; B: lateral terminado +Y en dos; C: contacto longitudinal. Antes de terminar B se usa el lateral opuesto. Precargas primarias de 2.500 N, laterales 3.000 N, axial 2.000 N y contrapunto 2.500 N | Palpar cámaras y corregir origen antes de tratar una cara colada como precisa. No apoyar bocas, fondos ni caras parciales; terminar las zonas ocupadas por aprietes tras reubicarlos y verificar referencia |
| Cigüeñal | Dos V sobre apoyos exteriores; cara de brida fija X y muñequilla próxima fija fase. Aprietes de estudio: 4.800 N por V, 2.300 N en fase, 2.500 N axiales | No usar taladros de brida como centradores. El equilibrio entre V no cubre cortes en voladizo ni acredita rigidez; los extremos y CIG-EXC tienen sus propios casos |
| Tapa | A/B/C en disposición 3-2-1 sobre caras de entrada; tres aprietes de 2.500 N para los siete taladros. Para planear se sustituyen por uno de 7.500 N, desplazado después para terminar su huella | Mantener A/B/C en el traslado. Sin empuje hacia A existe separación del modelo. Los apoyos no ocupan junta ni taladros; los aprietes sí ocupan junta y no pueden atravesarse con la fresa |

Cada huella Ø12 debe estar contenida en su cara y su zapata exterior de 20 mm
quedar libre. Usar la normal exterior de cara, no la normal matemática del
plano sin comprobarla. El equilibrio rígido de seis reacciones supone precargas
aplicadas; no mide anclaje, elasticidad ni repetibilidad. Presión media no
prueba deformación global y Hertz no cualifica el contacto rugoso real.
El límite de compresión de 80 MPa es elección de estudio, no Rp0,2 de la tapa
ni propiedad T5 medida. Los valores informativos de probetas EN 1706 no se
convierten en presión admisible. El
amarre de tapa (`data/fabricacion/amarres-tapa-culata-2026-11-07.json`)
contiene coordenadas y equilibrio sin corte, peso ni fricción; la
[ruta de tapa](rutas-fabricacion.md#tapa-de-culata) concreta el orden y los traslados.

El [ciclo repetitivo preliminar de tapa](rutas-fabricacion.md#ciclo-repetitivo-preliminar-de-la-tapa)
revisa JA2 a (160;−55) mm en el plano de junta para ampliar el paso del
cabezal, manteniendo los apoyos y la precarga de 2.500 N. La huella y las
reacciones recalculadas se conservan en `/revision_JA2` de
`data/fabricacion/resultados/balance-tapa.json`. Es una variante del
antecedente del 07-11; no acredita rigidez ni sujeción bajo fuerza de corte.

La comprobación geométrica de la herramienta de planeado CoroMill® 245
(`data/cad/herramientas/tapa-planeado.stp`) en Fusion con giro de 180° alrededor de X
sitúa el vértice axial más adelantado de corte de las plaquitas H10 (cota nativa
z = −65,6549715523898 mm) en el plano de corte de junta z = 82,141 mm.
Con esa orientación, el frente del cuerpo metálico de la fresa (cota nativa
z = −63,57109373048873 mm) queda en z = 80,057 mm, es decir, 0,584 mm por fuera
de la cara en bruto de la preforma (z = 80,641179 mm, hacia el husillo), garantizando
que el cuerpo no penetra en el material y que la pasada axial de 1,5 mm se realiza
exclusivamente por el filo de corte de las plaquitas (el CRP nativo z = −63,005061 mm
queda en z = 79,491 mm).
En el plano radial, la criba discreta a R90 mm alrededor de la zapata JI1 (radio 6 mm)
arrojó colisión en sus 12 orientaciones (volumen máximo 0,0723 cm³), ya que las puntas
de plaquita alcanzan un radio real de 86,444 mm (86,444 + 6 = 92,444 mm > 90 mm).
El recorrido revisado a R100 mm proporciona una holgura libre calculada de
100 − 86,444 − 6 = 7,556 mm, superando el margen de seguridad de 4 mm adoptado.
El barrido continuo del conjunto y el cuerpo del portafresa se reservan a CAM y taller.

Para el mandrinado, el modelo STEP disponible (`tapa-mandrinado.stp`) conserva la barra
CXS-06-06 030TC05 en su configuración nominal a aprox. Ø6 mm; no se han reconstruido en CAD
los sólidos reglado a Ø8 mm ni la segunda barra CXS-06-08 030TC05 reglada a Ø9,6 y Ø10 mm.
La caja del cabezal mide 32 mm de diámetro exterior (radio 16 mm, envolvente supuesta Ø40 mm);
frente a la distancia mínima de 29,072 mm entre los siete ejes de taladro y las zapatas JA1,
JA2 y JA3 (radio 6 mm), la holgura radial libre es 29,072 − 16 − 6 = 7,072 mm
(o 3,072 mm respecto a la envolvente supuesta Ø40 mm), manteniéndose como comprobación de
estudio pendiente de contrastar con los montajes físicos reales.
Durante el traslado del apriete central de JI1 a JI2, los contactos primarios A1, A2, A3
y los topes B y C se conservan permanentemente apoyados bajo el modelo de precarga unilateral
(reacción mínima en A1 de 1.125 N en ambas posiciones JI y presiones de 66,31 MPa bajo el
apriete de 7.500 N y 43,10 MPa en A2, inferiores al límite de compresión de 80 MPa).
Se declara expresamente que este equilibrio no incluye fuerzas dinámicas de corte, peso ni
rozamiento, por lo que la estabilidad bajo arranque de viruta deberá verificarse en taller.

## Comunicaciones y acceso de herramientas

El desarrollo anterior adoptó **P-CIG-5-C, revisión 1 de estudio**, en
[ciguenal-estudio.f3d](../data/cad/estudio/ciguenal-estudio.f3d). Conserva
las parejas y puntos de boca de P-CIG-5-B, pero cambia tres nudos para
evitar salidas incidentales de la envolvente tolerada. No sobrescribe la
copia anterior. Los nuevos ejes cambian la huella de boca. Esta revisión ya
no es el objetivo de fabricación: el original conserva las galerías curvas.
Lo que sigue documenta la revisión anterior y no valida su interacción con
el cojinete ni su aplicación al original.

| Red | Nudo XYZ, mm | Pareja original |
| --- | --- | --- |
| 1 | (−134; 0; 16) | F095–F103 |
| 2 | (−248; 0; −16) | F111–F125 |
| 3 | (−372; 0; −20) | F139–F147 |
| 4 | (−476; 0; 16) | F155–F163 |

El final cilíndrico queda 5 mm después del nudo en cada eje; se programa
en coordenadas absolutas, no como carrera desde la superficie que aún
tiene reserva. Se modela la punta nominal de 140°, de 0,910 mm de longitud
para Ø5. La envolvente modelada usa radio 2,525 mm más el error lateral
guardado y 0,10 mm de recentrado, y alarga el extremo ciego 0,30 mm.
Ese alargue es del modelo de la envolvente. La tolerancia de profundidad
del cálculo de aceptación sigue siendo ±0,20 mm, y la reserva de
rectificado es otra partida.

Las envolventes solo encuentran la boca prevista y mantienen las redes separadas.
Se descartaron nudos de las redes 1, 2 y 4 que cruzaban una cara vecina; la
red 3 conserva el suyo. La conexión positiva incluye el recentrado en el
cálculo (`data/definicion-piezas/resultados/estudio-fabricacion-calculos.json`);
la esfera de una traza anterior que no lo descontaba no es el criterio vigente.
Distancia a exterior no equivale a pared resistente, caudal o fatiga.

Para el criterio de ligamento se informa ausencia de salidas adicionales bajo
esa envolvente; la distancia mínima a exterior y su incertidumbre permanecen
sin determinar. Las lecturas `distancias_caras` de
`data/fabricacion/envolvente-conductos-extremos-2026-10-28.json` no son un
ligamento válido, como advierte su propio registro. No se adopta un espesor
resistente ni se evalúa servicio. Este límite impide declarar completa esa
comprobación geométrica, sin invalidar por sí solo el proceso. La
[ruta](rutas-fabricacion.md#desarrollo-preliminar-de-desbarbado-y-cig-03-a-cig-06)
conserva además la retención antes de inducción por cobertura de inspección
de rebabas no demostrada; una comunicación abierta no la resuelve.
La [revisión de proximidad](verificacion-virtual-ciguenal.md#candidatos-en-el-trayecto-bocacruce)
identifica puntos candidatos junto a los acuerdos y cuestiona la lectura
antigua de distancia nudo–cara: los puntos devueltos en los planos subyacentes
no superan la comprobación de pertenencia a las caras finitas. No se establece
por esa lectura qué red tiene la menor distancia a exterior.

El [método de distancia e incertidumbre](verificacion-virtual-ciguenal.md#distancia-de-los-conductos-a-exterior)
distingue el contacto global en las bocas previstas de los mínimos en dominios
interiores declarados. Define la entrega necesaria sin asignar todavía una
distancia positiva, una incertidumbre o un espesor resistente.
El [contraste de cuatro pares](verificacion-virtual-ciguenal.md#contraste-nominal-de-los-cuatro-pares)
conserva sus puntos y comprueba intersecciones de los segmentos en Fusion;
refuerza la evidencia local sin cerrar el mínimo positivo ni U.

Los portaherramientas de estudio son cilindros Ø16 de 60 mm. La estación
es la primera posición comprobada en la que ese cilindro no corta el sólido. El cuello Ø5,05 se admite en el labio de la
entrada oblicua y tiene que quedar libre desde ahí hasta la estación. Se
comprueba el cuerpo saneado, la preforma y Cigüeñal entrega v3. La
distancia adoptada es la mayor de las tres.

| Boca | Estación adoptada, mm | Sólido que la fija |
| --- | --- | --- |
| F095 | 12,38 | preforma |
| F103 | 11,86 | preforma |
| F111 | 46,60 | los tres, con el mismo valor |
| F125 | 11,86 | preforma |
| F139 | 32,03 | los tres, con el mismo valor |
| F147 | 10,41 | preforma |
| F155 | 46,60 | los tres, con el mismo valor |
| F163 | 11,86 | preforma |

Estas estaciones sustituyen el cribado anterior limitado a la entrega.
En culata se comprueban desde la cámara el paso del vástago no cortante
Ø5,8 hasta la guía, el portaherramientas Ø20 y el acceso de la caja, sin
choque con los seis apoyos ni con los contrapuntos del último montaje.
Se usan las dos orientaciones de 8°. Ese acceso se calculó sobre CUL-E-01;
la revisión de radios siguiente tiene su comprobación propia. El montaje
externo tendrá que comprobar el inserto real.

### Antecedentes geométricos

PF-CUL-01 y PF-CIG-01 fueron definiciones por zonas, no los sólidos de entrada
vigentes. Los códigos de zona y parámetros sin valor (`null`, no cero) están
en preformas.json (`data/definicion-piezas/resultados/preformas.json`), derivado por
[derivar_preformas_fabricabilidad.py](../scripts/derivar_preformas_fabricabilidad.py).
CUL-E-01 añadió alojamientos y cajas; CUL-E-02 incorpora sus radios y llano.
Las caras Fxxx solo valen para la revisión medida.

| Antecedente | Resultado y razón para no adoptarlo | Evidencia |
| --- | --- | --- |
| P-CIG-5-A, un cilindro recto por pareja | Los cuatro candidatos cruzan caras incidentales. No mantienen solo las dos bocas previstas | Cribado histórico (`data/definicion-piezas/resultados/fabricabilidad-fusion.json`) |
| P-CIG-5-B inicial, tres tramos sobre ejes originales | El sondeo discreto no acredita acceso, cierre ni contención. En B-1 hay salidas ajenas; B-2 alcanza otra galería; B-4 incluye un acuerdo; B-3 no acredita el disco completo | Accesos (`data/definicion-piezas/resultados/accesos-ciguenal-fusion.json`) |
| P-CIG-5-B, revisión geométrica 2 | Dos taladros por red sustituyen el tramo intermedio y eliminan el acceso auxiliar, pero no incorporan la envolvente tolerada posterior | Revisión de diseño (`data/definicion-piezas/resultados/revision-ciguenal-diseno.json`) |

Los rayos históricos se consultaron sobre el original con galerías curvas.
La API solo devuelve el primer impacto por cara: no acredita contención
continua ni acceso exterior. Otras redes se trataron como caras incidentales.

#### Revisión geométrica 2 del cigüeñal

P-CIG-5-B rellenó galerías antes de comprobar cuatro redes de dos taladros
ciegos. Los booleanos contrastaron boca, solape e independencia; las particiones
de caras no multiplican taladros. Su aproximación cilíndrica no incluía máquina
ni portaherramientas elegido. P-CIG-5-C incorpora después envolventes de error.
Hidráulica, fatiga, espesor resistente y limpieza física no quedan validados.
Los antecedentes de fabricabilidad (`data/definicion-piezas/resultados/fabricabilidad-fusion.json`)
y las fuentes [FEUER y J-STAGE](../data/fabricacion/fuentes/preformas-fabricabilidad/)
conservan métodos, localizadores y límites, sin transferir resultados de probetas.

## Radios y llano de las cajas de culata

Se define **CUL-E-02, revisión 1 de estudio**, en
[culata-radios-estudio.f3d](../data/cad/estudio/culata-radios-estudio.f3d) y
[STEP](../data/cad/estudio/culata-radios-estudio.step). Conserva los ocho
ejes, cajas Ø31/35 y planos de fondo de CUL-E-01. Añade R0,08 mm en la
unión pared exterior–fondo y R0,02 mm en la transición interior hacia la
cámara Ø30/34. La traza identifica las caras y tokens de ambas transiciones.

Fusion comprueba cada una de las ocho cajas, sin extrapolar entre cámaras:

| Familia | Cajas comprobadas | Radios límite del plano, mm | Llano nominal continuo, mm | Área del llano, mm² |
| --- | --- | --- | --- | --- |
| Escape Ø31 | 4 | 15,020–15,420 | 0,400 | 38,252 |
| Admisión Ø35 | 4 | 17,020–17,420 | 0,400 | 43,279 |

Cada fondo tiene dos círculos completos, dos lazos y el área anular
correspondiente; sus vecinos son toros con radios menores 0,02 y 0,08 mm.
En las ocho cajas se comprueba además la coaxialidad de los círculos del
fondo, los toros y las paredes cilíndricas contiguas. Cada transición se
verifica hacia el fondo y hacia su pared mediante geometría analítica y
comparación de normales en 16 puntos de cada círculo completo. La traza
identifica las caras y tokens de esas paredes. El llano nominal ocupa
r=15,020–15,420 mm en escape y r=17,020–17,420 mm en admisión; esos
intervalos describen el plano disponible del cuerpo. La compatibilidad del
borde y la zona de contacto del inserto conjugado sigue sin verificarse y
no se demuestra su retención.

La longitud axial de la cara cilíndrica, leída en el mismo cuerpo el
2026-10-27, está en
longitudes-cule02.json (`data/definicion-piezas/resultados/longitudes-cule02.json`).
Los cuatro ejes de cada familia coinciden por debajo de 0,001 mm. Redondeadas
a esa cifra:

| Familia | Longitud del alojamiento Ø6, mm | Longitud de la pared cilíndrica de la caja, mm |
| --- | --- | --- |
| Escape | 11,424 | 5,641 |
| Admisión | 11,847 | 1,048 |

Son medidas del sólido. No son longitud útil de inserción, profundidad de
inserto ni espesor mínimo. Los índices de cara valen solo para esta revisión.

El cuerpo conserva un único sólido de 817 caras. Las reimportaciones F3D
y STEP dan diferencia bidireccional vacía y PF-CUL-02 contiene el nuevo
nominal. No se alteran los archivos de entrega de CUL-E-01 ni sus huellas.

Se repite el acceso en los ocho ejes: vástago Ø5,8 y portaherramientas Ø20
libres, envolvente ideal de cortador de caja con esquina R0,08 libre y sin
choque con los diez localizadores/contrapuntos del montaje de guías/cajas.
Cada disco Ø12 de ese montaje se vuelve a comprobar sobre el nuevo cuerpo.
La separación de 0,001 mm usada en el booleano es numérica; no se declara
holgura de proceso, herramienta comercial elegida ni programa CAM completo.

Los radios son decisiones geométricas del estudio: AERA fundamenta el
fondo plano y la pared recta, pero no prescribe estos valores. El nominal
de 0,400 mm supera en 0,050 mm el criterio vigente de llano ≥0,350 mm.
Se eligen máximos R exterior 0,100 e interior 0,050 mm; esa cuenta presupone
el anillo de 0,500 mm y no sustituye medir el llano efectivo con sus
errores de forma, diámetro y desbarbado. Para recepción de la interfaz se
asigna U de estudio ≤0,010 mm al ancho: exigir `ancho medido − U ≥0,350 mm`
en toda la circunferencia. Los radios se comprueban por perfil con la
misma regla de banda de guarda aplicada a sus máximos. La capacidad real
de mecanizado y de esa medición aún no está demostrada.
El nominal exterior de 0,080 mm reserva 0,020 mm frente a su máximo de
0,100 mm, en lugar de situar el nominal en el límite de aceptación. Los
parámetros de radios (`data/fabricacion/radios-culata.json`) guardan estos
valores y las cuotas U de radio y ancho.

Faltan el radio/chaflán del inserto conjugado, su zona de contacto, ajuste,
material y condiciones de montaje. Por ello el llano del cuerpo queda
definido, pero no se acredita que el inserto apoye sobre él ni su retención.
No se convierte el nominal CAD en una medida de pieza física.

La verificación de revisiones (`data/definicion-piezas/resultados/revision-entrega-fusion.json`)
registra la correspondencia comprobada el 2026-10-27 entre los originales
Culata v3 y Ciguenal v1 y las copias de entrega. Esa correspondencia de
cuerpos no acredita el ensamblaje completo ni la revisión actual de la nube.

## Objetivos de aceptación y controles

Los límites completos y las cuotas de incertidumbre U están en los datos.
Se mide a referencia de 20 °C y se aplica banda de guarda: un intervalo
`[L; H]` acepta `L + U ≤ medida ≤ H − U`; un máximo acepta
`medida + U ≤ límite`. Sin medida física y U verificada no hay veredicto
de pieza conforme. La geometría CAD nominal no sustituye la metrología.

| Zona | Objetivo elegido | Control y parada |
| --- | --- | --- |
| Culata, inferior | Planitud global 0,05 mm y 0,02/100 mm; Ra ≤0,8 µm | Medición de plano y textura antes de reutilizarlo como referencia |
| Cierres y laterales | Cierres: planitud 0,03 y perfil respecto de A 0,05 mm; laterales: planitud 0,05, error de posición ±0,10 mm y Ra ≤1,6 µm | Comprobar relación entre referencias antes de invertir o terminar el lateral opuesto; aplicar la cuota de incertidumbre del criterio de laterales |
| Distribución | Perfil total 0,03 mm de las catorce caras parciales | Medir cada superficie respecto del sistema; no aceptar un alojamiento completo sin cierres |
| Guías y cajas | Ø6,000–6,010; Ø31,000–31,020; Ø35,000–35,020 mm; coaxialidad diametral 0,030; fondo ±0,03 mm; Ra ≤0,8 µm | Medición dimensional, eje y fondo anular antes de desbarbado y lavado |
| Apoyos y muñequillas | Ø63,990–64,000 y Ø59,990–60,000; redondez 0,003; cilindricidad 0,005 mm; excentricidad 44±0,02; fase ±0,05°; Ra ≤0,20 µm | Comprobar referencias antes de transferir; después de inducción y rectificado, repetir las relaciones que el tratamiento pueda alterar |
| Taladros | Ø4,95–5,05 mm, errores de entrada/dirección/profundidad anteriores y comunicación de cada pareja | Medir desde referencias terminadas y comprobar cada red; desbarbar intersecciones después del segundo taladro; retener si no puede verificarse el interior |
| Inducción y rectificado | 54–58 HRC; d450 final ≥2,0 mm | d450 se define para este estudio hasta el cruce de 450 HV del perfil; no se deduce de HRC. En UNE-EN ISO 18203:2022 ese cruce es una profundidad de endurecimiento superficial hasta un límite especificado. EN ISO 18203:2026, leída el 2026-11-04, recomienda 475 HV si la dureza superficial mínima es 54 HRC y reserva 450 HV para 53 HRC; la tabla no convierte durezas. No se adopta 475 HV. La adopción nacional de 2026 sigue como PNE. Verificar capa e integridad tras rectificar, con procedimientos de ensayo cualificados |
| Tapa, junta y taladros | Junta: planitud global 0,05 mm, posición nominal N·x = 82,141 mm (±0,10 mm), Ra ≤ 1,6 µm; taladros: Ø10,00–10,15 mm (H11), posición Ø0,20 mm respecto a A|B|C, Ra ≤ 3,2 µm; aristas [−0,2; 0,0] mm (ISO 13715); residuo ≤ 3,0 mg/tapa (ISO 16232), metálicas < 100 µm, no metálicas < 200 µm | Calibres pasa/no pasa Ø10 en puesto, mármol y comparadores para planitud, rugosímetro en junta, inspección visual 100 % de aristas y limpieza visible; auditoría metrológica CMM (cada 20 piezas) y gravimétrica (cada 300 piezas) |
| Limpieza final | Residuo extraíble ≤5 mg/culata, ≤3 mg/tapa y ≤1 mg/cigüeñal; ninguna partícula metálica ≥100 µm ni otra ≥200 µm | Extracción y medida, blanco ≤10 %, recuperación ≥90 % y decaimiento ≤10 %, elegidos como criterios de estudio. Secado y películas requieren comprobación separada |
| Equilibrado | Rotor rígido desnudo, sin accesorios ni masas bob, G = 2,5 mm/s a 6.000 min⁻¹ como hipótesis | Medir desequilibrio residual en ambos planos; corregir solo dentro de las zonas autorizadas y volver a medir antes del lavado |

El Ra ≤0,8 µm queda en el plano inferior de culata y en guías y cajas. Para los dos laterales de gases se aplica Ra ≤1,6 µm con cuota U ≤0,2 µm: el usuario confirmó el criterio ya registrado al resolver la discrepancia entre este texto y los datos. En la tapa de culata, el plano de junta mecanizado con fresa R245 recibe Ra ≤1,6 µm (U ≤0,2 µm) para garantizar el cierre estanco con la junta elastomérica, y los siete taladros mandrinados con CoroBore 824 XS reciben Ra ≤3,2 µm (U ≤0,3 µm). Son hipótesis funcionales de estudio para definir acabado e inspección en puesto; se contrastarán físicamente si se dispone de especificación OEM. Los criterios y reglas de aceptación (`data/fabricacion/estudio-fabricacion.json`) aplican banda de guarda a todos los límites: en el plano de junta se exige `medida + U ≤ 0,05 mm` en planitud y `medida + U ≤ 1,6 µm` en Ra; en los taladros, `10,00 + U ≤ diámetro ≤ 10,15 − U` mm con U ≤ 0,005 mm y posición `medida + U ≤ 0,20 mm` con U ≤ 0,02 mm. Las aristas de las 14 bocas y el contorno de junta se desbarban en intervalo [−0,20; 0,0] mm conforme a UNE-EN ISO 13715:2019, asegurando bordes sin filo cortante ni desprendimiento de virutas hacia el tren de válvulas. Para la limpieza acuosa se adopta una masa residual extraíble ≤3,0 mg/tapa (conforme a ISO 16232), intermedia entre culata (5 mg) y cigüeñal (1 mg). El Ra ≤0,20 µm queda en apoyos y muñequillas del cigüeñal. Cierres, distribución, extremos y taladros de culata no reciben un Ra de familia: la tabla no se lo asigna, y copiar el de otra zona lo convertiría en objetivo.

La reserva de rectificado es 0,30±0,05 mm radial y el recentrado máximo
0,10 mm: retirada local extrema de 0,15–0,45 mm. Una capa previa hipotética
d450 = 2,60–3,50 mm deja un presupuesto residual de 2,15–3,35 mm.
La resta es geométrica; la receta de inducción y la integridad se cualifican
con ensayos, que no se presentan como realizados.

Con la masa nominal de P-CIG-5-C, `Utotal = m·G/ω` resulta 110,24 g·mm.
El reparto por distancia del centro de masa a los planos x = −556,25 y
−153,75 mm da 58,98 y 51,26 g·mm. Con U de medida asignada del 10 %,
los límites de aceptación de la lectura son 53,08 y 46,13 g·mm; no son resultados medidos. Esta asignación de tolerancias
no simula el desequilibrio inicial ni demuestra comportamiento rígido.

Para el CAD nominal se adopta la corrección de estudio de
equilibrado-estudio.json (`data/fabricacion/equilibrado-estudio.json`):
un fresado radial de fondo plano Ø7,4 × 4 mm en el primer plano y tres en el
segundo, con ángulos y centros registrados en ese archivo. El límite previo
de dos era una elección de cribado, no una regla universal. Los cuatro
fresados conservan un sólido, un margen elegido de 4 mm a las otras caras,
entre bolsillos y a las envolventes de aceite, y 4 mm de material continuo
bajo cada fondo. El STEP corregido es una copia de estudio; el CAD de entrega
se mantiene. La elección no demuestra fatiga ni el equilibrado físico.
Para una pieza física se mide el vector, se comprueba la geometría concreta
de cualquier variación y se vuelve a medir después de corregir.

## Suministro nominal y recepción

SUM-PF-01 es una especificación de estudio: no hay suministro cualificado,
certificados ni ensayos del proyecto. Los
datos de suministro (`data/fabricacion/suministro-preformas.json`) conservan
la especificación completa y sus muestras; la
derivación de recepción (`data/definicion-piezas/resultados/suministro-preformas.json`)
relaciona zonas y reservas. La correspondencia EN y propiedades T5 se acuerdan
con el proveedor, sin atribuir mínimos T6 a T5. No se adopta un catálogo de defectos.

## Definición lateral adoptada para la culata

Se adopta PF-CUL-J, [preforma-culata-juntas.step](../data/cad/estudio/preforma-culata-juntas.step),
para CUL-01.3. Contiene íntegramente CUL-E-02 y conserva las demás reservas.
La definición de interfaces (`data/fabricacion/interfaces-laterales-culata.json`)
limita los 2 mm normales de reserva al pad X=−535,919…−103,919,
Z=7…53,5 mm y al disco Ø16 en X=−550, Z=30 de cada lado para el apoyo B.
El resto de F004/F251 y los rebajes R6 conservan el nominal colado.
Se mantiene la variación normal ±0,40 mm: 1,6 mm mínimos y 2,4 mm máximos
presupuestados, frente a 2,0 mm en el sólido nominal. En recepción se exige
reserva sobre toda la huella de junta y los discos B, no solo en el centro.
El margen de proceso se comprueba respecto del contorno de la junta; no
se admite que un desplazamiento de la reserva invada esa huella.

Fusion comprueba contención, reimportación y acceso. La variante de reserva
sobre las caras completas queda como antecedente de los ensayos anteriores.
Las propiedades, el material T5 y los controles de recepción siguientes se
conservan como especificación nominal. Coquilla, machos, suministro y
cualificación física pertenecen a la implantación industrial, fuera del TFG.

## Reserva local de la transición del quinto apoyo

Como desarrollo autorizado del estudio se genera un
[derivado separado](../data/cad/estudio/estados-ciguenal-propuesta-A/preforma-reserva-local-cono.step)
con reserva local para terminar por torneado el cono X=[−78;−76], R32→R30.
Los originales PF-CIG-02 y el objetivo final permanecen intactos. El
JSON geométrico (`data/fabricacion/geometria-montaje-excentrico-fusion.json`),
`transicion_quinto_apoyo/reserva_local_autorizada`, contiene la comprobación.
La unión prolonga R34,5 hasta X=−78,5 y coloca un cono de 45° hasta
X=−75, R31. Ese milímetro axial de labio cubre la normal en el extremo
del cono final; debe retirarse al tornear la cara contigua.

Los 2 mm radiales equivalen a 1,414 mm normales en el cono. Se presupuestan
conservadoramente 0,60 radial de suministro, 0,40 de descentrado y 0,60
axial, tomados de las cuotas vigentes: quedan 0,283 mm normales mínimos
a recepción. Con U≤0,05, exigir medida normal ≥0,333 mm, incluidos extremos.
Ese valor es una hipótesis de recepción local, no demuestra por sí mismo
saneado ni es reserva de rectificado o capacidad del forjador. La tabla de
[variaciones](#geometría-y-variaciones) da 1,50 mm para apoyos y muñequillas,
sin especificar cómo aplicar esa reserva al cono ni si se mide radialmente o
en su normal. Ese valor no se equipara directamente a 0,283 mm normales; la
relación entre ambos criterios y el margen de saneado del cono siguen sin
resolver. El término axial de 0,60 mm es una hipótesis adicional de esta
transición, no una cuota axial explícita de la fila de apoyos. El umbral de
0,333 mm no sustituye esa resolución. Comprobar además continuidad, piel y defectos tras
retirar material. Los cinco estados preparados de propuesta A incorporan
esta reserva en [reserva-local](../data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local/).
Cada uno conserva el objetivo y supera las 21 normales antes y después de
reimportar STEP. Esto no cualifica suministro o acabado.

La criba local en Fusion
(`geometria-montaje-excentrico-fusion.json#/acceso_local_CIG02E`; script de captura retirado) comprueba
el cuerpo comercial del mango SDJCR 2020K 07. Ponerlo directamente sobre el
cono final contra H4 sin desbastar da 0,968–1,059 mm³ de interferencia.
Al construir estados intermedios con desplazamientos radiales +1,4, +0,7
y 0 mm, las 21 poses por pasada dan intersección nula con el estado anterior.
La interferencia de la pose final no demuestra inviabilidad del proceso.
La criba inicial no incluye plaquita R0,8 montada, cilindro, labio, amarre ni barrido
continuo; tampoco convierte esas tres pasadas ideales en tiempo de ruta.

Al extender la misma criba del mango de X=−78 a −75 mm, con 31 poses por
pasada, el volumen común máximo con cada estado previo ideal sigue siendo nulo.
En las mismas posiciones la plaquita de la pose ensayada a 87° tampoco invade
el objetivo; los volúmenes ideales retirados no lo intersecan. Esta extensión
incluye el intervalo axial del labio, pero no demuestra que el filo lo retire
ni comprueba entradas, barrido continuo o amarre; no asigna tiempo adicional.

Una lectura adicional en Fusion identifica la cara del objetivo en X=−76 mm,
entre el cono R30 y el cilindro R16. En H4 la cara exterior está en X=−75 mm
y el cilindro de extremo tiene R17. La intersección de H4 con la franja
X=[−76,−75] mm y 17<R<50 mm contiene 2.209,587 mm³ en un sólido;
la comprobación en Fusion (script de captura retirado)
identificó esa región y el STEP por su huella. Es una región geométrica,
no una retirada conseguida. La prolongación ideal del cono hasta X=−75
no mecaniza por sí misma la cara X=−76. Además, la protección del objetivo
final no basta: deben conservarse los apoyos premecanizados Ø64,6 mm y las
reservas necesarias para rectificado y amarre durante la transferencia.

En CoroPlus Tool Library se ha seleccionado SDJCR 2020K 07 con
DCMT 07 02 08-PM 4335 entre las plaquitas ofrecidas para el asiento. El
conjunto guardado `TFG CIG-02E SDJCR DCMT R08`, comprobado en Tool Library,
reúne ese mango y esa plaquita montada; confirma la composición del conjunto,
sin validar su trayectoria ni el corte. El
[STEP detallado montado](../data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local/SDJCR-DCMT08-conjunto-detallado.stp)
confirma la orientación de 87° de esa plaquita respecto al mango nativo.
Aplicando las transformaciones del conjunto, Fusion obtiene 0,163 mm³ de
intersección nominal entre sus sólidos. Ese solape CAD no demuestra una
incompatibilidad comercial ni acredita holgura de corte. La arista circular
de punta identificada en el conjunto tiene radio 0,79375 mm y extremos angulares
−58° y 177° en el plano XZ del modelo; su longitud corresponde a un arco de
125°. Incluye las direcciones normales a la cara y al cono de 45°, pero esa
observación no comprueba por sí sola la generación de la pieza.

Una criba de la cara en Fusion (script de captura retirado), con ese
conjunto y cuatro capas ideales X=−75,25, −75,50, −75,75 y −76 mm, no
encuentra intersección del mango con el estado anterior ni de la plaquita
con el objetivo en doce radios y doce ángulos por capa. Dos anillos de
estudio, X=[−135,−120] y [−625,−610] mm, radios 32,3–40 mm, tampoco
intersecan H4 ni la herramienta en esas poses. Son envolventes conceptuales,
no platos ni una comprobación de par o de transferencia. Los estados previos
se restan idealmente: no se ha demostrado que el filo los genere. La criba
no cubre las posiciones intermedias, los enlaces ni todas las reservas.

Una envolvente ideal de la nariz en Fusion (script de captura retirado)
ensaya discos completos R0,79375 girados, no el filo activo. Con centro desde
R34,4 hasta R17,8 mm quedan 15,756 mm³ de la franja a paso radial 0,05 mm;
con centro hasta R17 quedan 0,303 mm³, frente a 4,860 y 1,213 mm³ con pasos
0,2 y 0,1 mm. En este modelo, la posición de centro R17 interseca el cilindro
R17 de H4 en 68,696 mm³; por tanto no conserva íntegra esa zona. El residuo
discreto y esa intersección no prueban por sí solos el resultado del filo real
ni prohíben una secuencia que mecanice antes parte del cilindro tras transferir
el amarre. Siguen pendientes el barrido del filo, enlaces, amarre y transferencia
antes de adoptar la trayectoria o sustituir el recorrido equivalente de CIG-02E.

La intersección del toro con el cilindro ideal R17 y su intersección adicional
con H4 son ambas 68,696 mm³ en esa posición; el cálculo distingue ambas
envolventes. Según la [guía de torneado exterior de Sandvik](https://www.sandvik.coromant.com/en-us/knowledge/general-turning/external-turning),
en perfilado debe comprobarse un ángulo libre mínimo de 2° entre pieza y
plaquita; recomienda un ángulo de posición de al menos 7° por acabado y vida
de herramienta. Esta orientación general no demuestra la holgura de la
trayectoria ensayada.

En la unión cara–cuello, Fusion identifica la cara X=−76 mm y el cilindro
R16 del objetivo con arista viva. La criba de esquina en Fusion (script de captura retirado)
comprueba que el punto (X,R)=(−75,9;16,1) mm pertenece a H4 y queda fuera del
objetivo. Para el disco ideal R0,79375 tangente simultáneamente a ambas
superficies, la distancia de ese punto al centro es 0,981 mm, mayor que el
radio: esa pose ideal no lo retira. Es una comprobación de una pose, no una
prueba de que ninguna trayectoria o herramienta pueda mecanizar la esquina;
tampoco autoriza a añadir un radio o una ranura al diseño.
La cresta entre esa envolvente ideal y la esquina viva tiene 13,743 mm³;
Fusion confirma que ese volumen está en H4. Su desviación por coordenada en
la bisectriz es 0,232 mm; la distancia sobre ella es 0,329 mm, según el
[contraste analítico posterior](verificacion-virtual-ciguenal.md#propuesta-parcial-p1-contacto-de-nariz-y-transferencia-sin-perder-arrastre).
No son una predicción del barrido real ni un criterio de aceptación.

En la consulta integrada de [ToolGuide](https://www.sandvik.coromant.com/es-es/tools/coroplus-toolguide) del conjunto SDJCR 2020K 07 y DCMT
07 02 08-PM 4335, con 42CrMo4 P2.5.Z.HT de referencia a 311 HB y tarea
«cylindrical surface with shoulder», el campo de radio máximo de esquina
rechaza cero e indica un mínimo de 0,794 mm. La consulta usa la máquina y
condiciones predeterminadas de la herramienta y no demuestra por sí sola
la imposibilidad de otra operación ni autoriza a modificar el objetivo.

El ensayo secuencial local en Fusion (script de captura retirado)
evita el error de combinación encontrado al restar poses sobre el H4 completo:
separa la zona X=[−76,−75] mm y R>16 mm y actualiza esa copia tras cada
estación. Con cuatro capas, paso radial 0,2 mm y giro muestreado cada 30°,
refinado a 15° en los radios de centro 34,4, 32, 28, 24, 20 y 17 mm,
el mango no interseca el material previo en las poses comprobadas; tampoco
intersecan el objetivo la plaquita ni la herramienta el anillo de apoyo
X=[−135,−120] mm. En la franja R>17 mm quedan 4,860 mm³; en el volumen local
R>16 mm quedan 39,729 mm³, de los cuales 34,869 mm³ corresponden a la corona
16<R≤17 del cilindro de extremo aún sin terminar. No se atribuye esa corona
al residuo entre estaciones del labio. El cálculo resta en cada estación el toro completo
de la nariz R0,79375, incluidas zonas que no son filo; el paso discreto deja
además material entre estaciones. Es un ensayo ideal y discreto, no una medida
de viruta ni una trayectoria validada; no cubre entrada, enlaces, salida o
transferencia. El volumen máximo común entre plaquita y estado previo, en los
cuatro ángulos 0°, 90°, 180° y 270°, es 1,628 mm³ en la primera capa y
0,733 mm³ en la última; incluye tanto corte posible como superficies no
cortantes y no permite separar ambos efectos. En esas posiciones de refrentado
la cota X mínima de la plaquita deja al menos 4,5 mm hasta las caras cilíndricas
R32,3 del H4, cuyo extremo más próximo está en X=−80,5 mm. Esa separación no
comprueba el perfilado del cono ni todas las reservas o enlaces. El anillo de
esta prueba es únicamente el cercano a la transición.

La criba de enlaces en Fusion (script de captura retirado) examina, para
las mismas cuatro capas, aproximaciones desde R36, retiradas axiales de 1 mm
y retornos radiales a R36, deteniendo el centro de nariz en R17,79375 para
conservar el cilindro ideal R17. Emplea 83 posiciones y doce ángulos por
posición; paso axial 0,25 mm y diez radios en cada retorno. El estado previo
se construye restando toros ideales a paso radial 0,2 mm. En las posiciones
resueltas no aparece volumen común del mango con material, ni de la plaquita
con el objetivo, ni de la herramienta con los dos anillos conceptuales. El
mayor volumen común plaquita–material resuelto es 1,81·10⁻⁷ mm³; una
intersección en la última retirada y ángulo 0° fue indeterminada por fallo
geométrico de Fusion. No se equipara ese fallo a ausencia de contacto ni el
volumen pequeño a corte. La criba no valida el corte, los tramos entre muestras,
la entrada inicial al corredor, el cono, la sincronización ni un amarre real.

El STEP del portaherramientas SDJCR 2020 incluye un sólido `CUT`, pero sus
caras de punta tienen radio CAD 0,396875 mm; la DCMT 070208 independiente
tiene 0,79375 mm (comparación registrada en Fusion; script de captura retirado).
Por tanto, el `CUT` suministrado en ese conjunto no representa la punta R0,8.
El [contraste posterior P1](verificacion-virtual-ciguenal.md#propuesta-parcial-p1-contacto-de-nariz-y-transferencia-sin-perder-arrastre)
reimporta el conjunto detallado y el H4 actual, identifica el arco candidato y
concreta contacto nominal y separación axial continua local. Conserva pendientes
filo efectivo, material previo, rincón vivo, amarre, arrastre y aceptación axial;
no traslada los ceros de la criba histórica a la revisión actual ni cambia CAD.
La coincidencia del agujero nominal no prueba por sí sola el montaje; la
comprobación posterior usa el conjunto detallado de Tool Library indicado arriba.

Una criba adicional del asiento en Fusion (script de captura retirado)
alinea los ejes de los agujeros Ø2,8 mm y la cara superior de la plaquita
independiente con la del `CUT`. Para orientaciones de 86° a 88° en pasos de
0,1°, el máximo volumen común con `CUT` se obtiene a 87°: 84,672 mm³;
esa pose interseca el cuerpo `NOCUT` en 0,163 mm³. La criba compara sólidos
CAD nominales y una familia concreta de poses, no tolerancias ni todas las
posiciones posibles. La interferencia de esa pose no demuestra que el montaje
comercial sea imposible ni justifica rediseñar el asiento. La ficha de
[Sandvik para SDJCR 2020K 07](https://www.sandvik.coromant.com/en-gb/product-details?c=SDJCR2020K07)
identifica DCMT 070204 como plaquita de referencia; un
[portaherramientas comercial SDJCR 2020K07](https://dcut.ee/en/product/sdjcr-2020k07/)
declara la familia DCMT 0702 con radios 04 y 08. Esos datos de familia por sí
solos no establecían la pose; la exportación detallada posterior sí permite
identificarla en su modelo CAD. El recorrido respecto a pieza, labio y amarre
sigue sin comprobarse de forma completa ni justifica un tiempo específico.

Una criba exterior adicional en Fusion (script de captura retirado)
usa esa pose de 87° y la misma referencia de nariz del ensayo del mango. En
cinco posiciones del cono final entre X=−78 y −76 mm, la plaquita no invade el
sólido objetivo; contra H4 sin desbastar interseca entre 3,764 y 4,372 mm³.
Este último volumen incluye reserva que se pretende cortar y no identifica
por sí solo una colisión indebida. Las muestras no comprueban el barrido ni
las entradas, la retirada del labio o el amarre. La pose se contrastó después
con la exportación detallada. No se modifica el asiento a partir de esta criba.

## Cajeras y dientes de arrastre del cigüeñal

La solución de fresado de estudio es **CoroMill Plura HD
`2S342-0400-050-PA P2BM`, Ø4 mm**. La consulta de
[ToolGuide](https://www.sandvik.coromant.com/es-es/tools/coroplus-toolguide)
para F.8232-42CrMo4, P2.5.Z.HT, 311 HB, superficie premecanizada y buena
estabilidad, trata una cajera 20×8×1,5 mm con R3. Usa un centro universal
28 kW/18.000 rpm como comparador; no demuestra ese husillo en CIG-01.
La entrada helicoidal figura a 13.000 rpm, avance del centro 545 mm/min,
diámetro inicial 7 mm y rampa 9,043°. El premecanizado figura a 11.700 rpm,
148 m/min, 0,0277 mm/diente y avance periférico 1.300 mm/min.
El tiempo calculado es 3,988 s por cajera, sin auxiliares ni enlaces entre
las cuatro. Los 311 HB son una ficha de cálculo, no dureza medida del lote.
Las entradas y ambas etapas están en
`data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-cajeras-ciguenal.json`.

R3 con Ø4 satisface el [criterio de acabado de esquinas interiores de Sandvik](https://www.sandvik.coromant.com/en-us/knowledge/milling/milling-inside-corners),
D≤1,5R, y deja 14 mm de flanco recto. El
[cálculo del acoplamiento](../scripts/calcular_cajeras_arrastre.py)
(`data/fabricacion/cajeras-arrastre-ciguenal.json`) propone un diente
11×7,95×1,2 mm, centrado a r=60 mm, con holgura nominal de fondo 0,30 mm.
Con contacto útil supuesto 11×1 mm y el par C6 registrado de 16,133 N·m,
un único diente cargado en el radio interior 54,5 mm recibe 296,02 N y
26,91 MPa medios, sin descontar fricción ni repartir carga entre dientes.
La comprobación nominal en Fusion obtiene una cajera de 228,412 mm³ y
ningún volumen del prisma del diente fuera de ella. No representa el plato
completo, tolerancias, aristas reales o deformación.

La holgura tangencial total de 0,05 mm equivale a 0,04775° entre flancos,
frente a una cuota de ajuste de 0,008°: no puede usarse como localizador de
fase libre. Es necesario definir el asiento contra un flanco maestro,
bloquear y medir la fase; el contacto de los otros dientes no se presume.

Para desarrollar el útil se elige una **corona de 42CrMo4 +QT con dientes
integrales mecanizados**: no hay unión soldada ni tornillo en la raíz del
diente. Se pide Rp0,2 ≥650 MPa certificado para la sección real de suministro,
como objetivo de compra, no como propiedad medida. La ficha de
[Saarstahl](https://en.saarstahl.com/app/uploads/2024/03/20160323013851-42CrMo4-42CrMoS4.pdf)
recoge valores según sección para producto +QT; no garantiza los de esta corona.
Para desarrollar su fijación se propone un anillo Ø144/Ø72 × 15 mm con
cuatro dientes integrales, apoyado sobre una placa de respaldo de Ø144 × 25 mm.
Un resalte del plato Ø72 × 4 mm centra la corona; cuatro tornillos M8 10.9
en círculo Ø90, a 45° y cada 90°, la sujetan axialmente. Los alojamientos
de cabeza se proponen Ø14 × 9 mm y las roscas en la placa con al menos 12 mm
de longitud útil. Dos pasadores Ø10 en el mismo círculo, a 0° y 180°,
transmiten el par; se propone 12 mm de apoyo en cada miembro. El ajuste,
secuencia de montaje y apriete y el contacto con mordazas deben definirse
en el diseño constructivo. Los pasadores no eliminan por sí solos el juego
ni acreditan una fase repetible.

En coordenadas de H0, el anillo liso ocupa X=[−673,7;−658,7] mm. La
criba en Fusion (script de captura retirado) da volumen
común nulo con la pieza nominal; deja 5 mm radiales hasta Ø154. No incluye
dientes, placa, tornillos, mordazas ni tolerancias y no demuestra montaje.
El [cálculo reproducible](../scripts/calcular_corona_arrastre.py), con un
solo diente y un solo pasador y par C6 de 16,133 N·m, obtiene 296,02 N en el
diente y 358,51 N en el pasador; los valores medios de cortante y aplastamiento
del pasador son 4,56 y 2,99 MPa. Para el diente, el modelo elástico ideal de
voladizo da 0,065 µm y 0,000068°; no incluye el resto del conjunto. Un juego
tangencial de 0,001 mm en el pasador a radio 45 mm equivale a 0,00127°.
Son cribas condicionadas, no límites de resistencia ni cumplimiento de fase.
El par de 16,133 N·m suma corte mayorado, gravedad residual e inercia de
arranque: esta última no coincide necesariamente con el corte y la suma es
una envolvente de estudio. Con la hipótesis de fricción μ=0,10 y 15 kN, la
nariz Ø34 aporta 25,50 N·m ideales por sí sola; esa comparación no demuestra
fricción real ni elimina la función de orientar por el flanco maestro. El
contacto de 20×1,5 mm usado en el cálculo previo de área B es otra hipótesis:
para la corona prevalece la criba más localizada de 11×1 mm, sin sumar ambas.

La rigidez total no queda determinada por este cálculo: faltan contacto tangencial real
de flanco, deformación de corona y plato, ajuste y deformación de pasadores,
unión y apoyo del plato. El modelo de contacto normal de punzón plano no
demuestra la rigidez tangencial. Para este estudio se conserva como hipótesis
el asiento contra el flanco maestro y el control de fase indicado abajo; no se
exige un ensayo físico como condición para presentar la propuesta académica.
Antes de fabricar, comprobar apriete y repetibilidad bajo carga: una pérdida
de contacto o un desplazamiento angular excesivo invalidaría la fase ajustada.
Sin esa evidencia no sumar el resultado ideal a la cuota de fase como si fuera
la deformación completa del conjunto.

Como límites de estudio, el ancho tangencial de las cajeras es 8,000–8,020 mm;
el diente maestro, 7,940–7,960 mm, y los otros tres, 7,490–7,510 mm. La
posición tangencial de cada cajera y de cada diente respecto a su patrón
nominal común se limita a ±0,020 mm. Con cuatro errores individuales
desfavorables, el cálculo deja al menos 0,125 mm entre el flanco de cada
diente no maestro y su cajera cuando el maestro está asentado; en el maestro
la holgura total es 0,040–0,080 mm. La profundidad de cajera 1,45–1,55 mm y
la altura de diente 1,15–1,25 mm dejan al menos 0,20 mm al fondo. Estos límites
no incluyen forma, rebabas, deformación ni errores fuera de la hipótesis de
posición; requieren comprobación del patrón completo y del montaje real.

En el ajuste, con mordazas bloqueadas, se exige
|fase medida − fase nominal| + Uajuste ≤ 0,008°, con Uajuste ≤ 0,002° como
requisito de estudio que debe demostrarse para el instrumento y montaje.
Con Uajuste=0,002° quedan 0,006° para el error medido: a radio 45 mm equivalen
a 0,0047 mm tangenciales. El giro ideal del diente no representa la holgura
ni la deformación de las interfaces. Para el estudio se supone que el ajuste
por el maestro y la sujeción mantienen la fase; si la pieza se fabrica, medir
la fase bloqueada y comprobar su repetibilidad bajo carga distingue si esa
hipótesis se cumple. No se exige ahora simular cada contacto o certificar el útil.
La incertidumbre de hasta 0,010° reservada para la aceptación final no
acredita por sí sola este control intermedio. Ni el contacto supuesto de
11×1 mm ni la presión media demuestran contacto local o rigidez del conjunto.
Las tensiones de raíz calculadas no acreditan resistencia sin material,
tratamiento certificado, unión de la corona al plato y contacto efectivo
comprobados. Se adopta R3 en los cinco estados H0–H4 con reserva local:
Fusion compara cada STEP con el archivo F3D y obtiene diferencia nula en ambos
sentidos. Frente a los estados anteriores cada sólido conserva el material
anterior y recupera 46,354 mm³ en las esquinas de las cuatro cajeras; la
preforma anterior no necesita esa recuperación. El diente y su corona son
definiciones de estudio; el montaje real no se ha ensayado.

El contrapesado conserva las masas y centros de H0–H4 calculados para los
estados anteriores a R3, con densidad homogénea de 7.800 kg/m³; no son una
medición exacta de los STEP ahora vigentes. El redondeo recupera 46,354 mm³
en total, unos 0,362 g. Su efecto estimado sobre el desequilibrio respecto al
eje excéntrico es de 0,000016 kg·m, frente a 0,0050 kg·m de incertidumbre de
reglaje ya considerada. La diferencia no cambia las decisiones del estudio;
se conserva el cálculo anterior y su precisión debe interpretarse en ese marco.

Para cada cajera, la fresa Ø4 entra mediante una vuelta helicoidal de centro
Ø3 mm, desciende 1,5 mm y enlaza 0,5 mm con el contorno cerrado del dominio
de centros 16×4 R1. El barrido cubre 20×8 R3. La hélice mide 9,543 mm y
el contorno 38,283 mm; a 545 y 1.300 mm/min respectivamente resultan
11,363 s de corte para cuatro cajeras. Se presupuestan 151 s adicionales:
20 cambio de herramienta, 32 indexado, 24 aproximaciones y retiradas,
15 limpieza y desbarbado, y 60 control. El total de 162,363 s es una
estimación académica sin aceleraciones ni medición, con eje C y herramienta
motorizada axial capaz de 13.000 rpm como requisito del recurso de estudio.
El tiempo ToolGuide de 15,952 s para cuatro es una comparación, no se suma.
Antes de fabricar deben verificarse el montaje, el portaherramientas y la
estabilidad; esta hipótesis no acredita una máquina comercial concreta.

## Material, obtención y estado

| Preforma | Requisito del caso | Condición que aún debe demostrar el suministro |
| --- | --- | --- |
| PF-CUL-02 | AlSi7MgCu0.5 T5, fundición por gravedad. Se concreta como hipótesis coquilla metálica con machos. | Composición certificable y correspondencia EN; ciclo T5 y propiedades sobre zonas representativas de la pieza. No se adopta T6 ni se trasladan sus propiedades. |
| PF-CIG-02 | 42CrMo4 / 1.7225, forja en matriz cerrada, recortada y limpia, recibida +QT del proveedor. La inducción localizada sigue en planta. | Sección efectiva, reducción/fibra, tratamiento y propiedades de núcleo del forjado. La norma de forja libre no se aplica automáticamente a esta modalidad. |

La [definición de materiales](definicion-tecnica-piezas.md#correspondencia-de-la-aleación-de-culata-y-condición-t5)
conserva las equivalencias candidatas y la alternativa T6 sin aprobar. La
fuente nueva de aluminio solo lista lingote para refundición: no garantiza
una culata T5. Ovako publica propiedades dependientes de sección para
barra +QT; tampoco garantiza este forjado. Véanse las copias y límites en
el registro de fuentes (`data/fabricacion/fuentes/cierre-diseno/fuentes.json`).

Se eligen los siguientes **objetivos de compra del estudio**, sujetos a
viabilidad. No son propiedades medidas ni mínimos atribuidos a una norma:

| Característica | Culata T5 | Cigüeñal +QT |
| --- | --- | --- |
| Rp0,2 | ≥160 MPa | ≥650 MPa |
| Rm | ≥200 MPa | 900–1.100 MPa |
| Alargamiento | ≥1 % | ≥12 % |
| Estricción Z | Sin requisito propio de estudio | ≥50 % |
| Charpy V2 longitudinal a 20 °C | Sin requisito propio de estudio | Cada una de tres probetas ≥35 J |
| Dureza de entrada | 65–100 HBW | 270–320 HBW |

En culata, 160 MPa es dos veces el límite de presión media de estudio de
80 MPa. En cigüeñal, 650 MPa supera la criba `2 × 0,62 × 500 = 620 MPa`
del contacto lineal elástico ideal. Estas relaciones no comprueban
plasticidad local, fatiga ni servicio. Rm, ductilidad y dureza son objetivos
adicionales elegidos: no se deducen de esas cribas. La ventana del acero
coincide con la referencia de barra de 40–<100 mm de Ovako; se solicita su
demostración independiente sobre la forja, cuya sección efectiva no se
sustituye por el diámetro nominal de un apoyo. No se infiere Rp0,2 de HBW.

## Geometría y variaciones

Las reservas de [preformas nominales](#preformas-nominales), PF-CUL-J y
la transición local del quinto apoyo son la base de las variaciones y mínimos
siguientes. No son planos de coquilla/matriz, salidas o fibra.

| Zona | Variación de entrada admisible, mm | Reserva mínima a recepción, mm |
| --- | --- | --- |
| Culata, inferior y cierres | Suministro ±0,60 | 2,40 |
| Culata, planos de junta laterales F004/F251 | Suministro ±0,40 en planos; perfil ±0,50 en superficies conservadas | 1,60 en planos |
| Culata, guías | Prenúcleo ±0,35 y descentrado ≤0,30 | 0,85 |
| Culata, cajas | Prenúcleo ±0,10 y descentrado ≤0,10 | 0,30 |
| Culata, distribución parcial | Prenúcleo ±0,20 y descentrado ≤0,20 | 0,60 |
| Cigüeñal, apoyos/muñequillas | Suministro ±0,60 y descentrado ≤0,40 | 1,50 |
| Cigüeñal, brida/nariz | Suministro ±0,50 y descentrado ≤0,30 | 1,20 |
| Cigüeñal, extremos | Suministro ±0,60 | 2,40 |

Son límites propios de entrada derivados del presupuesto ya elegido. Cada
partida se verifica por separado; su suma no permite compensar un prenúcleo
fuera de límite. Las cuotas de localización y transferencia quedan en el
proceso, además del saneado y acabado. El margen mínimo tras todas esas
partidas es 0,10 mm en cajas; no es una tolerancia adicional de suministro.

Para superficies conservadas se fija inicialmente una banda de perfil
±0,50 mm respecto al nominal, sin reducir la reserva de zonas mecanizadas
ni dar por validada la función de las cavidades. Los datos especifican
escaneado/CMM, alineamiento rígido con datums de proceso, control volumétrico
de prenúcleos inaccesibles y temperatura de referencia de 20 °C. El objetivo
de incertidumbre dimensional es U≤0,05 mm: una reserva mínima de 0,30 mm
exige una medida ≥0,35 mm con esa U. También se verifican las huellas y
generatrices de los apoyos, sin tomar una cara colada como datum preciso.

## Lote, muestras y aceptación

Un lote reúne una sola colada, revisión, modalidad y carga de tratamiento.
El pedido de estudio exige documento de inspección 3.1 de EN 10204, por
decisión propia, junto con informes dimensionales, tratamiento y END
trazables. El certificado solo no cualifica el suministro.

Documentación, identidad, visual, geometría y dureza se comprueban en todas
las piezas. En culata se elige una pieza sacrificable por lote T5, con
tracción en puente entre cámaras y zona maciza extrema; no se sustituyen
esas zonas por probetas coladas separadamente sin correlación. En cigüeñal
se exige prolongación representativa por colada/carga +QT, tracción y tres
Charpy longitudinales; la homologación inicial compara además núcleo de
contrapeso, apoyo y muñequilla de un forjado sacrificado. La extracción
requiere coordenadas y orientación registradas y método de probeta acordado.

Los datos fijan tres zonas de dureza por pieza, pads fuera del volumen
final, preparación sin piel/cascarilla y perfiles hacia núcleo en la
homologación. El método, su escala/carga, la geometría de probeta, la
incertidumbre y la representatividad se deben demostrar antes de aceptar.

La integridad se comprueba mediante visual y penetrantes en culata,
partículas magnéticas en forja y examen interno por técnica cualificada.
Se prohíben indicaciones lineales interpretables como grietas/pliegues.
Como límites iniciales propios, la culata no admite poros resueltos >0,50 mm
en la zona de influencia de 2 mm de guías/cajas ni discontinuidades que
intercepten sus superficies finales; la resolución objetivo es ≤0,10 mm.
La forja se examina con referencias UT equivalentes a fondo plano Ø2 mm y
pérdida local de eco de fondo ≤50 %, con correcciones y zonas ciegas
declaradas. Un reflector equivalente no es el tamaño real de un defecto.
Estas cifras no se atribuyen a normas ni se presentan como técnicas ya
cualificadas. Una cobertura insuficiente obliga a técnica complementaria
o retención. La ficha oficial ASTM A275 fundamenta el método MT, pero
expresamente no establece la aceptación del componente.

Se aplica banda de guarda con la U real de cada característica: máximo
`y + U ≤ T`, mínimo `y − U ≥ L` e intervalo `L + U ≤ y ≤ H − U`.
Sin método y U demostrados no se emite conformidad. Un fallo retiene el lote;
no se compensa con promedios ni con una sustitución silenciosa de muestra.
Después del primer saneado se inspeccionan referencias, defectos abiertos y
reserva antes del siguiente amarre.

Continúan faltando el acuerdo de propiedades T5, las garantías de núcleo
del forjado, los certificados, las piezas/probetas y la demostración de los
END. Impiden cualificar un suministro real; no dejan sin definir los
objetivos nominales y el procedimiento del caso. La retención funcional de
insertos y la validación térmica/fatiga del motor requieren sus propias
interfaces y no se obtienen de esta recepción de preformas.

Reproducción: `scripts/uv.ps1 run --locked python scripts/verificar_suministro_preformas.py`.
## Estado de las comprobaciones de rigidez

Las entradas de rigidez (`data/fabricacion/rigidez-amarres.json`), el
[cálculo reproducible](../scripts/calcular_rigidez_amarres.py) y sus
resultados (`data/definicion-piezas/resultados/rigidez-amarres.json`) sustituyen la
adopción anterior de UTIL-CUL-01/UTIL-CIG-01R. Son modelos, no ensayos.
Usan módulos hipotéticos de 70 GPa para aluminio y 210 GPa para acero,
sin atribuirlos a propiedades medidas T5 ni a una barra de catálogo.
La cuota es el 20 % de T−U, o del semiancho bilateral tras U: elección del
estudio, no exigencia universal. Equilibrio y reacciones positivas no prueban rigidez.

| Característica | Cuota |
| --- | --- |
| Planitud global del inferior | 0,009 mm |
| Planitud de cierres | 0,0052 mm |
| Planitud de laterales | 0,009 mm |
| Redondez de muñón | 0,0005 mm |
| Aportación del eje a la cilindricidad | 0,0008 mm |
| Variación de la excentricidad de 44 mm | 0,0032 mm |
| Error de fase | 0,008° |

| Caso | Dictamen y causa que se conserva |
| --- | --- |
| UTIL-CUL-02 | No adoptado: el incremento de corte supera las cuotas de forma y abre contactos en cierres, laterales y guías. La precarga sola entra; añadir cuatro discos no resuelve el corte. La hipótesis coaxial de 1.000 N es distinta y tampoco se adopta |
| UTIL-CIG-03 | No adoptado: desplazamiento lateral agota excentricidad/fase; la cilindricidad entra, pero diámetro y redondez quedan fuera. Elevar precargas cierra contacto sin resolver esas cuotas |
| Mordaza cóncava UTIL-CIG-02 y ruta de par por brida | No adoptadas por ovalización local o giro excesivo respectivamente. La pinza radial no transmite automáticamente el par |
| Límite de rigidez de contacto muy alta | No cierra el diámetro. No permite resolverlo engrosando la bancada ni bajar fuerzas para cumplir |
| Elasticidad sólida de culata | Hay mallas auditadas, sin solución de corte acreditada ni comparación de deformaciones convergidas. No declara capacidad ni prueba imposibilidad de fabricación |

Las lunetas y zapatas propuestas (`data/definicion-piezas/resultados/revision-amarre-ciguenal.json`)
siguen como `propuesta_no_adoptada`, sin ensamblaje CAD comprobado. La viga
no transmite entre islas ni resuelve pared local; no sustituye el sólido 3D.
La auditoría de mallas (`data/definicion-piezas/resultados/mallas/export-calculix/auditoria-mallas-calculix.json`)
comprueba conectividades/jacobianos, no elasticidad ni independencia de malla.
El caso sólido (`data/fabricacion/deformacion-util-cul-02.json`) y su
resultado (`data/definicion-piezas/resultados/deformacion-util-cul-02.json`) conservan
precargas y reparto de corte supuesto. No hay repetibilidad ni medida de mesa,
uniones, rugosidad o módulo real. Una estación no representa todas las demás.
Estos antecedentes no encargan reanudar FEM ni condicionan el cierre nominal de culata.

## Alcance del cierre y reproducción

Los nominales y controles permiten estudiar el mecanizado; no resuelven
servicio del motor, retención de insertos, sellado, hidráulica o fatiga.
Planos de proveedor, capacidad de herramienta y cualificación física no se
presentan como obtenidos. La recepción exige demostrar sus métodos y su U.

Los diseños guardados están identificados en la [base CAD](../data/cad/README.md).
El código utilizado para construirlos se conserva en el historial de Git, no
en el conjunto de trabajo. Los cálculos con las mediciones guardadas se ejecutan:

```powershell
& scripts/uv.ps1 run --locked python scripts/calcular_estudio_fabricacion.py
```

Las cribas iniciales de CIG-02E están en el registro lógico
`data/fabricacion/geometria-montaje-excentrico-fusion.json`, punteros
`/acceso_local_CIG02E` y `/transicion_quinto_apoyo/reserva_local_autorizada`, consultable con
`scripts/buscar_contexto.py --leer IDENTIFICADOR --pointer PUNTERO` mediante
el mismo lanzador. Las cribas posteriores de labio, esquina, secuencia y
enlaces, y la lectura B0–B′, conservan arriba el resumen numérico y sus límites;
no se ha localizado su salida detallada en ese registro. Sus scripts imprimían
los resultados, sin incorporarlos al almacén. El código retirado se consulta
sin restaurarlo con `git show e6bff3a^:scripts/fusion_secuencia_cara_cig_02e.py`
y, para los otros casos, `fusion_medir_labio_cig_02e.py`,
`fusion_esquina_cig_02e.py`, `fusion_enlaces_cara_cig_02e.py` y
`fusion_referencias_axiales_cig_02e.py` en el mismo directorio y revisión.
Ese código permite revisar el método, pero no sustituye la salida de una
ejecución ni demuestra correspondencia con los CAD actuales. La reproducción
íntegra de esas cribas queda limitada por esa falta de registro detallado.
Los STEP y F3D conservados permiten inspeccionar la geometría; los
cálculos Python que consumen sus mediciones no repiten las operaciones de
Fusion ni acreditan el filo, los contactos o la transferencia pendientes.
Una nueva medición requiere comprobar primero la identidad y revisión del
documento CAD; un documento recuperado y modificado sin identidad verificada
no aporta una nueva evidencia del sólido citado.

Las mediciones de CUL-E-02 se conservan en
`data/definicion-piezas/resultados/radios-culata-fusion.json`. Los scripts
`representar_radios_culata.py` y `verificar_suministro_preformas.py` usan
los resultados guardados; no realizan una nueva medición en Fusion.

El registro de fuentes (`data/fabricacion/fuentes/estudio-fabricacion/fuentes.json`)
conserva páginas y pasajes. [Enerpac](https://www.enerpac.com/en-US/resources/education/the-321-locating-principle)
fundamenta localizar, apoyar y sujetar como funciones distintas;
la [guía FIA](https://www.forging.org/Common/Uploaded%20files/Design%20Engineering%20Center/Product%20Design%20Guide%20for%20Forging.pdf)
respalda estudiar reservas según geometría y proceso.
[ISO 16232](https://www.iso.org/standard/70267.html) describe inspección de
partículas, pero no fija los límites de limpieza de estas piezas. Ninguna
de esas fuentes prescribe las hipótesis numéricas elegidas aquí.

## Fundamento consultado

- [Sargent, 2013, §3.2](https://informs-sim.org/wsc13papers/includes/files/027.pdf):
  adecuación al propósito y precisión requerida;
  PDF en el cuaderno C7 del almacén externo de fuentes.
- [Lee y Haynes, NIST, 1987](https://www.nist.gov/publications/finite-element-analysis-flexible-fixturing-system):
  fuerzas, áreas y condiciones de contacto en utillajes;
  [fuente conservada](../data/fabricacion/fuentes/cierre-diseno/nist-flexible-fixturing.html).
- [Guía de convergencia de Mechanical](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/wb_sim/ds_Convergence.html):
  refinamiento ligado a resultados seleccionados;
  [HTML conservado](../data/fabricacion/fuentes/planificacion-procesos/ansys-convergencia-adaptativa.html).
- [Complemento CoroPlus para Fusion](https://apps.autodesk.com/FUSION/en/Detail/HelpDoc?appId=5686383698852266117&appLang=en&os=Win64):
  integración y limitación para torneado;
  [HTML conservado](../data/fabricacion/fuentes/planificacion-procesos/coroplus-integracion-fusion.html).
