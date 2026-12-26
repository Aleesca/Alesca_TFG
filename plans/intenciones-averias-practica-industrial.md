# Intenciones para tratar las averías como se hace en la industria

La `#63` distingue en cada máquina averías rutinarias y mayores, pero copia de unos artículos la
frecuencia, la duración o las dos cosas, y con esas frecuencias monta una «línea real». Quiero
quedarme con la forma de proceder de esos artículos, no con sus cifras, y tratar las averías como lo
haría quien proyecta una planta nueva sin historial.

Las decisiones de este archivo están aprobadas. Falta ejecutarlo, y solo queda pendiente mi visto bueno para
la campaña anual.

## Base y límites

- Se trabaja en la rama `refactor/averias-practica-industrial`, que sale de `main` tras la `#63`.
- Dueños: [criterio de modelado](../docs/criterio-modelado-evaluacion.md) (averías por tipo, campaña de
  fiabilidad y refuerzo de mantenimiento) y [plantilla](../docs/dimensionado-plantilla.md) (correctivo y
  preventivo).
- Mantengo el `99,6 %` y la decisión sobre el plazo, que se toma con `A996_base` y no depende de esas
  cifras.
- No toco las reglas del motor. Si alguna deja de usarse, se retira.
- La campaña anual se lanza solo con mi visto bueno, después de una prueba corta.
- No edito `TFG_Memoria/`.
- Código afectado: [`calcular_leyes_averia.py`](../scripts/simulacion/calcular_leyes_averia.py),
  [`contrastar_disponibilidad_estocastica.py`](../scripts/simulacion/contrastar_disponibilidad_estocastica.py)
  (`ESCENARIOS_POR_TIPO`),
  [`ensayar_averias_por_tipo.py`](../scripts/simulacion/ensayar_averias_por_tipo.py) y
  [`test_leyes_averia.py`](../tests/simulacion/test_leyes_averia.py).

## Qué falla ahora

