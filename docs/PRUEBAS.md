# Pruebas: resultados y problemas identificados

Última ejecución: 27 de noviembre de 2026, con apoyo de Claude, sobre la rama `desarrollo` (versión 1.2: RF-001 a RF-008, con CAM-001 autorizado). Se repitió en la computadora con Windows del equipo el 29 de noviembre (sección siguiente).

## Resumen

| Fecha | Versión probada | Pruebas | Aprobadas | Fallidas | Tiempo |
|---|---|---|---|---|---|
| 26 nov | `desarrollo`, alcance 1.1 (RF-001 a RF-007) | 32 | 32 | 0 | 6.8 s |
| 26 nov | `cam-001-entregas-parciales`, propuesta de CAM-001 | 41 | 41 | 0 | 8.5 s |
| 27 nov | `desarrollo`, versión 1.2: CAM-001 integrado e I4 | **47** | **47** | 0 | 7.0 s |
| 29 nov | La misma versión, en la computadora del equipo con Windows 11 y Python 3.12.6 | 47 | 47 | 0 | 86.5 s |
| 5 dic | **Versión entregada 1.2, commit `f553c1c`** (mismo código de la aplicación que `a718c88`), Linux y Python 3.13. Además: 15 de 15 comprobaciones en el navegador y 20 de 20 pasos de los escenarios E1 a E5; evidencia en `docs/aceptacion/` | 47 | 47 | 0 | 8.7 s |

Las pruebas usan una base temporal y un reloj fijo (2026-11-02 10:00), así que sus resultados se repiten. Cubren los criterios de aceptación CA-001 a CA-023, iguales en el SRS 1.2, 1.3 y 1.4.

## Prueba en Windows (29 de noviembre)

El equipo repitió las pruebas en su computadora con Windows y Python 3.12.6: **47 de 47 aprobadas** en 86.5 s. También restauró desde la memoria USB física (D:) un respaldo con una entrega parcial: el folio SOL-2026-0001 volvió con 6 entregadas y 4 por entregar, y regresó a pendientes (CAL-004 / CA-017). En la misma computadora se midió REN-002 con 10 000 solicitudes: folio 10 ms y pendientes 516 ms (cumple). Capturas en `docs/capturas/windows/`.

## Prueba de aceptación del proceso principal (navegador)

Recorrido completo en Chromium con `aplicacion/recorrido_navegador.py`, que incluye el caso que pidió la cliente para la demostración: de diez carpetas se entregan seis, se rechaza entregar cinco y, al entregar las cuatro restantes, el folio sale de pendientes con las dos entregas en el historial. Capturas en `docs/capturas/`.

| Verificación | Resultado |
|---|---|
| T1 Iniciar sesión: abre pendientes y muestra «Sesión: Laura Méndez» | Aprobada |
| T2 Registrar: 51 carpetas se rechaza (máximo 50) y conserva lo capturado | Aprobada |
| T2 Registrar: 10 carpetas se guardan como SOL-2026-0003 en Registrada | Aprobada |
| T3 Atender: pasa a En proceso con motivo e historial | Aprobada |
| T4 Entregar: 6 de 10 deja 4 pendientes con el mismo folio | Aprobada |
| T4 Entregar: 5 con 4 pendientes se rechaza (ERR-011) | Aprobada |
| T5 Pendientes: muestra folio, área, material y falta 4 | Aprobada |
| P-05: cada folio y cada faltante ocupan una sola línea | Aprobada |
| T4 Entregar: con 4 más se completa y pasa sola a Entregada | Aprobada |
| T5 Pendientes: la solicitud completa sale de la lista | Aprobada |
| Buscar: área Administración + estado Entregada la encuentra | Aprobada |
| I4 Corregir entrega: 5 → 3 con motivo; falta 5 y el valor anterior queda en el historial | Aprobada |
| I4 Corregir entrega: 9 de 8 supera lo solicitado y se rechaza (ERR-011) | Aprobada |
| Respaldo diario creado al iniciar sesión | Aprobada |
| Sin errores de JavaScript en el navegador | Aprobada |

## Problemas identificados

