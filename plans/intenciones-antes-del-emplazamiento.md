# Intenciones antes del estudio de emplazamiento

Quiero comprobar la operación de `U-45-COM` y obtener una envolvente exterior
que sirva para cribar nuevas fincas.

## Frente oeste y recepción

- Preparar un día punta de recepción de las tres familias, expedición y
  retorno de vacíos. Usar las entregas de estudio como base, declarar las
  ventanas de llegada, las cargas y los tiempos de servicio que se supongan,
  y contrastar la sensibilidad a los picos. Partir del semirremolque
  convencional previsto para el cribado.
- Comprobar el número de puertas y esperas dentro de la finca y si los dos
  flujos pueden maniobrar a la vez. Si hace falta alternarlos, comprobar que
  con esa regla se absorbe la llegada punta. Verificar los barridos en la
  playa común y si hace falta una bolsa de giro en `TRUNK-DIV-W`.
- Contrastar la liberación de lotes, la acumulación de vacíos y el acopio
  durante el cierre de agosto. Retener entera una entrega base de culata
  requeriría `25,2–26,4 m²` netos y `Q-REC-AL` dispone de `24 m²`
  compartidos con tapa. Comprobar si escalonar las entregas o retener
  lotes en origen evita saturar esa cuarentena.
- Confirmar o recalcular el rectángulo de cribado de `44.151,20 m²` según
  la regla operativa y las superficies que resulten. Registrar en la ficha
  de parcela el vehículo de estudio, la disposición de puertas y esperas
  y los límites del barrido.

[Ficha de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial) ·
[Abastecimiento de culata](../docs/distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta) ·
[Almacenamiento](../docs/definicion-emplazamiento.md#almacenamiento)

## Simulación en paralelo

Ejecutar el [piloto integrado](../docs/criterio-modelado-evaluacion.md#piloto-integrado-por-ventanas-y-capacidad-anual)
con varios turnos y un rearranque. Reutilizar los modelos y entradas del caso
comercial, comprobar primero el balance de piezas en nominal y después la
respuesta ante averías. Contrastar el caudal de cada familia con
`53,805 pz/h` y registrar colas, máximos de ocupación y recuperación del
atraso. Ampliar la ventana o las réplicas si hace falta resolver la
estabilidad o una diferencia que pueda cambiar la decisión. Con un caudal
sostenido, estimar la capacidad con el calendario de `5.640 h/año` y los
efectos de cierres y rearranques, descontando una sola vez los cierres.

## Cribado de fincas y servicios

En paralelo, identificar los servicios que requiere el proceso a partir del
inventario y las rutas. Por cada finca que se estudie, documentar qué
infraestructura está acreditada, con su fuente y punto de conexión cuando
conste. Dejar inconclusas las comprobaciones que carezcan de evidencia según
la [ficha de parcela](../specs/especificacion-parcela.md#suministros-y-servicios).

Abrir el cribado con la caja exterior confirmada o recalculada y sus
hipótesis de operación. En cada finca, comprobar contorno útil, ocupación,
edificabilidad, retranqueos, alturas, acceso y barridos desde la calle, además
de las comprobaciones de admisión de
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md#comprobaciones-y-alcance-de-la-decisión).
