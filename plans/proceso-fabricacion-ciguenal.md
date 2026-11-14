# Intenciones para cerrar el proceso de fabricación del cigüeñal

## Resultado que se quiere obtener

Definir un proceso nominal de fabricación suficientemente justificado para
incorporar el cigüeñal al dimensionamiento de recursos, distribución de planta
y simulación del proyecto. El resultado debe permitir seguir una pieza desde
la recepción de la preforma hasta su liberación: qué se hace, sobre qué estado
de material, con qué medios y referencias, cómo se comprueba y cuánto ocupa
cada recurso.

El nivel de cierre es el de un TFG: geometría y operaciones coherentes,
comprobaciones dirigidas a los problemas relevantes, hipótesis identificadas
y tiempos reproducibles con sensibilidad. No se exige homologar un suministro,
fabricar prototipos, demostrar capacidad estadística ni resolver el diseño del
motor. Tampoco basta con enumerar máquinas u operaciones de catálogo.

## Base que se conserva

- El objetivo es [Ciguenal.step](../data/cad/Ciguenal.step). Su geometría e
  interfaces medidas están en la [ficha de cigüeñal](../docs/definicion-tecnica-piezas.md#ficha-de-cigüeñal).
- La entrada de partida es la
  [preforma nominal recuperada](../data/cad/estudio/preforma-ciguenal-estudio.step),
  con el alcance de su [comprobación de contención](../docs/diseno-fabricacion-estudio.md#preforma-nominal-de-cigüeñal).
  La contención ya comprobada no acredita reserva positiva en toda superficie
  ni suministro por forja.
- Se mantiene el material del caso: acero forjado 42CrMo4 recibido +QT.
  Cualquier tratamiento local posterior debe tener una función y una
  especificación nominal propias.
- La [secuencia conceptual](../docs/rutas-fabricacion.md#cigüeñal) organiza el
  trabajo, pero todavía no constituye una ruta detallada ni un ciclo calculado.
- El historial permite recuperar fuentes, cálculos y soluciones anteriores
  cuando se contraste su aplicabilidad al original. Recuperar una preforma
  válida no valida automáticamente herramientas, trayectorias o tiempos.

La aproximación autorizada debe mantenerse muy próxima al original. Se
priorizarán simplificaciones del cálculo y del detalle del proceso antes que
modificaciones de la pieza. No se sustituirán silenciosamente las galerías
curvas por taladros rectos ni se añadirán centros, tapones o bolsillos al
objetivo. Una diferencia geométrica necesaria se propondrá con su medida,
efecto y justificación para que el usuario decida antes de adoptarla.

## Intenciones, en orden de ejecución

### 1. Fijar los requisitos nominales y la cobertura de superficies

Relacionar las familias CIG-1 a CIG-6 con las operaciones necesarias y distinguir
superficies mecanizadas, conservadas del forjado e interiores. Incluir hombros,
acuerdos, cono, rincón de la nariz, caras extremas y agujeros de brida; no
limitar el análisis a los cilindros de apoyos y muñequillas.

Asignar los requisitos de estudio que condicionan el proceso: tamaño, forma,
posición, carrera/fase, radios, textura, aristas y controles. Cada valor debe
tener fuente, derivación o condición explícita de hipótesis. Los datos de
servicio no disponibles no se convertirán en resultados calculados.

**Cierre:** cada zona tiene tratamiento y criterio de control definidos; los
requisitos que se usen para elegir operaciones o calcular acabado son numéricos
y coherentes. Los índices Fxxx se contrastan antes de reutilizarlos en Fusion.

### 2. Resolver la frontera de fabricación de las galerías

Completar la caracterización necesaria de las cuatro redes: trayectoria,
longitud, curvaturas, bocas y accesos. Evaluar primero la obtención de la
geometría original. Contrastar la tecnología candidata con fuentes primarias
que indiquen qué se ha demostrado en diámetro, material y geometría; distinguir
un ensayo experimental de una capacidad industrial disponible.

Para la opción elegida, definir introducción y movimiento de herramienta o
electrodo, evacuación, terminación, inspección y limpieza. Comprobar en Fusion
la geometría que condiciona el acceso y las interferencias. Un barrido ideal
que reproduce el hueco solo acredita geometría, no capacidad del proceso.

Si conservar exactamente las paredes no permite una solución defendible,
formular una única alternativa próxima y medir su diferencia con el original:
volumen añadido/retirado, desplazamiento de paredes y bocas, ligamentos e
interferencias con otras redes y superficies. Mantener identificadas las cuatro
comunicaciones y justificar cualquier cambio funcional. No aprobarla por
igualdad del volumen global ni por una imagen parecida.

**Cierre:** existe una opción nominal justificada, con su geometría,
operaciones, controles y base para estimar tiempo. Una concesión geométrica
requiere decisión del usuario. Si solo hay una posibilidad experimental sin
base para proceso y tiempo, este punto sigue abierto: no se declarará cerrado
el proceso completo. Un estudio parcial requeriría acordar expresamente otra
frontera de alcance.

### 3. Completar la preforma y el reparto de reservas

Partir del sólido recuperado. Comprobar reservas radiales y axiales por zonas,
especialmente cono, hombros y acuerdos; relacionarlas con saneado, localización,
variación de entrada y acabado. Adoptar un presupuesto nominal consistente,
sin atribuir a una norma o proveedor las hipótesis del estudio.

Documentar la idealización de brazos/contrapesos y los límites del modelo de
forja. Elegir superficies para la primera localización y el arrastre. Definir
elementos temporales dentro del material que vaya a retirarse y comprobar su
eliminación antes de la entrega.

**Cierre:** el original queda contenido; las zonas mecanizadas disponen de
reserva suficiente para el presupuesto adoptado; volumen, masa nominal y
estados de entrada están identificados. La preforma es compatible con la
solución de galerías elegida.

### 4. Desarrollar operaciones y transferencias de amarre

Concretar preparación de referencias, apoyos principales, muñequillas
excéntricas, hombros/acuerdos, extremos, cono/nariz, agujeros y galerías.
Ordenar desbarbado, limpieza, tratamiento local si se adopta, acabado y
equilibrado conforme a sus dependencias reales.

Cada ficha debe contener: estado previo y posterior; superficie y requisito;
referencias, apoyos, sujeción y arrastre; máquina funcional y herramienta;
condiciones nominales; secuencia de entrada, corte y retirada; control de
transferencia y procedencia de los datos. Una familia puede necesitar varias
operaciones o amarres. No confundir una función de proceso con una máquina.

**Cierre:** todas las superficies quedan cubiertas y ninguna transferencia
depende de una referencia que todavía no existe o ya se ha eliminado.

### 5. Comprobar los puntos difíciles y fijar el acabado

Verificar en Fusion el acceso de herramienta y soporte contra el estado de
material que realmente se mecaniza, especialmente entre contrapesos y en
hombros, radios y cono/nariz. Incluir giro excéntrico y fases relevantes de
entrada, corte y salida. La ausencia de colisión contra la pieza acabada no
demuestra acceso en la preforma o en un estado intermedio.

Relacionar el residuo de desbaste con el acabado. No asignar a una muela una
reserva lateral excesiva sin justificar retirada, perfil y tiempo. Resolver el
rincón nominal de la nariz sin introducir por defecto un radio o desahogo
distinto del objetivo.

Comprobar, con modelos sencillos y conservadores, las cargas, el par de
arrastre, los apoyos y la envolvente de giro que condicionen la viabilidad.
Profundizar solo cuando una comprobación identifique un problema que pueda
cambiar la solución; no convertir este cierre en un programa general de FEM.

**Cierre:** no quedan interferencias conocidas ni residuos incompatibles con
la operación siguiente. Los márgenes y límites de cada comprobación se
declaran; un punto no comprobado no se presenta como validado.

### 6. Definir recepción, controles y liberación

Establecer identificación de material/lote y controles de entrada; controles
geométricos tras las transferencias; tratamiento y detección de defectos cuando
proceda; desbarbado e inspección interior; lavado, secado y protección;
equilibrado e inspección final.

Para cada control, indicar característica, criterio nominal, método, alcance
y acción ante incumplimiento. La especificación de limpieza y equilibrado
necesita límites propios de estudio justificados. No inferir caudal, fatiga o
estanqueidad de una comunicación geométrica.

**Cierre:** la ruta permite distinguir pieza conforme, retenida y rechazada,
con referencias y superficies protegidas durante la manipulación.

### 7. Calcular tiempos y preparar los datos para planta

Calcular por operación corte o tratamiento, movimientos auxiliares, cambios,
indexados, carga/descarga y control. Separar preparación de lote, residencia de
pieza, trabajo del operario y ocupación de máquina. Registrar lotes y recursos
compartidos para evitar duplicaciones.

Usar fuentes o supuestos explícitos y reproducibles; incluir sensibilidad en
las partidas inciertas que puedan cambiar el cuello de botella o el número de
puestos. Comparar con el programa productivo y calendario del caso. Definir
capacidades funcionales, manipulación, auxiliares y envolventes necesarias para
ubicar recursos; una referencia comercial sirve solo en el alcance comprobado.

**Cierre:** cada operación tiene tiempo y recurso asignados, el balance puede
reproducirse y la siguiente fase dispone de entradas coherentes para estudiar
capacidad, puestos, buffers y distribución. No se exige cerrar aquí toda la
distribución ni ejecutar la simulación de la planta.

## Entregables y condición de paso a la siguiente fase

Los resultados se incorporarán a sus documentos dueños:

| Resultado | Destino |
| --- | --- |
| Geometría, requisitos y concesiones aceptadas | [Definición técnica](../docs/definicion-tecnica-piezas.md) |
| Preforma, reservas, referencias, amarres y comprobaciones | [Diseño de estudio](../docs/diseno-fabricacion-estudio.md) y `data/cad/estudio/` |
| Fichas de operaciones, precedencias, controles y tiempos | [Rutas de fabricación](../docs/rutas-fabricacion.md) |
| Datos, fuentes y resultados reproducibles | Almacén canónico mediante `scripts/almacen_datos.py`, según [su contrato](../docs/almacen-datos.md) |
| Recursos y entradas para dimensionamiento espacial | [Distribución de planta](../docs/distribucion-planta.md), sin anticipar una capacidad no calculada |

Se podrá pasar a la siguiente fase cuando las siete intenciones estén cerradas,
la geometría de referencia y las hipótesis estén identificadas, la ruta cubra
la pieza completa y existan tiempos/recursos reproducibles. Las reservas de
implantación industrial pueden quedar declaradas; una incompatibilidad
geométrica, una operación sin solución o un tiempo esencial sin base no se
ocultarán bajo esa categoría.

## Forma de ejecutar el encargo

Continuar por unidades coherentes y verificables, recuperando lo válido del
historial y actualizando datos y documentos relacionados en el mismo commit.
La búsqueda de fuentes nuevas y la revisión de las existentes ya están
autorizadas; sustituir información obsoleta conservando sus condiciones útiles.

Mantener las funciones de los modelos solicitados: GPT-6.1 Terra High para
operar Fusion; Gemini Argon Medium y Grok 4.7 High para directrices y revisión;
GPT-6 Luna Medium para búsqueda técnica. Si hace falta otro subagente, usar
Gemini Hydrogen Medium de Antigravity. Cada encargo debe producir una decisión
o comprobación concreta, con solo el contexto necesario.

Este archivo encarga el desarrollo técnico y sus documentos operativos. No
encarga redactar ni editar los `.tex` de `TFG_Memoria/`. Se retirará cuando sus
resultados y límites estén incorporados a los documentos dueños; el historial
de ejecución queda en Git.
