# Cesta de revenido · 36 cigüeñales

Abrir [cesta-revenido.f3d](fusion/cesta-revenido.f3d) para editar la cesta. La
[vista general](fusion/conjunto.png) la muestra cargada.

Es una **propuesta geométrica propia**, no un útil validado ni un producto
comercial. No se ha encontrado plano público de una cesta para cigüeñales. Está
pensada para el [Nabertherm W 2200/60 A](../nabertherm-w2200/README.md) y para
tomarla por debajo con el [PUDU MP2000](../pudu-mp2000/README.md).

| Geometría | Procedencia |
| --- | --- |
| Límites de 1.000 × 2.250 × 1.000 mm y 1.500 kg brutos | Horno, según el catálogo de Nabertherm. Con 36 piezas de 30,413 kg quedan 405 kg para la tara. |
| Cesta de 2.200 × 952 × 980 mm | Diseño propio. Deja 25 mm por extremo, 24 mm por lado y 20 mm arriba. |
| Base con cuatro apoyos por lado, 100 mm libres y 690 mm entre patas centrales | Diseño propio para horquillas de 620 mm de ancho a 80 mm de altura. Quedan 35 mm por lado y 20 mm por encima. |
| Cuatro bandejas apiladas con postes y centradores | Diseño propio. Cada bandeja se carga por arriba antes de colocar la siguiente. |
| Nueve cigüeñales por bandeja, tumbados a lo ancho y apoyados en V por los apoyos 1 y 5 | Diseño propio. La [patente CN115505716A](https://patents.google.com/patent/CN115505716A/en) usa bloques en V en los apoyos y muñequillas de un cigüeñal. |
| Acero S235 | Nabertherm lo ofrece de serie en [cestas para tratar fundición de aluminio](https://nabertherm.com/en/products/compact-plants-automated-heat-treatment-aluminum). Su uso aquí, a 150–180 °C, es una deducción. |
| Cigüeñal | [Preforma del estudio](../../cad/estudio/preforma-ciguenal-estudio.step). El conjunto lleva una copia aligerada, sin radios ni taladros, para reducir la malla del simulador. |

## Comprobación geométrica

- Caben los 36 cigüeñales. La tara del modelo es de 248 kg con acero de
  7.850 kg/m³, sin soldaduras ni pintura.
- La separación es de 94 mm entre bridas de la misma bandeja, con un paso de
  250 mm, y de 60 mm entre envolventes de bandejas contiguas, con un paso de
  220 mm.
- La [referencia de carga de cestas](https://www.heat-treat-doctor.com/documents/Howtoloadparts.pdf),
  p. 18, orienta a más de 76 mm en horizontal y 51 mm en vertical para piezas de
  más de 102 mm, y a un hueco del 25 al 75 % del diámetro. La propuesta queda
  dentro. Las pletinas y los travesaños ocupan parte de esos huecos.
- No hay solapes entre sólidos, comprobado con la preforma y con la copia
  aligerada.

El origen está en el suelo, en el centro de la cesta. El lado de 2.200 mm sigue el
eje X y las horquillas entran por cualquiera de los lados largos, en Y. La carga
está en el componente `06 Cigüeñales`, que se puede ocultar.

## Limitaciones

- **El MP2000 no puede dejarla en el carro.** La chapa de apoyo del carro está a
  640 mm en el modelo del horno, cota reconstruida, y las horquillas llegan a
  200 mm. Con 100 mm de paso bajo la cesta, el MP2000 la levanta unos 100 mm.
  Hace falta una mesa elevadora, una estación de transferencia u otro equipo de
  elevación, sin elegir.
- No hay cálculo resistente ni de vuelco. El MP2000 la toma por el centro y los
  extremos quedan en voladizo.
- Faltan el reparto de la carga sobre el carro, el flujo de aire, la uniformidad
  de temperatura y el efecto del apoyo en V sobre las pistas templadas.
- Faltan los puntos de izado de las bandejas y el medio para cargarlas.
