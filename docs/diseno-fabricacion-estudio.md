# Diseño de estudio de preformas y accesos

El caso se concreta como **diseño nominal de estudio para el TFG**, por
decisión del usuario. Las reservas de esta nota son hipótesis elegidas para
modelar la entrada y comprobar el acceso. No son datos de un proveedor,
resultados de ensayos ni una liberación industrial. Se mantienen la culata
AlSi7MgCu0.5 T5, el cigüeñal 42CrMo4 recibido +QT, la inducción en planta y
el montaje externo de guías y asientos.

Los [resultados geométricos](../results/definicion-piezas/estudio-fabricacion-fusion.json)
conservan las comprobaciones y huellas. Esta nota no calcula reacciones ni
bandas de aceptación.

## Preformas nominales

Se adoptan PF-CUL-02 y PF-CIG-02. Son sólidos de entrada para el estudio del
mecanizado, no planos de molde, machos, matriz ni suministro contratado.
Las superficies que no se mecanizan conservan el nominal de referencia;
esta idealización no demuestra salidas, llenado, fibra, integridad ni
variación real de fundición o forja. No se escala el cuerpo completo.

| Zona | Entrada nominal elegida | Reserva o transformación |
| --- | --- | --- |
| Culata, inferior y cierres | z = −3 y 83,559146 mm | 3 mm normales a cada plano de entrega |
| Culata, laterales de gases | y = ±92 mm | 2 mm por lateral hasta ±90 mm; conservar paredes de conductos |
| Culata, guías | Prenúcleos coaxiales Ø3 mm | Mecanizar a Ø6; exterior Ø12 conservado |
| Culata, asientos | Cámaras Ø30/34 de la referencia | Cajas Ø31/35 y fondos modelados. La reserva radial de 0,5 mm es la semidiferencia de esos diámetros de estudio; las cámaras no se desplazan en la preforma |
| Culata, distribución | Catorce superficies parciales Ø9 | Reserva radial de 1 mm hasta las catorce caras Ø11 |
| Cigüeñal, apoyos y muñequillas | Ø69 y Ø65 | Reserva radial de 2,5 mm hasta Ø64/60 |
| Cigüeñal, brida y extremo | Ø156/36; extremos x = −659,7 y 73 mm | 2 mm radiales y 3 mm por cara extrema |
| Cigüeñal, comunicaciones y fijaciones | Zonas macizas | Crear cuatro redes y los diez taladros lisos de brida; no inferir roscas |

Fusion comprueba un sólido por preforma, contención completa de la entrega
y diferencia booleana de material positivo. Los STEP se reimportan y se
comparan en ambos sentidos. Los F3D y STEP están en
[data/cad/estudio](../data/cad/estudio/).

| Magnitud nominal | Culata | Cigüeñal P-CIG-5-C |
| --- | --- | --- |
| Volumen de preforma | 5.882,17 cm³ | 3.886,23 cm³ |
| Volumen de la pieza comparada | 5.336,03 cm³ | 3.552,03 cm³, sólido P-CIG-5-C |
| Volumen retirado, booleano | 546,14 cm³ | 334,20 cm³ |
| Masa nominal de entrada | 15,65 kg | 30,31 kg |
| Masa nominal de la pieza comparada | 14,19 kg | 27,71 kg |

Las masas usan 2.660 y 7.800 kg/m³ como hipótesis de densidad; no son masas
máximas de lote. En el cigüeñal, `volumen_entrega_cm3` es el sólido
P-CIG-5-C. El balance anterior contra Cigüeñal entrega v3 queda en
`balance_contra_entrega_v3`: 3.552,28 cm³ de entrega y 333,95 cm³
retirados, también con la preforma conteniendo la entrega. La precisión
de propiedades solicitada y devuelta por Fusion es VeryHigh; el pequeño
residuo del balance está dentro del margen numérico documentado de la API.
No se actualizan las masas históricas de los cuerpos originales ni se usan
estos valores para dimensionar manutención. La contención booleana acredita
el nominal; no acredita todos los brutos de una población variable.

## Lugares de contacto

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

Fusion acepta cada disco Ø12 solo si la normal exterior medida en el
centroide coincide con el cierre y la zapata de 20 mm no corta el sólido.
`Plane.normal` puede apuntar al material: el fondo de la preforma, en
z = −3 mm, tiene normal de plano +Z y normal de cara −Z. En el primer
amarre el contrapunto queda en (−319,294; 0,662; −3) mm. En guías y cajas
queda en (−319,282; 0,675; 0) mm, también con normal −Z. En los otros
cuatro montajes la normal medida es +Z.

En cigüeñal se fijan dos V de 90° sobre los apoyos exteriores, en
x = −610 y −110 mm; la cara de brida fija X y la muñequilla próxima a ella,
F163 en la referencia original, fija la fase. Su contacto está en
(−526; 30; 44) mm. El primer amarre usa las superficies correspondientes
de la preforma nominal; los extremos preparados permiten mecanizar los
apoyos antes de transferir a los V. Los diez taladros de brida no se usan
como centradores.

Cada flanco guarda la normal medida, una generatriz útil de 36,00 mm y
una zapata exterior que no corta el sólido. La normal medida coincide con
la hipótesis de la V, el tope axial es −X y la fase es +Y. El cierre
añade dos zapatas en la corona, normal medida +Z y la misma generatriz;
un disco Ø12 en (−548,500; 0; −27,462) mm, normal medida +X; y la fase
opuesta, normal medida −Y y generatriz de 30,00 mm. Esta comprobación no
calcula reacciones ni acredita la rigidez del útil.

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
Ese alargue es del modelo de la envolvente.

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
Se usan las dos orientaciones de 8°. El radio de esquina de 0,10 mm y el
llano de 0,40 mm siguen siendo hipótesis de inspección; Fusion no los mide.

La traza enumera bolsillos radiales de corrección que no cortan las
envolventes. No se retira material del CAD de entrega por una corrección
que no se ha medido.

## Alcance de esta comprobación

Quedan definidos los nominales de entrada, la contención, los lugares de
contacto y las estaciones de portaherramientas. No se calculan reacciones,
presupuestos de reserva ni bandas de aceptación. El diseño constructivo de
matrices y útiles queda fuera.

Para reconstruir el CAD, ejecutar
[fusion_estudio_fabricacion.py](../scripts/fusion_estudio_fabricacion.py)
mediante el MCP de Fusion con escritura y los documentos originales y de
entrega abiertos. Solo se sustituyen sus documentos de estudio sin guardar;
los documentos fuente conservan su estado.
