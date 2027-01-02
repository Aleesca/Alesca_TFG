# Scripts del proyecto

Los scripts se organizan por ámbito temático (espejando `data/` y `docs/`).
Ejecuta cualquier script Python desde la raíz del repositorio con
`.\scripts\uv.ps1 run --locked python scripts/<ambito>/<script>.py` (PowerShell) o
`bash scripts/uv.sh run --locked python scripts/<ambito>/<script>.py` (Bash).
Los lanzadores `uv.ps1` / `uv.sh` configuran automáticamente `PYTHONPATH` para todas las subcarpetas.

## Mapa de carpetas

| Carpeta | Contenido |
| --- | --- |
| [`infra/`](infra/) | Persistencia canónica, utilidades compartidas, consultas, gestión de fuentes PDF y auditoría de docstrings. |
| [`emplazamiento/`](emplazamiento/) | Evaluación multicriterio (AHP y ponderación directa), precios, calendarios, indicadores, encajes finalistas y maniobras de parcela. |
| [`definicion_piezas/`](definicion_piezas/) | Derivación de fichas técnicas, cobertura de caras y requisitos de culata, tapa y cigüeñal, y registro del útil de `TAP-01`. |
| [`definicion_piezas/fusion/`](definicion_piezas/fusion/) | Scripts ejecutables dentro de Autodesk Fusion MCP. |
| [`fabricacion/`](fabricacion/) | Programa de producción, preformas, costes, rutas, tiempos de ciclo, balance, vistas y validación de fabricación. |
| [`fabricacion/amarres/`](fabricacion/amarres/) | Cálculos de amarres, mecánica estructural y rigidez. |
| [`distribucion_planta/`](distribucion_planta/) | Almacenamiento preliminar, envolvente, encajes espaciales I/U y comercial, aparcamiento, muelles, PCI, bloque social y validación SUP-08. |
| [`plantilla/`](plantilla/) | Carga humana, método humano (SUP-03), catálogo de fases de atención, cobertura conservadora y contrastes de personal. |
| [`simulacion/`](simulacion/) | Campañas deterministas y estocásticas (`simulacion_determinista/`, `simulacion_estocastica/`), manutención, piloto integrado y contrastes DES. |

## Lanzadores en la raíz de `scripts/`

| Archivo | Función |
| --- | --- |
| [`actualizar_indice_contexto.ps1`](actualizar_indice_contexto.ps1) | Actualiza el índice de contexto SQLite (`buscar_contexto.py --actualizar`). |
| [`actualizar_indice_contexto.vbs`](actualizar_indice_contexto.vbs) | Envoltorio silencioso en Windows para `actualizar_indice_contexto.ps1`. |
| [`fuentes.ps1`](fuentes.ps1) | Atajo PowerShell para `scripts/infra/gestionar_fuentes.py`. |
| [`fuentes.sh`](fuentes.sh) | Atajo Bash para `scripts/infra/gestionar_fuentes.py`. |
| [`uv.ps1`](uv.ps1) | Lanzador PowerShell de `uv` con el `PYTHONPATH` del repositorio. |
| [`uv.sh`](uv.sh) | Lanzador Bash de `uv` con el `PYTHONPATH` del repositorio. |
| [`web.ps1`](web.ps1) | Lanzador PowerShell del visor web (`web/`). |
| [`web.sh`](web.sh) | Lanzador Bash del visor web (`web/`). |

## Infraestructura, almacén SQLite y herramientas transversales

Persistencia canónica, utilidades compartidas, consultas, gestión de fuentes PDF y auditoría de docstrings.

| Script | Descripción |
| --- | --- |
| [`_comun.py`](infra/_comun.py) | Utilidades compartidas de rutas, huellas, serialización y lectura STEP. |
| [`almacen_datos.py`](infra/almacen_datos.py) | Persistencia canónica tipada; las rutas .json son identificadores lógicos. |
| [`auditar_documentacion.py`](infra/auditar_documentacion.py) | Print Python docstrings under src and scripts and fail if any are empty. |
| [`buscar_contexto.py`](infra/buscar_contexto.py) | Consultas acotadas sobre el almacén SQLite canónico de data/results. |
| [`consultar_json.py`](infra/consultar_json.py) | Consulta exacta del piloto de emplazamiento; contrato en SPEC-003. |
| [`fuentes_externas.py`](infra/fuentes_externas.py) | Localiza los PDF de origen retirados de Git en el almacén externo. |
| [`gestionar_datos.py`](infra/gestionar_datos.py) | Administra el almacén canónico sin volcar sus documentos al contexto. |
| [`gestionar_fuentes.py`](infra/gestionar_fuentes.py) | Recepción de PDF externos y sincronización explícita con NotebookLM. |
| [`comprobar_resultados.py`](infra/comprobar_resultados.py) | Recalcula resultados guardados y falla si el código ya no los reproduce. |
| [`regenerar.py`](infra/regenerar.py) | Repite en orden los cálculos cuyo código o datos de entrada han cambiado y se salta el resto. |