| ID | Incremento | Tipo | Problema | Causa | Solución | Estado |
|---|---|---|---|---|---|---|
| P-01 | I2 | Prueba | CA-015 no detectaba la protección de observaciones | La prueba intentaba modificar observaciones en una solicitud sin observaciones; el trigger de SQLite actúa por fila y no se disparó, así que la prueba fallaba sin que hubiera defecto en el sistema. | Se registra la solicitud con una observación inicial antes de intentar modificarla. | Corregido |
| P-02 | I4 | Defecto | Al corregir el material, una cantidad entera en litros (3.00) se rechazaba al pasar a un material por pieza | La cantidad se volvía a texto con dos decimales («3.00») y la validación de piezas rechaza cualquier punto decimal. | La validación trabaja con la cantidad en centésimas (validar_centesimas): 3.00 litros pasa a 3 piezas y 2.50 se rechaza. Se corrigió también la prueba, que daba por bueno el rechazo. | Corregido |
| P-03 | I4 | Riesgo de diseño | Al restaurar un respaldo, el consecutivo de folios volvía al del respaldo y un folio perdido podía asignarse otra vez | Se detectó al preparar la prueba de recuperación: lo registrado después del último respaldo se pierde, y su folio quedaría libre, contra RN-005. | restaurar() conserva el mayor consecutivo entre la base actual y el respaldo; prueba test_restaurar_no_reutiliza_folios. | Corregido |
| P-04 | I4 | Defecto | Corregir una cantidad con decimales en un material por pieza producía un error 500 en lugar de ERR-003 | El mensaje de error buscaba el campo «nombre» del material, pero en la consulta de la solicitud el campo se llama «material». Lo detectó la prueba de entregas de CAM-001 al capturar 1.5 paquetes. | El mensaje ya no depende del nombre del campo; prueba nueva en CA-010 para la versión principal. | Corregido |
| P-05 | CAM-001 | Usabilidad | En la lista de pendientes, el folio («SOL-2026-» / «0001») y el faltante («8» / «paquete») se partían en dos líneas al agregar las columnas de entregado y falta | Lo detectó la prueba de aceptación en el navegador (captura 06). | El folio y las cantidades con su unidad no se cortan (white-space: nowrap); la prueba en navegador verifica que cada folio y cada faltante ocupen una sola línea. | Corregido |
| P-06 | I4 | Proceso | Al editar la plantilla de respaldos, el texto nuevo quedó repetido entre cada carácter y la pantalla dejó de mostrar el formulario | El guion de edición buscó el primer «{% endblock %}» de la plantilla, que está antes de la sección por reemplazar, y reemplazó una cadena vacía. Lo detectó la prueba CA-017, que no encontró el formulario de respaldo. | Se restauró la plantilla desde Git y se editó buscando el último «{% endblock %}». Ningún commit tuvo el error. | Corregido |
| P-07 | I4 | Defecto | Restaurar con una ruta que no existe (por ejemplo, una letra de USB equivocada) creaba un archivo vacío en esa ruta, y un archivo que no era respaldo mostraba un error en inglés | sqlite3.connect crea la base si no existe. Se detectó al preparar la restauración desde la USB, antes de entregarla. | restaurar() revisa que el archivo exista y que sea un respaldo del sistema; el mensaje es «No se restauró nada: …» en español. Prueba test_restaurar_un_archivo_que_no_es_respaldo. | Corregido |

Se encontraron tres defectos del producto (P-02, P-04 y P-07), un riesgo de diseño (P-03), un error en una prueba (P-01), un error del proceso de edición (P-06) y un detalle de usabilidad (P-05). Ninguno queda abierto. P-04 lo encontró una prueba de CAM-001, pero afectaba a la versión principal: se corrigió primero en `desarrollo` y luego se integró a la rama del cambio.

## Rendimiento con 10 000 solicitudes (REN-002)

Medido el 26 de noviembre; las consultas no cambiaron después. Base sintética de 10 000 solicitudes; mediana y peor caso de 20 consultas, medidos en el servidor sin el dibujo del navegador. Equipo de prueba: Linux x86_64 con 2 CPU. El 29 de noviembre se repitió en la computadora con Windows del equipo (tabla siguiente) con `aplicacion/medir_rendimiento.py`, que crea las 10 000 solicitudes en una carpeta temporal y no toca los datos del sistema.

