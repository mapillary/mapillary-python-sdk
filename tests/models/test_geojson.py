# Copyright (c) 2022 Facebook, Inc. and its affiliates. (http://www.facebook.com)
# -*- coding: utf-8 -*-

"""
tests.models.test_geojson

This module tests the GeoJSON model classes defined in src/mapillary/models/geojson.py.
"""

from mapillary.models.geojson import Feature, GeoJSON, Geometry


def test_geometry_empty_dict_does_not_raise_key_error():
    geom = Geometry({})
    assert geom.type is None
    assert geom.coordinates is None
    assert geom.to_dict() == {
        "type": None,
        "coordinates": None,
    }


def test_geometry_none_sets_none_fields():
    geom = Geometry(None)
    assert geom.type is None
    assert geom.coordinates is None
    assert geom.to_dict() == {
        "type": None,
        "coordinates": None,
    }


def test_feature_with_empty_geometry():
    feature = Feature(
        {
            "type": "Feature",
            "geometry": {},
            "properties": {"id": "123"},
        }
    )
    assert feature.geometry is None
    assert feature.to_dict()["geometry"] is None


def test_geojson_with_empty_feature_geometry():
    geojson = GeoJSON(
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": {},
                    "properties": {},
                }
            ],
        }
    )
    assert len(geojson.features) == 1
    assert geojson.features[0].geometry is None
    assert geojson.to_dict()["features"][0]["geometry"] is None
