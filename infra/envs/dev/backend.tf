# Remote state in the bucket created by infra/bootstrap. The bucket name contains the AWS account
# ID, so it is passed at init time instead of being committed to this public repo:
#   terraform init -backend-config="bucket=$TF_STATE_BUCKET"
# use_lockfile gives state locking with S3 alone, so no DynamoDB table is needed.
terraform {
  backend "s3" {
    key          = "envs/dev/terraform.tfstate"
    region       = "us-east-2"
    encrypt      = true
    use_lockfile = true
  }
}
