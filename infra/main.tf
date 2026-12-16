terraform {
  required_version = ">= 1.5"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

variable "subscription_id" {
  type = string
}

variable "suffix" {
  type        = string
  description = "Sufixo para tornar os nomes únicos no mundo"
}

variable "location" {
  type    = string
  default = "northeurope"
}

locals {
  project = "bpstat"
  env     = "tf"
}

resource "azurerm_resource_group" "rg" {
  name     = "rg-${local.project}-${local.env}"
  location = var.location
}

resource "azurerm_storage_account" "lake" {
  name                     = "st${local.project}${local.env}${var.suffix}"
  resource_group_name      = azurerm_resource_group.rg.name
  location                 = azurerm_resource_group.rg.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  is_hns_enabled           = true
}

resource "azurerm_storage_data_lake_gen2_filesystem" "layers" {
  for_each           = toset(["bronze", "silver", "gold"])
  name               = each.key
  storage_account_id = azurerm_storage_account.lake.id
}

resource "azurerm_data_factory" "adf" {
  name                = "adf-${local.project}-${local.env}-${var.suffix}"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name

  identity {
    type = "SystemAssigned"
  }
}

resource "azurerm_role_assignment" "adf_to_lake" {
  scope                = azurerm_storage_account.lake.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azurerm_data_factory.adf.identity[0].principal_id
}

output "storage_account" {
  value = azurerm_storage_account.lake.name
}

output "data_factory" {
  value = azurerm_data_factory.adf.name
}