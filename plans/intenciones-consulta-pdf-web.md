# Intenciones para consultar PDF encontrados en la web

Quiero que los subagentes puedan consultar los PDF nuevos que encuentren al
buscar en la web para el TFG. En el estudio de emplazamiento y al completar los
catálogos de maquinaria hemos tenido que revisar muchos informes, anexos y
fichas técnicas. Quiero reducir la cuota que se consume al leerlos y evitar que
cada subagente tenga que volver a descargar y procesar el mismo documento.

- Quiero que un subagente pueda pasar los enlaces encontrados y la pregunta que
  está investigando a una herramienta común. Si el PDF es público y tiene un
  enlace directo, que lo descargue por HTTPS. Si el enlace está dentro de un
  portal, que pueda localizarlo en la ficha o recurrir a un navegador cuando
  haga falta JavaScript. Firecrawl y Crawl4AI quedan como opciones para portales
  que requieran rastreo. Quiero que el flujo básico funcione sin contratar un
  servicio de pago.
- Quiero que la primera consulta devuelva la URL de origen, la página del PDF
  y un extracto relevante. Que se extraiga el texto por página y se use OCR si
  la capa de texto es insuficiente. El subagente debe poder abrir varias páginas
  o el PDF íntegro para comprobar una tabla, una curva o una condición que figure
  en otro apartado.
- Quiero compartir una caché local de los originales y del texto extraído,
  con URL, fecha de descarga y huella del archivo. Cuando se decida incorporar
  una fuente al proyecto, se hará con el
  [gestor de fuentes del TFG](../docs/gestion-fuentes.md).
- Quiero poder localizar pasajes por términos exactos, como códigos y modelos,
  y también por significado cuando el documento use otro vocabulario. La
  búsqueda por texto es suficiente para montar el primer flujo. La semántica se
  puede añadir después para localizar páginas del mismo original.

Para dar por bueno el primer flujo, quiero comprobar con un informe de
emplazamiento y un catálogo de maquinaria encontrados en la web que se puede
llegar desde el enlace hasta la página que respalda el dato y volver al original
para verificarlo. No hace falta medir el ahorro de cuota.
