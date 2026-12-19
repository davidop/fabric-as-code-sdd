<p align="center"><img src="assets/banners/social-preview.png" alt="Fabric as Code: de la especificación al despliegue con SDD. Menos ClickOps, más especificaciones, código y automatización. Terraform, fabric-cicd, Fabric CLI y GitHub Actions. Fabric Christmas Presents 2026, David Oliva y Jorge Fernández Sánchez" width="100%"/></p>
<p align="center">
<a href="https://github.com/davidop/fabric-as-code-sdd/actions/workflows/validate.yml"><img alt="Estado del workflow validate" src="https://github.com/davidop/fabric-as-code-sdd/actions/workflows/validate.yml/badge.svg"/></a>
<a href="https://github.com/davidop/fabric-as-code-sdd/actions/workflows/pages.yml"><img alt="Estado del workflow pages" src="https://github.com/davidop/fabric-as-code-sdd/actions/workflows/pages.yml/badge.svg"/></a>
<a href="LICENSE"><img alt="Licencia MIT" src="https://img.shields.io/badge/licencia-MIT-0e5a3e?style=flat-square"/></a>
<img alt="Terraform 1.8 o posterior" src="https://img.shields.io/badge/Terraform-1.8%2B-844fba?style=flat-square"/>
<img alt="Python 3.11 o 3.12" src="https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776ab?style=flat-square"/>
<img alt="La demo se puede ensayar sin tenant" src="https://img.shields.io/badge/demo-ENSAYO%20SIN%20TENANT-d91c24?style=flat-square"/>
</p>

# Fabric as Code · De la especificación al despliegue con SDD

Esta es la demo de *Fabric as Code: de la especificación al despliegue con SDD*, la sesión de **David Oliva** y **Jorge Fernández Sánchez** en **Fabric Christmas Presents 2026** (Fabric User Group España). Recorre el ciclo completo de una solución de **Microsoft Fabric** con **Spec-Driven Development (SDD)**: empieza en los requisitos y termina en un despliegue automatizado y comprobado.

Montar un workspace con clics es rápido. Lo difícil viene después: saber qué cambió, quién lo aprobó y cómo repetirlo en otro entorno. Escribirlo en un documento tampoco basta, porque el documento se queda viejo sin avisar. **Aquí la especificación se ejecuta: si el repositorio no la cumple, la validación falla.**

Las personas y los agentes de IA leen [`spec.md`](specs/001-ventas-contoso/spec.md). Terraform, `fabric-cicd` y Fabric CLI leen [`solution.yml`](specs/001-ventas-contoso/solution.yml), y de ahí toman los nombres y los entornos. Si cambia la especificación, cambia el despliegue.

<br/>

<div align="center">

