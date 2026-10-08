# Entradas de emplazamiento

[Entradas AHP](entradas-ahp.xlsx) es la interfaz editable de la
[capacidad de cálculo](../../specs/SPEC-001-evaluacion-emplazamientos-ahp.md).
La lógica está en [el programa](../../src/emplazamiento_ahp.py); los supuestos,
fuentes y límites permanecen en el [dossier académico](../../TFG_Memoria/docs/emplazamiento-planta-motorizacion.md#apoyo-a-la-etapa-de-selección-ahp).
La [matriz de criterios](../../TFG_Memoria/docs/emplazamiento-ahp-criterios.md)
define los indicadores y las anclas candidatas.

## Estado de las entradas

El usuario ha escogido Castilla y León, Aragón y Galicia y mantiene la estructura
de seis familias/diez indicadores, con datos por completar antes de fijar
escalas. Los seis parques son candidatos investigados: no se acredita todavía
el mínimo de alternativas comparables. `Hechos` conserva observaciones
publicadas con ámbito y vigencia; no las transforma en coste total ni en
admisibilidad. Los valores vacíos de `Datos`, `Costes` y `Admisibilidad`
siguen pendientes. `Juicios` no contiene preferencias del usuario.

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