## Emplazamiento

Evaluación multicriterio (AHP y ponderación directa), precios, calendarios, indicadores, encajes finalistas y maniobras de parcela.

| Script | Descripción |
| --- | --- |
| [`actualizar_indicadores_reunion.py`](emplazamiento/actualizar_indicadores_reunion.py) | Aplica las rubricas de humedad, seguridad provincial y apoyo a implantacion. |
| [`actualizar_precios_emplazamiento.py`](emplazamiento/actualizar_precios_emplazamiento.py) | Incorpora precios de referencia documentados a las notas de suelo. |
| [`calcular_calendario_emplazamiento.py`](emplazamiento/calcular_calendario_emplazamiento.py) | Count nominal opening days for one year of site calendars. |
| [`calcular_encajes_finalistas.py`](emplazamiento/calcular_encajes_finalistas.py) | Implantaciones activas; comprueba polígonos, no operación industrial. |
| [`calcular_indicadores_emplazamiento.py`](emplazamiento/calcular_indicadores_emplazamiento.py) | Indicadores geograficos reproducibles del subconjunto con datos propios. |
| [`calcular_maniobras_preliminares.py`](emplazamiento/calcular_maniobras_preliminares.py) | Motor cinemático 2D de vehículos articulados para las maniobras de estudio. |
| [`calcular_sensibilidad_ahp.py`](emplazamiento/calcular_sensibilidad_ahp.py) | Sensibilidad de quince pesos y logística bajo el alcance declarado. |
| [`cribar_plantilla_gml.py`](emplazamiento/cribar_plantilla_gml.py) | Criba un GML catastral contra las plantillas exteriores de la planta. |
| [`diagnosticar_maniobras_implantaciones.py`](emplazamiento/diagnosticar_maniobras_implantaciones.py) | Barridos completos hipotéticos para maniobras de carga en finalistas. |
| [`evaluar_comparacion_emplazamientos.py`](emplazamiento/evaluar_comparacion_emplazamientos.py) | Balance de quince criterios de puntuación directa con incertidumbre conservada. |
| [`medir_cad_emplazamiento.py`](emplazamiento/medir_cad_emplazamiento.py) | Measure one named solid in a STEP file without changing the file. |

## Definición de piezas

Derivación de fichas técnicas, cobertura de caras y requisitos de culata, tapa y cigüeñal, y registro del útil de `TAP-01`.

| Script | Descripción |
| --- | --- |
| [`derivar_definicion_piezas.py`](definicion_piezas/derivar_definicion_piezas.py) | Deriva las magnitudes de las fichas a partir de la inspección MCP de Fusion. |
| [`registrar_cobertura_requisitos_ciguenal.py`](definicion_piezas/registrar_cobertura_requisitos_ciguenal.py) | Verifica la cobertura de las 176 caras y registra los requisitos nominales de estudio del cigüeñal. |
| [`registrar_cobertura_requisitos_culata.py`](definicion_piezas/registrar_cobertura_requisitos_culata.py) | Verifica cobertura 817/817 de caras, reservas PF-CUL-J, ligamentos, aristas y acceso CAD de la culata. |
| [`registrar_cobertura_requisitos_tapa.py`](definicion_piezas/registrar_cobertura_requisitos_tapa.py) | Verifica cobertura 143/143 de caras, ligamentos, barrido 2D de junta y requisitos completos de la tapa. |
| [`registrar_preformas.py`](definicion_piezas/registrar_preformas.py) | Registra la captura de construir_preformas_fusion y dibuja sus secciones de control. |
| [`registrar_util_tap01.py`](definicion_piezas/registrar_util_tap01.py) | Comprueba y registra la captura de evaluar_util_tap01_fusion. |

## Definición de piezas — Capturas en Autodesk Fusion (`fusion/`)

Scripts ejecutables dentro de Autodesk Fusion MCP.

