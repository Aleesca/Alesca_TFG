# Desarrollo del tratamiento térmico del cigüeñal

## Objetivo y alcance

Desarrollar una receta preliminar fundamentada de inducción, temple,
enfriamiento y, si corresponde, revenido de los apoyos y muñequillas del
cigüeñal. Definir equipo, montaje, controles y tiempos, incluida la relación
con la reserva de rectificado y la capa final requerida. Este archivo
desarrolla la intención térmica de
[intenciones-limites-fabricacion.md](intenciones-limites-fabricacion.md).
Planifica trabajo pendiente; no acredita su ejecución ni cualifica una
instalación industrial.

Conservar material, estado +QT recibido, geometría y requisitos vigentes.
No añadir un horno para obtener el +QT de suministro. Cualquier alternativa
que cambie material, tratamiento o requisitos de pieza deberá plantearse al
usuario antes de aplicarla.

Tomar los desarrollos del montaje excéntrico y de los conductos como
antecedentes. El estudio térmico puede avanzar con sus dependencias
identificadas; la pieza sigue retenida antes de inducción mientras no esté
justificada la liberación de los conductos. No reabrir esos desarrollos
salvo una incompatibilidad concreta con el tratamiento propuesto.

El rectificado se revisa en cuanto a reserva, secuencia, apoyos y controles
que dependan del tratamiento. Quedan fuera el desarrollo de otras
operaciones, la memoria `.tex`, el CAM de producción, la ejecución de FEM,
la generación de mallas y la simulación de planta.

## Base de trabajo y límites conocidos

Reutilizar antes de medir o buscar de nuevo:

- [Ruta de fabricación](../docs/rutas-fabricacion.md),
  [contexto](../docs/contexto-fabricacion.md) y
  [diseño de estudio](../docs/diseno-fabricacion-estudio.md), con sus
  referencias a materiales y requisitos en los documentos dueños.
- [Soluciones de procesos posteriores](../data/fabricacion/soluciones-procesos-posteriores.json),
  especialmente `induccion` y `rectificado`, y su
  [generador](../scripts/calcular_soluciones_procesos_posteriores.py).
- [Operaciones y supuestos](../data/fabricacion/operaciones-estudio.json),
  [casos de amarre](../data/fabricacion/casos-comprobacion-amarres.json),
  especialmente CIG-TERM y CIG-RECT, y
  [protocolo de rigidez](../docs/rigidez-amarres.md).
