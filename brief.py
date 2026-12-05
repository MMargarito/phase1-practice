import httpx
import os
import sys
from dotenv import load_dotenv
from dataclasses import dataclass

url = f"https://api.openweathermap.org/data/2.5/weather"


@dataclass
class Site:
    name: str
    lat: float
    lon: float

class KeyResponseError(Exception):
    """Raised when the httpx response is caused by an API key error."""
    pass




def response_summary(response_json:dict[str, str | float | list[dict[str, float | str]]], site: Site) -> str:
    return f"The current weather at {site.name} is {response_json['weather'][0]['description']}, {response_json['main']['temp']}F with a windspeed of {response_json['wind']['speed']}mph."
    

def key_getter(name: str) -> str:
    
    try:
        return os.environ[name]
    except KeyError:
        sys.exit(f"Missing required setting API key for {name}. Copy .env.example into .env and fill it in")



def weather_fetch(url: str, site: Site) -> dict[str, str | float | list[dict[str, float | str]]]:
    try:
        response = httpx.get(url, params={"lat": site.lat,
                                      "lon": site.lon,
                                      "units": "imperial",
                                      "appid": key_getter("OPENWEATHER_API_KEY")}, timeout=10)
        response.raise_for_status()

    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            raise KeyResponseError(f"Key rejected. {e.response.status_code}. Please check API key is active.") from None
        else:
            print(f"{e.response.status_code} Failed to get a response from {url}. ")
    
    data = response.json()
    return data


def main() -> None:
    site_1 = Site(name="Queens, New York", lat=40.71, lon=-73.88)
    load_dotenv()
    try:
        print(response_summary(weather_fetch(url, site_1), site_1))
    except KeyResponseError as e:
        sys.exit(f"{e}")




if __name__ == "__main__":
    main()