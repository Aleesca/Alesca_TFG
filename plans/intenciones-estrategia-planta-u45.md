# Intenciones para la estrategia de toda la planta U-45

Los planes anteriores resolvían las lagunas una a una y se centraban en camiones y
almacenes. Todas gastan el mismo margen anual, así que este archivo reúne lo que se quiere
hacer mirando la planta entera. Sale de dos rondas de propuestas independientes, de una
búsqueda de práctica industrial y de un debate sobre el personal de cigüeñal.

## Base y límites

- La planta **no necesita más centros de mecanizado ni más cadencia**. Le falta organizar lo
  que puede parar varias líneas a la vez y comprobarlo todo junto.
- La disponibilidad técnica normal es del `99,6 %`, según el criterio de profesionales del
  sector. El `98 %` es un caso exigente. Ninguna fuente abierta acredita el primer valor.
- La producción no abre el 31 de diciembre ni en fin de semana. El mantenimiento sí puede
  usar esos días.
- Una medida es **industrial** si existiría en la planta sin simulación. Si solo cambia el
  modelo o la forma de medir, es **programática**.
- Las dudas de operación se buscan. Si no hay dato publicado, quedan como limitación.
- No se edita `TFG_Memoria/`. Las dos fases están aprobadas, incluidos los 22 años simulados
  de la fase 2. Cualquier otro año simulado se consulta antes.

## Fase 1. Decisiones industriales

Van por orden de efecto sobre el conjunto. Todas son industriales.

### 1.1 Suministros comunes y apertura en caliente

