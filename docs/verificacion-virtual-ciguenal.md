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
su contraste con la revisión geométrica actual queda pendiente.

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
