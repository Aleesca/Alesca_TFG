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
| [`definicion_piezas/`](definicion_piezas/) | Derivación de fichas técnicas, registro de requisitos y capturas CAD, y diagramas vectoriales de culata, tapa y cigüeñal. |
| [`definicion_piezas/fusion/`](definicion_piezas/fusion/) | Scripts ejecutables dentro de Autodesk Fusion MCP (requieren acceso al documento CAD correspondiente). |
| [`fabricacion/`](fabricacion/) | Programa de producción, preformas, costes, rutas, tiempos de ciclo, balance, vistas y validación de fabricación. |
| [`fabricacion/amarres/`](fabricacion/amarres/) | Cálculos de amarres, mecánica estructural, rigidez y preparación/validación de mallas FEM en CalculiX. |
| [`distribucion_planta/`](distribucion_planta/) | Almacenamiento preliminar, envolvente, encajes espaciales I/U y U-45 comercial, aparcamiento, muelles, PCI, bloque social y validación SUP-08. |
| [`plantilla/`](plantilla/) | Carga humana, método humano (SUP-03), catálogo de fases de atención, cobertura conservadora y contrastes de personal. |
| [`simulacion/`](simulacion/) | Motores determinista y estocástico (`simulacion_determinista/`, `simulacion_estocastica/`), manutención, piloto integrado U-45 y contrastes DES. |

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
| [`_comun.py`](infra/_comun.py) | Utilidades compartidas de rutas, huellas, serialización y lectura STEP/Fusion. |
| [`almacen_datos.py`](infra/almacen_datos.py) | Persistencia canónica tipada; las rutas .json son identificadores lógicos. |
| [`auditar_documentacion.py`](infra/auditar_documentacion.py) | Print Python docstrings under src and scripts and fail if any are empty. |
| [`buscar_contexto.py`](infra/buscar_contexto.py) | Consultas acotadas sobre el almacén SQLite canónico de data/results. |
| [`consultar_json.py`](infra/consultar_json.py) | Consulta exacta del piloto de emplazamiento; contrato en SPEC-003. |
| [`fuentes_externas.py`](infra/fuentes_externas.py) | Localiza los PDF de origen retirados de Git en el almacén externo. |
| [`gestionar_datos.py`](infra/gestionar_datos.py) | Administra el almacén canónico sin volcar sus documentos al contexto. |
| [`gestionar_fuentes.py`](infra/gestionar_fuentes.py) | Recepción de PDF externos y sincronización explícita con NotebookLM. |

## Emplazamiento

Evaluación multicriterio (AHP y ponderación directa), precios, calendarios, indicadores, encajes finalistas y maniobras de parcela.

| Script | Descripción |
| --- | --- |
| [`actualizar_indicadores_reunion.py`](emplazamiento/actualizar_indicadores_reunion.py) | Aplica las rubricas de humedad, seguridad provincial y apoyo a implantacion. |
| [`actualizar_precios_emplazamiento.py`](emplazamiento/actualizar_precios_emplazamiento.py) | Incorpora precios de referencia documentados a las notas de suelo. |
| [`calcular_ahp_criterios.py`](emplazamiento/calcular_ahp_criterios.py) | Recalcula los pesos AHP y sincroniza sus entradas activas. |
| [`calcular_calendario_emplazamiento.py`](emplazamiento/calcular_calendario_emplazamiento.py) | Count nominal opening days for one year of site calendars. |
| [`calcular_encajes_finalistas.py`](emplazamiento/calcular_encajes_finalistas.py) | Implantaciones activas; comprueba polígonos, no operación industrial. |
| [`calcular_indicadores_emplazamiento.py`](emplazamiento/calcular_indicadores_emplazamiento.py) | Indicadores geograficos reproducibles del subconjunto con datos propios. |
| [`calcular_maniobras_preliminares.py`](emplazamiento/calcular_maniobras_preliminares.py) | Barridos cinemáticos 2D para maniobras de acceso de estudio. |
| [`calcular_ponderaciones_emplazamiento.py`](emplazamiento/calcular_ponderaciones_emplazamiento.py) | Trasladar las prioridades del autor a los indicadores, sin juicios AHP. |
| [`calcular_sensibilidad_ahp.py`](emplazamiento/calcular_sensibilidad_ahp.py) | Sensibilidad de quince pesos y logística bajo el alcance declarado. |
| [`cribar_plantilla_gml.py`](emplazamiento/cribar_plantilla_gml.py) | Criba un GML catastral contra las plantillas exteriores de U-45-COM. |
| [`diagnosticar_maniobras_implantaciones.py`](emplazamiento/diagnosticar_maniobras_implantaciones.py) | Barridos completos hipotéticos para maniobras de carga en finalistas. |
| [`evaluar_comparacion_emplazamientos.py`](emplazamiento/evaluar_comparacion_emplazamientos.py) | Balance de quince criterios de puntuación directa con incertidumbre conservada. |
| [`medir_cad_emplazamiento.py`](emplazamiento/medir_cad_emplazamiento.py) | Measure one named solid in a STEP file without changing the file. |

