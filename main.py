# This is based on the Matt Williams function calling exercise, https://www.youtube.com/watch?v=IdPdwQdM9lA
import asyncio
import json

from src.tool_use.geolocation.index import Geolocation
from src.tool_use.introspection.index import (
    get_system_prompt,
    tools as introspection_tools,
)
import ollama

# When a user sends a request, the model reads it and decides whether
# it can answer directly or needs to use a tool. If a tool is needed,
# it selects the most relevant one and produces a structured JSON payload
# with the tool name and arguments.

# More importantly, the model does not execute anything.
# Your application code receives the payload, validates it,
# runs the logic, and returns the result as new context.

# get users location, then get weather
# Questions to answer
# does the language model reason about the question before calling the tool?
# Are there 2 models in the tool loop one for tool calling and one for reasoning about the question and providing answer?
# How do we handle incorrect formatting in function calls
# When it is incorrect how should we handle the tool loop, which model do we sent it to to continue the loop
# We need to be able to export a class that collects the tools, prompt, and model name
# and would handle the internals and provide us with a detailed response

conversation = ""

class Agent:
    def __init__(
        self, system_prompt: str, max_iterations: int, model: str, tools: dict
    ):
        self.max_iterations = max_iterations
        self.model = model or "qwen2.5:3b"
        self.system_prompt = system_prompt
        self.tools = tools
        self.interim_prompt = ""

    async def execute_tool(self, tool_name: str, arguments: dict) -> str:
        tool_func = self.tools.get(tool_name)
        if not tool_func:
            raise Exception(f"Error: Tool '{tool_name}' not found.")

        try:
            result = await tool_func(**arguments)
            return str(result)
        except Exception as e:
            raise Exception(f"Error executing tool '{tool_name}': {str(e)}")

    async def run_agent(self, user_query: str):
        self.interim_prompt += f"User: {user_query}\n"

        for _ in range(self.max_iterations):
            result = ollama.generate(
                model=self.model,
                system=self.system_prompt,
                prompt=self.interim_prompt,
                stream=False,
                options={
                    "stop": ["Observation:"],
                },
            )

            output = result.get("response", "")
            self.interim_prompt += f"{output}\n"
            if "Final Answer:" in output:
                final_answer = output.split("Final Answer:")[1].strip()
                return f"User: {user_query}\n Assistant: {final_answer}\n"

            if "Action:" in output:
                action_part = output.split("Action:")[1].strip()

                try:
                    action_data = json.loads(action_part)
                    tool_name = action_data.get("function_name")
                    arguments = action_data.get("arguments", {})
                    tool_response = await self.execute_tool(tool_name, arguments)
                except json.JSONDecodeError:
                    tool_response = "Invalid Action format\n"
                except Exception as e:
                    tool_response = f"Error executing tool - {str(e)}\n"
                finally:
                    self.interim_prompt += f"Observation: {tool_response}\n"
                    print(
                        f"====================================::::::::: {self.interim_prompt}"
                    )
        return "Assistant: I could not complete this task."



async def main():
    global conversation
    geolocation = Geolocation()

    agent = Agent(
        max_iterations=5,
        model="qwen2.5:3b",
        tools={
            "get_weather": geolocation.get_weather,
            "get_current_location": geolocation.get_current_location,
            "city_to_coordinates": geolocation.city_to_coordinates,
        },
        system_prompt=get_system_prompt(introspection_tools),
    )

    response = await agent.run_agent("Where is Edo state located and what is the wether like ? ")
    conversation += response 
    response = await agent.run_agent("What is the weather like in Lagos ?")
    conversation += response
    print(conversation)


if __name__ == "__main__":
    asyncio.run(main())