| Script | Descripción |
| --- | --- |
| [`evaluar_util_tap01_fusion.py`](definicion_piezas/fusion/evaluar_util_tap01_fusion.py) | Holguras del útil de estudio de TAP-01 frente al barrido continuo, retiradas y montaje en Fusion MCP. |
| [`construir_preformas_fusion.py`](definicion_piezas/fusion/construir_preformas_fusion.py) | Construye en Fusion las preformas de culata, tapa y cigüeñal y las contrasta con su entrega. |
| [`medir_equilibrado_ciguenal_fusion.py`](definicion_piezas/fusion/medir_equilibrado_ciguenal_fusion.py) | Mide en Fusion los momentos del cigüeñal terminado y de sus brazos para el equilibrado. |

## Fabricación y producción

Programa de producción, preformas, costes, rutas, tiempos de ciclo, balance, vistas y validación de fabricación.

| Script | Descripción |
| --- | --- |
| [`calcular_balance_tapa.py`](fabricacion/calcular_balance_tapa.py) | Límites de capacidad de la tapa; no sustituye el ciclo pendiente de CAM. |
| [`calcular_cadencia_objetivo.py`](fabricacion/calcular_cadencia_objetivo.py) | Deriva la cadencia de referencia desde volumen y calendario declarados. |
| [`calcular_ciclo_tapa.py`](fabricacion/calcular_ciclo_tapa.py) | Trayectoria funcional de estudio; no programa NC ni simulación de conjunto. |
| [`calcular_costes_complementarios.py`](fabricacion/calcular_costes_complementarios.py) | Estima garita, formación, plus de domingos y festivos, recambios, herramienta, retirada de baños, calibración y energía no valorados en el cierre. |
| [`calcular_costes_consolidados.py`](fabricacion/calcular_costes_consolidados.py) | Consolida los costes anuales de fabricación (V300000), la subactividad y las incertidumbres críticas. |
| [`calcular_costes_preformas.py`](fabricacion/calcular_costes_preformas.py) | Registra las referencias de metal base y el estado pendiente de estimación Nivel 3 de preformas (V300000). |
| [`calcular_costes_emplazamiento_nave.py`](fabricacion/calcular_costes_emplazamiento_nave.py) | Estima el coste del suelo y la nave. |
| [`calcular_costes_estanterias_manutencion.py`](fabricacion/calcular_costes_estanterias_manutencion.py) | Estima el coste de las estanterías y los equipos de manutención. |
| [`calcular_costes_laboral.py`](fabricacion/calcular_costes_laboral.py) | Estima el coste laboral por perfil y escenario de dotación. |
| [`calcular_costes_maquinaria_cnc.py`](fabricacion/calcular_costes_maquinaria_cnc.py) | Estima la inversión del parque CNC general. |
| [`calcular_equilibrado_ciguenal.py`](fabricacion/calcular_equilibrado_ciguenal.py) | Contrasta el desequilibrio que deja la forja del cigüeñal con lo que corrige `OP-130`. |
| [`calcular_escenarios_produccion.py`](fabricacion/calcular_escenarios_produccion.py) | Separa volumen, recursos y superficie con las mismas hipotesis por alternativa. |
| [`calcular_estudio_fabricacion.py`](fabricacion/calcular_estudio_fabricacion.py) | Cálculos de estudio, sin accionar Fusion ni atribuir ensayos a piezas. |
| [`calcular_produccion_preliminar.py`](fabricacion/calcular_produccion_preliminar.py) | Balance inverso de capacidad y referencias espaciales por bloque de proceso. |
| [`calcular_recuento_puestos.py`](fabricacion/calcular_recuento_puestos.py) | Recuento nominal por puesto, sin adoptar capacidad industrial ni superficies. |
| [`calcular_reserva_cierre.py`](fabricacion/calcular_reserva_cierre.py) | Compare finished-product storage under explicit delivery-calendar assumptions. |
| [`calcular_reservas_ciguenal.py`](fabricacion/calcular_reservas_ciguenal.py) | Presupuesta las reservas nominales completas de estudio del cigüeñal. |
| [`calcular_reservas_tapa.py`](fabricacion/calcular_reservas_tapa.py) | Presupuesta las reservas nominales y el marco ISO 8062-3 de la tapa de culata. |
| [`calcular_ruta_ciguenal.py`](fabricacion/calcular_ruta_ciguenal.py) | Tiempos, ocupación de recursos, operarios equivalentes, residencia y sensibilidad de la ruta del cigüeñal. |
| [`calcular_ruta_completa.py`](fabricacion/calcular_ruta_completa.py) | Escenario de ruta: corte, auxiliares, residencia y ocupación separados. |
| [`calcular_taladrado_brida_ciguenal.py`](fabricacion/calcular_taladrado_brida_ciguenal.py) | Calcula el tiempo axial básico de los diez taladros de la brida. |
| [`calcular_tiempos_cajas.py`](fabricacion/calcular_tiempos_cajas.py) | Estima solo el corte helicoidal y perfilado de las ocho cajas de culata. |
| [`comprobar_compatibilidad_fabricacion.py`](fabricacion/comprobar_compatibilidad_fabricacion.py) | Márgenes de `TAP-01` y envolventes de tapa, culata, cigüeñal y cabina para cerrar la compatibilidad de fabricación. |
| [`fijar_programa_produccion.py`](fabricacion/fijar_programa_produccion.py) | Programa de 300000 buenas y rendimiento de diseño extrapolado de Toyota. |
| [`modelo_rechazo_produccion.py`](fabricacion/modelo_rechazo_produccion.py) | Extrapolación binomial del recuento Toyota; sin dependencias estadísticas. |
| [`validar_fabricacion_tapa.py`](fabricacion/validar_fabricacion_tapa.py) | Comprobaciones digitales y límites pendientes de la ruta de tapa. |
| [`verificar_suministro_preformas.py`](fabricacion/verificar_suministro_preformas.py) | Deriva reservas y controles nominales de recepción, sin declarar lotes conformes. |
| [`vista_balance_fabricacion.py`](fabricacion/vista_balance_fabricacion.py) | Compara cargas existentes con el parque condicionado, sin crear otro registro. |
| [`vista_entradas_fabricacion.py`](fabricacion/vista_entradas_fabricacion.py) | Vista de operaciones y preparaciones desde los resultados canónicos. |
| [`calcular_costes_cierre_conjunto.py`](fabricacion/calcular_costes_cierre_conjunto.py) | Coste anual conjunto: suma a la entrega en plazo los complementos, la estructura y la manutención. |
| [`calcular_costes_cierre_plazo.py`](fabricacion/calcular_costes_cierre_plazo.py) | Calcula el coste de entrega en plazo del reparto adoptado y sus conciliaciones (V300000). |
| [`calcular_costes_energia.py`](fabricacion/calcular_costes_energia.py) | Calcula la referencia parcial de energía a plena potencia por fase. |
| [`calcular_costes_mantenimiento.py`](fabricacion/calcular_costes_mantenimiento.py) | Costes anuales de preventivo externo, repuestos y consumibles de V300000. |
| [`calcular_costes_maquinaria_especial.py`](fabricacion/calcular_costes_maquinaria_especial.py) | Maquinaria especial y auxiliares: CAPEX adoptado, amortización y censo de potencias publicadas. |
| [`comparar_refuerzo_mantenimiento.py`](fabricacion/comparar_refuerzo_mantenimiento.py) | Compara el refuerzo interno de mantenimiento con externalizar el preventivo en turno. |
| [`programa_anual.py`](fabricacion/programa_anual.py) | Programa anual y supuestos de capacidad que comparten los cálculos de fabricación. |

