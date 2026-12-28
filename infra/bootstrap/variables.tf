variable "project" {
  description = "Name prefix for every resource."
  type        = string
  default     = "job-tracker"
}

variable "region" {
  description = "AWS region for all resources."
  type        = string
  default     = "us-east-2"
}

# GitHub puts these numeric IDs in the OIDC token of every repo created after 2026-07-15, so a
# deleted-and-recreated repo or account with the same name cannot assume the deploy role.
# Look them up with: gh api repos/OWNER/REPO --jq '.owner.id, .id'
variable "github_repo_subject" {
  description = "GitHub repository allowed to deploy, as owner@owner_id/name@repo_id."
  type        = string
  default     = "kahlilwassell@35639086/job-tracker@1493292526"
}
