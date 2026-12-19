# Estado

## Sesión

**Fabric as Code: de la especificación al despliegue con SDD**

Fabric Christmas Presents 2026 (del 26 de diciembre de 2026 al 5 de enero de 2027). Ponentes: David Oliva y Jorge Fernández Sánchez.

## Objetivo

Mostrar el ciclo completo, de los requisitos al despliegue comprobado, con la especificación como punto de partida.

## Decisiones

| Decisión | Estado | Motivo |
|---|---|---|
| La especificación vive en `specs/` y tiene un contrato legible por máquina | Aceptada | Las herramientas leen la misma fuente que las personas. |
| Terraform sustituye a Bicep | Aceptada | Existe un proveedor oficial de Fabric; el Bicep anterior no creaba recursos. |
| `fabric-cicd` es la vía principal de despliegue | Aceptada | Parametriza, reasigna IDs y ordena dependencias. |
| Bulk Import se conserva como alternativa | Aceptada | Ayuda a explicar la API y sirve de plan B. |
| Los scripts del ciclo están en Python | Aceptada | Funcionan igual en Windows, en el dev container y en GitHub Actions. |
| Los nombres de los ítems se mantienen | Aceptada | Son artefactos reales; renombrarlos crearía ítems nuevos. |

## Riesgos

| Riesgo | Mitigación |
|---|---|
| Fallan los permisos o la red en directo | Todos los pasos tienen ensayo sin tenant. |
| La capacidad está en pausa | Terraform lo detecta en el plan. Reanudarla antes de la sesión. |
| El notebook tarda en arrancar | Desplegar `test` antes de la sesión y enseñar la ejecución previa. |
| El agente inventa un esquema | Exportar ítems reales y validar antes de publicar. |

## Pendiente

- [x] Ejecutar V02 y V03 de `tasks.md` contra el tenant de la demo ([19 de diciembre](https://github.com/davidop/fabric-as-code-sdd/actions/runs/50472637468)).
- [x] Confirmar V01 (`terraform apply` crea los dos workspaces): el 19 de diciembre, `terraform plan` contra el tenant de la demo no detecta cambios.
- [ ] Grabar un vídeo de respaldo.
