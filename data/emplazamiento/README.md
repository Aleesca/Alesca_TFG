# Entradas de emplazamiento

Los registros `.json` citados son identificadores del
[almacén SQLite](../../docs/almacen-datos.md); no son archivos de esta carpeta.
Los comandos de cálculo conservan esos identificadores como argumentos y
guardan sus resultados en la base. Consultar según la [guía](../../docs/busqueda-contexto.md).

La elección está reabierta, sin emplazamiento definitivo; su estado está en
seleccion.json (`data/emplazamiento/seleccion.json`).
El contrato está en [SPEC-001](../../specs/SPEC-001-evaluacion-emplazamientos-ahp.md).
El estado de admisibilidad
está en el [balance](../../TFG_Memoria/sections/emplazamiento/balance_decision.tex).
El inventario interno conserva los antecedentes no activos y la estructura del
estudio. preseleccion.json (`data/emplazamiento/preseleccion.json`) registra
actualmente **`finalistas: []`** (cero candidaturas activas) y `seleccion.json`
mantiene **`candidaturas_activas: []`** tras la retirada de `PLATEA LI-1.7`
(`ESP-ARA-01`) y `PLAZA ALI-30` (`ESP-ARA-03`), que no admitían el programa
exterior completo de `U-45` comercial. A Reigosa P-08 se retiró previamente
por decisión autoral para priorizar margen de ampliación; no se declaró
incompatible.
La preselección es documental, sin declarar compatibilidad ni una clasificación.
Cuando se incorporen nuevas candidaturas, se desarrollan primero sus encajes
conceptuales comparables y después se valoran las notas documentadas de los
quince criterios, conservando las condiciones de admisibilidad pendientes bajo
el modo académico explícito.
No es necesario completar A-01 a A-07 antes de dibujar, ni el encaje añade un
criterio. Los auxiliares de calendario, carreteras, meteorología, salarios,
empleo y seguridad se refieren a las identidades y coberturas territoriales
definidas para cada serie; no se heredan ubicaciones de candidaturas retiradas.

## Archivos

Para consultar valoraciones y datos sin abrir archivos completos, usa el
[lector de JSON](../../specs/SPEC-003-consulta-selectiva-json.md).

