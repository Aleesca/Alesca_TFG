# Entradas de emplazamiento

La elección está reabierta, sin emplazamiento definitivo; su estado está en
[seleccion.json](seleccion.json).
El contrato está en [SPEC-001](../../specs/SPEC-001-evaluacion-emplazamientos-ahp.md)
y [SPEC-002](../../specs/SPEC-002-encaje-magaz.md). El estado de admisibilidad
está en el [balance](../../TFG_Memoria/sections/emplazamiento/balance_decision.tex).
El inventario interno conserva siete candidaturas exploradas.
[preseleccion.json](preseleccion.json) delimita cuatro finalistas para la
memoria: Magaz, PLATEA LI-1.7, PLAZA ALI-30 y A Reigosa P-08.
Magaz es la única agrupación desarrollada; las demás son parcelas individuales.
`configuraciones-magaz.json` distingue la base auxiliar de tres parcelas,
la configuración de memoria M2-08 a M2-12 y el contraste auxiliar M2-09 a M2-12.
Las variantes de Magaz se contrastan bajo el mismo programa y no presuponen
compra ni agrupación legal.
La preselección es documental, sin declarar compatibilidad ni una clasificación.
Se desarrollan primero sus cuatro encajes conceptuales comparables y después
se valoran las notas documentadas de los quince criterios, conservando las
condiciones de admisibilidad pendientes bajo el modo académico explícito.
No es necesario completar A-01 a A-07 antes de dibujar, ni el encaje añade un
criterio. Los auxiliares de calendario, carreteras y clima cubren esas cuatro
ámbitos territoriales; el cambio de configuración de Magaz requiere revisar
su atribución física y recalcular el precio, sin convertir redes publicadas
en capacidad de acometida de las parcelas añadidas.

## Archivos

Los JSON, el libro `entradas-ahp.xlsx`, `mis_valoraciones.md` y
`recogida-datos-emplazamiento-lagunas.csv` son las entradas de los scripts.
`geometria/` guarda los GML catastrales de Magaz, PLAZA y Reigosa y la unidad
mayor consultada en PLATEA, que no sustituye al lote LI-1.7.
`fuentes/` conserva las fichas, tarifas y parcelarios oficiales citados por
los registros de identificación y precios. `fuentes/platea-li17.pdf` aporta el
contorno oficial acotado y los parámetros propios de LI-1.7, sin confirmar su
oferta actual ni precio. `identidad-platea.json` distingue la ficha de
35.200,36 m² de los 62.380 m² catastrales y conserva el antecedente de división
urbanística, el archivo del instrumento de gestión y el inventario de seguros
de APL. Este último separa LI-1-7 y LI-1.13, pero les asigna la misma referencia
catastral; no acredita dos fincas registrales ni venta independiente.
LI-1.7 se desarrolla como cuarta candidatura conceptual condicionada a aclarar
el objeto de venta y su título o procedimiento de adquisición individual.
La reconstrucción propia alinea tres lados con el GML sin cambiar de escala;
el límite interior procede solo de las cotas y no es un deslinde oficial.
`scripts/contrastar_identidad_platea.py` genera sus mediciones y su vista
cartográfica, identificada como elaboración propia, sin alterar las capturas.
La ficha de Magaz entra en la huella
del encaje. `capturas/` identifica las parcelas consultadas; las figuras de la
memoria están en `TFG_Memoria/Figuras/emplazamiento/`. La captura
`capturas/magaz-m2-agrupada-catastro.png` forma parte de la huella de
`scripts/calcular_encaje_magaz.py`. `autorizaciones/` son las copias locales
citadas desde `residuos-seguridad.json` y `red-logistica.json`.
`clima-era5-1991-2020.json.gz` alimenta el indicador climático.

## Reproducción

Desde la raíz:

```bash
bash scripts/uv.sh run --locked --group geometria python scripts/calcular_encaje_magaz.py
bash scripts/uv.sh run --locked --group geometria python scripts/contrastar_identidad_platea.py
bash scripts/uv.sh run --locked --group geometria python scripts/calcular_encajes_finalistas.py
bash scripts/uv.sh run --locked python scripts/evaluar_comparacion_emplazamientos.py
bash scripts/uv.sh run --locked python scripts/calcular_sensibilidad_pesos_directos.py
bash scripts/uv.sh run --locked python scripts/calcular_ponderaciones_emplazamiento.py data/emplazamiento/mis_valoraciones.md --salida results/emplazamiento/ponderaciones-directas.json --libro data/emplazamiento/entradas-ahp.xlsx --inmuebles data/emplazamiento/identificacion-inmuebles.json --comparacion results/emplazamiento/comparacion-directa.json
bash scripts/uv.sh run --locked python scripts/calcular_reserva_cierre.py data/emplazamiento/entregas-cliente-2025.json --salida results/emplazamiento/reserva-cierre.json
bash scripts/uv.sh run --locked python scripts/calcular_cadencia_objetivo.py data/emplazamiento/calendario-2025.json --salida results/emplazamiento/cadencia-objetivo.json
bash scripts/uv.sh run --locked python src/emplazamiento_ahp.py data/emplazamiento/entradas-ahp.xlsx --salida results/emplazamiento/nueva-ejecucion
```

La salida de `emplazamiento_ahp.py` reproduce el modelo anterior de diez indicadores.
El balance de quince criterios conserva las condiciones pendientes y la
ausencia de elección definitiva. `nueva-ejecucion` tiene que ser una carpeta
que todavía no exista.

`encajes-finalistas.json` define posiciones y supuestos de los cuatro conceptos.
Su cálculo utiliza el almacén de referencia de 4.811,06 m² como hipótesis
condicionada, mide las uniones de exteriores sin duplicarlas y comprueba
contención y separación de las geometrías dibujadas. La nave inicial cubre
primero el extremo holgado de 9.101,06 m², con huellas de 9.200 o 9.350 m²
según su geometría. Los 1.650 m² entre extremos del programa son incertidumbre
inicial, no crecimiento. Después se ensayan 1.000, 2.000 y 4.000 m² adicionales
como parámetros comunes, sin objetivo obligatorio ni porcentaje normativo.
Los ensayos contrastan la superficie conjunta de las piezas ilustradas con
esos umbrales, sin verificar la distribución funcional de cada incremento.
Genera `results/emplazamiento/encajes-finalistas.{json,pdf,png}`; las áreas de
crecimiento comprobadas se leen en su resultado. No equivalen a toda la
superficie libre ni a capacidad máxima. El mismo cálculo exporta el detalle
`encaje-magaz-ampliacion.{pdf,png}`. Las siluetas y la reserva circular
no verifican barridos, capacidad de maniobra ni operación simultánea.

`calcular_encaje_magaz.py` y `encaje-magaz.*` conservan la base auxiliar de
tres parcelas. Sus áreas, plano con anillo y cota rectangular no representan
las configuraciones actuales de cuatro o cinco parcelas.
