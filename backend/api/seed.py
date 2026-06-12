from database import SessionLocal, engine, Base
from models import PointOfInterest
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

Base.metadata.create_all(bind=engine)

SAMPLE_DATA = [
    ("Tour Eiffel", "monument", 2.2945, 48.8584, "Tour emblématique de Paris"),
    ("Notre-Dame", "monument", 2.3488, 48.8530, "Cathédrale gothique"),
    ("Gare Saint-Charles", "transport", 5.3800, 43.3026, "Gare principale de Marseille"),
    ("Vieux-Port", "port", 5.3731, 43.2944, "Port historique de Marseille"),
    ("Parc Borély", "parc", 5.3833, 43.2625, "Grand parc public marseillais"),
    ("Cité Radieuse", "architecture", 5.3917, 43.2615, "Unité d'habitation Le Corbusier"),
    ("Stade Vélodrome", "sport", 5.3958, 43.2696, "Stade de l'OM"),
    ("Palais Longchamp", "monument", 5.3945, 43.3047, "Palais et jardin marseillais"),
    ("Calanques Sormiou", "nature", 5.4150, 43.2100, "Calanque emblématique"),
    ("Notre-Dame de la Garde", "monument", 5.3710, 43.2840, "Basilique sur la colline"),
]

db = SessionLocal()
count = db.query(PointOfInterest).count()
if count == 0:
    for name, category, lon, lat, desc in SAMPLE_DATA:
        db.add(PointOfInterest(
            name=name,
            category=category,
            geom=from_shape(Point(lon, lat), srid=4326),
            description=desc,
        ))
    db.commit()
    print(f"Seeded {len(SAMPLE_DATA)} points of interest.")
else:
    print(f"Database already has {count} points, skipping seed.")

db.close()
