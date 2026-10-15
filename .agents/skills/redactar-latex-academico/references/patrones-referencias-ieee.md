# Patrones de referencias IEEE para la memoria

Patrones para comprobar la salida de BibTeX. Van en `TFG_Memoria/refs.bib` y se generan con `\bibliographystyle{IEEEtran}`. No se numera la lista a mano ni se usa `\nocite{*}`.

Si falta un campo, se corrige el metadato o el tipo de entrada. No se inventan abreviaturas de revista. Un archivo bajado de una web se cita por su tipo documental, no por el sitio. Una figura o un dato tomado de una fuente se atribuye en el pie o en el texto.

Los bloques conservan el orden y la puntuación de la guía. Una errata se señala y no se corrige el patrón en silencio.

## Citas dentro del texto

- Los números aparecen entre corchetes y antes del signo de puntuación:
  `Según [1]; como se demuestra en [2].`
- Una referencia puede desempeñar función nominal: `Smith [4]` o
  `Smith [4] y Brown y Jones [5]`.
- Las citas múltiples se escriben de forma explícita: `[2], [4], [5]`.
  La guía excluye los intervalos con raya; `[1]–[4]` debe mostrarse como
  `[1], [2], [3], [4]`.
- Cuando en la redacción se nombran tres o más autores, se usa `et al.`:
  `Wood et al. [7]`.
- Para señalar una parte concreta se emplean los patrones literales siguientes:
  `[3, Thm. 1]`, `[3, Lemma 2]`, `[3, pp. 5-10]`, `[3, eq. (2)]`,
  `[3, Fig. 1]`, `[3, Appendix I]`, `[3, Sect. 4.5]`,
  `[3, Ch. 2, pp. 5-10]` y `[3, Algorithm 5]`.
- No se usan `ibid.` ni `op. cit.`; se repite el número de la referencia y se
  añade, cuando proceda, la parte concreta.

## Reglas generales de la lista de referencias

- El nombre propio de autor o editor se reduce a iniciales y precede a los
  apellidos.
- No se insertan comas alrededor de `Jr.`, `Sr.` o `III`.
- En publicaciones IEEE se enumeran todos los autores hasta seis. Con más de
  seis, se muestra el primer autor seguido de `et al.`. En publicaciones no
  IEEE se admite `et al.` si la fuente no proporciona los nombres restantes.
- Cada número corresponde a una sola referencia; no se combinan varias fuentes
  en una entrada.
- Toda referencia contiene al menos un año de publicación o, cuando corresponda,
  el año de consulta. Si no existe fecha, la guía prescribe `(n.d.)` en la
  posición de la fecha.
- Las referencias terminan en punto salvo cuando terminan en una URL. Si hay
  DOI o fecha de consulta y también URL, esos datos preceden a la URL.
- Los meses dobles se separan con barra: `Jul./Aug. 2025`.
- En artículos se comprueban volumen, número, mes, páginas o número de artículo
  y DOI en la fuente de registro. Para artículos *early access* se usa la fecha
  de publicación en línea.
- Los títulos de revistas de una sola palabra no se abrevian. Las abreviaturas
  de revistas se contrastan con el título de la publicación y sus metadatos
  editoriales. Si no hay una abreviatura comprobada, se conserva el título
  completo; no se inventan abreviaturas a partir de las tablas de la guía.
- En la lista, los números de referencia se alinean a la izquierda en una
  columna propia, entre corchetes y en la misma línea que la entrada. La
  maquetación se delega al estilo bibliográfico.
- Una referencia impresa que también tenga URL puede añadirla al final, después
  de los datos de publicación.

## Patrones por tipo documental

### Blogs

**Entrada de blog — literal**

```text
J. K. Author, "Title of the post," Title of the Blog, Month, Day, Year. [Online]. Available: http://www.url.com
```

### Libros y capítulos

**Libro o capítulo de libro — patrón rotulado `Book` en la guía, literal**

```text
J. K. Author, "Title of chapter in the book," in Title of Published Book, xth ed. City of Publisher, (only U.S. State), Country: Abbrev. of Publisher, year, ch. x, sect. x, pp. xxx-xxx.
```

El patrón literal corresponde en realidad a un capítulo. Para un libro completo,
la guía documenta el orden mediante ejemplos, como `B. Klaus and P. Horn, Robot
Vision. Cambridge, MA, USA: MIT Press, 1986.`

**Libro o monografía en línea — literal**

```text
J. K. Author, "Title of chapter in the book," in Title of Published Book, xth ed. City of Publisher, State, Country: Abbrev. of Publisher, year, ch. x, sect. x, pp. xxx-xxx. [Online]. Available: http://www.web.com
```

**Publicación en otro idioma, no traducida — literal**

