terraform {
  required_version = ">= 1.4, < 2.0"
}

variable "copies" {
  type    = number
  default = 2

  validation {
    condition     = var.copies >= 1 && var.copies <= 5 && floor(var.copies) == var.copies
    error_message = "Choose a whole number from 1 to 5."
  }
}

resource "terraform_data" "shelf" {
  input = {
    app_name   = "shelf"
    app_port   = 8080
    app_copies = var.copies
  }
}

output "desired" {
  value = terraform_data.shelf.output
}
