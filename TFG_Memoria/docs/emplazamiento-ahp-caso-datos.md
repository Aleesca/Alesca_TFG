# Caso: CAD y materiales de culata y cigüeñal

Este documento describe los STEP originales, las masas usadas en el
predimensionado de emplazamiento y las decisiones de material del caso.
Para definir las operaciones actuales se usa la
[base CAD de mecanizado](../../data/cad/README.md#base-para-las-operaciones-de-mecanizado).
La comparación de emplazamientos está en la memoria.

## CAD de referencia y contraste de materiales BMW/Toyota

El usuario identifica `data/cad/` como referencia exacta y confirma que los
STEP representan piezas finales: el procesamiento del caso se refiere al
cuerpo de la culata y al cigüeñal. El conjunto de culata también contiene
tapa, colector, junta, válvulas, platillos, muelles y levas; no se suman sus
geometrías o masas al cuerpo «Culata» ni se incorporan como nuevas familias
de fabricación. Sus unidades geométricas declaradas son milímetros.

| Archivo | Exportación | Lectura y límite |
|---|---|---|
| [Culata.step](../../data/cad/Culata.step) | 2026-09-29T13:42:10+02:00. | AP214, exportador Autodesk; nueve tipos de producto bajo el conjunto raíz. Declara atributos «Acero» y densidad 7.850 kg/m³, sin validación metalúrgica. No se aplica ese atributo como decisión de material de la culata. |
| [Ciguenal.step](../../data/cad/Ciguenal.step) | 2026-09-29T13:20:46+02:00. | Un sólido; representación de material #2961 «Acero» y densidad #2956 de 7.850 kg/m³. El estilo «Acero - Satinado» es visual: no acredita grado, tratamiento ni rugosidad funcional. |

La geometría proporcionada evita buscar otra pieza o motor comercial. El
[medidor por nombre de producto](../../scripts/emplazamiento/medir_cad_emplazamiento.py)
usa el lector BREP opcional `cadquery-ocp-novtk` 8.0.1.0.0, importa un único
sólido, normaliza a milímetros y mide las superficies, sin usar extremos de
puntos STEP.

| Cuerpo original | Envolvente XYZ alineada a los ejes importados, mm | Medición |
|---|---:|---|
| Culata | 566,90 × 270,00 × 80,56 | [envolventes-productos.json](../../data/cad/envolventes-productos.json) |
| Ciguenal v1 | 726,70 × 152,00 × 160,00 | [envolventes-productos.json](../../data/cad/envolventes-productos.json) |

Son envolventes del cuerpo acabado en su definición importada, no del bruto,
utillaje, embalaje ni una orientación óptima. Las preformas, referencias y
requisitos actuales se describen en el
[diseño de fabricación](../../docs/diseno-fabricacion-estudio.md).

### Estimación nominal de masa del cigüeñal

El predimensionado utilizó un volumen nominal de 3.549.812,53 mm³.

Se adopta para esta estimación la densidad **típica de 7.800 kg/m³** de la
ficha 42CrMo4 de Ovako [RC-22], p. 2, revisada el 2026-02-03 y reconsultada
el 2026-10-15. La expresión `m = V_mm3 × rho_kg/m3 / 10^9` da
**unos 27,7 kg por cuerpo final** como hipótesis nominal.
No es masa de preforma ni carga máxima; no valida por sí sola un bastidor,
robot o amarre. La densidad típica tampoco caracteriza la tolerancia de un lote.
Los STEP originales permanecen sin modificar.

Para la culata se adopta el volumen de Fusion registrado a continuación.
La masa preliminar de ese volumen se calcula en el apartado siguiente.

### Volumen de culata en Fusion

El predimensionado utilizó la lectura en Fusion del componente «Culata», con
un cuerpo sólido y 785 caras, sin sumar el ensamblaje ni usar su masa
asociada al material original «Acero».

Se usaron **5.338,60812 cm³**, calculados por Fusion 2705.1.30 con precisión
VeryHigh.
La API describe VeryHigh como precisión de cálculo de ±0,01 %; no es una
cota de error de la geometría importada ni de masa.

### Masa preliminar de culata

El usuario acepta el 2026-10-15 una aproximación de masa para predimensionado
con la densidad de referencia de Raffmetal [RC-31]: **2.660 kg/m³**, publicada
para EN AB/AC-45500, AlSi7Cu0,5Mg. La ficha califica sus propiedades físicas
como aproximadas; no acredita la identidad exacta del grado BMW ni la
condición T5 elegida. Su uso se limita a esta estimación preliminar, sin
cambiar material o condición de suministro.

Multiplicar el volumen de Fusion en mm³ por la densidad en kg/m³ y dividir
entre 10⁹ da **14,20 kg por cuerpo final**, que equivale a unas **4.260 t/año** para
300.000 piezas buenas. La masa de preforma, los rechazos, los embalajes y
las cargas máximas requieren datos propios.

[RC-31]: https://www.raffmetal.com/wp-content/uploads/sites/4/EN-45500-AlSi7Cu05Mg-1.pdf

Las cotas permiten un cribado limitado: el PM2 citado admite longitud de
pieza hasta 500 mm y no cubre los 726,70 mm del cigüeñal. La caja de pieza
500 × 400 × 300 mm de EcoCflex tiene diagonal 707,11 mm, menor que esa
extensión: tampoco puede alojarlo mediante rotación. Esto descarta esas
configuraciones para ese cuerpo, sin seleccionar otra máquina ni decidir
admisibilidad de los inmuebles. La culata requiere comprobar orientación,
amarre y superficies accesibles; comparar solo tres longitudes no acredita
su procesabilidad.

**Materiales solicitados:** el usuario pide referencias actuales de BMW y
Toyota. La atribución se mantiene por componente y fuente:

| Original y localizador | Evidencia utilizable | Límite |
|---|---|---|
| Toyota Motor Manufacturing UK, *Deeside Engine Plant* [RC-07], apartados de fundición y mecanizado, página con producción de 2025. | Lingotes de aluminio se funden e inyectan para fabricar culatas y bloques; después pasan al mecanizado de precisión. Respalda la clase de culata de aluminio fundida. | No publica grado de aleación ni material del cigüeñal. Los 44 s de montaje del motor y el agregado de seis líneas no son ciclos o recursos transferibles al cuerpo de culata. |
| BMW M, *M3 and M4: Engine Details* [RC-08], 2021-02-04, respuestas sobre cigüeñal y procesos. | El S58 utiliza cigüeñal forjado; distingue las piezas internas forjadas de culata y bloque obtenidos por fundición. | No da aleación de culata ni demuestra que toda la gama BMW/Toyota tenga idénticos materiales. Su masa de cigüeñal no se asigna al STEP. |
| BMW Group Technical Training, *S58 Engine* [RC-09], estado de información febrero de 2019; §4.2.1, página impresa 23, copia del original OEM alojada por tercero. | Identifica acero 42CrMoS4Mod y nitrocarburizado gaseoso en aquella variante S58. Permite respaldar la clase de acero para el ejemplo BMW. | La especificación y tratamiento son de esa variante y fecha. No se adoptan como grado/tratamiento del CAD ni como operación dentro del recinto. |
| BMW Group, *The new 2025 BMW M4 CS* [RC-19], comunicado fechado 7 mayo 2024, portal 8 mayo; apartado del motor de seis cilindros. | Identifica el S58 y su cigüeñal forjado en el modelo 2025. Actualiza el respaldo del proceso de forja más allá del artículo de 2021. | No publica grado ni tratamiento. El núcleo de culata impreso 3D no equivale a fabricar el cuerpo metálico por impresión. |

**Material decidido para el cigüeñal:** acero forjado 42CrMo4 +QT.
**Material decidido para la culata:** aleación de aluminio fundida
AlSi7MgCu0.5 T5, conservando el atributo «Acero» del STEP como metadato
original. Las condiciones elegidas se detallan en los apartados siguientes.
La selección se mantiene separada
de los atributos de los STEP. No se afirma que la fuente
Toyota confirme acero forjado para su cigüeñal; el material de ese componente
no quedó documentado en los originales públicos examinados.

La delimitación de operaciones queda aceptada por el usuario: para culata,
solo el cuerpo, sin instalar válvulas, levas, tapa ni colector; para cigüeñal,
mecanizado, rectificado, equilibrado, lavado y control, con la inducción
localizada descrita abajo. Las tolerancias y los ciclos siguen sin especificar.
El 2026-10-15 el usuario concreta que tampoco se instalan asientos o guías:
se mecanizan sus alojamientos y se entrega el cuerpo lavado y controlado;
la instalación de esos elementos pertenece a una etapa posterior externa.

Las rutas revisables dentro de esa delimitación son: para culata, recepción de preforma, referencias y
amarres, mecanizado de caras/alojamientos/taladros, desbarbado, lavado y control;
para cigüeñal, recepción de preforma, centrado, torneado/fresado, taladrado de
aceite, rectificado, equilibrado, desbarbado, lavado y control. La instalación
de asientos/guías queda fuera de la planta por decisión explícita. Los
tratamientos superficiales del cigüeñal se concretan mediante la elección
posterior de inducción localizada dentro de la planta, descrita abajo.
Nitrocarburizado y rolado no forman parte del BASE elegido.

[RC-07]: https://www.toyotauk.com/deeside/
[RC-08]: https://www.bmw-m.com/en/topics/magazine-article-pool/bmw-m3-m4-motordetails.html
[RC-09]: https://www.billswebspace.com/ST1926%20S58%20Engine.pdf
[RC-19]: https://www.press.bmwgroup.com/usa/article/detail/T0441789EN_US/the-new-2025-bmw-m4-cs?language=en_US

### Condición del bruto y tratamientos de superficies

El contraste de ruta distingue el acondicionamiento metalúrgico del forjado
y las operaciones que afectan a superficies ya mecanizadas. ALFING [PC-01],
apartado de proceso general, separa tratamiento del bruto, mecanizado previo
e intermedio, tratamiento superficial y acabado. Su cadena empresarial
permite justificar esa distinción; no selecciona una combinación para el
CAD ni transfiere la secuencia de cigüeñales grandes a nuestra pieza.

BMW documenta nitrocarburizado gaseoso para una variante S58 de 2019
[RC-09]. El documento Toyota *ENGINE – 1KD-FTV AND 2KD-FTV ENGINES*,
§8, p. EG-119 [RC-20], describe radios de muñones y apoyos terminados por
rolado. Es un original técnico alojado por tercero, sin fecha editorial
recuperada; acredita esa variante, sin demostrar una práctica actual
universal o el orden relativo al rectificado. No se combinan automáticamente
ambas operaciones en la ruta del caso.

La compra de un forjado con material y condición de entrega especificados
no garantiza que estén realizados todos los tratamientos finales. Tampoco
puede darse por conservada una capa tratada si el mecanizado posterior la
elimina. El grado nominal del cigüeñal ya está fijado en 42CrMo4 +QT,
según la decisión registrada a continuación. El 2026-10-15 el usuario adopta
inducción localizada dentro de la planta, después del mecanizado previo y
antes del rectificado final, con controles. Es una hipótesis de proceso
respaldada por la aptitud del 42CrMo4 [RC-22] y el tratamiento de cigüeñales
automotrices descrito por ALFING [PC-01], pp. impresas 36–37. No se deduce
como exigencia funcional del STEP ni práctica universal BMW/Toyota.

La ruta BASE incorpora la célula de inducción y temple localizado, inspección
de dureza/capa, fisuras y deformación, y acabado posterior. Se especificarán
zonas, profundidad residual tras rectificado, receta de temple, refrigeración
y revenido posterior si procede. No se suma un horno genérico ni se adoptan
tiempos, durezas o potencias sin esa definición. Nitrocarburizado y rolado
quedan excluidos del BASE, sin afirmar que sean técnicamente innecesarios
para cualquier motor. La célula y sus auxiliares quedaron registradas como necesidad del programa.
El programa vigente y las condiciones abiertas están en la
[definición del emplazamiento](../../docs/definicion-emplazamiento.md#estado-de-la-decisión).
Esta ficha no dimensiona esa célula ni desarrolla la ruta de mecanizado.

Para culata, GROB [CD16] acredita montaje de asientos/guías en la línea
Daimler Mannheim de 2017. El caso adopta otra frontera: el usuario deja
esa instalación fuera de la planta y mantiene solo el mecanizado del cuerpo.
Se conserva también la exclusión de válvulas, levas, tapa y colector.

[RC-20]: https://www.jdmfsm.info/Auto/Japan/Toyota/Hilux%20Surf/Service%20Manual%20HTML/ncf/pdf/m_eg_0116.pdf

### Grado de acero BASE y condición de entrada

El usuario adopta **42CrMo4 (1.7225), forjado y recibido en condición +QT**,
templado y revenido por el proveedor antes del mecanizado, como hipótesis
nominal del caso BASE. La ficha original AUSA [RC-21] publica esa condición
de suministro, maquinabilidad en estado bonificado y cigüeñales entre sus
aplicaciones comunes. La ficha Ovako [RC-22], revisada el 2026-02-03,
documenta forja en caliente, bonificado y aptitud para endurecimiento por
inducción de su material. AUSA no muestra fecha editorial.

La combinación constituye una hipótesis industrial para el estudio,
no una validación de resistencia/fatiga del cigüeñal CAD. Las fichas se
refieren a productos siderúrgicos y no certifican esa preforma concreta.
No se copia una propiedad de barra según su diámetro como si describiera
la sección del forjado, ni se prescribe inducción por la sola aptitud del
acero. +QT del bruto tampoco resuelve el acabado superficial o el rolado.

No se considera equivalente al 42CrMoS4Mod del BMW S58, cuya composición
modificada no consta en RC-09. Se conserva el metadato STEP sin alterarlo.
La respuesta explícita fija el grado nominal y condición de entrada;
no introduce otra sensibilidad ni sustituye los siete escenarios existentes.
Quedan por justificar zonas funcionales, tratamientos superficiales,
tolerancias, sobrematerial y parámetros de operación. La condición +QT
corresponde al proveedor del bruto; no se suma un horno para realizarla
en nuestra planta.

[RC-21]: https://www.ausasteel.com/fichas/Alloyed-Steel-42CrMo4-QUENCHED-TEMPERED-AUSA.pdf
[RC-22]: https://steelnavigator.ovako.com/steel-grades/42crmo4/pdf?variantIDs=50

### Aleación de culata BASE y condición de entrada

El usuario adopta **AlSi7MgCu0.5 T5, fundida por gravedad**, recibida del proveedor
en esa condición antes de mecanizar, como hipótesis nominal BASE. BMW Group
Technical Training, *B58TU Engine*, estado de información julio de 2018,
§2.1.1, p. impresa 5 [RC-23], identifica esa combinación en la culata del
B58TU y describe el molde de acero y arena. El original OEM está alojado
en una copia de Bimmerpost. Toyota Deeside RC-07 mantiene el respaldo de la clase de
aluminio fundido, sin revelar grado o condición térmica.

La fuente BMW no acredita la aleación vigente de toda la gama BMW/Toyota
en 2026. Se utiliza como referencia industrial identificable, conservando
el cuerpo CAD y sin seleccionar un motor comercial. La condición T5 a
la recepción es la frontera de suministro elegida para nuestro caso,
no un contrato encontrado ni un dato del STEP. Fundición y preparación
de esa condición permanecen en el proveedor, sin añadir hornos a
la planta de mecanizado.

La aceptación explícita del 2026-10-15 cierra la consulta de grado y condición
de entrada de la culata. No se fija T6 por defecto, una equivalencia
normalizada, densidad, resistencia o ciclo térmico a partir de la notación.
Las propiedades de la preforma y las zonas funcionales/tolerancias siguen
por definir. La referencia tampoco incorpora colector, válvulas o levas
ni transfiere la geometría del B58TU a la pieza del caso.

[RC-23]: https://f30.bimmerpost.com/forums/attachment.php?attachmentid=2120404&d=1565745080