| Consulta | Mediana | Peor caso | Meta |
|---|---|---|---|
| Folio exacto (SOL-2026-7341) | 2 ms | 21 ms | ≤ 2 s |
| Rango de un mes + área | 2 ms | 12 ms | ≤ 2 s |
| Sin criterios, página 1 | 1 ms | 2 ms | ≤ 2 s |
| Lista de pendientes completa (≈5 000 pendientes) | 147 ms | 184 ms | ≤ 2 s |

**Windows (29 nov, 19:25):** Windows 11, Python 3.12.6, 8 CPU; misma base y 20 repeticiones. Captura en `docs/capturas/windows/win_rendimiento.png`.

| Consulta | Mediana | Peor caso | Meta |
|---|---|---|---|
| Folio exacto (SOL-2026-7341) | 10 ms | 76 ms | ≤ 2 s |
| Rango de un mes + área | 9 ms | 95 ms | ≤ 2 s |
| Sin criterios, página 1 | 7 ms | 9 ms | ≤ 2 s |
| Lista de pendientes completa (5 077 pendientes) | 516 ms | 771 ms | ≤ 2 s |

Cumple en los dos equipos.

## Tiempo de captura de una solicitud (métrica 2, PEN-016)

Lo pidió la cliente para la revisión final (30 nov, 07:43): la mediana de 20 capturas completas comparada con la meta de 60 s o menos, separada de lo que tarda el sistema en mostrar el folio después de pulsar Guardar.

**Cómo se midió (5 de diciembre de 2026, computadora del equipo con Windows):** una persona del equipo hizo 20 capturas completas en el sistema, variando área, material y cantidad. Cada tiempo va desde que aparece el formulario vacío hasta que se ve el mensaje con el folio, cronometrado con el celular y escrito en `aplicacion/cronometrar_captura.py`, que guarda la hora de cada registro. Después, el mismo script midió el sistema con otros 20 registros en una carpeta temporal. Datos: [docs/mediciones/tiempos_captura_2026-12-05_0156.csv](mediciones/tiempos_captura_2026-12-05_0156.csv) · captura: [win_cronometrar_captura.png](capturas/windows/win_cronometrar_captura.png).

| Medición | Mediana | Mínimo | Máximo | Promedio | Meta | Resultado |
|---|---|---|---|---|---|---|
| Captura completa (20 capturas) | **14.9 s** | 13.8 s | 16.4 s | 15.0 s | Mediana ≤ 60 s | **Cumple** |
| Sistema: de pulsar Guardar a responder con el folio (20 registros) | **40 ms** | 27 ms | 61 ms | — | — | Menos de 1 s, como se había reportado |

La hora de cada registro del CSV queda entre 18 y 37 s después de la anterior: la duración de una captura más el tiempo de escribirla.

| Captura | Hora | Segundos |
|---|---|---|
| 1 | 01:48:14 | 14.4 |
| 2 | 01:48:34 | 15.3 |
| 3 | 01:48:59 | 16.2 |
| 4 | 01:49:17 | 16.2 |
| 5 | 01:49:41 | 14.6 |
| 6 | 01:50:18 | 15.2 |
| 7 | 01:50:42 | 15.1 |
| 8 | 01:51:15 | 16.2 |
| 9 | 01:51:39 | 14.6 |
| 10 | 01:52:00 | 15.2 |
| 11 | 01:52:26 | 14.6 |
| 12 | 01:52:50 | 16.4 |
| 13 | 01:53:21 | 13.9 |
| 14 | 01:53:45 | 14.3 |
| 15 | 01:54:14 | 15.2 |
| 16 | 01:54:41 | 14.5 |
| 17 | 01:55:13 | 13.8 |
| 18 | 01:55:46 | 14.7 |
| 19 | 01:56:19 | 15.2 |
| 20 | 01:56:44 | 14.5 |

## Línea base de las métricas de calidad

