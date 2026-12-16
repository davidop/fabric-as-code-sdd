# Arquitectura

```mermaid
flowchart TD
    Req[Requisitos de negocio] --> Spec["specs/001-ventas-contoso<br/>spec.md · plan.md · tasks.md"]
    Spec --> Contract["solution.yml<br/>contrato ejecutable"]
    Spec --> Agent["Agente de IA guiado por GSD"]
    Agent --> Repo["infra/terraform + fabric-src"]

    Repo --> PR[Pull request]
    Contract --> Gate["validate_spec.py"]
    PR --> Gate
    Gate --> Main[main]

    Main --> TF["Terraform<br/>workspaces y permisos"]
    Main --> CICD["fabric-cicd<br/>Lakehouse y notebook"]
    Contract --> TF
    Contract --> CICD
    Contract --> CLI["Fabric CLI<br/>smoke test"]
    TF --> WS[Workspace de Fabric]
    CICD --> WS
    CLI --> WS
```

## Responsabilidades

Cada recurso tiene un solo dueño.

| Componente | Responsabilidad |
|---|---|
| `spec.md` | Qué se construye, por qué y cómo se sabe que está bien. |
| `solution.yml` | Entornos, ítems, datos de ejemplo y comprobaciones. Única fuente de nombres. |
| GSD y el agente de IA | Convertir la especificación en plan, tareas y cambios revisables. |
| `validate_spec.py` | Rechazar lo que no encaje con la especificación. |
| Terraform | Crear los workspaces, asignarles capacidad y conceder permisos. |
| `fabric-cicd` | Publicar las definiciones en orden y adaptar los valores de cada entorno. |
| Fabric CLI | Cargar datos, ejecutar el notebook y comprobar las tablas. |
| GitHub Actions | Validar cada PR, publicar y comprobar `test`, y dejar registro. De Terraform solo ejecuta validaciones y tests con un proveedor simulado: `terraform apply` se lanza antes, fuera de los workflows. |

## Cómo cambia un ítem de entorno

Las definiciones de `fabric-src/` no guardan IDs de ningún entorno.

| Valor en Git | Valor publicado | Quién lo cambia |
|---|---|---|
| `logicalId` del Lakehouse en los metadatos del notebook | ID del Lakehouse de destino | `fabric-cicd`, automáticamente |
| `00000000-0000-0000-0000-000000000000` | ID del workspace de destino | `fabric-cicd`, automáticamente |
| `ENVIRONMENT = "dev"` | `ENVIRONMENT = "test"` | Regla de `fabric-src/parameter.yml` |

## Promoción

```text
rama → PR → validate → main → deploy-test → smoke test
```

Para añadir producción hay que declarar el entorno en `solution.yml`, cubrirlo en `parameter.yml` y crear un environment `prod` en GitHub con aprobación obligatoria.

## Alternativa: Bulk Import

`scripts/fabric/deploy-bulk-import.ps1` publica la carpeta con una sola llamada a la API de Bulk Import. Sirve para explicar qué hay debajo, pero no aplica `parameter.yml` ni reasigna los IDs de cada entorno. La vía principal es `fabric-cicd`.