## Fabricación — Amarres y mecánica (`amarres/`)

Cálculos de amarres, mecánica estructural y rigidez.

| Script | Descripción |
| --- | --- |
| [`calcular_amarres_estudio.py`](fabricacion/amarres/calcular_amarres_estudio.py) | Equilibrio unilateral de los seis contactos nominales comprobados en Fusion. |
| [`calcular_amarres_tapa_culata.py`](fabricacion/amarres/calcular_amarres_tapa_culata.py) | Equilibrio de precarga y huellas de la tapa de culata. |
| [`calcular_mecanica_ciguenal.py`](fabricacion/amarres/calcular_mecanica_ciguenal.py) | Par de corte frente a la fricción del amarre, flecha y envolventes de giro del cigüeñal. |
| [`calcular_mecanica_tapa.py`](fabricacion/amarres/calcular_mecanica_tapa.py) | Calcula fuerzas de corte, equilibrios, holguras B/XB, flecha OCCT y revisión estabilizada de la tapa. |
| [`calcular_rigidez_amarres.py`](fabricacion/amarres/calcular_rigidez_amarres.py) | Stiffness of the study fixtures and the measured part sections. |
| [`mecanica_conjunto_amarres.py`](fabricacion/amarres/mecanica_conjunto_amarres.py) | Coupled section-beam model and construction checks for the study fixtures. |
| [`mecanica_secciones_amarres.py`](fabricacion/amarres/mecanica_secciones_amarres.py) | Section warping and small elastic contact models, N--mm--MPa. |
| [`util_tap01.py`](fabricacion/amarres/util_tap01.py) | Cotas del útil de estudio de TAP-01 que comparten la comprobación en Fusion y el cálculo de los brazos. |

