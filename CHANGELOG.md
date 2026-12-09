# Registro de cambios

Registra los cambios del **alcance** (lo acordado con la cliente) y del **producto** (el código). Cada cambio de alcance necesita la autorización explícita de la cliente; cada cambio de producto queda en el historial de Git. Autoriza cada versión el líder del equipo, Jaret Ramírez Manzano.

## Cambios de alcance

| ID | Fecha | Origen | Cambio | Estado |
|---|---|---|---|---|
| Minuta 1.0 | 2026-11-03 15:38 | Equipo | Alcance inicial: RF-001 a RF-007, exclusiones y catálogos propuestos | Autorizada con precisiones (17:13) |
| Minuta 1.1 / SRS 1.0 | 2026-11-03 | Cliente (FUE-007) | Precisiones: catálogos y máximos aprobados, enteros para pieza, paquete y caja, máximos inclusivos, cuenta identificada, campos corregibles, búsqueda combinada y paginada, observaciones de 1 000 caracteres, Windows y navegador, respaldo diario | Autorizada |
| Plan | 2026-11-26 | Equipo | El plan v0.1 (entregas del 3 al 19 de noviembre) se reprogramó en cinco incrementos, I1 a I5, del 27 de noviembre al 2 de diciembre | Informado a la cliente en CAM-001 §6 |
| CAM-001 | 2026-11-26 00:04 | Cliente | Entregas parciales con el mismo folio, cantidad que falta en pendientes, historial de entregas y recuperación con entrega parcial. Era una exclusión de la minuta 1.1 | **Autorizado el 2026-11-27 17:32** con las propuestas de la sección 7 |
| PEN-015 | 2026-11-27 17:32 | Cliente | Respaldo: base en `C:\SolicitudesEnOrden\datos`, respaldo diario en `C:\SolicitudesEnOrden\respaldos` (últimos 30) y copia a una memoria USB al cierre | Cerrado |
| Plan 1.2 | 2026-11-27 17:32 | Cliente | I3 incluye las entregas parciales; las correcciones pasan a I4; revisión final el 2 de diciembre | Autorizado |
| Minuta 1.2 / SRS 1.2 | 2026-11-27 | Equipo | Incorporan CAM-001, las respuestas de la cliente y el cierre de PEN-015 | **Autorizados el 2026-11-29 01:24** como base de trabajo |
| PEN-008, 009, 010, 014 | 2026-11-29 01:24 | Cliente | Presentaciones aprobadas (25 folders, 5 000 grapas, cinta de 18 mm × 33 m); responde en un día hábil con las preguntas agrupadas en un mensaje; orden: entregas parciales, luego correcciones y respaldo; al cierre recibe la base y el último respaldo, y ningún borrado sin su autorización expresa | Cerrados |
| Revisión I3 a I5 | 2026-11-29 01:24 | Cliente | Se mantienen I3 (30 nov), I4 (1 dic) e I5 (2 dic); revisión por el hilo de Slack con evidencia, sin sesiones en vivo. Para I4 pide registrar en la minuta y el SRS el paso «Crear respaldo ahora» antes de copiar a la USB | Autorizado; el paso se registra en la versión 1.3 |
| Minuta 1.3 / SRS 1.3 | 2026-11-29 | Equipo | Registran el paso «Crear respaldo ahora» antes de copiar a la USB (CAL-004), el cierre de PEN-008, 009, 010 y 014 y la revisión por el hilo | Enviados a la cliente |
| **Aceptación T1 a T5** | 2026-11-29 18:03 | Cliente | Acepta las cinco tareas del flujo de oficina en la versión `a718c88`; valoración 5, 4, 5, 5, 4 (23 de 25). Queda abierta CAL-004 / CA-017 hasta restaurar con la memoria USB física en Windows; pendientes la medición de captura con 20 solicitudes y el rendimiento en la computadora de la oficina | **Aceptado**; registrado en la minuta y el SRS 1.3 |
| CAL-004 / CA-017 | 2026-11-29 19:03 | Equipo | Restauración desde la memoria USB física (D:) en Windows: el folio SOL-2026-0001 vuelve con 6 entregadas y 4 por entregar; las 47 pruebas también pasan en Windows (Python 3.12.6). Capturas en `docs/capturas/windows/` | Hecho; resultado compartido con la cliente |
| Métrica 2 | 2026-11-29 19:08 | Equipo | Tiempo de captura cronometrado en 20 solicitudes y repetido con el mismo resultado: ≈ 20 s por solicitud; en las 20, el folio aparece menos de 1 s después de pulsar Guardar (meta: mediana ≤ 60 s). Se actualizan `docs/PRUEBAS.md`, el SRS 1.3 y la minuta 1.3 | Cumple; Cumple |
| REN-002 | 2026-11-29 19:25 | Equipo | Rendimiento con 10 000 solicitudes en la computadora con Windows 11 del equipo (`aplicacion/medir_rendimiento.py`): folio 10 ms, rango de un mes 9 ms, sin criterios 7 ms, pendientes 516 ms (meta ≤ 2 s). Captura en `docs/capturas/windows/win_rendimiento.png` | Cumple; ningún pendiente abierto |
| Respuesta a los resultados | 2026-11-29 22:36 | Cliente (FUE-012) | Cierra CAL-004 / CA-017 con la USB física para a718c88; da REN-002 por comprobado en el entorno de prueba (no en la computadora de la oficina); considera preliminar la métrica 2 (promedios por paso, no mediana) y pide aclarar 3 s frente a «menos de 1 s»; confirma la aceptación de T1 a T5 | Registrado en el SRS 1.4 y la minuta 1.3; PEN-016 abierto (mediana de captura) y `aplicacion/cronometrar_captura.py` para medirla |
| Corrección métrica 2 | 2026-11-30 | Equipo | El paso de guardar se había anotado como 3 s por error; en las 20 capturas fue menos de 1 s. El promedio de la captura completa queda en ≈ 18 s (17 s de llenado y menos de 1 s para guardar). La mediana sigue pendiente (PEN-016) | Registrado en el SRS 1.4, la minuta 1.3 y `docs/PRUEBAS.md` |
| Métrica 2 cumple | 2026-11-30 | Equipo | Con un promedio de 18 s y tiempos no negativos, la mediana de las 20 capturas no puede pasar de 36 s, por debajo de la meta de 60 s. El valor exacto de la mediana sigue pendiente (PEN-016) | Cumple la meta; valor exacto pendiente |
| Revisión final (PEN-016) | 2026-11-30 07:43 | Cliente (FUE-013) | Confirma el SRS 1.4, la aceptación de T1 a T5, el cierre de CA-017 y REN-002 comprobado en la computadora de prueba. Para la revisión final pide la mediana de las 20 capturas completas comparada con la meta de 60 s o menos, distinguida del tiempo que tarda el sistema en mostrar el folio después de pulsar Guardar | PEN-016 abierto; se registrará en el SRS al cerrarlo |
| PEN-016 medido | 2026-12-05 01:56 | Equipo | 20 capturas completas cronometradas en la computadora del equipo con Windows: mediana de 14.9 s (13.8 a 16.4 s), meta de 60 s o menos. Aparte, el sistema responde con el folio en 40 ms de mediana (27 a 61 ms). Datos en `docs/mediciones/`, detalle en `docs/PRUEBAS.md` y PDF para la cliente en `docs/Resultado_PEN-016_Tiempo_de_captura_Solicitudes_en_Orden.pdf` | Cumple; enviado a la cliente para revisar el cierre |
| PEN-016 cerrado | 2026-12-05 | Cliente (FUE-014) | Acepta el resultado de la mediana de captura (14.9 s; sistema 40 ms). No quedan pendientes abiertos con la cliente | Cerrado |
| Entrega final | 2026-12-05 | Equipo | Versión entregada 1.2 en el commit `f553c1c` (código de la aplicación igual a `a718c88`). Pruebas de aceptación contra el SRS 1.4 (23 de 23 criterios), escenarios de la demostración, instrucciones de uso, pendientes y limitaciones en `docs/entregas/final_502_B_1.pdf`; presentación en `docs/presentacion/` | Entregado |
| Cierre del proyecto | 2026-12-07 11:31 | Cliente (FUE-015) | Acepta la entrega final v1.2 (`f553c1c`) conforme al alcance del SRS 1.4 y da por cerrado el proyecto. Confirma los ocho supuestos pendientes, acepta las limitaciones y confirma la recepción de la base y el respaldo (contienen datos de prueba; la oficina iniciará la captura real con una base sin ellos). REN-002 en la computadora de la oficina y CAL-003 quedan pendientes de ejecución, a cargo de la oficina. Pide asentarlo en la minuta: `docs/Minuta_1.4.pdf` | Cerrado |

