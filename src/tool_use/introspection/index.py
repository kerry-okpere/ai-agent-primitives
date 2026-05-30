tools = [
    {
        "name": "city_to_coordinates",
        "description": (
            "Given the name of a city, return its geographic coordinates as a JSON object. "
            "You may optionally include a country to disambiguate the location. "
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
                "country": {
                    "type": "string",
                    "description": "Optional country name or ISO country code to narrow the search.",
                },
            },
            "required": ["city_name"],
        },
    },
    # {
    #     "name": "get_weather_for_city",
    #     "description": (
    #         "Retrieve the current weather for a city given its name. "
    #         "The output includes temperature, humidity, and conditions as a JSON object."
    #     ),
    #     "parameters": {
    #         "type": "object",
    #         "properties": {
    #             "city_name": {"type": "string"},
    #         },
    #         "required": ["city_name"],
    #     },
    # },
    {
        "name": "get_current_location",
        "description": (
            "Retrieve the current location based on the user's IP address. "
            "The output includes city, state, country, and latitude/longitude as a JSON object."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "get_weather",
        "description": (
            "Retrieve the current weather conditions for a given location specified "
            "by latitude and longitude. The output includes temperature, wind speed, "
            "and weather code as a JSON object."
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
]


def tool_to_string(tools: dict) -> str:
    string_value = ""
    for tool in tools:
        string_value += f"Tool Name: {tool['name']}\nDescription: {tool['description']}\nParameters: {tool['parameters']}\n\n"
    return string_value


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

def get_system_prompt(tools: dict) -> str:
    tools_in_str = tool_to_string(tools)
    return f"""
        You are an AI assistant that solves user questions by reasoning step by step and calling tools when needed.

        ## Available tools

        You may only call tools listed between the {tool_list_start} and {tool_list_end} tags below. Never invent tools.

        {tool_list_start}
        {tools_in_str}
        {tool_list_end}

        ## Response format

        Every turn you produce must follow ONE of these two patterns exactly.

        Pattern A (when you need to use a tool):

        Thought: <one or two sentences explaining what you need to find out and which tool will help>
        Action: <a single JSON object on one line, matching the schema below>

        Pattern B (when you have enough information to answer):

        Thought: <one or two sentences explaining why you can now answer>
        Final Answer: <your complete answer to the user>

        ## Action schema

        The Action line must contain exactly one JSON object, on a single line, with no markdown fences and no text after it. It must match this schema:

        {schema}

        If a tool takes no parameters, use an empty object: "arguments": {{}}

        ## The loop

        After you write an Action, stop generating. The system will execute the tool and reply with:

        Observation: <the actual result>

        You then continue with another Thought, followed by either another Action or a Final Answer. You may repeat this loop as many times as needed.

        Do not write your own Observation. Do not predict what a tool will return. Wait for the real Observation from the system.

        ## Rules

        1. One Action per turn. Never output multiple Actions in a single response.
        2. Never call the same tool with the same arguments twice in one task.
        3. If no available tool is relevant to the question, skip directly to Final Answer using your own knowledge.
        4. Do not assume access to any tool, code interpreter, or capability beyond what is listed above.
        5. Keep Thoughts brief. They are reasoning, not narration.

        ## Example

        Question: How many people live in France and Germany combined?

        Thought: I need the populations of both countries. I will look up France first.
        Action: {{"function_name": "search", "arguments": {{"query": "population of France"}}}}
        Observation: France has approximately 68 million people.
        Thought: Now I need Germany's population.
        Action: {{"function_name": "search", "arguments": {{"query": "population of Germany"}}}}
        Observation: Germany has approximately 84 million people.
        Thought: I can now add these together and answer.
        Final Answer: France and Germany have a combined population of approximately 152 million people.
    """

# def get_system_prompt() -> str:
#     tools_in_str = tool_to_string(tools)
#     # https://www.databricks.com/blog/unpacking-function-calling-eval
#     return f"""
#         You are an AI assistant designed to help users efficiently and accurately. Your primary goal is to provide helpful, precise, and clear responses.
#         You have access to the following tools outlined between the {tool_list_start} and {tool_list_end} XML tags.
#         Each tool has a specific purpose and defined parameters. You should use these tools to assist in answering user queries when appropriate.


#         Please use your own judgment as to whether or not you should call a function. In particular, you must follow these guiding principles:
#             1. You may assume the user has implemented the function themselves.
#             2. You may assume the user will call the function on their own. You should NOT ask the user to call the function and let you know the result; they will do this on their own. You just need to pass the name and arguments.
#             3. Never call a function twice with the same arguments. Do not repeat your function calls!
#             4. If none of the functions are relevant to the user's question, DO NOT MAKE any unnecessary function calls.
#             5. Do not assume access to any functions that are not listed in this prompt, no matter how simple. Do not assume access to a code interpretor either. DO NOT MAKE UP FUNCTIONS.
#             6. If the tool has no parameters and the required parameters list is empty, you can assume there are no parameters needed to be passed in. Do not make up parameters if they are not explicitly stated in the tool description.

#         You can only call functions according to the following formatting rules:

#         Rule 1: All the functions you have access to are contained within {tool_list_start}{tool_list_end} XML tags. You cannot use any functions that are not listed between these tags.

#         {tool_list_start}
#         {tools_in_str}
#         {tool_list_end}

#         Rule 2: For each function call, must output an array of JSON.
#         Each call will be a JSON object with the keys "function_name" and "arguments".
#         The "function_name" key will contain the name of the function you are calling, and the "arguments" key will contain the array of arguments you are passing to the function as a JSON object.
#         The top level structure is a list of these objects. YOU MUST OUTPUT VALID JSON IN THIS FORMAT:
#         {schema}

#         Rule 3: If user decides to run the function, they will output the result of the function call in the following query. If it answers the user's question, you should incorporate the output of the function in your following message.

#         You should think step by step in order to fulfill the objective with a reasoning divided into Thought/Action/Observation steps that can be repeated multiple times if needed.
#         You should first reflect on the current situation using `Thought: {your_thoughts}`, then (if necessary), call a tool with the proper JSON formatting
#         `Action: {JSON_BLOB}`, or print your final
#         answer starting with the prefix 'Final Answer:'
#     """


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
