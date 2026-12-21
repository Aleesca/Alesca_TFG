# Intenciones para cerrar los huecos de la simulación de U-45

Quiero comprobar los supuestos de la simulación que más pueden cambiar la
conclusión de entrega de `V300000`. La campaña de `59` años ya cubre la
variabilidad dentro del modelo, pero todos esos años comparten las mismas
hipótesis. Repetir más semillas no las comprueba.

No consultamos a proveedores ni fabricantes. Por eso, donde falte un dato suyo,
quiero calcular **cuánto se puede tolerar sin incumplir** y dejarlo como
requisito de compra o de contrato, en vez de inventar un valor.

## Base y límites

- Parto del [corte anual vigente](../docs/criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos):
  `54,5 pz/h`, `cov4`, cobertura continua, bajas y cupos exactos. El margen de
  referencia es el de la semilla crítica `20263041`, `35,24 h`
  (`fiabilidad-plazo-cobertura-continua-u45.json#/bloque_a_nominal_59`).
- Se conservan las 79 máquinas, los buffers y la plantilla. Solo se propone un
  cambio si un ensayo incumple y el cambio mejora la entrega.
- La planta cierra del viernes a las 22 h al domingo a las 22 h, cada festivo
  desde las 22 h de la víspera hasta las 22 h del festivo, y todo el 31 de
  diciembre. Son decisiones tomadas que el cuadrante todavía no recoge (1.1).
- No se edita `TFG_Memoria/` ni se sobrescriben los registros congelados.
- Las simulaciones anuales se lanzan solo con mi visto bueno sobre la lista
  cerrada de casos.

## Fase 1. Cálculos sin simular el año

### 1.1 Semana de domingo a viernes y festivos

Quiero que la semana empiece el domingo a las 22 h y acabe el viernes a las 22 h,
con las noches de domingo a jueves. El
[cuadrante](../scripts/plantilla/programacion_turnos_u45.py) va hoy del lunes a
las 6 h al sábado a las 6 h. Va primero porque los demás cálculos de esta fase
dependen de ese horario.

