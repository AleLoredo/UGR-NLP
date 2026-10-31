# Scraper de letras.com

Script en Python que lee nombres de canciones desde un archivo CSV, busca cada una en el buscador de [letras.com](https://www.letras.com), abre el primer resultado válido y guarda el texto del contenedor `<div class="lyrics-original">` en un archivo `.txt`.

Está pensado para funcionar en **macOS** y usa **Playwright** para controlar el navegador.

---

## ¿Por qué Playwright y no Selenium?

- **Instalación simple en macOS.** `pip install playwright` y `playwright install chromium` descargan un navegador propio, versionado junto con la librería. Con Selenium se depende del Chrome instalado y de que el driver coincida con su versión.
- **Esperas automáticas.** El buscador de letras.com carga los resultados dinámicamente con JavaScript. Playwright espera solo a que los elementos estén disponibles; en Selenium hay que armar `WebDriverWait` a mano, causa típica de scrapers frágiles.
- **Más rápido y liviano.** Se reutiliza una sola instancia del navegador para recorrer todo el CSV.
- **Mejores herramientas de depuración.** `playwright codegen letras.com` graba clics y genera selectores, y el *trace viewer* muestra paso a paso dónde falló algo.

Selenium solo tendría sentido si ya existe infraestructura armada con él o se necesita un navegador poco común.

### Enfoque híbrido (opcional)

Una alternativa más rápida es usar Playwright solo para la búsqueda (la parte con JavaScript) y descargar las páginas de letra con `requests` + `BeautifulSoup`, ya que suelen venir renderizadas desde el servidor. Si el patrón de URL es predecible (`letras.com/artista/cancion/`), en muchos casos incluso se puede saltear el buscador.

---

## Instalación

```bash
python3 -m venv venv
source venv/bin/activate
pip install playwright
playwright install chromium
```

Requiere Python 3.10 o superior.

---

## Formato del CSV

El CSV debe tener al menos una columna con el título de la canción. Se recomienda agregar una columna con el artista, porque buscar solo por título suele traer versiones de otros intérpretes.

Ejemplo:

```csv
cancion,artista
Nombre de la canción,Nombre del artista
Otra canción,Otro artista
```

El separador (`,`, `;` o tabulación) se detecta automáticamente. Si falta alguna de las columnas indicadas, el script avisa y muestra las columnas encontradas.

---

## Uso

```bash
# CSV con una columna "cancion"
python scraper_letras.py canciones.csv

# Columnas con otros nombres y columna de artista (más preciso)
python scraper_letras.py canciones.csv --col-cancion titulo --col-artista artista

# Ver el navegador mientras trabaja (útil la primera vez)
python scraper_letras.py canciones.csv --visible

# Carpeta de salida y pausa personalizadas
python scraper_letras.py canciones.csv --salida letras --pausa 4
```

### Opciones

| Opción | Descripción | Valor por defecto |
|---|---|---|
| `csv` | Archivo CSV de entrada | — |
| `--col-cancion` | Columna con el título | `cancion` |
| `--col-artista` | Columna con el artista (opcional) | — |
| `--salida` | Carpeta de salida | `letras` |
| `--pausa` | Pausa base entre canciones, en segundos | `3` |
| `--timeout` | Tiempo máximo de espera por página, en segundos | `15` |
| `--visible` | Muestra el navegador | desactivado |
| `--sobrescribir` | Vuelve a descargar letras ya guardadas | desactivado |

---

## Qué genera

Dentro de la carpeta de salida (`letras/` por defecto):

- **Un `.txt` por canción**, con nombre `artista - titulo.txt`, respetando los saltos de línea entre estrofas.
- **`resultados.csv`**: resumen con la URL usada y el estado de cada canción:
  - `ok`: letra guardada.
  - `no_encontrada`: el buscador no devolvió resultados válidos.
  - `sin_letra`: se abrió la página pero no se encontró `div.lyrics-original`.
  - `omitida`: el archivo ya existía.
  - `error: ...`: ocurrió una excepción (se continúa con la siguiente).
- **`scraper.log`**: registro detallado de la ejecución.

---

## Características

- Detección automática del separador del CSV.
- Omite canciones ya descargadas: si el proceso se corta, se puede relanzar sin repetir trabajo.
- Pausas aleatorias entre canciones (por defecto entre 3 y 6 segundos) para no saturar el sitio.
- Cierra el banner de cookies si aparece.
- Nombres de archivo normalizados y seguros para macOS.

---

## Verificación en la primera corrida

Los resultados del buscador de letras.com se cargan con JavaScript, por lo que su estructura exacta puede variar. El script toma el **primer enlace con forma `letras.com/artista/cancion/`**.

Si al correrlo con `--visible` se observa que elige resultados incorrectos o no encuentra ninguno, hay que ajustar la función `buscar_url_cancion` con el selector correcto del bloque de resultados. `playwright codegen https://www.letras.com` ayuda a identificarlo.

---

## Buenas prácticas y aspectos legales

- Mantener pausas entre solicitudes para no saturar el sitio y evitar bloqueos.
- Revisar el `robots.txt` y los términos de uso de letras.com antes de usar el script.
- Las letras de canciones tienen derechos de autor: el material obtenido debería quedar para uso privado o de investigación, sin redistribuirse.
- Revisar manualmente las canciones registradas como `no_encontrada` o `sin_letra` en `resultados.csv`.
