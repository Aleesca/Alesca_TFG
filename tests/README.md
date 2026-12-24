# Pruebas del proyecto

La suite de pruebas se organiza en las mismas áreas temáticas que [`scripts/`](../scripts/README.md).
Las pruebas de persistencia y consulta usan un almacén SQLite temporal definido en [infra/conftest.py](infra/conftest.py).

## Cómo ejecutar

Verificación rápida durante el desarrollo (excluye simulaciones largas y reconstrucciones completas marcadas como `slow`):

```powershell
.\scripts\uv.ps1 run --locked --group geometria pytest -m "not slow" -q
```

Regresiones largas del ámbito afectado, por ejemplo `simulacion`.

```powershell
.\scripts\uv.ps1 run --locked --group geometria pytest -m slow tests/simulacion -rs
```

Suite completa.

```powershell
.\scripts\uv.ps1 run --locked --group geometria pytest -rs
```

Comprobación rápida por ámbito.

```powershell
.\scripts\uv.ps1 run --locked --group geometria pytest -m "not slow" tests/emplazamiento
.\scripts\uv.ps1 run --locked --group geometria pytest -m "not slow" tests/simulacion
```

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

## Infraestructura y almacén (`tests/infra/`)

Persistencia SQLite, consultas de contexto, piloto JSON, fuentes externas, PDF web, auditoría de docstrings y productores.

| Test | Descripción |
| --- | --- |
| [`test_almacen_datos.py`](infra/test_almacen_datos.py) | Contrato de persistencia, equivalencia y recuperación del almacén. |
| [`test_auditar_documentacion.py`](infra/test_auditar_documentacion.py) | Comprueba la auditoría de docstrings sin ejecutar el código medido. |
| [`test_buscar_contexto.py`](infra/test_buscar_contexto.py) | Consulta de campos tipados, límites reales y acceso sin JSON físicos. |
| [`test_consultar_json.py`](infra/test_consultar_json.py) | Comprueba evidencias incompletas, fundamentos ausentes y el límite de la vista breve. |
| [`test_consultar_pdf_web.py`](infra/test_consultar_pdf_web.py) | — |
| [`test_gestionar_fuentes.py`](infra/test_gestionar_fuentes.py) | Comprueba recepción, revisiones, envíos ambiguos y el índice real de Git. |

## Emplazamiento (`tests/emplazamiento/`)

AHP, ponderaciones, sensibilidad, precios provinciales, calendarios, indicadores, criba GML, encajes finalistas y maniobras.

| Test | Descripción |
| --- | --- |
| [`test_balance_criterios.py`](emplazamiento/test_balance_criterios.py) | El desconocimiento no debe generar notas bajas ni pesos redistribuidos. |
| [`test_cribar_plantilla_gml.py`](emplazamiento/test_cribar_plantilla_gml.py) | La criba reproduce el encaje Tipo A de Tarancón y el rechazo Tipo A en Escúzar. |
| [`test_encajes_finalistas.py`](emplazamiento/test_encajes_finalistas.py) | El concepto mantiene almacén, separación de usos y crecimiento identificable. |
| [`test_indicadores_emplazamiento.py`](emplazamiento/test_indicadores_emplazamiento.py) | Comprobaciones de direccion vial y datos ausentes. |
| [`test_indicadores_reunion.py`](emplazamiento/test_indicadores_reunion.py) | El cambio de indicador no hereda notas ni convierte ausencias en ventajas. |
| [`test_maniobras_implantaciones.py`](emplazamiento/test_maniobras_implantaciones.py) | — |
| [`test_ponderacion_ahp.py`](emplazamiento/test_ponderacion_ahp.py) | Pares, consistencia y proteccion de la propuesta frente a datos incompletos. |
| [`test_precios_provinciales.py`](emplazamiento/test_precios_provinciales.py) | Comprueba fecha, uso, ponderación y separación entre referencia y oferta. |
| [`test_sensibilidad_ahp.py`](emplazamiento/test_sensibilidad_ahp.py) | La sensibilidad no fabrica aptitud ni preferencia por una identidad concreta. |

## Fabricación (`tests/fabricacion/`)

Cierres de culata y tapa, producción preliminar, escenarios, rechazo, reserva, puestos, mecánica de amarres y vistas.

| Test | Descripción |
| --- | --- |
| [`test_compatibilidad_fabricacion.py`](fabricacion/test_compatibilidad_fabricacion.py) | Salida de un brazo entre trayectorias de fresa y encaje girado en un recinto. |
| [`test_costes_consolidados.py`](fabricacion/test_costes_consolidados.py) | Invarianza de REC-AL, cuadre al céntimo y efecto de la disponibilidad. |
| [`test_costes_emplazamiento_nave.py`](fabricacion/test_costes_emplazamiento_nave.py) | Comprueba las bases y los límites de la estimación de suelo y nave. |
| [`test_costes_estanterias_manutencion.py`](fabricacion/test_costes_estanterias_manutencion.py) | Contrasta el resultado publicado de la estimación de manutención con su recálculo. |
| [`test_costes_laboral.py`](fabricacion/test_costes_laboral.py) | Comprueba la composición del coste laboral y su aplicación a la dotación. |
| [`test_costes_maquinaria_cnc.py`](fabricacion/test_costes_maquinaria_cnc.py) | Comprueba el perímetro y las hipótesis de inversión del parque CNC general. |
| [`test_escenarios_produccion.py`](fabricacion/test_escenarios_produccion.py) | Demanda única y sensibilidades de recursos sin acreditar capacidad. |
| [`test_mecanica_amarres.py`](fabricacion/test_mecanica_amarres.py) | Independent mechanics checks; do not mirror fixture parameter values. |
| [`test_modelo_rechazo_produccion.py`](fabricacion/test_modelo_rechazo_produccion.py) | Contraste de probabilidades, intervalo NIST y suficiencia del presupuesto. |
| [`test_produccion_preliminar.py`](fabricacion/test_produccion_preliminar.py) | Balances analiticos y proteccion de las hipotesis del predimensionado. |
| [`test_recuento_puestos.py`](fabricacion/test_recuento_puestos.py) | Comprobaciones del balance nominal y sus límites de agrupación. |
| [`test_reserva_cierre.py`](fabricacion/test_reserva_cierre.py) | Check annual balance, overlapping holidays and aggregate container rounding. |
| [`test_vista_balance_fabricacion.py`](fabricacion/test_vista_balance_fabricacion.py) | Comprueba el margen sobre recursos y la base de producción compartida. |
| [`test_vista_entradas_fabricacion.py`](fabricacion/test_vista_entradas_fabricacion.py) | La vista conserva el significado de las cifras de origen. |

