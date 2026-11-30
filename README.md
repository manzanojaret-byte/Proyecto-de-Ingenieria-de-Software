# Solicitudes en Orden

Sistema para controlar las solicitudes de material de una oficina: una auxiliar registra cada solicitud con folio único, le da seguimiento hasta entregarla y conserva el historial de cada cambio.

Proyecto del **Equipo I · Grupo 502-B** · Ingeniería de Software · Universidad Tecnológica de la Mixteca.
Cliente: Adriana Torres, encargada administrativa (personaje simulado por el docente, Dr. Mario Alberto Moreno Rocha).

| Integrante | Responsabilidad (tercer parcial) |
|---|---|
| Jaret Ramírez Manzano (líder) | Comunicación con la cliente (único contacto); revisión con la cliente y SRS; registro de cambios y uso de IA |
| Kiran Isaac Hernández Flores | Prototipo en Figma |
| Miguel Ángel Soriano Martínez | Aplicación parcial con el proceso principal |
| Ángel Andrés García Barela | Código e historial en GitHub; pruebas, resultados y problemas |

## Proceso principal

1. **Iniciar sesión** con la cuenta de la auxiliar. El sistema toma de la sesión quién hace cada cambio.
2. **Registrar** una solicitud: fecha de solicitud, área, material y cantidad. Se guarda completa o no se guarda, con folio `SOL-AAAA-NNNN`.
3. **Atender**: cambiar el estado a *En proceso* con motivo.
4. **Entregar**: registrar entregas parciales o totales sobre el mismo folio; al completar pasa sola a *Entregada* y sale de pendientes (CAM-001, autorizado por la cliente el 27 de noviembre).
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
- Copia externa: al cierre del día, pulsar «Crear respaldo ahora» y copiar el archivo más reciente a la memoria USB (acordado con la cliente: PEN-015 y FUE-010).
- Restaurar (con el sistema cerrado): arrastrar el respaldo, de la carpeta o de la USB, sobre `aplicacion\restaurar.bat`; o `python app.py restaurar E:\ARCHIVO.db`.

Para usar otra carpeta de datos, defina la variable de entorno `SEO_DATOS`.

## Pruebas

```bat
cd aplicacion
python -m pytest -v
```

Cada prueba lleva el ID del criterio de aceptación del SRS 1.2 (CA-001 a CA-023). Resultados y problemas encontrados: [docs/PRUEBAS.md](docs/PRUEBAS.md).

Prueba de aceptación en navegador, que recorre el proceso principal (incluido el caso de las diez carpetas) y guarda las capturas en `docs/capturas/`:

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
| `desarrollo` | Versión 1.2 del alcance autorizado (RF-001 a RF-008): incrementos I1 a I4 y CAM-001 |
| `cam-001-entregas-parciales` | Donde se desarrolló CAM-001 mientras la cliente decidía; integrada a `desarrollo` el 27 de noviembre |

## Documentos

- [CHANGELOG.md](CHANGELOG.md): registro de cambios del producto y del alcance.
- [docs/PRUEBAS.md](docs/PRUEBAS.md): resultados de pruebas, problemas y línea base de métricas.
- [docs/USO_DE_IA.md](docs/USO_DE_IA.md): registro del uso de inteligencia artificial.
- [docs/FIGMA.md](docs/FIGMA.md): cómo publicar el prototipo e importarlo a Figma.
- [docs/CAM-001_Entregas_Parciales.pdf](docs/CAM-001_Entregas_Parciales.pdf): análisis de impacto del cambio (autorizado).
- [docs/SRS_Solicitudes_en_Orden_v1.4.pdf](docs/SRS_Solicitudes_en_Orden_v1.4.pdf) y [docs/Minuta_1.3.pdf](docs/Minuta_1.3.pdf): requisitos y minuta vigentes (el SRS 1.4 registra la respuesta de la cliente del 29 nov a las 22:36; las versiones 1.2, autorizada por la cliente, y 1.3 se conservan en `docs/`).
- [docs/Evidencia_I3_I4_I5_Solicitudes_en_Orden.pdf](docs/Evidencia_I3_I4_I5_Solicitudes_en_Orden.pdf): evidencia con la que la cliente aceptó T1 a T5 (29 nov, 18:03).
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
