# Riesgos del estudio de planta U-45 comercial

Evaluación de `V300000` con referencia inicial `f17824b`. La cuestión es si la misma configuración permite entregar **300.000 piezas de cada familia**, atender los turnos y justificar el coste. El balance nominal alcanza el objetivo en esperanza. **Con el calendario nominal no se libera a tiempo la reserva estadística.** En las 5.640 h, sin horas añadidas, el [ajuste mínimo](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos) simulado solo la cubre en todos los casos con 54,1 piezas/h y un polivalente más por turno (`cov4`), que es la [opción adoptada](criterio-modelado-evaluacion.md#refuerzo-de-mantenimiento-adoptado). Su [coste de entrega en plazo](costes-fabricacion.md#coste-de-entrega-en-plazo-541-pzh-cov4-v300000) es `111.452.652,09 €/año`, con `1.877.097,49 €/año` de `comun_planta` aparte y sin cifra para el espacio de la cola de `CUL-02`.

La prioridad indica qué conclusión depende del riesgo. **P1** condiciona la afirmación de capacidad, la ruta o la cobertura de puestos. **P2** puede cambiar el dimensionado o el presupuesto. **P3** requiere datos de implantación para pasar del estudio digital a una solución industrial. Las comprobaciones son propuestas. No se asignan probabilidades a sucesos sin datos ni se suman sensibilidades incompatibles.

## P1 · Qué impide afirmar que el programa está cubierto

### 01. Entradas, compras y entregas son tres cantidades distintas

Según el [balance anual](criterio-modelado-evaluacion.md#cierre-de-capacidad-de-u-45-com-para-v300000) y el [criterio de rechazo](rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas), se exige al menos un 99,17 % por familia con la cota superior de rechazo. Las probabilidades siguientes suponen que termina todo lo admitido.

| Familia | Brutas que caben tras rearranque | Brutas exigidas | Déficit de capacidad | Compra adicional sobre 303.461 | Probabilidad con la cota |
|---|---:|---:|---:|---:|---:|
| Culata | 303.372 | 303.461 | 89 | 0 | 81,29 % |
| Tapa | 303.420 | 303.461 | 41 | 0 | 95,64 % |
| Cigüeñal | 303.206 | 303.768 | 562 | 307 | < 10⁻¹² |

En cigüeñal, 255 entradas presupuestadas quedan fuera del calendario. Las otras
307 cubren el efecto de las 304 muestras destructivas con la reserva. Comprar
307 más deja pendiente conseguir capacidad para 562. Con el rechazo puntual
el margen esperado es de 50 entregables y la probabilidad de alcanzar 300.000
es del 83,34 %.

El corte anual simulado sustituye este balance como criterio de entrega: admite
303.471, 303.471 y 303.779 preformas, y con 54,1 piezas/h y un polivalente más
por turno las libera todas con una probabilidad conjunta de al menos el 95,03 %.

### Otros bloqueos y comprobaciones

| Nº | Evidencia y consecuencia | Qué comprobar antes de darlo por resuelto |
|---|---|---|
| 03 | **Acotado.** En el año completo, con 54,1 piezas/h y un polivalente más por turno, se liberan los cupos en las seis trayectorias simuladas, con tres semillas y dos repartos de averías. La extrapolación del caudal medio de ventanas cortas sobrestimaba el déficit. | Tres semillas son una sensibilidad. Si la decisión lo requiere, ampliar las réplicas de la opción elegida. |
| 06 | [Q-TAP](distribucion-planta.md#retención-de-auditorías) admite seis bastidores de doce piezas. En cuatro réplicas A996, cinco bastidores causan siete bloqueos y seis eliminan los bloqueos observados. | Mantener seis. Los [ensayos](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado) no garantizan la ausencia de bloqueo anual. |

## P2 · Simulación, personas y logística

| Nº | Riesgo y evidencia | Comprobación propuesta |
|---|---|---|
| 09 | **Cola de `CUL-02` sin espacio asignado.** En las [condiciones del cierre](criterio-modelado-evaluacion.md#cola-de-cul-02-y-ocupación-del-personal-directo), la cola llega a 106–167 piezas sin cota y no hay superficie asignada. Con cota de 4, `WIP-CUL-1` satura sus 24 reservas y 98–187 piezas pasan a la salida de `CUL-01-CIERRES` (sin límite en el modelo y sin espacio en planta). | Asignar sitio para el colchón observado (del orden de 200 piezas) o comprobar el bloqueo limitando también la salida de `CUL-01-CIERRES` y valorar la obra. `CUL-04` conserva además el margen estrecho de su [cota estática](criterio-modelado-evaluacion.md#cota-estática-del-parque). |
| 10 | [Paradas próximas de OP-20 y CUL-03](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). El déficit máximo frente a la trayectoria nominal es de 20 culatas, 20 tapas y 52 cigüeñales. | Distinguir el máximo transitorio del saldo pendiente a la fecha de entrega. |
| 11 | El [piloto](criterio-modelado-evaluacion.md) distingue interrupciones de suministro y cierre de agosto. | El balance anual solo imputa la transición de agosto. Las interrupciones adicionales son sensibilidades. |
| 12 | La [sensibilidad de calidad](rendimiento-produccion.md#sensibilidad-exploratoria-a-retornos-y-cuarentena) consume tiempo de cuarentena y segunda pasada. | Mantener separada la hipótesis de retornos del rechazo binomial hasta disponer de frecuencias por operación. |
| 16 | [Laboratorio](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). Con agrupación de cuatro, la liberación media tarda 1.272,96 s y con incidencias, 1.440,88 s. | La avería, la calibración y las repeticiones son hipótesis. Comprobar la frecuencia con datos de planta cuando existan. |
| 17 | [Traslado de muestras](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). La espera media para agrupar es de 407,66 s en la trayectoria sin incidencias. | El cierre y los bloqueos generan viajes parciales. La estimación por grupos siempre completos infravalora los viajes. |

## Fabricación y coste de la configuración

| Nº | Prioridad y riesgo | Corrección o comprobación propuesta |
|---|---|---|
| 22 | **Certificados y muestras.** El [consolidado](costes-fabricacion.md) mantiene los certificados por lote de suministro al variar las muestras destructivas. | Actualizar el coste si cambia el número de lotes contratados. |
| 23 | **Coste de entrega en plazo.** Con `cov4` son [111.452.652,09 €/año](costes-fabricacion.md#coste-de-entrega-en-plazo-541-pzh-cov4-v300000), `+94.428,56 €/año` sobre la base con 307 preformas más. | La cifra mantiene exclusiones sin coste cero y no incluye el espacio de la cola de `CUL-02`. Actualizarla si cambia el refuerzo o el programa. |
| 24 | **P2 · Precio de origen.** Las preformas pesan el 89,23 % del coste en plazo. En cigüeñal los servicios de origen suman 6,87 M€/año, incluidos 5,66 M€ de bonificado. En culata hay 1,29 M€ sujetos a revisión. | Conciliar el estado de suministro, tratamiento, certificados e inspección de proveedor con la recepción interna. Distinguir doble facturación de dos controles necesarios. Ninguna de esas cantidades es un ahorro demostrado. |
| 25 | **P2 · Energía parcial.** Los 1.145,196 MWh/año valorados en plazo excluyen husillos, parte del lavado, inducción, recarga y servicios. Con 854,804 MWh más cambia la banda de precio del estudio. | Completar el balance por modo de trabajo y horas, descontar consumos ya incluidos y recalcular la banda sobre el conjunto. Separar potencia de acometida, potencia mecánica y consumo. |
| 26 | **P2 · Mano de obra.** En las [condiciones del cierre](criterio-modelado-evaluacion.md#cola-de-cul-02-y-ocupación-del-personal-directo), los directos tienen un 66,31 % manual, 4,00 % de marchas, 4,17 % de pausas y 25,52 % disponible. | El tiempo disponible no es personal retirable: depende del reparto entre grupos y de la sincronización. Las pausas se computan a 20 min por turno. |
| 27 | **P2 · Reserva de maquinaria.** Los 417.775 €/año de subactividad permanecen constantes al pasar de 99,6 a 98 % por construcción del reparto. A 98 % el cigüeñal promedia 53,586 piezas/h al ritmo nominal. | Condicionar la lectura económica a las entregas del DES. Probar pérdida de una unidad por etapa antes de retirar reservas. Las cuatro unidades sobre el techo agregado de CUL-01 incluyen redondeo por etapa. |
| 28 | **P2 · Coste por entregable.** Los [111,45 M€/año en plazo](costes-fabricacion.md#coste-de-entrega-en-plazo-541-pzh-cov4-v300000) incluyen 1,88 M€ comunes sin repartir. | Informar del denominador (300.000 buenas o esperadas con `η`) y de la bolsa común. Los extremos económicos son escenarios sin cobertura estadística. |
| 30 | **P2 · Equipos condicionales.** OP-95 depende de la rugosidad posterior al rectificado y OP-20-RES de la necesidad de reserva. | Relacionar la frecuencia de retorno con ciclo, personal y espacio. Separar inversión inicial de sus efectos anuales de 10.630 y 12.599 €, respectivamente, si se activan. |
| 31 | **P2 · Reposición y consumibles.** El [bloque 4.4](costes-fabricacion.md#bloque-44-mantenimiento-externo-repuestos-y-consumibles-v300000) no cambia de importe en plazo y deja fuera filos, recambios específicos, baterías, calibraciones, gestión de baños y preventivo de diez auxiliares, sin suponerlos gratuitos. | Priorizar por consumo anual y efecto de la parada. Vincular vida de herramienta con cambios y preajuste, y separar mano de obra interna de contratos externos. |
| 32 | **P2 · Alcance de inversión.** Hay comparables de equipos de distinta configuración y mercado. El [coste en plazo](costes-fabricacion.md#coste-de-entrega-en-plazo-541-pzh-cov4-v300000) mantiene las exclusiones de 4.2a, 4.2b y 4.3 y deja aparte las partidas condicionadas. | Conciliar alcance por suministro y separar inversión, gasto recurrente, amortización y exclusiones. Comparar la automatización con los costes de integración y disponibilidad. Los 1,29 M€/año laborales del cambio de manutención son solo una parte del balance. |

## P3 · Condiciones de implantación que pueden obligar a recalcular

Estas condiciones proceden del [cierre de fabricación](diseno-fabricacion-estudio.md#condiciones-que-solo-cierra-la-implantación), el [inventario](inventario-equipos-comerciales.md), la [intralogística](intralogistica-automatizada.md) y las [decisiones pendientes de planta](distribucion-planta.md#decisiones-y-datos-pendientes). La validación física queda fuera del TFG.

| Nº | Condición pendiente | Consecuencia para el estudio |
|---|---|---|
| 04–05 | El [útil de TAP-01](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación) se comprueba en 3D y mantiene cinco centros y tres operarios locales. Sus bridas y apoyos hidráulicos no tienen modelo de proveedor; faltan la fatiga de los brazos y el CAM con portafresa real. | Si CP1/CP2 exigen una maniobra manual de 30 s, son seis centros y cuatro operarios. Si el útil no cumple sus condiciones, revisar trayectoria, tiempos, espacio e inversión. |
| 08 | El cupón de [OP-10](diseno-fabricacion-estudio.md#suministro-y-recepción-nominal-del-cigüeñal-cig-r) lo aporta el forjador, sin precio de oferta. | Sacrificar preformas propias exige reponerlas. Con 304 coladas añade 40.015,52 €/año y 9,29 h de OP-10; sin reponerlas faltan 251 buenas. |
| 21 | La [broca de OP-60](diseno-fabricacion-estudio.md) de 140 mm útiles supera los 138 mm requeridos sin solape. Faltan su vida, coste y condiciones de corte. | Mantener tres centros OP-60/110 exige f ≥ 0,113 mm/rev a 80 m/min; con 0,11 mm/rev son cuatro. |
| 29 | El [puente de 37 centros](costes-fabricacion.md) tiene envolvente, alcance en Z y altura de fijación comprobados. Faltan el perfil del apoyo exterior, las masas, el par de indexado, las placas y fijaciones reales y la composición del suministro. | Cerrar esos datos con la máquina valorada. La placa opcional y un cambio de máquina modifican inversión y amortización. |
| 33 | OP-130 deja 1,75 mm nominales de pared lateral con Ø12. Faltan tolerancias de forja, desviación, fatiga y desequilibrio inicial en dos planos. | Comparar Ø8, Ø10 y Ø12 por pared y capacidad correctora. Una corrección insuficiente cambia rechazo, ciclo y coste de forja. |
| 34 | Faltan cualificación de sobremedidas, caudal y fatiga de CIG-5, dureza y alabeo tras tratamiento, brida y buje de la muela de OP-90. | Si falla alguna condición, revisar geometría, secuencia, rectificado, controles y rendimiento antes de conservar los tiempos. |
| 35 | La cabina SUP-03 admite el sólido con 60,5 o 37 mm de holgura según orientación. Faltan cuna, boquillas y eficacia de extracción y lavado. | Revisar tamaño de equipo, repeticiones, carga del técnico, residuos admisibles y capacidad de lavado. |
| 36 | Capacidad residual del retráctil a 7,20 m, cesta térmica con tara máxima de 405,13 kg, portacargas comunes y estaciones de entrega sin confirmar. | Contrastar simultáneamente masa, centro de carga, altura, pasillo e interfaz. Si se separan portacargas, recalcular flota, reservas y coste. |
| 37 | Quedan por concretar ayudas de manipulación, alcances, circulación peatonal, extracción, fluidos, losa, acometidas y protección contra incendios. | Revisar ocupación, recorridos, tiempos manuales e inversión cuando se definan los equipos. El encaje digital no acredita la prevención de riesgos laborales ni la conformidad de la instalación. |
