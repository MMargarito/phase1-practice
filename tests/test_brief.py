import pytest
import copy
import httpx
from brief import response_summary, key_getter, Site, APIResponseError, weather_fetch
import brief
import os

response_dict = {
  "coord": {
    "lon": 10.99,
    "lat": 44.34
  },
  "weather": [
    {
      "id": 501,
      "main": "Rain",
      "description": "moderate rain",
      "icon": "10d"
    }
  ],
  "base": "stations",
  "main": {
    "temp": 298.48,
    "feels_like": 298.74,
    "temp_min": 297.56,
    "temp_max": 300.05,
    "pressure": 1015,
    "humidity": 64,
    "sea_level": 1015,
    "grnd_level": 933
  },
  "visibility": 10000,
  "wind": {
    "speed": 0.62,
    "deg": 349,
    "gust": 1.18
  },
  "rain": {
    "1h": 3.16
  },
  "clouds": {
    "all": 100
  },
  "dt": 1661870592,
  "sys": {
    "type": 2,
    "id": 2075663,
    "country": "IT",
    "sunrise": 1661834187,
    "sunset": 1661882248
  },
  "timezone": 7200,
  "id": 3163858,
  "name": "Zocca",
  "cod": 200
}



def fake_weather_fetch(url, params, timeout):
    req = httpx.Request("GET", url, params={"appid": "FAKE123"})
    return httpx.Response(401, request=req)

def fake_key_getter(name):
    return "FAKE123"

test_site = Site(name="LaLaLand", lat=10.99, lon=-44.34)
url = "sample.com"

def test_response_summary():
    assert response_summary(response_dict, test_site) == "The current weather at LaLaLand is moderate rain, 298.48F with a windspeed of 0.62mph."

def test_response_missing_key():
    site_missing_field = copy.deepcopy(response_dict)
    site_missing_field.pop("wind")
     
    with pytest.raises(KeyError):
      response_summary(site_missing_field, test_site)

def test_key_getter_exit(monkeypatch):
    monkeypatch.delenv("KEY", raising=False)
    with pytest.raises(SystemExit) as exc_info:
        key_getter("KEY")
    assert "KEY" in str(exc_info.value.code)

def test_key_getter_gets(monkeypatch):
    monkeypatch.setenv("KEY", "123")
    assert key_getter("KEY") == "123"

def test_missing_attribute(monkeypatch):
    monkeypatch.setenv("KEY", "FAKE123")
    monkeypatch.setattr(httpx, "get", fake_weather_fetch)
    monkeypatch.setattr(brief, "key_getter", fake_key_getter) 
    
    with pytest.raises(APIResponseError) as exc_info:
      weather_fetch(url, test_site)
    print(exc_info.value.__cause__)  
    print(exc_info.value.__context__)
    print(exc_info.value.__suppress_context__)
    assert str(exc_info.value.__suppress_context__) == "True"