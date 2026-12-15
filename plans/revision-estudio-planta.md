# Revisión pendiente del estudio de planta U-45 de Tarancón

Determinar qué configuración permite entregar **300.000 piezas buenas de cada
familia antes del cierre anual** y cuánto cuesta sostenerla. Las alternativas
de [capacidad](../docs/criterio-modelado-evaluacion.md#cadencia-sostenida-en-el-des)
permiten admitir los cupos sobre el papel. Ninguna acredita aún su entrega.
El [registro de riesgos](../docs/riesgos-estudio-planta.md) detalla las
condiciones de cada comprobación.

## Qué queda de los siete objetivos

| Objetivo | Punto de partida | Trabajo pendiente |
|---|---|---|
| 1. Turnos y relevos | Relevo escalonado con entrega presencial en siete puestos. El saldo anual cubre las 822,5 h de solape. | Comprobar día a día la continuidad por competencia, incluidas las pausas de lavado y los nueve indirectos. |
| 2. Aseos y vestuarios | [SUP-08 y segundo núcleo](../docs/distribucion-planta.md#segundo-núcleo-de-aseos-de-taller) dimensionados. | Resolver la ida superior al criterio de proyecto de 90 s desde OP-60/110, OP-70, OP-80 y SUP-04. Verificar accesibilidad, simultaneidad y sustituciones en los recorridos resultantes. |
| 3. Fabricación y distribución | Broca de OP-60 corregida, arco abierto JI1 comprobado estáticamente y seis bastidores en Q-TAP. | Verificar en [TAP-01](../docs/diseno-fabricacion-estudio.md) retirada, secuencia, accesos y solape de aprietes. Recalcular ciclo, personal y espacio si cambia la configuración. Confirmar el supuesto de probeta externa en OP-10 o valorar su consumo interno. |
| 4. Plantilla | [79 directos y 9 indirectos por turno](../docs/dimensionado-plantilla.md#cuadrante-anual-por-rol). Las 289 personas de base presuponen ausencia adicional nula. | Construir el cuadrante por persona y fecha para el calendario elegido. Contrastar ausencias, polivalencia, preventivo, apoyo externo y demanda de los dos conductores. |
| 5. Simulación | Se han ensayado retenciones, laboratorio, paradas, suministro, retornos y [transporte](../docs/intralogistica-automatizada.md). | Integrar las restricciones que afectan al corte. Comprobar la cola física de CUL-02, la disponibilidad de soportes, la asignación del cruce 08 y el efecto de las demoras sobre la alimentación. Mantener como sensibilidades las frecuencias sin evidencia. |
| 6. Capacidad anual | A mantiene 53,906 piezas/h durante 5.640 h. B mantiene el ritmo nominal durante 5.650,6 h. | Ejecutar el cierre descrito abajo y cuantificar el ajuste mínimo que supere el criterio en las tres familias. |
| 7. Costes | La [base con 307 preformas más](../docs/costes-fabricacion.md) asciende a 111.358.223,53 €/año. | Valorar la transformación adicional, el calendario, las sustituciones, el mantenimiento y las modificaciones de equipos y obra. Conciliar energía, consumibles y alcance de proveedor. Separar costes comunes y calcular €/pieza buena liberada en plazo. |

## Qué impide acreditar las entregas

1. **Los cupos son mínimos.** Con el [criterio de rechazo](../docs/rendimiento-produccion.md#extrapolación-estadística-al-programa-de-900000-buenas)
   y 304 muestras destructivas en cigüeñal, deben completarse 303.461 culatas,
   303.461 tapas y 303.768 cigüeñales para sostener la reserva. El umbral
   exacto es `1 − 0,025/3`. Con una bruta menos en la familia evaluada, la
   probabilidad baja al 99,1638 % en culata o tapa y al 99,1468 % en cigüeñal.
2. **El cigüeñal llega al corte con trabajo pendiente.** Sin averías, quedan
   214 en A y 184 en B incluso con unos 40 min para vaciar la línea. El
   balance anual concede 6 y 9,3 min. Son saldos del ensayo reducido, no
   déficits anuales. Culata y tapa sí vacían en esa trayectoria.
3. **El caudal medio con averías queda por debajo del necesario.** Al extrapolar
   las horas 16–320, el déficit frente al cupo en piezas brutas es el siguiente.
   Son proyecciones condicionadas a la ventana y a una transición nominal.
   No se les suman las piezas pendientes del punto anterior.

   | Alternativa | Disponibilidad supuesta | Culata | Tapa | Cigüeñal |
   |---|---:|---:|---:|---:|
   | A | 99,6 % | 187 | 25 | 652 |
   | A | 98,0 % | 341 | 242 | 659 |
   | B | 99,6 % | 108 | 123 | 737 |
   | B | 98,0 % | 295 | 154 | 640 |

4. **No se ha demostrado estabilidad anual.** El trabajo en curso de tapa
   crece significativamente en los cuatro casos. En cigüeñal, incluso el
   extremo superior del intervalo del 95 % del caudal medio queda por debajo
   del necesario en los cuatro casos. Las 12 réplicas por caso miden la
   dispersión entre trayectorias. La fase de los lotes también cambia la
   media y no se corrige solo aumentando las réplicas.
5. **La disponibilidad del piloto sigue sin respaldo del cálculo de mantenimiento.**
   El [preventivo compartido](../docs/dimensionado-plantilla.md#cobertura-de-mantenimiento-por-turno)
   da 95,41–96,79 % y con apoyo externo en una hora, 96,88–97,16 %.
   Falta conciliar esos tiempos con el calendario y las averías simuladas.

## Orden de comprobación y criterio de cierre

1. **Reproducir el corte con cupos exactos.** Fijar calendario, transición de
   agosto y existencias iniciales y finales por familia. Conservar la fase
   de los lotes y el tiempo real de vaciado. En el año, 303.768 cigüeñales
   forman 8.438 cargas de 36. El redondeo de cigüeñal aparece al reducir el
   ensayo. En culata y tapa sobran cinco piezas por familia al agrupar de
   doce. Representar la última carga de cada tramo sin descartar piezas.
2. **Localizar la pérdida de salidas.** Comparar A y B con las mismas semillas
   y registrar por etapa entradas, esperas, bloqueos, averías, reparaciones,
   retenciones y liberaciones. Contrastar primero el caso sin averías y
   después la cobertura efectiva de personal y mantenimiento. Separar
   efectos de calendario, lotes y recursos antes de proponer más equipos.
3. **Comprobar el programa completo.** Conciliar por réplica las existencias,
   las entradas y las salidas. Contar solo piezas conformes liberadas en
   plazo, descontar las muestras y aplicar el rechazo una sola vez. Distinguir
   la probabilidad binomial condicionada a terminar el cupo de la incertidumbre
   de terminarlo a tiempo. Justificar el riesgo conjunto sin consumir dos
   veces el presupuesto del 5 % ni agotar existencias iniciales sin reponerlas.
4. **Dimensionar y valorar el cambio mínimo.** Si persiste el déficit,
   ensayar por separado el adelanto del último lote, las horas adicionales
   y el refuerzo del recurso que limite las salidas. Comparar cobertura y
   coste con idéntico criterio de entrega. Documentar como pendientes los
   datos de implantación de los riesgos 33–37 que exceden el alcance digital.
