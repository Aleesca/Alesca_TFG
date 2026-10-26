# Rutas preliminares de culata y cigüeñal

Estas rutas desarrollan los bloques de la [organización espacial](distribucion-planta.md).
Son recorridos funcionales candidatos, sin tiempos, dotación de equipos,
capacidades de espera ni dimensiones de puestos. Cada bloque puede contener
varias operaciones y amarres; una flecha no representa un transportador elegido.

## Base del caso

La [frontera de trabajo](frontera-de-trabajo.md) mantiene el mecanizado y el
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
[producción preliminar](../data/emplazamiento/produccion-preliminar.json).
Ese archivo registra una línea final dedicada de lavado individual para
culata y otra por lotes para cigüeñal. No se transfieren aquí sus referencias
de máquinas como equipos seleccionados ni sus hipótesis como capacidad probada.

**Estado de las secuencias:** se conservan las funciones aceptadas. Se fija
el siguiente orden de estudio de superficies, transferencias de amarre y
controles de parada para CUL-E-01, revisión geométrica 2, y P-CIG-5-C de
estudio. El [diseño de estudio](diseno-fabricacion-estudio.md) define
PF-CUL-02/PF-CIG-02, contactos nominales de útil, cargas y límites numéricos
de control, con sus comprobaciones. La cualificación industrial y la
conformidad de piezas físicas no se deducen de esos cálculos.
El desglose siguiente relaciona cada operación candidata con las zonas de
[PF-CUL-01 y PF-CIG-01](preformas-fabricabilidad.md#preformas-de-referencia-y-superficies)
o con una función de la ruta. Las tablas de secuencia concretan la precedencia
dentro de CUL-01 y CIG-01/CIG-02. Las superficies de amarre se concretan en
contactos de estudio; no son útiles comerciales seleccionados. Las columnas
de datos pendientes describen la validación industrial de cada función:
los objetivos del estudio están en su documento dueño. Una operación
situada y calculada no acredita una pieza fabricada conforme.

## Culata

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
    J -. Recuperación autorizada .-> U[Punto de reincorporación y controles por definir]
    J -. Aceptación documentada sin recuperación .-> B
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

Los controles intermedios que se definan dentro de CUL-01 pueden derivar
material a retención antes del lavado; el diagrama no impone esperar al final
para detectar una desviación. El retorno discontinuo representa una posibilidad
sujeta a decisión, sin tasa de recuperación ni autorización automática.

| Bloque o interfaz | Operaciones candidatas y precedencia | Control o dato pendiente |
| --- | --- | --- |
| Recepción y preformas | Identificar lote, material, condición de entrega y estado; abastecer solo material liberado | Criterios de aceptación de la preforma, documentación de proveedor y características que se verifican a la recepción |
| CUL-01 · referencias y caras | Plano de unión inferior → caras de cierre superior de CUL-1, con la transferencia de amarre indicada abajo | Contactos sobre la fundición, reservas, posición, planitud y textura por definir |
| CUL-01 · bocas y cavidades | Terminar los planos laterales F004/F251 de las ocho bocas de gases CUL-3; conservar las paredes de los conductos. Las cavidades CUL-6 sin función acreditada quedan fuera del mecanizado de entrega | Interfaz de colectores/juntas, referencias, dimensiones y aceptación. Identificar los circuitos CUL-6 antes de asignarles mecanizado o ensayo |
| CUL-01 · distribución | Acabar únicamente las catorce caras parciales Ø11 identificadas de CUL-4 | Cierres conjugados, textura y control; las superficies parciales no constituyen un apoyo cerrado |
| CUL-01 · fijaciones | Excluir del mecanizado de entrega los contornos sin función acreditada del inventario de CUL-5/CUL-6 | Definir función, unión y dimensiones antes de añadir una operación; un cilindro liso no acredita una rosca |
| CUL-01 · guías y asientos | Después de distribución: alojamiento de guía → caja y fondo anular del mismo eje, para los ocho conjuntos de CUL-E-01, revisión geométrica 2 | Ø6/Ø31/Ø35 son cotas de estudio. Dimensiones conjugadas, ajustes, longitudes útiles, retención, pared admisible, textura y aceptación pendientes; se conserva el exterior Ø12 |
| CUL-02 | Desbarbar las zonas mecanizadas y accesibles, incluidas las bocas y pasos CUL-3/CUL-5/CUL-6 que correspondan, después de producir las rebabas | Acceso, características críticas y comprobación de rebabas, en particular interiores; puede integrarse en mecanizado o lavado si se demuestra compatible, sin crear otra estación por defecto |
| CUL-03 | Tras las operaciones que generen contaminación: lavado individual final → aclarado → secado, incluida la limpieza de pasos y cavidades CUL-3/CUL-5/CUL-6 que exija la entrega | Especificación de limpieza y secado, acceso a las zonas interiores y método de verificación, útil y equipo compatible; lavados intermedios solo si el proceso los necesita |
| CUL-04 | Comprobar los requisitos de entrega definidos para las zonas anteriores y la limpieza → identificar y liberar el cuerpo | Plan de control dimensional y de limpieza y valores de aceptación; si se requiere estanqueidad, definir superficies de sellado, prueba y medios antes de añadir estación |
| Salida | Proteger, almacenar por estado y preparar expedición o futura entrega | Conservación, embalaje, identificación y condición de entrega a la etapa externa que instalará asientos y guías |

Una comprobación de estanqueidad no se da por definida por aparecer en una
línea industrial de referencia. Tampoco se añaden mecanizados posteriores
al montaje de asientos y guías dentro de esta planta: esa instalación está
fuera de su frontera y su interfaz de entrega sigue por especificar.
La geometría de entrega de la culata incorpora ocho alojamientos nuevos de
guía y ocho cajas de asiento con fondo anular, según la revisión geométrica 2.
Los objetivos de inspección del cuerpo se fijan en el diseño de estudio.
El ajuste funcional y la retención de los componentes externos quedan
fuera de este cierre; no se libera una pieza por su geometría CAD nominal.

### Secuencia de CUL-01 y transferencia de referencias

Se propone obtener primero el plano inferior para reutilizarlo en los
amarres siguientes; después se terminan cierres, laterales, distribución y
conjuntos de alojamiento–caja. Este orden organiza el estudio del proceso;
el CAD no demuestra que sea el único orden posible ni el óptimo.

| Paso | Superficie y precedencia | Amarre candidato y transferencia al paso siguiente | Control que detiene el avance |
| --- | --- | --- | --- |
| 1 | Plano de unión inferior CUL-1 | Sujetar sobre zonas exteriores de fundición correspondientes a la parte superior y laterales, dejando libre el plano inferior. Los contactos iniciales dependen del plano de suministro. Transferir al plano inferior obtenido | Comprobar continuidad de las zonas de apoyo, planitud y textura del plano inferior y su aptitud como referencia de proceso antes de invertir |
| 2 | Caras de cierre superiores CUL-1 | Apoyar en zonas continuas del plano inferior, con tope longitudinal en una cara exterior de extremo y orientación lateral sobre el exterior aún sin terminar. Mantener el plano inferior como referencia para los laterales | Comprobar posición y orientación de los cierres respecto del plano inferior, planitud por zona y repetibilidad de la referencia al reamarrar |
| 3 | Plano de bocas correspondiente a F004 → plano correspondiente a F251 de la referencia original | Orientar el útil desde el plano inferior y el extremo; liberar cada lateral para su mecanizado. Tras terminar el primero, reutilizarlo como referencia lateral para el segundo, sin apoyar sobre las bocas. Después, conservar inferior + lateral terminado + extremo como esquema de localización | Comprobar planitud y relación de ambos laterales con el inferior, posición de las ocho bocas y conservación de las paredes de sus conductos |
| 4 | Catorce caras parciales de distribución CUL-4 | Localizar por inferior, lateral terminado y extremo; sujetar fuera de las caras parciales y dejar libre su acceso superior. Para el paso siguiente, invertir sobre zonas de cierre superior terminadas y transferir la referencia del inferior | Comprobar forma, posición, alineación entre las caras que comparten eje y textura. No aceptar un alojamiento cerrado a partir de superficies parciales sin sus cierres; verificar la relación inferior–cierres antes de transferir |
| 5 | En cada uno de los ocho ejes: alojamiento de guía → caja de asiento y fondo anular | Apoyar en zonas de cierre superior, con localización lateral y longitudinal en las caras ya utilizadas, dejando libre el acceso desde la parte inferior. Reorientar para cada familia de ejes inclinados. Mantener la localización de cada conjunto al pasar del alojamiento a su caja, sin usar su pared como sujeción ni presuponer un piloto comercial | Comprobar diámetro y forma de alojamiento y caja, relación coaxial y orientación respecto de las referencias transferidas, profundidad y perpendicularidad del fondo a su eje, continuidad del anillo y conservación del exterior Ø12. Pared residual y longitudes útiles requieren criterios propios |
| 6 | Cierre de CUL-01 → CUL-02 | Descargar sobre apoyos que protejan los planos y alojamientos terminados; mantener identificación de pieza y estado de control | Retener antes del lavado cualquier pieza con resultado dimensional pendiente o no conforme; CUL-02 debe verificar rebabas en aristas, bocas y fondos accesibles antes de pasar a CUL-03 |

El extremo exterior es un tope candidato, no una superficie nueva que esta
ruta mande mecanizar. Deben definirse los puntos efectivos de contacto y la
orientación completa sin basarse en contornos CUL-5/CUL-6 sin función.
No se presupone que toda la envolvente del plano inferior sea apoyable:
los contactos deben evitar cavidades, bocas y fondos de asiento. La sujeción,
su deformación y la accesibilidad del conjunto herramienta–útil siguen por
comprobar. Los controles de la tabla pueden bloquear la transferencia al
amarre siguiente; no esperan a CUL-04 para detectar una desviación.

## Cigüeñal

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
    I --> H{¿Apto para acabado?}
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
    J -. Recuperación autorizada .-> U[Punto de reincorporación según defecto y capa residual]
    J -. Aceptación documentada .-> T[Continuación por el punto habilitado de la ruta]
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

Calidad deberá fijar el punto autorizado de reincorporación y las
comprobaciones que se repiten. Una pieza retenida tras el control final no
vuelve obligatoriamente al control de inducción: su reincorporación depende
de la decisión documentada. Los controles intermedios
de CIG-01, CIG-02, CIG-04 y CIG-05 pueden detener el avance sin esperar al final.
El diagrama omite esas derivaciones intermedias para facilitar su lectura.

| Bloque o interfaz | Operaciones candidatas y precedencia | Control o dato pendiente |
| --- | --- | --- |
| Recepción y preformas | Comprobar identidad, condición +QT y documentación del forjado; liberar antes de abastecer | Estado del bruto, sobrematerial, defectos admisibles y trazabilidad de suministro |
| CIG-01 | Preparar cara y referencia cilíndrica en el extremo de brida → invertir y preparar el extremo opuesto → comprobar su relación antes de utilizarlas | Contactos sobre el forjado, dimensiones y aceptación pendientes; no se añaden centros al modelo |
| CIG-02 · muñones | Mecanizado previo de apoyos CIG-1 → muñequillas CIG-2 → reservar el acabado posterior a inducción | Trayectorias, reservas tras tratamiento, geometría y valores de control por definir |
| CIG-02 · brida y extremo | Mecanizar las caras y diámetros de brida y extremo CIG-3/CIG-4 y las fijaciones que defina la interfaz | Centrados, uniones, función y tolerancias de fijaciones, orden y control; no se infiere una rosca de los agujeros existentes |
| CIG-02 · contorno | Conservar las superficies autorizadas del contorno forjado de brazos y contrapesos CIG-6; mecanizar solo donde la entrega lo requiera | Plano de forja y de entrega, radios, integridad y superficies que permanecen de forja; no se presupone mecanizar todo el contorno |
| CIG-02 · conductos | Taladrar dos tramos ciegos intersectantes por cada una de las cuatro parejas CIG-5 según P-CIG-5-C de estudio → desbarbar y limpiar las intersecciones y bocas | Ø4,95–5,05, punta 140°, fondos absolutos y envolventes definidos en el estudio. Hidráulica, interacción con cojinetes, pared y fatiga no se deducen del acceso geométrico. Sin acceso auxiliar ni tapón |
| CIG-02 · desbarbado | Eliminar las rebabas accesibles generadas por los mecanizados y, si procede, limpiar antes de inducción | Acceso, condición superficial previa, método y comprobación; el desbarbado y la limpieza interior de conductos dependen de su geometría aprobada |
| CIG-03 | Tras el mecanizado previo: inducción y temple localizados en las zonas de CIG-1/CIG-2 que se definan → refrigeración y controles asociados → autorización para acabado | Mapa efectivo de zonas, receta, limpieza previa, eventual revenido, dureza/capa, fisuras y deformación; método y frecuencia de ensayos, sin suponer que todo ensayo se realiza sobre cada pieza |
| CIG-04 | Tras la autorización de CIG-03, rectificar los apoyos y muñequillas CIG-1/CIG-2 que indique el plano → controlar el resultado y la condición residual exigida | Referencias, superficies, tolerancias, textura, reserva tras inducción y capa residual después del acabado; no se añaden enderezado o superacabado como operaciones aprobadas |
| CIG-05 | Medir desequilibrio del conjunto definido → corregir solo en zonas y límites permitidos de CIG-6 → volver a verificar cuando haya corrección | Conjunto, tolerancia, apoyo y amarre, zonas y método de corrección, virutas y comprobación; medida y corrección pueden integrarse y se distinguen de una recuperación de calidad |
| CIG-06 | Después de las operaciones que generen contaminación: agrupar piezas → lavado final por lotes, incluidos los conductos CIG-5 aprobados → aclarar → secar → descargar hacia control | Formación de lote, unidades de carga, acceso y verificación de limpieza interior, secado y protección; no confundir espera de lote con duración del lavado |
| CIG-07 | Verificar los requisitos de entrega definidos para las zonas anteriores y la limpieza → identificar y liberar | Plan final dimensional, limpieza, integridad, capa residual y demás valores de aceptación; no duplicar controles de inducción o rectificado ya integrados |
| Salida | Proteger, colocar en bastidor, almacenar por estado y preparar expedición | Conservación, embalaje, identificación y condición de entrega acordada |

El lavado final se propone después de la corrección de equilibrado para no
considerar limpia una pieza sobre la que aún se retira material. Debe
comprobarse que la condición previa permita medir y corregir; si exige una
limpieza intermedia, esta tendrá su propia función y no sustituirá sin
justificación el lavado final. No se adopta como universal la secuencia
completa de un fabricante.

La [revisión geométrica 2](preformas-fabricabilidad.md#revisión-geométrica-2-del-cigüeñal)
define la sustitución nominal de las comunicaciones. El
[diseño P-CIG-5-C](diseno-fabricacion-estudio.md#comunicaciones-y-acceso-de-herramientas)
añade puntas, tolerancias y comprobación de acceso con portaherramientas;
desplaza tres nudos conservando parejas y puntos de boca. El CAD no
establece caudal, fatiga ni limpieza de una pieza real.

### Secuencia de CIG-01/CIG-02 y controles posteriores

Se propone referenciar el proceso por superficies de los extremos y
transferir después el centrado a los apoyos principales mecanizados.
La referencia angular se obtiene de la posición de una muñequilla respecto
al eje principal, no de una marca o chavetero que no estén definidos.

| Paso | Superficie y precedencia | Amarre candidato y transferencia | Control que detiene el avance |
| --- | --- | --- | --- |
| 1 · CIG-01 | Cara axial y diámetro exterior del extremo de brida CIG-3 → cara y diámetro del extremo opuesto CIG-4 | Primera sujeción sobre zonas del forjado correspondientes a CIG-1, con orientación por un brazo, pendiente del plano de forja. Preparar la referencia de brida, invertir y sujetar sobre su cilindro y cara para preparar el extremo opuesto. No se presuponen centros de torno | Comprobar forma y relación entre cilindros de referencia, posición de las caras axiales y repetibilidad al invertir. No usar una referencia sin control previo |
| 2 · CIG-02 | Mecanizado previo de los cinco apoyos CIG-1 → las cuatro muñequillas CIG-2 | Centrar y sujetar por las referencias preparadas de los extremos; apoyar adicionalmente donde se justifique para limitar flexión. Para muñequillas, conservar el eje principal y orientar por la posición excéntrica; no confundir su eje con el de los apoyos | Comprobar forma y alineación de apoyos; excentricidad, fase y posición axial de muñequillas; condición dimensional para el acabado tras inducción, con reserva aún sin valor |
| 3 · CIG-02 | Completar caras y diámetros de brida y extremo CIG-3/CIG-4 tras los muñones | Recentrar sobre apoyos principales ya mecanizados, con referencia axial en una cara de extremo; cambiar la sujeción para liberar cada extremo. Verificar la transferencia desde las referencias iniciales antes de retirar material en ellas | Comprobar relación de caras y diámetros de los extremos con el eje de apoyos y las cotas axiales. Las fijaciones solo se mecanizan cuando su interfaz esté definida; no se deducen roscas |
| 4 · CIG-02 | Redes 1 → 2 → 3 → 4 de CIG-5; en cada red: taladro ciego desde apoyo → taladro ciego desde muñequilla | Sujetar sobre apoyos principales fuera de las bocas, localizar axialmente en la cara de brida y fijar la fase por una muñequilla. Reorientar para cada eje de taladrado sin perder esas referencias; los dos tramos parten de sus bocas funcionales | Tras el primero, comprobar boca, dirección y profundidad ciega; tras el segundo, comprobar comunicación de la pareja, profundidad, ausencia de salida indebida y separación de las otras redes. El fondo real exige nueva comprobación si cambia respecto del modelo |
| 5 · CIG-02 | Tras completar los dos taladros de cada pareja: desbarbar su intersección y ambas bocas → completar desbarbado del resto de zonas mecanizadas | Conservar acceso por las dos bocas funcionales mediante apoyo y orientación en las referencias anteriores. No añadir acceso auxiliar ni tapón. La orientación de manipulación no acredita un método de desbarbado interior | Comprobar aristas e intersección y retirada de residuos con un método verificable aún por validar. Si no puede comprobarse el interior, retener antes de inducción; una comunicación abierta no demuestra ausencia de rebabas |
| 6 · CIG-03 | Tras liberar el mecanizado previo y la condición de limpieza: inducción localizada → temple, refrigeración y controles → autorización para rectificar | Proponer centrado por apoyos y localización axial por cara de extremo, dejando libres las zonas que deban tratarse mediante cambios de apoyo. Útil, contactos y compatibilidad térmica pendientes | Comprobar zonas tratadas, dureza/capa, fisuras, deformación, condición térmica para manipular y estado de las referencias reutilizadas, según plan de control por definir; retener si impiden el acabado |
| 7 · CIG-04 | Rectificado de apoyos y muñequillas autorizado tras CIG-03 | Retomar las referencias de extremos verificadas después del tratamiento; cambiar apoyos para acceder a cada superficie conservando el eje y la fase. No se presupone rectificado entre centros | Comprobar tamaño, forma, posición y textura de las superficies rectificadas, integridad y capa residual exigida; retener antes de equilibrar si el resultado no está aceptado |
| 8 · CIG-05 | Medida de desequilibrio → corrección autorizada en CIG-6 → nueva medida cuando se retire material | Apoyar sobre los apoyos rectificados autorizados y localizar axialmente sin dañarlos; sujeción y conjunto de medida pendientes. Mantener identificación y referencia angular para la corrección | Comprobar desequilibrio residual y respeto de zonas y límites de retirada; no pasar a formación de lote con corrección o comprobación pendientes |
| 9 · CIG-06/CIG-07 | Formación de lote → lavado, aclarado y secado → control final y liberación | Cargar con apoyos que protejan muñones y permitan acceso de limpieza y drenaje de CIG-5; disposición y unidad de carga pendientes | Comprobar limpieza interior y exterior, secado e identificación; el control final conserva las comprobaciones de entrega sin repetir por defecto las ya acreditadas |

La elección de taladrar primero desde el apoyo es una convención de proceso,
no una necesidad demostrada por la geometría. El segundo taladro crea la
intersección y por eso su desbarbado se sitúa después de ambos. Las redes
son independientes: su numeración organiza el recorrido, sin imponer un
amarre nuevo por red. Los contactos de sujeción no deben ocupar las bocas
ni las zonas en corte, tratamiento o medida. El contorno CIG-6 autorizado
se conserva, salvo las correcciones de equilibrio que lleguen a aprobarse.

Estos controles son puntos de parada dentro de los bloques existentes.
No añaden una espera física ni un retorno distinto de los ya previstos en
la distribución; su ubicación y capacidad siguen pendientes.

## Esperas, calidad y retornos comunes

| Punto candidato | Motivo funcional | Regla propuesta y pendiente |
| --- | --- | --- |
| Recepción pendiente | Documentación, identificación o inspección sin resolver | Retener separado de preformas liberadas; la devolución al proveedor se decide fuera del flujo disponible |
| Entrada de cada familia | Abastecimiento y desacoplamiento de la logística | Posiciones identificadas por familia; capacidad y prioridad por definir |
| Entre bloques | Diferencias de ciclo, transferencia, avería o control | Dibujar posiciones cuando se conozcan operaciones; no crear un buffer obligatorio tras cada máquina |
| Antes y después de inducción | Disponibilidad del proceso, condición térmica y autorización para acabar | Tiempo y condiciones de manipulación por especificar; no fijar una espera de enfriamiento arbitraria |
| Antes y después del lavado | Disponibilidad del lavado, formación de lote en cigüeñal y recepción de la descarga | Distinguir pieza sucia de limpia y proteger la salida; tamaños de espera sin dimensionar |
| Retención de calidad | Resultado no conforme o pendiente de decisión | Identificación, bloqueo del consumo/expedición y decisión documentada; posiciones locales o recinto común según defecto y manutención |
| Producto terminado | Pieza liberada pendiente de pedido o entrega | Conservar protección y estado; sin mezclar pendiente de control con disponible |

La recuperación solo se dibuja como posibilidad. Faltan catálogo de defectos,
criterios de aceptación, operaciones permitidas y verificación posterior; no
hay porcentajes de rechazo, tiempos de decisión ni rutas de reparación adoptados.
Una corrección de desequilibrio prevista dentro del proceso se distingue de
la recuperación de una pieza retenida. El rechazo se segrega y recibe un
destino autorizado; no se trata automáticamente como viruta de mecanizado.

## Fuentes y límites

La lectura sin modificación mediante el MCP de Fusion del 2026-10-26 se
realiza sobre «Culata entrega v1» y «Ciguenal entrega v3», asociados a las
[copias locales verificadas](../results/definicion-piezas/revision-entrega-fusion.json).
Las huellas declaradas de esa verificación coinciden. En la culata se
comprueban el plano inferior en z = 0, los dos cierres superiores en
z = 80,559 mm, los planos laterales en y = ±90 mm y la cara exterior de
extremo en x = −591,419 mm. En esta copia sus índices son 800, 279/282,
28/275 y 35 respectivamente; no sustituyen a los Fxxx de la referencia
original. Se identifican catorce caras cilíndricas Ø11 de distribución y
los ocho alojamientos inclinados. Estas posiciones describen el modelo,
no son cotas ni datums de aceptación. La inversión del paso 5 deja la
parte inferior orientada al acceso, pero no acredita el paso de herramienta
ni el espacio del útil.

En el cigüeñal se comprueban las caras extremas normales al eje principal,
el cilindro de brida, el extremo opuesto y los cinco apoyos coaxiales.
La muñequilla próxima a la brida, correspondiente a F163 de la referencia
original, es la candidata para fijar la fase; su eje excéntrico define una
dirección respecto del eje principal. Resolver su contacto o medición en el
útil sigue pendiente. Las ocho superficies de muñón asociadas a las redes
tienen una boca cada una; el apoyo correspondiente a F174 no tiene boca.
La lectura no añade centros ni acredita una sujeción completa. La
aproximación cilíndrica archivada de los taladros tampoco incluye el
portaherramientas. Ambos documentos permanecen sin modificar.

Las decisiones de materiales y tratamientos se consultan en el documento del
caso; los bloques y lavados aceptados, en producción preliminar. Aquí no se
recalculan sus magnitudes: se utilizan sus funciones y decisiones del caso,
sin presentar sus hipótesis numéricas como capacidad o encaje acreditados.

Los precedentes de JLR y GROB y su alcance están en el
[catálogo inicial](../data/emplazamiento/fuentes/distribucion-planta/fuentes.json).
Respaldan estudiar mecanizado, lavado y control dentro de cada familia, pero
no transfieren geometría, ciclo ni estaciones al caso. En particular, la
instalación de asientos/guías del ejemplo GROB queda fuera de nuestra ruta.

Se contrastan además cuatro fuentes primarias, abiertas el 2026-10-26. Las
copias, citas y localizadores se conservan en
[rutas-fuentes.json](../data/emplazamiento/fuentes/distribucion-planta/rutas-fuentes.json).

| Fuente y pasaje | Aportación al recorrido | Límite de la aplicación |
| --- | --- | --- |
| [Menon, Machine Shop](https://www.menon.in/machinshop.html), Features | Declara líneas de culata, taladrado robotizado y lavado, además de carga/descarga automatizada | La página reúne culatas y bloques; no permite asignar todos sus taladros a nuestra culata ni copiar sus capacidades |
| [IIC, Cylinder Head Manufacturing and Assembly](https://www.oemsupplier.com/project/cylinder-head-manufacturing-and-assembly/), recepción, mecanizado, inspección y limpieza | Describe recepción e identificación de fundiciones, varias operaciones de mecanizado, verificación y limpieza de culatas | Incluye ensamblaje y pruebas de otra frontera; no obliga a instalar componentes ni a reproducir su plan de inspección |
| [ALFING, Crankshafts for large engines](https://mafade.alfing.de/en/products/crankshafts/crankshafts-for-large-engines), Mechanical processing y Finishing and assembly | Enumera fresado, torneado, taladrado profundo, desbarbado, rectificado y equilibrado; describe lavado y comprobación de suciedad residual | Son cigüeñales grandes y procesos variables; no se transfieren tamaño, máquinas, dentado o montaje de accesorios al caso |
| [AVL Schrick, The theory behind our expertise](https://www.avl.com/en/locations/avl-schrick-performance-components/theory-behind-our-expertise), Crankshafts | Sitúa tratamiento térmico, incluida inducción, antes de acabados como rectificado y desbarbado | Refuerza una precedencia ya elegida; no acredita la receta del caso ni obliga a incorporar nitruración |

Estas evidencias respaldan las familias de operaciones y la precedencia
tratamiento–acabado. La propuesta de posición relativa de los apoyos y la
comparación I/U siguen siendo razonamientos del diseño; las fuentes no
demuestran su optimalidad. El orden de estudio y las transferencias de
amarre de este documento son propuestas propias apoyadas en las superficies
de entrega, no prescripciones de esas fuentes. Las recuperaciones de
calidad continúan pendientes.
