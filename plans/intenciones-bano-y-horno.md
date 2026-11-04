# Baño de polímero y tramos de horno de R

Este archivo planifica tres datos que la receta de inducción todavía no
tiene. No acredita que se hayan cerrado. El documento dueño es
[rutas-fabricacion.md](../docs/rutas-fabricacion.md), con el cálculo en
[soluciones de procesos posteriores](../data/fabricacion/soluciones-procesos-posteriores.json).
La probeta física no se ejecuta. No se inventan cifras. No se selecciona
máquina en este trabajo, no se corre el análisis de elementos finitos y no
se redacta la memoria.

Lo ya decidido permanece: polímero en agua con inicio antes de 0,5 s;
concentración de ejemplo PAG al 5–10 % y presión de ducha 0,45±0,05 MPa;
permanencia de ejemplo de al menos 3.600 s a temperatura, dentro de
150–180 °C en aire. El total del cigüeñal sigue en 6.631,741 s + R.

## 1. Temperatura del baño

La tabla del cigüeñal de ejemplo en 42CrMo publica la concentración y la
presión de ducha. No publica la temperatura del baño.

Cerrar esta intención con una temperatura, o una banda, citada para un
temple de polímero en agua de un cigüeñal. Sirve un cigüeñal de ejemplo.
La cifra entra en el cálculo y en la ruta como hipótesis de estudio, junto
a la concentración ya adoptada.

Queda cerrada en negativo si las páginas abiertas se registran y ninguna
publica esa temperatura. Una alarma de agua, un aceite de temple o la
temperatura de un baño de agua sin polímero no cierran la intención.

## 2. Caudal volumétrico

La misma tabla publica 0,45±0,05 MPa de presión de ducha. Esa presión no
es un caudal en L/min.

Cerrar esta intención con un caudal volumétrico citado para la ducha de
inducción de un cigüeñal, o con un caudal y un área de paso publicados que
permitan calcularlo sin suponer el número de orificios ni su diámetro. El
resultado entra como hipótesis de estudio y no sustituye los 9×10 s de
temple ni los 180 s de enfriamiento.

Queda cerrada en negativo si las páginas abiertas dan presión, tiempo de
ducha o coeficiente de película y no dan caudal volumétrico ni el área
necesaria para obtenerlo.

## 3. Calentamiento y enfriamiento de horno dentro de R

R es carga, calentamiento, permanencia, enfriamiento y descarga. La
permanencia de ejemplo ya tiene suelo: al menos 3.600 s a temperatura,
dentro de 150–180 °C en aire. 177 °C cae en la banda y no es consigna
única. Ni 0 s ni 7.200 s liberan el ciclo. El calor residual de 180–220 °C
y el plazo de 4–8 h del cigüeñal de ejemplo son autorevenido y espera
máxima antes de revenir. No se suman a R. No se añade un horno de
obtención del +QT.

Cerrar esta intención con tiempos citados de calentamiento y de
enfriamiento para un alivio al aire en esa banda, separados de la
permanencia. Esos dos tiempos se anotan al lado del suelo de 3.600 s. R
sigue siendo la suma de sus cinco tramos y no pasa al modelo de planta.

Queda cerrada en negativo si la fuente solo da permanencia a temperatura,
o no publica un coeficiente de horno que permita calcular subida y bajada.
En ese caso el suelo de permanencia se conserva y los otros dos tramos
siguen sin cifra.
