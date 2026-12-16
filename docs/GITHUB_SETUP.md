# Configurar GitHub

## Publicar el repositorio

```powershell
./scripts/demo/02-publish-to-github.ps1 -RepoFullName <owner>/fabric-as-code-sdd
```

## Identidad de despliegue

1. Registra una aplicación en Entra ID, sin secreto de cliente.
2. Añádele una credencial federada (**Certificates & secrets → Federated credentials**) para el environment `test` de tu repositorio. El `subject` tiene que coincidir exactamente con el que envía GitHub. Para ver su prefijo, ejecuta `gh api repos/<owner>/<repo>/actions/oidc/customization/sub` y añade `:environment:test`.
3. Pide al administrador de Fabric que permita a las service principals usar las API de Fabric.
4. Indica el Object ID de la service principal en `deployer_object_id` (`infra/terraform/terraform.tfvars`) y aplica Terraform. Tendrá el rol Contributor en cada workspace.

## Environment `test`

Crea un environment llamado `test` en **Settings → Environments** y añade:

- Revisores obligatorios, para que una persona apruebe cada despliegue.
- Estos dos identificadores, como secretos para que no aparezcan en los logs:
  - `FABRIC_TENANT_ID`
  - `FABRIC_CLIENT_ID`

Los workspaces se resuelven por nombre desde `solution.yml`, así que no hace falta guardar sus IDs.

GitHub Actions inicia sesión con OIDC: no hay ningún secreto de cliente que rotar ni que filtrar.

## Workflows

| Workflow | Cuándo | Qué hace |
|---|---|---|
| `validate` | En cada PR y en `main` | Especificación, tests, ensayo del despliegue y `terraform test` |
| `deploy-test` | Manual | Publica en `test` con `fabric-cicd` y comprueba con Fabric CLI. Por defecto solo ensaya. |
| `pages` | Al cambiar `slides/` en `main`, o manual | Publica la presentación en HTML en GitHub Pages. Requiere **Settings → Pages → Source: GitHub Actions**. |

Protege `main` para que exija un PR y los dos jobs de `validate`.
