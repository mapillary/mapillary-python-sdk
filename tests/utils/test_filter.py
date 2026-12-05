# Copyright (c) Facebook, Inc. and its affiliates. (http://www.facebook.com)
# -*- coding: utf-8 -*-

"""
tests.utils.test_filter
~~~~~~~~~~~~~~~~~~~~~~~~

For testing the functions under mapillary/utils/filter.py

:copyright: (c) 2021 Facebook
:license: MIT LICENSE
"""

# Package imports
import time

import pytest
import logging  # Logger

# Local imports
from mapillary.utils.filter import pipeline  # Pipeline
from mapillary.utils.filter import filter_values
from tests.conftest import data  # Data as fixture

logger = logging.getLogger(__name__)


@pytest.mark.parametrize(
    "operation, expected",
    [("pipeline(data=fetched_data, components=[...]", "len(data['features'])")],
)
def test_pipeline_min_captured_at(data: dict, operation, expected):

    # Operation to test
    test_that = f"len({operation}) != {expected}"

    # Logging the intended operation to be tested
    logger.info(f"\n[test_pipeline_min_captured_at] Test that {test_that}")

    # Get data from data fixture
    fetched_data, _, longitude, latitude = data.values()

    # Pass through pipeline. Actual data on left, operation on right
    actual = pipeline(
        data=fetched_data,
        components=[
            {
                "filter": "haversine_dist",
                "radius": 5000,
                "coords": [longitude, latitude],
            },
            {
                "filter": "min_captured_at",
                "min_timestamp": "2020-01-01",
            },
        ],
    )

    # What was expected left, what was actual on the right
    assert (
        len(actual) != len(fetched_data["features"])
        or len(fetched_data["features"]) == 0
    ), f"{test_that} failed, got {actual}"


@pytest.mark.parametrize(
    "operation, expected",
    [("pipeline(data=fetched_data, components=[...]", "len(data['features'])")],
)
def test_pipeline_haversine_dist(data: dict, operation, expected):

    # Operation to test
    test_that = f"len({operation}) != {expected}"

    # Logging the intended operation to be tested
    logger.info(f"\n[test_pipeline_haversine_dist] Test that {test_that}")

    # Get data from data fixture
    fetched_data, _, longitude, latitude = data.values()

    # Pass through pipeline. Actual data on left, operation on right
    actual = pipeline(
        data=fetched_data,
        components=[
            {
                "filter": "haversine_dist",
                "radius": 5000,
                "coords": [longitude, latitude],
            },
            {
                "filter": "haversine_dist",
                "radius": 1000,
                "coords": [longitude, latitude],
            },
        ],
    )

    # What was expected left, what was actual on the right
    assert (
        len(actual) != len(fetched_data["features"])
        or len(fetched_data["features"]) == 0
    ), f"{test_that} failed, got {actual}"


def _features(*vals):
    return [{"properties": {"value": v}} for v in vals]


@pytest.mark.parametrize(
    "values, expected",
    [
        (["object--street-light"], ["object--street-light"]),
        (
            ["object--support--*"],
            ["object--support--pole", "object--support--utility-pole"],
        ),
        (["*--pole"], ["object--support--pole"]),
        (["*street*"], ["object--street-light"]),
        (
            ["object--support--pole", "object--street-*"],
            ["object--support--pole", "object--street-light"],
        ),
        (["object--support--"], []),
        (["object.support.*"], []),
        ([], []),
        (
            ["*"],
            [
                "object--support--pole",
                "object--support--utility-pole",
                "object--street-light",
                "regulatory--stop--g1",
            ],
        ),
        (["object--**--pole"], ["object--support--pole"]),
        (["object--support--pole*pole"], []),
        (["object--support--utility-pole*pole"], []),
    ],
)
def test_filter_values_wildcard(values, expected):
    data = _features(
        "object--support--pole",
        "object--support--utility-pole",
        "object--street-light",
        "regulatory--stop--g1",
    )
    result = [f["properties"]["value"] for f in filter_values(data, values)]
    assert result == expected


def test_filter_values_non_string_property():
    data = [
        {"properties": {"value": None}},
        {"properties": {}},
        {"properties": {"value": 5}},
    ]
    assert filter_values(data, ["*"]) == []
    assert filter_values(data, [5]) == [data[2]]


def test_filter_values_wildcard_prefix_and_suffix_do_not_overlap():
    data = _features("aba", "abba", "ab")
    result = [f["properties"]["value"] for f in filter_values(data, ["ab*ba"])]
    assert result == ["abba"]


def test_filter_values_wildcard_near_miss_is_linear():
    # Many wildcards against a long near-miss: a backtracking matcher blows up here
    data = _features("a" * 5000)
    start = time.perf_counter()
    result = filter_values(data, ["a*" * 30 + "b"])
    assert result == []
    assert time.perf_counter() - start < 1
