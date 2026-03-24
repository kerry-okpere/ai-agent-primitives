# This is based on the Matt Williams function calling exercise, https://www.youtube.com/watch?v=IdPdwQdM9lA
import asyncio

from geoLocation import Geolocation
from introspection import get_system_prompt, tools
import ollama 


async def main():
    def tool_to_string(tools: dict) -> str:
        string_value = ""
        for tool in tools:
            string_value += f"Tool Name: {tool['name']}\nDescription: {tool['description']}\nParameters: {tool['parameters']}\n\n"
        return string_value


    tools_in_str = tool_to_string(tools)
    system_prompt = get_system_prompt(tools_in_str)

    def prompt_and_answer(prompt: str):
        result = ollama.generate(
            model="tinyllama",
            system=system_prompt,
            prompt=prompt,
            stream=False,
            format="json"
        )
        print(result["response"])


    prompt_and_answer("what is today's weather in Lagos?")        


if __name__ == "__main__":
    asyncio.run(main())
