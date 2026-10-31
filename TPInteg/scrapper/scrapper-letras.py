#!/usr/bin/env python3
"""
Scraper de letras desde letras.com con Playwright.

Lee un CSV con nombres de canciones (y opcionalmente artistas), busca cada
canción en el buscador de letras.com, abre el primer resultado válido y guarda
el texto del contenedor <div class="lyrics-original"> en un archivo .txt.

Instalación (macOS):
    python3 -m venv venv
    source venv/bin/activate
    pip install playwright
    playwright install chromium

Uso:
    python scraper_letras.py canciones.csv
    python scraper_letras.py canciones.csv --col-cancion titulo --col-artista artista
    python scraper_letras.py canciones.csv --salida letras --visible --pausa 4
"""

import argparse
import csv
import logging
import random
import re
import sys
import time
import unicodedata
from pathlib import Path
from urllib.parse import quote_plus

from playwright.sync_api import (
    Page,
    TimeoutError as PlaywrightTimeoutError,
    sync_playwright,
)

BASE_URL = "https://www.letras.com"
SELECTOR_LETRA = "div.lyrics-original"

# Una URL de canción en letras.com tiene la forma /artista/cancion/
PATRON_URL_CANCION = re.compile(
    r"^https?://(www\.)?letras\.com/[^/?#]+/[^/?#]+/?$"
)
# Secciones del sitio que no son canciones
SECCIONES_EXCLUIDAS = {
    "estilos", "top", "mais-acessadas", "playlists", "blog",
    "cifras", "traducao", "albuns", "fotos", "biografia",
}


# --------------------------------------------------------------------------- #
# Utilidades
# --------------------------------------------------------------------------- #
def normalizar_nombre_archivo(texto: str, max_len: int = 120) -> str:
    """Convierte un texto en un nombre de archivo seguro para macOS."""
    texto = unicodedata.normalize("NFC", texto).strip()
    texto = re.sub(r'[\\/:*?"<>|]', "", texto)   # caracteres problemáticos
    texto = re.sub(r"\s+", " ", texto)
    return texto[:max_len] or "sin_nombre"


def es_url_cancion(href: str) -> bool:
    if not href or not PATRON_URL_CANCION.match(href):
        return False
    partes = href.rstrip("/").split("/")
    return partes[-2] not in SECCIONES_EXCLUIDAS and partes[-1] not in SECCIONES_EXCLUIDAS


def leer_csv(ruta: Path, col_cancion: str, col_artista: str | None) -> list[dict]:
    """Lee el CSV detectando automáticamente el separador (, o ;)."""
    with ruta.open(newline="", encoding="utf-8-sig") as f:
        muestra = f.read(4096)
        f.seek(0)
        try:
            dialecto = csv.Sniffer().sniff(muestra, delimiters=",;\t")
        except csv.Error:
            dialecto = csv.excel
        lector = csv.DictReader(f, dialect=dialecto)

        if col_cancion not in (lector.fieldnames or []):
            sys.exit(
                f"La columna '{col_cancion}' no existe en el CSV. "
                f"Columnas encontradas: {lector.fieldnames}"
            )
        if col_artista and col_artista not in lector.fieldnames:
            sys.exit(
                f"La columna '{col_artista}' no existe en el CSV. "
                f"Columnas encontradas: {lector.fieldnames}"
            )

        filas = []
        for fila in lector:
            cancion = (fila.get(col_cancion) or "").strip()
            if not cancion:
                continue
            artista = (fila.get(col_artista) or "").strip() if col_artista else ""
            filas.append({"cancion": cancion, "artista": artista})
        return filas


# --------------------------------------------------------------------------- #
# Scraping
# --------------------------------------------------------------------------- #
def aceptar_cookies(page: Page) -> None:
    """Cierra el banner de cookies si aparece (no falla si no está)."""
    for texto in ("Aceptar", "Acepto", "Accept", "Aceitar", "OK"):
        try:
            boton = page.get_by_role("button", name=re.compile(texto, re.I)).first
            if boton.is_visible(timeout=1000):
                boton.click()
                return
        except Exception:
            pass


def buscar_url_cancion(page: Page, cancion: str, artista: str, timeout_ms: int) -> str | None:
    """Usa el buscador de letras.com y devuelve la URL del primer resultado válido."""
    consulta = f"{artista} {cancion}".strip()
    page.goto(f"{BASE_URL}/?q={quote_plus(consulta)}", wait_until="domcontentloaded")
    aceptar_cookies(page)

    # Los resultados se cargan con JavaScript: esperamos a que aparezca
    # al menos un enlace que tenga forma de URL de canción.
    try:
        page.wait_for_function(
            """() => [...document.querySelectorAll('a[href]')]
                    .some(a => /letras\\.com\\/[^\\/?#]+\\/[^\\/?#]+\\/?$/.test(a.href))""",
            timeout=timeout_ms,
        )
    except PlaywrightTimeoutError:
        return None

    # Priorizamos los enlaces dentro del bloque de resultados de búsqueda;
    # si no se encuentra, recorremos todos los enlaces de la página.
    for selector in (".gsc-results a[href]", "[class*='result'] a[href]", "a[href]"):
        hrefs = page.eval_on_selector_all(selector, "els => els.map(e => e.href)")
        for href in hrefs:
            if es_url_cancion(href):
                return href.split("?")[0]
    return None


