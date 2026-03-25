# This is based on the Matt Williams function calling exercise, https://www.youtube.com/watch?v=IdPdwQdM9lA
import asyncio
import json

from geoLocation import Geolocation
from introspection import get_system_prompt, tools
import ollama


async def main():

    system_prompt = get_system_prompt()

    def prompt_and_answer(prompt: str):
        result = ollama.generate(
            # model="qwen2.5:1.5b",
            model="qwen2.5:3b",
            system=system_prompt,
            prompt=prompt,
            stream=False,
            format="json",
        )

        resp_text = result["response"]
        try:
            data = json.loads(resp_text)
        except json.JSONDecodeError:
            data = {"text": resp_text}
        print(data)

    prompt_and_answer("is it sunny in Lagos?")


if __name__ == "__main__":
    asyncio.run(main())
