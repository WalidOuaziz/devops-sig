import click
import json
import requests
from rich.console import Console
from rich.table import Table
from rich import print as rprint
from typing import Optional

from .analysis import haversine, bbox_around, classify_point

console = Console()
API_DEFAULT = "http://localhost:8000/api/v1"


@click.group()
@click.version_option("1.0.0")
def cli():
    """geo-cli : Outil d'analyse géospatiale en ligne de commande.

    Interroge l'API GeoAPI ou effectue des calculs géospatiaux localement.
    """


@cli.command()
@click.argument("lon1", type=float)
@click.argument("lat1", type=float)
@click.argument("lon2", type=float)
@click.argument("lat2", type=float)
def distance(lon1, lat1, lon2, lat2):
    """Calcule la distance (km) entre deux points."""
    d = haversine(lon1, lat1, lon2, lat2)
    console.print(f"[bold green]{d:.2f}[/bold green] km")


@cli.command()
@click.argument("lat", type=float)
@click.argument("lon", type=float)
@click.option("--radius", default=10.0, help="Rayon en km")
def bbox(lat, lon, radius):
    """Calcule le bounding box autour d'un point."""
    result = bbox_around(lat, lon, radius)
    table = Table(title=f"Bounding Box (rayon={radius} km)")
    table.add_column("Borne", style="cyan")
    table.add_column("Valeur", style="green")
    for k, v in result.items():
        table.add_row(k, f"{v:.4f}")
    console.print(table)


@cli.command()
@click.argument("lat", type=float)
@click.argument("lon", type=float)
def classify(lat, lon):
    """Classifie un point en zone climatique."""
    zone = classify_point(lat, lon)
    rprint(f"[bold]Point ({lat}, {lon})[/bold] → [cyan]{zone}[/cyan]")


@cli.command()
@click.option("--api", default=API_DEFAULT, help="URL de l'API GeoAPI")
@click.option("--category", default=None, help="Filtrer par catégorie")
@click.option("--format", "output", type=click.Choice(["table", "json"]), default="table")
def list_pois(api, category, output):
    """Liste les points d'intérêt depuis l'API."""
    url = f"{api}/pois"
    params = {}
    if category:
        params["category"] = category

    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        console.print(f"[red]Erreur API : {e}[/red]")
        return

    if output == "json":
        click.echo(json.dumps(data, indent=2, default=str))
        return

    table = Table(title=f"Points d'intérêt ({category or 'tous'})")
    table.add_column("ID", style="dim")
    table.add_column("Nom", style="cyan")
    table.add_column("Catégorie", style="green")
    table.add_column("Lat", justify="right")
    table.add_column("Lon", justify="right")

    for p in data[:50]:
        table.add_row(
            str(p["id"]),
            p["name"],
            p["category"],
            f"{p['latitude']:.4f}",
            f"{p['longitude']:.4f}",
        )
    console.print(table)
    console.print(f"[dim]Affichage de {min(len(data), 50)}/{len(data)} points[/dim]")


@cli.command()
@click.argument("lat", type=float)
@click.argument("lon", type=float)
@click.option("--radius", default=10.0, help="Rayon de recherche en km")
@click.option("--api", default=API_DEFAULT, help="URL de l'API")
def search(api, lat, lon, radius):
    """Recherche des POIs autour d'un point."""
    url = f"{api}/pois/search"
    params = {"lat": lat, "lon": lon, "radius_km": radius}

    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        console.print(f"[red]Erreur API : {e}[/red]")
        return

    if not data:
        console.print("[yellow]Aucun point trouvé dans cette zone.[/yellow]")
        return

    table = Table(title=f"POIs dans un rayon de {radius} km")
    table.add_column("Nom", style="cyan")
    table.add_column("Catégorie", style="green")
    table.add_column("Distance (km)", justify="right")

    for p in data:
        d = haversine(lon, lat, p["longitude"], p["latitude"])
        table.add_row(p["name"], p["category"], f"{d:.2f}")
    console.print(table)


if __name__ == "__main__":
    cli()
