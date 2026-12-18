# Spec 001 · Analítica de ventas de Contoso Retail

**Estado:** aprobada para demo · **Contrato ejecutable:** [`solution.yml`](solution.yml)

## Problema

Contoso Retail recibe las ventas en un CSV y calcula los márgenes a mano. El workspace de Fabric se montó con clics: nadie puede decir qué cambió, quién lo aprobó ni cómo repetirlo en otro entorno.

## Resultado esperado

Una solución de ventas en Microsoft Fabric que se pueda crear, revisar, desplegar y comprobar desde este repositorio, en `dev` y en `test`, sin abrir el portal.

## Requisitos funcionales

| ID | Requisito | Criterio de aceptación |
|---|---|---|
| RF-01 | Un Lakehouse guarda los datos en bruto y las tablas curadas. | El Lakehouse existe en el workspace de destino y usa el esquema `dbo`. |
| RF-02 | El notebook ingiere el CSV de ventas. | `silver_sales` tiene tantas filas como el CSV de origen. |
| RF-03 | La capa silver calcula ingresos, coste, margen y porcentaje de margen. | `Revenue = Quantity × UnitPrice`, `Cost = Quantity × CostPrice`, `Margin = Revenue − Cost`. `MarginPercentage` vale 0 si `Revenue` es 0. Un producto sin coste conocido detiene la ejecución. |
| RF-04 | La capa gold agrega por región, producto y fecha. | `AvgMarginPercentage` se calcula como margen total entre ingresos totales, no como media de porcentajes. |

## Requisitos no funcionales

| ID | Requisito | Criterio de aceptación |
|---|---|---|
| RNF-01 | La infraestructura es reproducible. | Terraform crea un workspace por cada entorno de `solution.yml`. |
| RNF-02 | Las definiciones no contienen secretos ni IDs de entorno. | La puerta de validación rechaza cualquier GUID que no sea un `logicalId` del repositorio. |
| RNF-03 | Cada paso se puede ensayar sin tocar Fabric. | Despliegue y smoke test admiten `--dry-run`; Terraform se prueba con un proveedor simulado. |
| RNF-04 | Ningún cambio llega a `test` sin validación. | El workflow de despliegue ejecuta la puerta antes de publicar y usa el environment `test` de GitHub. |
| RNF-05 | Un despliegue solo termina cuando se comprueba. | El smoke test ejecuta el notebook y verifica que existen las tablas. |
| RNF-06 | La capa gold resume las ventas por región. | `gold_region_sales` tiene una fila por región. `MarginPercentage` se calcula como margen total entre ingresos totales, no como media de porcentajes. Los ingresos suman lo mismo que en `silver_sales`. |

## Fuera de alcance

- Modelo semántico e informe de Power BI. Son el siguiente incremento.
- Aprovisionar la capacidad de Fabric. Se usa una existente.
- Producción. El patrón es el mismo: un entorno más en `solution.yml` y una aprobación más.

## Supuestos

- Los costes por producto son estimaciones fijas en el notebook. En un caso real vendrían del ERP.
- `data/raw/sales.csv` contiene datos sintéticos.
