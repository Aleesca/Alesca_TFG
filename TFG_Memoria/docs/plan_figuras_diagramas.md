# Plan de figuras, tablas y diagramas

## Principios

- Cada recurso visual debe responder a una pregunta concreta y estar mencionado
  en el texto.
- Los diagramas conservarán una fuente editable; las gráficas conservarán el
  script y la procedencia de sus datos.
- El significado no dependerá solo del color y las etiquetas estarán en español.
- Por indicación del autor del 2026-10-01, las figuras TikZ combinarán una
  paleta reducida de tonos suaves con geometrías que distingan las funciones.
  La paleta vigente es azul índigo, malva y coral suave, más neutros, sin
  exigir todos los colores en cada figura ni asignar formas distintas a
  recursos equivalentes. Por petición posterior del autor, todas las flechas
  son negras y se elimina el verde petróleo. Las convenciones locales se
  documentan en cada ficha.
- Las unidades, escalas, leyendas y condiciones experimentales serán explícitas.
- Los pies usan los comandos de atribución de `preamble.sty` según la
  [convención editorial vigente](criterios_redaccion_y_decisiones.md#atribución-de-figuras-y-tablas),
  con créditos y límites en el comentario opcional y títulos breves sin
  atribución en los índices. La procedencia determina la fórmula también
  para los recursos futuros.
- No se creará una figura decorativa ni se presentará una expectativa como
  resultado.

## Convención `FIG-xxx`

Los diagramas explicativos se identificarán secuencialmente. Cada uno tendrá
una ficha `FIG-xxx.md` basada en `Figuras/diagramas/PLANTILLA.md` y, según su
naturaleza, una fuente `FIG-xxx.tex`, `FIG-xxx.py` u otro formato editable
justificado. La exportación PDF no sustituye a la fuente.

## Inventario

| ID | Apartado | Pregunta que responde | Tipo y fuente | Estado |
|---|---|---|---|---|
| [FIG-009](../Figuras/diagramas/FIG-009.md) | 2.1.1 | ¿Cómo se organizaba el trabajo sobre los propios motores a comienzos del siglo XX? | Fotografía del departamento de montaje de motores de Highland Park, 1913, publicada por The Henry Ford (THF32079). | Integrada y verificada: figura 2.1, pág. 4; especificación R1–R7 en ficha. |
| [FIG-001](../Figuras/diagramas/FIG-001.md) | 2.1.2 | ¿Qué cambia al conectar máquinas de etapas sucesivas mediante rutas alternativas? | Adaptación en TikZ de las figuras 8–9 de Koren y Shpitalni. | Integrada y verificada: figura 2.2, pág. 5. |
| [FIG-002](../Figuras/diagramas/FIG-002.md) | 2.2.1 | ¿Qué zonas de mecanizado se ven en las caras superior e inferior de la culata? | Dos vistas completas en paralelo de una fotografía de producto Enginetech distribuida por CARiD; anotaciones propias en TikZ. | Integrada y verificada: figura 2.3, pág. 7. |
| [FIG-003](../Figuras/diagramas/FIG-003.md) | 2.2.2 | ¿Qué se mecaniza en el cigüeñal y cómo puede integrarse la medición en el acabado? | Imágenes de inclusión de Sandvik y Marposs, seleccionadas mediante consulta web. | Integrada y verificada: figura 2.4, pág. 8. |
| [FIG-004](../Figuras/diagramas/FIG-004.md) | 2.3.2 | ¿Por qué la distancia entre puestos no representa por sí sola una transferencia? | Esquema propio en TikZ; fundamento en Miller–Pegden y Papa–Panico. | Integrada y verificada: figura 2.5, pág. 12. |
| [FIG-005](../Figuras/diagramas/FIG-005.md) | 2.3.3 | ¿Cómo se distinguen buffer lleno, bloqueo y falta de material? | Tres estados de una línea elemental en TikZ; fundamento en Miller–Pegden. | Integrada y verificada: figura 2.6, pág. 14. |
| [FIG-006](../Figuras/diagramas/FIG-006.md) | 2.3.4 | ¿Cómo relaciona la DES los eventos, el estado y las estadísticas? | Ejemplo didáctico propio en TikZ; fundamento en White–Ingalls. | Integrada y verificada: figura 2.7, pág. 18. |
| [FIG-007](../Figuras/diagramas/FIG-007.md) | 2.3.5 | ¿Qué relaciones comprueban la verificación y los distintos tipos de validación? | Adaptación en TikZ de la figura 1 de Sargent. | Integrada y verificada: figura 2.8, pág. 19. |
| [FIG-008](../Figuras/diagramas/FIG-008.md) | 2.4.2 | ¿Qué función tienen la simulación y la búsqueda al comparar configuraciones? | Síntesis propia en TikZ; fundamento en El Ahmadi–El Abbadi y Urnauer et al. | Integrada y verificada: figura 2.9, pág. 22. |

## Análisis del apoyo visual del estado del arte — 2026-10-01

El autor solicita analizar figuras tras cerrar el refinamiento del capítulo,
con prioridad en su ubicación y con libertad para combinar fuentes existentes
y elaboración propia. Esta propuesta parte del texto vigente y de sus 22
referencias. No reabre el refinamiento ni define rutas, máquinas o resultados
del caso. Las ocho fichas describían candidatos en el análisis inicial. Por petición
posterior del autor, se produjeron y verificaron las ocho figuras originales;
la selección inicial de una fotografía histórica se corrige después para mostrar fabricación de motores en 2.1.1, según el registro inferior.

### Selección recomendada y ubicación exacta

La selección vigente reúne **dos composiciones de imágenes técnicas, una
fotografía histórica y seis diagramas vectoriales**, distribuidos según la
dificultad explicativa.
La cantidad es una propuesta editorial; su ajuste dependerá de la legibilidad
y la continuidad del capítulo al integrarlos. No se fija una cuota por página.

Las ubicaciones siguientes remiten a párrafos del archivo
[`02_estado_arte.tex`](../sections/02_estado_arte.tex), no a páginas del PDF,
cuya numeración cambiará. Cada ficha conserva la etiqueta y la frase de llamada; ya están incorporadas
con las figuras producidas.

| ID | Punto de inserción en el texto vigente | Contenido que debe poder leer el lector | Aportación frente al texto o la tabla |
|---|---|---|---|
| FIG-009 | 2.1.1, tras el párrafo histórico de Highland Park y antes de «La línea de montaje necesitaba…». | Departamento fabril con motores y componentes sobre bancos de trabajo, sin vehículos ni chasis. | Documenta trabajo sobre el propio motor; no acredita una planta exclusivamente motriz ni la primera mundial. |
| FIG-001 | 2.1.2, después del párrafo que termina «la disponibilidad del transporte que las hace posibles» y antes de «Esta evolución conduce…». | Dos configuraciones con las mismas máquinas por etapa: líneas paralelas independientes y conexiones cruzadas. | Hace visible que la conectividad cambia las rutas; no confunde más máquinas con más capacidad ni presenta una evolución histórica lineal obligatoria. |
| FIG-002 | 2.2.1, después de «decisiones que el modelo deba evaluar» y antes del párrafo sobre amarre y orientación. | Vistas superior e inferior de la misma culata en paralelo: superficies, alojamiento y asiento identificados; las guías interiores no se infieren de las aberturas exteriores. | Permite localizar las características descritas y relacionarlas con distintas familias de operaciones. |
| FIG-003 | Final de 2.2.2, después de «no toda medición implica automáticamente una cola separada» y antes de 2.2.3. | Imagen del cigüeñal con apoyos y muñequillas identificables; conductos si son visibles y detalle complementario de medición si se encuentra una imagen clara. | Conecta geometría, proceso y recurso de control sin enumerar una ruta universal. |
| FIG-004 | 2.3.2, después del párrafo que termina «la distancia recorrida» y antes de «Las alternativas pueden organizar…». | Puestos, obstáculo y recorrido factible; carga, viaje, descarga y espera como componentes temporales. | Explica visualmente la diferencia entre distancia geométrica y trayecto, y entre trayecto y tiempo de transferencia. |
| FIG-005 | 2.3.3, después del primer párrafo, que termina «las etapas vecinas», y antes de introducir la ley de Little. | La misma línea de dos estaciones en tres estados: transferencia posible, buffer lleno y buffer vacío. | Distingue capacidad de ocupación, y bloqueo aguas arriba de falta de material aguas abajo. |
| FIG-006 | Final de 2.3.4, después de «las trazas ni los balances que comprueban la lógica» y antes de 2.3.5. | Una pieza espera mientras otra ocupa el recurso; llegadas y finales actualizan estado, reloj y calendario. | Relaciona los eventos con la espera por entidad y la ocupación ponderada por tiempo. |
| FIG-007 | 2.3.5, después del tercer párrafo, que termina con «bajo qué condiciones» y la cita de Sargent, antes de «El análisis de salidas…». | Sistema o problema, modelo conceptual, modelo implementado y datos, con las comprobaciones pertinentes. | Distingue implementación correcta de adecuación al uso y deja separado el análisis estadístico de salidas. |
| FIG-008 | Final de 2.4.2, después de «bajo las condiciones evaluadas» y antes de 2.4.3. | Configuración candidata, restricciones, evaluación mediante simulación, indicadores y propuesta de otra configuración. | Explica el ciclo común de evaluación y búsqueda, sin atribuir el mismo algoritmo a todos los estudios ni prometer optimalidad. |

### Instrucción de ejecución para FIG-002 y FIG-003

El autor indica el 2026-10-01 que la obtención de estas imágenes se hará
mediante consulta web y descarga por quien ejecute el plan. Este criterio
sustituye la asignación inicial de la extracción manual al autor. La instrucción se registró antes de ejecutar el plan. La petición de
implementación del autor ha dado lugar a la búsqueda, descarga e integración
registradas en las fichas y en el cierre de ejecución.

**Instrucción registrada y ejecutada:**

> Para FIG-002 y FIG-003, realiza una consulta web y selecciona imágenes
> técnicamente correctas de la mejor calidad disponible. En FIG-002 debe verse
> la culata con las zonas de mecanizado identificables. En FIG-003, la imagen
> principal debe mostrar el cigüeñal con apoyos y muñequillas reconocibles;
> añade un detalle de medición durante rectificado si se encuentra una imagen
> clara. Parte de las fuentes oficiales ya citadas, pero amplía la búsqueda si
> existe material más adecuado. Descarga primero los originales en
> `TFG_Memoria/Figuras/`, con nombres vinculados a FIG-002 y FIG-003, y registra
> en sus fichas la página de procedencia, URL del archivo, autor o entidad,
> fecha de consulta, formato, dimensiones y condiciones de reutilización.
> Después prepara las anotaciones y composiciones editables e integra las
> figuras en `TFG_Memoria/sections/02_estado_arte.tex`, en las ubicaciones del
> plan, con llamadas, etiquetas y pies atribuidos. Verifica cualquier fuente
> nueva antes de incorporarla a `refs.bib`. Compila con el comando canónico,
> comprueba la legibilidad al tamaño final y actualiza las fichas y los
> registros editoriales con los archivos realmente seleccionados.

La calidad se evaluará por la resolución nativa, la nitidez y la visibilidad
de las características necesarias. Se preferirán originales vectoriales o
imágenes de alta resolución frente a miniaturas o capturas de página. Ampliar
artificialmente una imagen pixelada no acredita mayor calidad. Los archivos
Se versionarán la fuente editable y los archivos necesarios para compilar la
figura. La fuente consultada puede quedar identificada mediante su URL,
referencia y metadatos sin conservar una copia local. Si se versiona un
derivado, se documentarán sus dimensiones y las transformaciones conocidas.

### Fuentes iniciales para la consulta web

Estos fueron los candidatos iniciales; la selección final y su legibilidad
se documentan en las fichas de producción. Los
localizadores se han contrastado en las fuentes oficiales accesibles; no se
atribuyen números de figura a imágenes que la fuente no numera.

| Fuente ya citada | Material localizado | Uso recomendado y tarea de extracción |
|---|---|---|
| [Koren y Shpitalni](https://websites.umich.edu/~ykoren/uploads/Design_of_Reconfigurable_Manufacturing_Systems.pdf#page=6), `koren2010reconfigurable` | Figuras 8 y 9, página 6 del manuscrito de autor alojado en Michigan. | Referencia para FIG-001. Preferir redibujado atribuido en español; no hace falta extraer el catálogo completo de configuraciones de la figura 5. |
| [Sandvik: culata](https://www.sandvik.coromant.com/en-us/industries/automotive/engine/cylinder-head), `sandvikCylinderHead` | Imagen principal bajo el título de la página, sin número; vista comprobada en navegador. | Candidata inicial para FIG-002; comparar su calidad y claridad con las alternativas de la consulta web. La vista no basta para señalar una guía interior: usar un detalle adecuado o un esquema separado. |
| [Sandvik: cigüeñal](https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/downloads/global/brochures/en-gb/c-2940-152.pdf#page=4), `sandvik2014crankshaft` | Folleto C-2940:152 ENG/01: «Main and pin journals», p. 4; «Oil hole drilling», pp. 6–7. | Candidatos iniciales para FIG-003. El contenido y las páginas se comprobaron mediante extracción textual; la apertura posterior en navegador no fue autorizada. La ejecución prevista buscará y descargará una imagen clara del componente y valorará los detalles de proceso. |
| [Marposs: FENAR L](https://www.marposs.com/eng/product/crankshaft-measurement-gauge-on-grinder), `marpossFenar` | Imagen principal del producto, sin número, junto a la descripción de medición durante rectificado. | Candidata para el segundo panel de FIG-003. Comprobar que el recorte conserva el contacto entre palpador y pieza; si no se distingue, sustituir por esquema propio. |
| [Sargent](https://informs-sim.org/wsc13papers/includes/files/027.pdf#page=3), `sargent2013verification` | Figura 1, p. 323 de las actas, tercera página del PDF. | Referencia para FIG-007. Preferir adaptación en español para conservar tamaño de letra y terminología del capítulo. |

Dos alternativas externas quedan identificadas para una selección posterior,
sin sumarlas automáticamente a las ocho propuestas:

- [Papa y Panico, figura 1](https://link.springer.com/article/10.1007/s00170-026-18039-z/figures/1):
  representación del escenario logístico del estudio. Puede ilustrar un caso
  ajeno en 2.4.3, después del primer párrafo. Elegirla si se quiere mostrar una
  aplicación industrial concreta; no sustituye el esquema general de FIG-004.
- [Mohanavelu et al., figura 2](https://link.springer.com/article/10.1007/s00170-025-15554-3/figures/2):
  marco de trabajo de configuración y simulación. Puede colocarse tras el
  primer párrafo de 2.4.1. Si se elige, reconsiderar FIG-008 para evitar dos
  figuras cercanas centradas en procedimientos de evaluación y búsqueda.

La procedencia, los cambios y las condiciones aplicables al material extraído
se registrarán en la ficha al incorporarlo. La atribución seguirá el criterio
IEEE ya establecido, con `\cite{clave}` y sin numerar las referencias a mano.

### Elección de herramientas

**TikZ** es la opción recomendada para los seis diagramas: mantiene fuentes,
símbolos y rótulos coherentes con LaTeX, permite editar las relaciones y produce
gráficos vectoriales. El preámbulo ya carga TikZ y sus estilos comunes; las ocho composiciones
se incluyen como fuentes editables desde el capítulo. Para las composiciones
se versionan los archivos de imagen que necesita la compilación y se identifica
la fuente consultada por separado de las anotaciones propias; no es necesario
versionar otra copia local de cada fuente.

**Python** se reserva para una gráfica que necesite coordenadas o cálculos
reproducibles. Un ejemplo posible sería explicar la ley de Little con una
trayectoria de ocupación y tiempos de permanencia sintéticos. Esa gráfica no
se prioriza porque FIG-005 y FIG-006 ya cubren la explicación de almacenamiento
y estadísticas; si se añade, se declarará como ejemplo didáctico, con su
frontera y tiempos parciales, y nunca como resultado de la planta.

### Recursos no priorizados

- Una cronología adicional en 2.1 repetiría parte de FIG-001 y necesitaría
  seleccionar más hitos. Se prioriza explicar la configuración física.
- Una fotografía genérica de fábrica o un retrato sin relación documentada con
  la evolución industrial aporta menos que una fuente primaria identificada.
  La selección inicial de Mack Avenue se descarta por la precisión del autor:
  debe mostrarse fabricación de motores. FIG-009 usa el departamento de
  motores de Highland Park, con límites y antecedentes conservados.
- El diagrama completo de Sciemetric incluye fabricación del bloque motor y
  un conjunto amplio de controles. No se recomienda insertarlo íntegro; una
  eventual adaptación tendría que distinguir prácticas del proveedor y
  frontera del caso, y añadiría otra figura junto a la tabla de 2.2.
- El esquema detallado de modelo, sombra y gemelo digital se pospone: la
  consulta de Kritzinger sigue limitada al resumen. Choi tampoco se utiliza
  para dibujar un algoritmo no consultado en texto completo.
- En 2.5 se conserva el posicionamiento breve. Una figura de arquitectura,
  recorrido reproducible o protocolo propio pertenecería a metodología y
  anticiparía decisiones que este apartado ya dejó de desarrollar.

### Procedimiento de integración y comprobación

1. Producir los diagramas y seleccionar las imágenes, conservando fuentes
   editables y la procedencia por panel en sus fichas.
2. Añadir una llamada explicativa mediante `\figref{...}` en cada ubicación
   indicada y un pie que precise reproducción, adaptación o síntesis propia.
   La figura debe hacer visible una relación que la prosa interprete.
3. Integrar cerca de la llamada con una colocación flexible, evitando forzar
   una figura por página o reducir etiquetas para encajarla. Usar paneles solo
   cuando la comparación se lea bien al ancho disponible.
4. Compilar con el comando canónico e inspeccionar cada recurso dentro del
   PDF, sus citas, referencias y entrada en el índice de figuras. Reconsiderar
   cantidad y tamaño si el apoyo visual interrumpe la narración.

El análisis inicial solo modificó los registros editoriales. La implementación
posterior modifica el capítulo y el preámbulo, y se verifica mediante compilación
e inspección visual según el cierre siguiente.

## Ejecución y cierre — 2026-10-01

Implementación solicitada por el autor sobre este mismo plan y las ocho fichas
existentes. Se conservan los puntos de inserción y se añaden llamadas mediante
`\figref`, pies atribuidos y títulos breves en el índice de figuras. Las
fuentes `FIG-001.tex`–`FIG-008.tex` se incluyen directamente; no se necesitan
exportaciones PDF intermedias. TikZ y las barreras de flotantes mantienen los
recursos dentro del apartado que los explica, con colocación flexible.

- **FIG-002:** imagen completa de Sandvik; se señalan plano, asiento y agujero.
  Las guías interiores quedan explícitamente fuera de la identificación visual.
- **FIG-003:** vista completa de la página Sandvik «Crankshafts» y fotografía
  de contacto del folleto Marposs FENAR L, edición 10/2005. Se descarta la
  fotografía del medidor aislado. Las dos fuentes nuevas están verificadas y
  citadas como `sandvikCrankshafts` y `marposs2005fenar`; el capítulo pasa de
  22 a 24 referencias.
- **Archivos de inclusión y procedencia:** el JPEG Enginetech y los PNG de
  Sandvik y Marposs que usa la composición están versionados directamente en
  `Figuras/`; no se necesita un script de preparación para compilarlos. Las
  fichas registran las URL, entidades, fechas de consulta, dimensiones,
  selección y condiciones de reutilización. No consta licencia abierta ni
  permiso de redistribución de las imágenes de proveedores.
- **Diagramas:** FIG-001 y FIG-007 se contrastan visualmente con Koren y
  Sargent. FIG-004–FIG-006 y FIG-008 son ejemplos y síntesis conceptuales, sin
  datos, resultados ni protocolos propios del caso. Las simplificaciones se
  documentan en sus fichas.
- **Verificación:** comando canónico correcto con latexmk 4.87, pdfTeX de
  TeX Live 2026 y TikZ 3.1.11a; sin advertencias, desbordamientos, citas ni
  referencias sin resolver. PDF de 37 páginas. Revisadas visualmente las ocho
  figuras a tamaño de página, la continuidad de los apartados y sus entradas
  en el índice. Se corrigieron solapamientos de rótulos y se comprobó que las
  flechas señalan las zonas previstas. El PDF generado permanece excluido de Git.

| ID | Número en la memoria | Página arábiga comprobada | Fuente editable |
|---|---|---|---|
| FIG-001 | 2.1 | 4 | `Figuras/diagramas/FIG-001.tex` |
| FIG-002 | 2.2 | 5 | `Figuras/diagramas/FIG-002.tex` |
| FIG-003 | 2.3 | 7 | `Figuras/diagramas/FIG-003.tex` |
| FIG-004 | 2.4 | 11 | `Figuras/diagramas/FIG-004.tex` |
| FIG-005 | 2.5 | 12 | `Figuras/diagramas/FIG-005.tex` |
| FIG-006 | 2.6 | 14 | `Figuras/diagramas/FIG-006.tex` |
| FIG-007 | 2.7 | 15 | `Figuras/diagramas/FIG-007.tex` |
| FIG-008 | 2.8 | 18 | `Figuras/diagramas/FIG-008.tex` |

No queda producción o integración pendiente de las ocho figuras. Las dos
alternativas externas y los recursos no priorizados conservan ese estado.

### Refinamiento visual solicitado por el autor — 2026-10-01

Se aplican tres tonos sobrios, contornos definidos, rellenos suaves y texto
negro. Los recursos se representan mediante rectángulos; las actividades,
con cajas redondeadas; las decisiones, con rombos; los datos y resultados,
con paralelogramos; en FIG-007, «Adecuación de los datos» usa un rectángulo
malva por indicación del autor.
Las elipses distinguen el sistema en FIG-007 y
la espera en FIG-004. Círculos, barras y escalones mantienen sus funciones en
buffers y eventos; FIG-006 usa amarillo de advertencia para el escalón y el
área de tiempo acumulado en cola. Las conexiones adicionales, las comprobaciones y los
retornos conservan trazos o rótulos explícitos. Las fotografías incorporan un único
tono azul en las llamadas, sin modificar las imágenes originales. Los
estilos comunes residen en `preamble.sty` y las convenciones concretas se
actualizan en las ocho fichas.

En la revisión posterior de FIG-007, el autor aclara que los ejemplos adjuntos
sirven para estilizar los propios elementos, conservando la estructura
original y sin un recuadro de fondo que los agrupe. Se recupera la disposición
triangular: sistema arriba, modelos abajo y datos centrales en rectángulo
malva. Las tres comprobaciones vuelven a conectar directamente las
representaciones mediante curvas discontinuas de doble extremo. Sus cajas
redondeadas, de borde negro y relleno gris claro, son rótulos sobre las aristas;
no tarjetas separadas del grafo. Se restaura «Verificación de la implementación»
y la leyenda de líneas continuas y discontinuas. Todas las flechas son negras.
La ficha registra la pérdida de conexiones de la versión anterior y la
recuperación de las nueve relaciones gráficas, contrastadas con el original.

Verificación inicial del refinamiento: compilación canónica sin advertencias,
desbordamientos ni referencias pendientes, con 37 páginas y las ubicaciones
del inventario de esa versión. Se inspeccionaron las ocho figuras en color y
en escala de grises, ajustando los espacios alrededor de rombos y rótulos.
El cierre vigente de FIG-007 tras recuperar la estructura triangular se
comprueba en el PDF de 38 páginas, figura 2.8 en la página arábiga 16:
nueve conexiones explícitas, rótulos y leyenda legibles, sin advertencias ni
desbordamientos. La ficha conserva la secuencia de cambios y su corrección.

Corrección de legibilidad del 2026-10-02: el rótulo «Programación e
implementación» se coloca encima de su flecha, que conecta el modelo
conceptual con el implementado. Su fondo ocultaba casi toda la línea y
dificultaba reconocer el sentido. La sección 3.1 de Sargent se reconsulta;
se mantienen las nueve relaciones. Compilación sin advertencias e inspección
de la flecha completa en la figura 2.8, página arábiga 16 del PDF de 38 páginas.

### Sustitución de la culata por dos vistas en paralelo — 2026-10-01

El autor solicita una imagen que muestre más partes y la comparación en
paralelo de una vista superior y otra inferior. Se sustituye la vista única
de Sandvik por la fotografía Enginetech EHF121 distribuida por CARiD: un JPEG
de 600 × 600 píxeles con ambas caras completas. Se conserva intacto en
`Figuras/FIG-002-enginetech-original.jpg` y las dos ventanas de inclusión se
definen en TikZ, a 6,65 cm de ancho cada una, sin remuestreo. Se identifican
superficie superior de cierre, alojamiento, plano inferior de unión y asiento
de válvula. La geometría interior sigue fuera de la identificación visual.
La ficha conserva la selección anterior y registra fuente vigente, SHA-256,
condiciones de uso y comparación de candidatos. No se adopta el producto
comercial ni sus parámetros para el caso genérico.

La llamada y el pie distinguen ambas caras y atribuyen la imagen mediante
`enginetechEHF121Image`; la bibliografía pasa de 24 a 25 referencias citadas.
La figura 2.2 queda en la página arábiga 5; las demás figuras conservan las
ubicaciones del inventario. El registro inicial de página 6 corresponde a la
composición anterior. Las fuentes previas WebP/PNG se conservan como antecedente.

Verificación de la sustitución: compilación canónica correcta tras regenerar
auxiliares; PDF de 37 páginas, sin advertencias, desbordamientos ni referencias
pendientes. Se inspeccionan ambos paneles, sus cuatro flechas y leyendas en
color y escala de grises, además del índice y la nueva entrada bibliográfica.

### Selección inicial de Mack Avenue (superada) — 2026-10-01

**Antecedente descartado:** el criterio vigente y su aceptación están en
FIG-009, R1–R7, y en la actualización siguiente. La imagen de Mack Avenue no
llegó a incorporarse al capítulo ni a la bibliografía; la selección inicial
confundía una fábrica de automóviles con evidencia de fabricación de motores.
Las declaraciones de integración y pertinencia de este registro inicial no
describen el resultado ejecutado. Se conserva el registro por trazabilidad.

El autor solicita una imagen histórica en blanco y negro para 2.1.1, con la
primera motorización industrial como motivo y Henry Ford como ejemplo posible.
Se selecciona la fotografía identificada en la Library of Congress como *The
First factory of the Ford Motor Company, Mack Avenue, Detroit, 1903–1904*,
atribuida al fondo Detroit Publishing Company (K 2657). La imagen muestra el
edificio fabril y su rótulo; no muestra a Henry Ford y no se presentará como
retrato suyo. Esta fuente encaja directamente con el pasaje sobre los orígenes
y complementa, sin sustituir, el registro histórico de Highland Park que ya
sostiene el texto. Se inserta tras el párrafo introductorio de 2.1.1.

**Requisitos de mantenimiento y trazabilidad de FIG-009:** conservar intacto
el original `Figuras/FIG-009-fabrica-ford-mack-original.jpg`; mantener en la
ficha el registro institucional, título, datación representada, autoría o
atribución archivística, identificador digital, URL de catálogo y del archivo,
fecha de consulta, formato, dimensiones, SHA-256 y aviso de derechos. Toda
conversión o recorte deberá generar un derivado identificable, sin sobrescribir
el original. La llamada, el pie, la etiqueta y la entrada bibliográfica deben
permanecer enlazados; si se sustituye la imagen, se conserva la anterior como
antecedente y se registra por qué cambió la selección.

La Library of Congress consigna «No known restrictions on publication» para
este objeto. El catálogo advierte que la evaluación jurídica última del uso
corresponde a quien lo publica; la ficha conserva ambas precisiones y no
convierte el aviso archivístico en una licencia universal. La entrada del
catálogo y el archivo descargado se enlazan en la ficha y en `refs.bib`.

Verificación pendiente hasta completar la integración: contraste visual del
archivo, compilación canónica, posición final, llamada, pie, índice y estado de
referencias. No se crea una spec funcional nueva: esta es una decisión editorial
de selección y mantenimiento de un recurso visual, trazada aquí y en FIG-009.

### Fotografía de fabricación de motores: especificación e integración — 2026-10-01

Por instrucción expresa del autor se actualiza incrementalmente FIG-009 antes
de integrar la imagen: R1–R7 exigen fotografía histórica en blanco y negro del
interior de fabricación de motores, y excluyen la instalación en el vehículo.
Se selecciona el departamento de montaje de motores de Highland Park, 1913,
publicado por The Henry Ford en Flickr (THF32079). Se observan motores y piezas
sobre bancos; no hay coches ni chasis. Es un departamento de una fábrica
integrada, sin afirmar que sea una planta independiente ni la primera mundial.

La fuente publicada mide 750 × 500 px según los metadatos de The Henry Ford y
su ficha registra la licencia CC BY-NC-SA 2.0. El archivo de inclusión
versionado mide 724 × 454 px; la fuente local no conserva una copia de los
bytes publicados y se desconoce el procedimiento de transformación. La
integración usa 12 cm de ancho, llamada con `\figref`, etiqueta
`fig:fabricacion-motores-highland-park`, clave
`henryFord1913EngineDepartment`, pie atribuido y enlace de licencia. La barrera
de flotantes antes de 2.1.2 mantiene la fotografía en el apartado. La ficha
registra la huella del archivo incluido y conserva la trazabilidad de los
candidatos anteriores como antecedentes excluidos.
Esta especificación es editorial y continúa el plan y la ficha existentes;
no crea una spec funcional ni inicia desarrollo técnico.

Verificación cerrada: compilación canónica correcta, PDF de 38 páginas y
26 referencias citadas, sin advertencias, desbordamientos ni referencias
pendientes. Inspección visual de llamada (página arábiga 3), fotografía íntegra,
pie con atribución y licencia (página 4, física 16), continuidad antes de
2.1.2 e índice de figuras. La huella del archivo incluido coincide con la
descarga institucional. La numeración anterior queda como antecedente; el
inventario vigente tras la incorporación es:

| ID | Número en la memoria | Página arábiga |
|---|---|---|
| FIG-009 | 2.1 | 4 |
| FIG-001 | 2.2 | 5 |
| FIG-002 | 2.3 | 6 |
| FIG-003 | 2.4 | 8 |
| FIG-004 | 2.5 | 12 |
| FIG-005 | 2.6 | 13 |
| FIG-006 | 2.7 | 15 |
| FIG-007 | 2.8 | 16 |
| FIG-008 | 2.9 | 19 |

### Flechas negras y nueva paleta — 2026-10-01

El autor solicita que todas las flechas sean negras y que se sustituya el
verde petróleo por otra gama. Se adopta azul índigo (`5368A3`) para recursos
y procesos, malva (`8A6FA5`) para datos y almacenamiento, y coral suave
(`C47F69`) para decisiones y esperas. Los rellenos son claros y no se exige
usar los tres tonos en cada figura. Se mantienen geometrías, rótulos y tipos
de línea; conexiones adicionales y comprobaciones siguen distinguiéndose
por sus trazos. Las llamadas sobre fotografías también llevan flechas negras.
Las piezas de FIG-005 conservan sus círculos negros. Las convenciones vigentes
se actualizan en las fichas y el README; los registros previos se conservan
como antecedentes.

Verificación: compilación canónica correcta, PDF de 37 páginas sin advertencias,
desbordamientos ni referencias pendientes. Se inspeccionan las ocho figuras en
color y los diagramas de buffer, eventos, validación y búsqueda también en
escala de grises. Se conserva la paginación de la versión anterior.

## Tablas del estado del arte

La tabla vigente es una síntesis bibliográfica, no un resultado de ejecuciones. Su
fuente editable es `../sections/02_estado_arte.tex`, se genera con la
compilación canónica y lleva citas en las filas. No se asigna `FIG-xxx`,
reservado para diagramas explicativos.

| Etiqueta | Apartado y pregunta | Procedencia y límites | Verificación |
|---|---|---|---|
| `tab:cadena-motorizacion` | 2.2: ¿qué recursos y consecuencias de flujo corresponden a cada etapa? | Elaboración propia a partir de fuentes técnicas; siete filas de procesos documentados; las implicaciones describen capacidad y flujo como interpretación de ingeniería, sin una ruta universal ni parámetros del caso. | Fuentes recontrastadas e inspección del PDF el 2026-10-01; revisión estilística y nueva comprobación el 2026-10-02: tabla, encabezados, índice, citas y llamada. En el PDF final de 38 páginas ocupa las páginas arábigas 9–10. |

La tabla `tab:comparacion-enfoques` se retira junto con la síntesis crítica
por decisión del autor del 2026-10-01; no se reubica en 2.4.

El título vigente es «Procesos documentados e implicaciones para la capacidad
y el flujo». Limpieza y control se separan por sus recursos y transferencias,
sin añadir procesos ajenos a 2.2. El contraste por fila se conserva en
[plan de fuentes](plan_fuentes.md).

No se ha añadido un diagrama de ruta: la selección y las precedencias del caso
siguen pendientes y un esquema podría sugerir que ya están confirmadas.
Las figuras integradas arriba explican conceptos o tecnologías documentadas;
no fijan esa ruta ni sustituyen la tabla bibliográfica.

## Unificación de la atribución — 2026-10-02

Se aplica el [plan acordado](../../plans/unificacion-atribucion-figuras-tablas.md)
por petición del autor. Ese archivo se conserva sin modificaciones; este
apartado y `ESTADO.md` registran la ejecución y su cierre. La indicación de
ejecución pendiente del plan corresponde al momento del acuerdo.

`preamble.sty` define `\fuentepropia`, `\fuenteapartir` y `\fuenteadaptada`,
con la puntuación y el comentario opcional establecidos en la
[convención editorial](criterios_redaccion_y_decisiones.md#atribución-de-figuras-y-tablas).
Los nueve pies y sus fichas usan adaptación para FIG-001–FIG-003, FIG-007 y
FIG-009, y elaboración propia a partir de fuentes para FIG-004–FIG-006 y
FIG-008. Se conservan créditos por panel, transformaciones y límites; FIG-009
mantiene The Henry Ford (THF32079), la cita y el enlace de licencia.
Los pies anteriores de las fichas se conservan como antecedentes.

Pie vigente de la tabla `tab:cadena-motorizacion`:

```latex
Procesos documentados e implicaciones para la capacidad y el flujo.
\fuenteapartir{sandvikCylinderHead,thyssenkruppComponents,sandvik2014crankshaft,marpossFenar,ecocleanEcoCtrans,marpossM110,sciemetric2018engine}
```

Las siete claves coinciden con las fuentes de las filas, cuyas citas y contenido
se conservan íntegros. El título breve del índice excluye la atribución.

Verificación: compilación canónica sin errores, advertencias, desbordamientos
ni referencias ausentes; PDF de 38 páginas y 26 referencias. Inspeccionados
visualmente los nueve pies, los índices y las dos páginas de la tabla
(arábigas 9–10, físicas 21–22), con encabezado repetido y filas completas.
Se conserva la numeración y la paginación del inventario de nueve figuras.
Una compilación temporal con el preámbulo real comprueba las tres fórmulas
con y sin comentario, los comentarios vacíos y el uso en argumentos móviles;
las citas múltiples aparecen en corchetes separados y la puntuación es uniforme.
El contraste de fuentes verifica que el capítulo solo cambia en los pies y
que el archivo del plan acordado permanece idéntico.

## Revisión estilística del capítulo (V1, histórico) — 2026-10-02

Se revisaron las llamadas, pies y notas conforme al
[plan de refinamiento](../../plans/refinamiento-estado-del-arte.md). Los rótulos
breves siguen identificando elementos. FIG-002 concentra la precisión sobre
las vistas exteriores; FIG-007 explica el papel de los datos, y FIG-008, la
comparación entre alternativas evaluadas. Los límites de validación y
optimalidad se desarrollan junto a los conceptos en la prosa. El comentario
del pie de FIG-006 describe el ejemplo simbólico y el de FIG-008 conserva su
función de síntesis conceptual. Las fichas afectadas registran las versiones
y la comprobación; geometrías, relaciones, créditos y licencia se conservan.

La tabla mantiene siete filas y siete fuentes, con redacción más conectada
de las implicaciones de culata, cigüeñal y control de calidad. Se revisan su
introducción, pie, encabezados repetidos y la integridad de las filas en las
páginas arábigas 9–10 (físicas 21–22).

En esa fase intermedia V1 la compilación produjo un PDF de **38 páginas** y
26 referencias, con figuras en las páginas arábigas 4, 5, 6, 8, 12, 13, 15, 16 y 19,
y cierre en la página 20. Esa paginación queda superada por la versión V2
tras la ampliación de explicaciones metodológicas, balance de inventario y
ajustes conceptuales solicitados por el autor.

## Revisión del estado del arte V2 — 2026-10-02

Se implementa el [plan V2](../../plans/refinamiento-estado-del-arte-v2.md) a
partir de las observaciones de `Errores-redaccion_EA.md` y las cuatro precisiones
posteriores del autor. Se ajustan las llamadas y el texto explicativo de las figuras:
- **FIG-009 (Highland Park, 1913):** la llamada describe documentalmente la nave
  y los puestos de ensamblaje con piezas y bloques alineados, retirando la
  mención previa al vehículo y excluyendo expresamente en el texto la deducción de
  movimiento continuo, secuencias fijas o transporte mecanizado, en estricto
  cumplimiento de los límites de su ficha (R1–R7).
- **FIG-004:** la prosa detalla los sumandos del tiempo de transferencia $t_{ij}$,
  el cociente cinemático $d_{ij}/v$ y el efecto dinámico del transporte AGV.
- **FIG-005:** se reescribe íntegramente la explicación del desacoplamiento,
  bloqueo después de servicio (*BAS*) y desabastecimiento (*starvation*).
- **FIG-006:** se detalla el avance del reloj por eventos discretos y la
  distinción entre estadísticas por entidad y ponderadas en el tiempo.
- **FIG-007:** se integra el marco de Sargent en el flujo técnico de verificación
  y validación de modelos industriales.
- **FIG-008:** se expone el circuito de búsqueda y evaluación de configuraciones
  de planta sin extrapolar a algoritmos no verificados.

Compilación canónica limpia e inspección del PDF vigente de **42 páginas** y
26 referencias. Las nueve figuras se ubican en las páginas arábigas del PDF:
FIG-009 en la pág. 4, FIG-001 en la 5, FIG-002 en la 7, FIG-003 en la 8,
FIG-004 en la 12, FIG-005 en la 14, FIG-006 en la 18, FIG-007 en la 19 y
FIG-008 en la 22. El capítulo 2 cierra en la página arábiga 24 (física 32).

## Gráficas y tablas de resultados

Cada recurso derivado de una ejecución debe registrar:

1. escenario, configuración, réplicas y semillas;
2. datos de entrada y revisión Git de procedencia;
3. script y comando de generación;
4. transformaciones o agregaciones aplicadas;
5. mensaje que puede sostener y limitaciones;
6. inspección visual al tamaño final del PDF.

Los atlas o tablas extensas se desplazarán a anejos si interrumpen la narración
principal.
