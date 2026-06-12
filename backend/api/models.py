from geoalchemy2 import Geometry
from sqlalchemy import Column, Integer, String, Float, DateTime, func
from database import Base


class PointOfInterest(Base):
    __tablename__ = "points_of_interest"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100), index=True)
    geom = Column(Geometry("POINT", srid=4326), nullable=False)
    description = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())
