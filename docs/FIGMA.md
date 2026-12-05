# Prototipo en Figma

**Prototipo en Figma:** https://www.figma.com/proto/Rg2PUi7AHwOdGZWnhXxr9I/Solicitudes-en-Orden-Prototipo?node-id=1-19&starting-point-node-id=1%3A19 · **Pantallas navegables:** https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/ · Responsable: Kiran Isaac Hernández Flores.

El prototipo se construye con las pantallas de la aplicación funcional, para que lo que la cliente revise en Figma sea exactamente lo que hace el sistema. Las 14 pantallas del proceso principal están en `docs/prototipo/` como páginas estáticas y navegables (cada botón lleva a la pantalla siguiente).

**Responsable:** Kiran Isaac Hernández Flores (prototipo). **Revisa:** Jaret Ramírez Manzano.

## 1. Publicar las pantallas en GitHub Pages (una sola vez)

1. En GitHub, abra el repositorio → **Settings** → **Pages**.
2. En *Build and deployment*, elija **Source: Deploy from a branch**.
3. Elija la rama **`desarrollo`** y la carpeta **`/docs`**. Pulse **Save**.
4. Espere uno o dos minutos y abra:
   `https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/`

Esa página muestra las 14 pantallas agrupadas por tarea. Si abre, ya se pueden importar a Figma.

## 2. Importar las pantallas a Figma con html.to.design

1. En Figma, cree un archivo de diseño llamado **«Solicitudes en Orden · Prototipo»**.
2. Menú **Actions** → pestaña **Plugins & widgets** → busque **html.to.design** → **Run** (la primera vez pide instalarlo).
3. En el plugin, pegue la dirección de una pantalla, por ejemplo
   `https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/01-entrar.html`
4. Elija el tamaño **Desktop**, de 1280 px de ancho, y pulse **Import**. Queda un *frame* con capas editables.
5. Repita con las 14 pantallas. Cambie el nombre de cada frame al del archivo, por ejemplo «01 · Entrar».

| # | Archivo | Tarea | Pantalla |
|---|---|---|---|
| 01 | `01-entrar.html` | T1 Iniciar sesión | Entrar |
| 02 | `02-pendientes.html` | T1 Iniciar sesión | Pendientes (inicio) |
| 03 | `03-registrar.html` | T2 Registrar | Registrar solicitud |
| 04 | `04-registrar-error.html` | T2 Registrar | Registro rechazado (ERR-003) |
| 05 | `05-registrada.html` | T2 Registrar | Solicitud registrada |
| 06 | `06-detalle.html` | T3 Atender | Detalle de la solicitud |
| 07 | `07-en-proceso.html` | T3 Atender | En proceso |
| 08 | `08-entrega-parcial.html` | T4 Entregar | Entrega parcial |
| 09 | `09-entrega-rechazada.html` | T4 Entregar | Entrega rechazada (ERR-011) |
| 10 | `10-pendientes-faltante.html` | T5 Pendientes | Pendientes con faltante |
| 11 | `11-entregada.html` | T4 Entregar | Entregada, con historial |
| 12 | `12-buscar.html` | T5 Consultar | Buscar |
| 13 | `13-respaldos.html` | Respaldo | Respaldos |
| 14 | `14-pendientes-final.html` | T5 Pendientes | Pendientes al terminar |

Acomode los frames en filas, una por tarea (T1 a T5), en el orden de la tabla.

> El plan gratuito de html.to.design limita las importaciones. Si se agotan, use las imágenes de `docs/prototipo/img/`: cree un frame de 1280 × 800 por pantalla y arrastre dentro la imagen. Así el prototipo se puede enlazar igual, aunque las capas no queden editables.

## 3. Enlazar el prototipo

En la pestaña **Prototype** de Figma, seleccione el elemento, arrastre el círculo azul al frame destino y deje **On click → Navigate to**.

| Desde | Elemento | Hacia |
|---|---|---|
| 01 Entrar | Botón «Entrar» | 02 Pendientes |
| 02 Pendientes | Pestaña «Registrar» | 03 Registrar |
| 03 Registrar | Botón «Guardar solicitud» | 04 Registro rechazado |
| 04 Registro rechazado | Botón «Guardar solicitud» | 05 Solicitud registrada |
| 05 Solicitud registrada | Botón «Ver SOL-2026-0003» | 06 Detalle |
| 06 Detalle | Botón «Cambiar estado» | 07 En proceso |
| 07 En proceso | Botón «Registrar entrega» | 08 Entrega parcial |
| 08 Entrega parcial | Botón «Registrar entrega» | 09 Entrega rechazada |
| 08 y 09 | Pestaña «Pendientes» | 10 Pendientes con faltante |
| 09 Entrega rechazada | Botón «Registrar entrega» | 11 Entregada |
| 11 Entregada | Pestaña «Pendientes» | 14 Pendientes al terminar |
| Todas | Pestañas «Registrar», «Buscar» y «Respaldos» | 03, 12 y 13 |
| Todas | Botón «Salir» | 01 Entrar |

Después, seleccione el frame 01, en el panel derecho agregue un **Flow starting point** y nómbrelo **«Proceso principal»**.

## 4. Evidencia para la entrega

1. Pulse **Present** (▶) y recorra el flujo de 01 a 14 para confirmar que no hay enlaces rotos.
2. **Share** → *Anyone with the link* → *can view* → **Copy link** del prototipo.
3. Guarde una captura del lienzo con los 14 frames y otra del modo Prototype con las flechas.
4. Envíe el enlace a Jaret, que es quien habla con la cliente, para incluirlo en el documento de entrega y en la revisión.

Las pantallas 08 a 11 muestran el cambio CAM-001 (entregas parciales), autorizado por la cliente el 27 de noviembre. Si en las demostraciones pide ajustes, se regeneran las pantallas y se vuelven a importar solo las afectadas.