## Documentación y repositorio

- **2026-12-05:** README con el estado del proyecto, el mapa de las seis evidencias del tercer parcial, los scripts y un índice de documentos. Se agregan las versiones anteriores del SRS (1.0) y de la minuta (1.1), el plan de desarrollo 0.1, la evidencia de entrevistas y las presentaciones entregadas (`docs/entregas/`). El README enlaza las versiones de referencia (segundo parcial, versión 1.2 aceptada y tercer parcial); `main` queda al día con `desarrollo`. `.gitattributes` conserva los `.bat` con fin de línea de Windows.
- **2026-12-06:** La presentación final pasa a 16 hojas: las hojas 6 a 9 simulan la demostración (E1 a E4) con las pantallas reales de la versión entregada, capturadas con `aplicacion/capturar_simulacion.py`. No cambia el código de la aplicación.
- **2026-12-06:** Entrega a la cliente de la base de datos y del último respaldo (CAL-005, pendiente P-3), adjuntos al documento final, que agrega la sección 4.5 con sus huellas SHA-256 y su contenido. La copia del repositorio no lleva los archivos.
- **2026-12-07:** Minuta 1.4 con las precisiones de cierre de la cliente (FUE-015). El documento final registra FUE-015 y el estado de P-1 a P-4; la presentación muestra el cierre en las hojas 5, 14 y 16. Las hojas 2 y 3 presentan a la cliente y lo que pidió; la hoja del proceso principal sale porque la simulación lo muestra. También sale la hoja «Listo para usarse»; la versión, el repositorio y las instrucciones siguen en el documento final. Quedan 15 hojas.
- **2026-12-08:** Para facilitar la verificación que pidió la evaluación del tercer parcial: ramas fijas `segundo-parcial` (`dcda239`), `tercer-parcial` (`8acdd9b`) y `entrega-final` (`f553c1c`); la acción de GitHub «Verificar entregas» corre las 47 pruebas en Windows sobre `8acdd9b` y `f553c1c` (47 de 47 en ambos); el README agrega «Cómo verificar cada entrega» con el historial de cada corte y el mapa de navegación del prototipo. No cambia la aplicación.

