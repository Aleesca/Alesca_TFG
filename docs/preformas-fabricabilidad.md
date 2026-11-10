# Preformas y fabricabilidad de culata y cigüeñal

El [diseño de estudio](diseno-fabricacion-estudio.md) concreta las preformas
nominales PF-CUL-02 y PF-CIG-02, sus reservas y masas, los contactos de
amarre y los objetivos de aceptación. Las referencias por zonas PF-CUL-01
y PF-CIG-01, revisión 1, se conservan abajo como antecedente. Los sólidos
de estudio no son planos liberados de fundición o forja.

La [especificación de suministro y recepción](suministro-preformas.md)
concreta material, estado, modalidad elegida, variaciones, muestras y
criterios propios del caso. No existe suministro físico cualificado.
La [revisión de radios CUL-E-02](diseno-fabricacion-estudio.md#radios-y-llano-de-las-cajas-de-culata)
añade las transiciones y comprueba el llano de las ocho cajas sobre una
copia independiente; las mediciones de CUL-E-01 que siguen son su antecedente.

Los materiales y el alcance siguen los de la
[definición técnica de piezas](definicion-tecnica-piezas.md): culata
AlSi7MgCu0.5 T5 por gravedad y cigüeñal 42CrMo4 recibido +QT, con inducción
localizada en planta. La alternativa T6 continúa sin aprobar. La planta
entrega la culata mecanizada y lavada antes del montaje externo de guías y
asientos. Las [rutas](rutas-fabricacion.md) concretan el orden y los controles
de parada. El diseño de estudio comprueba contactos nominales y cargas
idealizadas; no acredita un útil industrial ni selecciona máquinas,
herramientas comerciales, tiempos o dotaciones.

## Geometría de origen y comprobaciones

El MCP de Fusion se utilizó el 2026-10-26 sobre estos documentos:

| Documento | Revisión abierta / última de nube | Componente | Cuerpo |
|---|---|---|---|
| Culata v2 | 2 / 2 | Culata | Cuerpo1 |
| Ciguenal v1 | 1 / 1 | Ciguenal v1 | Cuerpo1 |

«Culata» nombra el componente; el cuerpo nativo se llama «Cuerpo1». Se
contrastaron todas las caras con la medición previa mediante tipos,
envolventes, áreas y diámetros. Esta correspondencia numérica permite
reutilizar Fxxx en esta revisión, sin certificar identidad BRep, integridad
industrial o aptitud funcional. La culata ya estaba marcada como modificada;
la inspección conservó ese estado y el del cigüeñal, sin editar ni guardar
los diseños. Las revisiones internas de cuerpo y los identificadores de
nube quedan en la [medición](../results/definicion-piezas/fabricabilidad-fusion.json).

La medición de Fusion conserva la geometría y el cribado de conductos. La
[derivación](../scripts/derivar_preformas_fabricabilidad.py) produce
[preformas.json](../results/definicion-piezas/preformas.json), con las zonas,
parámetros sin valor, coordenadas de candidatos y huellas de sus entradas.
La ausencia de un valor se representa con `null`, no con cero.

## Entrega de culata antes de guías y asientos

Los ocho ejes de válvula conservan una inclinación nominal de 8° respecto
de Z. En cada uno, el Ø3,5 es una pared interior que coincide nominalmente
con el vástago del ensamblaje; el Ø12 es el exterior de un saliente. Los
Ø30 de escape y Ø34 de admisión son superficies interiores diferentes de
las bocas laterales de gases. Ninguno de esos diámetros define por sí solo
el alojamiento de un componente externo.

El muestreo de bordes aporta estas extensiones axiales aproximadas. Son
extensiones de caras existentes, **no longitudes útiles de inserción**:

| Familia de cuatro ejes | Pared Ø3,5 | Exterior Ø12 | Pared Ø30/34 |
|---|---|---|---|
| Escape, F693–F696 | 10,384 mm | 10,262 mm | 7,828 mm, Ø30 |
| Admisión, F697–F700 | 10,703 mm | 11,237 mm | 1,397 mm, Ø34 |

Se tomaron 129 puntos interiores por arista y sus vértices. No se calculó
una cota límite certificada por este muestreo. En los ocho ejes, la cara
plana perpendicular compartida por Ø3,5 y Ø12 pertenece al extremo del
saliente: F722, F655, F641 y F725 en escape; F715, F714, F707 y F731 en
admisión. No se encontraron caras planas directamente adyacentes a las
ocho paredes Ø30/34. Esto impide adoptar aquellos planos como fondos de
cajas de asiento; no prueba que no existan otras superficies de apoyo
cónicas o de otra forma.

La [adyacencia de las ocho paredes de cámara](../results/definicion-piezas/entrega-culata-fusion.json) identifica en cada una una transición tórica y una superficie cónica de cámara. El contacto topológico con el cono no lo convierte en fondo de caja ni acredita una interfaz con el inserto.

**CUL-E-01, revisión geométrica 2:** la [copia de entrega](../data/cad/entrega/culata-entrega.f3d) contiene ocho alojamientos nuevos de guía y ocho cajas de asiento con fondo plano anular. Los ejes conservan su posición e inclinación. El exterior Ø12 permanece y los ocho tramos Ø3,5 se sustituyen por paredes nuevas del alojamiento.

La [comprobación en Fusion](../results/definicion-piezas/revision-culata-diseno.json) verifica un único sólido cerrado, ocho paredes nuevas coaxiales y ocho fondos con dos lazos. Antes del corte, el anillo completo de cada fondo se intersecta con el cuerpo: Fusion devuelve toda su área. Después del corte se comprueba que la cara de fondo existe en el sólido revisado. Los cilindros de guía solo cruzan su pared original, el extremo del saliente y la transición al conducto; las cajas solo afectan a su pared de cámara y sus superficies adyacentes.

| Geometría de estudio | Escape, cuatro ejes | Admisión, cuatro ejes |
|---|---|---|
| Diámetro de alojamiento de guía | Ø6 mm | Ø6 mm |
| Diámetro de caja de asiento | Ø31 mm | Ø35 mm |
| Plano de fondo: punto YZ en coordenadas nativas | (25,859; 10,655) mm | (−23,701; 6,080) mm |
| Ancho radial del anillo comprobado | 0,5 mm | 0,5 mm |

Estos valores materializan las superficies como **cotas de estudio**, sin selección de guía o inserto comercial, ajuste, retención ni aprobación de pared. La coordenada X de cada fondo es la de su eje. Los planos son perpendiculares a los ejes correspondientes; las coordenadas no son referencias de inspección aprobadas. No se asigna una longitud útil de inserción a partir de las extensiones antiguas de cara.

El alojamiento Ø6 está en el saliente de guía, separado axialmente del fondo de asiento. El anillo de apoyo pertenece a la caja, alrededor de la abertura hacia la cámara; ambos elementos conservan el eje de válvula. En CUL-E-02, la cara cilíndrica del alojamiento mide 11,424 mm en escape y 11,847 mm en admisión, y la de la caja 5,641 mm y 1,048 mm. Esas cifras están en el diseño de estudio. No son longitud de guía ni profundidad de inserto.

El [alcance por superficies y contornos](../results/definicion-piezas/alcance-culata-entrega.json) propone terminar los planos laterales F004/F251 de las bocas de gases y las catorce caras parciales Ø11 de distribución. Los contornos y paredes sin función demostrada quedan excluidos del mecanizado de entrega; las cavidades conservan su geometría sin atribuirles un circuito. Ningún cilindro liso se convierte en rosca. La instalación de guías/asientos y sus acabados funcionales continúa fuera de planta.

| Interfaz | Parámetros que debe contener la revisión del cuerpo | Dato que falta y responsable de aportarlo |
|---|---|---|
| Guía–cuerpo | Diámetro, forma, posición, orientación y Ra ≤0,8 µm del estudio. La cara cilíndrica mide 11,424 mm en escape y 11,847 mm en admisión. No se asigna longitud útil de inserción. | Autor y responsable del montaje externo: plano de guía, diámetro exterior, material, retención y condición de instalación. |
| Asiento–cuerpo | Diámetros de caja, fondo y Ra ≤0,8 µm del estudio. La cara cilíndrica mide 5,641 mm en escape y 1,048 mm en admisión. No se asigna la profundidad del inserto. | Autor y responsable del montaje externo: plano/material del inserto, retención y acabado posterior. |
| Saliente de guía | No se adopta espesor mínimo. La relación `(12 − D)/2` no dimensiona la pared. | Autor: comprobación de resistencia y temperatura, si se emprende; fundición: variación local de geometría. |
| Referencias y entrega | Elementos físicos de referencia, identificación de revisión/lote, controles dimensionales y criterio de limpieza. | Autor y receptor externo: plano de interfaces y acuerdo de aceptación. |

En una sección ideal coaxial que conserve el exterior Ø12, la pared radial
sería `(12 − D_alojamiento)/2`. La relación sirve para comprobar una guía
propuesta; no dimensiona la pared ni autoriza abrir Ø12. La coincidencia
Ø3,5 con el vástago tampoco acredita holgura. No se eligen insertos
comerciales ni se asignan ajustes sin esas interfaces.

El boletín AERA *Valve Seat Press Fit Installation Guidelines*, p. 1,
relaciona la caja del asiento con la guía y exige limpieza antes del
montaje. Es una orientación de reparación/instalación, con límites
declarados, no una prescripción OEM para este cuerpo. Se usa para
identificar características de interfaz; no se trasladan sus interferencias.
La procedencia está en el [registro de fuentes](../data/fabricacion/fuentes/preformas-fabricabilidad/fuentes.json).

## Conductos del cigüeñal

Las cuatro comunicaciones conservan las parejas de apoyo y muñequilla
identificadas en la ficha. En cada conjunto hay dos ejes terminales
paralelos y otro inclinado 40° respecto de ellos. Los ejes inclinados
cortan las prolongaciones de los terminales dentro de la precisión
computacional; esa intersección no proporciona por sí sola accesos de
taladrado. El CAD contiene transiciones tóricas o NURBS, que un cilindro
recto no reproduce.

Se comprueba **P-CIG-5-A**: sustituir cada recorrido curvo por un cilindro recto
entre dos puntos calculados sobre las bocas actuales. Cada punto es la
intersección del eje cilíndrico terminal con el cilindro del muñón,
escogiendo la raíz próxima a la arista de boca; no es un centroide de área.
Las coordenadas están en mm, en el componente nativo del cigüeñal:

| Candidato A | Apoyo → muñequilla | Punto de apoyo XYZ | Punto de muñequilla XYZ | Longitud entre puntos | Cara incidental |
|---|---|---|---|---|---|
| 1 | F095 → F103 | (−112,60; 0; 32) | (−184; 0; 74) | 82,837 mm | F097 |
| 2 | F111 → F125 | (−241; 0; 32) | (−298; 0; −14) | 73,246 mm | F119 |
| 3 | F139 → F147 | (−355; 0; 32) | (−412; 0; −14) | 73,246 mm | F038 |
| 4 | F155 → F163 | (−469; 0; 32) | (−526; 0; 74) | 70,803 mm | F157 |

El diámetro de comparación es Ø5, heredado del modelo y sin dimensionado
hidráulico. Cambia la dirección de entrada y salida y, por tanto, la huella
de la boca sobre cada muñón. Se conserva la intención de comunicar cada
pareja, **no una interfaz de boca completa validada**. No se conecta F174
ni se unen entre sí los cuatro conjuntos. La propuesta sustituiría los
recorridos originales; no consiste en añadir estos cilindros conservando
las galerías curvas.

El cribado utiliza 17 rayos paralelos por candidato: uno central y 16
repartidos sobre r = 2,5 mm. Se repite con tolerancias de consulta de
0,0001 y 0,001 mm, exige impactos en el rayo central y conserva la unión de
caras detectadas. Estos umbrales no son tolerancias de fabricación. **Los
cuatro candidatos A se rechazan:** cruzan las caras incidentales indicadas
entre los extremos, ajenas a las galerías y a los dos muñones de cada pareja.
No se puede sustituir cada recorrido por ese único cilindro manteniendo
solo las dos bocas previstas.

La API devuelve solo el primer impacto por cara. El cribado discreto no
certifica contención continua o espesor mínimo. No se usa la clasificación
«fuera del material» dentro de una galería actual como prueba de una salida
libre al exterior.

**P-CIG-5-B, estudio inicial no adoptado como entrega:** tres cilindros rectos Ø5 de comparación
sobre las prolongaciones de los ejes terminales e intermedio ya medidos,
unidos en las intersecciones de sus ejes. Los nudos pueden quedar fuera de
las caras cilíndricas finitas originales: en B-1, el primero queda en
z = −21,091 mm. Ese trazado retiraría material adicional; no lee una unión
ya representada. Sustituiría las curvas, sin conservar las galerías originales. Los
tramos entre boca–intersección–intersección–boca tienen estas longitudes:

| Conjunto B | Tramo desde apoyo | Tramo intermedio | Tramo hasta muñequilla | Primeras caras ajenas al propio conducto al prolongar el eje intermedio por cada extremo |
|---|---|---|---|---|
| 1 | 53,091 mm | 111,079 mm | 10,000 mm | F095 / F103 |
| 2 | 29,040 mm | 88,676 mm | 50,970 mm | F073 (otra galería) / F125 |
| 3 | 29,040 mm | 88,676 mm | 50,970 mm | F129 / F147 |
| 4 | 52,970 mm | 88,676 mm | 27,040 mm | F155 / F014 |

Los segmentos B no presentan caras incidentales en el cribado. En los
conjuntos 2 y 3 hay discrepancias entre listas de caras con las dos
tolerancias, registradas por rayo; se conserva su unión y no se declara
robustez completa del cribado. La prolongación del eje intermedio se ha
consultado desde cada intersección hacia fuera para localizar la primera
cara ajena a las galerías. Las coordenadas y extensiones están en la traza.
Son impactos **solo sobre el eje**, no accesos acreditados desde el
exterior: no se comprueban el volumen de entrada, la trayectoria completa
o el cierre. Solo se exceptúan del cribado las paredes del propio conjunto;
las de una galería vecina se consideran incidentales.

Un [sondeo adicional desde fuera](../results/definicion-piezas/accesos-ciguenal-fusion.json) examina las prolongaciones hacia F129 en B-3 y hacia F014 en B-4, con un rayo central y 16 en un radio de 2,5 mm, a dos tolerancias de consulta. Los 17 primeros impactos corresponden a F129 en B-3 y a F014 en B-4. En B-4, tres rayos alcanzan además F164 entre F014 y el nudo: es una transición tórica adyacente a la muñequilla F163. Por ello no se admite esa prolongación como acceso resuelto. En B-3, los impactos adicionales registrados pertenecen a paredes de su propia galería original; esto tampoco demuestra contención continua, acceso de herramienta ni posibilidad de cierre. El sondeo se ha hecho sobre el sólido original con sus galerías curvas, no sobre un sólido con los recorridos sustituidos.

P-CIG-5-B sobre los ejes medidos no se adopta. En B-1 la prolongación sale
por F095 y F103. En B-2 un sentido alcanza F073, toro de otra galería del
sólido sin rellenar, y el otro alcanza la muñequilla F125. En B-4 el centro
del haz llega a F014 y tres rayos a F164, toro de acuerdo de F163, así que
esa boca no es única. El impacto de B-3 en F129 no acredita el disco Ø5 ni
la contención. Estos límites corresponden al sólido original con galerías curvas. La revisión siguiente cambia los ejes de taladrado y se comprueba sobre una copia con las galerías rellenadas.

### Revisión geométrica 2 del cigüeñal

La [copia de entrega](../data/cad/entrega/ciguenal-entrega.f3d) sustituye las cuatro galerías curvas por **cuatro redes separadas de dos taladros ciegos intersectantes**, Ø5 de comparación. Cada taladro se realiza desde una boca funcional de su pareja. La unión se sitúa dentro del brazo y se sobrepasa 5 mm sobre cada eje para producir un solape finito. Esta disposición elimina el tramo intermedio independiente, la perforación auxiliar y su cierre.

| Red | Pareja, caras de la referencia original | Nudo XYZ, mm | Ángulo circunferencial de las bocas |
|---|---|---|---|
| 1 | F095 → F103 | (−134; 0; 20) | 45° |
| 2 | F111 → F125 | (−248; 0; −20) | 135° |
| 3 | F139 → F147 | (−372; 0; −20) | 225° |
| 4 | F155 → F163 | (−476; 0; 20) | 45° |

El ángulo se mide en YZ desde +Z hacia +Y, alrededor del eje X de cada muñón. Los puntos exactos de boca, direcciones y extremos cilíndricos están en la [traza de diseño](../results/definicion-piezas/revision-ciguenal-diseno.json). Se conservan las parejas, pero cambian la posición circunferencial y la huella de las bocas; su interacción con el cojinete y la alimentación exige validación funcional.

La comprobación utiliza el sólido curado, con F070–F093 eliminadas y rellenadas mediante curación de caras. Esa base tiene 152 caras, un único volumen sólido y ningún cilindro Ø5 de las galerías antiguas. Se contrastan tipos y envolventes de las caras exteriores con la referencia. F164 y los restantes acuerdos exteriores se conservan.

Para cada cilindro completo, la intersección booleana con cada cara del cuerpo detecta únicamente la boca de su muñón. La porción exterior es única y se limita a la entrada. Los dos cilindros de cada red tienen intersección sólida de volumen positivo; las redes tienen intersección vacía entre sí. La sustracción de las cuatro redes deja un sólido cerrado de 176 caras. Los ocho ejes de taladrado generan dieciséis caras cilíndricas por las particiones de las intersecciones; no son dieciséis taladros.

En el sólido revisado, cada uno de los ocho muñones de esas parejas tiene un solo lazo interior de boca, cerrado por una arista. F174 no tiene lazo interior nuevo. Esta comprobación topológica se conserva en la traza junto con las comprobaciones de los cilindros.

También se comprueba una aproximación cilíndrica libre de 95 mm, entre 100 y 5 mm antes del punto de boca, con el mismo Ø5. Esta comprobación no incluye portaherramientas, dimensiones de máquina ni una longitud de herramienta seleccionada. La búsqueda usa puntos para cribar candidatos; la aceptación geométrica descrita se realiza con booleanos de los cilindros completos.

El Ø5 conserva su condición de comparación. Los fondos planos representados son los del modelo de estudio; la forma real de fondo y la profundidad de trabajo dependen del proceso y deben comprobarse de nuevo si cambian. En el sólido saneado, la distancia del nudo a la cara más próxima es 10,00 mm en las redes 1, 2 y 4 y 2,00 mm en la red 3. Es una medida del sólido, no un espesor mínimo aprobado. Siguen fuera el dimensionado hidráulico, la alimentación, las pérdidas, la fatiga y el efecto de las bocas tras inducción. El desbarbado, la limpieza y la inspección de una pieza física tampoco están acreditados. Esta revisión aporta una geometría de comunicaciones y acceso; no libera el cigüeñal para fabricación.

FEUER powertrain documenta el taladrado de galerías de aceite en cigüeñales
en *Production → Drilling*. Respalda estudiar una geometría recta producible
por taladrado; no demuestra que lo sean los candidatos del caso en 42CrMo4 +QT.
El estudio experimental de J-STAGE, pp. 155–160, respalda atender a las
rebabas de intersección sin transferir resultados de sus probetas al caso.
Ambos originales y pasajes están en el registro de fuentes.

La longitud tabulada no es profundidad de trabajo, longitud de herramienta
ni tiempo de fabricación. El cigüeñal de referencia no se ha modificado.

## Preformas de referencia y superficies

Esta sección conserva las referencias por zonas de revisión 1. Para las
entradas, reservas, sólidos y masas adoptados en el estudio, usar
[PF-CUL-02 y PF-CIG-02](diseno-fabricacion-estudio.md#preformas-nominales).
Para el cigüeñal se adopta P-CIG-5-C de estudio, con puntas y envolventes
de error comprobadas; P-CIG-5-B, revisión geométrica 2, queda como antecedente.
En culata, CUL-E-01, revisión geométrica 2, sigue siendo la copia de entrega.
CUL-E-02 es el cuerpo de estudio de los alojamientos y las cajas. El inserto
conjugado no forma parte de ese sólido.

Las referencias siguientes son definiciones por zonas para preparar el
plano de suministro. No son los sólidos de estudio PF-CUL-02 y PF-CIG-02.
Las caras finales sitúan las zonas del acuerdo con el proveedor.

| Referencia | Entrada vigente | Definición geométrica propuesta | Evidencia que el nominal de estudio no contiene |
|---|---|---|---|
| PF-CUL-01, rev. 1 | Fundición por gravedad AlSi7MgCu0.5 T5 del proveedor. | Contorno colado con reservas locales en caras e interfaces mecanizadas; cavidades de fundición identificadas y alojamientos según CUL-E-01, revisión geométrica 2. | El sólido de estudio es PF-CUL-02. Siguen fuera el acuerdo de propiedades T5, los certificados, las piezas y los END. El conjugado y el molde no se diseñan aquí. |
| PF-CIG-01, rev. 1 | Forjado 42CrMo4 +QT del proveedor. | Contorno de brazos/contrapesos y reservas diferenciadas en muñones, brida y extremo. Se propone recibir macizas las zonas de conductos y fijaciones que se crearán en planta. | El sólido de estudio es PF-CIG-02. Siguen fuera el acuerdo de propiedades de núcleo, los certificados, las piezas y los END. La matriz no se diseña aquí. |

La forja en matriz es una posibilidad por estudiar, no una modalidad
adoptada. UNE-EN 10250-3 es de forja libre y no se convierte en norma de
suministro de matriz. El plano de recepción debe identificar también qué
superficies permanecen de forja y su integridad aceptable.

| Pieza y zona | Superficie recibida propuesta | Transformación y entrega | Fundamento necesario para el sobrematerial local |
|---|---|---|---|
| Culata CUL-1, caras | Caras coladas con reserva individual. | Planos de unión inferior y cierres superiores. | Variación de moldeo, referencias, estabilidad de T5 y requisitos de sellado de los conjugados. |
| Culata CUL-2, guías/asientos | Salientes y material alrededor de los ejes ya fijados; macizo o prenúcleo sin decidir. | Ocho alojamientos y ocho cajas de CUL-E-02, con sus radios, su llano y la longitud axial de la cara cilíndrica. El Ø12 exterior se conserva. El inserto no entra en este sólido. | La pared residual no tiene mínimo adoptado. La retención del inserto y el desplazamiento de machos, si existen, quedan fuera del mecanizado del cuerpo. |
| Culata CUL-3/CUL-6, cavidades | Paredes coladas solo donde lo especifique el plano de fundición. | Conservar esas paredes; definir aparte qué bocas se mecanizan y la aceptación de circuitos. | Plano de machos, identificación de circuitos, espesores y posición. No imponer stock en todas las paredes internas. |
| Culata CUL-4, distribución | Reserva local en futuros apoyos. | Catorce superficies parciales identificadas; alojamiento completo condicionado a sus cierres. | Conjugados y geometría completa; Ø11 parcial no es un apoyo completo aceptado. |
| Culata CUL-5, fijaciones | Zonas macizas o prenucleadas según suministro pendiente. | Fijaciones, centradores y conexiones con función definida. | Tipo de unión, tamaños, posición y eventual prenúcleo; las caras lisas no definen roscas. |
| Cigüeñal CIG-1/CIG-2 | Reservas radiales y axiales distintas por apoyo/muñequilla. | Mecanizado, inducción localizada y acabado posterior. | La reserva de rectificado del estudio es 0,30±0,05 mm y el objetivo de capa es d450 final ≥2,0 mm con 54–58 HRC. La variación real de forja y la capa medida de una pieza siguen fuera. La receta no forma parte de este diseño. |
| Cigüeñal CIG-3/CIG-4 | Reservas por cara y diámetro de brida/extremo. | Interfaces de unión y fijaciones. | Centrados, transmisión de par y cotas útiles, además de variación de forja/+QT. |
| Cigüeñal CIG-5 | Propuesta de zonas macizas. | Cuatro redes de dos taladros según P-CIG-5-C de estudio. P-CIG-5-B, revisión geométrica 2, queda como antecedente de la copia de entrega. | La distancia del nudo a la cara más próxima está medida: 10,00 mm y 2,00 mm. No se adopta espesor mínimo. Hidráulica y fatiga siguen fuera. Ø5 de comparación, sin sobrematerial asignado. |
| Cigüeñal CIG-6 | El nominal de estudio conserva el contorno de brazos y contrapesos. El plano de matriz no existe. | Mantener las superficies autorizadas. La corrección de desequilibrio es de proceso y no es una recuperación de calidad. | Flujo de fibra, radios de matriz y fatiga siguen fuera. No se adopta un catálogo de zonas de defecto. |

Para los laterales de culata se adopta en el estudio una preforma con los
rebajes R6 y conductos conformados de fundición y reserva localizada en los
planos de junta. Esta definición sustituye la hipótesis lateral de PF-CUL-02
para estimar la ruta; las reservas de las otras zonas se conservan. Su alcance
y tolerancias están en el [suministro de estudio](suministro-preformas.md#definición-lateral-adoptada-para-la-culata).
PF-CUL-02 sigue siendo el sólido de referencia de los cálculos anteriores;
la variante dispone de [STEP propio](../data/cad/estudio/preforma-culata-laterales.step)
y [comprobación de contención y acceso](../data/fabricacion/comprobacion-desahogo-lateral-culata.json).
La [ruta](rutas-fabricacion.md#culata)
incluye el desahogo local del extremo. El diseño de coquilla y machos pertenece
a la fabricación de la preforma, fuera del alcance de esta planta y del TFG.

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

## Condiciones para una validación industrial

Se conserva T5 como decisión de culata. Los objetivos de compra del estudio están en el suministro de preformas. La equivalencia exacta con un grado EN, el ciclo y las propiedades de una pieza real siguen sin acuerdo de suministro; los mínimos T6 no se asignan a T5. La reproducción secundaria de un manual BMW archivada durante la búsqueda no se usa como justificación nueva de propiedades o dimensiones. En el cigüeñal, la modalidad de forja y el lote +QT tampoco están cualificados. Eso no deja el nominal sin definir.

| Qué queda fuera del nominal | Situación | Responsable |
|---|---|---|
| Componentes conjugados de culata | Planos de guía, asiento, bloque/junta y cierres; referencias y retención. | Autor y responsable del montaje externo. |
| Suministro de culata | El objetivo de compra está definido. Faltan el acuerdo, los certificados, las piezas y los END. | Autor y fundición. |
| Suministro de cigüeñal | El objetivo de compra está definido. Faltan el acuerdo de núcleo, los certificados, las piezas y los END. | Autor y forjador. |
| Conductos de sustitución | Geometría de cuatro redes modelada. La distancia a la cara más próxima es medida del sólido y no es espesor mínimo. Hidráulica, fatiga y limpieza de una pieza siguen fuera. | Autor y especialistas de diseño/proceso. |
| Aceptación de entrega | Los objetivos de textura, inducción, limpieza y equilibrado ya están en el diseño de estudio. Falta la evidencia física y el acuerdo de protección. | Autor, proveedor y receptor de cada etapa. |

La condición de suministro debe acordar identificación y documentos de lote. No se adopta un catálogo de defectos. Los objetivos de Ra, dureza y capa del estudio están en su documento dueño; esta sección no los convierte en normas de suministro ni en resultados de un lote. No se impone certificado 3.1, presión de ensayo ni interferencia. Las referencias descriptivas A/B/C de las fichas no se convierten en datums de aceptación por esta revisión.

Las masas y volúmenes de entrada del estudio se calculan sobre sus sólidos
nominales separados. No se atribuyen a un suministro real. Las masas
nominales de los cuerpos originales conservan su alcance.

## Consulta de CoroPlus

Se abrió desde Fusion el comando **Configuración de integración de
CoroPlus®**, con Tool Library habilitada. El usuario completó el inicio de
sesión; el acceso a Tool Library se comprobó también en el navegador
integrado. La inspección del catálogo y de ToolGuide se limita a su
información y alcance: no libera la preforma ni valida los conductos.

En ToolGuide, con **Nacional → UNE**, la búsqueda `42CrMo4` devuelve
F.8232-42CrMo4 en variantes nominales de **311 HB y 230 HB**, además de
F.8332-AM42CrMo4. La existencia de dos durezas confirma que el nombre de
material no basta para elegir la condición del lote. Ninguna se adopta
como dureza del suministro +QT. Con la cadena `AlSi7`, los filtros UNE y
EU no mostraron filas en las vistas consultadas; esto no acredita ausencia
exhaustiva del material ni una equivalencia metalúrgica.

Las observaciones y su evidencia se conservan en
[coroplus-preformas.json](../data/fabricacion/fuentes/preformas-fabricabilidad/coroplus-preformas.json).
Tool Library ofrece catálogo y montajes para CAM; estos datos no sustituyen
los planos de insertos, los grados de sobrematerial o las propiedades
garantizadas. No se han creado montajes ni seleccionado herramientas.
