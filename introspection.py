tools = [
    {
        "name": "get_weather",
        "description": "Get the current weather at the given coordinates.",
        "parameters": {
            "type": "object",
            "properties": {
                "latitude": {
                    "type": "number",
                    "description": "The latitude of the location.",
                },
                "longitude": {
                    "type": "number",
                    "description": "The longitude of the location.",
                },
            },
            "required": ["latitude", "longitude"],
        },
    },
    {
        "name": "city_to_coordinates",
        "description": "Convert a city name to geographic coordinates.",
        "parameters": {
            "type": "object",
            "properties": {
                "city_name": {
                    "type": "string",
                    "description": "The name of the city to look up.",
                },
            },
            "required": ["city_name"],
        },
    },
    {
        "name": "get_weather_for_city",
        "description": "Get the current weather for a named city.",
        "parameters": {
            "type": "object",
            "properties": {
                "city_name": {
                    "type": "string",
                    "description": "The name of the city to get weather for.",
                },
            },
            "required": ["city_name"],
        },
    },
]

def get_system_prompt(toolString: str) -> str: 
    return f"""
        You are a helpful assistant that takes user requests and finds the appropriate tool(s)
        to execute along with the required parameters to run the tool.
        Respond with a JSON object in the following format:
        {{"function_name": "function name", "parameters": [{{"parameter_name": "name of parameter", "parameter_value": "value of parameter"}}]}}

        Available tools:
        {toolString} 
"""
