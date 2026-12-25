# Intenciones para distinguir los tipos de avería en la simulación

Hoy las 79 máquinas comparten la misma ley de averías. Quiero que el modelo distinga qué se rompe en
cada máquina y cómo se resuelve, porque de ahí salen tiempos de reparación muy distintos y la
simulación depende mucho de ellos.

Este archivo recoge lo investigado y lo que opinó el council (GPT-6.3 Astra, Gemini Neon y Claude)
para no repetirlo. Las propuestas están sin aprobar: se deciden al empezar.

## Base y límites

- Parto de `main` tras la `#61`. Dueños: [criterio de modelado](../docs/criterio-modelado-evaluacion.md)
  (reglas de operación, averías largas y reglas de reparación) y
  [plantilla](../docs/dimensionado-plantilla.md) (oficios y repuestos).
- Mantengo el `99,6 %` como disponibilidad base.
- No quiero inventar datos. Lo que no tenga fuente se declara como supuesto.
- La campaña anual completa se lanza solo con mi visto bueno, después de una prueba corta.
- No edito `TFG_Memoria/`. Los planos 2D van en otra rama y no se tocan aquí.

## Qué hace hoy el modelo

- Una sola ley por escenario (`ESCENARIOS_DISPONIBILIDAD`): tiempo entre averías exponencial en horas
  ocupadas y reparación lognormal. La base es `99,6 %`, `45 min` y `σ = 0,95`.
- El motor ya admite una ley por recurso (`leyes_por_recurso`), pero no varios tipos de avería en una
  misma máquina.
- El oficio se sortea `70/30` en todas, sin relación con la máquina ni con la duración.
- El técnico queda ocupado toda la reparación, también si se espera un repuesto o se enfría un horno.
- Los puestos manuales y de control (`RECURSOS_MANUALES`) no se averían nunca, aunque `CUL-04` y
  `OP-140` usan equipos de medida.
- `OP-20` y `TAP-03` tienen respaldo en `1 h`. El parcial de `TAP-03` se modela como una parada más
  corta seguida de capacidad completa, y no frena la culata.

## Qué dicen las fuentes

