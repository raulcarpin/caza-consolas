# Caza consolas

Página para comprar consolas baratas en Vinted y revenderlas en Wallapop: <https://raulcarpin.github.io/caza-consolas/>

- Abre Vinted con la búsqueda filtrada hasta el precio máximo que conviene pagar.
- Guarda candidatos con foto, enlace, precio, margen y veredicto.
- Abre Wallapop para comparar el precio de reventa.

No lee Vinted ni Wallapop ni compra nada. Los candidatos se guardan solo en tu navegador, no en este repositorio.

## Instalarla en Android

Ábrela en Chrome y elige *Añadir a pantalla de inicio → Instalar*. Después aparece como opción al pulsar *Compartir* en un anuncio de Vinted.

## Cambiar precios

Edita `sitio/consolas.json`: `reventa` es a cuánto crees que venderás y los valores iniciales son estimaciones.

Regla de margen: 15 € si el coste total es de 120 € o menos; si es mayor, 25 € y además un 20 % de rentabilidad.

## Cálculo

`coste = precio + 5 % + 0,70 € (protección de Vinted) + envío`

`margen = reventa − coste`
