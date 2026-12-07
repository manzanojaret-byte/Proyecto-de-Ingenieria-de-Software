# Registro del uso de inteligencia artificial

**Herramienta:** Claude (Anthropic).
**Responsable de revisar y autorizar:** Jaret Ramírez Manzano, líder del equipo.

## Declaración

«Para la elaboración de este trabajo se utilizó Claude (Anthropic) como apoyo en la redacción del análisis de impacto CAM-001, de los mensajes para la cliente, de la actualización del SRS a las versiones 1.2, 1.3 y 1.4 y de la minuta a las versiones 1.2 y 1.3, de la evidencia para la cliente y de las presentaciones; la programación de la aplicación (Flask y SQLite), de sus pruebas automáticas, de la prueba en navegador y de los scripts de medición; la preparación de las pantallas para Figma, y la redacción y organización de esta documentación y del repositorio. Quienes firman este trabajo han revisado y editado el contenido, verificado las fuentes y asumen plena responsabilidad por la versión final.»

## Qué se hizo con IA y cómo se revisó

| Fecha | Actividad | Qué produjo la IA | Revisión humana requerida |
|---|---|---|---|
| 2026-11-26 | Análisis de impacto CAM-001 | Documento y mensaje para la cliente | El líder revisó y envió por Slack |
| 2026-11-26 | Incrementos I1 a I4 y CAM-001 | `app.py`, plantillas, estilos y pruebas | Leer el código, ejecutar las pruebas y probar el proceso principal en Windows |
| 2026-11-26 | Pruebas | 41 pruebas automáticas, prueba en navegador y medición con 10 000 solicitudes | Repetir las pruebas en la computadora del equipo y revisar que cada CA corresponda al SRS |
| 2026-11-26 | Documentación | README, registro de cambios, informe de pruebas y este registro | Revisar redacción y datos |
| 2026-11-26 | Prototipo | 14 pantallas navegables para GitHub Pages y guía para Figma | Importar y enlazar en Figma; revisar que cada pantalla corresponda a la aplicación |
| 2026-11-27 | Integración de CAM-001 e I4 | Corrección de entregas (RN-019), constancia al cancelar, restauración desde la USB y 6 pruebas nuevas | Comprobar en Windows `restaurar.bat` con una USB real antes de la demostración de I4 |
| 2026-11-27 | SRS 1.2 y minuta 1.2 | Cambios de requisitos, trazabilidad y pendientes a partir de las respuestas de la cliente | El líder compara cada cambio con el mensaje de la cliente antes de enviarlos |
| 2026-11-29 | SRS 1.3, minuta 1.3 y evidencia de I3 a I5 | Documentos, video del caso de las diez carpetas y PDF de evidencia para la cliente | El líder revisó y envió por Slack; la cliente aceptó T1 a T5 |
| 2026-11-29 | Prueba en Windows y REN-002 | Guía de pasos y `medir_rendimiento.py` | El equipo ejecutó las 47 pruebas, la restauración desde la USB y la medición en su computadora; las capturas son del equipo |
| 2026-11-29 | Presentación del tercer parcial | `502_B_1.pdf` con las seis evidencias y sus anexos | Revisada y firmada por el líder |
| 2026-11-30 | SRS 1.4 | Registro de la respuesta de la cliente (FUE-012), PEN-016 y la aclaración de la métrica 2 | El líder revisó cada cambio contra el mensaje de la cliente |
| 2026-11-30 | Métrica 2 | `cronometrar_captura.py` y la cota de la mediana (con un promedio de 18 s no puede pasar de 36 s) | Los tiempos los midió el equipo; la IA no generó mediciones |
| 2026-12-04 | PEN-016 | `cronometrar_captura.py` mide aparte el tiempo del sistema al guardar | El equipo hace las 20 capturas; el script solo registra y calcula |
| 2026-12-05 | Repositorio | README con estado y mapa de evidencias, índice de documentos, versiones de referencia y orden de `docs/` | Revisar que los enlaces abran |
| 2026-12-05 | PEN-016 | Revisión de que las horas del CSV correspondan a capturas reales, cálculo de la mediana y su registro en la documentación | Los 20 tiempos los cronometró el equipo en el sistema; el script guardó la hora de cada uno |
| 2026-12-05 | Entrega final | `escenarios_demo.py`, matriz de pruebas de aceptación contra el SRS 1.4, instrucciones de uso, pendientes y limitaciones (502_B_1.pdf) y la presentación web | El líder revisó cada criterio contra el SRS y los resultados de las pruebas; las pruebas se ejecutaron sobre `f553c1c` |
| 2026-12-07 | Cierre con la cliente | Mensaje de cierre, base y respaldo adjuntos al PDF con sus huellas, minuta 1.4 con las precisiones de la cliente (FUE-015) y actualización del documento final y la presentación | El líder envió el mensaje y la cliente respondió por escrito; cada precisión de la minuta se comparó con su respuesta |

## Criterios del equipo

- La IA solo implementa requisitos con ID aprobados en el SRS o propuestos en un CAM documentado.
- Lo que depende de una decisión de la cliente se marca como pendiente; la IA no lo da por aprobado.
- La IA no inventa mediciones ni respuestas de la cliente: cada dato medido viene del equipo y cada decisión, de un mensaje de la cliente con su ID de fuente (FUE).
- Toda prueba se ejecuta antes de declararla aprobada. Los problemas que aparecen se registran en `docs/PRUEBAS.md`, aunque sean errores de la propia prueba.
- Los commits hechos con apoyo de IA llevan la línea `Co-Authored-By: Claude`.
