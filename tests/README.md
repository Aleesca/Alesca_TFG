# Pruebas del proyecto

La suite de pruebas se organiza en las mismas áreas temáticas que [`scripts/`](../scripts/README.md).
`conftest.py` permanece en la raíz de `tests/` y aporta las fixtures compartidas a todas las subcarpetas.

## Cómo ejecutar

Verificación rápida durante el desarrollo (excluye simulaciones largas y reconstrucciones completas marcadas como `slow`):

```powershell
.\scripts\uv.ps1 run --locked --group geometria --group optimizacion pytest -m "not slow" -q
```

Cuando cambie un modelo o sus entradas efectivas, ejecutar las regresiones `slow` de los ámbitos afectados. Por ejemplo, para un cambio de simulación, usar este comando.

```powershell
.\scripts\uv.ps1 run --locked --group geometria --group optimizacion pytest -m slow tests/simulacion -rs
```

Para una validación integral, ejecutar la suite completa.

```powershell
.\scripts\uv.ps1 run --locked --group geometria --group optimizacion pytest -rs
```

Consulta de procedencia en SQLite. Una discrepancia de huella requiere interpretar qué cambió en la entrada antes de decidir un recálculo. [Criterio de recálculo](../docs/recalculo-resultados.md)

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py vigencia --solo-datos
```

Para limitar la comprobación rápida a un ámbito, indicar su carpeta.

```powershell
.\scripts\uv.ps1 run --locked --group geometria pytest -m "not slow" tests/emplazamiento
.\scripts\uv.ps1 run --locked --group geometria pytest -m "not slow" tests/simulacion
```

## Mapa de carpetas

| Carpeta | Contenido |
| --- | --- |
| [`infra/`](infra/) | Persistencia SQLite, consultas de contexto, piloto JSON, fuentes externas, PDF web, auditoría de docstrings y productores. |
| [`emplazamiento/`](emplazamiento/) | AHP, ponderaciones, sensibilidad, precios provinciales, calendarios, indicadores, criba GML, encajes finalistas y maniobras. |
| [`fabricacion/`](fabricacion/) | Cierres de culata y tapa, producción preliminar, escenarios, rechazo, reserva, puestos, mecánica de amarres, CP-SAT y vistas. |
| [`distribucion_planta/`](distribucion_planta/) | Almacenamiento, envolvente, encajes I/U y comercial, aparcamiento operativo, maniobras U-45 y validación SUP-08. |
| [`plantilla/`](plantilla/) | Método humano SUP-03, fases de atención, cobertura, personal en planta y contrastes estocásticos de perfiles. |
| [`simulacion/`](simulacion/) | Motores determinista y estocástico, campañas Monte Carlo, manutención, reparto local y piloto integrado U-45. |

## Infraestructura y almacén (`tests/infra/`)

Persistencia SQLite, consultas de contexto, piloto JSON, fuentes externas, PDF web, auditoría de docstrings y productores.

| Test | Descripción |
| --- | --- |
| [`test_almacen_datos.py`](infra/test_almacen_datos.py) | Contrato de persistencia, equivalencia y recuperación del almacén. |
| [`test_auditar_documentacion.py`](infra/test_auditar_documentacion.py) | Comprueba la auditoría de docstrings sin ejecutar el código medido. |
| [`test_buscar_contexto.py`](infra/test_buscar_contexto.py) | Consulta de campos tipados, límites reales y acceso sin JSON físicos. |
| [`test_consultar_json.py`](infra/test_consultar_json.py) | Comprueba fidelidad, fallos explícitos y regeneración del piloto JSON. |
| [`test_indices_documentacion.py`](infra/test_indices_documentacion.py) | Comprueba los enlaces y la cobertura de los índices de documentación, scripts y pruebas. |
| [`test_consultar_pdf_web.py`](infra/test_consultar_pdf_web.py) | — |
| [`test_contexto_sqlite.py`](infra/test_contexto_sqlite.py) | El contrato acota la salida completa de búsquedas y lecturas. |
| [`test_gestionar_fuentes.py`](infra/test_gestionar_fuentes.py) | Comprueba recepción, revisiones, envíos ambiguos y el índice real de Git. |
| [`test_productores_sqlite.py`](infra/test_productores_sqlite.py) | Productores reales equivalentes sin reconstruir archivos JSON. |
| [`test_rutas_figuras.py`](infra/test_rutas_figuras.py) | Los productores de figuras pueden ejecutarse en una copia limpia. |

## Emplazamiento (`tests/emplazamiento/`)

AHP, ponderaciones, sensibilidad, precios provinciales, calendarios, indicadores, criba GML, encajes finalistas y maniobras.

| Test | Descripción |
| --- | --- |
| [`test_balance_criterios.py`](emplazamiento/test_balance_criterios.py) | El desconocimiento no debe generar notas bajas ni pesos redistribuidos. |
| [`test_calendario_emplazamiento.py`](emplazamiento/test_calendario_emplazamiento.py) | Check municipality-to-site calendar attribution for the 2025 case. |
| [`test_cribar_plantilla_gml.py`](emplazamiento/test_cribar_plantilla_gml.py) | La criba reproduce el encaje Tipo A de Tarancón y el rechazo Tipo A en Escúzar. |
| [`test_distancia_geometrica.py`](emplazamiento/test_distancia_geometrica.py) | — |
| [`test_encajes_finalistas.py`](emplazamiento/test_encajes_finalistas.py) | El concepto mantiene almacén, separación de usos y crecimiento identificable. |
| [`test_indicadores_emplazamiento.py`](emplazamiento/test_indicadores_emplazamiento.py) | Comprobaciones de direccion vial, datos ausentes y union de episodios. |
| [`test_indicadores_reunion.py`](emplazamiento/test_indicadores_reunion.py) | El cambio de indicador no hereda notas ni convierte ausencias en ventajas. |
| [`test_maniobras_implantaciones.py`](emplazamiento/test_maniobras_implantaciones.py) | — |
| [`test_maniobras_preliminares.py`](emplazamiento/test_maniobras_preliminares.py) | — |
| [`test_ponderacion_ahp.py`](emplazamiento/test_ponderacion_ahp.py) | Pares, consistencia y proteccion de la propuesta frente a datos incompletos. |
| [`test_ponderaciones_directas.py`](emplazamiento/test_ponderaciones_directas.py) | Conservación de la importancia recibida al cambiar de jerarquía. |
| [`test_precios_provinciales.py`](emplazamiento/test_precios_provinciales.py) | Comprueba fecha, uso, ponderación y separación entre referencia y oferta. |
| [`test_sensibilidad_ahp.py`](emplazamiento/test_sensibilidad_ahp.py) | La sensibilidad no fabrica aptitud ni preferencia por una identidad concreta. |

## Fabricación (`tests/fabricacion/`)

Cierres de culata y tapa, producción preliminar, escenarios, rechazo, reserva, puestos, mecánica de amarres, CP-SAT y vistas.

| Test | Descripción |
| --- | --- |
| [`test_asignacion_cpsat.py`](fabricacion/test_asignacion_cpsat.py) | Pruebas de integracion CP-SAT con datos sinteticos identificados como tales. |
| [`test_costes_emplazamiento_nave.py`](fabricacion/test_costes_emplazamiento_nave.py) | Comprueba las bases y los límites de la estimación de suelo y nave. |
| [`test_costes_estanterias_manutencion.py`](fabricacion/test_costes_estanterias_manutencion.py) | Verifica las cantidades, tarifas y el censo eléctrico de la estimación de manutención. |
| [`test_costes_laboral.py`](fabricacion/test_costes_laboral.py) | Comprueba la composición del coste laboral y su aplicación a la dotación. |
| [`test_costes_maquinaria_cnc.py`](fabricacion/test_costes_maquinaria_cnc.py) | Comprueba el perímetro y las hipótesis de inversión del parque CNC general. |
| [`test_cylinder_head_closure.py`](fabricacion/test_cylinder_head_closure.py) | Comprobaciones integrales del cierre técnico, mecánico y documental de la culata (Opción 2). |
| [`test_escenarios_produccion.py`](fabricacion/test_escenarios_produccion.py) | Demanda única y sensibilidades de recursos sin acreditar capacidad. |
| [`test_mecanica_amarres.py`](fabricacion/test_mecanica_amarres.py) | Independent mechanics checks; do not mirror fixture parameter values. |
| [`test_modelo_rechazo_produccion.py`](fabricacion/test_modelo_rechazo_produccion.py) | Contraste de probabilidades, intervalo NIST y suficiencia del presupuesto. |
| [`test_produccion_preliminar.py`](fabricacion/test_produccion_preliminar.py) | Balances analiticos y proteccion de las hipotesis del predimensionado. |
| [`test_recuento_puestos.py`](fabricacion/test_recuento_puestos.py) | Comprobaciones del balance nominal y sus límites de agrupación. |
| [`test_reserva_cierre.py`](fabricacion/test_reserva_cierre.py) | Check annual balance, overlapping holidays and aggregate container rounding. |
| [`test_tapa_cierre.py`](fabricacion/test_tapa_cierre.py) | Comprobaciones integrales del cierre técnico, mecánico y documental de la tapa de culata. |
| [`test_vista_balance_fabricacion.py`](fabricacion/test_vista_balance_fabricacion.py) | Comprueba el margen sobre recursos y la base de producción compartida. |
| [`test_vista_entradas_fabricacion.py`](fabricacion/test_vista_entradas_fabricacion.py) | La vista conserva el significado de las cifras de origen. |

## Distribución en planta (`tests/distribucion_planta/`)

Almacenamiento, envolvente, encajes I/U y comercial, aparcamiento operativo, maniobras U-45 y validación SUP-08.

| Test | Descripción |
| --- | --- |
| [`test_almacenamiento_preliminar.py`](distribucion_planta/test_almacenamiento_preliminar.py) | Comprueba capacidad fisica y recuento de calles del escenario de almacen. |
| [`test_aparcamiento_operativo.py`](distribucion_planta/test_aparcamiento_operativo.py) | Verifica la demanda operativa de aparcamiento, plazas PMR y trazado en U-45. |
| [`test_encaje_comercial.py`](distribucion_planta/test_encaje_comercial.py) | Verifica el redibujo comercial compactado en paridad de I-45 y U-45. |
| [`test_encaje_espacial_iu.py`](distribucion_planta/test_encaje_espacial_iu.py) | Pruebas del programa espacial de tres familias, contraste I/U, grafo multipuerto y marco normativo. |
| [`test_envolvente_planta_preliminar.py`](distribucion_planta/test_envolvente_planta_preliminar.py) | La suma conceptual no acredita encaje ni convierte datos ausentes en ceros. |
| [`test_maniobras_u45.py`](distribucion_planta/test_maniobras_u45.py) | Regresión de los dos trazados hipotéticos de la playa U-45-COM. |
| [`test_validacion_sup08.py`](distribucion_planta/test_validacion_sup08.py) | Verifica la validación de aforos, aparatos y relevo de SUP-08. |

## Plantilla y atención humana (`tests/plantilla/`)

Método humano SUP-03, fases de atención, cobertura, personal en planta y contrastes estocásticos de perfiles.

| Test | Descripción |
| --- | --- |
| [`test_catalogar_fases_atencion.py`](plantilla/test_catalogar_fases_atencion.py) | Comprueba la conciliación del catálogo con las rutas y los lotes físicos. |
| [`test_cobertura_turno_u45.py`](plantilla/test_cobertura_turno_u45.py) | Verifica la simulación DES de cobertura real por turno sobre U-45 comercial. |
| [`test_contrastar_fases_atencion.py`](plantilla/test_contrastar_fases_atencion.py) | Verifica la ventana publicada y la contabilidad de la espera de personal. |
| [`test_contrastar_personal_estocastico.py`](plantilla/test_contrastar_personal_estocastico.py) | Pruebas del contraste estocástico de perfiles de personal y su productor SQLite. |
| [`test_dimensionar_cobertura.py`](plantilla/test_dimensionar_cobertura.py) | Contrasta cobertura y servicios sin convertir escenarios en plantilla. |
| [`test_dimensionar_plantilla.py`](plantilla/test_dimensionar_plantilla.py) | Comprueba contabilidad humana, cobertura y contención entre máquinas. |
| [`test_metodo_humano_sup03.py`](plantilla/test_metodo_humano_sup03.py) | Verifica el desglose del método humano (controles, reglajes, OP-20) y SUP-03. |
| [`test_motor_estocastico_personal.py`](plantilla/test_motor_estocastico_personal.py) | Pruebas unitarias y de borde para el motor estocástico unificado con personal. |
| [`test_personal.py`](plantilla/test_personal.py) | Verifica atención, calendarios y lotes físicos en el motor de servicios. |
| [`test_personal_planta.py`](plantilla/test_personal_planta.py) | Verifica personal limitado sin alterar ciclos, lotes ni parque publicados. |

## Simulación y manutención (`tests/simulacion/`)

Motores determinista y estocástico, campañas Monte Carlo, manutención, reparto local y piloto integrado U-45.

| Test | Descripción |
| --- | --- |
| [`test_campana_larga_monte_carlo.py`](simulacion/test_campana_larga_monte_carlo.py) | Pruebas unitarias de cortes por tiempo, ventanas y telemetría de campaña larga. |
| [`test_campana_referencia.py`](simulacion/test_campana_referencia.py) | Ventana de 540 entradas por familia del caso de referencia. |
| [`test_contrastar_continuidad_fabricacion.py`](simulacion/test_contrastar_continuidad_fabricacion.py) | Comprobación del contraste con producción agrupada y horizonte finito. |
| [`test_contrastar_disponibilidad_estocastica.py`](simulacion/test_contrastar_disponibilidad_estocastica.py) | Pruebas del contraste estocástico de disponibilidad en reloj nominal. |
| [`test_contrastar_flujo_culata.py`](simulacion/test_contrastar_flujo_culata.py) | — |
| [`test_contrastar_tornos_op20.py`](simulacion/test_contrastar_tornos_op20.py) | El corte de las tres pistas queda por debajo del proceso presupuestado. |
| [`test_contraste_manutencion_comercial_iu.py`](simulacion/test_contraste_manutencion_comercial_iu.py) | Verifica el contraste simétrico de manutención comercial en I-45 y U-45. |
| [`test_intralogistica_automatizada_u45.py`](simulacion/test_intralogistica_automatizada_u45.py) | Verifica las 5 subflotas AGV/AMR, verificación DES de reserva física N+1, sensibilidades y operación tripulada residual en U-45. |
| [`test_motor_manutencion.py`](simulacion/test_motor_manutencion.py) | — |
| [`test_dimensionar_muelles_des_u45.py`](simulacion/test_dimensionar_muelles_des_u45.py) | Verificación del DES de muelles y del resultado publicado. |
| [`test_piloto_integrado_u45.py`](simulacion/test_piloto_integrado_u45.py) | — |
| [`test_simulacion_determinista.py`](simulacion/test_simulacion_determinista.py) | Comprueba estaciones calculables y el contraste con el balance estático. |
| [`test_simulacion_estocastica.py`](simulacion/test_simulacion_estocastica.py) | Contraste del paquete estocástico con el motor determinista y casos pequeños. |
| [`test_simular_reparto_local_culata.py`](simulacion/test_simular_reparto_local_culata.py) | Pruebas unitarias e integradas del reparto local determinista en CUL-01. |
