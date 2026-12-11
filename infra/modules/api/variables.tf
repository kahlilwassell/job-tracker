variable "project" {
  type = string
}

variable "environment" {
  description = "dev or prod. Passed to the app as ENVIRONMENT."
  type        = string
}

variable "ecr_repository_url" {
  type = string
}

variable "image_tag" {
  description = "Image tag to deploy, normally the git commit SHA."
  type        = string
}

variable "database_url_ssm_parameter" {
  description = "Name of the SSM SecureString parameter that holds DATABASE_URL."
  type        = string
}

variable "auth_mode" {
  description = "The app refuses to start with AUTH_MODE=dev outside local/test."
  type        = string
  default     = "jwt"
}

variable "cors_origins" {
  description = "Browser origins allowed to call the API directly."
  type        = list(string)
  default     = []
}