```text
J. K. Author, "Title of chapter in the book," in Title of Published Book, X. Editor, Ed., xth ed. City of Publisher, State (only U.S.), Country: Abbrev. of Publisher (in Language), year, ch. x, sect. x, pp. xxx-xxx.
```

**Publicación traducida — literal**

```text
J. K. Author, "Title of chapter in the book," in Title of Published Book, trans. J. K. Translator. City of Publisher, State (only U.S.), Country: Abbrev. of Publisher, year, ch. x, sect. x, pp. xxx-xxx.
```

**Capítulo con título — literal**

```text
J. K. Author, "Title of chapter in the book," in Title of Published Book, X. Editor, Ed., City of Publisher, State (only U.S.), Country: Abbrev. of Publisher, year, ch. x, sect. x, pp. xxx-xxx.
```

**Capítulo en libro editado — literal**

```text
J. K. Author, "Title of chapter in the book," in Title of Published Book, X. Editor, Ed., City of Publisher, State (only U.S.), Country: Abbrev. of Publisher, year, pp. xxx-xxx.
```

**Libro editado — literal**

```text
X. Editor, Ed. Title of Published Book. City of Publisher, State (only U.S.), Country: Abbrev. of Publisher, year.
```

**Libro con serie, volumen y edición — literal**

```text
J. K. Author, "Title of chapter in the book," in Title of Published Book (Title of the Series), X. Editor, Ed., xth ed. City of Publisher, State (only U.S.), Country: Abbrev. of Publisher, year, ch. x, sect. x, pp. xxx-xxx.
```

### Congresos y actas

**Ponencia presentada, no publicada en actas — literal**

```text
J. K. Author, "Title of paper," presented at the Abbreviated Name of Conf., City of Conf., Abbrev. State, Country, Month and day(s), year, Paper number.
```

**Artículo publicado en actas impresas — literal**

```text
J. K. Author, "Title of paper," in Abbreviated Name of Conf., (location of conference is optional), (Month and day(s) if provided) year, pp. xxx-xxx.
```

**Artículo en actas con DOI — literal**

```text
J. K. Author, "Title of paper," in Abbreviated Name of Conf., (location of conference is optional), year, pp. xxx-xxx, doi: xxx.
```

**Actas con editores — literal**

```text
J. K. Author, "Title of paper," in Abbreviated Name of Conf., X. Editor, Ed. (location of conference is optional), year, pp. xxx-xxx.
```

**Actas con ubicación — literal**

```text
J. K. Author, "Title of paper," in Abbreviated Name of Conf., City, State, Country, year, pp. xxx-xxx.
```

**Actas con serie, volumen y edición — literal**

```text
J. K. Author, "Title of paper," in Abbreviated Name of Conf. in Volume Title, in Series Title, ed., year, pp. xxx-xxx.
```

**Ponencia en línea — literal**

```text
J. K. Author. (Date). Title. Presented at Abbreviated Conf. title. [Type of Medium]. Available: site/path/file
```

**Artículo en actas en línea — literal**

```text
J. K. Author, "Title of paper," in Abbreviated Name of Conf., (location of conference is optional), year, pp. xxx-xxx. [Online]. Available: http://www.url.com
```

La guía exige páginas para los trabajos publicados en actas y usa las
abreviaturas `Proc.`, `Conf.`, `Symp.`, `Workshop`, `Int.`, etc. Si el ordinal
forma parte del nombre del congreso, se expresa numéricamente (`1st`, `2nd`,
`3rd`, `4th`). El nombre del congreso omite normalmente artículos y
preposiciones como `of the` y `on`; se mantienen completas las palabras sin
abreviatura comprobada. Se incluye la sede cuando consta en la fuente; para
una ciudad estadounidense se añade el estado y `USA`. Si el año ya aparece en
el nombre del congreso, la guía permite omitirlo al final de la referencia.

### Cursos y material docente

**Curso en línea — literal**

```text
Name of University. (Year). Title of course. [Online]. Available: URL
```

**Dossier de curso — literal**

```text
J. K. Instructor. Title of coursepack. (Semester). Title of course. University/Publisher location: University/Publisher name.
```

### Conjuntos de datos

**Conjunto de datos — literal**

```text
Author, Date, Year. "Title of Dataset," distributed by Publisher/Distributor, http://url.com (or if DOI is used, end with a period)
```

**Con DOI — literal**

```text
Author, Date, "Title of Dataset," Source, doi: xxx.
```

**Con DOI expresado como URL de resolución — literal**

```text
Author, Date, "Title of Dataset," Source, doi: URL.
```

**Con dirección web — literal**

```text
Author, Date, "Title of Dataset," Source. [Online]. Available: http://www.url.com
```

Responsables, fecha, título, versión, distribuidor y DOI o URL. Si eso no identifica la instancia, añade la fecha de consulta. En un paquete de datos y software, también el identificador, el repositorio y la versión.

