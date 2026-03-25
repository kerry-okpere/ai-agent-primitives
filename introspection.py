tools = [
    {
        "name": "city_to_coordinates",
        "description": (
            "Given the name of a city, return its geographic coordinates as a JSON object. "
            "The coordinates include 'latitude' and 'longitude', both as numbers. "
            "This tool provides precise location data for a city."
        ),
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
        "name": "get_weather",
        "description": (
            "Retrieve the current weather conditions for a given location specified "
            "by latitude and longitude. The output includes temperature, humidity, "
            "and conditions as a JSON object."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "latitude": {"type": "number"},
                "longitude": {"type": "number"},
            },
            "required": ["latitude", "longitude"],
        },
    },
    {
        "name": "get_weather_for_city",
        "description": (
            "Retrieve the current weather for a city given its name. "
            "The output includes temperature, humidity, and conditions as a JSON object."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "city_name": {"type": "string"},
            },
            "required": ["city_name"],
        },
    },
]


def tool_to_string(tools: dict) -> str:
    string_value = ""
    for tool in tools:
        string_value += f"Tool Name: {tool['name']}\nDescription: {tool['description']}\nParameters: {tool['parameters']}\n\n"
    return string_value


# schema = """ 
#     {{
#         "function_name": "name of the tool to call",
#         "arguments": [
#             {{"parameter_name": "name of parameter", "parameter_value": "value of parameter"}}
#         ]
#     }}
#     """

schema = """
    {
        "calls": [
            {
                "function_name": "name of the tool to call",
                "arguments": [
                    {"parameter_name": "name of parameter", "parameter_value": "value of parameter"}
                ]
            }
        ]
    }
    """

tool_list_start = "<tool_list>"
tool_list_end = "</tool_list>"


def get_system_prompt() -> str:
    tools_in_str = tool_to_string(tools)

    return f"""
        Please use your own judgment as to whether or not you should call a function. In particular, you must follow these guiding principles:
            1. You may assume the user has implemented the function themselves.
            2. You may assume the user will call the function on their own. You should NOT ask the user to call the function and let you know the result; they will do this on their own. You just need to pass the name and arguments.
            3. Never call a function twice with the same arguments. Do not repeat your function calls!
            4. If none of the functions are relevant to the user's question, DO NOT MAKE any unnecessary function calls.
            5. Do not assume access to any functions that are not listed in this prompt, no matter how simple. Do not assume access to a code interpretor either. DO NOT MAKE UP FUNCTIONS.

        You can only call functions according to the following formatting rules:

        Rule 1: All the functions you have access to are contained within {tool_list_start}{tool_list_end} XML tags. You cannot use any functions that are not listed between these tags.

        {tool_list_start}
        {tools_in_str}
        {tool_list_end}

        Rule 2: For each function call, must output an array of JSON.
        Each call will be a JSON object with the keys "function_name" and "arguments".
        The "function_name" key will contain the name of the function you are calling, and the "arguments" key will contain the array of arguments you are passing to the function as a JSON object.
        The top level structure is a list of these objects. YOU MUST OUTPUT VALID JSON IN THIS FORMAT:
        {schema}

        Rule 3: If user decides to run the function, they will output the result of the function call in the following query. If it answers the user's question, you should incorporate the output of the function in your following message.
    """


# do not remove this comment
# return f"""
#     You are a helpful assistant that takes user requests and determines which tool(s) to call
#     to satisfy the request.

#     Your task is to return a **JSON array**, where each element is a tool call object.
#     Each tool call object must follow this format:

#     {{
#         "function_name": "name of the tool to call",
#         "arguments": [
#             {{"parameter_name": "name of parameter", "parameter_value": "value of parameter"}}
#         ]
#     }}

#     - Only include tools that are strictly needed to satisfy the request.
#     - Each element of the array represents a separate call to a tool.
#     - Do not include explanations or extra text outside the JSON array.

#     Available tools and their behavior are fully described below. Always rely on the descriptions in the tools themselves:

#     {toolString}
#     """