## Definición de piezas

Derivación de fichas técnicas, registro de requisitos y capturas CAD, y diagramas vectoriales de culata, tapa y cigüeñal.

| Script | Descripción |
| --- | --- |
| [`derivar_definicion_piezas.py`](definicion_piezas/derivar_definicion_piezas.py) | Deriva las magnitudes de las fichas a partir de la inspección MCP de Fusion. |
| [`registrar_apoyo_central.py`](definicion_piezas/registrar_apoyo_central.py) | Registra la captura de evaluar_apoyo_central_fusion en el almacén. |
| [`registrar_apoyos_ciguenal.py`](definicion_piezas/registrar_apoyos_ciguenal.py) | Registra la captura de evaluar_apoyos_ciguenal_fusion en el almacén. |
| [`registrar_broca_brida.py`](definicion_piezas/registrar_broca_brida.py) | Registra la captura de evaluar_broca_brida_fusion en el almacén. |
| [`registrar_cobertura_requisitos_ciguenal.py`](definicion_piezas/registrar_cobertura_requisitos_ciguenal.py) | Verifica la cobertura de las 176 caras y registra los requisitos nominales de estudio del cigüeñal. |
| [`registrar_cobertura_requisitos_cylinder_head.py`](definicion_piezas/registrar_cobertura_requisitos_cylinder_head.py) | Verifica cobertura 817/817 de caras, reservas PF-CUL-J, ligamentos, aristas y acceso CAD de la culata. |
| [`registrar_cobertura_requisitos_tapa.py`](definicion_piezas/registrar_cobertura_requisitos_tapa.py) | Verifica cobertura 143/143 de caras, ligamentos, barrido 2D de junta y requisitos completos de la tapa. |
| [`registrar_concesion_galerias_ciguenal.py`](definicion_piezas/registrar_concesion_galerias_ciguenal.py) | Registra la verificación Fusion de la concesión de galerías CIG-5 en el almacén canónico. |
| [`registrar_galerias_ciguenal.py`](definicion_piezas/registrar_galerias_ciguenal.py) | Registra en el almacén una captura de medir_galerias_ciguenal_fusion. |
| [`registrar_induccion_ciguenal.py`](definicion_piezas/registrar_induccion_ciguenal.py) | Registra la especificación nominal de estudio de inducción del cigüeñal. |
| [`registrar_inspeccion_ciguenal.py`](definicion_piezas/registrar_inspeccion_ciguenal.py) | Registra la salida JSON temporal de inspeccionar_ciguenal_fusion en SQLite. |
| [`registrar_requisitos_brida_ciguenal.py`](definicion_piezas/registrar_requisitos_brida_ciguenal.py) | Registra requisitos geométricos de estudio de los agujeros de brida. |
| [`registrar_requisitos_ciguenal.py`](definicion_piezas/registrar_requisitos_ciguenal.py) | Registra hipótesis de estudio para el acabado de apoyos y muñequillas. |
| [`registrar_reserva_nariz.py`](definicion_piezas/registrar_reserva_nariz.py) | Registra en el almacén la captura de medir_reserva_nariz_fusion. |
| [`registrar_reservas_hombros.py`](definicion_piezas/registrar_reservas_hombros.py) | Registra la captura de evaluar_reservas_hombros_fusion en el almacén. |
| [`registrar_rincon_nariz.py`](definicion_piezas/registrar_rincon_nariz.py) | Registra la captura de evaluar_rincon_nariz_fusion en el almacén. |
| [`registrar_secuencia_pistas.py`](definicion_piezas/registrar_secuencia_pistas.py) | Registra la captura de evaluar_secuencia_pistas_fusion en el almacén. |
| [`registrar_taladros_brida.py`](definicion_piezas/registrar_taladros_brida.py) | Registra la captura de evaluar_taladros_brida_fusion en el almacén. |
| [`registrar_util_tap01.py`](definicion_piezas/registrar_util_tap01.py) | Comprueba y registra la captura de evaluar_util_tap01_fusion. |
| [`registrar_zonas_dificiles_ciguenal.py`](definicion_piezas/registrar_zonas_dificiles_ciguenal.py) | Registra las comprobaciones Fusion de zonas difíciles y acuerdos R1,5 del cigüeñal. |
| [`representar_caracteristicas_piezas.py`](definicion_piezas/representar_caracteristicas_piezas.py) | Compone diagramas SVG con vistas de Fusion y rótulos vectoriales. |
| [`representar_radios_culata.py`](definicion_piezas/representar_radios_culata.py) | Sección radial acotada del nominal medido en Fusion; salida SVG vectorial. |