[**VISIÓN GENERAL**](#visión-general) \| [**INICIO RÁPIDO**](#inicio-rápido) \| [**ESCENARIO**](#escenario-de-la-sesión) \| [**DOCUMENTACIÓN**](#documentación)

<a href="https://davidop.github.io/fabric-as-code-sdd/"><strong>▶ ABRIR PRESENTACIÓN INTERACTIVA</strong></a>

<a href="assets/presentation/Fabric_as_Code_SDD_Fabric_Christmas_Presents_2026.pptx">Descargar en PowerPoint</a>

</div>
<br/>

> [!IMPORTANT]
> **Ejemplo de la comunidad, no un repositorio oficial de Microsoft.** Nada llama a Fabric por defecto: el workflow de despliegue solo ensaya si no se le indica lo contrario. El ciclo está probado en local, con simulaciones y con una publicación y un smoke test en el tenant de la demo; falta confirmar `terraform apply` (ver [Qué está comprobado](#qué-está-comprobado)).

> [!NOTE]
> **El agente propone y las personas deciden.** El agente de IA implementa a partir de la especificación, pero sus cambios entran por pull request, como los de cualquiera. Todos los datos de ventas son **sintéticos**.

<br/>

## Visión general

### Arquitectura de la solución

<img alt="Un agente de IA guiado por GSD propone cambios al repositorio de GitHub, que contiene fabric-src, solution.yml e infra/terraform. Terraform se ejecuta antes y crea los workspaces ws-fabricsdd-dev y ws-fabricsdd-test. En GitHub Actions, validate_spec.py valida las definiciones, fabric-cicd las publica en ws-fabricsdd-test y Fabric CLI ejecuta el notebook y comprueba el resultado. El notebook escribe las tablas silver_sales, gold_sales_metrics y gold_region_sales en el Lakehouse. Terraform, validate_spec.py, fabric-cicd y Fabric CLI leen los nombres y entornos de solution.yml" src="docs/architecture/stack-diagram.png" width="100%"/>

Cada recurso tiene un solo dueño. `terraform apply` se lanza antes y fuera de los workflows: GitHub Actions solo valida y prueba la infraestructura. El detalle está en [Arquitectura](docs/architecture/ARCHITECTURE.md).

### El ciclo SDD

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1a1f27", "primaryBorderColor": "#8b929b", "lineColor": "#555b63", "textColor": "#1a1f27", "edgeLabelBackground": "#f9fafe"}}}%%
flowchart LR
    subgraph ciclo[" "]
        direction LR
        A[Requisitos] --> B["Especificación<br/>spec.md + solution.yml"]
        B --> C["Agente de IA<br/>implementa"]
        C --> D["Pull request"]
        D --> V{"Puerta<br/>validate_spec.py"}
        V -->|no cumple| C
        V -->|cumple| E["Terraform<br/>workspaces"]
        E --> F["fabric-cicd<br/>artefactos"]
        F --> G["Fabric CLI<br/>comprobación"]
        G -. lo aprendido .-> B
    end
    classDef puerta fill:#e6f1fe,stroke:#0073ec,color:#1a1f27
    classDef fabric fill:#eaf7f2,stroke:#1a8a72,color:#1a1f27
    class V puerta
    class E,F,G fabric
    style ciclo fill:#f9fafe,stroke:#d0d5db
```

### Tecnología de un vistazo

<table><tr>
<td align="center"><img src="assets/brand/fabric.svg" alt="Microsoft Fabric" height="42"/><br/>Microsoft Fabric</td>
<td align="center"><img src="assets/brand/terraform.svg" alt="Terraform" height="42"/><br/>Terraform</td>
<td align="center"><img src="assets/brand/python.svg" alt="Python" height="42"/><br/>fabric-cicd · Fabric CLI</td>
<td align="center"><img src="assets/brand/github-actions.svg" alt="GitHub Actions" height="42"/><br/>GitHub Actions</td>
</tr></table>

| Herramienta | Responsabilidad | Dónde |
|---|---|---|
| Terraform | Workspaces, capacidad y permisos | [`infra/terraform/`](infra/terraform/) |
| `fabric-cicd` | Publicar los artefactos y parametrizar por entorno | [`scripts/sdd/deploy.py`](scripts/sdd/deploy.py) |
| Fabric CLI | Cargar datos, ejecutar el notebook y comprobar las tablas | [`scripts/sdd/smoke_test.py`](scripts/sdd/smoke_test.py) |
| GitHub Actions | Validar cada PR y desplegar en `test` | [`.github/workflows/`](.github/workflows/) |
| GSD | Guiar al agente de IA: especificar, planificar, ejecutar y verificar | [`docs/gsd/`](docs/gsd/) |

### Características principales

<details open>
  <summary>Qué enseña esta demo</summary>

  - **Una especificación que falla** <br/> `validate_spec.py` compara el repositorio con la especificación: ítems, entornos, requisitos y tareas. Lo que no encaja no pasa.

  - **Un solo contrato para todas las herramientas** <br/> Los nombres de entornos e ítems se declaran en `solution.yml`. Terraform lo lee con `yamldecode`; los scripts de Python, con el mismo cargador.

  - **Definiciones sin IDs de entorno** <br/> El notebook apunta al Lakehouse por su identificador lógico. `fabric-cicd` lo cambia por el real al publicar, y [`parameter.yml`](fabric-src/parameter.yml) adapta el resto.

  - **Todo se puede ensayar** <br/> El despliegue y el smoke test admiten `--dry-run`, y Terraform se prueba con un proveedor simulado. No hace falta un tenant para seguir la sesión.

  - **Desplegar no es terminar** <br/> El smoke test sube los datos, ejecuta el notebook y comprueba que existen las tablas. Hasta entonces, el despliegue no se da por bueno.

</details>

<br/>

## Inicio rápido

### Abre un entorno preparado

El [dev container](.devcontainer/devcontainer.json) instala Python 3.11, Terraform, PowerShell 7, Azure CLI y las dependencias del proyecto, incluida Fabric CLI.

| [![Abrir en GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/davidop/fabric-as-code-sdd?quickstart=1) | [![Abrir en Dev Containers](https://img.shields.io/static/v1?style=for-the-badge&label=Dev%20Containers&message=Abrir&color=blue&logo=visualstudiocode)](https://vscode.dev/redirect?url=vscode://ms-vscode-remote.remote-containers/cloneInVolume?url=https://github.com/davidop/fabric-as-code-sdd) |
|---|---|
| En la nube, sin instalar nada. | En tu equipo, con Docker y la extensión Dev Containers de VS Code. |

### Pruébalo en local, sin tenant

**Requisitos:** Git, Python 3.11 o 3.12 y Terraform 1.8 o posterior.

```bash
git clone https://github.com/davidop/fabric-as-code-sdd.git
cd fabric-as-code-sdd
python -m pip install -r requirements.txt

# La puerta: ¿el repositorio cumple la especificación?
python scripts/sdd/validate_spec.py

# Qué se publicaría y cómo se comprobaría
python scripts/sdd/deploy.py --environment test --dry-run
python scripts/sdd/smoke_test.py --environment test --dry-run

# Un workspace por entorno, con un proveedor simulado
terraform -chdir=infra/terraform init -backend=false
terraform -chdir=infra/terraform test
```

Con PowerShell 7, `./scripts/demo/01-spec-to-deploy.ps1` ejecuta todos los pasos seguidos.

> [!TIP]
> Si descargaste el repositorio como ZIP y Windows bloquea los scripts, ejecuta antes `Get-ChildItem scripts -Recurse -Filter *.ps1 | Unblock-File`.

### Despliégalo en Fabric

<details>
  <summary>Requisitos y pasos para un tenant real</summary>

**Requisitos**

- Una capacidad de Fabric activa y permiso para asignarle workspaces.
- Azure CLI con la sesión iniciada (`az login`), o una service principal.
- Para usar una service principal: el ajuste de tenant que permite a las service principals usar las API de Fabric.

**1. Infraestructura**

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars   # indica tu capacidad
terraform init
terraform plan -out demo.tfplan
terraform apply demo.tfplan
cd ../..
```

**2. Artefactos**

```bash
python scripts/sdd/deploy.py --environment test
```

**3. Comprobación**

```bash
fab auth login
python scripts/sdd/smoke_test.py --environment test
```

Para automatizarlo con GitHub Actions, sigue [Configurar GitHub](docs/GITHUB_SETUP.md).

</details>

> [!WARNING]
> El ensayo local no cuesta nada, pero una capacidad de Fabric de pago por uso factura mientras está activa. Consulta los [precios de Microsoft Fabric](https://azure.microsoft.com/pricing/details/microsoft-fabric/) y pausa la capacidad cuando termines.

<br/>

## Escenario de la sesión

**Contoso Retail** recibe las ventas en un CSV y calcula los márgenes a mano. Su workspace se montó con clics, y eso trae los problemas de siempre:

- Nadie puede decir qué cambió ni quién lo aprobó
- No hay forma de repetirlo en otro entorno
- "Está desplegado" y "funciona" se confunden

### De requisito a comprobación

| Requisito | Qué pide | Cómo se demuestra |
|---|---|---|
| **RF-01** | Un Lakehouse con los datos en bruto y las tablas curadas | `fabric-cicd` lo publica a partir de su definición |
| **RF-02** | Ingerir el CSV de ventas | `silver_sales` tiene tantas filas como el CSV |
| **RF-03** | Calcular ingresos, coste y margen | El criterio es una fórmula; un producto sin coste detiene la ejecución |
| **RF-04** | Agregar por región, producto y fecha | El margen medio se pondera por ingresos, no es una media de porcentajes |

La lista completa, con los requisitos no funcionales, está en la [especificación](specs/001-ventas-contoso/spec.md).

### El momento clave: negocio pide producción

| Paso | Qué se hace | Qué pasa |
|---|---|---|
| **1** | Añadir `prod` en `solution.yml` | Cambia la especificación, nada más |
| **2** | Pasar la puerta | **Falla:** `parameter.yml` no cubre `prod` |
| **3** | Añadir `prod` en `parameter.yml` y repetir | Pasa |
| **4** | Volver a ejecutar `terraform test -verbose` | `Plan: 3 to add`, sin tocar Terraform ni Python |

El [guion de la demo](docs/demo/RUNBOOK.md) lo cuenta [paso a paso](docs/demo/RUNBOOK.md#6-un-cambio-guiado-por-la-especificación), con las frases y un plan B.

### Qué te puedes llevar a tu equipo

<details>
  <summary>Cuatro ideas que no dependen de esta demo</summary>

  - **Escribe criterios que se puedan comprobar** <br/> "Calcular bien el margen" no se puede verificar. Una fórmula, sí.

  - **Declara los nombres una sola vez** <br/> Si un workspace aparece en tres archivos, tarde o temprano dirán cosas distintas.

  - **Pon la puerta antes del despliegue** <br/> Es más barato fallar en el pull request que en `test`.

  - **Comprueba el resultado, no el comando** <br/> Que una herramienta termine sin errores no significa que las tablas existan.

</details>

<br/>

## Documentación

### Seguridad

- La puerta rechaza cualquier GUID de `fabric-src/` que no sea un `logicalId` del repositorio, para que no se cuelen IDs de un entorno.
- El workflow de despliegue usa el environment `test` de GitHub, donde puedes exigir la aprobación de una persona.
- GitHub Actions inicia sesión con credenciales federadas (OIDC), válidas solo para ese environment. No hay ningún secreto de cliente guardado.
- El estado de Terraform es local y no se versiona. Un equipo necesita un backend remoto con bloqueo.

### Guía de documentos

| Documento | Para qué sirve |
|---|---|
| [Especificación](specs/001-ventas-contoso/spec.md), [plan](specs/001-ventas-contoso/plan.md) y [tareas](specs/001-ventas-contoso/tasks.md) | Qué se construye, cómo y qué falta por verificar |
| [Contrato ejecutable](specs/001-ventas-contoso/solution.yml) | Entornos, ítems, datos de ejemplo y comprobaciones |
| [Arquitectura](docs/architecture/ARCHITECTURE.md) | Responsabilidades y cómo cambia un ítem de un entorno a otro |
| [Presentación en HTML](slides/README.md) | Teclas, notas del orador, exportación a PDF y cómo editarla |
| [Guion de la demo](docs/demo/RUNBOOK.md) | Pasos, frases, plan B y problemas habituales |
| [Configurar GitHub](docs/GITHUB_SETUP.md) | Identidad de despliegue, environment, secretos y workflows |
| [GSD](docs/gsd/) | Contexto, plan y estado que guían al agente de IA |
| [Referencias](docs/REFERENCES.md) | Documentación oficial y versiones usadas |

### Mapa del repositorio

```text
specs/001-ventas-contoso/   Especificación, plan, tareas y contrato ejecutable
infra/terraform/            Workspaces y permisos, con tests sobre un proveedor simulado
fabric-src/                 Definiciones de ítems y parameter.yml
scripts/sdd/                Validación, despliegue y smoke test
scripts/demo/               Ensayo completo para el evento
scripts/fabric/             Alternativa: exportación y Bulk Import por API REST
tests/                      Tests de la puerta y de la estructura
data/raw/                   Ventas sintéticas
docs/                       Guion, arquitectura, GSD y referencias
slides/                     Presentación en HTML, publicada en GitHub Pages
assets/                     Presentación, plantilla, banner y logos
.github/workflows/          Validación de cada PR, despliegue manual en test y publicación de Pages
```

### Recursos relacionados

| Recurso | Descripción |
|---|---|
| [CI/CD en Microsoft Fabric](https://learn.microsoft.com/fabric/cicd/cicd-overview) | Punto de partida de la documentación oficial |
| [Automatización de extremo a extremo](https://learn.microsoft.com/fabric/cicd/tutorial-end-to-end-automation) | Tutorial oficial con Terraform y `fabric-cicd` |
| [`fabric-cicd`](https://microsoft.github.io/fabric-cicd/latest/) | Librería de Python para publicar ítems de Fabric |
| [Proveedor `microsoft/fabric`](https://registry.terraform.io/providers/microsoft/fabric/latest/docs) | Proveedor de Terraform para Fabric |
| [Fabric CLI](https://learn.microsoft.com/rest/api/fabric/articles/fabric-command-line-interface) | Línea de comandos de Fabric |
| [GSD Core](https://github.com/open-gsd/gsd-core) | Flujo de trabajo para agentes de IA guiado por especificaciones |

<br/>

## Qué está comprobado

Última comprobación: 19 de diciembre de 2026.

| Modo | Qué se ejecuta | Estado | Qué demuestra |
|---|---|---|---|
| **ENSAYO** | La puerta, los tests y `--dry-run`, en tu equipo | ✅ Hecho | El repositorio cumple la especificación y se sabe qué se publicaría |
| **SIMULADO** | Terraform con proveedor simulado, `fabric-cicd` contra una API simulada y el notebook en Spark 3.5 local | ✅ Hecho | La lógica funciona; **no** es evidencia de un despliegue en Fabric |
| **REAL** | `terraform apply`, publicación y smoke test en un tenant | 🟡 Parcial | La publicación (V02) y el smoke test (V03) pasaron en el [tenant de la demo](https://github.com/davidop/fabric-as-code-sdd/actions/runs/50472637468): el notebook se ejecutó y escribió las tres tablas. Falta confirmar `terraform apply` (V01). [Tareas V01 a V03](specs/001-ventas-contoso/tasks.md#verificación-contra-un-tenant-real) |

**Límites de la demo:** cubre un Lakehouse y un notebook; el modelo semántico y el informe son el siguiente incremento. El soporte de CI/CD varía según el tipo de ítem de Fabric, así que consulta la documentación antes de ampliar el alcance.

<br/>

## Comentarios y mejoras

¿Tienes una duda, has encontrado un error o quieres proponer algo? [Abre una issue](https://github.com/davidop/fabric-as-code-sdd/issues). Si el cambio afecta al comportamiento, empieza por la especificación.

<br/>

## Avisos

Este proyecto es un ejemplo de comunidad de **David Oliva y Jorge Fernández Sánchez**. No es un producto ni un ejemplo oficial de Microsoft, y no está pensado para producción. Contoso Retail es ficticia, y los costes por producto son estimaciones fijas.

**Licencia:** [MIT](LICENSE) para el código y el [banner](assets/banners/social-preview.svg). La plantilla y la creatividad del evento, las fotos de los ponentes y los logotipos y marcas de terceros pertenecen a sus titulares y no están cubiertos por esa licencia.

<p align="center"><strong>Menos ClickOps, más especificaciones, código y automatización. 🎁</strong></p>
