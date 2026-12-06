from google.genai import types

from src.generation.chat import cool_down, quick as client, side_models, thinking
from src.generation.mcp_client import call_tool

DECLARATIONS = [
    {
        "name": "repo_count",
        "description": "How many public GitHub repositories Fenet has.",
    },
    {
        "name": "list_repos",
        "description": "List Fenet's public repositories, most recently updated first. Use for her latest or recent repositories.",
        "parameters": {
            "type": "OBJECT",
            "properties": {"limit": {"type": "INTEGER", "description": "How many repositories to return, 1 to 20."}},
        },
    },
    {
        "name": "get_repo",
        "description": "Details of one named repository: description, languages, topics and README excerpt.",
        "parameters": {
            "type": "OBJECT",
            "properties": {"name": {"type": "STRING", "description": "Exact repository name."}},
            "required": ["name"],
        },
    },
    {
        "name": "recent_activity",
        "description": "Fenet's latest public GitHub activity: recent pushes and new repositories.",
        "parameters": {
            "type": "OBJECT",
            "properties": {"limit": {"type": "INTEGER", "description": "How many events, 1 to 10."}},
        },
    },
]

TOOL_SYSTEM = (
    "You pick one GitHub tool to answer a visitor's question about Fenet's public GitHub. "
    "Use get_repo when a repository is named, repo_count for how many repositories, "
    "recent_activity for what she did lately, and list_repos for her repositories in general."
)


def fetch_live(query):
    config = types.GenerateContentConfig(
        system_instruction=TOOL_SYSTEM,
        tools=[types.Tool(function_declarations=DECLARATIONS)],
        tool_config=types.ToolConfig(function_calling_config=types.FunctionCallingConfig(mode="ANY")),
        max_output_tokens=600,
        thinking_config=types.ThinkingConfig(thinking_level="MINIMAL"),
    )
    response = None
    last_error = None
    for model in side_models():
        try:
            response = client.models.generate_content(model=model, contents=query, config=config.model_copy(update={"thinking_config": thinking(model)}))
            break
        except Exception as error:
            last_error = error
            cool_down(model, str(error))
    if response is None:
        raise last_error
    calls = response.function_calls or []
    if not calls:
        return None
    name = calls[0].name
    args = dict(calls[0].args or {})
    data = call_tool(name, args)
    if name == "get_repo" and '"error"' in data:
        name, args = "list_repos", {"limit": 10}
        data = call_tool(name, args)
    return name, args, data
