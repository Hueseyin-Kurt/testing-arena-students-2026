"""Starter tests for the weather module.

These tests deliberately cover only ordinary examples. They show how pytest works,
but they are not a sufficient test suite for the specification in SPECIFICATION.md.
"""
import pytest

from weather import (
    average_temperature,
    filter_by_temperature,
    hottest_measurement,
    parse_measurement,
    parse_time,
)


def test_parse_time_regular_time():
    assert parse_time("14:21") == 861


def test_parse_measurement_regular_line():
    assert parse_measurement("Köln;14:21;21.7") == ("Köln", 861, 21.7)


def test_filter_by_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Düsseldorf", 720, 18.5)
    ]


def test_average_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 720, 20.0),
    ]

    assert average_temperature(measurements, "Köln") == 15.0


def test_hottest_measurement_with_unique_maximum():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
        ("Bonn", 900, 20.0),
    ]

    assert hottest_measurement(measurements) == ("Düsseldorf", 720, 25.0)

def test_parse_time_groesste_uhrzeit():
    assert parse_time("23:59") == 1439


def test_parse_time_stunde_zu_gross():
    with pytest.raises(ValueError):
        parse_time("24:00")


def test_parse_time_minute_zu_gross():
    with pytest.raises(ValueError):
        parse_time("12:60")


def test_filter_grenzen_sind_inklusive():
    measurements = [
        ("A", 60, 10.0),
        ("B", 120, 15.0),
        ("C", 180, 20.0),
        ("D", 240, 25.0),
    ]
    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("B", 120, 15.0),
        ("C", 180, 20.0),
    ]


def test_parse_measurement_leere_stadt():
    with pytest.raises(ValueError):
        parse_measurement("   ;14:21;21.7")


def test_hottest_gleiche_temperatur_fruehere_uhrzeit():
    measurements = [
        ("A", 900, 25.0),
        ("B", 600, 25.0),
        ("C", 720, 10.0),
    ]
    assert hottest_measurement(measurements) == ("B", 600, 25.0)


def test_average_ignoriert_andere_staedte():
    measurements = [
        ("Bonn", 500, 100.0),
        ("Köln", 600, 10.0),
        ("Köln", 720, 20.0),
    ]
    assert average_temperature(measurements, "Köln") == 15.0