Los JSON, el libro `entradas-ahp.xlsx` y `mis_valoraciones.md` contienen las
entradas y valoraciones. El estado de la comparación está en la
[definición del emplazamiento](../../docs/definicion-emplazamiento.md#estado-de-la-decisión).
`geometria/` guarda los contornos GML de las candidaturas que se carguen y el
contorno de Reigosa conservado como antecedente.
`fuentes/` conserva los metadatos y documentos auxiliares citados por los
registros de identificación y precios. Los PDF se archivaron en el cuaderno del
almacén externo que corresponde a su temática.
`capturas/` conserva las vistas catastrales y satelitales de las parcelas
consultadas (actualmente el antecedente de A Reigosa); las figuras de la
memoria están en `TFG_Memoria/Figuras/emplazamiento/`. Los expedientes de autorización citados
desde `residuos-seguridad.json` y `red-logistica.json` se archivaron en el
cuaderno C4 del almacén externo.
`humedad-era5-1991-2020.json.gz` conserva las series de humedad de referencia
(actualmente `A Reigosa P-08`, tras retirar las series de `PLATEA LI-1.7` y
`PLAZA ALI-30`). La media que usa la valoración está en
`humedad-era5-1991-2020-resumen.json`. `clima-era5-1991-2020.json.gz` conserva
la serie antigua de temperatura y precipitación sin las parcelas retiradas. Las
series de clima anteriores que ya no puntúan no amplían la cobertura activa.
`seguridad-provincial.json` y `facilidad-gubernamental.json` fijan evidencia
comparable y límites de los nuevos indicadores.
`juicios-ahp.json` contiene los 33 juicios AHP ratificados por el autor el
25-10-2026 que gobiernan los pesos actuales;
`mis_valoraciones.md` y el libro son antecedentes auxiliares.
`escenarios-produccion.json` define volumen, recursos de estudio y entradas
para recalcular áreas sin extrapolar dotaciones o encajes.

## Fuentes auxiliares y antecedentes

Estos antecedentes complementan las fuentes citadas por los registros; se
archivan en el cuaderno indicado y su conservación no los convierte en entradas
del cálculo:

- **Configuraciones Fliegl** (C5): referencia visual de conjuntos; la página 6
  muestra KombiTrain y DuoTrailer. No sustituye la ficha dimensional del Link
  citada en `vehiculos-preliminares.json` ni acredita las articulaciones
  supuestas.
- **Calatorao, anuncio BOPZ** (C2, páginas 25–26) y **anuncio PLACE** (C2,
  página 1): copias de la licitación de 2024 descartada en
  `precios-industriales-muestra-provincial.json`. PLACE incluye urbanización y
  edificación entre los criterios; no se incorpora a la muestra de solares con
  urbanización existente.
- **Valoración de Zaragoza, MPG198** (C2): antecedente excluido en
  `precios-industriales-muestra-provincial.json`. Las páginas 14–18 contienen el
  informe de valoración y el estudio de once testigos, con referencias de 2021;
  no es una media provincial actual.
- **LPW PowerJet 670 T4 Twin CNp de segunda mano** (C8): referencia descartada
  en `produccion-preliminar.json`. La página 1 describe ese modelo concreto; sus
  dimensiones y consumos no se transfieren al caso PowerJet 960 T3 Triple
  utilizado como referencia.

## Reproducción

Los registros estructurados usados por los cálculos están en SQLite; sus
rutas `.json` son identificadores lógicos. Los gráficos y las exportaciones
auxiliares se generan en `data/emplazamiento/resultados/` cuando se necesitan.
Las figuras incluidas en la memoria están en `TFG_Memoria/Figuras/`.

`infraestructuras-inmuebles.json` distingue el uso publicado del contraste
urbanístico de A-01. Sus campos `contraste_uso_industrial` recogen planeamiento,
correspondencia parcelaria y condiciones pendientes. Las copias primarias
están en `fuentes/urbanismo/`; la calificación industrial no se acredita
por Catastro ni por la sola pertenencia a un polígono.

Desde la raíz, ejecuta los productores necesarios para actualizar el registro
que vas a usar. Los comandos publican resultados y leen las entradas guardadas.

```bash
bash scripts/uv.sh run --locked --group geometria python scripts/calcular_encajes_finalistas.py
bash scripts/uv.sh run --locked python scripts/calcular_ahp_criterios.py
bash scripts/uv.sh run --locked python scripts/calcular_indicadores_emplazamiento.py
bash scripts/uv.sh run --locked python scripts/actualizar_indicadores_reunion.py
bash scripts/uv.sh run --locked python scripts/actualizar_precios_emplazamiento.py
bash scripts/uv.sh run --locked python scripts/evaluar_comparacion_emplazamientos.py
bash scripts/uv.sh run --locked python scripts/calcular_sensibilidad_ahp.py
bash scripts/uv.sh run --locked python scripts/calcular_reserva_cierre.py data/emplazamiento/entregas-cliente-2025.json --salida data/emplazamiento/resultados/reserva-cierre.json
bash scripts/uv.sh run --locked python scripts/calcular_cadencia_objetivo.py data/emplazamiento/calendario-2025.json --salida data/emplazamiento/resultados/cadencia-objetivo.json
bash scripts/uv.sh run --locked python scripts/calcular_escenarios_produccion.py
```

### Cálculos auxiliares e históricos

Las ponderaciones directas y el modelo
de diez indicadores conservan antecedentes distintos del balance vigente de
quince criterios. La salida `nueva-ejecucion` del evaluador de diez indicadores
debe ser una carpeta que todavía no exista.

```bash
bash scripts/uv.sh run --locked python scripts/calcular_ponderaciones_emplazamiento.py data/emplazamiento/mis_valoraciones.md --salida data/emplazamiento/resultados/ponderaciones-directas.json --libro data/emplazamiento/entradas-ahp.xlsx --inmuebles data/emplazamiento/identificacion-inmuebles.json --comparacion data/emplazamiento/resultados/comparacion-directa.json
bash scripts/uv.sh run --locked python src/emplazamiento_ahp.py data/emplazamiento/entradas-ahp.xlsx --salida data/emplazamiento/resultados/nueva-ejecucion
```

### Encajes y maniobras

`encajes-finalistas.json` define posiciones y supuestos de las candidaturas
activas (actualmente vacío tras retirar las parcelas previas). El programa
preliminar suma reservas funcionales adicionales de 2.640–4.868,06 m², además
del almacén de referencia de 4.811,06 m², con exterior de 3.200–4.800 m². La
plantilla común es 110,3 × 98,2 m (10.831,46 m²); la reserva cubierta inicial
queda en 7.451,06–9.679,12 m², con 2.228,06 m² de incertidumbre entre extremos.
Ese rango no es crecimiento. El cálculo mide uniones de exteriores sin
duplicarlas y comprueba contención y separación de las geometrías dibujadas.
Las superficies no son máximos ni capacidad productiva acreditada.
Guarda en SQLite `data/emplazamiento/resultados/encajes-finalistas.json` y
`encajes-finalistas-resumen.json`, y genera los gráficos PDF y PNG en la carpeta
de resultados. Las áreas de crecimiento comprobadas se
leen en el resumen. El registro completo conserva los polígonos. No equivalen a toda la
superficie libre ni a capacidad máxima. Las siluetas y la reserva circular
no verifican barridos, capacidad de maniobra ni operación simultánea.
`trazados-maniobras-preliminares.json` y
`data/emplazamiento/resultados/diagnostico-maniobras-implantaciones.json` miden el
retroceso a los dos frentes del almacén y lo dejan como fallo. El veredicto
de la variante base está en
`diagnostico-maniobras-implantaciones-resumen.json`. Ese cálculo no
autoriza la operación ni certifica el barrido. La espera, el desacople, la
emergencia y el enlace con la calle siguen abiertos.

Las pruebas que necesitan el diagnóstico completo se omiten cuando falta su
registro. Para regenerarlo desde la raíz:

```bash
bash scripts/uv.sh run --locked --group geometria python scripts/diagnosticar_maniobras_implantaciones.py
```

El comando publica el diagnóstico y su resumen en SQLite y actualiza el PNG
de resultados y el PDF de la memoria.

### Precios provinciales

`precios-industriales-muestra-provincial.json` conserva 6 ofertas públicas industriales de 2023 en adelante, en Teruel y Zaragoza. `actualizar_precios_emplazamiento.py` lee esa muestra, obtiene referencias provinciales por importe conjunto/superficie conjunta y actualiza solo Precio Suelo. Una oferta nueva se añade como fila de la muestra, con su PDF en el cuaderno C2 del almacén externo. No son medias oficiales ni ofertas de las candidaturas. `precios-suelo.json` conserva aparte las ofertas reales y las referencias IAF de 2012, excluidas del cálculo. El balance distingue importes orientativos de desembolsos ofertados.