## Definición de piezas — Capturas en Autodesk Fusion (`fusion/`)

Scripts ejecutables dentro de Autodesk Fusion MCP (requieren acceso al documento CAD correspondiente).

| Script | Descripción |
| --- | --- |
| [`evaluar_apoyo_central_fusion.py`](definicion_piezas/fusion/evaluar_apoyo_central_fusion.py) | Apoyo ideal F139 antes y después de un desbaste geométrico en Fusion MCP. |
| [`evaluar_apoyos_ciguenal_fusion.py`](definicion_piezas/fusion/evaluar_apoyos_ciguenal_fusion.py) | Mide dos envolventes anulares ideales frente a la preforma en Fusion MCP. |
| [`evaluar_broca_brida_fusion.py`](definicion_piezas/fusion/evaluar_broca_brida_fusion.py) | Comprueba una broca y un portabroca supuesto en diez ejes de brida. |
| [`evaluar_concesion_galerias_ciguenal_fusion.py`](definicion_piezas/fusion/evaluar_concesion_galerias_ciguenal_fusion.py) | Evalúa en Fusion (readOnly=true) la frontera geométrica de galerías CIG-5: |
| [`evaluar_reservas_hombros_fusion.py`](definicion_piezas/fusion/evaluar_reservas_hombros_fusion.py) | Compara una preforma nominal con adiciones anulares temporales en Fusion. |
| [`evaluar_rincon_nariz_fusion.py`](definicion_piezas/fusion/evaluar_rincon_nariz_fusion.py) | Intersección de una herramienta ideal estática en el rincón de la nariz. |
| [`evaluar_secuencia_pistas_fusion.py`](definicion_piezas/fusion/evaluar_secuencia_pistas_fusion.py) | Comprueba tres pistas axiales y transferencias ideales en Fusion MCP. |
| [`evaluar_taladros_brida_fusion.py`](definicion_piezas/fusion/evaluar_taladros_brida_fusion.py) | Compara diez cilindros ideales Ø10 con el acabado y la preforma en Fusion. |
| [`evaluar_util_tap01_fusion.py`](definicion_piezas/fusion/evaluar_util_tap01_fusion.py) | Holguras del útil de estudio de TAP-01 frente al barrido continuo, retiradas y montaje en Fusion MCP. |
| [`evaluar_zonas_dificiles_ciguenal_fusion.py`](definicion_piezas/fusion/evaluar_zonas_dificiles_ciguenal_fusion.py) | Comprueba en Fusion (readOnly=true) los puntos difíciles (Intención 3 y 5): |
| [`inspeccionar_ciguenal_fusion.py`](definicion_piezas/fusion/inspeccionar_ciguenal_fusion.py) | Lectura en Fusion MCP: identidad de caras y geometría exterior relevante. |
| [`medir_galerias_ciguenal_fusion.py`](definicion_piezas/fusion/medir_galerias_ciguenal_fusion.py) | Inspección de galerías en Fusion MCP, sin modificar el documento. |
| [`medir_reserva_nariz_fusion.py`](definicion_piezas/fusion/medir_reserva_nariz_fusion.py) | Muestrea reservas normales de cono y hombro en Fusion MCP. |

