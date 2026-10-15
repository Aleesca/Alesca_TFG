# Patrones de referencias IEEE para la memoria

Patrones para comprobar la salida de BibTeX de `TFG_Memoria/refs.bib`, generada con `\bibliographystyle{IEEEtran}`. No numeres la lista a mano ni uses `\nocite{*}`.

Un bloque es el orden literal de la guía: se rellena con los metadatos de la fuente y se conserva su puntuación. Lo que va entre paréntesis en el bloque es opcional y se omite si la fuente no lo trae. Si falta un dato, se corrige el metadato o el tipo de entrada. Una errata de la guía se señala y no se corrige el patrón en silencio.

Estos bloques fijan orden y puntuación. La cursiva no se escribe dentro del bloque. Las reglas de abajo valen para todos los tipos. Cada tipo solo añade el orden que le es propio y remite al cierre común cuando la fuente está en línea.

## Reglas comunes

El nombre propio va en iniciales y precede al apellido. Una entidad conserva su nombre. No pongas comas alrededor de `Jr.`, `Sr.` o `III`. En una publicación IEEE se listan todos los autores hasta seis; desde el séptimo, el primero y `et al.`. En una publicación no IEEE, `et al.` solo si la fuente no da el resto de los nombres. Cada número corresponde a una sola fuente.

Toda referencia lleva un año o, si no hay fecha, `(n.d.)` en el lugar de la fecha. Los meses dobles usan barra: `Jul./Aug. 2025`. La noticia lleva mes, día y año. La consulta lleva mes abreviado y día.

Entre comillas: título de artículo, ponencia, capítulo, informe, noticia, conjunto de datos, tesis y página web. Sin comillas: título de libro, revista, congreso, manual, norma y software.

Un hueco `State` o `USA` solo se rellena si la ciudad está en Estados Unidos.

La entrada termina en punto, salvo si termina en una URL. No añadas punto, espacios ni guiones ajenos a la dirección. El corte visual lo hace LaTeX. Si hay DOI o fecha de consulta, van antes de la URL. Ese cierre común admite:

```text
Accessed date. DOI. [Online]. Available: URL
Accessed date. [Online]. Available: URL
Accessed date. DOI.
DOI. URL
(No accessed date), DOI.
URL
```

La consulta se escribe `Accessed: Abbrev. month day, year.` En algunos ejemplos de la guía el punto cae dentro de `[Online.]`. En esta memoria manda la salida de `IEEEtran`.

Un archivo bajado de una web se cita por su tipo documental, no por el sitio. Una figura o un dato tomado de una fuente se atribuye en el pie o en el texto. Una revista de una sola palabra no se abrevia. Otra abreviatura de revista tiene que constar en la fuente; si no consta, se deja el título completo. El paréntesis que explica el nombre de una editorial no entra en la referencia. Los números entre corchetes los maqueta el estilo.

## Citas en el texto

El número va entre corchetes y antes del signo de puntuación: `Según [1]; como se demuestra en [2].` Puede funcionar como nombre: `Smith [4]` o `Smith [4] y Brown y Jones [5]`. Varias citas van sueltas: `[2], [4], [5]`. Un intervalo `[1]–[4]` se muestra `[1], [2], [3], [4]`. Con tres o más autores nombrados en la prosa: `Wood et al. [7]`. Se repite el número; no se usa `ibid.` ni `op. cit.`. Si hace falta la parte: `[3, Thm. 1]`, `[3, Lemma 2]`, `[3, pp. 5-10]`, `[3, eq. (2)]`, `[3, Fig. 1]`, `[3, Appendix I]`, `[3, Sect. 4.5]`, `[3, Ch. 2, pp. 5-10]`, `[3, Algorithm 5]`.

## Libro y capítulo

Libro: `J. K. Author, Title of Published Book. City, Country: Abbrev. of Publisher, year.`

La guía fija ese orden con ejemplos. Libro de ciudad estadounidense: `B. Klaus and P. Horn, Robot Vision. Cambridge, MA, USA: MIT Press, 1986.`

Capítulo: `J. K. Author, "Title of chapter in the book," in Title of Published Book, xth ed. City, Country: Abbrev. of Publisher, year, ch. x, sect. x, pp. xxx-xxx.`

Editor, si lo hay: `X. Editor, Ed.` tras el título del libro. Libro de editor: `X. Editor, Ed. Title of Published Book. City, Country: Abbrev. of Publisher, year.` Serie: `(Title of the Series)` tras el título. Traducción: `trans. J. K. Translator` tras el título. Obra no traducida: la editorial lleva `(in Language)`. En línea se añade el cierre común.

## Congreso

En actas: `J. K. Author, "Title of paper," in Abbreviated Name of Conf., City, Country, year, pp. xxx-xxx.`

