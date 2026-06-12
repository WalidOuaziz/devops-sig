# SIG Cloud & DevOps

**Projet complet combinant Systèmes d'Information Géographique (SIG), Cloud Computing et DevOps.**

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Frontend    │────▶│  API REST    │────▶│   PostGIS    │
│  (Leaflet)   │     │  (FastAPI)   │     │  (PostgreSQL)│
└──────────────┘     └──────┬───────┘     └──────────────┘
                            │
                    ┌───────▼────────┐
                    │   Prometheus   │
                    │   + Grafana    │
                    └────────────────┘
```

## Structure du projet

| Dossier | Description |
|---------|-------------|
| `backend/api/` | API REST géospatiale (FastAPI + GeoAlchemy2 + PostGIS) |
| `frontend/` | Carte interactive (Leaflet, thème dark) |
| `cli/` | Outil CLI d'analyse géospatiale (Python, Click, Rich) |
| `infrastructure/terraform/` | Infrastructure as Code AWS (VPC, RDS, ECS Fargate) |
| `infrastructure/kubernetes/` | Déploiement Kubernetes (Deployments, Services, Ingress) |
| `monitoring/` | Stack Prometheus + Grafana + Postgres exporter |
| `.github/workflows/` | CI/CD pipelines (tests, lint, build, deploy) |

## Composants et ce qu'ils démontrent

| # | Composant | Stack | Compétences mises en avant |
|---|-----------|-------|---------------------------|
| 1 | **Pipeline CI/CD** | GitHub Actions | Tests automatisés, builds Docker, lint, déploiement |
| 2 | **API REST géospatiale** | FastAPI + SQLAlchemy + PostGIS | CRUD, requêtes spatiales (bbox, distance), endpoints REST |
| 3 | **IaC AWS** | Terraform | VPC, subnets, RDS PostGIS, ECS Fargate, IAM, CloudWatch |
| 4 | **CLI géospatial** | Python/Click | Calculs de distance, bounding box, classification climatique |
| 5 | **Monitoring** | Prometheus + Grafana | Métriques HTTP, uptime, dashboards, alerting |
| 6 | **Full-stack** | Leaflet + FastAPI + PostGIS | Frontend → API → Base de données, déploiement orchestré |

## Démarrage rapide

```bash
# Lancer toute la stack
make up

# Initialiser les données d'exemple
make seed

# Voir les logs
make logs
```

### URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| API | http://localhost:8000 |
| Documentation API | http://localhost:8000/docs |
| Grafana | http://localhost:3001 (admin/admin) |
| Prometheus | http://localhost:9090 |

### CLI

```bash
# Mode interactif via Docker
make cli

# Ou en local
pip install -e cli/
geo-cli --help

geo-cli distance 2.2945 48.8584 2.3488 48.8530
geo-cli bbox 43.3 5.37 --radius 20
geo-cli classify 48.85 2.3
geo-cli list-pois
geo-cli search 43.3 5.37 --radius 5
```

## Tests

```bash
make test

# Tests unitaires
cd backend && python -m pytest tests/ -v
cd cli && python -m pytest tests/ -v
```

## Déploiement

### AWS (Terraform)

```bash
cd infrastructure/terraform
terraform init
terraform plan -var="db_username=admin" -var="db_password=changeme"
terraform apply -var="db_username=admin" -var="db_password=changeme"
```

### Kubernetes

```bash
kubectl apply -f infrastructure/kubernetes/
```

## CI/CD

Le pipeline GitHub Actions exécute :
1. Tests backend (avec PostGIS en service container)
2. Tests CLI
3. Lint (ruff)
4. Build & push des images Docker vers GitHub Container Registry
5. Validation Terraform
6. Déploiement automatique (versions ECS et K8s)

## Stack technique

**Backend** : Python 3.12, FastAPI, SQLAlchemy, GeoAlchemy2, Shapely, PostGIS 16

**Frontend** : Leaflet.js, HTML/CSS, Nginx

**CLI** : Python Click, GeoPandas, Rich, Requests

**Infrastructure** : Terraform (AWS), Kubernetes (K8s manifests), Docker Compose

**CI/CD** : GitHub Actions, GitHub Container Registry

**Monitoring** : Prometheus, Grafana, Postgres Exporter
