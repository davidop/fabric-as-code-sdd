variable "capacity_name" {
  description = "Nombre de la capacidad de Fabric existente que alojará los workspaces."
  type        = string
}

variable "admin_group_id" {
  description = "Object ID del grupo de Entra ID que administra los workspaces. Opcional."
  type        = string
  default     = null
}

variable "deployer_object_id" {
  description = "Object ID de la service principal que despliega desde GitHub Actions. Omítelo si es la misma identidad que ejecuta Terraform, porque ya es administradora."
  type        = string
  default     = null
}
