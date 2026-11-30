
#environments/infrastructure/main.tf

# Reads the persistent Key Vault details from its separate Terraform state.
data "terraform_remote_state" "key_vault" {
  backend = "azurerm"

  config = {
    resource_group_name  = "eShop-Azure-RG"
    storage_account_name = "statestlj2r"
    container_name       = "tfstate-container"
    key                  = "key-vault.tfstate"
    use_azuread_auth     = true
  }
}
