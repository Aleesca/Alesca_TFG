# Intenciones para completar el respaldo documental del emplazamiento

## Objeto

Se pretende completar y comprobar el respaldo documental de las afirmaciones
que sostienen la comparación de emplazamientos, comenzando por la seguridad
patrimonial de los seis parques. La intención es que pueda seguirse la relación
entre cada documento consultado, la medida que acredita, la nota asignada y su
efecto en la elección. La incorporación de citas deberá acompañarse de una
comprobación de su contenido y alcance.

## Problemática identificada

La comparación había atribuido puntuaciones puntuales a medidas de seguridad
cuyo respaldo documental resultó insuficiente. Algunas referencias describen
redes generales del parque, anuncios de contratación o suministros de material;
otras se refieren a tráfico urbano, obras o recintos particulares. Esos
documentos no permiten confirmar por sí solos que las medidas valoradas estén
instaladas y sean atribuibles al conjunto del parque industrial.

El criterio distingue cuatro medidas: iluminación de viales, control de
accesos, videovigilancia y vigilancia presencial organizada. Según la
[rúbrica vigente](../data/emplazamiento/criterios-usuario.json), cada medida
acreditada aporta 25 puntos. Una medida desconocida conserva su contribución
entre cero y 25 puntos; solo una ausencia expresamente comprobada permite
fijarla en cero. Por tanto, no encontrar documentación no demuestra que una
medida no exista ni que el emplazamiento sea inseguro.

En el estado documental contrastado el 19 de octubre de 2026, tras una segunda
pasada de gestores, contratación y notas oficiales, se acredita el alumbrado de
PLATEA y PLAZA. PLATEA queda además fechado: el Gobierno de Aragón informa de
que estaba en servicio al terminar la primera fase y da por finalizada su
renovación el 19 de enero de 2024. El aviso de corte de cable y el vallado de
la terminal ferroviaria no suman otras medidas. PLAZA conserva la publicación
de unas 1.200 farolas, sin fecha editorial. Ambos intervalos siguen en 25 a
100 puntos. Magaz, Ircio, PLISAN y A Reigosa conservan intervalos de cero a
100 puntos. La adjudicación de Magaz de 22 de septiembre de 2026 para sustituir
luminarias no tiene fin de contrato ni pliego recuperado. Los suministros de
Ircio, el anuncio de contrato de PLISAN de 2017 y el artículo 69 del proyecto
de A Reigosa no certifican instalaciones en servicio. Las fuentes, sus límites
y las atribuciones descartadas están en
[residuos-seguridad.json](../data/emplazamiento/residuos-seguridad.json).

## Consecuencia para la comparación

El [balance vigente](../results/emplazamiento/balance-criterios.json) mantiene
en Magaz A.2 la mayor cota inferior, pero su intervalo se solapa con los de
PLATEA y A Reigosa. En consecuencia, no queda demostrada una superioridad
numérica de Magaz frente a todas las alternativas para cualquier combinación
de las notas desconocidas.

Se conserva la elección de la variante escalonada de Magaz A.2, aceptada el
18 de octubre de 2026 y recogida en
[intenciones-cierre-emplazamiento.md](intenciones-cierre-emplazamiento.md).
Completar el respaldo de seguridad no reabre los requisitos A-01 a A-07 ni
modifica por sí mismo esa decisión. Sí exige que su justificación distinga
la elección aceptada de la robustez que realmente demuestra la comparación.

## Intenciones para resolver el problema

La comprobación prioritaria de seguridad se ejecutó el 19 de octubre de 2026
sin modificar notas, pesos ni el balance. Queda abierta la confirmación que
falta en cada medida no acreditada y, después, la revisión de citas de los
demás criterios.

1. **Completar la evidencia de cada medida y parque.** Se buscarán documentos
   de gestores, entidades de conservación, administraciones o prestadores
   identificados que permitan confirmar su existencia y alcance. Las noticias
   y los índices de búsqueda podrán servir para localizar originales, sin
   presentar como leído un documento que no se haya recuperado.
