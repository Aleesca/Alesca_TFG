# Intenciones para completar el cierre de fabricación del cigüeñal

## Alcance

Este documento aparta el trabajo pendiente del **cigüeñal** para retomarlo
en un encargo específico. La revisión que el usuario quería abordar era la
de la **culata**; las cajeras de arrastre, los dientes del útil, el montaje
excéntrico y la transición del quinto apoyo pertenecen al cigüeñal.
La revisión de este último no acredita el cierre de fabricación de la culata.

Este archivo guarda intenciones, no autoriza su ejecución ni cambia la
definición vigente. Las correcciones ya incorporadas en el commit `886c0de`
permanecen en el repositorio; apartar estos pendientes no las revierte.
No se desarrolla la memoria como parte de este documento.

## Resultado que se busca

Completar la definición de fabricación y sus tiempos con una única solución
vigente, coherente entre CAD, utillaje, cálculos, datos y ruta. Las versiones
sustituidas se recuperan mediante Git; no mantener dos escenarios operativos
para una misma decisión.

La [ruta de fabricación](../docs/rutas-fabricacion.md) es dueña de la secuencia
y los tiempos; el [diseño de estudio](../docs/diseno-fabricacion-estudio.md)
recoge las hipótesis de preformas, amarres y aceptación. Los identificadores
`.json` citados allí se consultan mediante el [almacén canónico](../docs/almacen-datos.md),
no como archivos físicos.

## Cuestiones por resolver

1. **Cajeras y dientes de arrastre, CIG-01.** La definición actual contiene
   cuatro cajeras sacrificiales de 20 × 8 × 1,5 mm a radio 60 mm, con esquinas
   interiores vivas. Completar el acoplamiento con los dientes y el
   [desarrollo con Plura HD Ø4](../docs/diseno-fabricacion-estudio.md#cajeras-y-dientes-de-arrastre-del-cigüeñal),
   cuya consulta ToolGuide ya está disponible. Si se adoptan
   radios, definir holguras y contacto útil, comprobar montaje y resistencia
   con el caso conservador de un diente cargado y actualizar una sola
   definición en Fusion. Después, concretar herramienta, condiciones,
   recorrido, controles y tiempos de corte y auxiliares. No asumir reparto
   uniforme entre cuatro dientes ni dar por cualificado el útil.

2. **Transición del quinto apoyo, CIG-02E.** Completar en Fusion el acceso del
   conjunto de torneado a la reserva local del cono y al labio. La criba
   local del mango con tres estados previos está en el documento dueño;
   faltan plaquita montada, cilindro, labio y amarre. Definir las
   pasadas y la transferencia del amarre sobre apoyos premecanizados,
   conservando las reservas previstas para las operaciones posteriores.
   Sustituir el recorrido equivalente supuesto solo cuando exista un
   desarrollo comprobable; evitar contar dos veces la retirada de material.

3. **Auxiliares del montaje excéntrico, CIG-02M.** Cerrar las duraciones del
   [inventario de eventos ya definido](../docs/rutas-fabricacion.md#desarrollo-pendiente-del-montaje-excéntrico-cig-02m):
   relevos M-R1, paradas, enclavamientos, arranques, movimientos,
   manipulaciones y controles hasta Ø60,6 mm. El cambio a la plaquita de
   acabado está separado y excluido. Los 180 s actuales de cambios son una
   provisión sin asignación temporal por evento, no una medición ni un tiempo cerrado. No descontar
   ni reasignar segundos sin justificar la secuencia y sus hipótesis.

## Contraste técnico disponible

El [documento dueño de cajeras y dientes](../docs/diseno-fabricacion-estudio.md#cajeras-y-dientes-de-arrastre-del-cigüeñal)
recoge la única solución de fresado en desarrollo, sus condiciones ToolGuide,
el cálculo conservador de un diente y los límites de la propuesta R3.
La [ruta](../docs/rutas-fabricacion.md#desarrollo-pendiente-del-montaje-excéntrico-cig-02m)
recoge el inventario de auxiliares y la normativa de torneado consultada en
AENORmas por el acceso Catoute indicado por el usuario. Estos contrastes no
constituyen cualificación física ni cierre de las duraciones pendientes.

## Criterio de terminación

Al retomar este trabajo, usar el MCP de Fusion para la geometría y contrastar
las decisiones operativas con fuentes antes de adoptarlas, conforme a la
instrucción del usuario. Registrar qué es cálculo, hipótesis o comprobación
física pendiente. Propagar los tiempos justificados a la ruta y al recuento
de puestos, comprobar su consumo único y ejecutar las verificaciones
afectadas. Incorporar el resultado en los documentos dueños y retirar este
archivo cuando deje de contener trabajo pendiente.