### CAM-001 · Entregas parciales

- **Requisitos:** nuevo RF-008; nuevas RN-016 a RN-019, DAT-007, ERR-011 y ERR-012; modificados EST-002, EST-003, RN-007, RN-009, RF-002, RF-004, RF-005, RF-007, INT-003, INT-004 y CAL-004.
- **Pruebas:** 6 nuevas (CA-018 a CA-023) y 5 actualizadas (CA-008, 009, 011, 012 y 017).
- **Esfuerzo:** 14 horas-persona estimadas. **Entrega afectada:** I3; las correcciones (RF-005) pasan a I4.
- **Respuestas de la cliente (27 nov):** un material por solicitud; sin estado nuevo; la primera entrega puede registrarse desde Registrada; se puede cancelar con entrega parcial, con motivo, y el historial conserva lo entregado; una entrega se corrige con motivo e historial, sin superar lo solicitado y sin dejar faltante en una Entregada (RN-019, CA-023); fechas de entrega desde el día de la solicitud hasta el día del registro; pendientes con folio, área, material, solicitado, entregado y falta, las más antiguas primero; copia del respaldo a una USB al cierre y demostración de la restauración desde la USB en I4.
- **Implementación:** desarrollada en la rama `cam-001-entregas-parciales` e integrada a `desarrollo` el 27 de noviembre, después de la autorización.

## Cambios del producto

### [0.6.3] 2026-12-04
- `cronometrar_captura.py` mide también el tiempo del sistema al guardar: 20 registros en una carpeta temporal, sin tocar los datos. Muestra por separado la mediana de las 20 capturas completas y el tiempo del sistema, como pidió la cliente para PEN-016, y guarda los 40 tiempos en un CSV.

### [0.6.2] 2026-11-30
- `cronometrar_captura.py`: registra el tiempo de cada una de 20 capturas (con cronómetro o con la ventana) y calcula la mediana contra la meta de 60 s (PEN-016).

### [0.6.1] 2026-11-29
- `medir_rendimiento.py`: REN-002 con 10 000 solicitudes en una carpeta temporal, 20 repeticiones por consulta y meta de 2 s; se ejecutó en Windows 11 (folio 10 ms, pendientes 516 ms).

### [0.6.0] 2026-11-27 · I4
- Corrección de una entrega con motivo e historial (RN-019, CA-023): el total no supera lo solicitado, una Entregada no queda con faltante y, si la corrección completa la cantidad, pasa a Entregada.
- Al cancelar con entrega parcial, el historial deja constancia de lo entregado y de lo que faltaba.
- Restauración desde la USB: `restaurar.bat` (arrastrar el respaldo), con rechazo de archivos inexistentes o que no son respaldo (P-07). La pantalla de respaldos explica la copia a la USB al cierre.
- 47 pruebas automáticas; la prueba en navegador incluye la corrección de una entrega.

### [0.5.0] 2026-11-27 · CAM-001 integrado (I3 con entregas)
- Entregas parciales sobre el folio original, con paso automático a Entregada (RF-008, RN-016 a RN-018).
- Pendientes muestra solicitado, entregado y falta; el detalle muestra cada entrega.
- La corrección de la cantidad respeta lo ya entregado; una Entregada no queda con faltante.
- La recuperación del respaldo conserva folio, lo entregado y lo pendiente.
- Desarrollado en la rama `cam-001-entregas-parciales` desde el 26 de noviembre; integrado a `desarrollo` tras la autorización de la cliente.

### [0.4.3] 2026-11-26
- Prototipo navegable de 14 pantallas en `docs/prototipo/`, para GitHub Pages y Figma, con guía en `docs/FIGMA.md`.
- La prueba de aceptación en navegador queda en el repositorio (`aplicacion/recorrido_navegador.py`, en la rama del cambio).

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
