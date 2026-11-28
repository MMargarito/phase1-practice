import pytest
from weather import transform, Site, WeatherRow, load_sites
import copy
from dataclasses import dataclass
import json

parsed_data = {
  "latitude": 40.703716,
  "longitude": -73.880554,
  "generationtime_ms": 0.036,
  "utc_offset_seconds": 0,
  "timezone": "GMT",
  "timezone_abbreviation": "GMT",
  "elevation": 18.0,
  "current_units": {
    "time": "iso8601",
    "interval": "900",
    "temperature_2m": "°C",
    "wind_speed_10m": "km/h"
  },
  "current": {
    "time": "2026-11-21T21:15",
    "interval": 900,
    "temperature_2m": 8.4,
    "wind_speed_10m": 14.2
  }
}



site_1 = Site(name="Queens, New York", latitude=40.703716, longitude=-73.880554)

def test_weather_transform_normal():
    assert transform(parsed_data, site_1) == WeatherRow(site="Queens, New York", temp_c=8.4, wind_kmh=14.2)

def test_weather_transform_missing_current():
    parsed_data_no_current = copy.deepcopy(parsed_data)
    parsed_data_no_current.pop("current")
    
    with pytest.raises(KeyError):
        transform(parsed_data_no_current, site_1)

def test_weather_transform_missing_o_key():
    parsed_data_no_o_key = copy.deepcopy(parsed_data)
    parsed_data_no_o_key["current"].pop("temperature_2m")

    with pytest.raises(KeyError):   
        transform(parsed_data_no_o_key, site_1)


def test_load_sites(tmp_path):
    tmp_sites = {"1":{"name": "New York", "latitude": 40.7128, "longitude": -74.0060}, "2":{"name": "Paris", "latitude": 48.8566, "longitude": 2.3522}}

    d = tmp_path
    d.mkdir
    p = d/"sites.json"

    with open(p, mode="w") as sites:
        json.dump(tmp_sites, sites)

    assert load_sites(p) == [Site(name="New York", latitude=40.7128, longitude= -74.0060), Site(name="Paris", latitude=48.8566, longitude= 2.3522)]