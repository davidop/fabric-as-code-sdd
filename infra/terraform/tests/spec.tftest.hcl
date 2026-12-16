# Comprueba RNF-01 sin tenant ni credenciales: el proveedor es simulado.
mock_provider "fabric" {
  mock_data "fabric_capacity" {
    defaults = {
      id    = "11111111-1111-1111-1111-111111111111"
      state = "Active"
    }
  }
}

# Fija también las opcionales, para que no influya un terraform.tfvars local.
variables {
  capacity_name      = "capacidad-simulada"
  admin_group_id     = null
  deployer_object_id = null
}

run "un_workspace_por_entorno_de_la_spec" {
  command = plan

  assert {
    condition     = toset(keys(fabric_workspace.env)) == toset(keys(local.environments))
    error_message = "Los workspaces no coinciden con los entornos de solution.yml."
  }

  assert {
    condition     = alltrue([for env, ws in fabric_workspace.env : ws.display_name == local.environments[env].workspace])
    error_message = "Algún workspace no usa el nombre definido en la especificación."
  }
}

run "los_permisos_son_opcionales" {
  command = plan

  assert {
    condition     = length(fabric_workspace_role_assignment.admins) == 0 && length(fabric_workspace_role_assignment.deployer) == 0
    error_message = "Sin IDs de identidad no se debe crear ninguna asignación de rol."
  }
}
