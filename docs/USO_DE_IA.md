# Registro del uso de inteligencia artificial

**Herramienta:** Claude (Anthropic).
**Responsable de revisar y autorizar:** Jaret Ramírez Manzano, líder del equipo.

## Declaración

«Para la elaboración de este trabajo se utilizó Claude (Anthropic) como apoyo en la redacción del análisis de impacto CAM-001 y de los mensajes para la cliente; la programación de la aplicación (Flask y SQLite), de sus pruebas automáticas y de la prueba en navegador; la medición de tiempos de respuesta; la preparación de las pantallas para Figma, y la redacción de esta documentación. Quienes firman este trabajo han revisado y editado el contenido, verificado las fuentes y asumen plena responsabilidad por la versión final.»

## Qué se hizo con IA y cómo se revisó

| Fecha | Actividad | Qué produjo la IA | Revisión humana requerida |
|---|---|---|---|
| 2026-11-26 | Análisis de impacto CAM-001 | Documento y mensaje para la cliente | El líder revisó y envió por Slack |
| 2026-11-26 | Incrementos I1 a I4 y CAM-001 | `app.py`, plantillas, estilos y pruebas | Leer el código, ejecutar las pruebas y probar el proceso principal en Windows |
| 2026-11-26 | Pruebas | 41 pruebas automáticas, prueba en navegador y medición con 10 000 solicitudes | Repetir las pruebas en la computadora del equipo y revisar que cada CA corresponda al SRS |
| 2026-11-26 | Documentación | README, registro de cambios, informe de pruebas y este registro | Revisar redacción y datos |

## Criterios del equipo

- La IA solo implementa requisitos con ID aprobados en el SRS o propuestos en un CAM documentado.
- Lo que depende de una decisión de la cliente se marca como pendiente; la IA no lo da por aprobado.
- Toda prueba se ejecuta antes de declararla aprobada. Los problemas que aparecen se registran en `docs/PRUEBAS.md`, aunque sean errores de la propia prueba.
- Los commits hechos con apoyo de IA llevan la línea `Co-Authored-By: Claude`.
