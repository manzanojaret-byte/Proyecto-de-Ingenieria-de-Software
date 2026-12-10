# Solicitudes en Orden

Sistema para controlar las solicitudes de material de una oficina: una auxiliar registra cada solicitud con folio único, le da seguimiento hasta entregarla y conserva el historial de cada cambio.

Proyecto del **Equipo I · Grupo 502-B** · Ingeniería de Software · Universidad Tecnológica de la Mixteca.
Cliente: Adriana Torres, encargada administrativa (personaje simulado por el docente, Dr. Mario Alberto Moreno Rocha). El único contacto con la cliente es el líder del equipo, por Slack.

| Integrante | Responsabilidad (tercer parcial) |
|---|---|
| Jaret Ramírez Manzano (líder) | Comunicación con la cliente; revisión con la cliente y SRS; registro de cambios y uso de IA |
| Kiran Isaac Hernández Flores | Prototipo en Figma |
| Miguel Ángel Soriano Martínez | Aplicación parcial con el proceso principal |
| Ángel Andrés García Barela | Código e historial en GitHub; pruebas, resultados y problemas |

## Entrega final

| Qué | Dónde |
|---|---|
| **Versión entregada** | 1.2 · commit [`f553c1c`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/tree/f553c1c82a3e4e0441fb736cbd4a520336f1bc65) · [descargar ZIP](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/archive/f553c1c82a3e4e0441fb736cbd4a520336f1bc65.zip). El código de la aplicación es el mismo que la cliente aceptó (`a718c88`); los commits posteriores solo agregan documentos |
| **Documento (pruebas de aceptación, instrucciones de uso y pendientes)** | [docs/entregas/final_502_B_1.pdf](docs/entregas/final_502_B_1.pdf). La versión que recibió la cliente lleva adjuntos la base de datos y el último respaldo (CAL-005, sección 4.5); esta copia no los incluye porque la base guarda la contraseña de la cuenta de la auxiliar |
| **Presentación** | [manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/presentacion/](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/presentacion/) (15 hojas; las hojas 6 a 9 simulan la demostración de los escenarios E1 a E4 con las pantallas reales de la versión entregada. Flechas o clic para avanzar; en las simulaciones, cada clic ejecuta un paso (si un paso va a la mitad, el clic lo termina) y R la reinicia. N para notas, F para pantalla completa, A para apagar o encender las animaciones; funciona sin internet). También en [PDF](docs/presentacion/Presentacion_Solicitudes_en_Orden.pdf), con cada hoja en su estado final |
| **Evidencia de aceptación** | [docs/aceptacion/](docs/aceptacion/): 47 de 47 pruebas, 15 de 15 comprobaciones en el navegador y 20 de 20 pasos de los escenarios E1 a E5, sobre `f553c1c` |
| **Demostración** | Escenarios E1 a E5 ejecutados en el navegador sobre `f553c1c` (registro y capturas en `docs/aceptacion/escenarios/`); para repetirla: `cd aplicacion` y `python escenarios_demo.py` |

## Cómo verificar cada entrega

Esta sección reúne lo necesario para comprobar cada entrega sin instalar nada.

### Código e historial de cada corte

Cada entrega tiene una **rama fija** que apunta al commit exacto del corte y no se vuelve a mover. `main` y `desarrollo` siguen con el trabajo posterior, así que para revisar una entrega hay que usar su rama, no `main`.

| Entrega | Commit del corte | Rama fija (código tal como se entregó) | Historial hasta el corte | Qué cambió después |
|---|---|---|---|---|
| Segundo parcial, 10 nov | [`dcda239`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/commit/dcda239a8b49c360be8c7fa6313ef69de3a03b60) | [`segundo-parcial`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/tree/segundo-parcial) | [1 commit](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/commits/segundo-parcial) | [del segundo al tercer parcial](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/compare/dcda239...8acdd9b) |
| Tercer parcial, 30 nov | [`8acdd9b`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/commit/8acdd9b96b1bfb9133aefd9c8f9967cdf922ca83) | [`tercer-parcial`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/tree/tercer-parcial) | [27 commits](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/commits/tercer-parcial) | [del tercer parcial a la entrega final](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/compare/8acdd9b...f553c1c) |
| Entrega final (versión 1.2), 5 dic | [`f553c1c`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/commit/f553c1c82a3e4e0441fb736cbd4a520336f1bc65) | [`entrega-final`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/tree/entrega-final) | [33 commits](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/commits/entrega-final) | [después de la entrega final](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/compare/f553c1c...main) |