### Manuales, *handbooks* y material de clase

**Handbook — literal**

```text
Name of Manual/Handbook, x ed., Abbrev. Name of Co., City of Co., Abbrev. State, year, pp. xxx-xxx.
```

**Notas de clase — literal**

```text
J. K. Author. (Year). Title of lecture [Type of Medium]. Available: URL
```

**Clase en línea — literal**

```text
University name. (year). Title of lecture. [Type of Medium]. Available: URL
```

**Manual en línea, patrón general — literal**

```text
J. K. Author (or Abbrev. Name of Co., City of Co. Abbrev. State, Country). Name of Manual/Handbook, x ed. (year). Accessed: Date. [Online]. Available: http://www.url.com
```

**Manual impreso — literal**

```text
Name of Manual/Handbook, x ed., Abbrev. Name of Co., City of Co., Abbrev. State, Country, year, pp. xxx-xxx.
```

### Documentos jurídicos

Los ejemplos siguientes son estadounidenses. El nombre del caso va en cursiva en el texto.

**Decisión del Tribunal Supremo de EE. UU. — ejemplo documental**

```text
Olmstead v. United States, U.S. Reports, vol. 277, 1928, p. 438.
```

**Decisión de tribunal inferior — ejemplo documental**

```text
U.S. v. Councilman, Federal Supplement, 2nd Series, vol. 245, 2003, p. 321 (U.S. District Court for the District of Mass.).
```

**Ley estadounidense — ejemplo documental**

```text
U.S. Code, Title 18, section 3123(a)(1),(2), 2000 and 2002 Supplement.
```

No traslades estos ejemplos a normativa española o de la Unión Europea. Conserva denominación oficial, órgano, número, fecha y publicación oficial.

### Noticias

**Noticia impresa — literal**

```text
J. K. Author, "Title of the article," Title of the News Source, Month, Day, Year.
```

**Noticia en línea — literal**

```text
J. K. Author, "Title of the article," Title of the News Source, Month, Day, Year. [Online]. Available: http://www.url.com
```

### Vídeo en línea

**Vídeo — literal**

```text
Video Owner/Creator, Location (if available). Title of Video: In Initial Caps. (Release date). Accessed: Month Day, Year. [Online Video]. Available: http://URL.onlinevideo.org
```

### Patentes

**Patente estadounidense — literal**

```text
J. K. Author, "Title of patent," U.S. Patent x xxx xxx, Abbrev. Month, day, year.
```

**Patente de otro país — literal**

```text
J. K. Author, "Title of patent," Country Patent xxx, Abbrev. Month, day, year.
```

**Patente en línea — literal**

```text
Name of the invention, by inventor's name. (year, month day). Patent Number [Type of medium]. Available: site/path/file
```

Se conserva el día del mes. Si la fuente presenta varias fechas, la guía indica
usar la fecha de concesión (*issued date*).

### Artículos de revista y otras publicaciones periódicas

**Artículo con paginación — literal**

```text
J. K. Author, "Name of paper," Abbrev. Title of Periodical, vol. x, no. x, pp. xxx-xxx, Abbrev. Month, year.
```

**Artículo con DOI — literal**

```text
J. K. Author, "Name of paper," Abbrev. Title of Periodical, vol. x, no. x, pp. xxx-xxx, Abbrev. Month, year, doi: xxx.
```

**Artículo identificado por número de artículo — literal**

```text
J. K. Author, "Name of paper," Abbrev. Title of Periodical, vol. x, no. x, Abbrev. month, year, Art. no. xxx.
```

Un número único largo o una falsa paginación `1-XX` puede ser un número de
artículo y debe comprobarse en la publicación.

**Artículo *early access* — literal**

```text
J. K. Author, "Name of paper," Abbrev. Title of Periodical., Abbrev. month, year, doi: xxx.
```

El ejemplo de la guía añade `early access` después del título abreviado de la
revista. Cuando existe una versión anticipada del editor, se cita esa versión de
registro, no el preprint de arXiv, y se incluye el DOI. Se usa su fecha de
publicación en línea; para un artículo ya incorporado a volumen y número se
usa la fecha de esa edición.

**Artículo en otro idioma — literal**

```text
J. K. Author, "Name of paper," (in Language), Abbrev. Title of Periodical, vol. x, no. x, Abbrev. month, year, Art. no. xxx.
```

**Artículo periódico en línea — literal**

```text
J. K. Author, "Name of paper," Abbrev. Title of Periodical, vol. x, no. x, pp. xxx-xxx, Abbrev. Month, year. Accessed: Month, Day, Year, doi: 10.1109.XXX.123456. [Online]. Available: site/path/file
```

**Número de revista virtual — literal**

```text
Name(s) of Ed(s)., "Title of Issue," in Title of Journal, Abbrev. month year. [Online]. Available: URL
```

