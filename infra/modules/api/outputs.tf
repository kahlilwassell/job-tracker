output "api_endpoint" {
  description = "Base URL of the HTTP API (append /api/health)."
  value       = aws_apigatewayv2_api.http.api_endpoint
}

output "api_domain" {
  description = "Host name CloudFront uses as the API origin."
  value       = replace(aws_apigatewayv2_api.http.api_endpoint, "https://", "")
}

output "function_name" {
  value = aws_lambda_function.api.function_name
}
