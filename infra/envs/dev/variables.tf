variable "project" {
  type    = string
  default = "job-tracker"
}

variable "environment" {
  type    = string
  default = "dev"
}

variable "region" {
  type    = string
  default = "us-east-1"
}

variable "ecr_repository_url" {
  description = "From the bootstrap ecr_repository_url output."
  type        = string
}

variable "image_tag" {
  description = "API image tag to deploy. The deploy workflow sets this to the commit SHA."
  type        = string
}