[Costes](../docs/costes-fabricacion.md#bloque-3-energía-v300000) no tiene potencia de
compresor y `SUP-05-06` es una
[reserva conceptual](../docs/inventario-equipos-comerciales.md). Un fallo aquí para las tres
familias. En una encuesta del
[DOE](https://www.energy.gov/sites/prod/files/2016/03/f30/Improving%20Compressed%20Air%20Sourcebook%20version%203.pdf),
el 35 % de las empresas tuvo una parada imprevista del aire en doce meses, y en el 60 % de
esos casos duró dos días o más. [CAGI](https://www.cagi.org/assets/documents/pdfs/SizingTechnicalBrief.pdf)
describe dos compresores del 100 % o tres del 50 % como formas habituales de reserva.

Quiero:

1. Estimar el caudal de aire con los consumos publicados de los equipos elegidos y dejar un
   compresor de reserva. Lo que no tenga consumo publicado se declara, sin rellenarlo.
2. Separar la taladrina de aluminio, la de acero y el aceite de CBN, de modo que una avería
   no pare más de una familia.
3. Fijar qué se protege ante un corte eléctrico, empezando por controles, `OP-70` y `OP-80`,
   y en qué orden se recupera la planta.
4. Mantener el [encendido por calendario](../docs/criterio-modelado-evaluacion.md#parada-de-fin-de-semana-y-festivos)
   de hornos, baños y husillos y añadirle sus condiciones: evaluación de riesgos, alarma y
   aviso a una persona, como pide
   [AWT](https://www.awt-online.org/awt-wAssets/docs/Fachausschuesse/Personnel_free_times_in_heat_treat_operations_2020-12-01.pdf)
   para tratamientos térmicos sin personal.

### 1.2 Herramienta gastada y elevación de la fresa

El ciclo incluye el cambio automático, pero no la reposición por desgaste. El caso más
cercano es un cigüeñal de 42CrMoS4 con 12 taladros de 5 mm:
[97 piezas por broca](https://www.machinery-market.co.uk/news/12246/Drilling-up-to-50x-diameter-in-steel).
A `54,5 pz/h` sería un cambio cada `1,8 h` en el conjunto de `OP-60/110`. Es una referencia
prudente, porque nuestra pieza tiene cuatro galerías. No se extrapola a otras herramientas.

Quiero:

1. Poner herramienta gemela en los almacenes con sitio, prepararla en `SUP-04` y escalonar los
   cambios para que no coincidan máquinas de la misma etapa. Comprobar antes las posiciones
   libres y quién hace el cambio.
2. Incorporar un **medio de elevación en `OP-30/40/50`**. Komatsu exige grúa para cambiar la
   fresa de la [GPM320](https://www.komatsu.com/en-us/products/equipment/machine-tools/crankshaft-processing-machines/gpm320).
   Se parte de dos plumas giratorias de columna de 250 kg con polipasto eléctrico, una por cada
   dos máquinas.
3. Comprobar en el encaje el alcance hasta los dos ejes, el pie de la columna, el paso por
   `TRUNK-CIG` y la altura. La máquina mide `3,05 m` y el brazo del
   [modelo de 5 m consultado](https://www.ttools-shop.de/produkt/vetter-krantechnik-250kg-50m-saeulenschwenkkran-ps-verbundanker-system-elektrokettenzug/)
   queda a `2,5 m`, así que hace falta una columna más alta o un acceso frontal. Ese modelo se
   ancla sin zapata en hormigón C20/25 de al menos 170 mm; la solera no tiene espesor definido.
4. Llevar a costes las dos plumas. Como orden de magnitud, una de 250 kg con brazo de
   `3,895 m` cuesta [8.867 € sin IVA](https://www.jungheinrich-profishop.es/p/grua-giratoria-vetter-incl-polipasto-de-cadena-electrico-liftket-version-de-columna-290275-233200).
   Falta el sobrecoste por altura. El peso de la fresa con su soporte no está publicado: 250 kg
   es un supuesto y la capacidad la confirma el fabricante de la máquina.

### 1.3 Personal de cigüeñal y uso de los dos tornos

Son una sola decisión. Un ensayo corto en memoria, de unas 576 h saturadas, tres semillas,
máquinas al `98 %` y recorridos enteros, da este caudal mínimo de cigüeñal. Hacen falta
`54,5 pz/h`. No está en el almacén de datos. Se repite con `_correr_replica` de
[`ensayar_capacidad_reparto_u45.py`](../scripts/simulacion/ensayar_capacidad_reparto_u45.py)
(36.000 piezas) y los desplazamientos de `recorridos_enteros(…, "planta")` de
[`ensayar_fase2_huecos_u45.py`](../scripts/simulacion/ensayar_fase2_huecos_u45.py); para los dos
tornos, `parque_extra` suma uno a `OP-20`.

| Personas en `OP-20/60/110` + `OP-30–50/100` | Un torno produciendo | Los dos a la vez |
| --- | ---: | ---: |
| 4+2, actual | 55,3 | 56,0 |
| **3+3, sin contratar** | **56,6** | 48,5 |
| 4+3, una persona más por turno | 58,0 | 57,2 |

Se adopta como **propuesta por confirmar**:

- **3+3 con las zonas actuales.** Las tres opiniones del debate coinciden. Agrupar los puestos
  vecinos o poner a los seis en común rinde menos de `54,5`.
- **Tornos alternados por semanas**, uno produciendo y otro preparado. Los dos a la vez no son
  compatibles con 3+3; la explicación probable son los viajes entre los extremos de la zona, sin
  comprobar. Este ensayo es posterior al debate. Alternar reparte el desgaste y comprueba
  que ambos funcionan, que es el criterio 50:50 de
  [Plant](https://www.plant.ca/features/155631) para equipos con reserva, descrito para motores
  y bombas. Se mantiene la entrada en servicio antes de 8 h.

Quiero:

1. Recalcular bajas, cesiones entre zonas y relevos con 3+3. Con una baja quedan cinco personas
   y `54,8 pz/h`, casi sin margen. El tercer relevista se habilita también en `OP-30–50/100`.
2. Exigir que quien cambia de zona tenga la competencia del puesto. Que cuadre el número no basta.
3. Contratar solo si lo pide la prueba conjunta, con los criterios de la fase 2. El puesto
   costaría `85.382 €/año` por tres titulares, más sus ausencias.
4. Corregir en [recorridos](../docs/dimensionado-plantilla.md#recorridos-y-salida-al-aseo) la
   afirmación de que con distancia entera no se llega a `54,5`. Da `54,36` de media y `53,96` de
   mínimo; al repetirlo salen `55,69` y `55,31`, mientras que el caso a media distancia sí se
   reproduce (`57,99`). Hay que encontrar la causa y dejar el ensayo en un script con registro.

### 1.4 Calidad del proceso

No hay estudio de capacidad de proceso. Las
[puertas de calidad](../docs/rutas-fabricacion.md#esperas-calidad-y-retornos-comunes) ya dicen qué
se hace con cada pieza dudosa.

Quiero:

1. Elegir las cotas críticas de cada familia y fijarles un requisito.
   [Ford](https://www.iatfglobaloversight.org/wp/wp-content/uploads/2026/11/Ford-IATF-CSR_Nov-2026-SCCAF.pdf)
   pide Ppk superior a `1,33` en serie. Es un requisito de compra y aceptación, no un resultado
   de la planta.
2. Exigir primera pieza buena después de cada apertura, cambio de herramienta y avería, y retener
   lo producido desde la última comprobación conforme.
3. Comprobar que `SUP-03` admite esas medidas en la apertura del domingo.

### 1.5 Primer año

La reserva de 325 bastidores por familia son `3.900` piezas, unas `72 h` de producción. Los
[cupos anuales](../docs/rendimiento-produccion.md#reparto-del-riesgo-entre-rechazo-y-plazo) no las
incluyen. Los documentos dicen que no se comprometa la primera entrega sin ellas, pero no cuándo
se fabrican.

Quiero:

1. Añadir una preserie antes de la primera entrega, que llene la reserva y sirva para aceptar las
   máquinas.
2. Separar el año de arranque del año estable, que es el que representan los cálculos.
3. Declarar la curva de subida como limitación, porque no hay una publicada para esta planta.

### 1.6 Un solo plan de emergencias

El torno y la lavadora de tapa ya tienen el [suyo](../docs/criterio-modelado-evaluacion.md#averías-largas-en-op-20-y-tap-03).
IATF 16949 ([6.1.2.3](https://www.iatfglobaloversight.org/wp/wp-content/uploads/2025/11/IATF-16949-SIs-Nov-2025.pdf))
pide cubrir también suministros y falta de personal, probar el plan periódicamente y revisarlo al
menos una vez al año.

Quiero:

1. Reunir en un sitio las respuestas para `OP-20`, `TAP-03`, aire, electricidad, fluidos, falta de
   personal y falta de preformas: quién decide, en cuánto tiempo y qué se protege primero.
2. Mantener para `TAP-03` los repuestos, el lavado en `CUL-03` y el externo. La segunda lavadora se
   reconsidera solo si `CUL-03` no puede dejar limpias las tapas.
3. Revisar el aviso de `6–8 h` a proveedores, más exigente que los plazos de los
   [manuales consultados](../docs/distribucion-planta.md). El plan debe funcionar con las primeras
   `24–48 h` de envíos ya firmes.

### 1.7 Preformas, si queda margen por cubrir

Es lo menos urgente. Los 603 bastidores vacíos de terminado ocupan `ALM-ENT`, mientras `ALM-PT`
usa como máximo 811 de sus 1.620 huecos por familia.

Quiero:

1. Estudiar el traslado de los vacíos a una zona separada de `ALM-PT`: carga de las retráctiles,
   cruces y limpieza.
2. Con el hueco liberado, añadir de 30 a 40 bastidores de preformas por familia para cubrir dos
   cortes de 48 h. Es una estimación que debe confirmar el balance de reposición. Supone entre
   `118.000` y `157.000 €` de existencias a los
   [precios de referencia](../docs/costes-fabricacion.md).
3. No hacerlo si la prueba conjunta ya cubre los dos cortes.

## Fase 2. Prueba conjunta

Es programática: comprueba las decisiones, no las sustituye. Hasta ahora cada ensayo cambiaba un
solo supuesto.

**Casos: 18 años.** Tres repartos (4+2, 3+3 y 4+3, con un torno produciendo), las tres semillas de
menos margen (`20263019`, `20263021`, `20263041`) y dos disponibilidades (`99,6 %` y `98 %`). Todos
con recorridos enteros, bajas del `7,71 %`, preventivo que para la máquina y retrabajo del `2 %`.

**Emergencias: 4 años** sobre el reparto elegido, con la semilla de menos margen al `98 %`:
`TAP-03` parada 48 h a mitad de año con `CUL-03` de apoyo, `OP-20` con cambio de torno en 8 h, dos
cortes de preformas de 48 h y un corte eléctrico de 1 h.

**Se acepta** si se liberan los tres cupos, caben los almacenes y el margen supera las `20,9 h` que
pueden costar las paradas semanales. El tiempo de herramienta no se inventa: el margen restante dirá
cuánto admite la planta al año.

**Personal de cigüeñal:**

- Si 3+3 cumple, se queda.
- Si falla y 4+2 cumple, se vuelve al reparto actual.
- Si fallan los dos por falta de atención en cigüeñal y 4+3 cumple, se contrata.
- Si fallan los tres, el problema no es de personal y se busca la causa.

## Lo que se deja como está

- Cadencia de `54,5 pz/h`, número de centros de mecanizado y cuarta `OP-90`.
- Calendario, cierre conjunto de agosto y cuatro esperas de camiones.
- Preventivo: las paradas largas ya van en fines de semana, festivos y agosto.

## Limitaciones que se declaran

Se han buscado y no hay dato publicado para una planta como esta:

- minutos por cambio de herramienta gastada y hasta la primera pieza buena;
- vida de la fresa interior de `OP-30/40/50` y de la broca de `OP-60` en nuestras condiciones;
- peso de la fresa de la GPM320 con su soporte;
- lavado de tapas en una lavadora de culatas durante una avería;
- qué suministro para más una planta de mecanizado y cuánto tarda en recuperarse;
- curva de arranque del primer año.

## Orden y retirada

1. Fase 1 en los documentos dueños y en costes, una decisión por commit.
2. Fase 2 con los 22 años de su lista.
3. Ajuste de 1.3 y 1.7 según el resultado.
4. Este archivo se retira cuando todo esté en sus documentos.