Las actas publicadas llevan páginas. La sede entra si consta en la fuente. Editor: `X. Editor, Ed.` tras el nombre del congreso. Serie: `in Abbreviated Name of Conf. in Volume Title, in Series Title, ed., year, pp. xxx-xxx.` DOI o URL: cierre común.

Abreviaturas: `Proc.`, `Conf.`, `Symp.`, `Int.`. `Workshop` no se abrevia. El ordinal del nombre va en cifra: `1st`, `2nd`, `3rd`, `4th`. Se omiten `of the` y `on`. Una palabra sin abreviatura comprobada queda entera. Si el año ya está en el nombre, puede omitirse al final.

Presentada y no publicada en actas: `J. K. Author, "Title of paper," presented at the Abbreviated Name of Conf., City of Conf., Abbrev. State, Country, Month and day(s), year, Paper number.`

Solo en línea, sin actas: `J. K. Author. (Date). Title. Presented at Abbreviated Conf. title. [Type of Medium]. Available: site/path/file`

## Artículo de revista

`J. K. Author, "Name of paper," Abbrev. Title of Periodical, vol. x, no. x, pp. xxx-xxx, Abbrev. Month, year.`

DOI, consulta y URL siguen el cierre común. Número de artículo, también si la paginación es un `1-XX` falso: `vol. x, no. x, Abbrev. month, year, Art. no. xxx.` Otro idioma: `(in Language)` justo después del título.

*Early access*, sin volumen ni número: `J. K. Author, "Name of paper," Abbrev. Title of Periodical, early access, Abbrev. month, year, doi: xxx.` El patrón de la guía escribe un punto tras la revista (`Periodical.`) y el ejemplo inserta `early access` después del título abreviado. Se usa la fecha de publicación en línea y el DOI de esa versión del editor. Con volumen y número ya asignados, se usa la fecha de esa edición. Aceptado y todavía no en *early access*: `to be published`. Aún no aceptado: `submitted for publication`.

Preprint suelto: `J. K. Author, "Title of paper," year, arXiv number.` Sin preprint ni aceptación: `J. K. Author, "Title of paper," unpublished.`

## Informe

`J. K. Author, "Title of report," Abbrev. Name of Co., City, Country, Rep. xxx, year.`

En línea se añaden, si constan, volumen o número y el cierre común.

## Manual

El título no lleva comillas. Impreso: `Name of Manual/Handbook, x ed., Abbrev. Name of Co., City, Country, year, pp. xxx-xxx.`

En línea el año va entre paréntesis y el autor puede ser la entidad con su ciudad: `J. K. Author (or Abbrev. Name of Co., City of Co., Country). Name of Manual/Handbook, x ed. (year). Accessed: Date. [Online]. Available: http://www.url.com`

## Norma

`Title of Standard, Standard number, date.`

Si constan, el autor corporativo y el lugar van entre el número y la fecha. En línea se añade el cierre común.

## Tesis

`J. K. Author, "Title of thesis," M.S. thesis, Abbrev. Dept., Abbrev. Univ., City of Univ., Abbrev. State, year.`

El doctorado usa `Ph.D. dissertation` en el mismo hueco. Se mantiene `thesis` o `dissertation` tal como lo nombre la institución. En línea se añaden el país, si la guía lo trae en ese patrón, y el cierre común. La guía fuente escribe `theis` en un patrón doctoral: es errata y se lee `thesis`.

## Conjunto de datos

`Author, Date, Year. "Title of Dataset," distributed by Publisher/Distributor, http://url.com`

Con DOI se cierra en punto: `Author, Date, "Title of Dataset," Source, doi: xxx.` También vale `doi:` seguido de la URL de resolución. Hacen falta responsables, fecha, título, versión, distribuidor e identificador. Si eso no fija la instancia, se añade la fecha de consulta. En un paquete de datos y software, también el identificador, el repositorio y la versión.

## Software

`J. K. Author. Title of Software. Date Repository or Archive. (version or year). Publisher Name. Accessed: Date (when applicable). [Type of Medium]. Global Persistent Identifier. Available: site/path/file`

Se cita la versión usada, con identificador si existe, además del artículo que la describa.

## Página web y noticia

`J. K. Author. "Page Title." Website Title. Accessed: Abbrev. month day, year. [Online]. Available: URL`

Una fotografía u otro recurso en línea sin tipo propio usa este orden, con el archivo o la entidad como autor. Noticia impresa: `J. K. Author, "Title of the article," Title of the News Source, Month, Day, Year.` La noticia en línea y la entrada de blog añaden el cierre común; el blog pone su nombre en el lugar de la fuente.

## Documento jurídico

El nombre del caso va en cursiva en el texto. Conserva denominación oficial, órgano, número, fecha y publicación oficial. No copies la forma de un caso o código de Estados Unidos para normativa española o de la Unión Europea.
