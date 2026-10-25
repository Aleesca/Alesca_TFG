# Alesca TFG

Trabajo de Fin de Grado sobre el diseño de capacidad y distribución en planta
para el mecanizado y montaje de motores, con evaluación mediante simulación de
eventos discretos.

El entregable académico es la [memoria LaTeX](TFG_Memoria/README.md). Este
repositorio reúne sus datos, cálculos, resultados y documentación de apoyo.
El caso representa una planta hipotética para un motor genérico. El
[alcance confirmado](docs/frontera-de-trabajo.md) delimita el mecanizado y
control de culata y cigüeñal, excluye el bloque motor y distingue el alcance
general del estudio del alcance específico del emplazamiento.

## Estado del proyecto

La elección del emplazamiento está **reabierta**, sin ubicación definitiva.
El [balance](TFG_Memoria/sections/emplazamiento/balance_decision.tex)
compara cuatro candidaturas conceptuales: Magaz como agrupación y tres parcelas
individuales (PLATEA LI-1.7, PLAZA ALI-30 y Valcorba 2.6.B12). A Reigosa P-08
se retiró por decisión autoral para priorizar margen de ampliación; no se ha
declarado incompatible. La valoración vigente usa quince criterios con pesos
AHP y conserva condiciones pendientes bajo el alcance académico condicionado.
El estado figura en [seleccion.json](data/emplazamiento/seleccion.json); no
declara cerrada la admisibilidad de una implantación real. El auxiliar AHP de
diez indicadores no representa la selección vigente.

La exploración de siete candidaturas queda en el registro interno. Los cuatro
encajes comparados representan hipótesis de ocupación, accesos y ampliación,
sin convertirlas en una distribución definitiva ni en un criterio adicional.
Magaz se contrasta con cinco parcelas, M2-08 a M2-12, y una variante auxiliar
con cuatro, M2-09 a M2-12, frente a las tres parcelas individuales. La nave
rectangular común de estudio mide 110,3 × 98,2 m (10.831,46 m²); cubre las
ocho reservas funcionales con pasillos. La reserva inicial cubierta es
7.451,06–9.679,12 m² y la incertidumbre entre extremos, 2.228,06 m², no es
crecimiento. El área exterior de estudio es 3.200–4.800 m². Se reservan
crecimientos separados de 1.400 m² en Magaz, 4.556,29 m² en PLATEA,
2.444 m² en PLAZA y 2.651 m² en Valcorba. Son encajes conceptuales, no máximos
ni capacidad productiva acreditada. Las configuraciones están en
[configuraciones-magaz.json](data/emplazamiento/configuraciones-magaz.json).

Hay cálculos y pruebas automatizadas de comparación, indicadores,
calendarios, producción, almacenamiento y encaje preliminares. Sus resultados
no acreditan por sí solos la viabilidad industrial o el cumplimiento integral.
No hay elección cerrada: faltan comprobaciones completas de recursos y
servicios, maniobras y emergencias, además de condiciones jurídicas y
urbanísticas. El diseño detallado de procesos, el modelo dinámico y la
evaluación económica siguen abiertos conforme al
[criterio de modelado y evaluación](docs/criterio-inicial-modelado-evaluacion.md).

## Organización del repositorio

| Ruta | Contenido |
|---|---|
| [`TFG_Memoria/`](TFG_Memoria/README.md) | Texto académico, bibliografía, figuras y documentación editorial. |
| [`data/emplazamiento/`](data/emplazamiento/README.md) | Entradas de los cálculos, fuentes y comandos de reproducción. |
| [`data/cad/`](data/cad/README.md) | Exportaciones STEP, parámetros derivados y límites de su uso. |
| [`src/`](src/) | Lógica del evaluador heredado de emplazamientos. |
| [`scripts/`](scripts/) | Cálculos auxiliares, auditoría de docstrings y lanzadores de uv. |
| [`tests/`](tests/) | Pruebas de comportamiento y de reproducción de los cálculos. |
| [`results/emplazamiento/`](results/emplazamiento/) | Resultados, planos y evidencia computacional conservada. |
| [`results/consulta-json/`](results/consulta-json/evaluacion.json) | Comparación de consultas breves, completas y con ampliación; bytes y llamadas de consulta. |
| [`specs/`](specs/ESPECIFICACION.md) | Contratos de cálculos y consulta selectiva. |
| [`docs/`](docs/) | Alcance, criterios metodológicos y decisiones técnicas. |