**Centros de mecanizado.** [Yang et al. (2013)](https://web.archive.org/web/2020id_/http://www.ein.org.pl/sites/default/files/2013-02-10.pdf)
siguieron 12 centros en dos líneas de automoción de FAW entre 2005 y 2010 (tabla 1 y §3.3). No aclaran
si el tiempo incluye la espera del repuesto.

| Parte | % de averías | Reparación, media (desviación), h |
|---|---:|---:|
| Hidráulica | 18 | 1,73 (2,54) |
| Almacén de herramientas | 12,9 | 1,66 (3,35) |
| Eléctrica | 12,6 | 0,93 (0,68) |
| Amarre | 10,55 | 1,27 (1,33) |
| Protecciones | 10,4 | 1,28 (1,29) |
| Husillo | 9,4 | 2,65 (5,17) |
| Refrigerante | resto (≈ 26) | 2,29 (7,68) |
| Husillos de bolas y guías | resto | 4,04 (13,44) |
| Viruta | resto | 0,98 (0,80) |
| CNC | resto | 1,37 (1,75) |
| Lubricación | resto | 0,92 (0,28) |
| Neumática | resto | 0,86 (0,14) |
| Mesa | resto | 0,80 (0,45) |
| Servo (la tabla repite la etiqueta `SS`) | resto | 1,41 (0,28) |

Cálculo propio con una lognormal por parte, repartiendo el resto según la tabla 9 del artículo (hay que
rehacerlo en un script): `28 %` de las averías dura menos de `30 min`, `54 %` entre `30 min` y `2 h`,
`16 %` entre `2` y `8 h` y `2,3 %` más de `8 h`. Ese `2,3 %` dura unas `17 h` de media y suma cerca de la
cuarta parte de las horas perdidas; el resto dura `1,2 h` de media. En la base actual, solo el `0,15 %`
pasa de `8 h`.

**Línea de cigüeñales.** [Wang et al. (2014)](https://koreascience.or.kr/article/JAKO201431057577259.pdf)
dan datos históricos por operación de una fábrica coreana (tabla 3). Suponen exponenciales, cuentan el
fallo por tiempo transcurrido y no por horas de uso, y tratan aparte el cambio de herramienta. No tiene
inducción ni revenido.

| Operación de esa línea | Entre averías, min | Reparación, min | Comparable aquí |
|---|---:|---:|---|
| Torneado trasero | 3.284,3 | 43,3 | `OP-20` |
| Fresado de apoyos y muñequillas | 2.896,8 | 61,1 | `OP-30–50` |
| Ranurado de apoyos | 2.903,4 | 54,4 | `OP-30–50` |
| Ranurado y fresado de muñequillas | 1.849,6 | 51,9 | `OP-30–50` |
| Taladro de aceite | 3.948,1 | 45,0 | `OP-60` |
| Lavado intermedio | 1.825,6 | 75,9 | lavadoras |
| Centrado y taladrado | 5.631,9 | 72,6 | `OP-110` |
| Torneado y rodillado de empuje | 2.161,7 | 56,7 | `OP-100` |
| Rectificado de apoyos | 1.850,9 | 50,6 | `OP-90` |
| Rectificado orbital de muñequillas | 1.852,2 | 49,3 | `OP-90` |
| Equilibrado | 2.619,6 | 42,5 | `OP-130` |
| Desbarbado | 2.167,1 | 51,3 | `OP-120` |
| Lavado final | 2.613,6 | 48,5 | `OP-120`, lavadoras |
| Medición final | 3.302,0 | 25,6 | `OP-140` |

La reparación dura casi lo mismo que en nuestra base, pero la máquina se avería entre dos y seis veces
más a menudo. La disponibilidad va del `96,0 %` (lavado intermedio) al `99 %`.

**Otras fuentes leídas.**

- [Mahajan et al. (2024)](https://doi.org/10.21203/rs.3.rs-4928099/v1): 14 máquinas de una línea de
  motores, reparación lognormal en todas. Ya está en el criterio.
- [Todmal et al. (2022)](https://ieomsociety.org/proceedings/2022india/484.pdf): tres centros críticos de
  una línea de bloques, con medias de `3,35` a `4,32 h`.
- [Chen et al. (2015)](https://www.atlantis-press.com/article/25845712.pdf): diez tornos CNC. Hidráulica
  `22,8 %` y eléctrica `21,49 %`; el husillo casi no falla. Sin tiempos.
- [Fan et al. (2015)](https://www.atlantis-press.com/article/18499.pdf): rectificadoras CNC, 115 fallos.
  Ejes `26,95 %`, cabezal `20,87 %`, hidráulica `17,39 %` y eléctrica `6,09 %`. Sin tiempos.
- [Tabla de fallos de AGV](https://arxiv.org/pdf/2612.16578) (tabla II, tomada de otro estudio): de `30` a
  `60 min` según la parte.
- Husillo: [DMG MORI](https://uk.dmgmori.com/service-and-training/customer-service/spindle-service) lo
  cambia en `24 h` desde el diagnóstico.

**Sin datos de campo:** inducción, horno de revenido, CMM y el reparto por partes en lavadoras y
equilibradoras. Dos búsquedas no los encontraron.

## Qué quiero conseguir

### 1. Dos tipos de avería por máquina

Una **rutinaria**, que repara el técnico de turno, y una **mayor**, que exige cambiar un conjunto o llamar
al fabricante. El council descartó cuatro tipos porque dos tercios de los valores serían inventados. Los
rearmes de minutos del operario no se modelan como avería.

| Máquinas | Rutinaria | Mayor |
|---|---|---|
| Centros de culata y tapa | Yang | Yang |
| Tornos, torno-fresado, taladrado, rectificadoras, lavadoras y equilibradoras | Wang, por operación | Supuesto: husillo, cabezal, bomba o medida |
| Inducción | Supuesto | Supuesto: generador |
| Hornos | Supuesto | Supuesto: ventilador o resistencias, con enfriado y recalentado |

### 2. Técnico y oficio

- El técnico queda libre mientras se espera el repuesto o se enfría la máquina, y vuelve para montar.
- El oficio depende de la máquina y del tipo de avería.

### 3. Escenarios

- **Base** `99,6 %` con los dos tipos de avería.
- **Línea real:** frecuencia y duración de Wang en el cigüeñal, y un criterio declarado para lo que no cubre.
  Es la prueba que decide, porque ningún ensayo hecho llega a esa frecuencia.
- **Límite extremo:** el `98 %` con `4 h` ya calculado.

### 4. Decisiones de planta

Qué repuestos se guardan, qué plazos se exigen al fabricante y si el reparto de oficios de `cov4` sigue
siendo el adecuado. Candidatos: un husillo para los centros de `CUL-01` y los conjuntos críticos de
`TAP-03`, `OP-70`, `OP-80` y `OP-130`.

## Cuidados de método

- **La frecuencia no depende del repuesto.** Se fija una vez con la base. Al comparar repuestos o contratos
  solo cambia la duración; si se recalculara para mantener el `99,6 %`, reparar antes causaría más averías.
- **Horas de calendario y de uso.** Yang y Wang no cuentan horas ocupadas, y el motor sí. Hay que
  convertirlas o declarar el sesgo.
- **Sin contar dos veces** el viaje, la primera pieza, el preventivo, los cambios de herramienta ni las
  paradas fijadas de los ensayos de avería larga.
- **Fin de semana.** El reloj del motor salta los cierres, así que una espera de repuesto que cae en fin de
  semana sale más larga que en la planta.
- No modelar partes sin datos, desgaste, ni un almacén de repuestos con azar.

## Por decidir al empezar

1. Si se aceptan los dos tipos de avería y la tabla anterior.
2. Si la disponibilidad base es la misma en todas las máquinas. Neon dejaría el `99,6 %` solo para centros
   nuevos; Astra y Claude lo mantienen como base y ponen la línea real al lado.
3. Si `CUL-04` y `OP-140` deben averiarse.
4. Si los AGV necesitan averías sorteadas o basta con el ensayo de `24 h` de baja de un vehículo
   (`cribado-agv-anual.json`).

## Orden de trabajo

1. Acordar las decisiones anteriores y pasar los datos a un script, sin copiar cifras en `docs/`.
2. Ampliar el motor con sus pruebas. Con un solo tipo de avería, los resultados no deben cambiar.
3. Prueba corta: 59 años con la base nueva y 59 con la línea real.
4. Con mi visto bueno, campaña completa y actualización de los documentos dueños.
5. Retirar este archivo.
