terraform {
  required_version = "1.14.3"

  required_providers {
    aws = {
      source = "hashicorp/aws"
      # Specifies the required version constraint for a Terraform provider or Terraform itself.
      # The "~> 5.0" constraint means any version that is greater than or equal to 5.0, but less than 6.0.
      # This ensures compatibility with all minor and patch releases within the 5.x series, but will not allow automatic upgrades to major version 6.x or above.
      version = "~> 6.0"
    }
  }
}
