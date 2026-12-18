# Tareas · Spec 001

Cada tarea indica los requisitos que cubre y el artefacto que la demuestra. La puerta de validación comprueba ambas cosas.

## Implementación

- [x] T01 (RNF-01): crear un workspace por entorno → `infra/terraform/main.tf`
- [x] T02 (RF-01): definir el Lakehouse → `fabric-src/lakehouse_fabricgsd_dev_001.Lakehouse/.platform`
- [x] T03 (RF-02, RF-03, RF-04): transformar las ventas → `fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py`
- [x] T04 (RNF-02): parametrizar por entorno → `fabric-src/parameter.yml`
- [x] T05 (RNF-02, RNF-04): crear la puerta de validación → `scripts/sdd/validate_spec.py`
- [x] T06 (RNF-03): publicar con `fabric-cicd` y ensayo previo → `scripts/sdd/deploy.py`
- [x] T07 (RNF-03, RNF-05): comprobar el despliegue con Fabric CLI → `scripts/sdd/smoke_test.py`
- [x] T08 (RNF-04): validar cada PR → `.github/workflows/validate.yml`
- [x] T09 (RNF-04, RNF-05): desplegar y comprobar `test` → `.github/workflows/deploy-test.yml`
- [x] T10 (RNF-06): resumir las ventas por región → `fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py`

## Verificación contra un tenant real

- [ ] V01: `terraform apply` crea los dos workspaces
- [ ] V02: `deploy.py --environment test` publica los dos ítems
- [ ] V03: `smoke_test.py --environment test` termina sin errores
