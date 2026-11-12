# Método de verificación virtual del cigüeñal

Este método desarrolla CIG-02E y la distancia a exterior de los conductos,
con el criterio vigente de informar salidas, distancia e incertidumbre sin
imponer espesor resistente. No adopta un amarre, trayectoria o cambio de
diseño. El desbarbado conserva su limitación actual, sin desarrollo adicional.
La [ruta](rutas-fabricacion.md#cigüeñal) y el
[diseño de estudio](diseno-fabricacion-estudio.md) conservan sus antecedentes.

## CIG-02E: cálculo condicional y evidencia pendiente

Reproducir desde la raíz:

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_verificaciones_cig02e.py
.\scripts\uv.ps1 run --locked python -m pytest tests/test_verificaciones_cig02e.py tests/test_distancia_geometrica.py
```

El cálculo consulta el almacén mediante `almacen_datos` y devuelve las huellas
de los documentos consumidos; imprime el resultado sin modificar datos ni
tiempos de ruta. Las huellas identifican antecedentes, no validan sus valores.
Las posiciones y el diámetro de apoyo proceden de la propuesta documental;
su contraste geométrico nominal en H4 se describe más abajo.

Hay dos antecedentes de cargas que no deben confundirse:

| Antecedente | Alcance y uso en esta comprobación |
| --- | --- |
| `casos-comprobacion-amarres.json#/definicion_operativa/CIG-EXT` | Fuerzas hipotéticas Ft=2.000, Fr=1.000 y Fa=±500 N, mayoradas ×2; normal total supuesta 15 kN. Se conservan como escenario heredado, sin acreditarlas como fuerzas reales ni cotas superiores |
| `comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F/area_B_amarre_transmision_y_apoyos/transmision_par_con_fuerzas_C6` | 16,133 N·m del caso excéntrico C6. No acredita las fuerzas de la herramienta R0,8 en CIG-02E y no se traslada a esta criba |

Con Ft mayorada de 4.000 N, los radios preparados documentados R77 y R17
dan 308 y 68 N·m de **solo corte hipotético**. Para las pinzas propuestas en
Ø64,6, una normal conjunta supuesta de 15 kN ofrece 48,45/96,90/145,35 N·m
con μ=0,10/0,20/0,30, si se consume toda la fricción en par. No se asignan
15 kN a cada pinza. Estos valores son aritmética del escenario: ni fricción
medida ni capacidad del amarre real. No hay reserva global para el escenario
de brida con ninguno de esos coeficientes; eso exige revisar cargas y amarre,
sin demostrar inviabilidad ni autorizar aumentar apriete.

Para incluir simultáneamente fuerza axial y par se usa
`Q = sqrt((1000·T/r)^2 + Fa^2)` y se compara con `μ·ΣN`, con T en N·m y r
en mm. Se exige desigualdad estricta para informar reserva ideal. Es una
condición global necesaria del modelo de Coulomb; no basta para demostrar
estabilidad de contactos locales. Un tope solo descarga fuerza axial en el
sentido en que permanezca en contacto; hasta definirlo se calcula sin ayuda
del tope. Fr, peso y flexión requieren equilibrio y contacto separados.

Las bandas propuestas X=[−625;−610] y [−135;−120] dan centros nominales
−617,5 y −127,5 mm. El script equilibra las fuerzas transversales en esos
centros y muestra reacciones firmadas. El corte fuera de su luz exige
reacciones opuestas: no interpretar ambas como compresión de lunetas
unilaterales. Faltan geometría real de pinzas, reparto de normal, área y
presión de contacto, rigidez y ovalización cargada y descargada. No se aplica
automáticamente el límite de 80 MPa de otros contactos.

En el STEP `H4-tras-M3.step` importado en Fusion, SHA-256
`b17782e0e0e65d44019a2bb3aea6b33b17246fc28510e2d43b7f79e1202e45a5`,
las cinco caras cilíndricas R32,3 tienen intervalos X=[−636,5;−567,5],
[−484,5;−453,5], [−370,5;−339,5], [−256,5;−225,5] y [−142,5;−80,5] mm.
Las bandas propuestas [−625;−610] y [−135;−120] están dentro de la primera
y la última, respectivamente. La primera no presenta bucles interiores en
esta cara; la segunda tiene un bucle de boca entre X=−115,4635 y −109,1401,
fuera de la banda, con separación axial nominal mínima de 4,5365 mm.
[fusion_medir_bandas_cig02e.py](../scripts/fusion_medir_bandas_cig02e.py)
reproduce la lectura e informa todos los bucles y sus extremos. Es una
comprobación topológica nominal de H4: no comprueba el amarre real, las
interferencias del útil, la carga, el par ni la transferencia. La huella y la
firma parcial del cuerpo no establecen identidad BRep completa por sí solas.

La cadena nominal documental B0=−658,7, B′=70 y B=−656,7 mm da
B0–B′=728,7 mm, B–B′=726,7 mm y retirada de brida de 2 mm. El residuo
aritmético nulo comprueba signos; no demuestra transferencia. Medir las tres
relaciones de forma independiente, bajo apriete y tras descargar, conservando
eje A y fase C antes de retirar B0 o las cajeras. La medida de B′ debe ser
independiente del tope. La incertidumbre del residuo requiere sensibilidades
con signo y covarianzas de las medidas compartidas; no sumar tres U ni
aplicar RSS suponiendo independencia. El presupuesto A/C no proporciona el
límite axial. Sin límite de dueño e incertidumbre demostrada, no aceptar ni
rechazar la cadena axial.

### Entrega geométrica necesaria de Terra

| Bloque | Resultado concreto para continuar |
| --- | --- |
| Identidad | Archivo y SHA-256, revisión, unidades, transformación y cuerpos; identidad geométrica de caras, sin trasladar índices Fxxx entre importaciones |
| Trayectoria | Separar cono, labio, cuello, brida y retirada de cajeras. Por tramo: estado previo y posterior, pose del conjunto comercial, filo activo, entrada, corte, enlace y salida |
| Retirada y protección | Generación por el filo activo con giro de pieza, no por disco o toro completo; residuo respecto al objetivo y conservación de Ø64,6 y reservas. Identificar esquina viva pendiente sin añadir radio o ranura |
| Interferencias | Mango y superficies no cortantes contra material previo y útil; pieza/útil en maniobra. Registrar mínimos, poses y errores del kernel. El solape plaquita–material no distingue corte de colisión |
| Continuidad | Barrido continuo o cota justificada del error entre poses. El refinamiento de muestras por sí solo no acredita los intervalos no comprobados |
| Amarre y transferencia | Superficies y longitudes conservadas de las dos pinzas, envolvente constructiva y acceso del tope B′, estados de carga antes y después de soltar cada extremo; arrastre efectivo antes de perder las cajeras |
| Cargas | Puntos y radios efectivos de filo por tramo y estado. Con ellos se revisan los escenarios de equilibrio; las fuerzas y fricción necesitan evidencia propia |

La [ruta](rutas-fabricacion.md) conserva 121,447 s de proceso y 425,447 s de
residencia como equivalente de 180 mm. Ningún tiempo local se añade mientras
no se separe el recorrido que ya comprende extremos, cajeras y transición.

## Distancia de los conductos a exterior

Definir primero los conjuntos medidos. Para la pared completa de un conducto
abierto y la superficie exterior, el contacto en la boca prevista da distancia
global cero. Quitar únicamente la arista común no garantiza una distancia
positiva: puntos interiores arbitrariamente próximos conservan ínfimo cero.
Un cero global en una boca no prueba una salida adicional; tampoco se oculta
seleccionando caras favorables. Las antiguas `distancias_caras` no sustituyen
esta definición.

Terra debe agrupar por eje y adyacencia las caras segmentadas de cada taladro,
identificar bocas previstas, nudos, fondos y puntas, y distinguir pared de
conducto, exterior y superficies artificiales de corte. Cada mínimo debe
conservar ambos puntos XYZ, entidades, unidades, dominio y exclusiones, método,
estado del kernel y evidencia de que el segmento atraviesa material si se
interpreta como ligamento. La distancia entre dos superficies sin esa última
comprobación puede atravesar otro conducto y no representa material macizo.

Como dominio interior complementario se propone la pared expuesta desde el
plano normal a cada eje que pasa por su nudo hasta su fondo, incluida la punta.
Usar la pared real de la unión de ambos taladros: no incluir paredes ficticias
que desaparecen en su intersección ni las tapas artificiales del recorte.
Esta región está ligada a la intersección y los fondos, no a un retiro
arbitrario de la boca. Informar su mínimo como **local nudo–fondo**, junto al
global, sin atribuirle el mínimo de toda la red. No cubre el trayecto
boca–nudo. Cualquier otro dominio necesita una frontera geométrica explícita
y conservar su alcance; no cambia el criterio aceptado por el usuario.

Separar nominal, envolvente tolerada y sensibilidad de punta a 120° en los
resultados. La envolvente no es una incertidumbre estadística ni una
certificación del taladro real. Comprobar identidad y condiciones de cada
antecedente antes de reutilizarlo. Ni ausencia de caras ajenas en un ensayo
anterior ni comunicación positiva dan el mínimo de distancia actual.

### Criba nominal de caras posteriores al cruce

Se importó en un documento nuevo de Fusion `ciguenal-estudio.step`, SHA-256
`ce74995434d7b111fb24bddace6e8ac4be44984560e83a24ed0d108d7399ba44`.
El sólido importado contiene 176 caras y 3.552,029499 cm³. En esa importación,
las 24 primeras caras representan los ocho taladros y sus puntas: las
adyacencias de las caras cilíndricas exteriores identifican ocho bocas en las
caras 95, 103, 111, 125, 139, 147, 155 y 163. Los índices son locales a
esta importación y no deben trasladarse a otra revisión.

Se consultaron las caras cilíndricas posteriores a cada cruce y los conos de
punta completos frente a cada una de las 152 caras restantes, 608 pares por
red. Fusion devolvió los siguientes candidatos nominales:

| Red | Caras de conducto de esta importación | Candidato local, mm |
| --- | --- | ---: |
| 1 | 19, 20, 22, 23 | 13,839 |
| 2 | 13, 14, 16, 17 | 13,815 |
| 3 | 7, 8, 10, 11 | 9,820 |
| 4 | 1, 2, 4, 5 | 13,815 |

[fusion_medir_fondos_conductos.py](../scripts/fusion_medir_fondos_conductos.py)
reproduce la consulta mediante MCP Fusion sobre el STEP importado, comprueba
la huella del archivo, la firma del cuerpo y las adyacencias de boca, y emite
los dos puntos y las caras de cada candidato. La consulta posterior
`isPointOnFace` sin tolerancia explícita rechaza algunos puntos devueltos por
`measureMinimumDistance`, incluidos puntos de borde. Con la tolerancia de
punto comunicada por Fusion, 0,00001 mm, los acepta y su evaluador sitúa los
parámetros dentro de las caras. Esto contrasta la pertenencia con esa tolerancia,
pero no demuestra el mínimo global ni la cota de error. En cada segmento entre esos puntos,
999 muestras interiores resultaron dentro del sólido. El muestreo no demuestra
continuidad entre muestras. La huella del archivo y la firma del cuerpo tampoco
prueban por sí solas identidad BRep completa con el documento activo.

Este dominio está definido por caras topológicas posteriores al cruce, no por
el plano de nudo propuesto arriba; incluye las puntas completas y no cubre el
trayecto entre cada boca y el cruce. Por ello no es el mínimo de la red completa
ni constituye un espesor resistente. La medida es nominal, sin envolvente de
fabricación ni incertidumbre numérica determinada. Las ocho adyacencias
identifican bocas en este CAD, no verifican las salidas de una pieza real ni
de todas las geometrías toleradas.

### Candidatos en el trayecto boca–cruce

Una revisión independiente señaló proximidad entre la pared de entrada de
muñequilla y el acuerdo exterior del apoyo. La consulta de los pares de caras
18–96, 12–112, 6–140 y 0–156 en Fusion devuelve, respectivamente, 2,142;
2,142; 5,943 y 2,142 mm para las redes 1 a 4. El script
[fusion_medir_proximidad_cruces.py](../scripts/fusion_medir_proximidad_cruces.py)
repite esos pares y guarda en su salida coordenadas y comprobaciones. Sus
999 muestras interiores por segmento quedan dentro del sólido. La consulta
sin tolerancia explícita rechaza uno o ambos puntos; al indicar la tolerancia
de punto de Fusion, 0,00001 mm, los acepta, y los parámetros obtenidos están
dentro de ambas caras. Los valores son candidatos, no mínimos globales validados; tampoco cubren
todas las parejas ni incluyen incertidumbre. Identifican una zona que la
criba de fondos anterior no estudia.

La lectura antigua de 10 mm en las redes 1, 2 y 4 y 2 mm en la red 3 para
el nudo frente a ciertas caras planas debe tratarse con cautela: Fusion
devuelve esos puntos en el plano subyacente, pero `isPointOnFace` con la
tolerancia de punto y la prueba paramétrica los rechazan en las caras finitas.
Esa lectura no establece la distancia a la cara recortada
ni la red más próxima al exterior. Los registros históricos se conservan;
no se extrapola esta observación a otras mediciones sin comprobarlas.

### Contraste nominal de los cuatro pares

La repetición en una importación temporal nueva del mismo STEP, en Fusion
2706.1.17, conserva 2,142012052 mm en las redes 1, 2 y 4 y 5,942964512 mm
en la red 3. La medida entre copias temporales de las caras y la distancia
euclídea entre los XYZ coinciden con la medida original en los dígitos
devueltos. Todos los extremos pasan pertenencia con 0,00001 mm y la prueba
paramétrica. Esta concordancia del mismo kernel es un contraste, no una
validación independiente ni una cota de error.

[fusion_contrastar_pares_ligamento.py](../scripts/fusion_contrastar_pares_ligamento.py)
se ejecuta mediante MCP sobre una importación nueva del STEP indicado arriba.
La evidencia íntegra está en el almacén como
`data/fabricacion/resultados/contraste-pares-ligamento.json`: conserva XYZ,
ejes, radios, bocas adyacentes, versión y resultados crudos. No crea ni
modifica geometría. Antes de ejecutarlo se importa el STEP con
`ImportManager.importToNewDocument`; se cierra únicamente ese documento
temporal sin guardar al finalizar. Las caras exteriores son toros de radios
mayor 33,5 y menor 1,5 mm, con eje X.

La recta de cada segmento se intersectó con las 176 superficies subyacentes,
filtrando por pertenencia a la cara finita y parámetro entre sus extremos.
No aparecieron cruces a más de 0,00001 mm de los extremos. Los cruces
devueltos junto a algunos extremos distan menos de 4·10⁻¹⁴ mm de ellos;
se conservan sin borrarlos. Los cuatro puntos medios están dentro del sólido
(`PointInsidePointContainment=0`). Esto mejora el muestreo anterior para esos
segmentos, pero depende del mismo kernel y no acredita una cota de completitud
de intersecciones ni continuidad certificada.

El juicio crítico independiente de Grok 4.7 high confirma que son separaciones
locales alcanzables, no mínimos de la red, y exige conservar puntos y
contrastar el segmento. Gemini 4 Hydrogen high coincide en la cobertura
incompleta y advierte que `getParameterAtPoint` puede proyectar sobre la
superficie: `isParameterOnFace` comprueba ese parámetro, no la pertenencia 3D
del punto original. Se incorporan el contraste de segmentos y el residuo de
reconstrucción XYZ desde UV; la pertenencia sigue comprobándose con
`isPointOnFace`. Los ocho residuos de reconstrucción son menores de
4·10⁻¹⁴ mm: se conservan como diagnóstico, no como precisión acreditada.
Ambas revisiones son documentales, sin ejecución independiente
de Fusion. Sus dictámenes se conservan resumidos en el registro de evidencia.

La [documentación de getParameterAtPoint](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/SurfaceEvaluator_getParameterAtPoint.htm)
explica la proyección al punto más próximo; la de
[isPointOnFace](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/BRepFace_isPointOnFace.htm)
describe la comprobación con recortes y tolerancia. No se adopta la propuesta
de Gemini de tratar una discrepancia con un cálculo analítico como cota del
error del kernel: esa discrepancia sería un diagnóstico hasta demostrar las
cotas de ambos métodos. Tampoco se califica el margen nominal como estrecho
sin un criterio de aceptación y una envolvente completa.

El resultado proporcionado de esta fase es por tanto parcial: el global de
pared completa frente a exterior tiene distancia cero por las bocas previstas;
los cuatro pares tienen la evidencia nominal anterior. Un mínimo positivo
general requiere definir una exclusión con frontera geométrica y comprobar
todo su dominio, incluido el otro taladro y el resto del exterior. Excluir
solo la arista de boca conserva ínfimo cero. El dominio nudo–fondo sigue siendo
una propuesta distinta, no el dominio de estos cuatro pares. No hay cotas
acreditadas de importación, optimización ni geometría tolerada, ni presupuesto
metrológico: **U permanece sin determinar**. Completar esos elementos excede
una repetición local proporcionada; no se declara cerrada la comprobación,
no se impone espesor resistente y no se inicia CIG-02E por este resultado.

### Cotas numéricas e incertidumbre

Sin medición validada y sin presupuesto no se informa U. Registrar tolerancias
del kernel/importación, método de mínimo, discretización y cobertura completa,
comparación con geometría analítica cuando proceda y refinamientos. La
diferencia entre dos refinamientos es diagnóstico de convergencia, no una
cota demostrada ni una U. Los decimales devueltos no acreditan precisión.

Si se justifican cotas de Hausdorff `eD` y `eE` entre los conjuntos completos
medidos y sus referencias, la desigualdad triangular permite acotar su
distancia en `[max(0,d−eD−eE); d+eD+eE]`. Esto sigue de desplazar cada extremo
del segmento como máximo su cota y repetir el razonamiento en ambos sentidos.
[acotar_distancia_geometrica.py](../scripts/acotar_distancia_geometrica.py)
reproduce esa propagación y deja el intervalo sin valor si falta una cota.
Es un intervalo determinista condicionado, **no incertidumbre expandida**.
No introducir valores de prueba como si fueran cotas del STEP. Uso con valores
justificados: `scripts/uv.ps1 run --locked python scripts/acotar_distancia_geometrica.py --distancia-mm d --cota-dominio-mm eD --cota-exterior-mm eE`,
sustituyendo los tres símbolos por números respaldados por evidencia.

El informe de geometría debe separar: mínimo global y contactos previstos;
mínimos locales y dominios; salidas adicionales; cotas numéricas justificadas;
U y presupuesto si existen, o estado pendiente. Para pieza física se requiere
además un método metrológico y su presupuesto propio. No convertir una
distancia positiva local o una cota numérica en espesor resistente, capacidad
de proceso o aceptación del desbarbado.
