# Pruebas del proyecto

La suite de pruebas se organiza en las mismas áreas temáticas que [`scripts/`](../scripts/README.md).
Las pruebas de persistencia y consulta usan un almacén SQLite temporal definido en [infra/conftest.py](infra/conftest.py).

## Cómo ejecutar

Suite completa. `--extra cad` instala OCP, que usan las pruebas de compatibilidad de fabricación:

```powershell
.\scripts\uv.ps1 run --locked --extra cad --group geometria pytest -q
```

Un solo ámbito:

```powershell
.\scripts\uv.ps1 run --locked --extra cad --group geometria pytest -q tests/simulacion
```

Las pruebas no repiten los resultados guardados. Eso lo hace
[`comprobar_resultados.py`](../scripts/infra/comprobar_resultados.py), que ejecuta los
productores rápidos y falla si alguno deja de dar lo que guarda el almacén. Al añadir un
productor que tarde pocos segundos, inclúyelo en su lista:

```powershell
.\scripts\uv.ps1 run --locked --extra cad --group geometria python scripts/infra/comprobar_resultados.py
```

Si el cambio de resultados es intencionado, ejecuta el productor y guarda el almacén en el
mismo cambio.

[GitHub Actions](../.github/workflows/ci.yml) repite todo esto en cada pull request y en `main`.

## Mapa de carpetas

| Carpeta | Contenido |
| --- | --- |
| [`infra/`](infra/) | Persistencia SQLite, consultas de contexto, piloto JSON, fuentes externas, PDF web, auditoría de docstrings y productores. |
| [`emplazamiento/`](emplazamiento/) | AHP, ponderaciones, sensibilidad, precios provinciales, calendarios, indicadores, criba GML, encajes finalistas y maniobras. |
| [`fabricacion/`](fabricacion/) | Cierres de culata y tapa, producción preliminar, escenarios, rechazo, reserva, puestos, mecánica de amarres y vistas. |
| [`distribucion_planta/`](distribucion_planta/) | Almacenamiento, envolvente, encaje I/U y maniobras. |
| [`plantilla/`](plantilla/) | Cobertura y personal en planta. |
| [`simulacion/`](simulacion/) | Campañas deterministas y Monte Carlo, manutención, reparto local y piloto integrado. |
| [`simulador/`](simulador/) | Motor de simulación en C++, con plantas pequeñas de resultado calculable a mano. |
