import json

from google.genai import types

from src.generation import brain
from src.generation.chat import available_models, cool_down, quick as client

ROUTES = {}

RULE = (
    "Below are the notes selected as most relevant to this question, as documents that each start with '### SOURCE <path> | <title>'. "
    "Read across them, connect facts from different documents, and explain in your own words like someone who knows her well. "
    "Never copy sentences. If the notes do not cover something, say you do not have it in her notes instead of guessing."
)

ROUTER_RULE = (
    "You choose which notes are needed to answer a visitor's question about Fenet. "
    "From the catalog, pick up to 10 document paths, most relevant first. Pick broadly for broad questions: "
    "for what she has built include the project documents, for experience include the internship documents, "
    "for her story include the life story and learning documents. "
    "Return only JSON like {\"documents\": [\"path1\", \"path2\"]} using paths copied exactly from the catalog."
)


def ask_router(query):
    prompt = f"CATALOG:\n{brain.catalog()}\n\nVISITOR QUESTION:\n{query}\n\n{ROUTER_RULE}"
    last_error = None
    for model in available_models():
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    max_output_tokens=400,
                    thinking_config=types.ThinkingConfig(thinking_level="MINIMAL"),
                ),
            )
            data = json.loads(response.text)
            items = data.get("documents", []) if isinstance(data, dict) else data
            return [item for item in items if item in brain.DOCS]
        except Exception as error:
            last_error = error
            cool_down(model, str(error))
    raise last_error


def pick(query):
    key = " ".join(query.lower().split())
    keys = ROUTES.get(key)
    if keys is None:
        try:
            keys = ask_router(query)
            if keys:
                if len(ROUTES) > 300:
                    ROUTES.clear()
                ROUTES[key] = keys
        except Exception as error:
            print(f"[router] {type(error).__name__}: {str(error)[:100]}", flush=True)
            keys = []
        if not keys:
            keys = brain.rank_docs(query)
    return brain.compose(list(dict.fromkeys(list(keys) + brain.rank_docs(query, top=4))))
