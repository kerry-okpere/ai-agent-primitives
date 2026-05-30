import inspect
import re
from typing import get_type_hints

_PY_TO_JSON_TYPE = {
    "str": "string",
    "int": "integer",
    "float": "number",
    "bool": "boolean",
}


def _parse_args_from_docstring(docstring: str) -> dict[str, str]:
    """Return a mapping of parameter name -> description from a Google-style docstring."""
    descriptions: dict[str, str] = {}
    in_args = False
    for line in docstring.splitlines():
        stripped = line.strip()
        if stripped == "Args:":
            in_args = True
            continue
        if in_args:
            if stripped == "" or (stripped.endswith(":") and not stripped.startswith(" ")):
                in_args = False
                continue
            # Match "name (type): description" or "name: description"
            match = re.match(r"^(\w+)\s*(?:\([^)]*\))?\s*:\s*(.+)$", stripped)
            if match:
                descriptions[match.group(1)] = match.group(2).strip()
    return descriptions


def generate_function_definitions(cls) -> list[dict]:
    """Introspect *cls* and return a list of JSON function definitions suitable
    for use with an LLM's tool/function-calling API.

    Args:
        cls: The class (or instance) to introspect.

    Returns:
        list[dict]: One definition dict per public, non-dunder method.
    """
    if not inspect.isclass(cls):
        cls = type(cls)

    definitions = []

    for name, method in inspect.getmembers(cls, predicate=inspect.isfunction):
        if name.startswith("_"):
            continue

        docstring = inspect.getdoc(method) or ""
        hints = get_type_hints(method)
        sig = inspect.signature(method)
        arg_descriptions = _parse_args_from_docstring(docstring)

        properties: dict[str, dict] = {}
        required: list[str] = []

        for param_name, param in sig.parameters.items():
            if param_name == "self":
                continue

            py_type = hints.get(param_name, None)
            json_type = _PY_TO_JSON_TYPE.get(getattr(py_type, "__name__", ""), "string")

            prop: dict = {"type": json_type}
            if param_name in arg_descriptions:
                prop["description"] = arg_descriptions[param_name]

            properties[param_name] = prop

            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        # Use only the first line of the docstring as the top-level description
        description = docstring.splitlines()[0] if docstring else ""

        definitions.append(
            {
                "name": name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            }
        )

    return definitions