## Preparación del entorno

Se requiere [uv](https://docs.astral.sh/uv/getting-started/installation/)
`0.12.23` o posterior. La versión de Python está fijada en
[`.python-version`](.python-version) y las dependencias en
[`pyproject.toml`](pyproject.toml) y [`uv.lock`](uv.lock).

Desde la raíz del repositorio, en Linux o macOS con Bash:

```bash
uv python install
bash scripts/uv.sh sync --locked --group geometria
```

En Windows con PowerShell:

```powershell
uv python install
.\scripts\uv.ps1 sync --locked --group geometria
```

El grupo `geometria` incorpora Shapely y Matplotlib para el encaje y sus
pruebas. La dependencia opcional `cad` se reserva a los scripts que requieren
OCP; no es necesaria para la comparación ni para el plano de encaje.

Ejecuta Python mediante el lanzador correspondiente y usa `--locked` al
sincronizar o ejecutar. Ambos lanzadores sitúan uv en la raíz y mantienen el
entorno fuera del repositorio. Sus ubicaciones están definidas en los scripts
y se reservan a la copia principal: no compartas el mismo entorno entre
proyectos o checkouts.

## Reproducción y comprobación

Para regenerar el balance vigente de quince criterios:

```bash
bash scripts/uv.sh run --locked python scripts/evaluar_comparacion_emplazamientos.py
```

La salida es `results/emplazamiento/balance-criterios.json`. Para regenerar los
encajes exploratorios comunes y el detalle de Magaz:

```bash
bash scripts/uv.sh run --locked --group geometria python scripts/calcular_encajes_finalistas.py
```

Estos comandos sobrescriben las salidas funcionales correspondientes. Las
entradas, los demás cálculos y el modo de reproducir el evaluador heredado se
explican en el [README de emplazamiento](data/emplazamiento/README.md).
El contrato es [SPEC-001](specs/SPEC-001-evaluacion-emplazamientos-ahp.md).
El programa y los límites del encaje están en
[definicion-emplazamiento.md](docs/definicion-emplazamiento.md).
El auxiliar `calcular_encaje_magaz.py` conserva una base de tres parcelas;
sus salidas `encaje-magaz.*` no representan la configuración actual de estudio.

Para ejecutar las pruebas y comprobar el estilo del código:

```bash
bash scripts/uv.sh run --locked --group geometria pytest
bash scripts/uv.sh run --locked ruff check .
bash scripts/uv.sh run --locked ruff format --check .
```

En Windows, sustituye `bash scripts/uv.sh` por `.\scripts\uv.ps1` y conserva
los argumentos. El comando `alesca-tfg` de los metadatos no es una entrada
operativa: el proyecto tiene desactivada la instalación como paquete.

Ruff excluye `results/`. El formateador también excluye tres fuentes
identificadas en `pyproject.toml` para conservar los bytes de las ejecuciones
históricas. Las huellas SHA-256 y las revisiones registradas identifican las
entradas y el código de cada ejecución; cambiar una fuente no actualiza las
huellas de resultados anteriores.

La compilación de la memoria requiere una distribución LaTeX con `latexmk`.
El [README de la memoria](TFG_Memoria/README.md#compilación) contiene el comando
y la organización de sus fuentes.

## Documentación de trabajo

- [Consulta selectiva de JSON](specs/SPEC-003-consulta-selectiva-json.md).
- [Definición del estudio de emplazamiento](docs/definicion-emplazamiento.md).
- [Criterio de datos del caso](docs/criterio-datos-caso.md).
- [Reglas de trabajo](AGENTS.md) y [cómo pedir un cambio](docs/notas-trabajo.md).
- [Habilidades del proyecto](.agents/skills/) para tareas recurrentes.