- [Base CAD](../data/cad/README.md#base-para-las-operaciones-de-mecanizado),
  [mediciones guardadas](../data/fabricacion/mediciones-cad-operaciones-fusion.json),
  [fuentes de procesos](../data/fabricacion/fuentes/planificacion-procesos/soluciones-procesos/fuentes-soluciones-procesos.json),
  [script de ruta](../scripts/calcular_ruta_completa.py) y
  [tiempos calculados](../data/fabricacion/tiempos-ruta-estudio.json).

La receta actual es un escenario calculado, no una receta ratificada. El
modelo de calentamiento no predice HRC ni d450. Los tiempos añadidos de
temple y enfriamiento son hipótesis; no demuestran una temperatura segura
de manipulación. El encaje de la caja del cuerpo en la FLEX 1.5 excluye
platos, apoyos, inductor y ducha, y no selecciona esa máquina.

R sigue parametrizado. La hipótesis de 170 °C durante 2 h no está adoptada,
y su permanencia no equivaldría al ciclo completo. Debe revisarse la
formulación que condiciona el revenido solo a salir del intervalo de dureza:
alcanzar la dureza objetivo no constituye por sí solo fundamento para
omitirlo. Las decisiones térmicas deben justificarse durante el desarrollo.

## Intenciones de desarrollo

### 1. Fijar el estado de entrada y las zonas de tratamiento

Relacionar las cinco zonas de apoyo y las cuatro muñequillas con sus
superficies, diámetros previos, anchos, acuerdos, conductos próximos y
reservas. Distinguir zonas que deben endurecerse, transiciones y superficies
que deben conservar su estado. Consultar los requisitos vigentes, incluidos
dureza, capa final y condición del núcleo, sin crear nominales nuevos.

Separar propiedades justificadas del 42CrMo4 +QT, datos de recepción de lote
y supuestos del cálculo. Definir qué información de suministro necesita
la receta y cómo condiciona la propuesta si no está disponible.

Reutilizar las mediciones suficientes. Si hace falta ampliar geometría,
usar MCP Fusion, comprobar documento, cuerpo y revisión y mantener los
originales sin modificar. No trasladar índices de caras entre importaciones.

### 2. Concretar inductores, giro, apoyos y equipo

Definir la geometría funcional de inductor y ducha por familia de zona,
entrehierro, posición axial, alimentación y movimientos. Identificar las
dimensiones justificadas y las pendientes de diseño del proveedor. Examinar
acuerdos, hombros, bocas y cambios de sección sin extender el modelo de
un cilindro uniforme a toda la pieza.

Concretar sujeción por extremos, referencia axial, libertad de dilatación,
apoyos activos y secuencia de retirada o cambio. Evitar apoyar sobre la
zona caliente o recién tratada sin justificación. El montaje mecánico de
torneado no acredita su compatibilidad térmica ni electromagnética.

Comprobar el giro completo y las aproximaciones para apoyos coaxiales y
muñequillas excéntricas, incluyendo pieza, platos, apoyos, inductor, ducha y
elementos estacionarios. Justificar resolución y márgenes si se muestrea
el giro. Revisar cargas, contacto, deslizamiento y dilatación en CIG-TERM,
sin confundir equilibrio con deformación tras descarga.

Contrastar una máquina comercial o definir una especificación funcional
justificada: dimensiones útiles, giro, masa, potencia y frecuencia,
refrigeración, temple, movimientos y regulación. Distinguir potencia del
generador, potencia acoplada y flujo térmico del modelo. No adoptar un
ciclo de catálogo como duración de esta pieza.

### 3. Fundamentar calentamiento y temple

Revisar el modelo existente, sus propiedades, condiciones de contorno y
dominio de validez. Distinguir profundidad térmica o austenizada de capa
endurecida. Examinar sensibilidad a propiedades y acoplamiento, efectos de
geometría y límites para representar núcleo, acuerdos y proximidad de los
conductos. No exigir un modelo más complejo si uno sencillo permite una
conclusión acotada; si no basta, delimitar qué conclusión impide.

Seleccionar frecuencia, potencia, duración, giro y orden de tratamiento con
fundamento técnico. Definir temperatura o condición objetivo, método de
regulación y límites de sobrecalentamiento. Justificar el comportamiento
buscado del núcleo y el efecto acumulado de tratar zonas próximas.

Concretar medio de temple, concentración si procede, temperatura, caudal,
distribución, demora desde el fin del calentamiento y duración. Relacionar
su aplicación con cobertura, accesos y repetibilidad. Distinguir parámetros
propuestos, márgenes de estudio y demostración externa de respuesta
metalúrgica; no convertir una prueba futura en evidencia ya disponible.

### 4. Resolver enfriamiento, revenido y término R

Definir enfriamiento posterior, drenaje y condición de manipulación o
transferencia, con un criterio observable o medible. Justificar el tiempo
asignado o conservarlo como término condicionado. No inferir temperatura
segura de una espera fija ni trasladar automáticamente los 180 s actuales.

Determinar con fundamento si la inducción localizada sobre el +QT recibido
requiere revenido. Examinar esa necesidad junto con dureza, integridad y
estado metalúrgico buscados; no limitar la decisión al resultado HRC de
una probeta. Si se propone omitirlo, justificar expresamente las condiciones
y límites de esa propuesta.

Si corresponde revenido, proponer temperatura, permanencia, demora respecto
al temple, recurso y unidad de carga coherentes. Definir cómo se alcanza y
comprueba la condición de permanencia, además de carga, calentamiento,
enfriamiento y descarga. Separar residencia de pieza y ocupación del recurso;
dividir por lote únicamente lo que realmente se comparta.

Acotar R mediante escenarios técnicamente fundamentados cuando sea posible.
Si faltan entradas esenciales, conservar la expresión parametrizada con sus
componentes y la dependencia que impide acotarla. No fijar R = 0 por falta
de datos ni usar solo la permanencia como ciclo completo.

### 5. Relacionar distorsión, rectificado y controles

Relacionar la reserva previa y la retirada local necesaria tras tratamiento
con diámetro, forma, excentricidad y fase finales. Aclarar si cada reserva
o retirada se expresa radialmente o sobre diámetro antes de calcular sus
consecuencias. No convertir la ventana actual de retirada en demostración
de que la distorsión cabe dentro de ella.

Comprobar la compatibilidad entre capa antes de acabado, retirada máxima y
d450 final requerida, conservando la diferencia entre cálculo térmico y
perfil de dureza. Revisar los apoyos CIG-RECT afectados y el control de daño
térmico del rectificado, sin desarrollar de nuevo toda esa operación.

Definir probetas representativas y controles de dureza, perfil, integridad,
distorsión y daño térmico. Justificar qué representan respecto a geometría,
material, tratamiento y retirada de la pieza, y qué no permiten concluir.
Distinguir cualificación de receta, controles periódicos e inspección de
cada pieza; no introducir huellas incompatibles con superficies funcionales.

Establecer retención antes de tratamiento por conductos pendientes y antes
de rectificado por resultados térmicos o reserva no conformes. Definir qué
resultados permitirían avanzar y qué obligaría a revisar la receta, sin
inventar una ruta de reparación ni porcentajes de rechazo. Donde haga
falta FEM, dejar definido el caso conforme al protocolo, sin ejecutarlo.

### 6. Desglosar tiempos y actualizar la ruta

Calcular por zona y pieza carga, ajuste, cambios de apoyo, indexado,
calentamiento, temple, enfriamiento, controles, transferencia y descarga.
Incluir revenido cuando corresponda y separar preparaciones, cualificación
y consumo de probetas del ciclo por pieza, con frecuencia explícita o
parametrizada. Revisar las hipótesis actuales sin conservarlas como objetivo.

Definir recursos, secuencia y condiciones antes de descontar simultaneidad.
Separar residencia, ocupación, capacidad de carga, preparación amortizada,
formación de lote y espera. No sumar dos veces calentamiento y temple ni
confundir ciclos por zona con ciclos por pieza.

Actualizar CIG-03, CIG-TERM y solo las operaciones y casos de rectificado
que cambien. Recalcular la consecuencia en la ruta de cigüeñal conservando
los desarrollos incorporados. Los términos no resueltos deben seguir
visibles; el subtotal conocido no es un tiempo completo adoptable.

## Entrega y criterios de cierre

Incorporar conclusiones en las fichas afectadas de
`docs/rutas-fabricacion.md`; datos, geometría y procedencia una sola vez en
`data/fabricacion/`; cálculos en sus scripts. Actualizar el generador cuando
produzca los datos afectados, para que una regeneración conserve la solución.
Mantener nominales y requisitos en sus documentos dueños. Las búsquedas
ratificadoras seguirán las autorizaciones aplicables y AGENTS.md; los PDF
nuevos se incorporarán mediante el gestor de fuentes externas. Ejecutar
Python con `scripts/uv.ps1` o `scripts/uv.sh` y `--locked`.

La intención queda satisfecha cuando:

- Las nueve zonas tienen receta y secuencia preliminares, o escenarios
  acotados con dependencias externas y consecuencias explícitas.
- Equipo, inductores, temple y apoyos tienen una definición funcional
  coherente con giro, acceso, dilatación y condiciones propuestas.
- La necesidad de revenido está fundamentada y R se calcula, se acota o
  permanece parametrizado con componentes y causas identificadas.
- Se relacionan reserva, distorsión, retirada y capa final, distinguiendo
  predicciones, criterios de aceptación y demostraciones pendientes.
- Los controles y retenciones están definidos y los tiempos se reproducen
  sin confundir residencia, recurso, lote y preparación.

Comprobar cobertura de zonas y casos, unidades, sumas, parámetros, enlaces,
reproducibilidad y coherencia entre generador, datos y ruta. No basta repetir
los faltantes ni remitir la receta completa a una validación futura.

Una dependencia externa puede conservarse si se concreta qué demostración
falta, qué conclusión impide y cómo afecta al proceso y al tiempo. Si una
limitación requiere desarrollo adicional considerable, completar lo posible
dentro del alcance y explicar sus consecuencias sin declarar satisfecha la
intención afectada. No transferir cifras al modelo de planta mientras una
comprobación esencial impida su adopción.

Retirar este archivo cuando sus intenciones queden satisfechas e incorporadas
en los documentos, datos y cálculos dueños. El plan general conserva las
demás intenciones; este archivo no encarga su ejecución.
