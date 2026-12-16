output "workspaces" {
  description = "Nombre e ID del workspace de cada entorno."
  value = {
    for env, ws in fabric_workspace.env : env => {
      name = ws.display_name
      id   = ws.id
    }
  }
}
