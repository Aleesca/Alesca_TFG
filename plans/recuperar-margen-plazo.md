# Comprobar y mejorar el margen del plazo

Se quiere saber cuánto margen tiene el plazo con la planta esperada y mejorar la operación
donde haga falta, como lo haría una planta de mecanizado de automoción. La base ya es
`A_T = 99,6 %` y averías `70/30`; el `98 %` solo es el caso exigente. Los años largos
guardados son de ese caso exigente, así que todavía no dicen si la planta normal necesita
algún cambio.

Los puntos salen de dos revisiones de la operación, una de Gemini Neon y otra de Claude
(2026-12-24), contrastadas con el código y los registros. Cada uno dice qué se quiere y qué
lo motiva; cómo resolverlo se decide al abordarlo, con fuentes del sector. Las 79 máquinas
no se cuestionan ni se abre en fin de semana o el 31 de diciembre. Los resultados se
consultan en las claves citadas.

## Orden de trabajo

1. Aclarar los supuestos que pueden contar pérdidas de más (puntos 1, 2, 5 y 6).
2. Con visto bueno, repetir con la base los años del plazo con y sin bajas y la campaña de 59
   semillas. Dicen cuánto margen hay y cuáles son ahora las peores semillas.
3. Con ese margen, decidir si hacen falta los demás puntos: personal (3 y 4), y después
   suministro y cierres (7 y 8).

Cada cambio se prueba solo, con las tres semillas de menos margen y tres corrientes. Si no
mejora el proceso, se deja como está. Los ensayos que dependen de la campaña se repiten una
vez, al final.

## Qué se quiere

### 1. Una disponibilidad sin pérdidas contadas dos veces

Que cada parada se cuente una sola vez, en la disponibilidad o en el motor.

- Falta aclarar qué incluye la disponibilidad técnica de `VDI 3423`. El motor suma aparte
  la espera al técnico, su desplazamiento, el preventivo y la primera pieza. Si la norma separa
  las paradas técnicas de las organizativas, sumar la espera es correcto; el desplazamiento y
  la primera pieza quedan en duda.

### 2. Preventivo que no quite producción

Que lo que exige parar la máquina se haga con la planta cerrada o aprovechando una parada
que ya existe, y que en turno quede lo que se puede hacer en marcha.

- Hoy todas las horas de turno paran máquina, en bloques de hora y media, también en los
  cuellos (`_paradas_preventivo` en `planta.py`). En el caso exigente, sin esas paradas las
  tres peores semillas cumplen (`fase2-huecos.json#/casos`, `sin_preventivo_*`).
- Hay 48 h cerradas cada fin de semana y ya se paga un preventivo fuera de turno.
- Hay que separar por familia qué tareas exigen parar, con las listas de los fabricantes.
- `cov4` con el preventivo trasladado no se ha probado: `MANTENIMIENTOS` solo lo traslada con
  un técnico menos.
- El traslado tiene un coste de contrata que debe compararse con el beneficio.

### 3. Una baja no deja una zona parada

Que al empezar el turno se cubra la falta con quien ya está en la planta.

- Una sola baja sin cubrir en cualquier zona de cigüeñal baja de la admisión. En `OP-90/100` y
  `OP-30–50`, con dos personas y una, casi para la línea (`personal-ciguenal.json#/caudales/bajas`,
  medido al `98 %`).
- Hay siete relevistas de cigüeñal por turno para 16 puestos, algunos con más de una hora libre
  por bloque (`relevistas-pausa.json#/zonas_separadas/grupos`), y el modelo solo los usa en pausas.
  Una alternativa es que uno ocupe el puesto y las pausas se escalonen entre los presentes.
- `OP-10/120/130/140`, la zona más numerosa, nunca cede a nadie.
- Las bajas se sortean cada día y se cubren igual desde el primero. En las largas, la
  empresa sustituye a los pocos días.
- Lo mismo vale para mantenimiento, donde una baja alarga la espera al técnico.
- Los diez mandos por turno no cubren puestos. Antes de contar con ellos hace falta una fuente.

