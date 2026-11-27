# Solicitudes en Orden

Sistema para controlar las solicitudes de material de una oficina: una auxiliar registra cada solicitud con folio único, le da seguimiento hasta entregarla y conserva el historial de cada cambio.

Proyecto del **Equipo I · Grupo 502-B** · Ingeniería de Software · Universidad Tecnológica de la Mixteca.
Cliente: Adriana Torres, encargada administrativa (personaje simulado por el docente, Dr. Mario Alberto Moreno Rocha).

| Integrante | Responsabilidad |
|---|---|
| Jaret Ramírez Manzano (líder) | SRS, evidencia con la cliente, integración y código |
| Kiran Isaac Hernández Flores | Método y métricas de calidad, pruebas |
| Miguel Ángel Soriano Martínez | Plan de desarrollo y tablero Kanban |
| Ángel Andrés García Barela | Minuta, prototipo y objeciones de la cliente |

## Proceso principal

1. **Iniciar sesión** con la cuenta de la auxiliar. El sistema toma de la sesión quién hace cada cambio.
2. **Registrar** una solicitud: fecha de solicitud, área, material y cantidad. Se guarda completa o no se guarda, con folio `SOL-AAAA-NNNN`.
3. **Atender**: cambiar el estado a *En proceso* con motivo.
4. **Entregar**: registrar entregas parciales o totales sobre el mismo folio; al completar pasa sola a *Entregada* (rama `cam-001-entregas-parciales`, pendiente de autorización de la cliente).
5. **Revisar pendientes** y consultar el historial; buscar por folio, fecha de solicitud, área y estado.

Además: correcciones con motivo, observaciones de hasta 1 000 caracteres, y respaldo diario con recuperación.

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
- Restaurar: `python app.py restaurar C:\SolicitudesEnOrden\respaldos\ARCHIVO.db`

La ubicación del respaldo y la copia externa están pendientes de confirmar con la cliente (PEN-015). Para usar otra carpeta, defina la variable de entorno `SEO_DATOS`.

## Pruebas

```bat
cd aplicacion
python -m pytest -v
```

Cada prueba lleva el ID del criterio de aceptación del SRS (CA-001 a CA-022). Resultados y problemas encontrados: [docs/PRUEBAS.md](docs/PRUEBAS.md).

Prueba de aceptación en navegador (rama `cam-001-entregas-parciales`), que recorre el proceso principal y guarda las capturas en `docs/capturas/`:

```bat
cd aplicacion
pip install playwright
python -m playwright install chromium
python recorrido_navegador.py
```

## Prototipo

Las 14 pantallas del proceso principal están en `docs/prototipo/` como páginas navegables; se publican con GitHub Pages y se importan a Figma. Pasos: [docs/FIGMA.md](docs/FIGMA.md).

## Ramas

| Rama | Contenido |
|---|---|
| `main` | Entregas aprobadas |
| `desarrollo` | Versión 1.1 del alcance autorizado (RF-001 a RF-007), incrementos I1 a I4 |
| `cam-001-entregas-parciales` | Cambio de alcance CAM-001 (RF-008); se integra a `desarrollo` cuando la cliente lo autorice |

## Documentos

- [CHANGELOG.md](CHANGELOG.md): registro de cambios del producto y del alcance.
- [docs/PRUEBAS.md](docs/PRUEBAS.md): resultados de pruebas, problemas y línea base de métricas.
- [docs/USO_DE_IA.md](docs/USO_DE_IA.md): registro del uso de inteligencia artificial.
- [docs/FIGMA.md](docs/FIGMA.md): cómo publicar el prototipo e importarlo a Figma.
- [docs/CAM-001_Entregas_Parciales.pdf](docs/CAM-001_Entregas_Parciales.pdf): análisis de impacto del cambio.
- `502_B_1.pdf`: entrega del segundo parcial (SRS v1.0 y minuta 1.1).

## Estructura

```
aplicacion/
  app.py            Aplicación completa (Flask + SQLite) en un solo módulo; cada regla cita su ID del SRS
  templates/        Pantallas (registrar, buscar, detalle, pendientes, respaldos, entrar)
  static/estilo.css Identidad visual del proyecto
  tests/            Pruebas automáticas por criterio de aceptación
docs/               Pruebas, uso de IA, CAM-001, capturas y prototipo
```
