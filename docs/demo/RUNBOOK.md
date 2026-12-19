# Guion de la demo

**Fabric as Code: de la especificación al despliegue con SDD**
Fabric Christmas Presents 2026 · David Oliva y Jorge Fernández Sánchez

Los pasos 1, 2, 3A, 4A, 5A, 6 y 7 funcionan **sin tenant**. Los pasos 3B, 4B y 5B llaman a Fabric, y también el paso opcional con tenant de la preparación del 7.

## Antes de la sesión

- [ ] `python -m pip install -r requirements.txt` en un entorno virtual.
- [ ] Si el repositorio se descargó como ZIP: `Get-ChildItem scripts -Recurse -Filter *.ps1 | Unblock-File`. Sin esto, Windows bloquea los scripts.
- [ ] `./scripts/demo/00-prereqs.ps1` sin avisos.
- [ ] `./scripts/demo/01-spec-to-deploy.ps1` termina bien.
- [ ] Capacidad de Fabric activa. Si es una trial, comprobar los días que le quedan.
- [ ] `az login` con la identidad de la demo y después `fab auth login --azure-cli`, que reutiliza esa sesión. Comprobar la cuenta con `az account show`.
- [ ] Pasos 3B, 4B y 5B ejecutados una vez. El primer arranque de Spark es lento.
- [ ] Pestañas abiertas: VS Code, el workspace `ws-fabricsdd-test` y el último run de `validate`.
- [ ] Árbol de Git limpio, para poder deshacer los pasos 6 y 7.
- [ ] Para el paso 7: hacer una vez la «Preparación» de la sección 7 y dejar el resultado en la rama local `demo/rf-06-hecho`. En directo se enseña esa rama.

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
| 7. `/gsd-quick` | Más de 10 min | Sin medir con precisión: el 18 de diciembre solo el planner tardó unos 8 min |

Hacer 3B, 4B y 5B en directo son unos 3 min 20 s de espera. Lanzar `deploy-test` son unos 3 min, contando la aprobación.

## Presupuesto: 15 o 20 minutos

Las esperas son las medidas arriba. Los tiempos con explicación son una estimación, sin cronometrar.

| Paso | Con explicación |
|---|---|
| 1. Especificación | 2 min |
| 2. La puerta | 1 min |
| 3B. `terraform plan` | 1,5 min |
| 4B. `deploy.py` | 1,5 min |
| 5B. Smoke test | 3 min, enseñando los `assert` mientras se ejecuta el notebook |
| 6. Añadir `prod` | 3 min |
| 7. RF-06, con la rama preparada | 2–3 min |

- **20 minutos:** todos los pasos, con el 7 desde la rama preparada. Unos 16–17 minutos con las transiciones.
- **15 minutos:** hacer solo uno de los dos cambios, mejor el 7, que enseña al agente. El 6 queda de respaldo. Si aún vais justos, no hacer el 3B en directo: decir que el plan no detecta cambios y enseñar la captura de la grabación.

`/gsd-quick` en directo no cabe en ninguno de los dos: solo el agente tarda más de 10 minutos.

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

## 7. Un requisito nuevo, implementado por el agente

Negocio pide un dato nuevo. Esta vez el cambio necesita código, y lo escribe el agente con GSD a partir de la especificación.

`/gsd-quick` tarda más de 10 minutos, así que en directo se enseña el resultado de un ensayo previo, la rama `demo/rf-06-hecho`. Lanzarlo en vivo solo si sobra tiempo.

### En directo (2–3 min)

**1.** Cambiar a la rama preparada:

```bash
git switch demo/rf-06-hecho
```

**2.** Enseñar la fila de RF-06 en `specs/001-ventas-contoso/spec.md`.

> "Empezamos por aquí, por una fila en la especificación. Con solo esta fila, la puerta fallaba: `RF-06: requisito sin tarea que lo cubra`."

**3.** Enseñar el prompt que recibió el agente (paso 4 de la preparación) y el plan que generó en `.planning/quick/<id>-…/<id>-PLAN.md`: cada tarea cita RF-06 y el archivo que toca.

**4.** Ver qué cambió:

```bash
git log --oneline main..HEAD
git diff main --stat
```

**5.** Comprobarlo:

```bash
python scripts/sdd/validate_spec.py
python scripts/sdd/smoke_test.py --environment test --dry-run
```

