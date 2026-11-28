import httpx
import json
from pathlib import Path
import csv
from typing import Any
from dataclasses import dataclass, asdict

url = "https://api.open-meteo.com/v1/forecast"

sites_path = f"{Path(__file__).resolve().parent}/sites.json"
csv_path = f"{Path(__file__).resolve().parent}/site_weather.csv"

@dataclass
class Site:

    name: str
    latitude: float
    longitude: float

@dataclass
class WeatherRow:

    site: str
    temp_c: float
    wind_kmh: float



def load_sites(sites_path:str) -> list[Site] | dict[Any, Any]:
    sites_list = []

    try:
        with open(sites_path) as sites:
            s_load = json.load(sites)
            for s in s_load.values():
                sites_list.append(Site(name=s["name"], latitude=s["latitude"], longitude=s["longitude"]))

    except FileNotFoundError:
        print(f"Could not find sites file: {sites_path}")
        return {}
    else:
        return sites_list

def fetch(url: str, params: dict[str, str | float | list[str]]) -> dict[str, Any]:
    response = httpx.get(url, params=params, timeout=10) 
    response.raise_for_status()
    data = response.json()
    return data  


def transform(data: dict[str, Any], site: Site) -> WeatherRow:
    return WeatherRow(site = site.name, 
                      temp_c = data["current"]["temperature_2m"], 
                      wind_kmh = data["current"]["wind_speed_10m"]) 

def caller(sites_path: str, url: str) -> list[WeatherRow]: 
    weather_list = []
    site_json = load_sites(sites_path)
    success_count = 0

    for site in site_json:
        try:
            data = fetch(url, params={"latitude": site.latitude,
                                      "longitude": site.longitude,
                                      "current": ["temperature_2m", "wind_speed_10m"]})

            weather_list.append(transform(data, site))
            success_count += 1

        except(json.JSONDecodeError) as e:
            print(f"Response wasn't valid JSON {site.name}: {e}")
        
        except httpx.HTTPStatusError as e:
            print(f"Bad request for site: {site.name}: {e}")
            
        except httpx.RequestError as e:
            print(f"No response for site: {site.name}: {e}")
            
        except KeyError as e:
            print(f"Data missing expected key for site {site.name}: {e}")
    
    print(f"{success_count} succeeded, {len(site_json) - success_count} failed")
    return weather_list
    
def site_weather_csv_writer(path: str, weather_list: list[WeatherRow]) -> None :
    fieldnames = ["site", "temp_c", "wind_kmh"]
    dict_list =[]

    for i in weather_list:
        dict_list.append(asdict(i))

    sorted_weather_list = sorted(dict_list, key= lambda x: x["site"])

    try:
        with open(path, mode="w", newline="") as site_weather_csv:
            writer = csv.DictWriter(site_weather_csv, fieldnames=fieldnames)
            writer.writeheader()
    
            for weather in sorted_weather_list:
                writer.writerow(weather)
            
    except FileNotFoundError:
        print(f"Error: The directory path for '{path}' is invalid or could not be found")

    except (ValueError, TypeError) as e:
        print(f"Data structure error (check dictionary keys and row types): {e}")
    
    except OSError as e:
        print(f"Operating System Error: {e}")


def main() -> None:

    w_list = caller(sites_path, url)
    site_weather_csv_writer(csv_path, w_list)
    print(w_list)
    print(load_sites(sites_path))


if __name__ == "__main__":
    main()