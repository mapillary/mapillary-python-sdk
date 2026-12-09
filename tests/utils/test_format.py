# Copyright (c) Facebook, Inc. and its affiliates. (http://www.facebook.com)
# -*- coding: utf-8 -*-

"""
tests.utils.test_format
~~~~~~~~~~~~~~~~~~~~~~~

For testing the format utilities under mapillary/utils/format.py

:copyright: (c) 2021 Facebook
:license: MIT LICENSE
"""

# Package imports
import pytest

# Local imports
from mapillary.utils.format import normalize_list


@pytest.mark.parametrize(
    "coordinate_pair",
    [[0.5, 0.25], [1, 0], [0, 1], [1, 1], [0, 0]],
)
def test_normalized_coordinates_are_not_scaled_again(coordinate_pair):
    assert normalize_list([[coordinate_pair]]) == [[coordinate_pair]]


def test_pixel_coordinates_are_normalized():
    assert normalize_list([[[2402, 2776], [2408, 2776]]]) == [
        [[2402 / 4096, 2776 / 4096], [2408 / 4096, 2776 / 4096]]
    ]


def test_pixel_coordinates_use_custom_dimensions():
    assert normalize_list([[[100, 50]]], width=200, height=100) == [[
        [0.5, 0.5]
    ]]


def test_coordinate_pair_outside_normalized_range_is_scaled():
    assert normalize_list([[[1, 2]]]) == [[
        [1 / 4096, 2 / 4096]
    ]]
