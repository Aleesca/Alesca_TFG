# Intenciones para revisar los amarres de culata y lo que cambiaron en la planta

Quiero cerrar lo que quedó supuesto o sin calcular en la nueva sujeción de la culata, y decidir qué hago
con tres resultados de la simulación que empeoraron con la ruta nueva. **Nada de esto está empezado ni
aprobado.** Las cifras de partida son las del registro al escribir esto; hay que volver a leerlas al
empezar.

## Base y límites

- Parto de `main`, con los modelos 3D y los amarres nuevos ya integrados. Dueños: [rutas](../docs/rutas-fabricacion.md#culata),
  [amarres de estudio](../docs/diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio),
  [modelos de Fusion](../data/maquinaria-3d/lagun-l2000/README.md#amarres),
  [criterio de modelado](../docs/criterio-modelado-evaluacion.md) y
  [plantilla](../docs/dimensionado-plantilla.md).
- Solo comprobaciones digitales. Los modelos se cambian en Fusion, en `.f3d` y con nombres realistas.
- Lo que no tenga fuente se declara como supuesto.
- Las simulaciones largas se lanzan solo con mi visto bueno, después de una prueba corta.
- No edito `TFG_Memoria/`.

## Qué quiero revisar del amarre

### 1. Los 90 s del cambio de bridas

Son una hipótesis: la única referencia es que un fabricante da «un minuto o más» para seis bridas.

- Desglosar el cambio paso a paso: acercar el marco, cuatro tornillos, toma hidráulica, cerrar, soltar y
  abatir siete elementos, y girar.
- Comprobar si el montaje inverso al terminar la pieza cabe de verdad en la descarga ya prevista. Hoy se
  supone que sí.
- Buscar a partir de qué tiempo `CUL-A` se queda sin margen con sus 19 centros.

**Se cierra** con un tiempo justificado por pasos y el límite que admite la planta.

### 2. El brazo para el marco de unos 20 kg

El marco se pone y se quita en cada pieza, y el brazo no está presupuestado ni dibujado.

- Decidir el medio: brazo, polipasto o un marco más ligero. Incluir qué límite de manipulación manual
  aplica, con su fuente.
- Ver cuántos hacen falta, si caben junto a los 19 centros de `CUL-A` y cuánto cuestan.

**Se cierra** con el medio elegido y su sitio, y con su coste en la inversión.

### 3. El paso de menos de 3 mm del plato Ø63

- Fijar qué holgura mínima acepto y por qué, contando la tolerancia de la preforma, la del útil y la
  posición de la herramienta.
- Si no llega, probar en Fusion topes y palancas más finos o más altos, u otro plato.
- Comprobar también la entrada, la retirada y el giro del puente. Hasta ahora solo están las pasadas rectas.

**Se cierra** con una holgura aceptada o con un cambio de diseño comprobado a +90° y −90°.

### 4. La fuerza vertical al planear los cierres

El cálculo usa 300 N, la hipótesis común del estudio (`estudio-fabricacion.json#/culata_util/corte_normal_N`).
Con 400 N el contacto peor se queda en 83 N y con 500 N el tercer apoyo se despega.

- Obtener esa fuerza para la CoroMill 245 con las condiciones del desbaste. Comprobar en especial el efecto
  de su ángulo de posición, porque puede cargar más el eje de lo supuesto.
- Si pasa de 400 N, corregir el apriete, los apoyos o el avance, y repetir el cálculo y el tiempo.

**Se cierra** con la fuerza respaldada por una fuente y los seis contactos cerrados con factor 2.

### 5. Las piezas del útil sin calcular

- Bisagras y bulones de los elementos abatibles, tornillos del marco, placas de extremo y bases.
- Cilindros y palancas: elegir una referencia comercial que dé los 2.500 y 3.000 N y quepa en el modelo.
- Paso de las mangueras durante el giro.

**Se cierra** con cada elemento comprobado con su carga o declarado pendiente de oferta.

### 6. La rigidez y la vibración

La [rigidez](../scripts/fabricacion/amarres/calcular_rigidez_amarres.py) sigue calculada con los apoyos y
aprietes ideales.

- Repetirla con las posiciones reales, sumando la flexión del marco, del ala y de los resaltes, y compararla
  con las cuotas de planitud.
- Estimar la primera frecuencia propia del marco y de los montantes, y compararla con el paso de los filos.

**Se cierra** diciendo si se cumplen las cuotas. La estimación de vibración no sustituye a una prueba de corte.

### 7. El puente giratorio

La sujeción necesita el puente, pero la inversión base solo incluye el divisor y el contrapunto. El puente
está como sensibilidad aparte (`costes-maquinaria-cnc-v300000.json#/complementos_4_2a/sensibilidad_puente_no_incluido`).

- Decidir si entra en la inversión base.
- Comprobar que el divisor mueve el puente, el marco y la culata, con su masa e inercia.

**Se cierra** con la misma solución en ruta, modelo y costes.

## Qué quiero revisar de la planta

### 8. Las bajas en `OP-20/60/110`

Los turnos con riesgo directo subieron del 6,7 al 11,8 %. Casi todo está en cigüeñal: con una persona
menos, la peor semilla da 54,39 piezas/h y el mínimo es 54,5
(`personal-ciguenal.json#/caudales/bajas`). La ruta del cigüeñal no ha cambiado.

- Repetir ese caso y el de dos y tres bajas en culata con más semillas, para saber si la diferencia es real.
- Decidir si el criterio debe ser la peor semilla o la media con su intervalo.

**Se cierra** con el criterio elegido y el cuadrante recalculado si cambia.

### 9. Las máquinas al 98 % de disponibilidad

Con el preventivo fuera de turno falla un año de 59, por 3 h, y otro no cubre la reserva semanal
(`averias-por-tipo.json#/escenarios/A980_medidas_preventivo`, semillas `20263052` y `20263014`).

- Ver qué ocurre en esos dos años y si basta con turnos de recuperación en sábado.
- Decidir la segunda medida después de sacar el preventivo del turno.

**Se cierra** con el plan escalonado escrito en el criterio de modelado.

### 10. La avería larga de `OP-20` a final de año

La pérdida que admite sin tocar la reserva semanal bajó de 24 a 20 h
(`respuesta-averias.json#/respuesta/con_paradas_semanales/OP20`). Si a las 8 h falla la reserva y una `OP-100`
tarda 4 h más, la suma llega justo al límite de 12 h, sin holgura.

- Comprobar ese caso completo, también en los peores días antes de agosto.
- Decidir si hay que preparar antes la `OP-100`.

**Se cierra** con plazos que dejen margen.

## Cuidados de método

- **Orden de los cálculos.** Si cambia la ruta: ausencias y personal de cigüeñal → cuadrante y relevistas →
  parada semanal → campañas anuales → prueba conjunta → traslado de vacíos → intralogística → costes. En otro
  orden, los registros mezclan rutas sin avisar.
- **Semillas.** Un cambio pequeño de ruta mueve el margen de un año suelto unas 8 h. No atribuir a la ruta
  diferencias de ese tamaño.
- Los puntos 1, 4 y 5 pueden cambiar el tiempo de `CUL-01`. Conviene cerrarlos juntos y repetir las
  simulaciones una sola vez.

## Por decidir al empezar

1. Qué holgura mínima acepto junto al plato.
2. Si el puente y el brazo entran en la inversión base.
3. Si el criterio de bajas sigue siendo la peor semilla.
4. Hasta qué disponibilidad quiero asegurar el plazo todos los años.

## Orden de trabajo

1. Fuerza de corte, holgura y piezas del útil (4, 3 y 5).
2. Rigidez y puente (6 y 7).
3. Tiempo del cambio y brazo (1 y 2).
4. Bajas con más semillas (8).
5. Con mi visto bueno, repetir las simulaciones si cambia el tiempo de `CUL-01`, y cerrar 9 y 10.
6. Pasar las decisiones a los documentos dueños y retirar este archivo.
