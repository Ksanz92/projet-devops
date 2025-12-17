variable "location" { default = "francecentral" }
variable "prefix"   { default = "fastapi" }

variable "admin_username" { default = "azureuser" }
variable "ssh_public_key_path" { default = "~/.ssh/id_rsa.pub" }

# Pour avancer, on autorise SSH depuis partout (à durcir ensuite)
variable "ssh_allowed_cidr" { default = "0.0.0.0/0" }