## Fabricación y producción

Programa de producción, preformas, costes, rutas, tiempos de ciclo, balance, vistas y validación de fabricación.

| Script | Descripción |
| --- | --- |
| [`acotar_distancia_geometrica.py`](fabricacion/acotar_distancia_geometrica.py) | Propaga cotas geométricas justificadas; no mide CAD ni estima U. |
| [`calcular_balance_tapa.py`](fabricacion/calcular_balance_tapa.py) | Límites de capacidad de la tapa; no sustituye el ciclo pendiente de CAM. |
| [`calcular_cadencia_objetivo.py`](fabricacion/calcular_cadencia_objetivo.py) | Deriva la cadencia de referencia desde volumen y calendario declarados. |
| [`calcular_ciclo_tapa.py`](fabricacion/calcular_ciclo_tapa.py) | Trayectoria funcional de estudio; no programa NC ni simulación de conjunto. |
| [`calcular_costes_complementarios.py`](fabricacion/calcular_costes_complementarios.py) | Estima garita, formación, recambios, herramienta, retirada de baños, calibración y energía no valorados en el cierre. |
| [`calcular_costes_consolidados.py`](fabricacion/calcular_costes_consolidados.py) | Consolida los costes anuales de fabricación (V300000, U-45 comercial), la subactividad y las incertidumbres críticas. |
| [`calcular_costes_preformas.py`](fabricacion/calcular_costes_preformas.py) | Registra las referencias de metal base y el estado pendiente de estimación Nivel 3 de preformas (V300000). |
| [`calcular_costes_emplazamiento_nave.py`](fabricacion/calcular_costes_emplazamiento_nave.py) | Estima el coste del suelo y la nave. |
| [`calcular_costes_estanterias_manutencion.py`](fabricacion/calcular_costes_estanterias_manutencion.py) | Estima el coste de las estanterías y los equipos de manutención. |
| [`calcular_costes_laboral.py`](fabricacion/calcular_costes_laboral.py) | Estima el coste laboral por perfil y escenario de dotación. |
| [`calcular_costes_maquinaria_cnc.py`](fabricacion/calcular_costes_maquinaria_cnc.py) | Estima la inversión del parque CNC general. |
| [`calcular_escenarios_produccion.py`](fabricacion/calcular_escenarios_produccion.py) | Separa volumen, recursos y superficie con las mismas hipotesis por alternativa. |
| [`calcular_estudio_fabricacion.py`](fabricacion/calcular_estudio_fabricacion.py) | Cálculos de estudio, sin accionar Fusion ni atribuir ensayos a piezas. |
| [`calcular_ocupacion_lavado.py`](fabricacion/calcular_ocupacion_lavado.py) | Distingue residencia y ocupación específica de los lavados propuestos. |
| [`calcular_produccion_preliminar.py`](fabricacion/calcular_produccion_preliminar.py) | Balance inverso de capacidad y referencias espaciales por bloque de proceso. |
| [`calcular_recuento_puestos.py`](fabricacion/calcular_recuento_puestos.py) | Recuento nominal por puesto, sin adoptar capacidad industrial ni superficies. |
| [`calcular_referencia_fuerza_planeado.py`](fabricacion/calcular_referencia_fuerza_planeado.py) | Convierte el par medio de dos consultas ToolGuide en fuerza tangencial. |
| [`calcular_reserva_cierre.py`](fabricacion/calcular_reserva_cierre.py) | Compare finished-product storage under explicit delivery-calendar assumptions. |
| [`calcular_reservas_ciguenal.py`](fabricacion/calcular_reservas_ciguenal.py) | Presupuesta las reservas nominales completas de estudio del cigüeñal. |
| [`calcular_reservas_tapa.py`](fabricacion/calcular_reservas_tapa.py) | Presupuesta las reservas nominales y el marco ISO 8062-3 de la tapa de culata. |
| [`calcular_ruta_ciguenal.py`](fabricacion/calcular_ruta_ciguenal.py) | Calcula tiempos, ocupación de recursos, equivalentes de operario, residencia, |
| [`calcular_ruta_completa.py`](fabricacion/calcular_ruta_completa.py) | Escenario de ruta: corte, auxiliares, residencia y ocupación separados. |
| [`calcular_taladrado_brida_ciguenal.py`](fabricacion/calcular_taladrado_brida_ciguenal.py) | Calcula el tiempo axial básico de los diez taladros de la brida. |
| [`calcular_tiempos_cajas.py`](fabricacion/calcular_tiempos_cajas.py) | Estima solo el corte helicoidal y perfilado de las ocho cajas de culata. |
| [`comprobar_compatibilidad_fabricacion.py`](fabricacion/comprobar_compatibilidad_fabricacion.py) | Márgenes de `TAP-01` y envolventes de tapa, culata, cigüeñal y cabina para cerrar la compatibilidad de fabricación. |
| [`derivar_preformas_fabricabilidad.py`](fabricacion/derivar_preformas_fabricabilidad.py) | Resume la revisión de preformas; no genera sólidos ni valores de stock. |
| [`fijar_programa_produccion.py`](fabricacion/fijar_programa_produccion.py) | Programa de 300000 buenas y rendimiento de diseño extrapolado de Toyota. |
| [`modelo_rechazo_produccion.py`](fabricacion/modelo_rechazo_produccion.py) | Extrapolación binomial del recuento Toyota; sin dependencias estadísticas. |
| [`validar_fabricacion_tapa.py`](fabricacion/validar_fabricacion_tapa.py) | Comprobaciones digitales y límites pendientes de la ruta de tapa. |
| [`verificar_suministro_preformas.py`](fabricacion/verificar_suministro_preformas.py) | Deriva reservas y controles nominales de recepción, sin declarar lotes conformes. |
| [`vista_balance_fabricacion.py`](fabricacion/vista_balance_fabricacion.py) | Compara cargas existentes con el parque condicionado, sin crear otro registro. |
| [`vista_entradas_fabricacion.py`](fabricacion/vista_entradas_fabricacion.py) | Vista de operaciones y preparaciones desde los resultados canónicos. |

