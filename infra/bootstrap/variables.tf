variable "project" {
  description = "Name prefix for every resource."
  type        = string
  default     = "job-tracker"
}

variable "region" {
  description = "AWS region for all resources."
  type        = string
  default     = "us-east-1"
}

variable "github_repo" {
  description = "GitHub repository allowed to deploy, as owner/name."
  type        = string
  default     = "kahlilwassell/job-tracker"
}
