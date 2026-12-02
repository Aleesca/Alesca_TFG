# Intenciones para la evaluación y elección de emplazamiento con U-45-COM

Con la preselección conceptual de las **cuatro alternativas** ya cerrada sobre
el proceso de fabricación, la distribución interior y la operación de
`U-45-COM` (`300.000` piezas buenas/año por familia y `303.461` entradas con
`η = 0,9906`), estas intenciones redefinen el trabajo restante para completar
el análisis de emplazamiento conforme a
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md) y a la
[ficha de requisitos de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial).

El alcance sigue siendo llegar internamente a la elección motivada de parcela
en datos, cálculos y documentación operativa. Quedan fuera la redacción o
reestructuración de `TFG_Memoria/` (reservada a una fase posterior), el
proyecto constructivo de nave, los costes y plazos de obra y el proyecto de
instalaciones de detalle.

## 1. Cuatro alternativas elegidas (punto de partida cerrado)

La búsqueda y el cribado inicial han concluido con las cuatro implantaciones
en parques y municipios distintos recogidas en
[definición del emplazamiento](../docs/definicion-emplazamiento.md#cuatro-alternativas-de-implantación-u-45-com),
manteniendo fija la caja de nave `193,0 × 125,2 m` (`24.163,60 m²` PB /
`25.603,60 m²` construidos con `SUP-08` en tres plantas, `10,00–10,50 m`
libres bajo cercha en `5N/5N · 3,60 m`) y el programa de producción:

| Alternativa | Referencia(s) catastral(es) y GML | Cabida y precio de partida | Implantación propuesta | Condiciones abiertas a contrastar |
| --- | --- | --- | --- | --- |
| **Escúzar (Granada)** · CITAI, SUBS-IT 29 | `3242103VG3034S0001ZA` · `escuzar-citai-3242103vg3034s.gml` | `51.811 m²` · `3.367.715 €` (`65,00 €/m²`) | Tipo B base (`313,0 × 149,2 m`); nave a `12,14 m` del lindero | Confirmar calificación industrial extensiva en plano de ordenación, compatibilidad de actividad/exteriores, acometidas y conexión de los dos frentes al viario |
| **Tarancón (Cuenca)** · Senda de los Pastores, I-12 | `2748501WK0224N` · `tarancon-i12.gml` | `79.281 m²` · `4.520.000 €` (`57,01 €/m²`) | Tipo A con sensibilidad (`244,0 × 191,2 m`); se contabiliza el desembolso del lote entero | Comprobar separación efectiva de los dos accesos sobre c/ París, itinerario interior protegido al bloque social y régimen ambiental/ordenanza |
| **Badajoz** · P.I.R. Plataforma Logística del Suroeste Europeo, L.I.-8 y L.I.-8A | `3289701PD7038G` + `3289702PD7038G` · `badajoz-li-8.gml`, `badajoz-li-8a.gml` | `61.644 m²` (`28.585 + 33.059 m²`) · última licitación CASA 47 `4.315.000 €` sin impuestos (`70,00 €/m²`) | Variante Tipo B (`313,0 × 143,2 m`, `6 m` recta norte y `12 m` sur); nave a `6,50 m` del lindero | Agrupación con licencia, ensanches en giros PCI, parada de servicio fuera de la recta norte, sección bajo cercha (`15 m` a cumbrera) y disponibilidad conjunta futura |
| **Albacete** · Polígono Industrial Romica, Avda. Finlandia 54–56 (Parcelas 18 y 19) | `1047107XJ0214N` + `1047108XJ0214N` · `albacete-romica-18.gml`, `albacete-romica-19.gml` | `53.796 m²` catastrales (`54.000 m²` comercial) · oferta «a negociar» (referencia Romica `25,00–71,25 €/m²`, mediana `~43 €/m²`, `~2,31 M€`) | Tipo A base (`241,0 × 183,2 m`), aparcamiento completo en superficie (`274` plazas); nave a `24,93 m` del lindero | Agrupación con licencia, ratificar en cédula urbanística la excepción de altura `≥ 12 m` por proceso productivo y el coeficiente de edificabilidad, y documentar/cerrar referencia económica |

No se buscan nuevas fincas salvo que alguna de las cuatro quede excluida por
una incompatibilidad urbanística o técnica demostrada durante la fase de
comprobación.

## 2. Base gráfica, capturas y alta en el almacén de datos

- **Contornos GML:** los seis GML INSPIRE de las cuatro alternativas ya están
  descargados en `data/emplazamiento/geometria/`.
- **Capturas pendientes en Catastro y Google Earth:** completar las vistas
  limpias de la Sede Electrónica del Catastro y Google Earth en
  `data/emplazamiento/capturas/` para **Escúzar**, **Badajoz** y **Albacete**
  (Tarancón I-12 ya dispone de `tarancon-i12-catastro.png` y
  `tarancon-i12-earth.png`), comprobando visualmente accesos de pesados,
  colindancias, rasante y posibles afecciones. Las consultas de las cuatro
  alternativas quedarán abiertas en el navegador integrado del hilo principal
  (`preview_*`) para inspección directa.
- **Registro en SQLite:** dar de alta las cuatro candidaturas en
  `identificacion-inmuebles.json`, `preseleccion.json` (`finalistas`) y
  `seleccion.json` (`candidaturas_activas`, manteniendo el estado `en_revision`
  hasta el dictamen final).

## 3. Encajes conceptuales, ampliación y maniobras sobre U-45-COM

Antes o en paralelo al cierre de puntuaciones AHP, se ejecuta para las cuatro
alternativas el bloque geométrico y de accesos del estudio:

- Cargar las cuatro implantaciones en `encajes-finalistas.json` y ejecutar
  `scripts/calcular_encajes_finalistas.py` para obtener planos comparables,
  ocupación y edificabilidad sobre `S_computable` (desglosando
  `S_caja`, `S_resguardo`, `S_ampliable contigua` y `S_exceso`) y la pieza de
  ampliación contigua edificable donde exista.
- Verificar en cada finca la implantación exterior de `U-45-COM`: playa común
  Oeste de `32 m` (y sensibilidad `35 m`), dos plazas de espera de `20 × 4 m`,
  vial perimetral PCI (`RD 164/2025`, `≥ 95,46 m` de fachada accesible y giros
  `7,2 m` / `5,3–12,5 m` con apartaderos ocupados), aparcamiento operativo
  segregado (`228–264` plazas; `≥ 274` con `≥ 9` PMR) y enlace al vial público
  sin cruces entre pesados, personal y catering.
- Reproducir el diagnóstico de barridos para tráiler convencional (`16,49 m`)
  y el contraste conceptual de EMS (`25,25 m`) y dúo-tráiler (`31,99 m`)
  mediante `scripts/comprobar_maniobras_u45.py` y
  `scripts/diagnosticar_maniobras_implantaciones.py`, registrando las
  condiciones que queden abiertas para proyecto.

## 4. Admisibilidad `A-01` a `A-07` y recopilación de los quince criterios

Se encarga a **Codex `gpt-6-luna` (`medium`)** (priorizando fuentes oficiales
de España y la Unión Europea) completar las evidencias documentales para las
cuatro alternativas en los registros correspondientes de SQLite:

1. **Admisibilidad `A-01` a `A-07`** en `infraestructuras-inmuebles.json`
   (`contraste_uso_industrial` y `lectura_tres_estados`):
   - `A-01`: planeamiento, ordenanza y compatibilidad del uso industrial
     principal (mecanizado, temple por inducción, rectificado CBN y lavado) y
     régimen ambiental.
   - `A-02`: contorno útil con retranqueos reales, ocupación, edificabilidad,
     altura/plantas (`SUP-08` en 3 plantas y filtro `≥ 12 m` / excepción) y
     agrupación en Badajoz y Albacete.
   - `A-03` a `A-05`: redes y condiciones publicadas a escala de parque y finca
     para electricidad (`288 kW` parciales de hornos `OP-80`), agua potable y
     PCI, saneamiento/vertidos y retirada segregada de virutas y lodos CBN
     (`1.328,95 t/año` brutos).
   - `A-06` y `A-07`: acceso de semirremolque desde la red viaria, rasante y
     afecciones/servidumbres.
2. **Los quince criterios AHP** de
   [SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md#quince-criterios-y-economía)
   sobre base homogénea para **Escúzar (Granada)**, **Tarancón (Cuenca)**,
   **Badajoz** y **Albacete**:
   - **Precio del suelo** (`precios-suelo.json`): ofertas vigentes sin IVA ni
     obra, desembolso total de cada lote y tratamiento trazable de la horquilla
     de Romica (o precio cerrado si se obtiene).
   - **Carga impositiva** (`carga-impositiva-municipios.json`): ordenanzas
     fiscales vigentes de IBI e IAE en los cuatro municipios.
   - **Coste de agua** (`coste-agua.json`): tarifa municipal para `10.000 m³/año`
     y calibre `25 mm`.
   - **Coste de mano de obra** (`coste-laboral.json`): convenio provincial del
     metal (Oficial 1.ª) de Granada, Cuenca, Badajoz y Albacete.
   - **Mano de obra cualificada** (`empleo-formacion-ayudas.json`): empleo
     manufacturero CNAE 10–33 y oferta de FP pertinente a `≤ 60 min`,
     contrastado con los `101` trabajadores/turno de `U-45-COM`
     ([cobertura por turno](../docs/dimensionado-plantilla.md#cobertura-real-por-turno-sobre-u-45-comercial)).
   - **Ecosistema industrial** (`ecosistema-industrial.json`): demanda local
     (`≤ 90 min`), acceso a distribuidores (`5` categorías `≤ 90 min`) y
     competencia (`4` familias de capacidad industrial `≤ 90 min`).
   - **Integración logística** (`red-logistica.json`): distancias y tiempos a
     Ourense, Aretxabaleta y Valladolid, más sensibilidad Steyr.
   - **Gestión de residuos** (`residuos-seguridad.json`): cuatro familias LER
     (`12 01 01/03` diferenciando reciclado `R4` de `R13`,
     `12 01 09*`/`12 03 01*`, `15 01 10*`/`15 02 02*` y
     `12 01 14*`/`12 01 15`) a `≤ 90 min` en ambos sentidos.
   - **Restricciones medioambientales:** ordenanzas de emisiones, ruido y
     vertidos y colindancia con espacios naturales protegidos frente a las
     corrientes reales de `U-45-COM`.
   - **Facilidad gubernamental** (`facilidad-gubernamental.json`): cobertura de
     las cuatro funciones publicadas en Andalucía/Escúzar, Castilla-La
     Mancha/Tarancón, Extremadura/Badajoz y Castilla-La Mancha/Albacete.
   - **Meteorología** (`humedad-era5-1991-2020.json.gz` y resumen): serie ERA5
     `1991–2020` (`10.958` días) de humedad relativa a 2 m para las coordenadas
     de las cuatro parcelas.
   - **Seguridad provincial** (`seguridad-provincial.json`): categoría 7 de
     robos con fuerza de Interior (2025) y padrón provincial a 1-1-2025 para
     Granada, Cuenca, Badajoz y Albacete.
   - **Acceso a instalaciones y servicios** (`A-03` a `A-05` + telecomunicaciones):
     contraste parque frente a finca.
   - **Calendario laboral de estudio** (`calendario-2025.json`): actualizar la
     cobertura territorial del calendario base si los festivos locales de las
     cuatro ubicaciones alteran el balance de cierre de agosto.

Las puntuaciones se cierran únicamente con evidencia documental verificable; si
en algún indicador falta fuente pública, se conserva su intervalo analítico sin
imputar puntos medios ni inventar datos.

## 5. Evaluación multicriterio, sensibilidad y decisión motivada

Una vez cargados los registros en SQLite y completados los encajes:

- Ejecutar la cadena de cálculo reproducible:
  `scripts/calcular_ahp_criterios.py`,
  `scripts/calcular_indicadores_emplazamiento.py`,
  `scripts/actualizar_indicadores_reunion.py`,
  `scripts/actualizar_precios_emplazamiento.py`,
  `scripts/evaluar_comparacion_emplazamientos.py` (modo
  `seleccion_academica_con_condiciones`, generando `balance-criterios.json`) y
  `scripts/calcular_sensibilidad_ahp.py` (`±10 %`, `±20 %` y perturbación de
  juicios AHP con control `CR ≤ 0,10`).
- Contrastar las **decisiones importantes** entre **Gemini 4 Neon High**,
  **GPT-6.2 Sol High** y **Grok 4.7 xhigh**:
  1. Dictamen de admisión `A-01` a `A-07` (`cumple`, `inconcluso` o `incumple`)
     y verificación de las condiciones abiertas de cada finca.
  2. Auditoría y cierre sólido de las notas en `comparacion-criterios.json`,
     manteniendo los 33 juicios AHP (`juicios-ahp.json`) y las 15 rúbricas
     (`criterios-usuario.json`) ratificados salvo consulta expresa al usuario.
  3. Valoración comparada final y elección motivada de emplazamiento,
     registrando la decisión, sus límites y condiciones pendientes en
     `seleccion.json` y en
     [estado de la decisión](../docs/definicion-emplazamiento.md#estado-de-la-decisión).

## 6. Reparto de agentes y condiciones de ejecución

| Bloque | Modelo asignado | Medio y alcance |
| --- | --- | --- |
| Recopilación web de `A-01` a `A-07`, fuentes oficiales y los quince criterios AHP | **Codex `gpt-6-luna` medium** (`codex / gpt-6-luna`, `reasoningEffort: medium`) | Búsqueda web verificada (prioridad fuentes España/UE) para Escúzar, Tarancón, Badajoz y Albacete |
| Comprobación parcelaria visual en Sede del Catastro / Google Earth | Hilo principal (`preview_*`) | Capturas limpias pendientes en `data/emplazamiento/capturas/` dejando abiertas las pestañas de las cuatro alternativas |
| Decisiones clave, auditoría de notas y elección final | **Gemini 4 Neon High** (`antigravity / gemini-4-neon`, `thought_level: high`), **GPT-6.2 Sol High** (`codex / gpt-6.2-sol`, `reasoningEffort: high`) y **Grok 4.7 xhigh** (`grok / grok-4.7`, `reasoningEffort: xhigh`) | Contraste técnico-decisional sobre admisibilidad, cierre de horquillas y elección motivada |

Antes de adoptar decisiones operativas que alteren rúbricas o exijan buscar
fuentes adicionales para ratificar un criterio, se consultará al usuario. Al
completarse el estudio y trasladarse los resultados a los documentos dueños,
este archivo de intenciones se retirará conforme al flujo del repositorio.
