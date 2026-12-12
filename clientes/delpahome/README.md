# Delpa Home (@delpahome_)

Cliente de manejo de Instagram desde el 12/12/2026. **Fletes y Mudanzas Delpa**, sede en Caseros, trabaja en CABA y GBA.
Contacto: Daniel Pablo González.

- Cuenta conectada al robot publicador el 12/12/2026 (`quinta-ig/publicador/cuentas.json`, usuario `delpahome_`, activa, llave cifrada en `quinta-ig/publicador/llaves/delpahome_.enc`, cola `clientes/delpahome/cola.json`).

## Ficha completa del cliente (datos, servicios, precios, pendientes): `info/README.md`

## Datos del cliente (tomados de su propio perfil y posteos)
- WhatsApp: **11 3156-7291** (link en la bio: wa.me/message/SLVKCJDRVDRSE1)
- Mail: delpahome@hotmail.com · Facebook: Delpa Home
- Sede en Caseros (Tres de Febrero). Zona: CABA y GBA / todo el AMBA.
- Servicios que publica: mudanzas (casas, deptos y oficinas), fletes (muebles, electrodomésticos, cargas sueltas), caja mudancera (las cosas viajan cubiertas y protegidas).
- Frase de marca: "Mudate tranquilo, del resto nos encargamos nosotros".
- Colores: naranja y negro, con blanco.

## Carpetas
| Carpeta | Qué hay |
|---|---|
| `info/` | Ficha del cliente: datos, servicios, precios (`precios.json`) y lo que falta confirmar |
| `fotos/` | Fotos y videos originales que mande el cliente |
| `img/` | Piezas terminadas (carruseles 1080x1350, historias 1080x1920) |
| `videos/` | Reels terminados (1080x1920, H.264) |
| `plan/` | Plan de contenidos y borradores para aprobar |
| `herramientas/` | Scripts que arman las piezas |
| `cola.json` | Cola de publicación que lee el reloj (`ig-reloj`) |

## Diagnóstico al 12/12/2026
- 58 seguidores, 60 seguidos, 3 publicaciones, sin historias destacadas.
- Las 3 publicaciones son del 16/11 (hace casi 4 semanas que no publica): un flyer de servicios, un reel y un posteo con la misma foto del camión cargado.
  Las tres tienen **el mismo texto y los mismos hashtags**.
- Interacción: 8, 1 y 2 me gusta; ningún comentario.
- Uno de los posteos figura con la etiqueta "Contenido de IA".
- Los seguidores, por lo que se ve en la lista, son en su mayoría cuentas personales (conocidos), todavía no hay público de la zona.
- La bio dice qué hace y dónde, pero no tiene llamado a la acción ni el número a la vista.
- Lo bueno: la marca ya tiene identidad clara (naranja y negro, "Mudate tranquilo"), y el WhatsApp está en todas las piezas.

## Perfil
Aplicado el 12/12/2026 (pedido de Juan): nombre **Fletes y Mudanzas Delpa** (antes vacío) y bio nueva (abajo, con el WhatsApp escrito
porque el link no es clickeable). Antes la bio era: Fletes y Mudanzas Delpa / CABA y GBA / delpahome@hotmail.com / link wa.me como texto.
Pendiente desde el celu: link wa.me en "Sitio web", categoría "Servicio de mudanzas" y mail en el botón de contacto.

### Bio
```
🚚 Fletes y mudanzas · CABA y GBA
📍 Sede en Caseros
📦 Casas, deptos, oficinas y cargas sueltas
👇 Pedí tu presupuesto por WhatsApp
```
Nombre del perfil: **Fletes y Mudanzas Delpa | CABA y GBA** (así aparece cuando buscan "fletes" o "mudanzas").
Link: el mismo wa.me. Mail: se puede pasar al botón de contacto.

## Reglas de publicación
- **Nada se publica sin el ok de Juan.** Todo entra a la cola como `"estado": "borrador"`; al aprobar pasa a `"pendiente"` con
  `"aprobado": "AAAA-MM-DD HH:MM (Juan)"`.
- Precios: solo los de `info/precios.json`; no publicarlos hasta que Daniel confirme si se pueden mostrar.
- No inventar precios, promociones, tiempos, cantidad de camiones ni datos que el cliente no haya pasado.
- Sin fotos de stock con personas. Usar fotos/videos reales del cliente; mientras no haya, piezas gráficas con la marca.
- Siempre el WhatsApp 11 3156-7291 y "CABA y GBA". Textos cortos, cada posteo con un texto distinto.
- Hashtags base: #MudanzasDelpa #Fletes #Mudanzas #FletesCABA #FletesGBA #MudanzasCaseros #Caseros #TresDeFebrero
- Horario inicial: feed 19:30, historias 13:00. Se ajusta cuando haya métricas de la cuenta.

## Material recibido (12/12/2026, por WhatsApp)
44 fotos; quedaron 37 sin duplicados, achicadas a 2048 px, en `fotos/`:
| Carpeta | Qué hay |
|---|---|
| `fotos/camion/` (7) | La camioneta con caja y lona verde, de frente, de costado y de atrás |
| `fotos/cargas/` (27) | Trabajos reales: heladeras, lavarropas, sillas gamer, bicis, colchón y cajas de mudanza, bolsas, muebles, sillas embaladas, freezers de helado, bidones de agua, andamios, gomas |
| `fotos/equipo/` (1) | Uno del equipo cargando, de espaldas |
| `fotos/marca/` (2) | Los flyers que ya usaban (feed e historia) |

Ojo: en varias se ve la patente (camion-01 a 06, cargas-06, cargas-16, cargas-17). En las piezas no se usan o se recortan.
Todavía falta: logo en buena calidad, videos verticales y los datos a confirmar del plan.

## Plan de 2 semanas (14 al 27/12) — ver `plan/plan-2-semanas.md`
## Piezas para aprobar (todas en `cola.json` como borrador)
- 14/12: historia presupuesto + carrusel checklist · 16/12: reel ¿Flete o mudanza? (`herramientas/arranque_1214.py`)
- 17/12 historia caja cubierta · 18/12 reel Así cargamos · 19/12 y 22/12 historias · 26/12 carrusel Lo que llevamos (`herramientas/fotos_1218.py`, fotos reales)
- Informe web para el cliente: https://macproia88.github.io/marcas/c/delpahome-d176dbfe/
