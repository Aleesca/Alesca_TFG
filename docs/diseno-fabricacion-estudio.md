# Diseño de estudio de preformas, amarres y aceptación

El caso se concreta como **diseño nominal de estudio para el TFG**, por
decisión del usuario. Las reservas, cargas, tolerancias y límites de este
documento son hipótesis elegidas para calcular y comparar el proceso. No son
datos de un proveedor, resultados de ensayos ni una liberación industrial.
Se mantienen la culata AlSi7MgCu0.5 T5, el cigüeñal 42CrMo4 recibido +QT,
la inducción en planta y el montaje externo de guías y asientos.

La revisión de operaciones y amarres sigue el
[contexto de fabricación](contexto-fabricacion.md). Los nominales de este
documento no son una adopción de herramientas ni de condiciones de corte.

Los [datos de cálculo](../data/fabricacion/estudio-fabricacion.json) son la
definición numérica del estudio; los
[resultados geométricos](../results/definicion-piezas/estudio-fabricacion-fusion.json)
y [cálculos](../results/definicion-piezas/estudio-fabricacion-calculos.json)
recogen las comprobaciones. Las [rutas](rutas-fabricacion.md)
mantienen la secuencia y los puntos de parada.

La ampliación de radios está en
[CUL-E-02](../results/definicion-piezas/radios-culata-fusion.json), y los
requisitos de entrada y controles de lote en la
[especificación de suministro](suministro-preformas.md).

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