La evaluación del segundo parcial pidió una línea base medida, no solo la meta. Valores al 29 de noviembre de 2026:

| Métrica | Línea base | Meta | Observación |
|---|---|---|---|
| 1 Satisfacción de la cliente | 23 de 25 (92 %): a) 5, b) 4, c) 5, d) 5, e) 4, el 29 nov | ≥ 85 % | Cumple; la cliente quiere valorarlo también en la captura habitual y con la USB física |
| 2 Tiempo de creación de una solicitud | Mediana de 20 capturas completas cronometradas el 5 dic: **14.9 s** (13.8 a 16.4 s); el sistema responde con el folio en 40 ms de mediana. Antes (29 nov) solo había promedios por paso: ≈ 18 s | Mediana ≤ 60 s | Cumple. PEN-016 enviado a la cliente para que revise su cierre |
| 3 Tiempo de respuesta de consultas | Con 10 000 solicitudes, en Windows: folio 10 ms; rango 9 ms; pendientes 516 ms (en Linux: 2, 2 y 147 ms) | Mediana ≤ 2 s | Cumple; la cliente lo dio por comprobado en el entorno de prueba (FUE-012). No se midió en la computadora de la oficina |
| 4 Defectos detectados | 3 defectos del producto en 47 pruebas (6.4 %); 0 críticos o altos abiertos | 0 críticos o altos abiertos | Cumple |
| 5 Avance funcional | 8 de 8 RF implementados y probados; T1 a T5 aceptadas por la cliente el 29 nov 18:03 (versión a718c88) | 100 % aceptados | Cumple; CAL-004 / CA-017 también se comprobó con la USB física en Windows el 29 nov |

**Qué midió cada cifra en la primera medición de la métrica 2 (29 nov; aclaración que pidió la cliente en FUE-012).** La medición del 5 de diciembre, con los 20 tiempos guardados, la sustituye (sección «Tiempo de captura de una solicitud»). Los valores por paso son promedios de las 20 capturas; su suma (≈ 18 s) es el promedio de la captura completa, no la mediana. Corrección del equipo (30 nov): el paso de guardar se había anotado como 3 s por error; en las 20 capturas, desde que se pulsa Guardar hasta que aparece el folio, fue menos de 1 s. Como los tiempos no pueden ser negativos, un promedio de 18 s implica que la mediana no pasa de 36 s (si pasara, al menos 10 de las 20 capturas tardarían más de 36 s y solas sumarían más de 360 s, que es el total); por eso la meta de 60 s se cumple. Aun así, el valor exacto de la mediana se documentará midiendo de nuevo 20 capturas con `aplicacion/cronometrar_captura.py`, que guarda cada tiempo en un CSV, calcula la mediana y mide aparte el tiempo del sistema al guardar, como pidió la cliente para la revisión final (30 nov).

## Detalle por prueba

### `desarrollo`, versión 1.2 (27 nov)