2. **Comprobar qué acredita cada fuente.** Se distinguirán las instalaciones
   existentes de las previstas o licitadas, y los servicios comunes del parque
   de los de una empresa, aparcamiento u otro recinto concreto. Se conservarán
   la entidad responsable, la fecha del documento y de consulta, el enlace y
   el apartado que respalda la afirmación. La lectura de matrículas no se
   contará automáticamente como una segunda medida independiente de la
   videovigilancia ni como autorización de entrada.
3. **Aplicar la misma rúbrica a las seis alternativas.** Se mantendrán los
   quince criterios, sus pesos y las reglas de puntuación. Las medidas que
   sigan siendo desconocidas conservarán intervalos, sin convertir la falta
   de información en una ausencia comprobada ni en una prestación confirmada.
4. **Actualizar conjuntamente evidencia y resultados.** Cuando una fuente
   permita modificar una nota, se actualizarán la
   [matriz de evaluación](../data/emplazamiento/comparacion-criterios.json), el
   balance, la [sensibilidad](../results/emplazamiento/sensibilidad-pesos-directos.json)
   y las explicaciones de la memoria que dependan de esos resultados.
5. **Continuar la revisión bibliográfica del emplazamiento.** Hecha el
   19 de octubre de 2026 para los criterios distintos de la seguridad y para
   las cifras externas de las alternativas. Las tarifas, salarios, series
   meteorológicas, códigos de residuos, tipos fiscales, tarifas de agua y el
   mapa regional de ayudas quedan citados junto a la afirmación. Los recuentos
   de distribuidores, competencia y formación, las distancias ya atribuidas a
   su motor de rutas y las notas de la rúbrica siguen como cálculo propio.
   Queda sin artículo identificado la ocupación del 70\,\% y la edificabilidad
   de 0,85 m²/m² usadas como hipótesis en A Reigosa. La tabla salarial
   gallega citada es una reproducción, no el boletín provincial. La tarifa de
   agua de Magaz procede de una noticia, no de la ordenanza.

Confirmación que sigue faltando, sin convertir la laguna en ausencia:

- Magaz: pliego o acta del expediente 437/2026, y documento de control de
  accesos, videovigilancia o vigilancia presencial del parque.
- Ircio: recepción o inventario del alumbrado, y las otras tres medidas.
- PLATEA: instalación ya operativa de videovigilancia, control de accesos o
  vigilancia presencial; la contratación municipal de 2026 no basta.
- PLAZA: documento primario de la entidad de conservación o de APL sobre
  cámaras, control de entrada o rondas; la noticia de 2017 y la lectura de
  matrículas no cierran esas medidas. Fecha editorial de las farolas.
- PLISAN: acta de recepción del alumbrado de la fase urbanizada y las otras
  tres medidas.
- A Reigosa: acta, presupuesto de la entidad o resolución de ayuda que
  acredite alumbrado, cámaras o vigilancia nocturna en servicio.

Para la búsqueda y las cuestiones que surjan de ella se seguirá el reparto de
subagentes indicado en [AGENTS.md](../AGENTS.md).

## Condición de cierre

El respaldo de una medida se dará por completado cuando el documento recuperado
permita justificar su estado y la puntuación correspondiente, con su ámbito y
sus límites temporales identificados. Si sigue sin poder acreditarse, se
precisará qué confirmación falta y se mantendrá el intervalo; esa medida no se
presentará como documentalmente resuelta.

La revisión deberá permitir explicar la elección y su incertidumbre sin
atribuir servicios no comprobados ni afirmar una separación entre alternativas
que las cotas no demuestren. Al incorporar nueva evidencia, se actualizará este
documento para que las intenciones pendientes y el estado descrito sigan
correspondiendo a los archivos vigentes.
