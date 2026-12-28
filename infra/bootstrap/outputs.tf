output "state_bucket" {
  description = "Save as the TF_STATE_BUCKET variable in the GitHub repo settings."
  value       = aws_s3_bucket.tf_state.bucket
}

output "ecr_repository_url" {
  description = "Save as the ECR_REPOSITORY_URL variable in the GitHub repo settings."
  value       = aws_ecr_repository.api.repository_url
}

output "github_deploy_role_arn" {
  description = "Save as the AWS_DEPLOY_ROLE_ARN variable in the GitHub repo settings."
  value       = aws_iam_role.github_deploy.arn
}