| Módulo | Criterio | Prueba | Resultado |
|---|---|---|---|
| `test_consulta` | CA-005 | `test_ca005_folio_existente_abre_el_detalle` | Aprobada |
| `test_consulta` | CA-005 | `test_ca005_folio_inexistente` | Aprobada |
| `test_consulta` | CA-006 | `test_ca006_dia_exacto_y_rango_con_extremos` | Aprobada |
| `test_consulta` | CA-006 | `test_ca006_rango_invertido` | Aprobada |
| `test_consulta` | CA-007 | `test_ca007_filtros_combinados` | Aprobada |
| `test_consulta` | CA-007 | `test_ca007_sin_criterios_paginado_mas_reciente_primero` | Aprobada |
| `test_consulta` | CA-013 | `test_ca013_observaciones_con_responsable_y_limite` | Aprobada |
| `test_consulta` | CA-015 | `test_ca015_historial_no_se_edita_ni_borra` | Aprobada |
| `test_correccion` | CA-010 | `test_ca010_correccion_conserva_lo_anterior` | Aprobada |
| `test_correccion` | CA-010 | `test_ca010_otros_campos_y_validaciones` | Aprobada |
| `test_correccion` | CA-011 | `test_ca011_entregada_se_corrige_sin_reabrir` | Aprobada |
| `test_correccion` | CA-014 | `test_ca014_regla_nueva_no_cambia_lo_anterior` | Aprobada |
| `test_correccion` | CAM-001 | `test_cam001_cantidad_no_menor_que_lo_entregado` | Aprobada |
| `test_entregas` | CA-018 | `test_ca018_entrega_parcial_conserva_el_folio` | Aprobada |
| `test_entregas` | CA-019 | `test_ca019_entrega_mayor_que_lo_pendiente` | Aprobada |
| `test_entregas` | CA-020 | `test_ca020_completar_pasa_a_entregada_y_sale_de_pendientes` | Aprobada |
| `test_entregas` | CA-021 | `test_ca021_historial_muestra_ambas_entregas` | Aprobada |
| `test_entregas` | CA-022 | `test_ca022_fecha_de_entrega_invalida` | Aprobada |
| `test_entregas` | CAL-004 | `test_entrega_respeta_la_unidad` | Aprobada |
| `test_entregas` | CAL-004 | `test_cancelar_con_entrega_parcial` | Aprobada |
| `test_entregas` | CA-023 | `test_ca023_corregir_entrega_con_motivo_e_historial` | Aprobada |
| `test_entregas` | CA-023 | `test_ca023_correccion_no_supera_lo_solicitado` | Aprobada |
| `test_entregas` | CA-023 | `test_ca023_entregada_no_se_reabre_al_corregir` | Aprobada |
| `test_entregas` | CAL-004 | `test_correccion_que_completa_pasa_a_entregada` | Aprobada |
| `test_entregas` | CAL-004 | `test_correccion_de_entrega_detecta_conflicto` | Aprobada |
| `test_entregas` | CAL-004 | `test_de_una_entrega_solo_se_corrige_la_cantidad` | Aprobada |
| `test_estados` | CA-008 | `test_ca008_recorrido_completo_con_historial` | Aprobada |
| `test_estados` | CA-009 | `test_ca009_transiciones_no_permitidas` | Aprobada |
| `test_estados` | CA-003 | `test_ca003_folio_de_cancelada_no_se_reutiliza` | Aprobada |
| `test_estados` | ERR-009 | `test_err009_version_vieja_no_pisa_cambios` | Aprobada |
| `test_estados` | CA-012 | `test_ca012_pendientes_en_orden_sin_finales` | Aprobada |
| `test_estados` | CA-007 | `test_ca007_estado_combinado_con_area` | Aprobada |
| `test_registro` | CA-001 | `test_ca001_registro_valido` | Aprobada |
| `test_registro` | CA-002 | `test_ca002_datos_incorrectos_no_guardan` | Aprobada |
| `test_registro` | CA-002 | `test_ca002_conserva_lo_capturado` | Aprobada |
| `test_registro` | CA-002 | `test_ca002_maximo_inclusivo_y_litros` | Aprobada |
| `test_registro` | CA-003 | `test_ca003_folio_consecutivo_y_anual` | Aprobada |
| `test_registro` | CA-004 | `test_ca004_doble_envio_no_duplica` | Aprobada |
| `test_registro` | CA-004 | `test_ca004_fallo_al_guardar_no_deja_nada` | Aprobada |
| `test_registro` | CA-016 | `test_ca016_sin_sesion_no_registra` | Aprobada |
| `test_registro` | CA-016 | `test_ca016_responsable_desde_la_sesion` | Aprobada |
| `test_registro` | RN-011 | `test_rn011_guarda_la_regla_vigente` | Aprobada |
| `test_respaldo` | CAL-004 | `test_respaldo_diario_una_vez_por_dia` | Aprobada |
| `test_respaldo` | CAL-004 | `test_conserva_los_ultimos_30` | Aprobada |
| `test_respaldo` | CA-017 | `test_ca017_restaurar_respaldo_desde_la_usb` | Aprobada |
| `test_respaldo` | CAL-004 | `test_restaurar_no_reutiliza_folios` | Aprobada |
| `test_respaldo` | CAL-004 | `test_restaurar_un_archivo_que_no_es_respaldo` | Aprobada |