## Distribución en planta

Almacenamiento preliminar, envolvente, encajes espaciales I/U y comercial, aparcamiento, muelles, PCI, bloque social y validación SUP-08.

| Script | Descripción |
| --- | --- |
| [`_encaje_iu_grafo.py`](distribucion_planta/_encaje_iu_grafo.py) | Construcción del grafo ortogonal multipuerto de pasillos y distancias Manhattan. |
| [`_encaje_iu_html.py`](distribucion_planta/_encaje_iu_html.py) | Generación SVG y HTML interactivo para el esquema general I/U y I-45/U-45. |
| [`calcular_almacenamiento_preliminar.py`](distribucion_planta/calcular_almacenamiento_preliminar.py) | Construye disposiciones selectivas de la reserva, sin certificar el encaje. |
| [`calcular_aparcamiento_operativo.py`](distribucion_planta/calcular_aparcamiento_operativo.py) | Demanda de aparcamiento, plazas PMR, itinerarios peatonales y recuento de plazas en plano. |
| [`cierre_parcela.py`](distribucion_planta/cierre_parcela.py) | Traza para el visor el cierre, la portería, los accesos desde calle París y las zonas verdes. |
| [`calcular_recorridos_a_pie.py`](distribucion_planta/calcular_recorridos_a_pie.py) | Sitio del operario de cada máquina y camino a pie más corto entre todos. |
| [`calcular_encaje_comercial.py`](distribucion_planta/calcular_encaje_comercial.py) | Redibujo comercial compactado en paridad de I-45-COM y U-45-COM sobre el programa común 5N/5N. |
| [`calcular_encaje_espacial_iu.py`](distribucion_planta/calcular_encaje_espacial_iu.py) | Programa espacial de tres familias, contraste geométrico I/U y distancias O-D. |
| [`calcular_envolvente_planta_preliminar.py`](distribucion_planta/calcular_envolvente_planta_preliminar.py) | Suma reservas conceptuales por función sin convertirlas en aptitud acreditada. |
| [`comprobar_jornada_muelles.py`](distribucion_planta/comprobar_jornada_muelles.py) | Contrasta las citas y la espera del día punta. |
| [`comprobar_carga_horno.py`](distribucion_planta/comprobar_carga_horno.py) | Encaje de la contrapesada que carga el carro de los hornos de revenido. |
| [`comprobar_medios_carga.py`](distribucion_planta/comprobar_medios_carga.py) | Encaje de los pórticos, las plumas ligeras y los soportes de piezas en la zona de cada puesto. |
| [`comprobar_maniobras.py`](distribucion_planta/comprobar_maniobras.py) | Comprobación parcial de maniobras y esperas. |
| [`etiquetas_planos_planta.py`](distribucion_planta/etiquetas_planos_planta.py) | Nombres de uso para los planos de distribución de planta. |
| [`medir_giros_pci.py`](distribucion_planta/medir_giros_pci.py) | Mide el vial PCI dibujado con las esperas ocupadas. |
| [`planos_bloque_social.py`](distribucion_planta/planos_bloque_social.py) | Vistas por nivel del programa de oficinas y servicios al personal. |
| [`validar_sup08.py`](distribucion_planta/validar_sup08.py) | Valida SUP-08 (2.400 m², 108 plazas/turno), los núcleos de taller y los aseos accesibles del edificio |
| [`balancear_superficies_sup08.py`](distribucion_planta/balancear_superficies_sup08.py) | Balance preliminar de superficies de SUP-08 PB con la plantilla ampliada; salida JSON. |
| [`comprobar_reservas.py`](distribucion_planta/comprobar_reservas.py) | Polígonos libres para apartaderos, cargadores y rescate. |
| [`conciliar_presencia_nomina.py`](distribucion_planta/conciliar_presencia_nomina.py) | Concilia la nómina de taller, estructura, mandos y manutención con la presencia por turno. |
| [`contrastar_presencia.py`](distribucion_planta/contrastar_presencia.py) | Contraste preliminar de presencia, relevo y capacidad de SUP-08; salida JSON sin guardar. |
| [`cribar_rutas_compartidas.py`](distribucion_planta/cribar_rutas_compartidas.py) | Cribado espacial y de coincidencia de rutas, no simulación dinámica. |
| [`dimensionar_servicios_personal.py`](distribucion_planta/dimensionar_servicios_personal.py) | Dimensiona comedor, vestuarios, aparcamiento y recepción de SUP-08 sin ampliar la envolvente. |
| [`replantear_muelles.py`](distribucion_planta/replantear_muelles.py) | Replanteo en suelo de OP-IN y OP-OUT: acopios, vacíos, inspección y paso peatonal. |
| [`simular_trafico.py`](distribucion_planta/simular_trafico.py) | Tráfico dinámico: paso alterno, cruces, portapiezas, relevos peatonales y auxiliares. |
| [`valorar_equipamiento_sup08.py`](distribucion_planta/valorar_equipamiento_sup08.py) | Valora el equipamiento que la plantilla ampliada añade a la dotación existente de SUP-08. |