El código de la aplicación (`aplicacion/app.py`, `templates/` y `static/`) es idéntico en `a718c88` (versión que aceptó la cliente), `8acdd9b` y `f553c1c`: `git diff a718c88 f553c1c -- aplicacion/app.py aplicacion/templates aplicacion/static` no muestra diferencias. Lo posterior a cada corte son documentos, evidencias y scripts de medición.

### Pruebas ejecutadas por GitHub

[![Verificar entregas](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/actions/workflows/verificar-entregas.yml/badge.svg)](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/actions/workflows/verificar-entregas.yml)

La acción [Verificar entregas](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/actions/workflows/verificar-entregas.yml) obtiene el código exacto de `8acdd9b` y de `f553c1c` y corre las 47 pruebas de aceptación en una máquina **Windows** de GitHub, sin intervención del equipo. Primera ejecución, 8 de diciembre de 2026: [47 de 47 en los dos cortes](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/actions/runs/48203013507). Se repite cada vez que se actualiza `main`.

### Prototipo navegable

- **Figma:** [prototipo con el flujo «Proceso principal»](https://www.figma.com/proto/Rg2PUi7AHwOdGZWnhXxr9I/Solicitudes-en-Orden-Prototipo?node-id=1-19&starting-point-node-id=1%3A19).
- **Sin Figma:** las mismas 14 pantallas están publicadas como páginas HTML enlazadas en [GitHub Pages](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/). Cada botón es un enlace o un formulario cuyo destino es la pantalla siguiente, así que el recorrido se puede seguir en cualquier navegador o leyendo el HTML. No cambiaron desde el tercer parcial: `git diff 8acdd9b main -- docs/prototipo` no muestra diferencias.

| Paso | Pantalla | Botón o enlace | Lleva a |
|---|---|---|---|
| 1 | [01 · Entrar](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/01-entrar.html) | «Entrar» | [02 · Pendientes al inicio](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/02-pendientes.html) |
| 2 | 02 · Pendientes al inicio | Pestaña «Registrar» | [03 · Registrar](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/03-registrar.html) |
| 3 | 03 · Registrar (51 carpetas) | «Guardar solicitud» | [04 · Rechazo ERR-003](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/04-registrar-error.html) |
| 4 | 04 · Rechazo ERR-003 (corrige a 10) | «Guardar solicitud» | [05 · Registrada, SOL-2026-0003](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/05-registrada.html) |
| 5 | 05 · Registrada | «Ver SOL-2026-0003» | [06 · Detalle](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/06-detalle.html) |
| 6 | 06 · Detalle | «Cambiar estado» | [07 · En proceso con motivo](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/07-en-proceso.html) |
| 7 | 07 · En proceso | «Registrar entrega» (6) | [08 · Entrega de 6, faltan 4](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/08-entrega-parcial.html) |
| 8 | 08 · Entrega de 6 | «Registrar entrega» (5) | [09 · Rechazo ERR-011](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/09-entrega-rechazada.html) |
| 9 | 09 · Rechazo ERR-011 | «Registrar entrega» (4) | [11 · Entregada, con las dos entregas](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/11-entregada.html) |
| 10 | 11 · Entregada | Pestaña «Pendientes» | [14 · Pendientes al terminar](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/14-pendientes-final.html) |
| — | 08 o 09 | Pestaña «Pendientes» | [10 · Pendientes con lo que falta](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/10-pendientes-faltante.html) |
| — | Cualquier pantalla | Pestañas «Buscar» y «Respaldos» | [12 · Búsqueda combinada](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/12-buscar.html) · [13 · Respaldos y copia a USB](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/13-respaldos.html) |
| — | Cualquier pantalla | «Salir» | 01 · Entrar |

## Estado del proyecto

| Qué | Estado | Fuente |
|---|---|---|
| Alcance versión 1.2 (RF-001 a RF-008, con entregas parciales CAM-001) | Autorizado por la cliente el 29 nov | FUE-010 |
| Proceso principal, tareas T1 a T5 | Aceptadas el 29 nov (23 de 25 en satisfacción) y confirmadas | FUE-011, FUE-012 |
| Restauración desde la memoria USB física (CAL-004 / CA-017) | Cerrada por la cliente | FUE-012 |
| Rendimiento con 10 000 solicitudes (REN-002) | Comprobado en el entorno de prueba: folio 10 ms, pendientes 516 ms | FUE-012 |
| Pruebas automáticas | 47 de 47 en Linux y en Windows | [docs/PRUEBAS.md](docs/PRUEBAS.md) |
| **PEN-016**: mediana de 20 capturas completas (meta: 60 s o menos), separada del tiempo del sistema al guardar | **Cerrado**: mediana de 14.9 s; el sistema responde en 40 ms. La cliente aceptó el resultado el 5 dic | FUE-014 · [docs/PRUEBAS.md](docs/PRUEBAS.md#tiempo-de-captura-de-una-solicitud-métrica-2-pen-016) · [PDF para la cliente](docs/Resultado_PEN-016_Tiempo_de_captura_Solicitudes_en_Orden.pdf) |
| Supuestos del SRS (SUP-001 a SUP-010) | Los diez confirmados; la cliente confirmó los ocho pendientes el 7 dic | FUE-015 |
| Base de datos y último respaldo (CAL-005) | Entregados adjuntos al documento final; la cliente confirmó la recepción y que las huellas coinciden. Contienen datos de prueba | FUE-015 |
| REN-002 en la computadora de la oficina y prueba con cinco personas (CAL-003) | **Pendientes de ejecución, a cargo de la oficina**, para la puesta en operación | FUE-015 · [Minuta 1.4](docs/Minuta_1.4.pdf) |
| **Entrega final y cierre del proyecto** | **Aceptados por la cliente el 7 dic, 11:31**: versión 1.2 (`f553c1c`) conforme al alcance del SRS 1.4 | FUE-015 · [Minuta 1.4](docs/Minuta_1.4.pdf) |

Requisitos vigentes: [SRS 1.4](docs/SRS_Solicitudes_en_Orden_v1.4.pdf) · Minuta vigente: [Minuta 1.4, cierre](docs/Minuta_1.4.pdf) · Historial: [CHANGELOG.md](CHANGELOG.md).

## Evidencias del tercer parcial

| # | Evidencia | Responsable | Dónde está |
|---|---|---|---|
| 1 | Prototipos | Kiran | [Prototipo navegable](https://manzanojaret-byte.github.io/Proyecto-de-Ingenieria-de-Software/prototipo/) (14 pantallas, en [docs/prototipo/](docs/prototipo/)) · [Prototipo en Figma](https://www.figma.com/proto/Rg2PUi7AHwOdGZWnhXxr9I/Solicitudes-en-Orden-Prototipo?node-id=1-19&starting-point-node-id=1%3A19) · [docs/FIGMA.md](docs/FIGMA.md) |
| 2 | Aplicación parcial con el proceso principal (T1 a T5) | Miguel | [aplicacion/](aplicacion/) · [video del caso de las diez carpetas](docs/video_caso_diez_carpetas.mp4) · [capturas](docs/capturas/) |
| 3 | Código e historial en GitHub | Ángel | Este repositorio: [historial de commits](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/commits/desarrollo), [ramas y versiones de referencia](#ramas-y-versiones-de-referencia), [cambios del producto](CHANGELOG.md#cambios-del-producto) |
| 4 | Pruebas con resultados y problemas | Ángel | [docs/PRUEBAS.md](docs/PRUEBAS.md) · [aplicacion/tests/](aplicacion/tests/) · [capturas en Windows](docs/capturas/windows/) |
| 5 | Revisión con la cliente y SRS actualizado | Jaret | [SRS 1.4](docs/SRS_Solicitudes_en_Orden_v1.4.pdf) · [Minuta 1.3](docs/Minuta_1.3.pdf) · [evidencia de I3 a I5](docs/Evidencia_I3_I4_I5_Solicitudes_en_Orden.pdf) · [resultado de los pendientes](docs/Resultado_USB_y_tiempo_de_captura_Solicitudes_en_Orden.pdf) · [CAM-001](docs/CAM-001_Entregas_Parciales.pdf) |
| 6 | Registro de cambios y uso de IA | Jaret | [CHANGELOG.md](CHANGELOG.md) · [docs/USO_DE_IA.md](docs/USO_DE_IA.md) |

Las presentaciones entregadas están en [docs/entregas/](docs/entregas/): [segundo parcial](docs/entregas/2_parcial_502_B_1.pdf), [tercer parcial](docs/entregas/3_parcial_502_B_1.pdf) y [entrega final](docs/entregas/final_502_B_1.pdf).

## Proceso principal

1. **Iniciar sesión** con la cuenta de la auxiliar. El sistema toma de la sesión quién hace cada cambio.
2. **Registrar** una solicitud: fecha de solicitud, área, material y cantidad. Se guarda completa o no se guarda, con folio `SOL-AAAA-NNNN`.
3. **Atender**: cambiar el estado a *En proceso* con motivo.
4. **Entregar**: registrar entregas parciales o totales sobre el mismo folio; al completar pasa sola a *Entregada* y sale de pendientes (CAM-001).
5. **Revisar pendientes** y consultar el historial; buscar por folio, fecha de solicitud, área y estado.

Además: correcciones de datos y de entregas con motivo, observaciones de hasta 1 000 caracteres, y respaldo diario con copia a USB y recuperación.

## Instalar y usar en Windows

Requisitos: Python 3.11 o posterior.

```bat
cd aplicacion
pip install -r requirements.txt
python app.py inicializar      :: crea la base, los catálogos y la cuenta de la auxiliar
python app.py                  :: abre el sistema en http://127.0.0.1:5000
```

También se puede abrir con doble clic en `aplicacion\iniciar.bat`.

- Datos: `C:\SolicitudesEnOrden\datos\solicitudes.db`
- Respaldos: `C:\SolicitudesEnOrden\respaldos\` (uno por día, se conservan 30)
- Copia externa: al cierre del día, pulsar «Crear respaldo ahora» y copiar el archivo más reciente a la memoria USB (CAL-004).
- Restaurar (con el sistema cerrado): arrastrar el respaldo, de la carpeta o de la USB, sobre `aplicacion\restaurar.bat`; o `python app.py restaurar E:\ARCHIVO.db`.

Para usar otra carpeta de datos, defina la variable de entorno `SEO_DATOS`.

## Pruebas y mediciones

```bat
cd aplicacion
python -m pytest -v
```

Cada prueba lleva el ID de su criterio de aceptación del SRS (CA-001 a CA-023). Resultados, problemas encontrados y línea base de métricas: [docs/PRUEBAS.md](docs/PRUEBAS.md).

| Script (en `aplicacion/`) | Para qué | Toca los datos del sistema |
|---|---|---|
| `python -m pytest -v` | 47 pruebas automáticas por criterio de aceptación | No (base temporal) |
| `python recorrido_navegador.py` | Recorre el proceso principal en el navegador y guarda capturas en `docs/capturas/` (requiere `pip install playwright` y `python -m playwright install chromium`) | No |
| `python medir_rendimiento.py` | REN-002: búsqueda y pendientes con 10 000 solicitudes, 20 repeticiones por consulta | No (carpeta temporal) |
| `python escenarios_demo.py` | Recorre en el navegador los escenarios E1 a E5 de la demostración final y deja capturas y registro en `docs/aceptacion/escenarios/` (requiere Playwright) | No (base temporal) |
| `python capturar_simulacion.py` | Sigue el guion de E1 a E4 en el navegador y guarda el HTML de cada pantalla que usa la simulación de la presentación en `docs/presentacion/simulacion_pantallas.json` (requiere Playwright) | No (base temporal) |
| `python cronometrar_captura.py` | Métrica 2 / PEN-016: mediana de 20 capturas completas y, aparte, el tiempo del sistema al guardar; deja un CSV con los tiempos | Solo las capturas que haga la persona |
| `restaurar.bat` | Restaurar un respaldo arrastrándolo sobre el archivo | Sí, con el sistema cerrado |
| `iniciar.bat` | Abrir el sistema con doble clic | Sí |

## Ramas y versiones de referencia

| Rama | Contenido |
|---|---|
| `main` | Versión estable; se actualiza en cada entrega |
| `desarrollo` | Trabajo del equipo (incrementos I1 a I4, CAM-001 y documentación). GitHub Pages publica el prototipo desde su carpeta `docs/` |
| `cam-001-entregas-parciales` | Donde se desarrolló CAM-001 mientras la cliente decidía; integrada a `desarrollo` el 27 de noviembre. Se conserva como evidencia del control de cambios |
| `segundo-parcial`, `tercer-parcial`, `entrega-final` | Ramas fijas: cada una apunta al commit exacto de su entrega y no se mueve (ver [Cómo verificar cada entrega](#cómo-verificar-cada-entrega)) |

| Versión | Commit | Qué marca |
|---|---|---|
| Segundo parcial | [`dcda239`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/tree/dcda239) | Entrega del segundo parcial (SRS 1.0 y minuta 1.1), 10 nov |
| Versión 1.2 aceptada | [`a718c88`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/tree/a718c88026c2b58763bfa8dbd88466d776f6ddfc) | Código con el que la cliente aceptó T1 a T5, 29 nov (FUE-011) |
| Tercer parcial | [`8acdd9b`](https://github.com/manzanojaret-byte/Proyecto-de-Ingenieria-de-Software/tree/8acdd9b) | Repositorio en la entrega del tercer parcial (SRS 1.4), 30 nov |

## Documentos

| Tipo | Vigente | Versiones anteriores |
|---|---|---|
| Requisitos (SRS, plantilla IEEE 830 adaptada) | [SRS 1.4](docs/SRS_Solicitudes_en_Orden_v1.4.pdf) | [1.3](docs/SRS_Solicitudes_en_Orden_v1.3.pdf) · [1.2, autorizada](docs/SRS_Solicitudes_en_Orden_v1.2.pdf) · [1.0](docs/SRS_Solicitudes_en_Orden_v1.0.docx) |
| Minuta de alcance | [Minuta 1.4, cierre](docs/Minuta_1.4.pdf) | [1.3](docs/Minuta_1.3.pdf) · [1.2](docs/Minuta_1.2.pdf) · [1.1](docs/Minuta_1.1.pdf) |
| Cambio de alcance | [CAM-001 Entregas parciales](docs/CAM-001_Entregas_Parciales.pdf) (autorizado) | — |
| Plan | Plan 1.2 (cinco incrementos, en el [CHANGELOG](CHANGELOG.md#cambios-de-alcance)) | [Plan de desarrollo y Kanban 0.1](docs/Plan_de_Desarrollo_y_Kanban_v0.1.pdf) |
| Evidencia con la cliente | [Evidencia de I3 a I5](docs/Evidencia_I3_I4_I5_Solicitudes_en_Orden.pdf) · [Resultado de los pendientes](docs/Resultado_USB_y_tiempo_de_captura_Solicitudes_en_Orden.pdf) · [Resultado de PEN-016](docs/Resultado_PEN-016_Tiempo_de_captura_Solicitudes_en_Orden.pdf) | [Entrevistas en Slack](docs/Evidencia_Entrevistas_Slack.docx) (segundo parcial) |
| Pruebas | [docs/PRUEBAS.md](docs/PRUEBAS.md) | — |
| Registro de cambios y uso de IA | [CHANGELOG.md](CHANGELOG.md) · [docs/USO_DE_IA.md](docs/USO_DE_IA.md) | — |

Los documentos están juntos en `docs/` con el mismo nombre de siempre porque las presentaciones y la evidencia que recibió la cliente enlazan a esas rutas.

## Estructura

```
README.md                Este archivo
CHANGELOG.md             Cambios de alcance (con autorización de la cliente) y del producto
aplicacion/
  app.py                 Aplicación completa (Flask + SQLite) en un solo módulo; cada regla cita su ID del SRS
  templates/             Pantallas: entrar, registrar, buscar, detalle, pendientes, respaldos
  static/estilo.css      Identidad visual del proyecto
  tests/                 Pruebas automáticas por criterio de aceptación
  *.py, *.bat            Scripts de medición, recorrido en navegador, inicio y restauración (ver arriba)
docs/
  SRS_*, Minuta_*, CAM-001_*, Plan_*   Documentos del proyecto (ver «Documentos»)
  PRUEBAS.md, USO_DE_IA.md, FIGMA.md   Pruebas, uso de IA y guía del prototipo
  capturas/              Capturas del proceso principal; windows/ con las pruebas en la computadora del equipo
  prototipo/             14 pantallas navegables (GitHub Pages)
  mediciones/            Datos de las mediciones (CSV de las 20 capturas de PEN-016)
  aceptacion/            Evidencia de aceptación de la versión entregada (pruebas, recorrido y escenarios)
  presentacion/          Presentación de la entrega final (GitHub Pages)
  entregas/              Documentos entregados en cada parcial y en la entrega final
```