### 4. Zonas de cigüeñal equilibradas

Que las personas estén donde la línea las espera. Con la base al `99,6 %`, cigüeñal sigue
siendo la familia con menos margen (`prueba-conjunta.json#/casos/*/margen_por_familia_h`).

- `OP-90/100` y `OP-30–50` acumulan mucha espera de personal y `OP-20/60/110`, casi ninguna
  (`#/casos/*/espera_personal_ciguenal_h`). Añadir una persona a `OP-90/100` no lo arregla, así
  que hay que entender por qué antes de mover a nadie.
- Las peticiones se atienden por orden de llegada, sin preferencia por el cuello ni por la
  máquina más cercana.
- Entre `OP-20`, sin otra máquina produciendo, y `OP-30–50`, con una persona, caben 16 piezas.
- `OP-60/110` hace un cambio completo cada 48 piezas. Un amarre de cambio rápido lo acortaría.

### 5. Arranques y primera pieza

Que la planta abra ya caliente y que la primera pieza se compruebe cuando hace falta.

- Las 55 aperturas del año gastan 20 min de turno en calentar los husillos. Pueden calentarse
  solos antes de entrar el personal, como ya se supone para hornos y baños.
- La primera pieza ocupa máquina y operario lo que dura el ensayo de la CMM, tras cada
  apertura y cada avería mecánica. Es un supuesto; hay que ver qué averías la exigen y cuánto
  dura un control en el puesto.
- `TAP-01` va sin holgura al `98 %`, y estas pérdidas y el preventivo le tocan de lleno.

### 6. Retrabajo e interrupciones con base

Que la tasa y las esperas tengan respaldo o se traten como sensibilidad.

- El `2 %` en cada puerta es un supuesto sin fuente y pesa en el margen
  (`fase2-huecos.json#/casos`, `retrabajo_*`).
- La cuarentena de 30 min se aplica igual a una rebaba que se repasa en el puesto que a una
  pieza dudosa.
- Todo corte de inducción, revenido o lavado repite el ciclo entero. Tras un fallo breve sin
  perder temperatura quizá no haga falta, según lo que pida CQI-9.

### 7. Suministro de preformas con autonomía conocida

Que se sepa cuánto aguanta la planta sin camiones y que baste para un corte normal.

- Tras una cola larga, la reserva liberada baja mucho. En el peor caso la línea se queda sin
  preforma con un corte corto, y en una semilla la tapa se agota sin ningún corte
  (`reposicion-colas-criticas.json#/plan` y `#/recuperacion_dos_puertas`).
- Hay que revisar las 4 h de liberación en recepción (certificado del proveedor recibido
  antes que el camión) y el aviso de 8 h, y repetirlo con la base.
- `cabe_alm_ent` solo mira la culata. La comprobación completa es `ocupados_max_conjunto`, y
  el nombre lleva a error.

### 8. Cierres y servicios

- **Agosto.** La admisión para dos turnos antes, pero al `98 %` la línea puede tardar más en
  vaciarse y se acaba dentro del cierre. Esas horas ya cuentan en el plazo, una sola vez.
- **Parada semanal.** El año simulado ya incluye el calentamiento, así que
  `precalentamiento_admisible_min` no debe leerse como otra pérdida.
- **Servicios.** Las bajas de calidad, manutención, utillaje y coordinación no frenan la
  línea en el año simulado. Falta decidir si se acoplan o se declaran como límite.
- **Emergencias.** Se ensayaron sobre semillas que ya incumplían, así que no dicen si la
  planta las absorbe. Deben repetirse con la base, sobre el reparto `4+2`.

## Pendiente de repetir

La lista está en
[registros pendientes de repetir](../docs/criterio-modelado-evaluacion.md#registros-pendientes-de-repetir).
Las semillas de `ensayar_fase2_huecos.py` y la crítica de `comprobar_entregas_cliente.py` son las
peores del caso exigente: tras repetir la campaña hay que tomar las suyas.

Al cerrar cada punto, su decisión pasa al documento que corresponda y se quita de aquí.
