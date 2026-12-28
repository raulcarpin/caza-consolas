"""Busca consolas baratas en eBay.es con la API oficial y calcula el margen de reventa.

Lee consolas.json y escribe sitio/ofertas.json. Solo usa la biblioteca estándar de Python.
Necesita las variables EBAY_CLIENT_ID y EBAY_CLIENT_SECRET.
"""
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

AQUI = Path(__file__).parent
API = "https://api.ebay.com"
CATEGORIA_CONSOLAS = "139971"
DESCARTAR = re.compile(
    r"averiad|no funciona|no enciende|piezas|despiece|\brot[ao]s?\b|banead|bloquead|sin probar"
    r"|para reparar|solo caja|caja vac[ií]a|for parts|not working|defekt|\bleer\b",
    re.I,
)


def pedir(url, cabeceras, datos=None):
    peticion = urllib.request.Request(url, data=datos, headers=cabeceras)
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return json.load(respuesta)


def obtener_token(cliente, secreto):
    clave = base64.b64encode(f"{cliente}:{secreto}".encode()).decode()
    datos = urllib.parse.urlencode(
        {"grant_type": "client_credentials", "scope": "https://api.ebay.com/oauth/api_scope"}
    ).encode()
    cabeceras = {"Authorization": f"Basic {clave}", "Content-Type": "application/x-www-form-urlencoded"}
    return pedir(f"{API}/identity/v1/oauth2/token", cabeceras, datos)["access_token"]


def maximo_a_pagar(consola, ajustes):
    """Lo máximo que se puede pagar, con el envío incluido, para llegar al margen mínimo."""
    return consola["reventa"] - ajustes["margen_minimo"]


def buscar(consola, ajustes, token):
    minimo = round(consola["reventa"] * ajustes["precio_minimo_porcentaje"] / 100)
    filtros = [
        f"price:[{minimo}..{maximo_a_pagar(consola, ajustes)}]",
        "priceCurrency:EUR",
        "buyingOptions:{FIXED_PRICE}",
        "itemLocationCountry:ES",
    ]
    consulta = urllib.parse.urlencode(
        {
            "q": consola["buscar"],
            "category_ids": CATEGORIA_CONSOLAS,
            "filter": ",".join(filtros),
            "sort": "newlyListed",
            "limit": 50,
        }
    )
    cabeceras = {"Authorization": f"Bearer {token}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_ES"}
    return pedir(f"{API}/buy/browse/v1/item_summary/search?{consulta}", cabeceras).get("itemSummaries", [])


def coste_envio(anuncio, ajustes):
    """Devuelve el envío y si es un dato del anuncio (True) o una estimación (False)."""
    for opcion in anuncio.get("shippingOptions", []):
        if "shippingCost" in opcion:
            return float(opcion["shippingCost"]["value"]), True
    return float(ajustes["envio_estimado"]), False


def valorar(anuncio, consola, ajustes):
    """Convierte un anuncio en una oferta, o devuelve None si no interesa."""
    titulo = anuncio.get("title", "")
    if DESCARTAR.search(titulo) or not re.search(consola["debe_contener"], titulo, re.I):
        return None
    if consola.get("no_debe_contener") and re.search(consola["no_debe_contener"], titulo, re.I):
        return None
    precio = float(anuncio["price"]["value"])
    envio, envio_real = coste_envio(anuncio, ajustes)
    coste = precio + envio
    margen = consola["reventa"] - coste
    if margen < ajustes["margen_minimo"]:
        return None
    return {
        "id": anuncio["itemId"],
        "consola": consola["nombre"],
        "titulo": titulo,
        "imagen": anuncio.get("image", {}).get("imageUrl"),
        "enlace": anuncio["itemWebUrl"],
        "estado": anuncio.get("condition", ""),
        "precio": round(precio, 2),
        "envio": round(envio, 2),
        "envio_real": envio_real,
        "coste": round(coste, 2),
        "reventa": consola["reventa"],
        "margen": round(margen, 2),
    }


def reunir(config, token):
    ofertas, fallos = {}, 0
    for consola in config["consolas"]:
        try:
            anuncios = buscar(consola, config["ajustes"], token)
        except (urllib.error.URLError, TimeoutError) as error:
            print(f"{consola['nombre']}: fallo en la búsqueda ({error})", file=sys.stderr)
            fallos += 1
            continue
        for anuncio in anuncios:
            oferta = valorar(anuncio, consola, config["ajustes"])
            if oferta:
                ofertas.setdefault(oferta["id"], oferta)
        print(f"{consola['nombre']}: {len(anuncios)} anuncios revisados")
    if fallos == len(config["consolas"]):
        sys.exit("Han fallado todas las búsquedas.")
    return sorted(ofertas.values(), key=lambda o: o["margen"], reverse=True)


def main():
    cliente, secreto = os.environ.get("EBAY_CLIENT_ID"), os.environ.get("EBAY_CLIENT_SECRET")
    config = json.loads((AQUI / "consolas.json").read_text(encoding="utf-8"))
    if cliente and secreto:
        ofertas, configurado = reunir(config, obtener_token(cliente, secreto)), True
    else:
        print("Faltan las claves de eBay: la página sale sin ofertas.", file=sys.stderr)
        ofertas, configurado = [], False
    salida = {
        "actualizado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "configurado": configurado,
        "ofertas": ofertas,
    }
    sitio = AQUI / "sitio"
    (sitio / "ofertas.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
    (sitio / "consolas.json").write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
    print(f"{len(ofertas)} ofertas guardadas")


if __name__ == "__main__":
    main()
