import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from geo_cli.analysis import haversine, bbox_around, classify_point


def test_haversine():
    d = haversine(2.2945, 48.8584, 2.3488, 48.8530)
    assert 4 < d < 6


def test_haversine_zero():
    d = haversine(0, 0, 0, 0)
    assert d == 0.0


def test_bbox():
    box = bbox_around(48.85, 2.3, 10)
    assert box["lat_min"] < box["lat_max"]
    assert box["lon_min"] < box["lon_max"]


def test_classify_tropical():
    assert classify_point(0, 0) == "Zone tropicale"


def test_classify_temperate():
    assert classify_point(45, 0) == "Zone tempérée"


def test_classify_polar():
    assert classify_point(80, 0) == "Zone polaire"


def test_classify_invalid():
    assert classify_point(100, 0) == "Coordonnées invalides"
