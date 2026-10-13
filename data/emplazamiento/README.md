# Entradas de emplazamiento

[Entradas AHP](entradas-ahp.xlsx) es la interfaz editable de la
[capacidad de cálculo](../../specs/SPEC-001-evaluacion-emplazamientos-ahp.md).
La lógica está en [el programa](../../src/emplazamiento_ahp.py); los supuestos,
fuentes y límites permanecen en el [dossier académico](../../TFG_Memoria/docs/emplazamiento-planta-motorizacion.md#apoyo-a-la-etapa-de-selección-ahp).
La [matriz de criterios](../../TFG_Memoria/docs/emplazamiento-ahp-criterios.md)
define los indicadores y las anclas candidatas.

## Estado de las entradas

La ejecución del 2026-10-13 incorpora la revisión del caso: 300.000 culatas y
300.000 cigüeñales/año, excluidos montaje y ensayo del motor. El usuario
confirma tres turnos nominales de ocho horas, tres semanas de cierre en agosto
como base y el mes completo como sensibilidad. Días efectivos y pérdidas
permanecen pendientes; no se reutilizan las 3.500 horas ni las áreas históricas.
El mínimo legal de vacaciones se registra como 30 días naturales por persona,
con duración convencional y cobertura aún por concretar. No se convierte en
30 días de cierre. Los factores de OEE y sus valores de diseño siguen vacíos;
el usuario pide prácticas equilibradas y sostenidas, sin adoptar el 75 %.
Las fuentes y el tratamiento del calendario/pérdidas están en el
[registro del caso](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#calendario-recibido-y-vacaciones).

`Parques` conserva el nombre de hoja para compatibilidad, pero ahora identifica
seis espacios físicos preliminares. `espacio_id`, `referencia_fisica`,
`tipo_activo`, `modalidad` y `parque_id` separan identidad, activo, contrato y
contexto territorial. Una nave con compra y alquiler puede tener dos filas de
variante con IDs diferentes y el mismo `espacio_id`; cuenta una sola vez para
la cobertura. Repetir una modalidad del mismo espacio o su referencia bajo
otro ID físico produce un error. Las identidades anunciadas con dirección
incompleta conservan esa laguna y no se declaran disponibles.

`Necesidades` contiene rangos explícitos por escenario/requisito/magnitud;
`Capacidades`, valores atribuibles al espacio y escenario con unidades iguales.
La suficiencia numérica compara con ambos extremos: inferior al mínimo supone
incumplimiento, entre extremos mantiene inconclusión, igual o superior al
máximo supera solo la comprobación numérica. Las restantes condiciones
documentales permanecen necesarias. En A-02 se exige además
`encaje_geometrico=comprobado` y `fuente_geometria`, junto con evidencia del
requisito. Datos ausentes y rangos no respaldados no permiten cumplimiento.
El inventario global del caso mantiene ND; las áreas brutas publicadas no
acreditan superficie útil de producción.

El formato 2 usa `unidad_volumen=motores_equivalentes_anuales`, con una pieza
de cada familia por equivalente; el programa informa ambos flujos sin deducir
horas o cadencias. Hay siete escenarios con entradas propias, incluidos los
volúmenes 240.000/300.000/360.000 y el cierre de agosto completo. Se preservan
`Criterios`, `Escalas` y los 19 juicios vacíos. Las escalas siguen candidatas,
especialmente la económica. Las instantáneas históricas de formato 1 continúan
legibles y reproducibles.

La preparación histórica del 2026-10-08 conserva los seis parques
investigados como antecedentes. `Hechos` mantiene aquellas observaciones y
las de los espacios actuales con ámbito y vigencia; no las transforma en
coste total ni en admisibilidad. `Costes` incorpora el precio parcial de compra
del suelo publicado en 2026 para Magaz, Ircio y PLISAN, sin IVA y con anual cero
por tratarse de adquisición; fiscalidad y los demás conceptos siguen ND. Las
rentas sin fecha editorial y el precio de Valladares de 2024 permanecen en
`Hechos`, sin presentarlos como importes convertidos. Los valores vacíos de
`Datos`, `Costes` y `Admisibilidad` siguen pendientes. `Juicios` no contiene
preferencias del usuario.

`Parametros` conserva `revision_entradas=pendientes` y
`cobertura_territorial=inconclusa`. Solo se cambiarán estos estados cuando
su evidencia o la decisión prevista los resuelva. No se utilizan para suplir
los controles de datos, consistencia o admisibilidad.

## Reproducción

Desde la raíz, con una carpeta de salida nueva:

```bash
bash scripts/uv.sh sync --locked
bash scripts/uv.sh run --locked python src/emplazamiento_ahp.py \
  data/emplazamiento/entradas-ahp.xlsx \
  --salida results/emplazamiento/nueva-ejecucion
```

La salida conserva `entradas.json`, `resultados.json`, `resultados.csv` y
`sensibilidad.csv`. Incluye huellas del libro, programa y lock, revisión Git y
condición del árbol de trabajo. Una carpeta existente no se sobrescribe.
Los identificadores y las filas se conservan en la instantánea, incluidas las
observaciones de `Hechos`. La selección puede quedar inconclusa y sus motivos
se muestran explícitamente. Los resultados numéricos artificiales solo están
en las pruebas separadas, nunca en este libro territorial.

## Contrato del libro

Las hojas tabulares utilizan una cabecera única en la primera fila. Se admiten
filas adicionales, pero no claves duplicadas ni fórmulas en las entradas de
cálculo: los valores deben ser explícitos. El libro no calcula la clasificación;
las ediciones requieren volver a ejecutar el programa. Se conservan unidades,
fuente, consulta y condición de cada dato. La hoja `Guia` explica el uso.

En `Costes`, todos los conceptos requeridos deben tener importes iniciales y
anuales respaldados, incluidos ceros justificados cuando no corresponda un
desembolso. Los importes se convierten previamente a euros constantes de 2026,
identificando la fuente y conversión en sus notas. Una fila opcional `ayudas`
se descuenta en BASE solo si se identifica como concedida (`concedida=si`);
las ayudas candidatas se reservan a un escenario distinto y respaldado.

Los escenarios de volumen, superficie y red necesitan sus propias filas de
datos y admisibilidad; no heredan silenciosamente los de BASE. La herramienta
calcula los horizontes de 5/10/15 años con cada desglose disponible. El
diagnóstico de una sensibilidad sin datos indica inconclusión, no estabilidad.

Los pesos utilizan la serie RI de Saaty (2008), tabla 5, identificada en cada
salida. Los empates numéricos admiten una tolerancia de `1e-8` puntos sobre la
escala 0–100; no expresa una diferencia práctica o estadística de los parques.

## Verificación del cálculo

```bash
bash scripts/uv.sh run --locked pytest -q
bash scripts/uv.sh run --locked ruff check src tests
```

Las comprobaciones incluyen pesos conocidos, inconsistencia cíclica,
reciprocidad, composición jerárquica, interpolación, datos desconocidos,
empates, independencia respecto a alternativas y sensibilidad de pesos/costes.
