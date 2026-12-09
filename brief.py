import httpx
from httpx import get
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

class APIResponseError(Exception):
    """Raised when the httpx response is caused by an API response error."""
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
            raise APIResponseError(f"Key rejected. {e.response.status_code}. Please check API key is active.") from None
        else:
            raise APIResponseError(f"An error occured with the API response {e.response.status_code}.") from None
    
    data = response.json()
    return data


def main() -> None:
    site_1 = Site(name="Queens, New York", lat=40.71, lon=-73.88)
    load_dotenv()
    try:
        print(response_summary(weather_fetch(url, site_1), site_1))
    except APIResponseError as e:
        sys.exit(f"{e}")

    except httpx.TimeoutException as e:
        sys.exit(f"The connection could not be established. (Timeout Error)")

    except httpx.RequestError as e:
        sys.exit(f"A connection error occured. Please assure you have internet connection.")




if __name__ == "__main__":
    main()