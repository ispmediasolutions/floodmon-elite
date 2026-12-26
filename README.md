# FLOODMON ELITE

**Estado: rediseño desde cero.**

El contenido de la implementación anterior fue retirado porque no correspondía al objetivo del proyecto.

## Objetivo del proyecto

Construir una solución Linux para monitoreo, detección y mitigación controlada de ataques de red, incluyendo SYN Flood y patrones DDoS, orientada a servidores que alojan servicios IPTV.

## Estado actual

Este repositorio está en fase de rediseño. No debe considerarse una herramienta operativa ni instalarse en producción.

La nueva implementación se desarrollará y validará primero en un entorno de laboratorio. No se habilitarán acciones automáticas de firewall hasta contar con pruebas y autorización explícita.

## Principios

- Monitoreo de red y métricas TCP/IP como núcleo del sistema.
- Detección basada en señales correlacionadas, no en conteos HTTP aislados.
- Protección del tráfico legítimo de clientes, distribuidores y restream.
- Separación entre monitoreo, detección, decisión y mitigación.
- Registro auditable de eventos y acciones.
