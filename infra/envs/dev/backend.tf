# Remote state in the bucket created by infra/bootstrap.
# Replace ACCOUNT_ID with your AWS account ID (see the bootstrap "state_bucket" output).
# use_lockfile gives state locking with S3 alone, so no DynamoDB table is needed.
terraform {
  backend "s3" {
    bucket       = "job-tracker-tfstate-ACCOUNT_ID"
    key          = "envs/dev/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