## Plantilla y atención humana

Carga humana, método humano (SUP-03), catálogo de fases de atención, cobertura conservadora y contrastes de personal.

| Script | Descripción |
| --- | --- |
| [`analizar_metodo_humano_sup03.py`](plantilla/analizar_metodo_humano_sup03.py) | Desglosa el método humano (controles, reglajes, OP-20) y la carga de SUP-03. |
| [`catalogar_fases_atencion.py`](plantilla/catalogar_fases_atencion.py) | Publica las fases de atención del estudio en el almacén canónico. |
| [`contrastar_fases_atencion.py`](plantilla/contrastar_fases_atencion.py) | Contraste determinista de la atención del catálogo frente a H-RES-01. |
| [`dimensionar_cobertura.py`](plantilla/dimensionar_cobertura.py) | Publica una cobertura conservadora ejecutable, separada de carga humana. |
| [`dimensionar_plantilla.py`](plantilla/dimensionar_plantilla.py) | Calcula cotas de carga humana y una entrada incompleta, nunca una dotación. |
| [`cobertura_turno.py`](plantilla/cobertura_turno.py) | Dotación por turno del reparto e indirectos, viaje medio de los mantenedores y plan de preventivo. |
| [`colas_almacen.py`](plantilla/colas_almacen.py) | DES de las retráctiles tripuladas de ENT y PT con pausas, relevos, averías, prioridades y buffer P&D. |
| [`comprobar_mandos.py`](plantilla/comprobar_mandos.py) | Contraste anual orientativo de mandos sobre el calendario de referencia. |
| [`conciliar_estructura.py`](plantilla/conciliar_estructura.py) | Concilia relevistas, mandos y estructura; emite JSON sin guardar resultados. |
| [`contrastar_conductores_residuales.py`](plantilla/contrastar_conductores_residuales.py) | Compara dos y tres conductores residuales por turno sobre la jornada de muelles. |
| [`costes_manutencion.py`](plantilla/costes_manutencion.py) | Comparación parcial de dotaciones y costes de manutención. |
| [`cuadrante_anual.py`](plantilla/cuadrante_anual.py) | Cuadrante anual por rol y asignación nominativa día a día. |
| [`cubrir_huecos_relevistas.py`](plantilla/cubrir_huecos_relevistas.py) | Cubre los huecos de relevista con reserva propia o habilitaciones cruzadas y prueba ausencias fuera del modelo. |
| [`dimensionar_relevistas.py`](plantilla/dimensionar_relevistas.py) | Secuencia de relevos de pausa y cuadrante adicional por competencia. |
| [`estructura_ingenieria.py`](plantilla/estructura_ingenieria.py) | Estimación exploratoria de la carga de ingeniería, salida JSON. |
| [`estructura_servicios.py`](plantilla/estructura_servicios.py) | Estimación de dirección y servicios; salida JSON sin modificar el almacén. |
| [`programacion_turnos.py`](plantilla/programacion_turnos.py) | Programación nominativa día a día (persona × fecha × turno) y polivalencia. |
| [`reparto.py`](plantilla/reparto.py) | Puestos directos por turno del diseño con buffers finitos. |
| [`servicio_manutencion.py`](plantilla/servicio_manutencion.py) | Contrasta demanda de almacén y servicio residual con resultados existentes. |