**Resultado:** la puerta pasa y el smoke test buscaría `gold_product_sales`.

> "El agente no decide cuándo ha terminado. Lo decide la especificación."

**6.** Volver a `main`:

```bash
git switch main
```

### Preparación (antes de la sesión, o durante la grabación)

**1.** Crear una rama:

```bash
git switch -c demo/rf-06
```

**2.** Escribir el requisito al final de la tabla de requisitos funcionales de `specs/001-ventas-contoso/spec.md`:

```markdown
| RF-06 | La capa gold resume las ventas por producto. | `gold_product_sales` tiene una fila por producto. Los ingresos suman lo mismo que en `silver_sales`. |
```

**3.** Pasar la puerta:

```bash
python scripts/sdd/validate_spec.py
```

**Resultado:** falla. `RF-06: requisito sin tarea que lo cubra`.

> "La especificación ya dice qué queremos. Se lo pedimos al agente, y la puerta decidirá si lo ha hecho."

**4.** Pedírselo al agente, en Claude Code:

```text
/gsd-quick RF-06 de specs/001-ventas-contoso/spec.md en el notebook existente. Actualiza tasks.md y solution.yml, incluida la tabla en verify. No cambies los demás requisitos ni despliegues nada. Termina cuando pasen validate_spec.py y los tests.
```

Cuando aparezca, enseñar el plan en `.planning/quick/<id>-…/<id>-PLAN.md`: cada tarea cita RF-06 y el archivo que toca.

**5.** Ver qué ha cambiado:

```bash
git log --oneline main..HEAD
git diff main --stat
```

**6.** Comprobarlo:

```bash
python scripts/sdd/validate_spec.py
python -m pytest -q
python scripts/sdd/deploy.py --environment test --dry-run
python scripts/sdd/smoke_test.py --environment test --dry-run
```

**Resultado:** la puerta y los tests pasan. El notebook aparece con RF-06 entre sus requisitos, y el smoke test buscaría `gold_product_sales`.

> "El agente no decide cuándo ha terminado. Lo decide la especificación."

**7. Con tenant (opcional):** unos 3 minutos, contando la aprobación.

```bash
git push -u origin demo/rf-06
gh workflow run deploy-test.yml --ref demo/rf-06 -f dry_run=false
gh run watch
```

Aprobar el despliegue en GitHub ("Review deployments"). **Resultado:** `gold_product_sales * true` y `Smoke test: OK`.

**8.** Guardar el resultado como la rama que se enseña en directo:

```bash
git switch main
git branch -m demo/rf-06 demo/rf-06-hecho
```

Si se desplegó en el paso 7 de esta preparación, borrar también la rama remota y volver a desplegar `main`:

```bash
git push origin --delete demo/rf-06
gh workflow run deploy-test.yml --ref main -f dry_run=false
```

La tabla `gold_product_sales` se queda en el Lakehouse, porque el despliegue no borra tablas.

---

## Plan B

| Si falla | Entonces |
|---|---|
| Red o tenant | Seguir con los pasos A y el 6. La historia se sostiene sin Fabric. |
| `terraform apply` | Enseñar el plan y el workspace creado antes de la sesión. |
| `deploy.py` | Enseñar el ensayo y el último run de `deploy-test` con publicación real. |
| El notebook pasa de 2 min | Enseñar la ejecución anterior en el workspace. |
| No está la rama `demo/rf-06-hecho` | Hacer el paso 6, que cuenta la misma historia sin agente. |

## Problemas habituales

| Síntoma | Causa y solución |
|---|---|
| "No está firmado digitalmente" al ejecutar un `.ps1` | El archivo viene de un ZIP. Ejecutar `Unblock-File`. |
| La capacidad no está activa | Reanudarla en Azure y repetir el plan. |
| El workspace no tiene capacidad asignada | `fabric-cicd` se niega a publicar. Aplicar antes Terraform. |
| No se encuentra el workspace | La identidad no tiene rol en él. Revisar `deployer_object_id`. |
| El smoke test falla en `job run` | Abrir la ejecución del notebook: casi siempre es un criterio de aceptación que no se cumple. |
| `/gsd-quick` se para con `exit 42` | El ejecutor arrancó en un worktree que sale de `origin/main`, sin el plan. Comprobar que `.planning/config.json` tiene `"use_worktrees": false`. |