## Fabricación — Amarres, mecánica y CalculiX (`amarres/`)

Cálculos de amarres, mecánica estructural, rigidez y preparación/validación de mallas FEM en CalculiX.

| Script | Descripción |
| --- | --- |
| [`calcular_amarres_estudio.py`](fabricacion/amarres/calcular_amarres_estudio.py) | Equilibrio unilateral de los seis contactos nominales comprobados en Fusion. |
| [`calcular_amarres_tapa_culata.py`](fabricacion/amarres/calcular_amarres_tapa_culata.py) | Equilibrio de precarga y huellas de la tapa de culata. |
| [`calcular_deformacion_util_cul_02.py`](fabricacion/amarres/calcular_deformacion_util_cul_02.py) | Prepara y resuelve la precarga de UTIL-CUL-02 con las mallas exportadas. |
| [`calcular_mecanica_ciguenal.py`](fabricacion/amarres/calcular_mecanica_ciguenal.py) | Cálculos mecánicos conservadores de estudio (sin FEM) para el cigüeñal: |
| [`calcular_mecanica_tapa.py`](fabricacion/amarres/calcular_mecanica_tapa.py) | Calcula fuerzas de corte, equilibrios, holguras B/XB, flecha OCCT y revisión estabilizada de la tapa. |
| [`calcular_rigidez_amarres.py`](fabricacion/amarres/calcular_rigidez_amarres.py) | Stiffness of the study fixtures and the measured part sections. |
| [`mecanica_conjunto_amarres.py`](fabricacion/amarres/mecanica_conjunto_amarres.py) | Coupled section-beam model and construction checks for the study fixtures. |
| [`mecanica_secciones_amarres.py`](fabricacion/amarres/mecanica_secciones_amarres.py) | Section warping and small elastic contact models, N--mm--MPa. |
| [`preparar_corte_util_cul_02.py`](fabricacion/amarres/preparar_corte_util_cul_02.py) | Resultantes de corte conservativas para dos repartos de estudio de UTIL-CUL-02. |
| [`preparar_mallas_calculix.py`](fabricacion/amarres/preparar_mallas_calculix.py) | Audita las dos mallas Tet10 exportadas y prepara su geometría para CalculiX. |
| [`resumir_deformacion_util_cul_02.py`](fabricacion/amarres/resumir_deformacion_util_cul_02.py) | Resume los intentos reales de CalculiX; no convierte una entrada en resultado. |
| [`util_tap01.py`](fabricacion/amarres/util_tap01.py) | Cotas del útil de estudio de TAP-01 que comparten la comprobación en Fusion y el cálculo de los brazos. |
| [`validar_precarga_util_cul_02.py`](fabricacion/amarres/validar_precarga_util_cul_02.py) | Valida desplazamientos, equilibrio y compresión de una precarga CalculiX. |

