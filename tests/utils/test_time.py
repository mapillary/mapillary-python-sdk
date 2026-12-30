# Copyright (c) Facebook, Inc. and its affiliates. (http://www.facebook.com)
# -*- coding: utf-8 -*-

"""
tests.utils.test_time
~~~~~~~~~~~~~~~~~~~~~

For testing the time utilities under mapillary/utils/time.py

:copyright: (c) 2021 Facebook
:license: MIT LICENSE
"""

# Package imports
import calendar
import os
import time

import pytest

# Local imports
from mapillary.utils.time import date_to_unix_timestamp

# 2020-10-23T00:00:00 UTC, in milliseconds
MIDNIGHT_UTC_MS = 1603411200000


def test_date_without_offset_is_read_as_utc():
    assert date_to_unix_timestamp("2020-10-23") == MIDNIGHT_UTC_MS
    assert date_to_unix_timestamp("2020-10-23T00:00:00") == MIDNIGHT_UTC_MS
    assert date_to_unix_timestamp("2020-10-23T10:20:30") == (
        calendar.timegm((2020, 10, 23, 10, 20, 30)) * 1000
    )


def test_date_with_offset_keeps_its_offset():
    assert date_to_unix_timestamp("2020-10-23T05:30:00+05:30") == MIDNIGHT_UTC_MS
    assert date_to_unix_timestamp("2020-10-22T16:00:00-08:00") == MIDNIGHT_UTC_MS


def test_year_and_month_mean_the_start_of_the_period():
    jan_1 = calendar.timegm((2020, 1, 1, 0, 0, 0)) * 1000
    oct_1 = calendar.timegm((2020, 10, 1, 0, 0, 0)) * 1000
    assert date_to_unix_timestamp("2020") == jan_1
    assert date_to_unix_timestamp("2020-10") == oct_1


def test_star_returns_current_timestamp_in_milliseconds():
    assert abs(date_to_unix_timestamp("*") - time.time() * 1000) < 5000


@pytest.mark.skipif(not hasattr(time, "tzset"), reason="time.tzset is not available")
@pytest.mark.parametrize("timezone", ["UTC", "Asia/Kolkata", "America/Los_Angeles"])
def test_result_does_not_depend_on_machine_timezone(timezone):
    previous = os.environ.get("TZ")
    os.environ["TZ"] = timezone
    time.tzset()
    try:
        assert date_to_unix_timestamp("2020-10-23") == MIDNIGHT_UTC_MS
    finally:
        if previous is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = previous
        time.tzset()
