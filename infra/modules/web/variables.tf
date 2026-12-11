variable "project" {
  type = string
}

variable "environment" {
  type = string
}

variable "api_domain" {
  description = "API Gateway host name to route /api/* to."
  type        = string
}
