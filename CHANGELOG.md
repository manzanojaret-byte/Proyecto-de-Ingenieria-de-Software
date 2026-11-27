# Registro de cambios

Registra los cambios del **alcance** (lo acordado con la cliente) y del **producto** (el código). Cada cambio de alcance necesita la autorización explícita de la cliente; cada cambio de producto queda en el historial de Git. Autoriza cada versión el líder del equipo, Jaret Ramírez Manzano.

## Cambios de alcance

| ID | Fecha | Origen | Cambio | Estado |
|---|---|---|---|---|
| Minuta 1.0 | 2026-11-03 15:38 | Equipo | Alcance inicial: RF-001 a RF-007, exclusiones y catálogos propuestos | Autorizada con precisiones (17:13) |
| Minuta 1.1 / SRS 1.0 | 2026-11-03 | Cliente (FUE-007) | Precisiones: catálogos y máximos aprobados, enteros para pieza, paquete y caja, máximos inclusivos, cuenta identificada, campos corregibles, búsqueda combinada y paginada, observaciones de 1 000 caracteres, Windows y navegador, respaldo diario | Autorizada |
| Plan | 2026-11-26 | Equipo | El plan v0.1 (entregas del 3 al 19 de noviembre) se reprogramó en cinco incrementos, I1 a I5, del 27 de noviembre al 2 de diciembre | Informado a la cliente en CAM-001 §6 |
| CAM-001 | 2026-11-26 00:04 | Cliente | Entregas parciales con el mismo folio, cantidad que falta en pendientes, historial de entregas y recuperación con entrega parcial. Era una exclusión de la minuta 1.1 | **Análisis de impacto enviado; pendiente de autorización** |

### CAM-001 · Entregas parciales

- **Requisitos:** nuevo RF-008; nuevas RN-016 a RN-018, DAT-007, ERR-011 y ERR-012; modificados EST-002, EST-003, RN-007, RF-002, RF-004, RF-005, RF-007, INT-003, INT-004 y CAL-004.
- **Pruebas:** 5 nuevas (CA-018 a CA-022) y 5 actualizadas (CA-008, 009, 011, 012 y 017).
- **Esfuerzo:** 14 horas-persona. **Entrega afectada:** I3; las correcciones (RF-005) pasan a I4.
- **Implementación:** rama `cam-001-entregas-parciales`, con las propuestas de la sección 7 del análisis. No se integra a `desarrollo` hasta recibir la autorización.

## Cambios del producto

### [Rama cam-001-entregas-parciales] 2026-11-26
- Entregas parciales sobre el folio original, con paso automático a Entregada (RF-008, RN-016 a RN-018).
- Pendientes muestra solicitado, entregado y falta; el detalle muestra cada entrega.
- La corrección respeta lo ya entregado; una Entregada no queda con faltante.
- La recuperación del respaldo conserva folio, lo entregado y lo pendiente.

### [0.4.3] 2026-11-26
- Prototipo navegable de 14 pantallas en `docs/prototipo/`, para GitHub Pages y Figma, con guía en `docs/FIGMA.md`.
- Rama CAM-001: la prueba de aceptación en navegador queda en el repositorio (`aplicacion/recorrido_navegador.py`).

### [0.4.2] 2026-11-26
- Corregido P-05: el folio y las cantidades ya no se parten en dos líneas en las tablas.
- Documentación: informe de pruebas con línea base de métricas, registro de cambios, registro del uso de IA, análisis CAM-001 y capturas del proceso principal.

### [0.4.1] 2026-11-26
- Corregido P-04: los decimales en un material por pieza mostraban un error 500 al corregir.

### [0.4.0] 2026-11-26 · I4
- Correcciones con motivo e historial; la cantidad de una solicitud anterior se revisa con la regla vigente al registrarla (RN-011).
- Respaldo diario automático, botón de respaldo y recuperación por línea de comandos que no reutiliza folios.
- Corregido P-02: al cambiar de litros a piezas, 3.00 se acepta como 3.

### [0.3.0] 2026-11-26 · I3
- Cambio de estado con motivo y control de versión (ERR-004, ERR-005, ERR-009).
- Lista de pendientes como página de inicio.

### [0.2.0] 2026-11-26 · I2
- Detalle con historial y observaciones; búsqueda por folio, fecha, área y estado, combinada y paginada.

### [0.1.0] 2026-11-26 · I1
- Estructura Flask + SQLite, cuenta de la auxiliar, catálogos aprobados y registro con folio anual.
