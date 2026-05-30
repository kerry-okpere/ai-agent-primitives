import aiohttp
import geocoder

class Geolocation:
    def __init__(self):
        pass

    async def get_weather(self, latitude: float, longitude: float) -> dict:
        """Get the current weather at the given coordinates.

        Args:
            latitude (float): The latitude of the location.
            longitude (float): The longitude of the location.

        Returns:
            dict: Current weather data including temperature and wind speed.
        """
        print(f"Getting weather for coordinates: ({latitude}, {longitude})...")
        print(type(latitude), type(longitude))
        http_url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m,precipitation&temperature_unit=celsius&wind_speed_unit=kmh&precipitation_unit=mm&timezone=auto&forecast_days=1"
        async with aiohttp.ClientSession() as session:
            async with session.get(http_url) as response:
                if response.status == 200:
                    data = await response.json()
                    return {
                        "status": "success",
                        "results": data["current"],
                    }
                else:
                    print(response)
                    raise Exception(f"Failed to get weather data: {response.status}")

    async def get_current_location(self) -> dict:
        """Get the current location based on the user's IP address.

        Returns:
            dict: The current location of the user's city, state, country, and latitude/longitude.
        """
        print("Getting current location based on IP address...")
        g = geocoder.ip("me")
        if g.ok:
            print(f"Current location found: {g.city}, {g.state}, {g.country}")
            return {
                "status": "success",
                "results": {
                    "city": g.city,
                    "state": g.state,
                    "country": g.country,
                    "latlng": g.latlng,
                },
            }
            
        else:
            raise Exception("Failed to get current location")

    async def city_to_coordinates(
        self, city_name: str, country: str | None = None
    ) -> dict:
        """Convert a city name to geographic coordinates.

        Args:
            city_name (str): The name of the city to look up.
            country (str | None): Optional country name or ISO country code to narrow the search.

        Returns:
            dict: The matched location name, latitude, longitude, and country.
        """
        location_query = city_name if not country else f"{city_name}, {country}"
        http_url = (
            "https://geocoding-api.open-meteo.com/v1/search"
            f"?name={location_query}&count=1&language=en&format=json"
        )
        async with aiohttp.ClientSession() as session:
            async with session.get(http_url) as response:
                if response.status == 200:
                    data = await response.json()
                    results = data.get("results", [])
                    if results:
                        return {
                            "name": results[0]["name"],
                            "latitude": float(results[0]["latitude"]),
                            "longitude": float(results[0]["longitude"]),
                            "country": results[0]["country"],
                        }
                    else:
                        raise Exception(f"No results found for city: {city_name}")
                else:
                    raise Exception(f"Failed to get coordinates: {response.status}")

    # async def get_weather_for_city(self, city_name: str) -> dict:
    #     """Get the current weather for a named city.

    #     Args:
    #         city_name (str): The name of the city to get weather for.

    #     Returns:
    #         dict: Current weather data including temperature and wind speed.
    #     """
    #     latitude, longitude = await self.city_to_coordinates(city_name)
    #     weather = await self.get_weather(latitude, longitude)
    #     return weather
