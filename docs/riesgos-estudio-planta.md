# Riesgos del estudio de planta U-45 comercial

Evaluación de `V300000` con referencia inicial `f17824b`. La cuestión es si la misma configuración permite entregar **300.000 piezas de cada familia**, atender los turnos y justificar el coste. El balance nominal alcanza el objetivo en esperanza. **Ninguna familia alcanza la reserva estadística adoptada con el calendario nominal.** El coste publicado corresponde al programa congelado.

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

### Otros bloqueos y comprobaciones

| Nº | Evidencia y consecuencia | Qué comprobar antes de darlo por resuelto |
|---|---|---|
| 02 | En el [ensayo reducido](criterio-modelado-evaluacion.md#cadencia-sostenida-en-el-des) sin averías quedan 214 cigüeñales en curso a 53,906 piezas/h y 184 con 10,6 h adicionales extrapoladas. | Falta comprobar el año con cupos exactos, cargas finales parciales y saldo inicial y final conciliado. |
| 03 | Las 12 réplicas por caso dan semiamplitudes de 0,0224 a 0,0951 piezas/h en cigüeñal. El margen esperado equivale a 0,0089 piezas/h. | Separar variación entre réplicas y efecto de ventana. Hay crecimiento significativo de las existencias en curso de tapa en las cuatro combinaciones. |
| 04 | [TAP-01](diseno-fabricacion-estudio.md). El arco superior de radio 80 mm cubre la junta y admite el brazo JI1 con factor estático 1,78–2,04. | Quedan por concretar la retirada, la secuencia de enclavamiento, la fatiga y la trayectoria continua del portafresa. |
| 05 | [TAP-01, tiempo](diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación). E1 deja 19,144 s de ocupación y 26,6 s manuales adicionales al ritmo de referencia. Con 30 s separados para CP1/CP2, el cálculo local pasa a seis centros y cuatro operarios. | Verificar el solape y los 60 s de apriete JI1/JI2. Recalcular a la cadencia elegida, propagar a la bolsa de tapa, espacio, inversión y nómina. Un puesto local adicional no implica automáticamente otra contratación. |
| 06 | [Q-TAP](distribucion-planta.md#retención-de-auditorías) admite seis bastidores de doce piezas. En cuatro réplicas A996, cinco bastidores causan siete bloqueos y seis eliminan los bloqueos observados. | Mantener seis. Los [ensayos](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado) no garantizan la ausencia de bloqueo anual. |
| 07 | El [relevo presencial](dimensionado-plantilla.md#cuadrante-anual-por-rol) de diez minutos en tres puestos directos y cuatro indirectos consume 822,5 h/año. | El saldo anual cubre el solape. Verificar sustituciones y simultaneidad por fecha antes de dar por factible la rotación. |
| 08 | [OP-10](rutas-fabricacion.md) supone probeta adicional del proveedor. Las 304 muestras de proceso corresponden a otra etapa. | Confirmar suministro y precio de la probeta. Si se sacrifica una preforma propia, recalcular por coladas. |

## P2 · Simulación, personas y logística

| Nº | Riesgo y evidencia | Comprobación propuesta |
|---|---|---|
| 09 | [Culata](criterio-modelado-evaluacion.md#cota-estática-del-parque). CUL-04 admite 54,40 piezas/h con reserva manual del 15 %. El DES prescinde de esa reserva y a +4 % la cola previa a CUL-02 pasa de 28 a 132. | Distinguir reserva de diseño y tiempos ya simulados. Acotar el espacio de CUL-02 y variar por separado dotación, desplazamientos y puestos antes de comprar equipos. |
| 10 | [Paradas próximas de OP-20 y CUL-03](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). El déficit máximo frente a la trayectoria nominal es de 20 culatas, 20 tapas y 52 cigüeñales. | Distinguir el máximo transitorio del saldo pendiente a la fecha de entrega. |
| 11 | El [piloto](criterio-modelado-evaluacion.md) distingue interrupciones de suministro y cierre de agosto. | El balance anual solo imputa la transición de agosto. Las interrupciones adicionales son sensibilidades. |
| 12 | La [sensibilidad de calidad](rendimiento-produccion.md#sensibilidad-exploratoria-a-retornos-y-cuarentena) consume tiempo de cuarentena y segunda pasada. | Mantener separada la hipótesis de retornos del rechazo binomial hasta disponer de frecuencias por operación. |
| 13 | Con 79 directos y sustitución en lavado, el [margen de culata](dimensionado-plantilla.md) es del 0,65 %. | La ausencia de una competencia crítica puede agotar ese margen. No reducir puestos por utilización media. |
| 14 | El [balance por rol](dimensionado-plantilla.md#cuadrante-anual-por-rol) pasa de 289 personas sin ausencias adicionales a 309 con un 7,71 %. Con tres conductores y ese absentismo son 313. | Quedan al menos 60 de las 373 taquillas. Falta asignar turnos por persona y fecha. |
| 15 | El [preventivo compartido](dimensionado-plantilla.md#cobertura-de-mantenimiento-por-turno) permite atender las 4.148,5 h internas. La disponibilidad queda entre 95,41 y 96,79 %, o entre 96,88 y 97,16 % con apoyo externo en una hora. | El 98 % del piloto sigue sin acreditarse. Mantener aparte las 4.844 h fuera de turno. |
| 16 | [Laboratorio](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). Con agrupación de cuatro, la liberación media tarda 1.272,96 s y con incidencias, 1.440,88 s. | La avería, la calibración y las repeticiones son hipótesis. Comprobar la frecuencia con datos de planta cuando existan. |
| 17 | [Traslado de muestras](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). La espera media para agrupar es de 407,66 s en la trayectoria sin incidencias. | El cierre y los bloqueos generan viajes parciales. La estimación por grupos siempre completos infravalora los viajes. |
| 18 | Los [seis enlaces](intralogistica-automatizada.md) se ensayan con seis activos y una reserva incluidos en el parque de 18 + 5. | Aún no se limita el despacho por existencias de soportes. Contrastar la falta de material con semillas comunes. |
| 19 | El [ensayo de tráfico](intralogistica-automatizada.md) incluye relevo, recarga y una baja de 24 h. | El cruce 08 carece de viajes asignados. La demora de despacho no mide por sí sola el paro de máquinas. |
| 20 | Se mantienen [dos conductores](dimensionado-plantilla.md). En estrés combinado, el tercero reduce el percentil 95 de respuesta auxiliar de 43 a 4,5 min por 87.992,10 €/año. | Definir el plazo exigido y la frecuencia de incidencias antes de ampliar plantilla. |

## Fabricación y coste de la configuración

| Nº | Prioridad y riesgo | Corrección o comprobación propuesta |
|---|---|---|
| 21 | **OP-60.** La [broca de 140 mm útiles](diseno-fabricacion-estudio.md) supera los 138 mm requeridos y elimina el solape geométrico. | Quedan pendientes la vida de herramienta y su coste. |
| 22 | **Certificados y muestras.** El [consolidado](costes-fabricacion.md) mantiene los certificados por lote de suministro al variar las muestras destructivas. | Actualizar el coste si cambia el número de lotes contratados. |
| 23 | **Coste del programa.** La [base con 307 preformas adicionales](costes-fabricacion.md) suma 111.358.223,53 €/año. | Faltan transformación marginal, posibles refuerzos y ampliación de calendario. No hay un coste acreditado de entrega en fecha. |
| 24 | **P2 · Precio de origen.** Las preformas pesan el 89,30 % del total. En cigüeñal los servicios de origen suman 6,86 M€/año, incluidos 5,65 M€ de bonificado. En culata hay 1,29 M€ sujetos a revisión. | Conciliar el estado de suministro, tratamiento, certificados e inspección de proveedor con la recepción interna. Distinguir doble facturación de dos controles necesarios. Ninguna de esas cantidades es un ahorro demostrado. |
| 25 | **P2 · Energía parcial.** Los 1.144,111 MWh/año valorados excluyen husillos, parte del lavado, inducción, recarga y servicios. Con 855,889 MWh más cambia la banda de precio del estudio. | Completar el balance por modo de trabajo y horas, descontar consumos ya incluidos y recalcular la banda sobre el conjunto. Separar potencia de acometida, potencia mecánica y consumo. |
| 26 | **P2 · Mano de obra.** Los [2,51 M€/año de brecha](costes-fabricacion.md#subactividad-operativa-eje-operativo--proceso) incluyen pausas y un residuo sin medir. El relevo se cubre fuera del puesto abierto. La utilización citada procede de 540 entradas con vaciado y otra asignación de lavado. | Medir trabajo, preparación, marcha, espera y bloqueo en el piloto de 39+2 y la misma ventana de régimen. Evitar sumar redondeos y rechazos sobre una nómina ya contada. |
| 27 | **P2 · Reserva de maquinaria.** Los 417.775 €/año de subactividad permanecen constantes al pasar de 99,6 a 98 % por construcción del reparto. A 98 % el cigüeñal promedia 53,586 piezas/h al ritmo nominal. | Condicionar la lectura económica a las entregas del DES. Probar pérdida de una unidad por etapa antes de retirar reservas. Las cuatro unidades sobre el techo agregado de CUL-01 incluyen redondeo por etapa. |
| 28 | **P2 · Coste por entregable.** Los [111,32 M€/año](costes-fabricacion.md#consolidación-de-planta-subactividad-e-incertidumbres-críticas-v300000) incluyen 1,79 M€ comunes sin repartir. Los unitarios por familia usan 300.000 buenas. | Informar del denominador y de la bolsa común. Para cada alternativa recalcular €/entregable y déficit por familia. Presentar los extremos económicos como escenarios sin atribuirles cobertura estadística. |
| 29 | **P2 · CNC y útiles.** El [puente de 37 centros](costes-fabricacion.md) suma 52.736 €/año sin placa si se requiere. El barrido favorable de CUL-01.4 no verifica el montaje completo. | Cerrar apoyo exterior, masas, par de indexado, fijaciones, alcance y cambio de herramienta con la misma máquina valorada. Descontar los componentes sustituidos. |
| 30 | **P2 · Equipos condicionales.** OP-95 depende de la rugosidad posterior al rectificado y OP-20-RES de la necesidad de reserva. | Relacionar la frecuencia de retorno con ciclo, personal y espacio. Separar inversión inicial de sus efectos anuales de 10.630 y 12.599 €, respectivamente, si se activan. |
| 31 | **P2 · Reposición y consumibles.** El [bloque 4.4](costes-fabricacion.md) deja fuera filos, recambios específicos, baterías, calibraciones, gestión de baños y preventivo de diez auxiliares. | Priorizar por consumo anual y efecto de la parada. Vincular vida de herramienta con cambios y preajuste, y separar mano de obra interna de contratos externos. |
| 32 | **P2 · Alcance de inversión.** Hay comparables de equipos de distinta configuración y mercado. Faltan partidas de montaje, integración logística, software, obra e instalaciones en la [base valorada](../scripts/fabricacion/calcular_costes_consolidados.py). | Conciliar alcance por suministro y separar inversión, gasto recurrente, amortización y exclusiones. Comparar la automatización con los costes de integración y disponibilidad. Los 1,29 M€/año laborales del cambio de manutención son solo una parte del balance. |

## P3 · Condiciones de implantación que pueden obligar a recalcular

Estas condiciones proceden del [cierre de fabricación](diseno-fabricacion-estudio.md#condiciones-que-solo-cierra-la-implantación), el [inventario](inventario-equipos-comerciales.md), la [intralogística](intralogistica-automatizada.md) y las [decisiones pendientes de planta](distribucion-planta.md#decisiones-y-datos-pendientes). La validación física queda fuera del TFG.

| Nº | Condición pendiente | Consecuencia para el estudio |
|---|---|---|
| 33 | OP-130 deja 1,75 mm nominales de pared lateral con Ø12. Faltan tolerancias de forja, desviación, fatiga y desequilibrio inicial en dos planos. | Comparar Ø8, Ø10 y Ø12 por pared y capacidad correctora. Una corrección insuficiente cambia rechazo, ciclo y coste de forja. |
| 34 | Faltan cualificación de sobremedidas, caudal y fatiga de CIG-5, dureza y alabeo tras tratamiento, brida y buje de la muela de OP-90. | Si falla alguna condición, revisar geometría, secuencia, rectificado, controles y rendimiento antes de conservar los tiempos. |
| 35 | La cabina SUP-03 admite el sólido con 60,5 o 37 mm de holgura según orientación. Faltan cuna, boquillas y eficacia de extracción y lavado. | Revisar tamaño de equipo, repeticiones, carga del técnico, residuos admisibles y capacidad de lavado. |
| 36 | Capacidad residual del retráctil a 7,20 m, cesta térmica con tara máxima de 405,13 kg, portacargas comunes y estaciones de entrega sin confirmar. | Contrastar simultáneamente masa, centro de carga, altura, pasillo e interfaz. Si se separan portacargas, recalcular flota, reservas y coste. |
| 37 | Quedan por concretar ayudas de manipulación, alcances, circulación peatonal, extracción, fluidos, losa, acometidas y protección contra incendios. | Revisar ocupación, recorridos, tiempos manuales e inversión cuando se definan los equipos. El encaje digital no acredita la prevención de riesgos laborales ni la conformidad de la instalación. |

## Relevos y aseos de taller · desarrollo de los riesgos 07, 13, 14 y 19

El [relevo escalonado](distribucion-planta.md) reduce la punta prevista en vestuarios a 53 personas. La entrega presencial se limita a siete puestos por turno.

### Dotación, accesibilidad y proximidad

El [RD 486/1997, anexo V-A.2, apartados 6 a 10](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8669#anv) exige retretes con lavabo próximos a los puestos, acceso fácil, suficiencia según el uso simultáneo y separación por sexos o utilización separada. No fija aquí una distancia máxima ni un inodoro por diez personas. La simultaneidad de uso de un recinto y la presencia en la parcela son magnitudes distintas.

El [INSST, pregunta sobre dotación de retretes, lavabos y duchas](https://www.insst.es/materias/riesgos/seguridad-en-el-trabajo/lugares-trabajo/faq), recomienda redondear al alza por cada 25 hombres un inodoro y un urinario, y por cada 15 mujeres un inodoro. Para duchas toma grupos de diez que terminan simultáneamente. La referencia de un lavabo por diez que cita por analogía procede de la construcción. En el taller se mantiene como supuesto de dimensionado.

El [DB-SUA 9, apartado 1.2.6 y comentarios](https://www.codigotecnico.org/pdf/Documentos/SUA/DccSUA.pdf#page=57) refiere la proporción de aseos accesibles a los **inodoros instalados**, uno por cada diez o fracción, con posible uso compartido por sexos. Comprobar además cada vestuario, sus cabinas, aseos y duchas accesibles y la continuidad del itinerario. Inventariar todos los núcleos del edificio y su reparto por usos y plantas. No se ha verificado una exigencia autonómica o municipal específica adicional para I-12.

La [planta baja de SUP-08](distribucion-planta.md#validación-de-aforos-aparatos-y-relevo-de-sup-08) ya sirve al taller. Para estudiar producción se excluyen los aseos de oficinas y visitas. Aplicando las reglas del [cálculo de SUP-08](../scripts/distribucion_planta/validar_sup08.py) a los dos repartos, antes de sumar los aparatos accesibles adicionales del proyecto, se obtiene lo siguiente.

| Personas por turno | Hombres / mujeres | Inodoros H / M | Urinarios | Lavabos H / M |
|---|---:|---:|---:|---:|
| 88 operativas | 62 / 26 | 3 / 2 | 3 | 7 / 3 |
| 88 operativas | 44 / 44 | 2 / 3 | 2 | 5 / 5 |
| 10 | [Paradas próximas de OP-20 y CUL-03](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). El déficit máximo frente a la trayectoria nominal es de 20 culatas, 20 tapas y 52 cigüeñales. | Distinguir el máximo transitorio del saldo pendiente a la fecha de entrega. |
| 10 | [Paradas próximas de OP-20 y CUL-03](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). El déficit máximo frente a la trayectoria nominal es de 20 culatas, 20 tapas y 52 cigüeñales. | Distinguir el máximo transitorio del saldo pendiente a la fecha de entrega. |

**Una instalación fija para ambos repartos.** Las dos comprobaciones de 108 suman nueve inodoros cada una con los dos accesibles adicionales, pero cambian de lado los aparatos. Si la separación es fija y se mantienen estos dos adicionales, tomar los máximos por lado da 4 + 4 + 2 = **10 inodoros**, 4 urinarios y 14 lavabos. Con las mismas asignaciones superficiales resultan 70,8 de 80 m². Si todo el turno saliente terminase a la vez, el mismo criterio para duchas daría 8 + 6 + 2 = 16, con 72 de 80 m². Es una alternativa conservadora para esos dos repartos, pendiente de comprobar en plano. Puede estudiarse otra distribución con cabinas individuales de uso separado. El recuento no determina cuántos núcleos necesita la nave.

El [segundo núcleo de taller](distribucion-planta.md#segundo-núcleo-de-aseos-de-taller) acorta los recorridos desde recepción y expedición. OP-60/110, OP-70, OP-80 y SUP-04 aún superan el criterio de proyecto de 90 s de ida. Quedan pendientes la solución del noreste y la comprobación de accesibilidad y uso simultáneo.

### Qué debe representar el relevo

El [Convenio del Metal de Cuenca, artículo 26](https://www.asprometal.es/convenios_colectivos/16/582-ConvenioCuenca2025-2028.pdf#page=7) recoge 1.774 h efectivas en 2026 y 15 min de descanso para jornada continuada superior a seis horas de personal adulto. Los 20 min del piloto y los 10 min de solape son hipótesis distintas. Verificar el cómputo de la pausa según convenio o contrato conforme al [artículo 34.4 del Estatuto de los Trabajadores](https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430#a34).

Como precedentes industriales, el [convenio de la FNMT de 2010](https://www.boe.es/boe/dias/2010/02/02/pdfs/BOE-A-2010-1643.pdf#page=10) prevé entrega en el puesto durante un solape de 15 min. El [convenio de Repsol Lubricantes y Especialidades de 2023](https://www.boe.es/buscar/doc.php?id=BOE-A-2023-12191) distingue una compensación específica por el tiempo asociado al relevo. Ninguno fija el régimen de esta planta.

El [cuadrante anual por rol](dimensionado-plantilla.md#cuadrante-anual-por-rol) y el [desglose económico](costes-fabricacion.md) distinguen la entrega presencial de la pausa. El saldo agregado de horas no garantiza que cada persona tenga sustituto en su puesto y turno.