## Simulación y contrastes operativos

Campañas deterministas y estocásticas, manutención, piloto integrado y contrastes DES. Todas usan el
motor en C++ de [`src/simulador/`](../src/simulador/motor.py), que se compila solo la primera vez que se usa.
La configuración de la planta está en [`planta.py`](../src/simulador/planta.py) y la
distribución elegida se lee con [`distribucion_elegida.py`](../src/distribucion_elegida.py).

| Script | Descripción |
| --- | --- |
| [`cerrar_capacidad.py`](simulacion/cerrar_capacidad.py) | Cierre de capacidad: balance anual con la pérdida de transición nominal y cota estática por recurso. |
| [`ensayar_fiabilidad_plazo_cobertura_continua.py`](simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py) | Campaña de fiabilidad anual 95/95 en cobertura continua (caso base, 59 semillas nominales, diagnóstico de cola y bandas de robustez). |
| [`ensayar_parque_minimo.py`](simulacion/ensayar_parque_minimo.py) | Ensaya la planta con una máquina menos en cada etapa productiva: cota estática, saturación y año más ajustado. |
| [`contrastar_continuidad_fabricacion.py`](simulacion/contrastar_continuidad_fabricacion.py) | Compara caudal, inventario y recuperación de las tres rutas en I-45. |
| [`corte_anual.py`](simulacion/corte_anual.py) | Corte anual con cupos exactos: riesgo conjunto de rechazo y plazo, entrega, existencias y ocupación a las 5.640 h. |
| [`contrastar_disponibilidad_estocastica.py`](simulacion/contrastar_disponibilidad_estocastica.py) | Contraste Monte Carlo sobre reloj nominal (66,908 s/entrada) con LeyFallo operativa. |
| [`contrastar_flujo_culata.py`](simulacion/contrastar_flujo_culata.py) | Cunas del circuito cerrado entre los tres amarres de CUL-01 con una parada en CUL-A. |
| [`contrastar_manutencion_comercial_iu.py`](simulacion/contrastar_manutencion_comercial_iu.py) | Contraste de continuidad y manutención. |
| [`dimensionar_muelles_des.py`](simulacion/dimensionar_muelles_des.py) | Compara dotaciones de muelles, espera y resiliencia en la playa oeste. |
| [`contrastar_parada_cul_a.py`](simulacion/contrastar_parada_cul_a.py) | Compara los parques de CUL-01 ante una misma parada puntual de CUL-A. |
| [`contrastar_tornos_op20.py`](simulacion/contrastar_tornos_op20.py) | Compara uno y dos tornos de OP-20 con el mismo parque y traslado nulo. |
| [`dimensionar_intralogistica.py`](simulacion/dimensionar_intralogistica.py) | Dimensiona y verifica por DES la flota AGV/AMR (5 subflotas 5N/taller), reserva física N+1 y operación tripulada residual. |
| [`paralelo.py`](simulacion/paralelo.py) | Procesos en paralelo para los cálculos largos, solo en los núcleos de rendimiento. |
| [`piloto_integrado.py`](simulacion/piloto_integrado.py) | Piloto DES con turnos, manutención, retención de tapa y liberación de auditorías. |
| [`simular_reparto_local_culata.py`](simulacion/simular_reparto_local_culata.py) | Simulación determinista del reparto local de culata en CUL-01 (I-45 y U-45). |
| [`calcular_leyes_averia.py`](simulacion/calcular_leyes_averia.py) | Leyes de avería por tipo, rutinaria o mayor, de cada máquina y de los vehículos. |
| [`comprobar_contingencias_98_y_op20.py`](simulacion/comprobar_contingencias_98_y_op20.py) | Comprobación reproducible de las contingencias al 98 % (punto 9) y doble avería OP-20 (punto 10). |
| [`comprobar_entregas_cliente.py`](simulacion/comprobar_entregas_cliente.py) | Entregas cita a cita: saldo de terminado, stock inicial y ocupación de ALM-PT. |
| [`comprobar_reposicion.py`](simulacion/comprobar_reposicion.py) | Balance de bastidores de preforma en ALM-ENT con citas, muelles y cola real. |
| [`comprobar_salvaguardas_retractiles.py`](simulacion/comprobar_salvaguardas_retractiles.py) | Salvaguardas del reparto `1+3` de retráctiles: respaldo cruzado de ALM-ENT y cortes sin camiones. |
| [`ensayar_ausencias.py`](simulacion/ensayar_ausencias.py) | Mide la tolerancia a bajas simultáneas por grupo y zona. |
| [`ensayar_averias_por_tipo.py`](simulacion/ensayar_averias_por_tipo.py) | Años con averías rutinarias y mayores, y averías de los vehículos, en la escala homogénea y estrés. |
| [`ensayar_capacidad_reparto.py`](simulacion/ensayar_capacidad_reparto.py) | Capacidad del taller saturado con el reparto adoptado, con y sin bajas. |
| [`ensayar_cargadores_puestos_fijos.py`](simulacion/ensayar_cargadores_puestos_fijos.py) | Cargadores por subflota y una persona fija en `OP-90` y en `OP-100`, por separado y juntos. |
| [`ensayar_intralogistica_agv_anual.py`](simulacion/ensayar_intralogistica_agv_anual.py) | Flota de aluminio y sensibilidades de intralogística AGV/AMR en el motor anual. |
| [`ensayar_personal_ciguenal.py`](simulacion/ensayar_personal_ciguenal.py) | Personal de cigüeñal: repartos 5+2, 4+3 y 5+3, bajas y relevos. |
| [`ensayar_plazo_ausencias.py`](simulacion/ensayar_plazo_ausencias.py) | Repite el plazo anual con bajas largas o de causa común. |
| [`ensayar_prueba_conjunta.py`](simulacion/ensayar_prueba_conjunta.py) | Prueba conjunta: tres repartos de cigüeñal y cuatro emergencias, 22 años simulados. |
| [`ensayar_averias_y_preventivo.py`](simulacion/ensayar_averias_y_preventivo.py) | Averías largas, preventivo y retrabajo: lista cerrada de 21 años simulados. |
| [`ensayar_respaldos_planta_peor.py`](simulacion/ensayar_respaldos_planta_peor.py) | Planta peor (`A980_ZF`) con reparaciones más cortas. |
| [`evaluar_parada_semanal.py`](simulacion/evaluar_parada_semanal.py) | Coste de las paradas de fin de semana y festivos (antelación de OP-70 y límite). |
| [`evaluar_traslado_vacios_alm_pt.py`](simulacion/evaluar_traslado_vacios_alm_pt.py) | Traslado de los vacíos de terminado de ALM-ENT a ALM-PT: preformas, inmovilizado y retráctiles. |
| [`planificar_respuesta_averias.py`](simulacion/planificar_respuesta_averias.py) | Horas que puede perder `OP-20` o `TAP-03` en una avería y tiempos límite de cada respaldo. |
| [`validar_plazo_cobertura_continua.py`](simulacion/validar_plazo_cobertura_continua.py) | Contrasta el plazo anual con cobertura continua y las semillas de referencia. |
| [`validar_plazo_reparto.py`](simulacion/validar_plazo_reparto.py) | Un año de la planta elegida, con sus bajas, y su margen de plazo y de almacén. |

