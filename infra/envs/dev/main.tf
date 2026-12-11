terraform {
  required_version = ">= 1.10"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = { Project = var.project, Environment = var.environment, ManagedBy = "terraform" }
  }
}

module "api" {
  source                     = "../../modules/api"
  project                    = var.project
  environment                = var.environment
  ecr_repository_url         = var.ecr_repository_url
  image_tag                  = var.image_tag
  database_url_ssm_parameter = "/${var.project}/${var.environment}/database-url"
}

module "web" {
  source      = "../../modules/web"
  project     = var.project
  environment = var.environment
  api_domain  = module.api.api_domain
}
