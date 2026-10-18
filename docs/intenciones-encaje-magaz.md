# Intenciones para el plano y encaje geométrico preliminar en Magaz de Pisuerga

## Fase: implantación gráfica y comprobación geométrica preliminar

Este documento recoge el alcance de la comprobación geométrica preliminar del emplazamiento seleccionado (**Magaz de Pisuerga, `ESP-CYL-01`**) y el estado de sus hipótesis. El resultado reproducible y el contraste de fuentes están en [encaje-magaz.md](encaje-magaz.md).

Es un trabajo independiente del estudio de selección territorial (ya concluido y cerrado en [`docs/definicion-emplazamiento.md`](definicion-emplazamiento.md) y [`results/emplazamiento/balance-criterios.json`](../results/emplazamiento/balance-criterios.json)).

El plano presenta una variante escalonada como propuesta para revisión, sin
adopción ni certificación de la operativa de camiones. La nave íntegramente
rectangular queda descartada bajo las hipótesis estudiadas: su cota superior
en giro libre es 6.799,95 m², inferior a los 7.451,06 m² mínimos.

---

## 1. Alcance y objetivos

- Desarrollar una comprobación geométrica reproducible y un **plano/croquis vectorial (`.svg` y figura exportable)** de encaje espacial sobre el solar agrupado de Magaz de Pisuerga.
- Comprobar geométricamente una propuesta de huella y reservas exteriores con retranqueos provisionales, identificando las holguras y comprobaciones necesarias antes de una implantación definitiva.
- Servir como puente visual y cuantitativo entre el estudio de localización territorial y el posterior desarrollo de distribución en planta (*layout*).

---

## 2. Inmueble y base geométrica

- **Emplazamiento adoptado:** Polígono Industrial de Magaz de Pisuerga (Sector Industrial UA-1), Manzana M2, Calle Quiñones 2, 4 y 6.
- **Configuración catastral (Opción A.2):** Agrupación colindante continua de tres parcelas de suelo urbano industrial vacante comercializadas por ICECYL:
  - `M2-10` (`9590310UM7499S`, CL Quiñones 6): $5.198\text{ m}^2$ catastrales ([`magaz-9590310.gml`](../data/emplazamiento/geometria/magaz-9590310.gml)).
  - `M2-11` (`9590311UM7499S`, CL Quiñones 4): $4.848\text{ m}^2$ catastrales ([`magaz-9590311.gml`](../data/emplazamiento/geometria/magaz-9590311.gml)).
  - `M2-12` (`9590312UM7499S`, CL Quiñones 2): $7.538\text{ m}^2$ catastrales ([`magaz-m212.gml`](../data/emplazamiento/geometria/magaz-m212.gml)).
  - **Superficie total agrupada:** **$17.584\text{ m}^2$ catastrales**. El área del polígono GML es $17.584,78\text{ m}^2$; no se mezcla con la superficie comercial para calcular límites.
  - **Frentes a vial público:** Calle Quiñones al sur ($193,75\text{ m}$ según GML) y Calle La Montaña al norte, con testero curvo oriental. La Montaña y el testero suman $261,88\text{ m}$. La anchura de los viales y sus alineaciones oficiales quedan pendientes de cotejo; los más de $235\text{ m}$ inicialmente atribuidos a Quiñones no corresponden a ese frente.
- **Sistema de referencia de coordenadas:** ETRS89 / UTM huso 30N (`EPSG:25830`), verificado con desviación $0{,}000\text{ m}$ en los linderos compartidos ($106{,}61\text{ m}$ entre M2-12 y M2-11; $129{,}93\text{ m}$ entre M2-11 y M2-10).

---

## 3. Condiciones urbanísticas que debe reflejar el encaje

La ficha oficial ICECYL de Magaz, apartado 03, respalda los siguientes parámetros generales. Se usa la hipótesis de industria grande, pendiente de ratificar categoría, ordenanza completa vigente y condiciones de agrupación ante ICECYL/Ayuntamiento; no se presenta como un cotejo normativo completo:
- **Retranqueos perimetrales exteriores:**
  - Retranqueo a frente y fachada a **ambos viales**, incluido el testero viario: **$10{,}00\text{ metros}$**.
  - Retranqueo al lindero privado occidental: **$5{,}00\text{ metros}$** en la hipótesis de industria grande. Los $3{,}00\text{ m}$ corresponden a industria mediana en la ficha.