## Distribución en planta (`tests/distribucion_planta/`)

Almacenamiento, envolvente, encaje I/U y maniobras.

| Test | Descripción |
| --- | --- |
| [`test_almacenamiento_preliminar.py`](distribucion_planta/test_almacenamiento_preliminar.py) | Comprueba capacidad fisica y recuento de calles del escenario de almacen. |
| [`test_encaje_espacial_iu.py`](distribucion_planta/test_encaje_espacial_iu.py) | Pruebas del programa espacial de tres familias, contraste I/U, grafo multipuerto y marco normativo. |
| [`test_envolvente_planta_preliminar.py`](distribucion_planta/test_envolvente_planta_preliminar.py) | La suma conceptual no acredita encaje ni convierte datos ausentes en ceros. |
| [`test_maniobras.py`](distribucion_planta/test_maniobras.py) | Regresión de los dos trazados hipotéticos de la playa. |

## Plantilla y atención humana (`tests/plantilla/`)

Cobertura y personal en planta.

| Test | Descripción |
| --- | --- |
| [`test_catalogar_fases_atencion.py`](plantilla/test_catalogar_fases_atencion.py) | Comprueba la conciliación del catálogo con las rutas y los lotes físicos. |
| [`test_dimensionar_cobertura.py`](plantilla/test_dimensionar_cobertura.py) | Contrasta cobertura y servicios sin convertir escenarios en plantilla. |
| [`test_personal_planta.py`](plantilla/test_personal_planta.py) | Pico de personas simultáneas a partir de la traza. |

## Simulación y manutención (`tests/simulacion/`)

Campañas deterministas y Monte Carlo, manutención, reparto local y piloto integrado.

| Test | Descripción |
| --- | --- |
| [`test_campana_larga_monte_carlo.py`](simulacion/test_campana_larga_monte_carlo.py) | Pruebas unitarias de cortes por tiempo, ventanas y telemetría de campaña larga. |
| [`test_campana_referencia.py`](simulacion/test_campana_referencia.py) | Ventana de 540 entradas por familia del caso de referencia. |
| [`test_cerrar_capacidad.py`](simulacion/test_cerrar_capacidad.py) | Reserva del cigüeñal con muestras destructivas y cota estática por recurso. |
| [`test_contrastar_continuidad_fabricacion.py`](simulacion/test_contrastar_continuidad_fabricacion.py) | Comprobación del contraste con producción agrupada y horizonte finito. |
| [`test_contrastar_disponibilidad_estocastica.py`](simulacion/test_contrastar_disponibilidad_estocastica.py) | Pruebas del contraste estocástico de disponibilidad en reloj nominal. |
| [`test_contrastar_flujo_culata.py`](simulacion/test_contrastar_flujo_culata.py) | — |
| [`test_dimensionar_muelles_des.py`](simulacion/test_dimensionar_muelles_des.py) | Verificación del DES de muelles y del resultado publicado. |
| [`test_piloto_integrado.py`](simulacion/test_piloto_integrado.py) | — |
| [`test_planta_elegida.py`](simulacion/test_planta_elegida.py) | Los ensayos parten de la planta elegida y solo cambian lo que declaran. |
| [`test_simulacion_estocastica.py`](simulacion/test_simulacion_estocastica.py) | Déficit y recuperación frente a una serie nominal. |
| [`test_simular_reparto_local_culata.py`](simulacion/test_simular_reparto_local_culata.py) | Pruebas unitarias e integradas del reparto local determinista en CUL-01. |

## Motor de simulación (`tests/simulador/`)

Motor de simulación en C++, con plantas pequeñas de resultado calculable a mano.

| Test | Descripción |
| --- | --- |
| [`test_averias_personal.py`](simulador/test_averias_personal.py) | Averías, mantenedores y personal del motor. |
| [`test_laboratorio_calidad.py`](simulador/test_laboratorio_calidad.py) | Auditorías, laboratorio, rechazo y repaso. |
| [`test_maquinas.py`](simulador/test_maquinas.py) | Colas, lotes, preparación y bloqueos. |
| [`test_puente.py`](simulador/test_puente.py) | Compatibilidad del formato entre Python y C++ y rechazo de datos truncados o inválidos. |
| [`test_transporte.py`](simulador/test_transporte.py) | Flota, plazas y cargas. |
| [`test_turnos.py`](simulador/test_turnos.py) | Relevos, bajas y pausas de calendario. |
