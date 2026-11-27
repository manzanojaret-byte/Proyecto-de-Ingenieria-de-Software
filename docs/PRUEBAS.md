# Pruebas: resultados y problemas identificados

Ejecución: 26 de noviembre de 2026, con apoyo de Claude. Debe repetirse en la computadora del equipo con `python -m pytest -v`.

## Resumen

| Versión | Pruebas | Aprobadas | Fallidas | Tiempo |
|---|---|---|---|---|
| `desarrollo` (alcance 1.1, RF-001 a RF-007) | 32 | 32 | 0 | 6.8 s |
| `cam-001-entregas-parciales` (con RF-008) | 41 | 41 | 0 | 8.5 s |

Las pruebas usan una base temporal y un reloj fijo (2026-11-02 10:00), así que sus resultados se repiten. Cubren CA-001 a CA-017 en `desarrollo` y CA-001 a CA-022 en la rama del cambio.

## Prueba de aceptación del proceso principal (navegador)

Recorrido completo en Chromium sobre la rama `cam-001-entregas-parciales`. Capturas en `docs/capturas/`.

| Tarea | Verificación | Resultado |
|---|---|---|
| T1 Iniciar sesión | Abre pendientes y muestra «Sesión: Laura Méndez» | Aprobada |
| T2 Registrar | 51 carpetas se rechaza (máximo 50) y conserva lo capturado | Aprobada |
| T2 Registrar | 10 carpetas se guardan como SOL-2026-0003 en Registrada | Aprobada |
| T3 Atender | Pasa a En proceso con motivo e historial | Aprobada |
| T4 Entregar | 6 de 10 deja 4 pendientes con el mismo folio | Aprobada |
| T4 Entregar | 5 con 4 pendientes se rechaza (ERR-011) | Aprobada |
| T5 Pendientes | Muestra folio, área, material y falta 4 | Aprobada |
| T5 Pendientes | Cada folio y cada faltante ocupan una sola línea (P-05) | Aprobada |
| T4 Entregar | Con 4 más se completa y pasa sola a Entregada | Aprobada |
| T5 Pendientes | La solicitud completa sale de la lista | Aprobada |
| Buscar | Área Administración + estado Entregada la encuentra | Aprobada |
| Respaldo | Respaldo diario creado al iniciar sesión | Aprobada |
| Navegador | Sin errores de JavaScript | Aprobada |

## Problemas identificados

| ID | Incremento | Tipo | Problema | Causa | Solución | Estado |
|---|---|---|---|---|---|---|
| P-01 | I2 | Prueba | CA-015 no detectaba la protección de observaciones | La prueba intentaba modificar observaciones en una solicitud sin observaciones; el trigger de SQLite actúa por fila y no se disparó, así que la prueba fallaba sin que hubiera defecto en el sistema. | Se registra la solicitud con una observación inicial antes de intentar modificarla. | Corregido |
| P-02 | I4 | Defecto | Al corregir el material, una cantidad entera en litros (3.00) se rechazaba al pasar a un material por pieza | La cantidad se volvía a texto con dos decimales («3.00») y la validación de piezas rechaza cualquier punto decimal. | La validación trabaja con la cantidad en centésimas (validar_centesimas): 3.00 litros pasa a 3 piezas y 2.50 se rechaza. Se corrigió también la prueba, que daba por bueno el rechazo. | Corregido |
| P-03 | I4 | Riesgo de diseño | Al restaurar un respaldo, el consecutivo de folios volvía al del respaldo y un folio perdido podía asignarse otra vez | Se detectó al preparar la prueba de recuperación: lo registrado después del último respaldo se pierde, y su folio quedaría libre, contra RN-005. | restaurar() conserva el mayor consecutivo entre la base actual y el respaldo; prueba test_restaurar_no_reutiliza_folios. | Corregido |
| P-04 | I4 | Defecto | Corregir una cantidad con decimales en un material por pieza producía un error 500 en lugar de ERR-003 | El mensaje de error buscaba el campo «nombre» del material, pero en la consulta de la solicitud el campo se llama «material». Lo detectó la prueba de entregas de CAM-001 al capturar 1.5 paquetes. | El mensaje ya no depende del nombre del campo; prueba nueva en CA-010 para la versión principal. | Corregido |
| P-05 | CAM-001 | Usabilidad | En la lista de pendientes, el folio («SOL-2026-» / «0001») y el faltante («8» / «paquete») se partían en dos líneas al agregar las columnas de entregado y falta | Lo detectó la prueba de aceptación en el navegador (captura 06). | El folio y las cantidades con su unidad no se cortan (white-space: nowrap); la prueba en navegador verifica que cada folio y cada faltante ocupen una sola línea. | Corregido |

Se encontraron dos defectos del producto (P-02 y P-04), un riesgo de diseño (P-03), un error en una prueba (P-01) y un detalle de usabilidad (P-05). Ninguno queda abierto. P-04 lo encontró una prueba de CAM-001, pero afectaba a la versión principal: se corrigió primero en `desarrollo` y luego se integró a la rama del cambio.

## Rendimiento con 10 000 solicitudes (REN-002)

Base sintética de 10 000 solicitudes; mediana y peor caso de 20 consultas, medidos en el servidor sin el dibujo del navegador. Equipo de prueba: Linux x86_64 con 2 CPU. Debe repetirse en la computadora con Windows de la oficina.

| Consulta | Mediana | Peor caso | Meta |
|---|---|---|---|
| Folio exacto (SOL-2026-7341) | 2 ms | 21 ms | ≤ 2 s |
| Rango de un mes + área | 2 ms | 12 ms | ≤ 2 s |
| Sin criterios, página 1 | 1 ms | 2 ms | ≤ 2 s |
| Lista de pendientes completa (≈5 000 pendientes) | 147 ms | 184 ms | ≤ 2 s |

## Línea base de las métricas de calidad

La evaluación del segundo parcial pidió una línea base medida, no solo la meta. Valores al 26 de noviembre de 2026:

| Métrica | Línea base | Meta | Observación |
|---|---|---|---|
| 1 Satisfacción de la cliente | Sin medir | ≥ 85 % | Se aplica el cuestionario en la revisión del proceso funcional (I5) |
| 2 Tiempo de creación de una solicitud | Sin medir con usuario | Mediana ≤ 60 s | Requiere a una persona; se mide en la misma revisión |
| 3 Tiempo de respuesta de consultas | Folio 2 ms; rango 2 ms; pendientes 147 ms (servidor, 10 000 solicitudes) | Mediana ≤ 2 s | Cumple en el equipo de prueba |
| 4 Defectos detectados | 2 defectos del producto en 41 pruebas (4.9 %); 0 críticos o altos abiertos | 0 críticos o altos abiertos | Cumple |
| 5 Avance funcional | 7 de 7 RF del alcance 1.1 implementados y probados; 0 aceptados por la cliente | 100 % aceptados | La aceptación se pide en la revisión con la cliente |

## Detalle por prueba

### `desarrollo`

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
| `test_respaldo` | CA-017 | `test_ca017_restaurar_respaldo` | Aprobada |
| `test_respaldo` | CAL-004 | `test_restaurar_no_reutiliza_folios` | Aprobada |

### `cam-001-entregas-parciales`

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
| `test_entregas` | CAL-004 | `test_entregas_no_se_editan_ni_borran` | Aprobada |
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
| `test_respaldo` | CA-017 | `test_ca017_restaurar_respaldo` | Aprobada |
| `test_respaldo` | CAL-004 | `test_restaurar_no_reutiliza_folios` | Aprobada |