## Distribución en planta

Almacenamiento preliminar, envolvente, encajes espaciales I/U y U-45 comercial, aparcamiento, muelles, PCI, bloque social y validación SUP-08.

| Script | Descripción |
| --- | --- |
| [`_encaje_iu_grafo.py`](distribucion_planta/_encaje_iu_grafo.py) | Construcción del grafo ortogonal multipuerto de pasillos y distancias Manhattan. |
| [`_encaje_iu_html.py`](distribucion_planta/_encaje_iu_html.py) | Generación SVG y HTML interactivo para el esquema general I/U y I-45/U-45. |
| [`calcular_almacenamiento_preliminar.py`](distribucion_planta/calcular_almacenamiento_preliminar.py) | Construye disposiciones selectivas de la reserva, sin certificar el encaje. |
| [`calcular_aparcamiento_operativo.py`](distribucion_planta/calcular_aparcamiento_operativo.py) | Calcula la demanda operativa de aparcamiento de U-45 comercial, plazas PMR |
| [`calcular_encaje_comercial.py`](distribucion_planta/calcular_encaje_comercial.py) | Redibujo comercial compactado en paridad de I-45-COM y U-45-COM sobre el programa común 5N/5N. |
| [`calcular_encaje_espacial_iu.py`](distribucion_planta/calcular_encaje_espacial_iu.py) | Programa espacial de tres familias, contraste geométrico I/U y distancias O-D. |
| [`calcular_envolvente_planta_preliminar.py`](distribucion_planta/calcular_envolvente_planta_preliminar.py) | Suma reservas conceptuales por función sin convertirlas en aptitud acreditada. |
| [`comprobar_jornada_muelles_u45.py`](distribucion_planta/comprobar_jornada_muelles_u45.py) | Contrasta las citas y la espera del día punta de U-45-COM. |
| [`comprobar_maniobras_u45.py`](distribucion_planta/comprobar_maniobras_u45.py) | Comprobación parcial de maniobras y esperas de U-45-COM. |
| [`etiquetas_planos_planta.py`](distribucion_planta/etiquetas_planos_planta.py) | Nombres de uso para los planos de distribución de planta. |
| [`medir_giros_pci.py`](distribucion_planta/medir_giros_pci.py) | Mide el vial PCI dibujado con las esperas ocupadas. |
| [`planos_bloque_social.py`](distribucion_planta/planos_bloque_social.py) | Vistas por nivel del programa de oficinas y servicios al personal. |
| [`validar_sup08.py`](distribucion_planta/validar_sup08.py) | Valida SUP-08 (2.400 m², 108 plazas/turno), los núcleos de taller y los aseos accesibles del edificio |

