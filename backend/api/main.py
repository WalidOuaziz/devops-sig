from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry import Point
from prometheus_client import Counter, generate_latest, REGISTRY
from starlette.responses import Response
from typing import Optional
import math

from database import engine, get_db, Base
from models import PointOfInterest
from schemas import POICreate, POIResponse, POISearchParams

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GeoAPI - SIG Cloud & DevOps",
    description="API REST géospatiale avec PostGIS, CI/CD et monitoring",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint"])


@app.middleware("http")
async def count_requests(request, call_next):
    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path).inc()
    response = await call_next(request)
    return response


@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(REGISTRY), media_type="text/plain")


@app.get("/health")
def health():
    return {"status": "ok", "service": "geo-api"}


@app.get("/api/v1/pois", response_model=list[POIResponse])
def list_pois(
    category: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
    db: Session = Depends(get_db),
):
    query = db.query(PointOfInterest)
    if category:
        query = query.filter(PointOfInterest.category == category)
    pois = query.limit(limit).all()
    return [
        POIResponse(
            id=p.id,
            name=p.name,
            category=p.category,
            longitude=to_shape(p.geom).x,
            latitude=to_shape(p.geom).y,
            description=p.description,
            created_at=p.created_at,
        )
        for p in pois
    ]


@app.get("/api/v1/pois/search", response_model=list[POIResponse])
def search_pois(
    lat: float = Query(...),
    lon: float = Query(...),
    radius_km: float = Query(10.0),
    category: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(PointOfInterest)
    if category:
        query = query.filter(PointOfInterest.category == category)

    deg = radius_km / 111.32
    lat_min = lat - deg
    lat_max = lat + deg
    lon_min = lon - deg / abs(math.cos(math.radians(lat)) + 0.0001)
    lon_max = lon + deg / abs(math.cos(math.radians(lat)) + 0.0001)

    query = query.filter(
        func.ST_X(PointOfInterest.geom).between(lon_min, lon_max),
        func.ST_Y(PointOfInterest.geom).between(lat_min, lat_max),
    )

    pois = query.limit(200).all()
    results = []
    for p in pois:
        pt = to_shape(p.geom)
        d = (
            math.acos(
                min(
                    1,
                    max(
                        -1,
                        math.sin(math.radians(lat)) * math.sin(math.radians(pt.y))
                        + math.cos(math.radians(lat))
                        * math.cos(math.radians(pt.y))
                        * math.cos(math.radians(pt.x - lon)),
                    ),
                )
            )
            * 6371
        )
        if d <= radius_km:
            results.append(
                POIResponse(
                    id=p.id,
                    name=p.name,
                    category=p.category,
                    longitude=pt.x,
                    latitude=pt.y,
                    description=p.description,
                    created_at=p.created_at,
                )
            )
    return results


@app.get("/api/v1/pois/{poi_id}", response_model=POIResponse)
def get_poi(poi_id: int, db: Session = Depends(get_db)):
    p = db.query(PointOfInterest).filter(PointOfInterest.id == poi_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Point not found")
    pt = to_shape(p.geom)
    return POIResponse(
        id=p.id,
        name=p.name,
        category=p.category,
        longitude=pt.x,
        latitude=pt.y,
        description=p.description,
        created_at=p.created_at,
    )


@app.post("/api/v1/pois", response_model=POIResponse, status_code=201)
def create_poi(poi: POICreate, db: Session = Depends(get_db)):
    geom = from_shape(Point(poi.longitude, poi.latitude), srid=4326)
    db_poi = PointOfInterest(
        name=poi.name,
        category=poi.category,
        geom=geom,
        description=poi.description,
    )
    db.add(db_poi)
    db.commit()
    db.refresh(db_poi)
    pt = to_shape(db_poi.geom)
    return POIResponse(
        id=db_poi.id,
        name=db_poi.name,
        category=db_poi.category,
        longitude=pt.x,
        latitude=pt.y,
        description=db_poi.description,
        created_at=db_poi.created_at,
    )
