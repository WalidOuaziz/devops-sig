variable "aws_region" {
  description = "Région AWS"
  type        = string
  default     = "eu-west-3"
}

variable "environment" {
  description = "Environnement (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "db_username" {
  description = "Nom d'utilisateur PostGIS"
  type        = string
  sensitive   = true
}

variable "db_password" {
  description = "Mot de passe PostGIS"
  type        = string
  sensitive   = true
}

variable "db_instance_class" {
  description = "Type d'instance RDS"
  type        = string
  default     = "db.t3.micro"
}

variable "container_image_api" {
  description = "Image Docker pour l'API"
  type        = string
  default     = "ghcr.io/your-org/geo-api:latest"
}
