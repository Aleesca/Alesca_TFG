# Intenciones para revisar los tiempos a pie en la simulación de eventos

Quiero saber qué cambia en la planta si cada operario tarda en ir de una máquina a otra lo que de verdad hay entre
ellas, y corregir el motor si el estudio lo confirma. Rama `fix/simulacion-tiempos-a-pie`, con su propia PR.

**Primero se estudia y se me enseña el resultado. Ningún cambio del motor se da por bueno hasta que yo decida.**

## Qué falla

- **Dentro de un recurso, todos los viajes cuestan igual.**
  [`cobertura_turno.py`](../scripts/plantilla/cobertura_turno.py) define la distancia entre máquinas vecinas: 8 m en
  los centros de culata y entre 4,5 y 7 m en el resto. El motor cobra esa distancia entre dos máquinas cualesquiera
  del recurso. `CUL-01-A` ocupa varios bloques y entre algunas de sus máquinas hay más de 100 m.
- **Entre recursos se mide de centro a centro.** `recorridos_enteros`, en [`planta.py`](../src/simulador/planta.py),
  no mira qué máquinas son ni por qué pasillo se va.
- **El motor no sabe dónde está cada máquina.** Recibe una tabla de tiempos por pareja de recursos
  (`tiempos_a_pie_s`). El sitio de cada unidad solo se asigna después, en
  [`exportar_turno.py`](../scripts/simulacion/exportar_turno.py), para dibujarla.
- **Por eso el reparto no ve la distancia.** En [`personal.cpp`](../src/simulador/nucleo/personal.cpp), si hay varias
  personas libres va la que antes llega, pero dentro de un recurso todas empatan. Si no hay nadie libre, quien acaba
  coge la petición más antigua, esté donde esté.

La plantilla ya decidió cobrar la [distancia entera](../docs/dimensionado-plantilla.md#recorridos-y-salida-al-aseo)
entre recursos, sin reducirla a la mitad. Falta aplicar el mismo criterio dentro de cada recurso.

## Fase 1 · Estudio

Se hace con corridas cortas en memoria, sin guardar nada en el almacén ni lanzar años completos. Para comparar hará
falta que el motor acepte tiempos por puesto. Ese cambio de prueba se queda sin commit hasta que yo decida.

1. **Medir las distancias reales.** Un punto por puesto, según el plano elegido, y la ruta por los pasillos a los
   mismos 1,2 m/s. Se compara con lo que cobra hoy el motor, recurso a recurso. Se comprueba si el
   [grafo de pasillos](../scripts/distribucion_planta/_encaje_iu_grafo.py), pensado para vehículos, sirve para
   personas y qué se hace dentro de un bloque, donde no llega.
2. **Ver qué máquina recibe cada pieza.** El orden en que el motor llena las máquinas libres decide cuánto se anda.
   Hay que saber si ese orden representa algo de la planta o es solo el número de la unidad.
3. **Comparar la planta de hoy con la de distancias reales,** con las mismas semillas, el mismo personal y las mismas
   reglas. Interesa:
   - tiempo andando y ocupación de cada grupo
   - espera de las máquinas por falta de persona
   - ritmo de cada línea frente a la admisión
   - qué zona se queda más justa, también con una baja
4. **Separar las causas.** Primero solo la distancia dentro del recurso, luego solo entre recursos y al final las dos.

Es posible que el resultado sea peor, porque los viajes largos pasan a costar lo que cuestan. También puede
compensarse en parte, porque con varias personas libres irá la más cercana. No se da nada por supuesto.

**La fase acaba** con una explicación corta de qué cambia, cuánto y en qué zonas, y con una recomendación. Ahí decido.

## Fase 2 · Lo que tendré que decidir

- **Si la planta aguanta,** se corrige el motor y se mantienen el personal y las reglas.
- **Si alguna zona no aguanta,** la primera opción es la de una planta real: repartir a la gente por máquinas
  contiguas. Hoy las 41 personas del grupo de culata atienden en común el mecanizado, el rebabado y el control. La
  plantilla ya recoge que en las plantas de mecanizado cada persona tiene sus máquinas y la célula se dispone para andar poco. Antes de proponer
  un reparto se buscan fuentes del sector.
- Añadir personal o mover máquinas queda como último recurso.

## Fase 3 · Corrección, si la apruebo

1. El sitio de cada unidad pasa a ser una entrada única, que usan el motor y `exportar_turno.py`.
2. La tabla de tiempos va por puesto y no por recurso. Los casos de prueba que hoy la dan por recurso siguen valiendo o
   se adaptan, sin mantener dos formas de calcularla.
3. Se retiran las distancias entre vecinas y el factor de subzona que ya no use nadie. `dimensionar_relevistas.py` y
   los ensayos que leen esas distancias se revisan uno a uno.
4. Pruebas de comportamiento: con dos personas libres va la cercana, un viaje largo dentro de un recurso retrasa la
   tarea lo que dura y una avería durante el viaje se trata como hasta ahora.
5. Se actualizan los documentos afectados con la decisión y su motivo, sin cifras de resultados.

**Lo que obliga a repetir.** [`comprobar_resultados.py`](../scripts/infra/comprobar_resultados.py) falla en la CI si un
resultado guardado no corresponde a la planta actual. Al cambiar los recorridos habrá que volver a guardar los
productores que usan el motor y repetir cuatro grupos de campañas anuales: fiabilidad del plazo, averías por tipo,
respuesta a averías y prueba conjunta. La PR no se puede cerrar sin eso. Se me avisa antes con la lista y lo que
tardan, y se lanzan solo con mi visto bueno, en los ocho núcleos de rendimiento.

**Está bien si** ningún viaje va a más de 1,2 m/s por su ruta, la producción y el personal se explican por las
distancias y no por un cambio de reglas, y la CI pasa.

## Límites

- Fuera: la velocidad de 1,2 m/s, la duración de las tareas, el plano, el parque de máquinas y el viaje medio de los
  mantenedores.
- No se modelan choques entre personas ni cruces con vehículos.
- `push`, PR y fusión necesitan mi visto bueno. No se toca `TFG_Memoria/`.
