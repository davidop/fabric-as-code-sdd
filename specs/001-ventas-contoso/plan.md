# Plan técnico · Spec 001

## Reparto de responsabilidades

| Capa | Herramienta | Qué gestiona | Qué no gestiona |
|---|---|---|---|
| Intención | Spec + GSD | Requisitos, decisiones, plan y verificación | Artefactos desplegables |
| Infraestructura | Terraform (`microsoft/fabric`) | Workspaces, capacidad asignada y permisos | Lakehouse y notebook |
| Artefactos | `fabric-cicd` (Python) | Publicar `fabric-src/` y parametrizar por entorno | Workspaces |
| Operaciones | Fabric CLI (`fab`) | Subir datos, ejecutar el notebook y comprobar tablas | Definiciones |
| Control | Git + GitHub Actions | Revisión, validación y aprobación | Nada fuera de un PR |

Cada recurso tiene un solo dueño. Si Terraform y `fabric-cicd` gestionaran el mismo ítem, cada ejecución desharía la anterior.

## Decisiones

| Decisión | Motivo |
|---|---|
| `solution.yml` como única fuente de nombres y entornos | Evita repetir nombres en Terraform, Python y los workflows. |
| Resolver los workspaces por nombre | No hay GUIDs que copiar entre entornos. |
| El notebook referencia el Lakehouse por `logicalId` | `fabric-cicd` lo sustituye por el ID real del entorno de destino al publicar. |
| `fabric-cicd` como vía principal y Bulk Import como alternativa | Microsoft recomienda `fabric-cicd` para la mayoría de los procesos de release. |
| No borrar ítems huérfanos salvo con `--prune` | Un borrado tiene que ser explícito. |
| Estado local de Terraform en la demo | Basta para un portátil. Un equipo necesita un backend remoto con bloqueo. |

## Secuencia

1. La puerta de validación compara spec, contrato, tareas y artefactos.
2. Terraform crea los workspaces.
3. `fabric-cicd` publica el Lakehouse y el notebook.
4. Fabric CLI sube el CSV, ejecuta el notebook y comprueba las tablas.
