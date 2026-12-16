terraform {
  required_version = ">= 1.8, < 2.0"

  required_providers {
    fabric = {
      source  = "microsoft/fabric"
      version = "~> 1.16"
    }
  }
}

# Credenciales fuera del código: sesión de Azure CLI en local o
# FABRIC_TENANT_ID, FABRIC_CLIENT_ID y FABRIC_CLIENT_SECRET en automatización.
provider "fabric" {}