La guía distingue además `to be published` para trabajos aceptados o
programados que todavía no son *early access*, y `submitted for publication`
para trabajos aún no aceptados. En `IEEE Transactions` se comprueban el número
de fascículo y el mes si faltan. Antes de 1988, algunos volúmenes de estas
revistas llevaban el acrónimo de la publicación, como `vol. AC-26`; esa
convención no se aplica a `Proceedings of the IEEE`.

### Informes

**Informe impreso — literal**

```text
J. K. Author, "Title of report," Abbrev. Name of Co., City of Co., Abbrev. State, Country, Rep. xxx, year.
```

**Informe en línea — literal**

```text
J. K. Author, "Title of report," Company, City, State, Country, Rep. no., (optional: vol./issue), Date. Accessed: Date. [Online]. Available: site/path/file
```

### Software

**Software — literal**

```text
J. K. Author. Title of Software. Date Repository or Archive. (version or year). Publisher Name. Accessed: Date (when applicable). [Type of Medium]. Global Persistent Identifier. Available: site/path/file
```

Cita la versión usada, con identificador si existe, además del artículo que la describa.

### Normas técnicas

**Norma con autor corporativo y ubicación — literal**

```text
Title of Standard, Standard number, Corporate author, location, date.
```

**Norma sin esos datos — literal**

```text
Title of Standard, Standard number, date.
```

**Norma en línea — literales**

```text
Title of Standard, Standard number, Corporate author, location, date. [Online]. Available: http://www.url.com
Title of Standard, Standard number, date. [Online]. Available: http://www.url.com
```

### Tesis y trabajos académicos

**Tesis de máster — literal**

```text
J. K. Author, "Title of thesis," M.S. thesis, Abbrev. Dept., Abbrev. Univ., City of Univ., Abbrev. State, year.
```

**Tesis doctoral — literal**

```text
J. K. Author, "Title of dissertation," Ph.D. dissertation, Abbrev. Dept., Abbrev. Univ., City of Univ., Abbrev. State, year.
```

**Tesis de máster en línea — literal**

```text
J. K. Author, "Title of thesis," M.S. thesis, Abbrev. Dept., Abbrev. Univ., City of Univ., Abbrev. State, Country, year. [Online]. Available: http://www.url.com
```

**Tesis doctoral en línea — literales**

```text
J. K. Author, "Title of dissertation," Ph.D. dissertation, Abbrev. Dept., Abbrev. Univ., City of Univ., Abbrev. State, Country, year. [Online]. Available: http://www.url.com
J. K. Author, "Title of theis," Ph.D. thesis, Abbrev. Dept., Abbrev. Univ., City of Univ., Abbrev. State, Country, year. [Online]. Available: http://www.url.com
```

`theis` es una errata de la guía fuente y debe leerse `thesis`. La propia guía
indica respetar `thesis` o `dissertation` tal como lo denomine la institución o
la persona autora; no se cambia solo por inferir el nivel académico.

### Documentos gubernamentales

**Documento legislativo estadounidense — literal**

```text
Legislative body. Number of Congress, Session. (year, month day). Number of bill or resolution, Title. [Type of medium]. Available: site/path/file
```

### Obras no publicadas y preprints

**Comunicación privada — literal**

```text
J. K. Author, private communication, Abbrev. Month, year.
```

**Trabajo no publicado — literal**

```text
J. K. Author, "Title of paper," unpublished.
```

**Preprint de arXiv — literal**

```text
J. K. Author, "Title of paper," year, arXiv number.
```

### Sitios web y redes sociales

**Página web — literal**

```text
First Name Initial(s) Last Name. "Page Title." Website Title. Date Accessed. [Online]. Available: Web Address.
```

Fecha como `Accessed: Abbrev. month and day, year.` En los ejemplos el punto va dentro de `[Online.]`. En el TFG manda la salida de `IEEEtran`: autor o entidad, título, sitio, fecha de consulta y URL.

**Red social — patrón documentado mediante ejemplo**

```text
P. Costanzo, "Clemson orange uniforms are messing with the color on my TV. And apparently messing with the ND offense, too." Twitter. Accessed Apr. 19, 2021. [Online.] Available: https://twitter.com/PaulCostanzo/status/817826295707041793
```

## Referencias en línea: orden y puntuación

La guía admite estas combinaciones literales al final de una referencia:

```text
Accessed date. DOI. [Online]. Available: URL
Accessed date. [Online]. Available: URL
Accessed date. DOI.
DOI. URL
(No accessed date), DOI.
URL
```

No añadas punto tras una URL final ni espacios o guiones que no estén en la dirección. El corte visual lo hace LaTeX.

## Abreviaturas y editoriales

Abrevia solo con una forma comprobada en la propia fuente. El texto entre paréntesis de una editorial explica el nombre completo y no entra en la referencia.
