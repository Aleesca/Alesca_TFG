# Rediseño del reparto de trabajo y del margen de plazo en U-45

Pasar de un diseño que cumple por `8,5 h` a otro con margen suficiente para que un
cambio pequeño no obligue a repetir el año completo. Se conservan las `79`
máquinas, los `79` puestos directos, `cov4`, los buffers finitos, la distribución y
el calendario. No se edita `TFG_Memoria/`.

## Diseño de partida

Es la propuesta elegida tras comparar cuatro repartos. Sus cifras son
exploratorias, no están en el almacén y la intención 1 debe reproducirlas.

| | Actual | Propuesto |
| --- | --- | --- |
| Cadencia de admisión | `54,1 pz/h` | `54,5 pz/h` |
| `CUL` / `TAP` / `CIG` / `REC-AL` / `CUL-03` | `39/13/17/8/2` | `41/13/15/8/2` |
| Organización de `CIG` | Grupo único | Cinco zonas |
| Relevo de pausas de `CUL-03` | Recomendado | Obligatorio, desde `CUL` |
| Margen mínimo anual | `8,5 h` (6 trayectorias) | `51,5 h` (4 trayectorias) |

Zonas de `CIG`: `OP-20` (`2`), `OP-10/120/130/140` (`7`), `OP-30-50/100` (`2`),
`OP-60/110` (`2`) y `OP-70/80/90` (`2`). La segunda persona de `OP-20` cubre las
ausencias de las demás; sin esa cobertura, la línea baja a `40–52 pz/h`.

Descartados: `55 pz/h`, porque tapa no llega a esa capacidad en todas las semillas;
mover gente de `CIG` sin zonas, porque el desplazamiento retiene las máquinas; y
recortar a `77` puestos, porque más zonas quedan sin tolerar una ausencia.

## Regla de simulación

**No se lanza un año completo por cada cambio.** Se usa el nivel más barato que
pueda refutarlo y solo se sube si lo supera:

| Nivel | Cuándo | Qué se ejecuta | Duración medida |
| --- | --- | --- | --- |
| 0. Depuración | Siempre, antes de simular | Pruebas rápidas y un caso mínimo que recorra el script entero, incluida la escritura del resultado | Segundos |
| 1. Capacidad | Cambios de personal, zonas, cadencia o buffers | Ensayo saturado: `36.000` piezas por familia a `62 pz/h`, tres semillas comunes | `1–2 min` por caso; `38` casos en `4,5 min` |
| 2. Año completo | Una vez, con el diseño congelado, o si cambian calendario, cupos o plazo | Seis trayectorias en paralelo | Unos `9 min` por trayectoria |

- Los cambios se agrupan y se comparan juntos en el nivel 1, no de uno en uno.
- Cuadrante, costes, `SUP-08` y documentos no requieren simular si no cambian sus
  entradas.
- Si el nivel 2 falla, se busca la causa en el nivel 1 antes de repetirlo.
- El tiempo de cálculo está repartido en el motor, sin un punto único que
  optimizar. No se reescribe el motor para ganar velocidad.

## Criterios fijados de antemano

1. **Capacidad (nivel 1):** en cada familia, media `>=` cadencia `+ 1 %` y ninguna
   semilla por debajo de la cadencia.
2. **Plazo (nivel 2):** `6/6` trayectorias con margen `>= 48 h` (seis turnos).
3. **Almacén (nivel 2):** espera en `ALM-ENT` `<= 348` piezas (`29` huecos).

Si no se cumplen, se cambia el diseño, no el criterio.

## Intenciones

1. **Añadir el ensayo de capacidad.** Un solo script que reutilice el motor y sus
   entradas, acepte reparto y zonas y guarde el resultado en el almacén.
   Reproducir el diseño actual y el propuesto, y documentar la regla de simulación
   en [criterio de modelado](../docs/criterio-modelado-evaluacion.md).
2. **Incorporar reparto, zonas y relevo a la configuración.** Definirlos una sola
   vez para el simulador y el cuadrante. Comprobar en el nivel 1 si el motor
   libera a la persona entre fases manuales seguidas del mismo puesto y cuánto
   influye; corregirlo solo si cambia una conclusión.
3. **Recalcular las ausencias.** Obtener en el nivel 1 cuántas tolera cada grupo o
   zona, con y sin cobertura, y sustituir `UMBRAL_DEFICIT_DIRECTO_SIN_SUST` y el
   límite conjunto de aluminio en
   [`programacion_turnos_u45.py`](../scripts/plantilla/programacion_turnos_u45.py).
   Rehacer el cuadrante nominativo y el riesgo por absentismo, hoy subestimado en
   [dimensionado de plantilla](../docs/dimensionado-plantilla.md).
4. **Validar el año completo una vez.** Congelar el diseño y lanzar las seis
   trayectorias. Añadir dos con bajas por turno sacadas del cuadrante, incluido
   mantenimiento.
5. **Reconciliar y cerrar.** Actualizar costes laborales, cifras de `SUP-08` y
   documentos dueños, justificar por qué la cota estática de `CUL-04`
   (`54,40 pz/h` con `f = 0,85`) no limita la cadencia, y retirar este archivo de intenciones.

## Decisión posterior

Con el diseño validado, decidir si se calcula una probabilidad de plazo. Seis
trayectorias con tres semillas solo permiten decir que cumple en los casos
ensayados. Si todas cumplen, `29` semillas acreditan un `90 %` y `59` un `95 %`, con
confianza del `95 %`. El gasto solo tiene sentido con el diseño ya congelado.