### Paquete `simulacion_determinista/`

| Módulo | Descripción |
| --- | --- |
| [`simulacion_determinista.py`](simulacion/simulacion_determinista/simulacion_determinista.py) | Simulación determinista de las rutas de culata, tapa y cigüeñal. |

### Paquete `simulacion_estocastica/`

| Módulo | Descripción |
| --- | --- |
| [`__init__.py`](simulacion/simulacion_estocastica/__init__.py) | Simulación estocástica de eventos discretos. |
| [`campana.py`](simulacion/simulacion_estocastica/campana.py) | Ventana Montecarlo del caso de referencia. |
| [`escenarios.py`](simulacion/simulacion_estocastica/escenarios.py) | Escenarios de la simulación estocástica. |
| [`experimentos.py`](simulacion/simulacion_estocastica/experimentos.py) | Réplicas independientes con semilla común. |
| [`muestreo.py`](simulacion/simulacion_estocastica/muestreo.py) | Muestreo reproducible con ``numpy.random.Generator``. |
| [`personal_planta.py`](simulacion/simulacion_estocastica/personal_planta.py) | Reserva de personal por ciclo completo y personas necesarias para cubrirla. |
| [`resultados.py`](simulacion/simulacion_estocastica/resultados.py) | Agregados entre réplicas y lectura de la recuperación. |
| [`ventanas.py`](simulacion/simulacion_estocastica/ventanas.py) | Cortes por tiempo sobre el takt nominal y resúmenes por ventanas y bloques. |