Es lo que fijan los convenios de automoción consultados:
[Ford España](https://www.boe.es/eli/es/res/2022/09/22/%281%29) (art. 18, años
2022 a 2024),
[Iveco Madrid](https://www.bandomovil.com/userFiles/5p/5paphConvenioColectivoIvecoEspaaS.L.CentrodetrabajodeMadrid20242025digital.pdf)
(art. 22, con la noche del viernes solo como excepción en áreas de apoyo),
[Gestamp Vigo](https://www.convenioscolectivos.net/wp-content/uploads/2023/01/gestampvigo.pdf)
e [IAC](https://bop.dpz.es/BOPZ/obtenerContenidoEdicto.do?idEdicto=848702&numBop=265&fechaPub=s%E1bado%2016%20de%20noviembre%20de%202024).
Son casos concretos, no una estadística del sector.

En los festivos quiero el mismo corte: 24 h de cierre, de las 22 h de la víspera a
las 22 h del festivo. La noche que empieza entonces es el primer turno del día
siguiente y trabaja 2 h dentro del festivo. En el calendario de 2025 ocurre 8
veces: 1, 6 y 28 de enero, 1 de mayo, 19 de junio, 8 de septiembre, y 8 y 25 de
diciembre. La ley española no fija qué noche se para. Es el corte que usa el
[convenio de Edscha Burgos](http://bopbur.diputaciondeburgos.es/sites/default/files/private/publicado/bopbur-2026-183/bopbur-2026-183-anuncio-202603980.pdf)
para separar el festivo de su calendario habitual, y la ley alemana lo admite en
fábricas con turno de noche
([ArbZG, art. 9.2](https://www.gesetze-im-internet.de/arbzg/__9.html)).

Descarto reabrir a las 6 h del día siguiente: se perderían 8 noches, `64 h`, más
que el margen de cualquiera de los 59 años.

Quiero:

1. Pasar la noche al principio de cada día productivo, a las 22 h de la víspera,
   sin cambiar los 235 días, los 705 turnos ni las `5.640 h`. El primer turno del
   año empieza el 1 de enero a las 22 h y el último acaba el 30 de diciembre a la
   misma hora.
2. Rehacer el cuadrante y comprobar descansos, jornada y ausencias.
3. Ver si el convenio aplicable obliga a pagar aparte las dos horas del domingo o
   festivo, como hacen Ford e Iveco con el domingo, y llevarlo al coste laboral.
4. Comprobar si el nuevo orden de turnos cambia el plazo anual. Bastan las tres
   semillas de la fase 2, con el mismo visto bueno.
5. Adaptar lo que dependa de la hora de apertura: muelles, recepción, vestuarios
   y preventivo de sábado.

### 1.2 Parada de fin de semana y festivos

El modelo une los 235 días productivos y solo para en agosto. Las otras 53
paradas del calendario no existen: cada semana sigue donde quedó la anterior, con
las piezas dentro y sin pérdida de arranque. Es un supuesto que no estaba
escrito, no una exigencia de ninguna norma ni de un plan anterior.

Importa por dos cuentas sobre datos guardados:

- Perder unos `40 min` de producción en cada parada (`35,24 h / 53`) agota el
  margen de la semilla crítica.
- Vaciar toda la línea en cada parada no es viable. Con la pérdida de transición
  de `cierre-capacidad-u45.json#/balance_anual/por_familia`, el cigüeñal
  perdería unas `4,7 h` por parada, cerca de `250 h` al año.

**Qué dicen las fuentes.** No se ha encontrado ninguna norma que obligue a
vaciar la línea ni a dejarla llena; lo decide cada planta. Tampoco se ha
encontrado una fuente que describa la práctica en líneas de culatas o
cigüeñales. Lo publicado apoya tratar aparte algunos procesos:

- [Inductotherm](https://inductothermgroup.com/wp-content/uploads/Troubleshooting-and-Prevention-of-Cracking-in-Induction-Hardening-of-Steels_-Lessons-Learned-Part-2_.pdf)
  (octubre de 2019, p. 36) pide revenir lo antes posible tras el temple por
  inducción, porque una demora larga puede causar grietas. No fija un máximo
  para 42CrMo4.
- [Benedikt et al. (2020, §1)](https://arxiv.org/html/2005.06270v1) describen una
  línea de temple de Škoda Auto cuyos hornos se calientan al empezar la semana y
  se enfrían al acabarla.
- El [manual de limpieza acuosa de Alconox](https://www.alconox.com/wp-content/uploads/2024/02/Aqueous-Cleaning-Handbook-5th-Edition-Online-Protected-20240223.pdf)
  (cap. 3) recomienda retirar pronto el agua tras el lavado para reducir la
  corrosión del metal.

**Regla que quiero evaluar** (propuesta, no decisión vigente):

| Zona | Al cerrar | Al abrir |
| --- | --- | --- |
| Mecanizado y buffers | Se acaba la operación en curso y las piezas se quedan, identificadas y protegidas | Se sigue donde se dejó, tras calentar husillos |
| `OP-70 → OP-80` | `OP-70` para antes, de modo que ningún cigüeñal templado quede sin revenir | Horno ya caliente al abrir |
| `OP-120` y resto de lavado | No queda acero mojado: se lava, se seca y se protege | Baños a temperatura al abrir |

Quiero obtener:

1. Con cuánta antelación debe parar `OP-70`, según el ciclo y las cestas de
   `OP-80`, y cuánto se recupera después con su capacidad sobrante.
2. La pérdida por parada de cada familia frente al límite de `40 min`.
3. Quién calienta hornos, baños y husillos antes de abrir, o si basta con un
   temporizador. El cuadrante no tiene hoy a nadie para eso.

### 1.3 Entregas al cliente

El ensayo anual comprueba el total, no si hay piezas para cada camión. Quiero el
saldo de terminado por familia (liberadas buenas menos expediciones), el stock
inicial mínimo, las citas que habría que aplazar y si todo cabe en `ALM-PT`. La
expedición sigue suspendida en agosto.

### 1.4 Recuperación tras un corte de suministro

[`comprobar_reposicion_u45.py`](../scripts/simulacion/comprobar_reposicion_u45.py)
supone 13 camiones de entrada cada 8 h tras un corte. Con los `83,25 min` por
visita del escenario `S4` necesitan `1.082 min` de puerta y hay `960`. Quiero
rehacer la recuperación con dos puertas y dar las horas sin camiones que la
planta tolera, como condición para acordar con el proveedor.

### 1.5 Correcciones

- La comprobación de espera en `ALM-ENT` del corte anual solo mira culata. El
  cigüeñal llega a 28 bastidores (336 piezas), por encima de las 300 netas.
  Aclarar en el documento dueño que el espacio conjunto lo comprueba el balance
  de reposición, y registrar las tres familias.
- El [balance de agosto](../docs/definicion-emplazamiento.md#almacenamiento) usa
  144 días previos al cierre y el calendario tiene 145. Recalcularlo.
- Separar el objetivo de plazo del `99 %` de lo acreditado por los 59 años, al
  menos un `95 %` dentro del modelo.

## Fase 2. Años simulados sobre las semillas ajustadas

Solo tras cerrar la fase 1 y con mi visto bueno. Al elegir las semillas con menos
margen (`20263041`, `20263019` y `20263021`), el resultado sirve para buscar
fallos, no para dar una probabilidad.

| Ensayo | Casos | Años |
| --- | --- | ---: |
| Semana de domingo a viernes | Referencia de los demás ensayos. Tres semillas | 3 |
| Recorridos enteros | `62 m` entre `OP-20` y `OP-60/110`; y toda la planta. Tres semillas | 6 |
| Avería larga | `OP-20` y `TAP-03`, parada de 8, 24 y 48 h, a mitad de año y cerca del cierre. Semilla crítica | 12 |
| Preventivo que para la máquina | Todas las horas de turno. Tres semillas | 3 |
| Retrabajos | `0,5`, `1` y `2 %`. Semilla crítica | 3 |

- **Recorridos.** El modelo usa la mitad de la distancia entre puestos. Un
  [ensayo previo](../docs/dimensionado-plantilla.md#recorridos-y-salida-al-aseo)
  no llegó a `54,5 pz/h` con recorridos enteros, pero no se guardó ni se llevó al
  año completo.
- **Averías.** Todas las máquinas comparten ley, con 45 min de reparación media.
  `OP-20` y `TAP-03` son únicas y una cuenta previa les da unas `35 h` de parada
  tolerable en el peor momento. El motor no admite hoy mezclar esa ley con una
  parada fijada, así que hará falta un cambio pequeño con su prueba.
- **Coste.** Son 27 años. La última tanda de 12 tardó unos 17 min, así que
  espero unos 40 min de cálculo.

## Fase 3. Decidir solo si algo falla

| Si ocurre | Entonces |
| --- | --- |
| La semana de domingo a viernes empeora el plazo | Revisar el reparto de bajas por turno antes de seguir con los demás ensayos |
| La parada semanal cuesta más de lo que admite el margen | Ajustar la regla de parada o el arranque anticipado antes de tocar la cadencia |
| Fallan los recorridos enteros | Revisar qué puestos comparte cada persona en la zona de `OP-20/60/110` |
| `OP-20` no soporta una parada de 48 h | Comparar la reserva ya valorada `OP-20-RES` con un plazo máximo de reparación |
| `TAP-03` no la soporta | Fijar repuestos críticos o un plazo máximo de reparación |
| Fallan preventivo o retrabajos | Dar el máximo admisible y, en preventivo, mover fuera de turno solo lo que pare máquina |
| Todo cumple | Dejar la planta como está y registrar los límites encontrados |

Un ensayo falla si deja cupos sin liberar o si `margen_h < 0`.

## Fuera de alcance

Repetir la campaña de 299 años, volver a ensayar una máquina menos, simular el
tráfico de varios vehículos, pasar el modelo a Simio, validar en planta y
redactar la memoria.

## Cierre

Los resultados van al almacén SQLite y las conclusiones, a su documento dueño
([criterio de modelado](../docs/criterio-modelado-evaluacion.md),
[distribución en planta](../docs/distribucion-planta.md) o
[plantilla](../docs/dimensionado-plantilla.md)). Este archivo se retira al
incorporarlas.
