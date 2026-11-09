# Cierre y directrices de fabricación de la culata

## Objetivo y alcance

Establecer la definición técnica cerrada del mecanizado y control de la culata
para dimensionar tiempos, recursos y superficie de implantación en el estudio de
emplazamiento. La base de partida es la pieza recibida en bruto de fundición
tratada térmicamente (AlSi7MgCu0.5 T5) por el proveedor exterior.

La ruta queda formalmente **cerrada con criterios de viabilidad automotriz industrial**,
evitando expresamente cualquier derivación hacia sobreingeniería de proceso
(quedan totalmente descartados y excluidos los ensayos de microfresado por barrido
con fresa de bola Ø5 mm y los procesos de electroerosión masiva).

---

## Definición técnica adoptada del proceso

### 1. Hipótesis de suministro de la preforma
* **Fundición de precisión:** La preforma se suministra con los huecos de bocas
  de gases y los rebajes perimetrales R6 conformados directamente de fundición con
  su geometría nominal.
* **Sobrematerial localizado:** La reserva de mecanizado se limita estrictamente a
  los planos de junta funcionales de las bocas F004 (escape) y F251 (admisión).

### 2. Operación CUL-01.3: mecanizado de ambos laterales
La operación se resuelve en el centro de mecanizado mediante dos herramientas
complementarias sobre el amarre **CUL-A**:
* **Tramo central de bocas ($X = -510\dots-50\text{ mm}$):** Planeado frontal con plato
  CoroMill 245 Ø76 mm (`RA245-076R25-12H`) y 8 plaquitas `R245-12 T3 E-AL H10`. Las
  pasadas 2 a 8 barren el plano sin colisión con paredes ni resaltes (Sandvik ToolGuide:
  25,369 s/lado; **50,738 s total ambos lados** para desbaste y acabado, Ra 1,4 µm).
* **Desahogo local de extremo ($X = -566\dots-510\text{ mm}$):** La proximidad del resalte
  frontal de la tapa de distribución impide la entrada del plato Ø76 mm. Este tramo se
  mecaniza con fresa de mango CoroMill Dura Ø25 mm (`1K233-2500-200-NB H10F`) en dos
  pasadas laterales (**12,0 s total ambos lados**). Esta herramienta es compartida con
  CUL-01.1 y CUL-01.2.
* **Proceso de corte total CUL-01.3:** **62,738 s por pieza**.

### 3. Cinemática y amarre CUL-A
* **Referencia y apoyos:** Montaje sobre el plano inferior terminado (cara A rectificada
  en CUL-01.1), orientando mediante topes laterales y longitudinales.
* **Cinemática de 4 ejes:** Requiere centro de mecanizado horizontal (HMC) con pallet B
  indexable o centro vertical (VMC) con 4º eje divisor integrado, permitiendo la rotación
  B 180° para procesar el lateral opuesto sin desamarrar la culata.
* **Tiempos auxiliares (144 s/pieza):**
  * Posicionamiento y aproximación rápida: 40 s.
  * Rotación del 4º eje B 180°: 20 s.
  * Cambios de herramienta (plato Ø76 mm / fresa Ø25 mm): 24 s.
  * Inspección y palpado en máquina: 60 s.
  * Manipulación de amarre: **0 s** (compartida en CUL-A con CUL-01.2 y CUL-01.4 para evitar doble cómputo).
* **Residencia secuencial en máquina para CUL-01.3:** **206,738 s por pieza**.
* **Preparación amortizada:** 45 s/pieza (900 s por lote de 20 piezas).

---

## Balance de tiempos y dotación del centro de mecanizado

Para la producción anual de **300.000 piezas buenas** en apertura base de **5.640 h/año**
(67,68 s por pieza buena objetivo):

| Operación | Descripción | Residencia secuencial (s) | Ocupación recurso (s) |
| --- | --- | ---: | ---: |
| CUL-01.1 | Plano inferior (CoroMill Dura Ø25 mm, amarre CUL-BRUTO) | 410,700 | 410,700 |
| CUL-01.2 | Cierres superiores y desahogos (CoroMill 245 Ø125/Ø76 mm, CUL-A) | 276,700 | 276,700 |
| CUL-01.3 | Ambos laterales F004/F251 (CoroMill 245 Ø76 + Dura Ø25 mm, CUL-A, B 180°) | 206,738 | 206,738 |
| CUL-01.4 | Catorce caras de distribución (fresa Ø5 mm, CUL-A) | 587,800 | 587,800 |
| CUL-01.5G | Ocho alojamientos de guía (broca Ø5,8 + escariador Ø6,005 mm, CUL-CIERRES) | 560,114 | 560,114 |
| CUL-01.5C | Ocho cajas de asiento (apertura Ø20 + perfiladores UT-CUL-P31/P35, CUL-CIERRES) | 473,400 | 473,400 |
| **Total centro culata** | **Bloque completo de mecanizado CUL-01** | — | **2.515,452** |

* **Dotación nominal (100 % OEE):** **38 centros de mecanizado**.
* **Dotación industrial (OEE global 0,833: disp. 85 %, calidad 98 %):** **45 centros de mecanizado**.

### Recursos complementarios de la línea de culata
* **Recepción (CUL-R):** 210 s residencia (compartida con cigüeñal, 7 puestos comunes).
* **Banco de desbarbado (CUL-02):** 280 s residencia (5 puestos).
* **Lavado individual (CUL-03):** 170 s residencia (3 lavadoras).
* **Control final y metrología (CUL-04):** 660 s residencia (10 puestos).

---

## Puntos pendientes para fase de industrialización (proveedor)

No se consideran abiertos términos dentro del modelo de proceso del TFG, pero se
registran los hitos habituales de contratación industrial:
1. **Validación del plano de suministro de fundición:** Ratificación formal con el
   proveedor de la tolerancia dimensional y enlaces de fundición en los rebajes R6.
2. **Homologación de rugosidad:** Ensayo de rugosidad superficial Ra ≤ 1,6 µm e incertidumbre
   asociada tras mecanizado con las herramientas comerciales propuestas.
3. **Comprobación física del amarre:** Verificación en banco de ensayo de las deformaciones
   elásticas bajo esfuerzos reales de mecanizado del amarre CUL-A.
