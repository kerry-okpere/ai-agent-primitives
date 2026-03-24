import aiohttp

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
        http_url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current_weather=temperature_2m&temperature_unit=celsius&wind_speed_unit=kmh&precipitation_unit=mm&timezone=auto&forecast_days=1"
        async with aiohttp.ClientSession() as session:
            async with session.get(http_url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["current_weather"]
                else:
                    raise Exception(f"Failed to get weather data: {response.status}")


    async def city_to_coordinates(self, city_name: str) -> tuple[float, float]:
        """Convert a city name to geographic coordinates.

        Args:
            city_name (str): The name of the city to look up.

        Returns:
            tuple[float, float]: A (latitude, longitude) pair for the city.
        """
        http_url = f"https://nominatim.openstreetmap.org/search?q={city_name}&format=json"
        async with aiohttp.ClientSession() as session:
            async with session.get(http_url) as response:
                if response.status == 200:
                    data = await response.json()
                    if len(data) > 0:
                        return float(data[0]["lat"]), float(data[0]["lon"])
                    else:
                        raise Exception(f"No results found for city: {city_name}")
                else:
                    raise Exception(f"Failed to get coordinates: {response.status}")

    async def get_weather_for_city(self, city_name: str) -> dict:
        """Get the current weather for a named city.

        Args:
            city_name (str): The name of the city to get weather for.

        Returns:
            dict: Current weather data including temperature and wind speed.
        """
        latitude, longitude = await self.city_to_coordinates(city_name)
        weather = await self.get_weather(latitude, longitude)
        return weather