Para CUL-01.3, la ruta adopta la [variante lateral de suministro](suministro-preformas.md#definición-lateral-adoptada-para-la-culata):
2 mm solo en F004/F251 y rebajes R6 conformados de fundición. PF-CUL-02 conserva
el desfase lateral completo de la tabla. La variante tiene
[STEP independiente](../data/cad/estudio/preforma-culata-laterales.step), con
contención de CUL-E-02 y reimportación comprobadas en Fusion según la
[comprobación lateral](../data/fabricacion/comprobacion-desahogo-lateral-culata.json).
Las comprobaciones históricas de PF-CUL-02 que siguen conservan su propio alcance.

Fusion comprueba un sólido por preforma, contención completa de la entrega
y diferencia booleana de material positivo. Los STEP se reimportan y se
comparan en ambos sentidos. Los F3D y STEP están en
[data/cad/estudio](../data/cad/estudio/).

| Magnitud nominal | Culata comparada: CUL-E-01 | Cigüeñal P-CIG-5-C |
| --- | --- | --- |
| Volumen de preforma | 5.882,17 cm³ | 3.886,23 cm³ |
| Volumen de la pieza comparada | 5.336,03 cm³ | 3.552,03 cm³, sólido P-CIG-5-C |
| Volumen retirado, booleano | 546,14 cm³ | 334,20 cm³ |
| Masa nominal de entrada | 15,65 kg | 30,31 kg |
| Masa nominal de la pieza comparada | 14,19 kg | 27,71 kg |

Las masas usan 2.660 y 7.800 kg/m³ como hipótesis de densidad; no son masas
máximas de lote. La columna de culata conserva el balance calculado contra
CUL-E-01; no es un balance recalculado contra CUL-E-02, el objetivo vigente
con radios. En el cigüeñal, `volumen_entrega_cm3` es el sólido
P-CIG-5-C. El balance anterior contra Cigüeñal entrega v3 queda en
`balance_contra_entrega_v3`: 3.552,28 cm³ de entrega y 333,95 cm³
retirados, también con la preforma conteniendo la entrega. La precisión
de propiedades solicitada y devuelta por Fusion es VeryHigh; el pequeño
residuo del balance está dentro del margen numérico documentado de la API.
No se actualizan las masas históricas de los cuerpos originales ni se usan
estos valores para dimensionar manutención.

Para cada reserva se exige `s − variaciones − saneado − acabado ≥ 0`.
Las partidas son distintas y se suman en peor caso. Por ejemplo, la caja
dispone de 0,5 mm radiales: 0,10 de variación del prenúcleo, 0,10 de
descentrado, 0,05 de localización, 0,10 de saneado y 0,05 de acabado dejan
0,10 mm de margen. Son presupuestos impuestos al estudio, no capacidad
probada del suministro. La contención booleana acredita el nominal; no
acredita automáticamente todos los brutos de una población variable.

## Referencias y amarres de estudio

En culata, A es el plano inferior en tres contactos, B el lateral terminado
+Y en dos y C un contacto longitudinal del extremo existente. Antes de
terminar B se usa el lateral opuesto disponible en el estado de mecanizado.
El tope C es de proceso: palpar las cuatro cámaras y corregir el origen
longitudinal respecto del nominal antes de mecanizar las interfaces evita
tratar una cara colada como referencia dimensional precisa por defecto.

Los tres contactos primarios tienen XY = (−550; −80), (−80; −80) y
(−350; 80) mm. Su z es 83,559146 en el primer amarre, 0 sobre el inferior
terminado y 80,559146 al invertir sobre los cierres. Los dos laterales se
sitúan en x = −550/−320, z = 30 mm; el longitudinal en
(−591,418878; 0; 25) mm. Cada huella Ø12 se comprueba completa sobre su
cara y cada apoyo de 20 mm queda fuera de la pieza. Se verifican los seis
estados de la secuencia, con las capas de los planos ya retiradas donde
corresponde. No se apoyan bocas, fondos ni caras parciales de distribución.

Se eligen tres precargas de 2.500 N sobre los apoyos primarios, dos
laterales de 3.000 N, una longitudinal de 2.000 N y 2.500 N en el
contrapunto opuesto al plano primario. Fusion acepta cada disco Ø12 solo
si la normal exterior medida en el centroide coincide con el cierre y la
zapata de 20 mm no corta el sólido. `Plane.normal` puede apuntar al
material: el fondo de la preforma, en z = −3 mm, tiene normal de plano +Z
y normal de cara −Z. En el primer amarre el contrapunto queda en
(−319,294; 0,662; −3) mm. En guías y cajas queda en
(−319,282; 0,675; 0) mm, también con normal −Z. En los otros cuatro
montajes la normal medida es +Z.

El cálculo resuelve solo las seis reacciones de los localizadores,
`A = [n; r × n]`. Los contrapuntos entran como llaves conocidas, no como
incógnitas. Con esas normales el modelo unilateral no deja una traslación
que se separe de todos los apoyos. Las cargas de estudio son 500 N en el
plano, 300 N normales y 25 N·m de momento libre, simultáneas y mayoradas
por 2. Con las precargas aplicadas no se pierde contacto. La presión media
máxima es 57,34 MPa en el primer lateral +Y, frente al límite elegido de
80 MPa. El rango de la matriz es seis en cada estado. El equilibrio supone
que las precargas siguen aplicadas y no mide anclaje ni elasticidad.

Los contactos y actuadores son una interfaz funcional de útil. Las zonas
ocupadas por un apriete durante el planeado se terminan mediante su
reubicación controlada y nueva comprobación de referencia; no se considera
que un cortador pueda atravesar una brida. Las aproximaciones comprobadas
en CAD son las de guía, caja y taladro, no una trayectoria CAM completa
de planeado ni un diseño constructivo del bastidor.

En cigüeñal se fijan dos V de 90° sobre los apoyos exteriores, en
x = −610 y −110 mm; la cara de brida fija X y la muñequilla próxima a ella,
F163 en la referencia original, fija la fase. Su contacto está en
(−526; 30; 44) mm y se precarga desde el lado opuesto. El primer amarre
usa las superficies correspondientes de la preforma nominal; los extremos
preparados permiten mecanizar los apoyos antes de transferir a los V.
Los diez taladros de brida no se usan como centradores.

Se adoptan 4.800 N de apriete por V, 2.300 N en fase y 2.500 N axiales.
Para fuerzas transversales de 1.000 N, axiales de 500 N y par de 44 N·m,
con factor 2 y ambos sentidos de par, las seis reacciones se mantienen
positivas mientras esas precargas siguen aplicadas. El par y la fuerza se
expresan como un sistema equivalente sobre el eje, sin contar dos veces
el momento de la fuerza excéntrica. Los extremos se mecanizan en sus
amarres propios; el caso de carga entre V no se extiende a cortes en
voladizo.

Cada flanco guarda la normal medida, una generatriz útil de 36,00 mm y
una zapata exterior que no corta el sólido. La normal medida coincide con
la hipótesis de la V, el tope axial es −X y la fase es +Y. El cierre
añade dos zapatas en la corona, normal medida +Z y la misma generatriz;
un disco Ø12 en (−548,500; 0; −27,462) mm, normal medida +X; y la fase
opuesta, normal medida −Y y generatriz de 30,00 mm. Los 4.800 N de cada
V, los 2.300 N de fase y los 2.500 N axiales se aplican en esos puntos,
hacia los localizadores. Con esas normales no queda una traslación de
separación. Las reacciones mínimas del modelo siguen siendo positivas; en
los flancos de x = −610 mm bajan hasta 120,39 N. Hertz usa el ancho de
generatriz medido y da 454,31 MPa en el amarre de entrega, frente a
500 MPa elegidos.

La comparación de una barra maciza Ø60, E = 210 GPa, carga central de
1.000 N y vano de 200 mm da 0,00125 mm de flecha. Justifica estudiar
un apoyo ajustable próximo al corte; **no prueba la rigidez real del
cigüeñal**. Tampoco la presión media prueba deformación global de culata.
No se atribuyen ensayos de repetibilidad o rigidez a útiles inexistentes.

La tapa de culata usa el sólido de entrada ya cerrado. El amarre deja libres
las nueve caras de la junta y los siete cilindros que pasan de Ø7 mm a
Ø10 mm. Los apoyos están en caras de entrada que no pertenecen a esas dos
familias. Cada huella es un disco Ø12 mm contenido en su cara y una zapata
de 20 mm fuera del sólido. Esas huellas y el equilibrio están en
[amarres-tapa-culata-2026-11-07.json](../data/fabricacion/amarres-tapa-culata-2026-11-07.json).

La referencia A tiene tres contactos en el plano de entrada
N·x = 92,141 mm, con normal exterior (0; sen 8°; cos 8°):
(−349; 124; 75,620) mm, (173; −53; 100,495) mm y
(−349; −81; 104,431) mm. La referencia B tiene dos contactos en la cara
de entrada de normal exterior −X, en x = −355,025 mm:
(−355,025; −16; 92) mm y (−355,025; 109,011; 74,192) mm. La referencia C
tiene un contacto de normal exterior (0; −cos 8°; sen 8°) en
(−26,525; 96,399; 81,030) mm.

UNE-EN ISO 5459:2024, leída en AENORmás, define en el apartado 3.2 el
elemento de referencia como el elemento integral real usado para establecer
la referencia, y en el 3.11 el blanco como la porción de ese elemento que
nominalmente es un punto, un segmento o un área. Estos discos son esos
blancos. El reparto de tres, dos y uno es el criterio de estudio ya usado
en la culata.

En el amarre de los taladros hay tres aprietes de 2.500 N sobre la junta,
alineados con A, en (−349; 122,400; 64,232) mm,
(173; −54,600; 89,107) mm y (−349; −82,600; 93,042) mm. Hay dos aprietes
de 3.000 N en la cara de normal exterior +X, en x = 191,875 mm y con la
misma YZ que B. Hay un apriete de 2.000 N opuesto a C, en
(−26,525; −25,521; 98,165) mm. El modelo es el de la culata,
`A = [n; r × n]`, sin corte, sin peso y sin fricción. El rango es seis.
Con esos aprietes no queda una traslación de separación y las reacciones
reproducen las precargas. Las presiones medias son 22,10 MPa en A,
26,53 MPa en B y 17,68 MPa en C.

El límite de compresión de estudio sigue siendo 80 MPa, el ya elegido para
la culata de aluminio. No es el límite elástico de esta tapa. La tabla A.1
de UNE-EN 1706:2020+A1:2022, anexo A informativo, da para EN AC-46000 en
estado F un Rp0,2 de 140 MPa y un Rm de 240 MPa; el apartado 7.3.2.5 los
declara informativos para probetas coladas aparte. No se adoptan como
presión admisible de la huella.

Primero se mecanizan los siete taladros. El centro de cada huella queda a
más de 15 mm del eje Ø7 mm más cercano, y ningún apoyo cae en la junta. Los
tres aprietes de 2.500 N sí ocupan la junta. Para mecanizarla se retiran.
La pieza sigue tomada por A, B y C. Un apriete de 7.500 N, la misma fuerza
total de asiento, pasa a (−114,100; −39,250; 86,950) mm, todavía en la
junta y dentro del triángulo de A. Las reacciones de A quedan en 1.125 N,
3.375 N y 3.000 N. La presión de ese apriete es 66,31 MPa. La zona bajo
ese disco se termina después de trasladar el apriete a
(−9,700; −33,650; 86,163) mm, también en la junta. La referencia de retoma
es A, B y C.

Sin un apriete que empuje hacia A, la traslación según la normal de la
junta separa el modelo. Las únicas caras de entrada con normal exterior
opuesta a A son las nueve de la junta. El equilibrio no incluye fuerza de
corte y no acredita anclaje ni elasticidad.

## Comunicaciones y acceso de herramientas

Se adopta **P-CIG-5-C, revisión 1 de estudio**, en
[ciguenal-estudio.f3d](../data/cad/estudio/ciguenal-estudio.f3d). Conserva
las parejas y puntos de boca de P-CIG-5-B, pero cambia tres nudos para
evitar salidas incidentales de la envolvente tolerada. No sobrescribe la
copia anterior. Los nuevos ejes cambian la huella de boca; se aceptan aquí
como geometría de estudio, sin validar su interacción con el cojinete.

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

El booleano de cada envolvente contra las caras exteriores del cuerpo
saneado solo encuentra la boca prevista; las redes se mantienen separadas.
Ese cruce de una cara demuestra que la envolvente no sale por otra cara
indexada. No mide espesor de pared. Los nudos |z| = 20 mm de las redes 1,
2 y 4 cruzaban además una cara vecina y se descartaron; el de la red 3,
en z = −20 mm, no cruzaba otra cara y se conserva. En el sólido saneado,
antes de taladrar, el nudo y el final cilíndrico quedan dentro, y un punto
situado 2,5 mm fuera de la boca no queda dentro. El volumen de envolvente
que sobresale del sólido queda entre 0,247 y 0,248 cm³, por debajo de
1,25 veces el volumen de los dos tramos exteriores de 5 mm. La distancia
a la región de cara más próxima es 10,00 mm en las redes 1, 2 y 4 y
2,00 mm en la red 3. `measureMinimumDistance` puede devolver cero cuando
el punto está en el plano infinito de una cara sin caer en su región; la
traza usa entonces la distancia a las aristas. Esas cotas no imponen una
pared mínima ni describen el taladro ya abierto.

La esfera guardada en la traza, 2,475 mm menos el error lateral, queda
entre 2,268 y 2,285 mm y no resta el recentrado de 0,10 mm incluido en la
envolvente. El cálculo lo corrige a Ømín/2 − error − 0,10 mm: 2,168 mm
en las redes 1, 2 y 4 y 2,185 mm en la red 3, con secciones de 14,77 y
14,99 mm². Sigue siendo positivo. La sección de 16,1 mm² y el umbral de
15,7 mm² se retiran: salían de la esfera sin ese recentrado. Es una cota
geométrica de conexión, no un cálculo de caudal, fatiga o pared mínima.

Los portaherramientas de estudio son cilindros Ø16 de 60 mm. La estación
es la primera posición, desde 0,05 mm y por bisección, en la que ese
cilindro no corta el sólido. El cuello Ø5,05 se admite en el labio de la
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

El cribado anterior, que empezaba en 35 mm de 5 en 5 y solo miraba el
portaherramientas contra la entrega, queda sustituido por esta estación.
En culata se comprueban desde la cámara el paso del vástago no cortante
Ø5,8 hasta la guía, el portaherramientas Ø20 y el acceso de la caja, sin
choque con los seis apoyos ni con los contrapuntos del último montaje.
Se usan las dos orientaciones de 8°. Ese acceso se calculó sobre CUL-E-01;
la revisión de radios siguiente tiene su comprobación propia. El montaje
externo tendrá que comprobar el inserto real.

## Radios y llano de las cajas de culata

Se define **CUL-E-02, revisión 1 de estudio**, en
[culata-radios-estudio.f3d](../data/cad/estudio/culata-radios-estudio.f3d) y
[STEP](../data/cad/estudio/culata-radios-estudio.step). Conserva los ocho
ejes, cajas Ø31/35 y planos de fondo de CUL-E-01. Añade R0,08 mm en la
unión pared exterior–fondo y R0,02 mm en la transición interior hacia la
cámara Ø30/34. La [sección acotada](../results/definicion-piezas/vistas/radios-culata-seccion.svg)
y las vistas de [escape](../results/definicion-piezas/vistas/radios-escape.png)
y [admisión](../results/definicion-piezas/vistas/radios-admision.png)
permiten situar ambas transiciones; la traza identifica las caras y tokens.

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
[longitudes-cule02.json](../results/definicion-piezas/longitudes-cule02.json).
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
[parámetros de radios](../data/fabricacion/radios-culata.json) guardan estos
valores y las cuotas U de radio y ancho.

Faltan el radio/chaflán del inserto conjugado, su zona de contacto, ajuste,
material y condiciones de montaje. Por ello el llano del cuerpo queda
definido, pero no se acredita que el inserto apoye sobre él ni su retención.
No se convierte el nominal CAD en una medida de pieza física.

La [verificación de revisiones](../results/definicion-piezas/revision-entrega-fusion.json)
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
| Limpieza final | Residuo extraíble ≤5 mg/culata y ≤1 mg/cigüeñal; ninguna partícula metálica ≥100 µm ni otra ≥200 µm | Extracción y medida, blanco ≤10 %, recuperación ≥90 % y decaimiento ≤10 %, elegidos como criterios de estudio. Secado y películas requieren comprobación separada |
| Equilibrado | Rotor rígido desnudo, sin accesorios ni masas bob, G = 2,5 mm/s a 6.000 min⁻¹ como hipótesis | Medir desequilibrio residual en ambos planos; corregir solo dentro de las zonas autorizadas y volver a medir antes del lavado |

El Ra ≤0,8 µm queda en el plano inferior y en guías y cajas. Para los dos laterales de gases se aplica Ra ≤1,6 µm con cuota U ≤0,2 µm: el usuario confirmó el criterio ya registrado al resolver la discrepancia entre este texto y los datos. Es una hipótesis de acabado e inspección para las futuras interfaces de colector y junta, no una especificación de fabricante ni una prueba de estanqueidad; se contrastará cuando se definan esas interfaces. Su [criterio y regla de aceptación](../data/fabricacion/estudio-fabricacion.json) son los del estudio. El Ra ≤0,20 µm queda en apoyos y muñequillas. Cierres, distribución, extremos y taladros no reciben un Ra de familia: la tabla no se lo asigna, y copiar el de otra zona lo convertiría en objetivo.

La reserva de rectificado es 0,30±0,05 mm radial y el recentrado máximo
0,10 mm: retirada local extrema de 0,15–0,45 mm. Una capa previa hipotética
d450 = 2,60–3,50 mm deja un presupuesto residual de 2,15–3,35 mm.
La resta es geométrica; la receta de inducción y la integridad se cualifican
con ensayos, que no se presentan como realizados.

Con la masa nominal de P-CIG-5-C, `Utotal = m·G/ω` resulta 110,24 g·mm.
El reparto por distancia del centro de masa a los planos x = −556,25 y
−153,75 mm da 58,98 y 51,26 g·mm. Con U de medida asignada del 10 %,
los máximos medidos son 53,08 y 46,13 g·mm. Esta asignación de tolerancias
no simula el desequilibrio inicial ni demuestra comportamiento rígido.

Para el CAD nominal se adopta la corrección de estudio de
[equilibrado-estudio.json](../data/fabricacion/equilibrado-estudio.json):
un fresado radial de fondo plano Ø7,4 × 4 mm en el primer plano y tres en el
segundo, con ángulos y centros registrados en ese archivo. El límite previo
de dos era una elección de cribado, no una regla universal. Los cuatro
fresados conservan un sólido, un margen elegido de 4 mm a las otras caras,
entre bolsillos y a las envolventes de aceite, y 4 mm de material continuo
bajo cada fondo. El STEP corregido es una copia de estudio; el CAD de entrega
se mantiene. La elección no demuestra fatiga ni el equilibrado físico.
Para una pieza física se mide el vector, se comprueba la geometría concreta
de cualquier variación y se vuelve a medir después de corregir.

## Alcance del cierre y reproducción

Quedan definidos para el estudio los nominales de entrada, las referencias,
los contactos y contrapuntos medidos, las envolventes, las estaciones de
portaherramientas, las cargas y los objetivos de control. El equilibrio
rígido usa seis reacciones y cierra las tres traslaciones con las normales
de esos contrapuntos. La contención del nudo está comprobada en el sólido
saneado; la distancia a la cara más próxima queda registrada y no se adopta
un espesor mínimo. Los radios, los llanos y las longitudes axiales de las
caras cilíndricas de CUL-E-02 tienen su medición propia. La ruta de estudio
usa ese cuerpo para los alojamientos y las cajas;
los archivos de entrega de CUL-E-01 no se sustituyen. El contacto de fase de
F163 es un contacto de estudio, no un útil adoptado. La especificación de
recepción fija objetivos de suministro,
muestras y criterios, cuya viabilidad y demostración física siguen sin
acreditarse. El diseño de matrices, la capacidad de las herramientas y la
cualificación física del proceso pertenecen a una validación posterior.
El motor, la retención funcional de insertos, el sellado, la hidráulica y
la fatiga no se presentan como resueltos por este diseño de mecanizado.

Los diseños guardados están identificados en la [base CAD](../data/cad/README.md).
El código utilizado para construirlos se conserva en el historial de Git, no
en el conjunto de trabajo. Los cálculos con las mediciones guardadas se ejecutan:

```powershell
& scripts/uv.ps1 run --locked python scripts/calcular_estudio_fabricacion.py
```

Las mediciones de CUL-E-02 se conservan en
`results/definicion-piezas/radios-culata-fusion.json`. Los scripts
`representar_radios_culata.py` y `verificar_suministro_preformas.py` usan
los resultados guardados; no realizan una nueva medición en Fusion.

El [registro de fuentes](../data/fabricacion/fuentes/estudio-fabricacion/fuentes.json)
conserva páginas y pasajes. [Enerpac](https://www.enerpac.com/en-US/resources/education/the-321-locating-principle)
fundamenta localizar, apoyar y sujetar como funciones distintas;
la [guía FIA](https://www.forging.org/Common/Uploaded%20files/Design%20Engineering%20Center/Product%20Design%20Guide%20for%20Forging.pdf)
respalda estudiar reservas según geometría y proceso.
[ISO 16232](https://www.iso.org/standard/70267.html) describe inspección de
partículas, pero no fija los límites de limpieza de estas piezas. Ninguna
de esas fuentes prescribe las hipótesis numéricas elegidas aquí.
