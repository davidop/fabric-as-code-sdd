# Contexto para el agente

## Requisito de negocio

Contoso Retail quiere una solución de ventas en Fabric que pueda repetir en varios entornos. Los requisitos y sus criterios de aceptación están en [`specs/001-ventas-contoso/spec.md`](../../specs/001-ventas-contoso/spec.md). Este archivo no los repite.

## Orden de lectura

1. `specs/001-ventas-contoso/spec.md`: qué y por qué.
2. `specs/001-ventas-contoso/solution.yml`: nombres, entornos y comprobaciones.
3. `specs/001-ventas-contoso/plan.md`: cómo y con qué herramienta.
4. `specs/001-ventas-contoso/tasks.md`: qué falta.

## Reglas

- La especificación cambia antes que el código.
- Un requisito nuevo necesita un ID, un criterio de aceptación y una tarea.
- Los nombres y entornos se leen de `solution.yml`. No se repiten en scripts ni en workflows.
- Sin secretos ni IDs de entorno en el repositorio.
- Si el esquema de un ítem no está claro, se exporta uno real de Fabric. No se inventa.
- El trabajo termina cuando pasan `validate_spec.py` y los tests.

## Fuera de alcance

- Cubrir todos los tipos de ítem de Fabric.
- Sustituir las funciones nativas de ALM de Fabric.
- Presentar GSD como un estándar de Fabric.

## Mensaje para la audiencia

SDD no elimina el código: decide en qué orden se escribe y contra qué se comprueba. GSD es la herramienta que usamos para guiar al agente; el método funciona igual con otra.
