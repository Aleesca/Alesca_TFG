# Intenciones para el plano y encaje geométrico preliminar en Magaz de Pisuerga

## Fase: implantación gráfica y comprobación geométrica preliminar

Este documento recoge las intenciones acordadas para generar el plano vectorial y la comprobación geométrica preliminar del emplazamiento seleccionado (**Magaz de Pisuerga, `ESP-CYL-01`**), como material gráfico de soporte para la futura memoria técnica del TFG en `TFG_Memoria/`.

Es un trabajo independiente del estudio de selección territorial (ya concluido y cerrado en [`docs/definicion-emplazamiento.md`](definicion-emplazamiento.md) y [`results/emplazamiento/balance-criterios.json`](../results/emplazamiento/balance-criterios.json)).

---

## 1. Alcance y objetivos

- Desarrollar una comprobación geométrica reproducible y un **plano/croquis vectorial (`.svg` y figura exportable)** de encaje espacial sobre el solar agrupado de Magaz de Pisuerga.
- Ilustrar de forma clara y justificada en la memoria que la nave proyectada y las zonas exteriores de maniobra pesada encajan físicamente con holgura en el terreno, respetando los retranqueos urbanísticos.
- Servir como puente visual y cuantitativo entre el estudio de localización territorial y el posterior desarrollo de distribución en planta (*layout*).

---

## 2. Inmueble y base geométrica

- **Emplazamiento adoptado:** Polígono Industrial de Magaz de Pisuerga (Sector Industrial UA-1), Manzana M2, Calle Quiñones 2, 4 y 6.
- **Configuración catastral (Opción A.2):** Agrupación colindante continua de tres parcelas de suelo urbano industrial vacante comercializadas por ICECYL:
  - `M2-10` (`9590310UM7499S`, CL Quiñones 6): $5.198\text{ m}^2$ catastrales ([`magaz-9590310.gml`](../data/emplazamiento/geometria/magaz-9590310.gml)).
  - `M2-11` (`9590311UM7499S`, CL Quiñones 4): $4.848\text{ m}^2$ catastrales ([`magaz-9590311.gml`](../data/emplazamiento/geometria/magaz-9590311.gml)).
  - `M2-12` (`9590312UM7499S`, CL Quiñones 2): $7.538\text{ m}^2$ catastrales ([`magaz-m212.gml`](../data/emplazamiento/geometria/magaz-m212.gml)).
  - **Superficie total agrupada:** **$17.584\text{ m}^2$ catastrales** ($17.585,71\text{ m}^2$ comerciales de ICECYL).
  - **Frente a vial público:** Más de $235\text{ metros lineales}$ de fachada continua sobre la Calle Quiñones (sección de vial de $16\text{ m}$).
- **Sistema de referencia de coordenadas:** ETRS89 / UTM huso 30N (`EPSG:25830`), verificado con desviación $0{,}000\text{ m}$ en los linderos compartidos ($106{,}61\text{ m}$ entre M2-12 y M2-11; $129{,}93\text{ m}$ entre M2-11 y M2-10).

---

## 3. Condiciones urbanísticas que debe reflejar el encaje

Conforme a las Normas Urbanísticas Municipales (NUM) de Magaz de Pisuerga, el Plan Parcial del Sector UA-1, la Ley 5/1999 (LUCyL) y el Decreto 22/2004 (RUCyL, art. 288):
- **Retranqueos perimetrales exteriores:**
  - Retranqueo frontal a alineación de Calle Quiñones: **$5{,}00\text{ metros}$**.
  - Retranqueos laterales y posterior a linderos exteriores: **$3{,}00\text{ metros}$** (o banda de seguridad de $5{,}00\text{ m}$).
- **Linderos interiores extinguidos:**
  - Al constituirse una única finca agrupada, los linderos intermedios entre M2-10, M2-11 y M2-12 quedan extinguidos. El **retranqueo interior es de $0{,}00\text{ metros}$**, permitiendo implantar una nave continua que cruce las antiguas divisorias.
- **Límites de techo y ocupación:**
  - Techo edificable máximo ($0{,}76\text{ m}^2/\text{m}^2$): **$13.365,14\text{ m}^2$**.
  - Ocupación máxima en planta baja ($80\%$): **$14.067,20\text{ m}^2$**.
  - Altura máxima permitida: **$15{,}00\text{ metros}$** a cumbrera (hasta 2 plantas).

---

## 4. Elementos y zonificación funcional a representar en el croquis

1. **Huella edificada de la nave industrial ($7.451\text{ a }9.101\text{ m}^2$):**
   - Situada preferentemente en el cuerpo regular/trapezoidal central que ofrecen `M2-10` y `M2-11`, donde el ancho de parcela supera los $100\text{ m}$ entre viales y fondo.
   - Rectángulo base de nave que aloje:
     - Bloque de almacenamiento selectivo a 3 niveles ($4.811,06\text{ m}^2$, $58{,}6 \times 82{,}1\text{ m}$ aprox.).
     - Funciones adicionales cubiertas $A$ ($2.640\text{ a }4.290\text{ m}^2$: líneas de culata y cigüeñal, metrología CMM a 20 °C, taller de herramientas/mantenimiento, central de fluidos/virutas/residuos, vestuarios y oficinas).
2. **Circuito exterior de camiones y transporte pesado ($3.200\text{ a }4.800\text{ m}^2$):**
   - **Circuito perimetral pasante (*drive-through*):** vial de calzada de $4{,}5\text{ m}$ (con sobreanchos en curvas con $R_{\text{ext}} \ge 12{,}5\text{–}14{,}5\text{ m}$) y embocadura de doble sentido ($7{,}5\text{–}8{,}0\text{ m}$) en Calle Quiñones para permitir la entrada y salida simultánea de camiones sin maniobras marcha atrás en calzada.
   - **Playa de muelles en diente de sierra (*sawtooth docks* a 45° o 60°):** fondo de maniobra compacto de $23\text{ a }29\text{ m}$ frente a los muelles de recepción y expedición.
   - **Franja lineal de desenganche rápido (*drop strip* de $4 \times 40\text{ m}$):** ubicada en paralelo al vial interior, donde los **dúo-tráileres de $32\text{ m}$ / $72\text{ t}$** y megacamiones EMS de $25{,}25\text{ m}$ desacoplan el segundo semirremolque y el *dolly* para atracar cada semirremolque estándar ($13{,}6\text{ m}$) por separado.
   - Aprovechamiento natural de la punta oriental en cuña de `M2-12` para el anillo de retorno/giro de vehículos pesados y zona de báscula/espera (*staging*).
3. **Aparcamiento de vehículos de personal y visitas:**
   - Zona de estacionamiento pavimentada de $30\text{ a }40\text{ plazas}$ mínimas (ampliable a 80 plazas en la holgura sobrante de $>3.600\text{ m}^2$), ubicada junto al frente de oficinas técnicas/acceso de personal en `M2-10`, con **acceso rodado segregado del circuito de camiones pesados** conforme al RD 486/1997.

---

## 5. Límites y fronteras de trabajo

- **No es un proyecto constructivo ni estructural:** Quedan fuera el cálculo de cimentaciones, estructura portante de nave, cerramientos, instalaciones eléctricas de detalle o proyectos contra incendios y saneamiento.
- **Nivel de detalle gráfico:** Se busca un croquis geométrico acotado y a escala (en formato vectorial SVG / PDF para incluir en LaTeX) que certifique la viabilidad física del encaje y la separación de flujos.
