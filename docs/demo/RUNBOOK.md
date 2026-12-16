# Guion de la demo

**Fabric as Code: de la especificación al despliegue con SDD**
Fabric Christmas Presents 2026 · David Oliva y Jorge Fernández Sánchez

Los pasos 1, 2, 3A, 4A, 5A y 6 funcionan **sin tenant**. Los pasos 3B, 4B y 5B llaman a Fabric.

## Antes de la sesión

- [ ] `python -m pip install -r requirements.txt` en un entorno virtual.
- [ ] Si el repositorio se descargó como ZIP: `Get-ChildItem scripts -Recurse -Filter *.ps1 | Unblock-File`. Sin esto, Windows bloquea los scripts.
- [ ] `./scripts/demo/00-prereqs.ps1` sin avisos.
- [ ] `./scripts/demo/01-spec-to-deploy.ps1` termina bien.
- [ ] Capacidad de Fabric activa. Si es una trial, comprobar los días que le quedan.
- [ ] `az login` con la identidad de la demo y después `fab auth login --azure-cli`, que reutiliza esa sesión. Comprobar la cuenta con `az account show`.
- [ ] Pasos 3B, 4B y 5B ejecutados una vez. El primer arranque de Spark es lento.
- [ ] Pestañas abiertas: VS Code, el workspace `ws-fabricsdd-test` y el último run de `validate`.
- [ ] Árbol de Git limpio, para poder deshacer el paso 6.

## Tiempos

Medidos el 17 de diciembre de 2026 en una trial F4, una o dos veces cada uno. Sirven para planificar, no como garantía.

| Paso | Tiempo | Qué esperar |
|---|---|---|
| 2, 3A, 4A, 5A y 6 (sin tenant) | 1 s por comando | Respuesta inmediata |
| 3B. `terraform plan` | 11 s | |
| 3B. `terraform apply` | 15 s | Crear los dos workspaces. Si ya existen, el plan dice `No changes`. |
| 4B. `deploy.py` | 36 s | En un workspace vacío. Crear el Lakehouse se lleva 15 s. |
| 5B. `smoke_test.py` | 2 min 15 s | El notebook tarda 1 min 10 s, **sin nada nuevo en pantalla** |
| `deploy-test` en GitHub Actions | 2 min 15 s | Desde la aprobación, con los artefactos ya publicados antes |

Hacer 3B, 4B y 5B en directo son unos 3 min 20 s de espera. Lanzar `deploy-test` son unos 3 min, contando la aprobación.

---

## 1. De requisito a especificación

**Enseñar:** `specs/001-ventas-contoso/spec.md` y, al lado, `solution.yml`.

> "Contoso calcula los márgenes a mano y nadie sabe cómo se montó el workspace. No empezamos por el portal ni por un prompt: empezamos por escribir qué necesitamos y cómo sabremos que está bien."

- RF-03: el criterio de aceptación es una fórmula, no un deseo.
- `solution.yml`: la misma especificación, para las herramientas.
- `tasks.md`: cada tarea apunta a un requisito y a un archivo.

Si se enseña el agente, estos son los comandos de GSD:

```text
/gsd-spec-phase      aclara qué entrega la fase
/gsd-plan-phase      genera el plan y lo revisa
/gsd-execute-phase   implementa por tareas
/gsd-verify-work     comprueba el resultado contra la intención
```

## 2. La puerta

```bash
python scripts/sdd/validate_spec.py
```

**Resultado:** cuatro `[OK]` y "El repositorio cumple la especificación."

> "Esta es la diferencia entre documentar y especificar: un documento se queda viejo en silencio. Esto falla."

## 3. Infraestructura con Terraform

**Enseñar:** `infra/terraform/main.tf`, la línea con `yamldecode`.

**A. Sin tenant**

```bash
terraform -chdir=infra/terraform test
```

**Resultado:** `2 passed, 0 failed`.

**B. Con tenant**

```bash
terraform -chdir=infra/terraform plan -out demo.tfplan
terraform -chdir=infra/terraform apply demo.tfplan
```

> "Terraform no sabe qué entornos hay. Los lee de la especificación."

## 4. Artefactos con fabric-cicd

**Enseñar:** `fabric-src/parameter.yml` y los metadatos del notebook.

**A. Sin tenant**

```bash
python scripts/sdd/deploy.py --environment test --dry-run
```

**B. Con tenant**

```bash
python scripts/sdd/deploy.py --environment test
```

> "En las definiciones no hay ni un ID de workspace. El notebook apunta al Lakehouse por su identificador lógico y la librería lo cambia por el real en cada entorno."

## 5. Comprobación con Fabric CLI

**A. Sin tenant**

```bash
python scripts/sdd/smoke_test.py --environment test --dry-run
```

**B. Con tenant**

```bash
python scripts/sdd/smoke_test.py --environment test
```

> "Desplegar no es terminar. Terminar es que el notebook se ejecuta y las tablas existen."

Durante el minuto largo del notebook, enseñar su código: los `assert` del final son los criterios de aceptación de la especificación.

**Resultado:** `Smoke test: OK`. En las tablas, 4.070 € de ingresos y 2.086 € de margen, como en la presentación.

## 6. Un cambio guiado por la especificación

El momento clave. Negocio pide producción.

**1.** Añadir el entorno en `specs/001-ventas-contoso/solution.yml`:

```yaml
  prod:
    workspace: ws-fabricsdd-prod
```

**2.** Pasar la puerta:

```bash
python scripts/sdd/validate_spec.py
```

**Resultado:** falla. `parameter.yml` no cubre `prod`.

> "Nadie tuvo que acordarse. La especificación cambió y el repositorio nos dice qué falta."

**3.** Añadir `prod: "prod"` en `fabric-src/parameter.yml` y repetir. Ahora pasa.

**4.** Ver el efecto en la infraestructura y en el despliegue:

```bash
terraform -chdir=infra/terraform test -verbose
python scripts/sdd/deploy.py --environment prod --dry-run
```

**Resultado:** `Plan: 3 to add`, sin haber tocado Terraform ni Python.

**5.** Deshacer:

```bash
git restore specs fabric-src
```

---

## Plan B

| Si falla | Entonces |
|---|---|
| Red o tenant | Seguir con los pasos A y el 6. La historia se sostiene sin Fabric. |
| `terraform apply` | Enseñar el plan y el workspace creado antes de la sesión. |
| `deploy.py` | Enseñar el ensayo y el último run de `deploy-test` con publicación real. |
| El notebook pasa de 2 min | Enseñar la ejecución anterior en el workspace. |

## Problemas habituales

| Síntoma | Causa y solución |
|---|---|
| "No está firmado digitalmente" al ejecutar un `.ps1` | El archivo viene de un ZIP. Ejecutar `Unblock-File`. |
| La capacidad no está activa | Reanudarla en Azure y repetir el plan. |
| El workspace no tiene capacidad asignada | `fabric-cicd` se niega a publicar. Aplicar antes Terraform. |
| No se encuentra el workspace | La identidad no tiene rol en él. Revisar `deployer_object_id`. |
| El smoke test falla en `job run` | Abrir la ejecución del notebook: casi siempre es un criterio de aceptación que no se cumple. |
