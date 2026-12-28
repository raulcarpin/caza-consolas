import json
import unittest
from unittest.mock import patch

import bot

CONFIG = json.loads((bot.AQUI / "consolas.json").read_text(encoding="utf-8"))
AJUSTES = CONFIG["ajustes"]
CONSOLAS = {c["nombre"]: c for c in CONFIG["consolas"]}


def anuncio(titulo, precio, envio=None, id="1"):
    datos = {
        "itemId": id,
        "title": titulo,
        "price": {"value": str(precio), "currency": "EUR"},
        "itemWebUrl": "https://www.ebay.es/itm/1",
        "image": {"imageUrl": "https://i.ebayimg.com/1.jpg"},
    }
    if envio is not None:
        datos["shippingOptions"] = [{"shippingCost": {"value": str(envio)}}]
    return datos


class Valorar(unittest.TestCase):
    def valorar(self, titulo, precio, consola="PS4 Pro", envio=None):
        return bot.valorar(anuncio(titulo, precio, envio), CONSOLAS[consola], AJUSTES)

    def test_margen_con_envio_real(self):
        oferta = self.valorar("Sony PS4 Pro 1TB", 60, envio=8.5)
        self.assertEqual((oferta["coste"], oferta["margen"], oferta["envio_real"]), (68.5, 51.5, True))

    def test_envio_gratis_no_se_estima(self):
        self.assertEqual(self.valorar("PS4 Pro", 60, envio=0)["coste"], 60)

    def test_envio_estimado(self):
        oferta = self.valorar("PS4 Pro", 60)
        self.assertEqual((oferta["coste"], oferta["envio_real"]), (65, False))

    def test_descartes(self):
        self.assertIsNone(self.valorar("PS4 Pro averiada", 60))
        self.assertIsNone(self.valorar("PS4 Slim", 60))
        self.assertIsNone(self.valorar("PS4 Pro", 94))
        self.assertIsNone(self.valorar("Nintendo Switch 2", 90, "Switch"))

    def test_un_fallo_no_para_el_resto_y_ordena(self):
        def buscar(consola, ajustes, token):
            if consola["nombre"] == "PS5":
                raise bot.urllib.error.URLError("caída")
            return {"PS4 Pro": [anuncio("PS4 Pro", 80, 0, "a"), anuncio("PS4 Pro", 50, 0, "b")]}.get(consola["nombre"], [])

        with patch.object(bot, "buscar", buscar):
            self.assertEqual([o["id"] for o in bot.reunir(CONFIG, "t")], ["b", "a"])


if __name__ == "__main__":
    unittest.main()