def extraer_letra(page: Page, url: str, timeout_ms: int) -> str | None:
    """Abre la página de la canción y devuelve el texto de div.lyrics-original."""
    page.goto(url, wait_until="domcontentloaded")
    aceptar_cookies(page)
    try:
        contenedor = page.locator(SELECTOR_LETRA).first
        contenedor.wait_for(state="attached", timeout=timeout_ms)
    except PlaywrightTimeoutError:
        return None

    # inner_text respeta los <br> y los <p> como saltos de línea
    texto = contenedor.inner_text().strip()
    # Colapsa más de una línea vacía seguida (separación entre estrofas)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto or None


# --------------------------------------------------------------------------- #
# Programa principal
# --------------------------------------------------------------------------- #
def main() -> None:
    parser = argparse.ArgumentParser(description="Scraper de letras de letras.com")
    parser.add_argument("csv", type=Path, help="Archivo CSV de entrada")
    parser.add_argument("--col-cancion", default="cancion", help="Columna con el título (default: cancion)")
    parser.add_argument("--col-artista", default=None, help="Columna con el artista (opcional, mejora la precisión)")
    parser.add_argument("--salida", type=Path, default=Path("letras"), help="Carpeta de salida (default: letras)")
    parser.add_argument("--pausa", type=float, default=3.0, help="Pausa base entre canciones en segundos (default: 3)")
    parser.add_argument("--timeout", type=int, default=15, help="Timeout por página en segundos (default: 15)")
    parser.add_argument("--visible", action="store_true", help="Muestra el navegador (útil para depurar)")
    parser.add_argument("--sobrescribir", action="store_true", help="Vuelve a descargar letras ya guardadas")
    args = parser.parse_args()

    if not args.csv.exists():
        sys.exit(f"No se encontró el archivo: {args.csv}")

    args.salida.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-7s %(message)s",
        datefmt="%H:%M:%S",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(args.salida / "scraper.log", encoding="utf-8"),
        ],
    )
    log = logging.getLogger("scraper")

    filas = leer_csv(args.csv, args.col_cancion, args.col_artista)
    log.info("Canciones a procesar: %d", len(filas))

    timeout_ms = args.timeout * 1000
    resultados = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.visible)
        context = browser.new_context(
            locale="es-AR",
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            ),
        )
        page = context.new_page()
        page.set_default_timeout(timeout_ms)

        for i, fila in enumerate(filas, start=1):
            cancion, artista = fila["cancion"], fila["artista"]
            etiqueta = f"{artista} - {cancion}" if artista else cancion
            archivo = args.salida / f"{normalizar_nombre_archivo(etiqueta)}.txt"
            registro = {"cancion": cancion, "artista": artista, "url": "", "archivo": "", "estado": ""}

            if archivo.exists() and not args.sobrescribir:
                log.info("[%d/%d] Ya existe, se omite: %s", i, len(filas), archivo.name)
                registro.update(archivo=str(archivo), estado="omitida")
                resultados.append(registro)
                continue

            log.info("[%d/%d] Buscando: %s", i, len(filas), etiqueta)
            try:
                url = buscar_url_cancion(page, cancion, artista, timeout_ms)
                if not url:
                    log.warning("   Sin resultados de búsqueda")
                    registro["estado"] = "no_encontrada"
                else:
                    registro["url"] = url
                    letra = extraer_letra(page, url, timeout_ms)
                    if not letra:
                        log.warning("   No se encontró %s en %s", SELECTOR_LETRA, url)
                        registro["estado"] = "sin_letra"
                    else:
                        archivo.write_text(letra + "\n", encoding="utf-8")
                        log.info("   Guardada → %s", archivo.name)
                        registro.update(archivo=str(archivo), estado="ok")
            except Exception as e:  # noqa: BLE001 — seguimos con la siguiente
                log.error("   Error: %s", e)
                registro["estado"] = f"error: {type(e).__name__}"

            resultados.append(registro)
            # Pausa aleatoria para no saturar el sitio
            time.sleep(args.pausa + random.uniform(0, args.pausa))

        browser.close()

    # Resumen en CSV
    resumen = args.salida / "resultados.csv"
    with resumen.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["cancion", "artista", "url", "archivo", "estado"])
        writer.writeheader()
        writer.writerows(resultados)

    ok = sum(r["estado"] == "ok" for r in resultados)
    log.info("Listo: %d guardadas de %d. Resumen en %s", ok, len(resultados), resumen)


if __name__ == "__main__":
    main()