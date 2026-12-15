# Riesgos del estudio de planta U-45 comercial

Evaluación de `V300000` con referencia inicial `f17824b`. La cuestión es si la misma configuración permite entregar **300.000 piezas de cada familia**, atender los turnos y justificar el coste. El balance nominal alcanza el objetivo en esperanza. **Con el calendario nominal no se libera a tiempo la reserva estadística.** El [ajuste mínimo](criterio-modelado-evaluacion.md#configuración-mínima-y-alternativa-conservadora) simulado la cubre con 53,906 piezas/h, el día 236 (5.664 h) y el mantenimiento actual. El coste publicado corresponde al programa congelado y no lo incluye.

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
303.471, 303.471 y 303.779 preformas, y la configuración mínima las libera todas
con una probabilidad conjunta de al menos el 95,03 %.

### Otros bloqueos y comprobaciones

| Nº | Evidencia y consecuencia | Qué comprobar antes de darlo por resuelto |
|---|---|---|
| 02 | **Cerrado digitalmente.** El [corte anual](criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos) con cupos exactos y cargas parciales deja sin liberar de 159 a 559 cigüeñales en A (5.640 h) y de 179 a 399 en B (5.650,6 h) según el mantenimiento. | Existencias iniciales nulas y saldo conciliado en cada corte. Se cubre con el día 236 o reponiendo existencias, que además exige admitir hasta 61 preformas más a tiempo. |
| 03 | **Acotado.** En el año completo la línea sigue la cadencia de admisión hasta 54,0 piezas/h sin acumular atraso. La extrapolación del caudal medio de ventanas cortas sobrestimaba el déficit. | Hay una trayectoria por caso. Si la decisión lo requiere, repetir la configuración mínima con otras semillas. |
| 06 | [Q-TAP](distribucion-planta.md#retención-de-auditorías) admite seis bastidores de doce piezas. En cuatro réplicas A996, cinco bastidores causan siete bloqueos y seis eliminan los bloqueos observados. | Mantener seis. Los [ensayos](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado) no garantizan la ausencia de bloqueo anual. |
| 07 | **Cerrado digitalmente.** El [relevo presencial](dimensionado-plantilla.md#cuadrante-anual-por-rol) de diez minutos en tres puestos directos y cuatro indirectos consume 822,5 h/año. | Verificado día a día (`persona × fecha × turno`, `235` días Tarancón `2025`, `705` turnos): `4.935 / 4.935` relevos cubiertos por competencia, `705 / 705` pausas de lavado e indirectos cubiertas y `0` incumplimientos legales (`<= 1.768 h`, descansos `>= 15,83 h` y `47,83 h`, `>= 28` días de vacaciones). |

## P2 · Simulación, personas y logística

| Nº | Riesgo y evidencia | Comprobación propuesta |
|---|---|---|
| 09 | [Culata](criterio-modelado-evaluacion.md#cota-estática-del-parque). CUL-04 admite 54,40 piezas/h con reserva manual del 15 %. El DES prescinde de esa reserva y a +4 % la cola previa a CUL-02 pasa de 28 a 132. | Distinguir reserva de diseño y tiempos ya simulados. Acotar el espacio de CUL-02 y variar por separado dotación, desplazamientos y puestos antes de comprar equipos. |
| 10 | [Paradas próximas de OP-20 y CUL-03](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). El déficit máximo frente a la trayectoria nominal es de 20 culatas, 20 tapas y 52 cigüeñales. | Distinguir el máximo transitorio del saldo pendiente a la fecha de entrega. |
| 11 | El [piloto](criterio-modelado-evaluacion.md) distingue interrupciones de suministro y cierre de agosto. | El balance anual solo imputa la transición de agosto. Las interrupciones adicionales son sensibilidades. |
| 12 | La [sensibilidad de calidad](rendimiento-produccion.md#sensibilidad-exploratoria-a-retornos-y-cuarentena) consume tiempo de cuarentena y segunda pasada. | Mantener separada la hipótesis de retornos del rechazo binomial hasta disponer de frecuencias por operación. |
| 13 | **Cerrado digitalmente.** Con 79 directos y sustitución en lavado, el [margen de culata](dimensionado-plantilla.md) es del 0,65–0,66 %. | Cuantificados los umbrales de déficit (`LAV: 0`, `CUL: -2`, `REC-AL: -2`, `TAP: -3`) y la matriz mínima de polivalencia (`CUL -> LAV`, `REC-AL -> CUL`, `TAP -> REC-AL`, `OP-70/80`): en `309` personas al `7,71 %` reduce a `0,000 %` el riesgo en directos. |
| 14 | **Cerrado digitalmente.** El [balance por rol](dimensionado-plantilla.md#cuadrante-anual-por-rol) pasa de 289 personas sin ausencias adicionales a 309 con un 7,71 % (313 con tres conductores). | Verificado el cuadrante `persona × fecha × turno` para `289`, `292`, `309` y `313` personas con `>= 60` taquillas libres de `373`. Con la matriz mínima de polivalencia en `309`, el bloqueo de indirectos singulares baja del `10,21 %` al `0,19 %`. |
| 15 | **Acotado para simulación.** La configuración mínima cumple con la cobertura actual (96,5 % en el año simulado, reparto 70/30) y 7,4 h de margen; `+2` polivalentes lo suben a 14,5 h. El [preventivo compartido](dimensionado-plantilla.md#cobertura-de-mantenimiento-por-turno) da 95,41–96,79 % (96,88–97,16 % con apoyo externo a 1 h) frente a 98 % del piloto. | Conciliadas `4.148,5 h` L–V, `4.844 h` Bloque 4.4 y averías (`16.215 h` netas). Si `3,21 min` de desplazamiento se suman a `45 min` de `MTTR`, el techo con espera cero es `97,86 %`. Con `MTTR = 45 min` total, `>= 98 %` requiere `+2` polivalentes (`5`/turno) trasladando las `4.148,5 h` de preventivo a Bloque 4.4 (`97,99–98,01 %`), o `+3` (`6`/turno) con preventivo interno (`98,00–98,02 %`). |
| 16 | [Laboratorio](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). Con agrupación de cuatro, la liberación media tarda 1.272,96 s y con incidencias, 1.440,88 s. | La avería, la calibración y las repeticiones son hipótesis. Comprobar la frecuencia con datos de planta cuando existan. |
| 17 | [Traslado de muestras](criterio-modelado-evaluacion.md#comprobaciones-exploratorias-del-piloto-ampliado). La espera media para agrupar es de 407,66 s en la trayectoria sin incidencias. | El cierre y los bloqueos generan viajes parciales. La estimación por grupos siempre completos infravalora los viajes. |
| 18 | **Cerrado digitalmente.** Los [seis enlaces](intralogistica-automatizada.md#verificación-des-de-seis-enlaces-con-soportes-y-tráfico-en-8-cruces-crn) limitan los despachos por existencias reales de soportes `2 pz` (`8/19/18`) y `3` cunas por `ESP-*` bajo semillas CRN idénticas (`720 h`). | En despacho dedicado, `CUL-01-BRUTO` satura `8` soportes y bloquea la máquina hasta `8.049` veces (`2.139.641,77 s`, espera media `1.255,83 s`, máx. `27.111,35 s`); el `pool` de `6` activos anula los bloqueos (`0` eventos, `0,0 s`, espera media `16,13 s`, máx. `1.455,65 s`, o `1.562,51 s` en baja 24 h sin standby y `1.455,65 s` con standby `N+1`). Queda en `P3` la transferencia mecánica `4` vs `2` piezas. |
| 19 | **Cerrado digitalmente.** Con asignación completa de todos los flujos `O-D`, el [cruce 08](intralogistica-automatizada.md#verificación-des-de-seis-enlaces-con-soportes-y-tráfico-en-8-cruces-crn) recibe tráfico únicamente en la sensibilidad `W-03B` (`1.010,7` cruces medios, `0,0 s` espera) sin afectar a subflotas automáticas (`240 h`, CRN). | El acoplamiento de buffers mide directamente paro por hambre de máquinas: con baja 24 h sin standby sube `33,94 -> 91,27 h` en `TALLER_AL_HORIZ` (`187,41 -> 4.668,28 s` espera) y `37,63 -> 48,54 h` en `TALLER_FE_HORIZ`; la reserva `N+1` la contiene en `34,18 h` y `36,95 h`. Trayectorias continuas multipasillo corresponden a `P3`. |
| 20 | **Parametrizado.** Se mantienen [dos conductores](dimensionado-plantilla.md). En estrés combinado, el tercero reduce el percentil 95 de respuesta auxiliar de 43 a 4,5 min por 87.992,10 €/año. | Base adoptada `manutencion=2` (`0 %` desvíos en muelles); opción `manutencion=3` (`+3`/`+4` personas, `87.992,10 €/año`) parametrizada en `conductores-residuales-u45.json#/criterio_decision` por si el cierre exige `p95 < 10 min` o la ocupación supera el `80 %`. |

## Fabricación y coste de la configuración

| Nº | Prioridad y riesgo | Corrección o comprobación propuesta |
|---|---|---|
| 22 | **Certificados y muestras.** El [consolidado](costes-fabricacion.md) mantiene los certificados por lote de suministro al variar las muestras destructivas. | Actualizar el coste si cambia el número de lotes contratados. |
| 23 | **Coste del programa.** La [base con 307 preformas adicionales](costes-fabricacion.md) suma 111.358.223,53 €/año. | Faltan transformación marginal, el día 236, las preformas de la reserva de plazo y el refuerzo si se adopta la alternativa conservadora. No hay un coste acreditado de entrega en fecha. |
| 24 | **P2 · Precio de origen.** Las preformas pesan el 89,30 % del total. En cigüeñal los servicios de origen suman 6,86 M€/año, incluidos 5,65 M€ de bonificado. En culata hay 1,29 M€ sujetos a revisión. | Conciliar el estado de suministro, tratamiento, certificados e inspección de proveedor con la recepción interna. Distinguir doble facturación de dos controles necesarios. Ninguna de esas cantidades es un ahorro demostrado. |
| 25 | **P2 · Energía parcial.** Los 1.144,111 MWh/año valorados excluyen husillos, parte del lavado, inducción, recarga y servicios. Con 855,889 MWh más cambia la banda de precio del estudio. | Completar el balance por modo de trabajo y horas, descontar consumos ya incluidos y recalcular la banda sobre el conjunto. Separar potencia de acometida, potencia mecánica y consumo. |
| 26 | **P2 · Mano de obra.** Los [2,51 M€/año de brecha](costes-fabricacion.md#subactividad-operativa-eje-operativo--proceso) incluyen pausas y un residuo sin medir. Con lavado dedicado, la ocupación manual entre las horas 184 y 328 alcanza el 65,52 % en A y el 65,59 % en B al 99,6 % de disponibilidad. | Medir las marchas en esa ventana en lugar de prorratearlas. La espera de máquina por operario no mide la disponibilidad de la persona. |
| 27 | **P2 · Reserva de maquinaria.** Los 417.775 €/año de subactividad permanecen constantes al pasar de 99,6 a 98 % por construcción del reparto. A 98 % el cigüeñal promedia 53,586 piezas/h al ritmo nominal. | Condicionar la lectura económica a las entregas del DES. Probar pérdida de una unidad por etapa antes de retirar reservas. Las cuatro unidades sobre el techo agregado de CUL-01 incluyen redondeo por etapa. |
| 28 | **P2 · Coste por entregable.** Los [111,32 M€/año](costes-fabricacion.md#consolidación-de-planta-subactividad-e-incertidumbres-críticas-v300000) incluyen 1,79 M€ comunes sin repartir. Los unitarios por familia usan 300.000 buenas. | Informar del denominador y de la bolsa común. Para cada alternativa recalcular €/entregable y déficit por familia. Presentar los extremos económicos como escenarios sin atribuirles cobertura estadística. |
| 30 | **P2 · Equipos condicionales.** OP-95 depende de la rugosidad posterior al rectificado y OP-20-RES de la necesidad de reserva. | Relacionar la frecuencia de retorno con ciclo, personal y espacio. Separar inversión inicial de sus efectos anuales de 10.630 y 12.599 €, respectivamente, si se activan. |
| 31 | **P2 · Reposición y consumibles.** El [bloque 4.4](costes-fabricacion.md) deja fuera filos, recambios específicos, baterías, calibraciones, gestión de baños y preventivo de diez auxiliares. | Priorizar por consumo anual y efecto de la parada. Vincular vida de herramienta con cambios y preajuste, y separar mano de obra interna de contratos externos. |
| 32 | **P2 · Alcance de inversión.** Hay comparables de equipos de distinta configuración y mercado. Faltan partidas de montaje, integración logística, software, obra e instalaciones en la [base valorada](../scripts/fabricacion/calcular_costes_consolidados.py). | Conciliar alcance por suministro y separar inversión, gasto recurrente, amortización y exclusiones. Comparar la automatización con los costes de integración y disponibilidad. Los 1,29 M€/año laborales del cambio de manutención son solo una parte del balance. |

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
| 108 de diseño | 76 / 32 | 4 / 3 | 4 | 8 / 4 |
| 108 de diseño | 54 / 54 | 3 / 4 | 3 | 6 / 6 |

Los [dos núcleos de taller](distribucion-planta.md#núcleos-de-aseos-de-taller) dejan todos los puestos a 90 s de ida como máximo, el criterio de proyecto. El edificio suma 24 inodoros, con 7 accesibles frente a 3 exigidos, y la [dotación](distribucion-planta.md#validación-de-aforos-aparatos-y-relevo-de-sup-08) cubre 88 y 108 personas en ambos repartos sin contar los núcleos. La [cobertura de salidas](dimensionado-plantilla.md#recorridos-y-salida-al-aseo) cuantifica el trayecto, no el tiempo de uso.

En implantación faltan la franja peatonal de los troncales, el paso ante BR-CIG-E2, el saneamiento y la ventilación de los núcleos y confirmar que los ratios INSST admitan cabinas de uso separado. Tampoco se ha calculado cuántas personas usan cada núcleo a la vez: ASEO-T3 también es el más próximo para OP-30/50, OP-90, CUL-02 y CUL-03.

### Qué debe representar el relevo

El [Convenio del Metal de Cuenca, artículo 26](https://www.asprometal.es/convenios_colectivos/16/582-ConvenioCuenca2025-2028.pdf#page=7) recoge 1.774 h efectivas en 2026 y 15 min de descanso para jornada continuada superior a seis horas de personal adulto. Los 20 min del piloto y los 10 min de solape son hipótesis distintas. Verificar el cómputo de la pausa según convenio o contrato conforme al [artículo 34.4 del Estatuto de los Trabajadores](https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430#a34).

Como precedentes industriales, el [convenio de la FNMT de 2010](https://www.boe.es/boe/dias/2010/02/02/pdfs/BOE-A-2010-1643.pdf#page=10) prevé entrega en el puesto durante un solape de 15 min. El [convenio de Repsol Lubricantes y Especialidades de 2023](https://www.boe.es/buscar/doc.php?id=BOE-A-2023-12191) distingue una compensación específica por el tiempo asociado al relevo. Ninguno fija el régimen de esta planta.

El [cuadrante nominativo](dimensionado-plantilla.md#cuadrante-anual-por-rol) (`cuadrante-anual-u45.json`) y el [desglose económico](costes-fabricacion.md) distinguen la entrega presencial de la pausa y verifican día a día (`persona × fecha × turno`) que cada puesto de relevo presencial cuenta con titular saliente y entrante competente en todos los turnos del año.
