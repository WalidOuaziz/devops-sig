output "vpc_id" {
  description = "ID du VPC"
  value       = aws_vpc.sig_vpc.id
}

output "postgis_endpoint" {
  description = "Endpoint de la base PostGIS"
  value       = aws_db_instance.postgis.address
}

output "ecs_cluster_name" {
  description = "Nom du cluster ECS"
  value       = aws_ecs_cluster.sig.name
}

output "api_service_name" {
  description = "Nom du service ECS API"
  value       = aws_ecs_service.api.name
}