## Plantilla y atención humana

Carga humana, método humano (SUP-03), catálogo de fases de atención, cobertura conservadora y contrastes de personal.

| Script | Descripción |
| --- | --- |
| [`analizar_metodo_humano_sup03.py`](plantilla/analizar_metodo_humano_sup03.py) | Desglosa el método humano (controles, reglajes, OP-20) y la carga de SUP-03. |
| [`catalogar_fases_atencion.py`](plantilla/catalogar_fases_atencion.py) | Publica las fases de atención del estudio en el almacén canónico. |
| [`contrastar_fases_atencion.py`](plantilla/contrastar_fases_atencion.py) | Contraste determinista de la atención del catálogo frente a H-RES-01. |
| [`contrastar_personal_estocastico.py`](plantilla/contrastar_personal_estocastico.py) | Contraste estocástico de perfiles candidatos de personal (540 y 18.000 entradas). |
| [`dimensionar_cobertura.py`](plantilla/dimensionar_cobertura.py) | Publica una cobertura conservadora ejecutable, separada de carga humana. |
| [`dimensionar_plantilla.py`](plantilla/dimensionar_plantilla.py) | Calcula cotas de carga humana y una entrada incompleta, nunca una dotación. |
| [`simular_cobertura_turno_u45.py`](plantilla/simular_cobertura_turno_u45.py) | Simula la cobertura real por turno sobre U-45 comercial con desplazamientos, |

## Simulación y contrastes operativos

Motores determinista y estocástico (`simulacion_determinista/`, `simulacion_estocastica/`), manutención, piloto integrado U-45 y contrastes DES.

