# Guion de la grabación

**Fabric as Code: de la especificación al despliegue con SDD**
Fabric Christmas Presents 2026 · David Oliva y Jorge Fernández Sánchez

El vídeo de respaldo de la demo. Sigue el [guion de la demo](RUNBOOK.md), pero contra el tenant real y por tramos, para poder editar cada uno y acelerar las esperas. Al grabar el tramo F se hace también la «Preparación» del paso 7, y queda lista la rama `demo/rf-06-hecho` que se enseña en directo.

Los comandos son de PowerShell, en la terminal de VS Code.

## Antes de grabar (fuera de cámara)

1. Cerrar las demás ventanas de VS Code, sobre todo las de otros clientes o tenants, y activar el modo «no molestar».
2. Abrir una terminal nueva en este repositorio. Si la sesión del tenant de la demo está en una carpeta `AZURE_CONFIG_DIR` aparte, la terminal tiene que ser nueva para tomarla.
3. Activar el entorno virtual. `fab` solo está instalado ahí:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

4. Comprobar la cuenta. La salida muestra IDs del tenant, así que no debe salir en el vídeo:

   ```powershell
   az account show --query "{tenant:tenantDisplayName, user:user.name}"
   ```

   Tiene que ser el tenant de la demo.

5. Iniciar sesión en Fabric CLI con esa misma sesión:

   ```powershell
   fab auth login --azure-cli
   ```

6. Partir de `main` actualizado y sin cambios:

   ```powershell
   git switch main
   git pull
   git status
   ```

7. Calentar Spark con un smoke test. El primer arranque es lento:

   ```powershell
   python scripts/sdd/smoke_test.py --environment test
   ```

8. Preparar la pantalla: zoom en VS Code y en la terminal (Ctrl + =), y abiertos `spec.md`, `solution.yml`, el notebook y el workspace `ws-fabricsdd-test` en el navegador.
9. No abrir en cámara `terraform.tfvars`, `terraform.tfstate` ni la salida de `az account show`.

## Tramo A: especificación y puerta

Pasos 1 y 2 del guion.

1. Enseñar `specs/001-ventas-contoso/spec.md`, `solution.yml` y `tasks.md`.
2. Pasar la puerta:

   ```powershell
   python scripts/sdd/validate_spec.py
   ```

## Tramo B: infraestructura

Paso 3B del guion.

1. Enseñar `infra/terraform/main.tf`, en la línea de `yamldecode`.
2. Ejecutar el plan:

   ```powershell
   terraform -chdir=infra/terraform plan
   ```

   **Resultado:** `No changes`. No hace falta `apply`, porque no hay nada que aplicar. Esta toma sirve también para la versión de 15 minutos de la demo.

## Tramo C: despliegue real

Paso 4B del guion. Unos 36 s.

1. Enseñar `fabric-src/parameter.yml`.
2. Desplegar:

   ```powershell
   python scripts/sdd/deploy.py --environment test
   ```

## Tramo D: smoke test real

Paso 5B del guion. Unos 2 min 15 s: acelerar la espera al editar.

1. Lanzar el smoke test:

   ```powershell
   python scripts/sdd/smoke_test.py --environment test
   ```

2. Mientras se ejecuta el notebook, enseñar los `assert` del final.
3. Terminar en el navegador con las tres tablas del Lakehouse.

## Tramo E: añadir `prod`

Paso 6 del guion, sin tenant.

1. Hacer los puntos 1 a 4 del paso 6: la puerta falla, se añade `prod` a `parameter.yml` y vuelve a pasar.
2. Deshacer:

   ```powershell
   git restore specs fabric-src
   ```

## Tramo F: RF-06 con GSD

Paso 7 del guion, «Preparación». Más de 10 minutos: acelerar la espera al editar.

1. Crear la rama:

   ```powershell
   git switch -c demo/rf-06
   ```

2. Escribir la fila de RF-06 en `spec.md` (punto 2 de la preparación) y pasar la puerta. Tiene que fallar:

   ```powershell
   python scripts/sdd/validate_spec.py
   ```

3. Lanzar en Claude Code el `/gsd-quick` del punto 4 de la preparación. **Apuntar la hora de inicio y la de fin.**
4. Cuando aparezca, enseñar el `PLAN.md`.
5. Comprobar el resultado:

   ```powershell
   git diff main --stat
   python scripts/sdd/validate_spec.py
   python -m pytest -q
   ```

6. Desplegarlo y comprobarlo. Desde la terminal es más rápido que con GitHub Actions y no necesita aprobación:

   ```powershell
   python scripts/sdd/deploy.py --environment test
   python scripts/sdd/smoke_test.py --environment test
   ```

   **Resultado:** `gold_product_sales * true` y `Smoke test: OK`.

## Después de grabar

1. Guardar la rama para el directo en lugar de borrarla:

   ```powershell
   git switch main
   git branch -m demo/rf-06 demo/rf-06-hecho
   ```

2. Volver a dejar `test` con la versión de `main`:

   ```powershell
   python scripts/sdd/deploy.py --environment test
   ```

   La tabla `gold_product_sales` se queda en el Lakehouse, porque el despliegue no borra tablas.

3. Cerrar la sesión de Fabric CLI:

   ```powershell
   fab auth logout
   ```

4. Apuntar en la tabla «Tiempos» del [guion](RUNBOOK.md) lo que tardó `/gsd-quick`, y revisar el «Presupuesto» si los tiempos reales cambian el reparto.
