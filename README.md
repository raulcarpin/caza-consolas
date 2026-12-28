# Caza consolas

Busca consolas baratas en eBay.es cada 3 horas con la API oficial, calcula el margen de reventa y publica una página con la foto, el precio y el enlace de cada anuncio. También tiene botones que abren Vinted y Wallapop con la búsqueda ya filtrada.

El bot no compra nada ni lee Vinted o Wallapop.

## Puesta en marcha

1. **Claves de eBay.** Date de alta en <https://developer.ebay.com> y crea un juego de claves de *Production*. eBay puede pedirte trámites adicionales antes de activarlas.
2. **Guárdalas en GitHub.** En el repositorio: *Settings → Secrets and variables → Actions → New repository secret*. Crea `EBAY_CLIENT_ID` (App ID) y `EBAY_CLIENT_SECRET` (Cert ID). No las escribas en ningún archivo.
3. **Activa la página.** En *Settings → Pages → Source*, elige *GitHub Actions*. Con una cuenta gratuita, el repositorio tiene que ser público.
4. **Lánzalo.** En *Actions → Buscar ofertas → Run workflow*. Al terminar muestra la dirección de la página.

## Cambiar precios

Edita `consolas.json`:

- `reventa`: a cuánto crees que venderás esa consola. Los valores iniciales son estimaciones, revísalos.
- `margen_minimo`: lo que quieres ganar como mínimo, en euros.
- `envio_estimado`: el envío que se suma si el anuncio no lo indica.
- `precio_minimo_porcentaje`: descarta anuncios por debajo de ese porcentaje de la reventa, que suelen ser averías, accesorios o estafas.

## Cálculo

`margen = reventa − (precio + envío)`

No incluye impuestos ni lo que te cueste enviar la consola al venderla.

## Pruebas

`python -m unittest`