- La línea real no es una planta real. Junta frecuencias de otras fábricas, y casi toda la diferencia
  con la planta adoptada viene de [Wang et al. (2014)](https://koreascience.or.kr/article/JAKO201431057577259.pdf),
  que no dice qué paradas cuenta como avería.
- La mitad de las catorce operaciones de Wang no llega al `98 %` de disponibilidad (tabla 3). Esas
  máquinas no cumplirían un pliego como el de ZF, así que no sirven para representar equipos nuevos.
- La lista de repuestos en planta se eligió mirando qué averías acompañaban a los años con menos margen
  de la simulación.
- El umbral que saca el preventivo del turno (`99 %`) se apoya en la línea real.

## Qué hace la industria

Lo buscaron DeepSeek y Grok, y las citas de abajo se han comprobado en cada documento.

- **Sin historial se estima.** Se pregunta al fabricante o a gente de planta, se miran sistemas parecidos,
  de la misma empresa o de otra, o se usan bibliotecas de datos
  ([Skoogh y Johansson, 2008](https://www.informs-sim.org/wsc08papers/212.pdf), §4.4). Delphi partió de
  máquinas en marcha parecidas a las que iba a comprar y mezcló compromisos firmes con conjeturas
  fundadas ([2008](https://www.informs-sim.org/wsc08papers/055.pdf), §4.2 y p. 472).
- **Un perfil común y un porcentaje de avería.** En su modelo aproximado, Ford usaba una distribución
  típica de la casa y solo pedía el porcentaje de avería
  ([2001](https://www.informs-sim.org/wsc01papers/113.PDF), §4.2). Con datos de la línea en marcha pasó
  a ajustarla por máquina, y dejó de descartar las averías de más de `10 h`
  ([2018](https://www.informs-sim.org/wsc18papers/includes/files/293.pdf), §2.3.1).
- **La disponibilidad se contrata.** [ZF](https://www.zf.com/apps/supplierboard/rest/filesv/download?id=590)
  exige al menos el `98 %` por máquina, medido como media de tres meses según VDI 3423 (§1.5.3). También
  exige recambios en `24 h` en días laborables durante `15` años (§1.6.2).
- **La duda se cubre cambiando la disponibilidad.** [Dürr](https://www.durr-consulting.com/en/market-insights/case-studies/virtual-factory-planning)
  simula un caso bueno, uno medio y uno malo, con distinta disponibilidad, mantenimiento y
  preparaciones.
- **Los repuestos críticos salen de un análisis de riesgo.** ZF clasifica cada pieza por la consecuencia
  del fallo, su frecuencia y lo fácil que es detectarlo (§1.6.2.1). Ninguna fuente los saca de una
  simulación.
- **El preventivo va fuera de producción.** En la planta de motores de GM en Toluca se hacía siempre en
  segundo o tercer turno o en fin de semana, y la línea estudiada trabajaba un solo turno
  ([1995](https://informs-sim.org/wsc95papers/1995_0133.pdf), pp. 882 y 883).
- **Las réplicas salen de la confianza que se pide.** La [VDA 4811](https://www.vda.de/dam/jcr:c667e5ea-115b-4aa9-b2c0-e35ceb69c4ef/1395759260_en_358330402.pdf)
  la fija al definir el proyecto y pide contrastar los datos con un cálculo a mano (pp. 12 y 17).

Los dos agentes ven excesivos los `59` años porque otros casos usan de `5` a `20` réplicas de una o dos
semanas. Esos casos miden la producción media. Aquí se comprueba un plazo anual, y `59` es el mínimo para
acreditar un `95 %` de cumplimiento con un `95 %` de confianza si no falla ninguno. Se mantienen para
decidir.

## Qué quiero conseguir

### 1. Retirar la línea real

Quitar `linea_real` y sus cinco variantes `real_*` del código, del registro y de los documentos, con las
tablas de operaciones publicadas y la conversión de horas de calendario a horas de uso.

### 2. Una ley común para todas las máquinas

- La frecuencia sale del `99,6 %`, igual en todas.
- La rutinaria es la de la base: `45 min` y `σ = 0,95`.
- La mayor se compone de lo que se hace en planta: desmontar, esperar el conjunto y montar. La espera es
  la entrega contratada o el rato de traerlo del almacén. No se sortea su duración.
- La parte de averías mayores es la que sale de Yang para los centros de mecanizado, un `2,3 %`
  (`leyes-averia.json#/centros_publicados/parte_mayores`). Se declara como supuesto para todas las
  máquinas, porque no hay otro dato.
- El oficio sigue el reparto de la planta.
- Solo cambia lo que depende de la propia máquina: el horno se enfría y se recalienta, el generador lo
  repara un eléctrico y `OP-140` no tiene mayores.
- La frecuencia se fija con la entrega contratada en todas. Tener el conjunto en planta acorta la avería,
  no la hace más frecuente.

### 3. Un caso medio entre el bueno y el malo

Quedan la planta adoptada al `99,6 %`, la misma al `99 %` y `A980_ZF` como límite. `A996_tipos` se retira,
porque los repuestos ya no se justifican comparando con ella. En el caso del `99 %` sube la frecuencia y no
la duración, que ya la prueba `A980_ZF`. Ese `99 %` es el umbral de la revisión mensual, así que dice si al
saltar el aviso todavía hay margen para reaccionar. Hoy ese nivel solo se ha probado con una semilla y averías de `4 h`
(`fiabilidad-plazo-cobertura-continua.json#/bloque_c_robustez_y_equilibrio/barrido_mttr_4h`).

### 4. Repuestos por criticidad

Una tabla corta en el criterio, por máquina: qué pasa si falla (si es única, si marca el ritmo, si deja
piezas sin revenir), con qué frecuencia, si se ve venir y si ya tiene respaldo. De ahí sale la lista de
conjuntos en planta, y el resto queda con la entrega en `24 h`. Si la lista cambia, se corrige
`CONJUNTOS_EN_PLANTA`. Qué conjuntos se guardan para los centros sigue saliendo de las averías de Yang.

### 5. Preventivo

Sigue en turno, que es el caso desfavorable, y sacarlo a días sin producción sigue siendo la primera medida
si la disponibilidad baja del `99 %`. Se justifica por lo que hace el sector y por el ensayo que ya existe
(`fase2-huecos.json#/casos`), sin la línea real.

### 6. Los artículos, como contraste

[Yang et al. (2013)](https://web.archive.org/web/2020id_/http://www.ein.org.pl/sites/default/files/2013-02-10.pdf)
siguieron durante cinco años centros de mecanizado de automoción, que son el mismo tipo de máquina que los
de culata y tapa. Su frecuencia respalda el `99,6 %` y se queda en el documento como comprobación. En el
modelo solo entra su parte de averías mayores. De Wang y de Sellitto no se usa ninguna cifra.

### 7. Vehículos

Su frecuencia también es de un artículo. Buscar una sola vez qué disponibilidad contratan los fabricantes y
aplicarla como en las máquinas. Si no aparece, se quedan como están y se declara como limitación.

## Qué se queda como está

- Las dos clases de avería, el técnico libre mientras llega el repuesto, la salida de la pieza y la cuna
  libre junto a `OP-60/110`.
- La entrega contratada en `24 h`, `cov4` y los respaldos de `OP-20` y `TAP-03`.
- `A996_base` como base de los demás ensayos y `A996_largas` como sensibilidad.

## Orden de trabajo

1. Tabla de criticidad y lista de repuestos, sin simular.
2. Búsqueda de la disponibilidad de los vehículos.
3. Ley común, caso del `99 %` y retirada de la línea real, con sus pruebas.
4. Prueba corta y, con mi visto bueno, los `59` años de la planta adoptada (con `cov4` y con `cov3`) y del
   caso del `99 %`.
5. Documentos dueños al día y retirada de este plan.
