output "web_url" {
  value = module.web.url
}

output "web_bucket" {
  value = module.web.bucket
}

output "cloudfront_distribution_id" {
  value = module.web.distribution_id
}

output "api_endpoint" {
  value = module.api.api_endpoint
}

output "api_function_name" {
  value = module.api.function_name
}