| Script | Descripción |
| --- | --- |
| [`cerrar_capacidad_u45.py`](simulacion/cerrar_capacidad_u45.py) | Cierre de capacidad de U-45-COM: balance anual con la pérdida de transición nominal y cota estática por recurso. |
| [`ensayar_parque_minimo_u45.py`](simulacion/ensayar_parque_minimo_u45.py) | Ensaya U-45 con una máquina menos en cada etapa productiva: cota estática, saturación y año más ajustado. |
| [`contrastar_continuidad_fabricacion.py`](simulacion/contrastar_continuidad_fabricacion.py) | Compara caudal, inventario y recuperación de las tres rutas en I-45. |
| [`dimensionar_ajuste_minimo_u45.py`](simulacion/dimensionar_ajuste_minimo_u45.py) | Corte anual DES con cupos exactos, riesgo conjunto de rechazo y plazo y menor refuerzo de cadencia y mantenimiento que entrega en 5.640 h. |
| [`contrastar_disponibilidad_estocastica.py`](simulacion/contrastar_disponibilidad_estocastica.py) | Contraste Monte Carlo sobre reloj nominal (66,908 s/entrada) con LeyFallo operativa. |
| [`contrastar_flujo_culata.py`](simulacion/contrastar_flujo_culata.py) | Contraste determinista de cunas finitas entre los tres amarres de CUL-01. |
| [`contrastar_manutencion_comercial_iu.py`](simulacion/contrastar_manutencion_comercial_iu.py) | Contraste de continuidad y manutención en U-45 comercial. |
| [`dimensionar_muelles_des_u45.py`](simulacion/dimensionar_muelles_des_u45.py) | Compara dotaciones de muelles, espera y resiliencia en la playa oeste de U-45. |
| [`contrastar_parada_cul_a.py`](simulacion/contrastar_parada_cul_a.py) | Compara los parques de CUL-01 ante una misma parada puntual de CUL-A. |
| [`contrastar_tornos_op20.py`](simulacion/contrastar_tornos_op20.py) | Compara uno y dos tornos de OP-20 con el mismo parque y traslado nulo. |
| [`dimensionar_intralogistica_u45.py`](simulacion/dimensionar_intralogistica_u45.py) | Dimensiona y verifica por DES la flota AGV/AMR (5 subflotas 5N/taller), reserva física N+1 y operación tripulada residual en U-45-COM. |
| [`motor_manutencion.py`](simulacion/motor_manutencion.py) | Manutención por cargas completas, con reservas de capacidad y retorno vacío. |
| [`piloto_integrado_u45.py`](simulacion/piloto_integrado_u45.py) | Piloto DES de U-45-COM con turnos, manutención y liberación de auditorías. |
| [`registrar_fuentes_metricas.py`](simulacion/registrar_fuentes_metricas.py) | Registra en SQLite las fuentes normativas y empíricas sobre disponibilidad, OEE y DES. |
| [`simular_reparto_local_culata.py`](simulacion/simular_reparto_local_culata.py) | Simulación determinista del reparto local de culata en CUL-01 (I-45 y U-45). |

### Paquete `simulacion_determinista/`

| Módulo | Descripción |
| --- | --- |
| [`simulacion_determinista.py`](simulacion/simulacion_determinista/simulacion_determinista.py) | Simulación determinista de las rutas de culata, tapa y cigüeñal. |

### Paquete `simulacion_estocastica/`

| Módulo | Descripción |
| --- | --- |
| [`__init__.py`](simulacion/simulacion_estocastica/__init__.py) | Simulación estocástica de eventos discretos, junto al motor determinista. |
| [`__main__.py`](simulacion/simulacion_estocastica/__main__.py) | Punto de entrada: ``python -m simulacion_estocastica``. |
| [`campana.py`](simulacion/simulacion_estocastica/campana.py) | Ventana Montecarlo del caso de referencia. |
| [`escenarios.py`](simulacion/simulacion_estocastica/escenarios.py) | Escenarios de la simulación estocástica. |
| [`experimentos.py`](simulacion/simulacion_estocastica/experimentos.py) | Réplicas con semilla común y una línea sintética de contraste. |
| [`motor.py`](simulacion/simulacion_estocastica/motor.py) | Capa estocástica sobre el motor determinista. |
| [`muestreo.py`](simulacion/simulacion_estocastica/muestreo.py) | Muestreo reproducible con ``numpy.random.Generator``. |
| [`personal.py`](simulacion/simulacion_estocastica/personal.py) | Ensayo determinista de atención humana con fases y lotes físicos explícitos. |
| [`personal_planta.py`](simulacion/simulacion_estocastica/personal_planta.py) | Atención limitada sobre las rutas y cestas del motor determinista. |
| [`resultados.py`](simulacion/simulacion_estocastica/resultados.py) | Agregados entre réplicas y lectura de la recuperación. |
| [`ventanas.py`](simulacion/simulacion_estocastica/ventanas.py) | Cortes por tiempo sobre el takt nominal y resúmenes por ventanas y bloques. |
