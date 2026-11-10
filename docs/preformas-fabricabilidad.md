# Antecedentes de preformas y fabricabilidad

La definición vigente se consulta en el [diseño de estudio](diseno-fabricacion-estudio.md)
y la [especificación de suministro](suministro-preformas.md). Este documento
conserva las decisiones previas necesarias para interpretar mediciones y descartes;
no define otra entrada ni otra ruta de fabricación.

## Geometría de origen y comprobaciones

La [ficha de piezas](definicion-tecnica-piezas.md#base-geométrica-y-procedencia)
es dueña de la identidad de los originales. La
[medición de fabricabilidad](../results/definicion-piezas/fabricabilidad-fusion.json)
conserva la inspección histórica y sus límites. Fxxx solo identifica caras en
la revisión medida; los umbrales de consulta no son tolerancias de fabricación.
La [derivación](../scripts/derivar_preformas_fabricabilidad.py) produce
[preformas.json](../results/definicion-piezas/preformas.json), con zonas,
coordenadas y huellas. Un parámetro sin valor se representa por `null`, no cero.

## Entrega de culata antes de guías y asientos

CUL-E-01, revisión geométrica 2, añadió alojamientos de guía y cajas de
asiento sin incorporar los insertos. CUL-E-02 es el objetivo posterior de
estudio con radios y llano: su [definición y comprobaciones](diseno-fabricacion-estudio.md#radios-y-llano-de-las-cajas-de-culata)
sustituyen los detalles de la revisión anterior para las operaciones.
Las parejas y límites de los componentes conjugados pertenecen a la
[ficha de entrega](definicion-tecnica-piezas.md#entrega-del-cuerpo-antes-del-montaje-externo).

## Conductos del cigüeñal

| Antecedente | Resultado y razón para no adoptarlo | Evidencia |
| --- | --- | --- |
| P-CIG-5-A, un cilindro recto por pareja | Los cuatro candidatos cruzan caras incidentales. No mantienen solo las dos bocas previstas | [Cribado histórico](../results/definicion-piezas/fabricabilidad-fusion.json) |
| P-CIG-5-B inicial, tres tramos sobre ejes originales | El sondeo discreto no acredita acceso, cierre ni contención. En B-1 hay salidas ajenas; B-2 alcanza otra galería; B-4 incluye un acuerdo; B-3 no acredita el disco completo | [Accesos](../results/definicion-piezas/accesos-ciguenal-fusion.json) |
| P-CIG-5-B, revisión geométrica 2 | Dos taladros por red sustituyen el tramo intermedio y eliminan el acceso auxiliar, pero no incorporan la envolvente tolerada posterior | [Revisión de diseño](../results/definicion-piezas/revision-ciguenal-diseno.json) |

Los rayos se consultaron sobre el original con galerías curvas. La API devuelve
solo el primer impacto por cara: ni la ausencia de choque entre muestras ni
un punto situado en una galería certifican material o acceso desde el exterior.
Los conductos de otra red se trataron como caras incidentales.

### Revisión geométrica 2 del cigüeñal

La copia de entrega P-CIG-5-B rellenó las galerías originales antes de sustraer
cuatro redes independientes de dos taladros ciegos intersectantes. Los cilindros
completos se contrastaron mediante booleanos: boca prevista, solape finito entre
los dos taladros e independencia entre redes. Las particiones de caras no
multiplican el número de taladros. Su aproximación cilíndrica no contenía un
portaherramientas seleccionado ni dimensiones de máquina.

El [diseño P-CIG-5-C](diseno-fabricacion-estudio.md#comunicaciones-y-acceso-de-herramientas)
cambia tres nudos e incorpora punta y envolventes de error. Es la definición
vigente de estudio. Las distancias de nudos a exterior de la revisión B no son
espesores mínimos aprobados. Hidráulica, fatiga y limpieza física no quedan
validadas por una comunicación geométrica. FEUER y J-STAGE respaldan estudiar
taladrado y rebabas de intersección; sus pasajes y originales están en el
[registro de fuentes](../data/fabricacion/fuentes/preformas-fabricabilidad/).

## Preformas de referencia y superficies

PF-CUL-01 y PF-CIG-01, revisión 1, fueron definiciones por zonas para preparar
el suministro; no son los sólidos PF-CUL-02/PF-CIG-02 ni PF-CUL-J.
Los códigos CUL-1…CUL-6 y CIG-1…CIG-6 de las rutas se interpretan en
[preformas.json](../results/definicion-piezas/preformas.json). Las reservas
nominales vigentes están en el diseño; PF-CUL-J y la reserva local del quinto
apoyo, en el suministro. Coquilla y machos pertenecen a la fabricación de
preforma, fuera de esta planta. La forja libre de UNE-EN 10250-3 no se convierte
en norma de suministro de forja en matriz.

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

Los [requisitos de recepción](suministro-preformas.md) son objetivos del caso,
sin acuerdo de suministro, certificados, piezas ni END acreditados. Las
propiedades T6 no se atribuyen a T5. No se impone certificado 3.1, presión
de ensayo o interferencia por esta revisión, ni se convierten A/B/C descriptivos
en datums de aceptación. El [diseño](diseno-fabricacion-estudio.md) conserva
los objetivos de textura, inducción, limpieza y equilibrado; la evidencia física,
los conjugados y el acuerdo de protección siguen fuera de esa comprobación nominal.
Las masas de los originales y las de los sólidos de estudio tienen ámbitos distintos.

## Consulta de CoroPlus

La [consulta histórica](../data/fabricacion/fuentes/preformas-fabricabilidad/coroplus-preformas.json)
conserva acceso, filtros y observaciones. No acredita una sesión actual,
propiedades garantizadas ni una búsqueda exhaustiva. La
[ficha de materiales](definicion-tecnica-piezas.md#consulta-coroplus-y-estado-de-los-requisitos)
y la [cita permitida](../data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/cita-permitida-2026-10-28.json)
son las referencias para interpretar el catálogo sin asignar sus durezas al suministro.
