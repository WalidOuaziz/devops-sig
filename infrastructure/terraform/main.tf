provider "aws" {
  region = var.aws_region
}

resource "aws_vpc" "sig_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name        = "sig-vpc"
    Environment = var.environment
    Project     = "sig-cloud-devops"
  }
}

resource "aws_subnet" "public" {
  count                   = 2
  vpc_id                  = aws_vpc.sig_vpc.id
  cidr_block              = cidrsubnet(aws_vpc.sig_vpc.cidr_block, 8, count.index)
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = true

  tags = {
    Name = "sig-subnet-public-${count.index}"
  }
}

data "aws_availability_zones" "available" {
  state = "available"
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.sig_vpc.id

  tags = {
    Name = "sig-igw"
  }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.sig_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = {
    Name = "sig-route-public"
  }
}

resource "aws_route_table_association" "public" {
  count          = 2
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_security_group" "api" {
  name        = "sig-api-sg"
  description = "Security group for Geo API"
  vpc_id      = aws_vpc.sig_vpc.id

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "sig-api-sg"
  }
}

resource "aws_db_subnet_group" "postgis" {
  name       = "sig-postgis-subnet-group"
  subnet_ids = aws_subnet.public[*].id

  tags = {
    Name = "sig-postgis-subnet-group"
  }
}

resource "aws_db_instance" "postgis" {
  identifier             = "sig-postgis-${var.environment}"
  engine                 = "postgres"
  engine_version         = "16.3"
  instance_class         = var.db_instance_class
  allocated_storage      = 20
  storage_type           = "gp3"
  db_name                = "sigdb"
  username               = var.db_username
  password               = var.db_password
  db_subnet_group_name   = aws_db_subnet_group.postgis.name
  vpc_security_group_ids = [aws_security_group.api.id]
  publicly_accessible    = true
  skip_final_snapshot    = true

  tags = {
    Name        = "sig-postgis-${var.environment}"
    Environment = var.environment
  }
}

resource "aws_ecs_cluster" "sig" {
  name = "sig-cluster-${var.environment}"

  tags = {
    Environment = var.environment
  }
}

resource "aws_ecs_task_definition" "api" {
  family                   = "sig-api-task"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "256"
  memory                   = "512"
  execution_role_arn       = aws_iam_role.ecs_execution.arn

  container_definitions = jsonencode([
    {
      name      = "geo-api"
      image     = "${var.container_image_api}"
      essential = true
      portMappings = [
        {
          containerPort = 8000
          hostPort      = 8000
          protocol      = "tcp"
        }
      ]
      environment = [
        {
          name  = "DATABASE_URL"
          value = "postgresql://${var.db_username}:${var.db_password}@${aws_db_instance.postgis.address}:5432/sigdb"
        }
      ]
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = "/ecs/sig-api"
          "awslogs-region"        = var.aws_region
          "awslogs-stream-prefix" = "api"
        }
      }
    }
  ])

  tags = {
    Environment = var.environment
  }
}

resource "aws_ecs_service" "api" {
  name            = "sig-api-service"
  cluster         = aws_ecs_cluster.sig.id
  task_definition = aws_ecs_task_definition.api.arn
  desired_count   = 2
  launch_type     = "FARGATE"

  network_configuration {
    subnets         = aws_subnet.public[*].id
    security_groups = [aws_security_group.api.id]
    assign_public_ip = true
  }

  tags = {
    Environment = var.environment
  }
}

resource "aws_iam_role" "ecs_execution" {
  name = "sig-ecs-execution-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ecs-tasks.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "ecs_execution" {
  role       = aws_iam_role.ecs_execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_cloudwatch_log_group" "api" {
  name              = "/ecs/sig-api"
  retention_in_days = 7
}
