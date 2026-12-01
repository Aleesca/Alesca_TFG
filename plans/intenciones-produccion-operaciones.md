# Intenciones de producción y operaciones

Quiero resolver estos cuatro puntos de `U-45-COM` antes de retomar el estudio
de emplazamiento. Dejo para más adelante el cálculo de la plantilla anual
en nómina y el desglose del coste por familia.

## 1. Capacidad de producción y recuperación tras averías

Quiero comprobar si las tres familias sostienen la cadencia de estudio con
averías, manteniendo las cuatro lavadoras y los dos operarios dedicados a
`CUL-03`. Me interesa saber si se acumula material en curso y si la planta
recupera el atraso después de una parada. Si el flujo se sostiene, quiero
estimar si el calendario de producción, el rendimiento de fabricación y el
rearranque permiten liberar 300.000 piezas buenas al año de cada familia.
[Piloto integrado y ajuste de lavado](../docs/criterio-modelado-evaluacion.md#ajuste-de-operación-de-cul-03)

## 2. Procesos y calidad

Quiero cerrar la definición de estudio del lavado de culata y resolver la
condición del amarre estabilizado de `TAP-01` para poder liberar el CAM.
También quiero concretar el muestreo del laboratorio compartido y el espacio
para piezas y lotes pendientes de liberación, y aclarar qué datos faltan para
estimar la carga de los retrabajos.
[Lavado de culata](../docs/rutas-fabricacion.md#lavado-descarga-y-liberación-de-culata) ·
[Amarre de tapa](../docs/rutas-fabricacion.md#validación-digital-y-alcance-de-los-ensayos-pendientes) ·
[Calidad y retornos](../docs/rutas-fabricacion.md#esperas-calidad-y-retornos-comunes)

## 3. Logística y calendario

Quiero comprobar que las esperas y las retenciones del modelo caben en las
plazas previstas, y resolver los cruces de manutención y el retorno de
portapiezas. También quiero concretar el acopio previo al cierre de agosto y
cómo se coordinan la recepción, la expedición y los retornables durante el
cierre y el rearranque.
[Manutención y retenciones en el piloto](../docs/criterio-modelado-evaluacion.md#piloto-integrado-por-ventanas-y-capacidad-anual) ·
[Balance del cierre de agosto](../docs/definicion-emplazamiento.md#almacenamiento)

## 4. Mantenimiento

Quiero consultar el notebook `Mantenimiento_industrial` y contrastar fuentes
con GPT-6 Luna Medium mediante el plugin de Exa. Quiero aclarar en qué casos
se sigue aplicando el mantenimiento correctivo en este tipo de industria y
qué papel conserva cuando se incorpora el preventivo. Con ese contraste
quiero valorar si la dotación por turno y sus especialidades cubren las
tareas que correspondan a la planta. Dejo para más adelante el mantenimiento
predictivo y cualquier programa piloto de ese tipo.
[Dotación y cobertura de mantenimiento](../docs/dimensionado-plantilla.md#mantenedores-y-manutención)