- **Divisorias interiores:**
  - La variante supone continuidad edificatoria entre las tres parcelas. La agrupación formal y la posibilidad de omitir retranqueos en las divisorias requieren confirmación urbanística y comercial; la colindancia mostrada por los GML no acredita ese derecho.
- **Límites de techo y ocupación:**
  - Techo edificable de ficha ($0{,}76\text{ m}^2/\text{m}^2$ sobre superficie catastral): **$13.363,84\text{ m}^2$**.
  - Ocupación máxima en planta baja ($80\%$): **$14.067,20\text{ m}^2$**.
  - Altura máxima publicada en ficha: **$15{,}00\text{ metros}$** (hasta 2 plantas). La referencia de medición de altura queda pendiente de ordenanza; la ficha no dice «a cumbrera».

---

## 4. Programa objetivo usado para dimensionar reservas

Las superficies de esta sección son el programa de referencia, no una
distribución comprobada. La propuesta dibujada y sus diferencias con este
programa se describen en el [informe](encaje-magaz.md).

1. **Huella edificada de la nave industrial ($7.451\text{ a }9.101\text{ m}^2$):**
   - Situada preferentemente en el cuerpo regular/trapezoidal central que ofrecen `M2-10` y `M2-11`, donde el ancho de parcela supera los $100\text{ m}$ entre viales y fondo.
   - Rectángulo base de nave que aloje:
     - Bloque de almacenamiento selectivo a 3 niveles ($4.811,06\text{ m}^2$, $58{,}6 \times 82{,}1\text{ m}$ aprox.).
     - Funciones adicionales cubiertas $A$ ($2.640\text{ a }4.290\text{ m}^2$: líneas de culata y cigüeñal, metrología CMM a 20 °C, taller de herramientas/mantenimiento, central de fluidos/virutas/residuos, vestuarios y oficinas).
2. **Circuito exterior de camiones y transporte pesado ($3.200\text{ a }4.800\text{ m}^2$):**
   - **Circuito perimetral pasante (*drive-through*):** se exploraron una calzada de $4{,}5\text{ m}$ (con sobreanchos en curvas con $R_{\text{ext}} \ge 12{,}5\text{–}14{,}5\text{ m}$) y una embocadura de doble sentido ($7{,}5\text{–}8{,}0\text{ m}$) en Calle Quiñones. La entrada y salida simultánea sin marcha atrás son objetivos pendientes de barrido, no resultados comprobados.
   - **Playa de muelles en diente de sierra (*sawtooth docks* a 45° o 60°):** fondo de maniobra compacto de $23\text{ a }29\text{ m}$ frente a los muelles de recepción y expedición.
   - **Franja lineal de desenganche rápido (*drop strip* de $4 \times 40\text{ m}$):** ubicada en paralelo al vial interior, donde los **dúo-tráileres de $32\text{ m}$ / $72\text{ t}$** y megacamiones EMS de $25{,}25\text{ m}$ desacoplan el segundo semirremolque y el *dolly* para atracar cada semirremolque estándar ($13{,}6\text{ m}$) por separado.
   - Aprovechamiento natural de la punta oriental en cuña de `M2-12` para el anillo de retorno/giro de vehículos pesados y zona de báscula/espera (*staging*).
3. **Aparcamiento de vehículos de personal y visitas:**
   - Se exploró un aparcamiento de $30\text{ a }40\text{ plazas}$, con posible ampliación, junto al acceso de personal. Esta dotación es una hipótesis de programa, no un mínimo normativo; la variante dibuja 32 plazas y su itinerario peatonal cruza el anillo de camiones, por lo que requiere diseño de seguridad.

---

## 5. Límites y fronteras de trabajo

- **No es un proyecto constructivo ni estructural:** Quedan fuera el cálculo de cimentaciones, estructura portante de nave, cerramientos, instalaciones eléctricas de detalle o proyectos contra incendios y saneamiento.
- **Nivel de detalle gráfico:** El croquis acotado y a escala documenta una comprobación geométrica preliminar; no certifica la viabilidad urbanística, la separación completa de flujos ni la operativa.
- **Límite del resultado:** Las dimensiones de circuito, embocadura, playa y desacople del apartado 4 son hipótesis y requieren barridos de los vehículos concretos. El RD 486/1997 exige separación de seguridad y dimensionado según uso, pero no prescribe esas anchuras ni una dotación de 30–40 plazas. El cruce peatonal desde el aparcamiento a través del anillo queda pendiente de diseño. El informe enlazado detalla las demás comprobaciones pendientes.
